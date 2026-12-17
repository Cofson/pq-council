// Package main is a passive TLS probe for PQ Council v2.
//
// For each host it makes two ordinary TLS handshakes on port 443, exactly what a
// browser does, and sends no application data:
//
//  1. Offering only the hybrid post-quantum group X25519MLKEM768 (TLS 1.3).
//     If the handshake completes, the server negotiated that group, because the
//     client offered nothing else.
//  2. Offering only classical groups, to record the TLS version and the leaf
//     certificate's algorithms (still classical everywhere today).
//
// Results are printed as a JSON array.
package main

import (
	"context"
	"crypto/ecdsa"
	"crypto/ed25519"
	"crypto/rsa"
	"crypto/tls"
	"crypto/x509"
	"errors"
	"fmt"
	"net"
	"time"
)

// HybridGroup is the hybrid group offered in the post-quantum handshake.
const HybridGroup = "X25519MLKEM768"

// Result is one host's outcome.
type Result struct {
	Host        string `json:"host"`
	Addr        string `json:"addr"`
	ProbedAt    string `json:"probed_at"`
	Hybrid      bool   `json:"hybrid"`
	HybridGroup string `json:"hybrid_group,omitempty"`
	HybridError string `json:"hybrid_error,omitempty"`
	TLSVersion  string `json:"tls_version,omitempty"`
	CertSigAlg  string `json:"cert_signature_algorithm,omitempty"`
	CertKey     string `json:"cert_public_key,omitempty"`
	CertIssuer  string `json:"cert_issuer,omitempty"`
	CertExpires string `json:"cert_not_after,omitempty"`
	CertError   string `json:"cert_error,omitempty"`
	// ClientCertRequested is set when the server asked for a client certificate
	// (typical of PSD2/open-banking API gateways). We never send one, so such hosts
	// may refuse both handshakes; the request itself is still informative.
	ClientCertRequested bool   `json:"client_cert_requested,omitempty"`
	Error               string `json:"error,omitempty"`
}

// Options controls one probe.
type Options struct {
	Timeout time.Duration
	Roots   *x509.CertPool // nil = system roots
}

func dial(ctx context.Context, addr string, cfg *tls.Config, timeout time.Duration) (*tls.Conn, error) {
	d := &tls.Dialer{NetDialer: &net.Dialer{Timeout: timeout}, Config: cfg}
	ctx, cancel := context.WithTimeout(ctx, timeout)
	defer cancel()
	c, err := d.DialContext(ctx, "tcp", addr)
	if err != nil {
		return nil, err
	}
	return c.(*tls.Conn), nil
}

func versionName(v uint16) string {
	switch v {
	case tls.VersionTLS13:
		return "TLS 1.3"
	case tls.VersionTLS12:
		return "TLS 1.2"
	case tls.VersionTLS11:
		return "TLS 1.1"
	case tls.VersionTLS10:
		return "TLS 1.0"
	}
	return fmt.Sprintf("0x%04x", v)
}

func keyName(c *x509.Certificate) string {
	switch k := c.PublicKey.(type) {
	case *rsa.PublicKey:
		return fmt.Sprintf("RSA-%d", k.N.BitLen())
	case *ecdsa.PublicKey:
		return "ECDSA-" + k.Curve.Params().Name
	case ed25519.PublicKey:
		return "Ed25519"
	}
	return c.PublicKeyAlgorithm.String()
}

// Probe runs both handshakes against addr (host:port) with SNI serverName.
func Probe(ctx context.Context, serverName, addr string, o Options) Result {
	r := Result{Host: serverName, Addr: addr, ProbedAt: time.Now().UTC().Format(time.RFC3339)}

	// In TLS 1.3 a CertificateRequest arrives encrypted, i.e. after the key exchange
	// with our single offered group has succeeded, so a request during the hybrid
	// handshake proves the hybrid group was negotiated even if the server then
	// aborts because we send no certificate.
	hybridCertReq := false
	hyb := &tls.Config{
		ServerName:       serverName,
		RootCAs:          o.Roots,
		MinVersion:       tls.VersionTLS13,
		CurvePreferences: []tls.CurveID{tls.X25519MLKEM768},
		GetClientCertificate: func(*tls.CertificateRequestInfo) (*tls.Certificate, error) {
			hybridCertReq = true
			return &tls.Certificate{}, nil
		},
	}
	if c, err := dial(ctx, addr, hyb, o.Timeout); err == nil {
		r.Hybrid, r.HybridGroup = true, HybridGroup
		c.Close()
	} else {
		var ce *tls.CertificateVerificationError
		if errors.As(err, &ce) {
			// The group was negotiated; only certificate verification failed.
			r.Hybrid, r.HybridGroup = true, HybridGroup
			r.CertError = err.Error()
		} else if hybridCertReq {
			r.Hybrid, r.HybridGroup = true, HybridGroup
			r.HybridError = err.Error()
		} else {
			r.HybridError = err.Error()
		}
	}
	if hybridCertReq {
		r.ClientCertRequested = true
	}

	cl := &tls.Config{
		ServerName:       serverName,
		RootCAs:          o.Roots,
		MinVersion:       tls.VersionTLS10,
		CurvePreferences: []tls.CurveID{tls.X25519, tls.CurveP256, tls.CurveP384},
		GetClientCertificate: func(*tls.CertificateRequestInfo) (*tls.Certificate, error) {
			r.ClientCertRequested = true
			return &tls.Certificate{}, nil
		},
	}
	c, err := dial(ctx, addr, cl, o.Timeout)
	if err != nil {
		var ce *tls.CertificateVerificationError
		if !errors.As(err, &ce) {
			r.Error = err.Error()
			return r
		}
		r.CertError = err.Error()
		// Read the certificate anyway; the connection is still an ordinary handshake.
		cl.InsecureSkipVerify = true
		if c, err = dial(ctx, addr, cl, o.Timeout); err != nil {
			r.Error = err.Error()
			return r
		}
	}
	defer c.Close()
	st := c.ConnectionState()
	r.TLSVersion = versionName(st.Version)
	if len(st.PeerCertificates) > 0 {
		leaf := st.PeerCertificates[0]
		r.CertSigAlg = leaf.SignatureAlgorithm.String()
		r.CertKey = keyName(leaf)
		r.CertIssuer = leaf.Issuer.CommonName
		r.CertExpires = leaf.NotAfter.UTC().Format("2006-01-02")
	}
	return r
}
