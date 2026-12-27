package main

import (
	"context"
	"crypto/tls"
	"crypto/x509"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func server(t *testing.T, curves []tls.CurveID, maxVer uint16) (*httptest.Server, *x509.CertPool) {
	t.Helper()
	s := httptest.NewUnstartedServer(http.HandlerFunc(func(http.ResponseWriter, *http.Request) {}))
	s.TLS = &tls.Config{CurvePreferences: curves, MaxVersion: maxVer}
	s.StartTLS()
	t.Cleanup(s.Close)
	pool := x509.NewCertPool()
	pool.AddCert(s.Certificate())
	return s, pool
}

func addr(s *httptest.Server) string { return strings.TrimPrefix(s.URL, "https://") }

func TestHybridServer(t *testing.T) {
	s, pool := server(t, nil, 0) // Go 1.24 servers enable X25519MLKEM768 by default
	r := Probe(context.Background(), "example.com", addr(s), Options{Timeout: 5 * time.Second, Roots: pool})
	if !r.Hybrid || r.HybridGroup != HybridGroup {
		t.Fatalf("want hybrid, got %+v", r)
	}
	if r.TLSVersion != "TLS 1.3" || r.CertKey == "" || r.CertSigAlg == "" || r.Error != "" || r.CertError != "" {
		t.Fatalf("unexpected result %+v", r)
	}
}

func TestClassicalServer(t *testing.T) {
	s, pool := server(t, []tls.CurveID{tls.X25519, tls.CurveP256}, 0)
	r := Probe(context.Background(), "example.com", addr(s), Options{Timeout: 5 * time.Second, Roots: pool})
	if r.Hybrid || r.HybridError == "" {
		t.Fatalf("want classical with a hybrid error, got %+v", r)
	}
	if r.TLSVersion != "TLS 1.3" || r.Error != "" {
		t.Fatalf("classical handshake should still succeed: %+v", r)
	}
}

func TestTLS12OnlyServer(t *testing.T) {
	s, pool := server(t, nil, tls.VersionTLS12)
	r := Probe(context.Background(), "example.com", addr(s), Options{Timeout: 5 * time.Second, Roots: pool})
	if r.Hybrid || r.TLSVersion != "TLS 1.2" {
		t.Fatalf("want classical TLS 1.2, got %+v", r)
	}
}

func TestUntrustedCertStillReadsCertificate(t *testing.T) {
	s, _ := server(t, nil, 0)
	r := Probe(context.Background(), "example.com", addr(s), Options{Timeout: 5 * time.Second, Roots: x509.NewCertPool()})
	if !r.Hybrid || r.CertError == "" || r.CertKey == "" {
		t.Fatalf("want hybrid with a certificate error and certificate details, got %+v", r)
	}
}

func TestUnreachable(t *testing.T) {
	r := Probe(context.Background(), "example.com", "127.0.0.1:1", Options{Timeout: time.Second})
	if r.Hybrid || r.Error == "" {
		t.Fatalf("want an error, got %+v", r)
	}
}

func TestClientCertRequiredServer(t *testing.T) {
	s := httptest.NewUnstartedServer(http.HandlerFunc(func(http.ResponseWriter, *http.Request) {}))
	s.TLS = &tls.Config{ClientAuth: tls.RequireAnyClientCert}
	s.StartTLS()
	t.Cleanup(s.Close)
	pool := x509.NewCertPool()
	pool.AddCert(s.Certificate())
	r := Probe(context.Background(), "example.com", addr(s), Options{Timeout: 5 * time.Second, Roots: pool})
	if !r.ClientCertRequested {
		t.Fatalf("want client_cert_requested, got %+v", r)
	}
	if !r.Hybrid {
		t.Fatalf("a TLS 1.3 certificate request proves the hybrid group was negotiated: %+v", r)
	}
}

func TestClassicalServerRequestingClientCert(t *testing.T) {
	s := httptest.NewUnstartedServer(http.HandlerFunc(func(http.ResponseWriter, *http.Request) {}))
	s.TLS = &tls.Config{ClientAuth: tls.RequireAnyClientCert, CurvePreferences: []tls.CurveID{tls.X25519}}
	s.StartTLS()
	t.Cleanup(s.Close)
	pool := x509.NewCertPool()
	pool.AddCert(s.Certificate())
	r := Probe(context.Background(), "example.com", addr(s), Options{Timeout: 5 * time.Second, Roots: pool})
	if r.Hybrid || !r.ClientCertRequested {
		t.Fatalf("want classical with client_cert_requested, got %+v", r)
	}
}

func TestHSTSAndValidityAreRecorded(t *testing.T) {
	s := httptest.NewUnstartedServer(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
	}))
	s.StartTLS()
	t.Cleanup(s.Close)
	pool := x509.NewCertPool()
	pool.AddCert(s.Certificate())
	r := Probe(context.Background(), "example.com", addr(s), Options{Timeout: 5 * time.Second, Roots: pool})
	if !r.HSTSChecked || r.HSTSMaxAge != 31536000 || r.HSTSError != "" {
		t.Fatalf("want HSTS max-age 31536000, got %+v", r)
	}
	if r.CertIssued == "" || r.CertDays <= 0 {
		t.Fatalf("want validity period, got %+v", r)
	}
	if r.LegacyTLS {
		t.Fatalf("Go test servers refuse TLS 1.1: %+v", r)
	}
}

func TestNoHSTSHeaderAndSkip(t *testing.T) {
	s, pool := server(t, nil, 0)
	r := Probe(context.Background(), "example.com", addr(s), Options{Timeout: 5 * time.Second, Roots: pool})
	if !r.HSTSChecked || r.HSTS != "" || r.HSTSMaxAge != 0 {
		t.Fatalf("want no HSTS, got %+v", r)
	}
	r = Probe(context.Background(), "example.com", addr(s), Options{Timeout: 5 * time.Second, Roots: pool, SkipHSTS: true})
	if r.HSTSChecked {
		t.Fatalf("SkipHSTS must not send a request: %+v", r)
	}
}

func TestLegacyServerIsFlagged(t *testing.T) {
	s, pool := server(t, nil, tls.VersionTLS11)
	s.TLS.MinVersion = tls.VersionTLS10
	r := Probe(context.Background(), "example.com", addr(s), Options{Timeout: 5 * time.Second, Roots: pool})
	if !r.LegacyTLS || r.LegacyVersion != "TLS 1.1" {
		t.Fatalf("want legacy TLS 1.1 accepted, got %+v", r)
	}
}

func TestMaxAge(t *testing.T) {
	for v, want := range map[string]int64{"max-age=63072000; preload": 63072000, `max-age="300"`: 300, "includeSubDomains": 0, "": 0} {
		if got := maxAge(v); got != want {
			t.Fatalf("maxAge(%q) = %d, want %d", v, got, want)
		}
	}
}
