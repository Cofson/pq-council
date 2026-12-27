# tlsprobe

Passive TLS probe for the Institutions part of PQ Council (v2: banks and other financial institutions). See [docs/institutions-plan.md](../../docs/institutions-plan.md).

For each host it makes three ordinary TLS handshakes on port 443:

1. TLS 1.3 offering only the hybrid post-quantum group `X25519MLKEM768`. Because nothing else is offered, a completed handshake means the server negotiated that group.
2. Offering only classical groups (X25519, P-256, P-384), to record the TLS version and the leaf certificate's signature and key algorithms, issue and expiry dates and lifetime.
3. Allowing only TLS 1.0 and 1.1, to record whether the host still accepts protocol versions that browsers have retired (security track V3.4).

On the classical connection it sends one `HEAD /` request to read the `Strict-Transport-Security` header. It follows no redirects, reads no body and identifies itself in the User-Agent. `-no-hsts` turns this request off, leaving handshakes only.

If the certificate does not verify, the error is recorded and the certificate is read from a second ordinary handshake without verification. Each host gets its handshakes one after another; `-parallel N` (default 1) only spreads different hosts over N workers. Output keeps the input order.

```
cd tools/tlsprobe
go test ./...
go run . www.cloudflare.com www.google.com
go run . -f hosts.txt -timeout 10s -parallel 8 > tls-probe.json
```

Output: a JSON array with `host`, `hybrid`, `hybrid_group`, `hybrid_error`, `tls_version`, `cert_signature_algorithm`, `cert_public_key`, `cert_issuer`, `cert_not_before`, `cert_not_after`, `cert_validity_days`, `legacy_tls`, `legacy_tls_version`, `hsts_checked`, `hsts`, `hsts_max_age`, `hsts_error`, `cert_error`, `error`, `probed_at`.

Limits: only `X25519MLKEM768` is offered (the group browsers use; PostQuantumSecurity.org's scanner also offers `SecP256r1MLKEM768` and `SecP384r1MLKEM1024`), one IP per host as resolved by the system, and no mobile-app or internal endpoints.
