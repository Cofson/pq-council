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
//  3. Allowing only TLS 1.0 and 1.1, to record whether the host still accepts
//     protocol versions that browsers have retired.
//
// On the classical connection it sends one HEAD request for "/" to read the
// Strict-Transport-Security header; it follows no redirects and reads no body.
//
// Results are printed as a JSON array.
package main

import (
	"bufio"
	"context"
	"crypto/ecdsa"
	"crypto/ed25519"
	"crypto/rsa"
	"crypto/tls"
	"crypto/x509"
	"errors"
	"fmt"
	"net"
	"net/http"
	"strconv"
	"strings"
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
	CertIssued  string `json:"cert_not_before,omitempty"`
	CertDays    int    `json:"cert_validity_days,omitempty"`
	// LegacyTLS is true when a handshake allowing only TLS 1.0/1.1 succeeded.
	LegacyTLS     bool   `json:"legacy_tls"`
	LegacyVersion string `json:"legacy_tls_version,omitempty"`
	// HSTS is the Strict-Transport-Security header of a HEAD / response ("" if absent).
	HSTS        string `json:"hsts,omitempty"`
	HSTSMaxAge  int64  `json:"hsts_max_age,omitempty"`
	HSTSChecked bool   `json:"hsts_checked"`
	HSTSError   string `json:"hsts_error,omitempty"`
	CertError   string `json:"cert_error,omitempty"`
	// ClientCertRequested is set when the server asked for a client certificate
	// (typical of PSD2/open-banking API gateways). We never send one, so such hosts
	// may refuse both handshakes; the request itself is still informative.
	ClientCertRequested bool   `json:"client_cert_requested,omitempty"`
	Error               string `json:"error,omitempty"`
}

// Options controls one probe.
type Options struct {
	Timeout  time.Duration
	SkipHSTS bool           // do not send the HEAD request
	Roots    *x509.CertPool // nil = system roots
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
	st := c.ConnectionState()
	r.TLSVersion = versionName(st.Version)
	if len(st.PeerCertificates) > 0 {
		leaf := st.PeerCertificates[0]
		r.CertSigAlg = leaf.SignatureAlgorithm.String()
		r.CertKey = keyName(leaf)
		r.CertIssuer = leaf.Issuer.CommonName
		r.CertExpires = leaf.NotAfter.UTC().Format("2006-01-02")
		r.CertIssued = leaf.NotBefore.UTC().Format("2006-01-02")
		r.CertDays = int(leaf.NotAfter.Sub(leaf.NotBefore).Hours() / 24)
	}
	if !o.SkipHSTS {
		r.HSTSChecked = true
		r.HSTS, r.HSTSMaxAge, r.HSTSError = hsts(c, serverName, o.Timeout)
	}
	c.Close()

	legacy := &tls.Config{
		ServerName:         serverName,
		InsecureSkipVerify: true, // only the protocol version is recorded here
		MinVersion:         tls.VersionTLS10,
		MaxVersion:         tls.VersionTLS11,
		GetClientCertificate: func(*tls.CertificateRequestInfo) (*tls.Certificate, error) {
			return &tls.Certificate{}, nil
		},
	}
	if lc, err := dial(ctx, addr, legacy, o.Timeout); err == nil {
		r.LegacyTLS, r.LegacyVersion = true, versionName(lc.ConnectionState().Version)
		lc.Close()
	}
	return r
}

// hsts sends one HEAD request for "/" on an open connection and returns the
// Strict-Transport-Security header and its max-age. Redirects are not followed.
func hsts(c *tls.Conn, host string, timeout time.Duration) (string, int64, string) {
	_ = c.SetDeadline(time.Now().Add(timeout))
	req := "HEAD / HTTP/1.1\r\nHost: " + host + "\r\nUser-Agent: pq-council-tlsprobe (+https://pqcouncil.com/method.html)\r\nConnection: close\r\n\r\n"
	if _, err := c.Write([]byte(req)); err != nil {
		return "", 0, err.Error()
	}
	resp, err := http.ReadResponse(bufio.NewReader(c), &http.Request{Method: "HEAD"})
	if err != nil {
		return "", 0, err.Error()
	}
	resp.Body.Close()
	v := strings.TrimSpace(resp.Header.Get("Strict-Transport-Security"))
	return v, maxAge(v), ""
}

// maxAge parses the max-age directive of an HSTS header (0 if missing or invalid).
func maxAge(v string) int64 {
	for _, d := range strings.Split(v, ";") {
		k, val, ok := strings.Cut(strings.TrimSpace(d), "=")
		if ok && strings.EqualFold(strings.TrimSpace(k), "max-age") {
			n, err := strconv.ParseInt(strings.Trim(strings.TrimSpace(val), `"`), 10, 64)
			if err == nil {
				return n
			}
		}
	}
	return 0
}
