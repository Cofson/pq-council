# Post-quantum crypto inventory: Internet Computer (dfinity/ic)

- **Revision:** `971368070b089d8c75394d5140aec27a3ab5c40e`
- **Profile:** ic
- **Source files scanned:** 4275
- **Findings:** 720 total, 516 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 9 | 233 | 1386 |
| 🟢 Quantum-safe | 4 | 164 | 537 |
| ⚪ Non-security | 1 | 1 | 0 |

## PQ readiness: 48/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| migration plan: proposal | +8 |

Migration plan reference: https://github.com/dfinity/ic/pull/12460

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Ingress message signatures (Ed25519, ECDSA k1/r1, canister signatures, WebAuthn)** | consensus | BIP340 Schnorr over secp256k1, BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Pedersen commitments and Bulletproofs (confidential amounts), RSA | 37 | User principals are derived from public keys (Internet Identity uses canister signatures backed by the subnet's BLS key). A quantum attacker could sign ingress messages for any principal whose key is known. | DFINITY started a series of changes on 10 December 2026 that lets clients sign ingress messages and delegations with ML-DSA-65 (FIPS 204): an algorithm ID first, then a verifier built on RustCrypto's ml-dsa, RFC 9881 public keys and ingress-validator support. Internet Identity and canister signatures still need their own path. |
| **Subnet threshold keys (NIDKG / threshold BLS, chain-key ECDSA and Schnorr)** | consensus | BIP340 Schnorr over secp256k1, BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Pedersen commitments and Bulletproofs (confidential amounts), RSA, X25519 / Curve25519 (key exchange, curve operations) | 180 | Each subnet certifies state with a threshold BLS key; chain-key ECDSA and Schnorr let canisters hold Bitcoin and Ethereum keys. Breaking the subnet key forges certified state, and breaking chain keys exposes the funds canisters control on other chains, on top of those chains' own exposure. | PQ threshold signatures and DKG (open research for practical threshold PQ schemes). |
| **NNS / SNS governance and ledgers** | wallet | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, X25519 / Curve25519 (key exchange, curve operations) | 60 | Neurons and ledger accounts are controlled by the same signature schemes as ingress messages. | Follows the ingress signature migration. |
| **Node-to-node TLS (Ed25519 node keys)** | p2p-transport | Ed25519 signatures | 1 | Nodes authenticate with Ed25519 TLS certificates; identities could be forged and traffic decrypted later. | Hybrid ML-KEM TLS and PQ node keys. |

## What users can do now

- Assets held through chain-key canisters carry both ICP's and the target chain's exposure.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Ed25519 signatures | 🔴 Shor-broken | signature | 163 | 824 | ML-DSA, SLH-DSA, FN-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 40 | 152 | ML-DSA, SLH-DSA, FN-DSA |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 64 | 135 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 32 | 107 | ML-DSA, ML-KEM |
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 24 | 101 | lattice-based commitments, STARK range proofs (research) |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 5 | 26 | X25519MLKEM768 hybrid, ML-KEM |
| BIP340 Schnorr over secp256k1 | 🔴 Shor-broken | signature | 11 | 22 | ML-DSA, SLH-DSA, FN-DSA |
| RSA | 🔴 Shor-broken | signature | 8 | 14 | ML-DSA, ML-KEM |
| Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) | 🔴 Shor-broken | privacy | 1 | 5 | STARK/FRI-based shielded protocols |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 105 | 364 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 39 | 136 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 17 | 21 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 6 | 16 | — |
| SipHash | ⚪ Non-security | dos-protection | 1 | 0 | — |

**Notes**

- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas):* Halo2 uses inner-product-argument commitments over Pallas/Vesta (no trusted setup, but discrete-log based). Shor breaks proof soundness and RedPallas spend-authorisation signatures.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 1030 |
| test | 413 |
| wallet | 242 |
| other | 101 |
| bench | 45 |
| core-crypto | 13 |
| example | 4 |
| p2p-transport | 0 |

## Call sites to migrate (top 40 of 325, by layer priority)

- `rs/crypto/internal/crypto_lib/threshold_sig/canister_threshold_sig/src/utils/group.rs` · Ed25519 signatures · consensus · lines 13, 28, 40, 59, 68, 90, 98, 107, 118, 128, 139, 158 …
- `rs/crypto/internal/crypto_service_provider/src/types/tests.rs` · Ed25519 signatures · consensus · lines 3, 28, 35, 38, 53, 54, 57, 127, 128, 130, 184, 187 …
- `rs/crypto/internal/crypto_lib/threshold_sig/canister_threshold_sig/src/utils/group.rs` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 15, 127, 138, 382, 405, 475, 487, 496, 711, 731, 740, 762 …
- `rs/crypto/internal/crypto_lib/threshold_sig/canister_threshold_sig/src/utils/group/ed25519.rs` · X25519 / Curve25519 (key exchange, curve operations) · consensus · lines 1, 64, 117, 164, 172, 182, 204, 211, 216, 221, 303, 318 …
- `rs/crypto/internal/crypto_lib/threshold_sig/canister_threshold_sig/src/utils/poly.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 287, 332, 337, 362, 381, 394, 466, 470, 505, 523, 535, 542 …
- `rs/crypto/internal/crypto_service_provider/src/signer/tests.rs` · Ed25519 signatures · consensus · lines 3, 16, 46, 64, 87, 110, 131, 345, 355, 369, 383, 397 …
- `rs/canister_client/sender/src/lib.rs` · Ed25519 signatures · consensus · lines 28, 33, 46, 59, 80, 90, 91, 130, 134, 135, 161, 162 …
- `rs/crypto/internal/crypto_service_provider/src/imported_test_utils/ed25519.rs` · Ed25519 signatures · consensus · lines 4, 8, 11, 12, 13, 15, 18, 19, 20, 22, 25, 26 …
- `rs/crypto/internal/crypto_service_provider/src/types/conversions/tests.rs` · Ed25519 signatures · consensus · lines 16, 17, 40, 47, 53, 56, 81, 82, 87, 88, 89, 95 …
- `rs/crypto/src/sign/basic_sig/tests.rs` · Ed25519 signatures · consensus · lines 56, 76, 79, 87, 101, 104, 115, 159, 179, 181, 200, 418 …
- `rs/validator/http_request_test_utils/src/tests.rs` · Ed25519 signatures · consensus · lines 3, 12, 18, 19, 20, 35, 46, 57, 58, 60, 75, 82 …
- `rs/crypto/internal/crypto_lib/threshold_sig/canister_threshold_sig/src/idkg/transcript.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 202, 235, 245, 268, 318, 335, 397, 403, 415, 603, 608, 616 …
- `rs/crypto/internal/crypto_service_provider/src/types/conversions.rs` · Ed25519 signatures · consensus · lines 9, 28, 43, 45, 67, 69, 71, 76, 175, 203, 222, 223 …
- `rs/crypto/test_utils/tls/src/x509_certificates.rs` · Ed25519 signatures · consensus · lines 27, 40, 41, 44, 61, 78, 86, 93, 96, 99, 108, 125 …
- `rs/validator/src/ingress_validation/tests.rs` · Ed25519 signatures · consensus · lines 4, 28, 47, 78, 110, 116, 182, 188, 254, 260, 320, 326 …
- `rs/types/types/src/crypto/threshold_sig.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 6, 8, 27, 31, 68, 69, 70, 74, 77, 95, 108, 114 …
- `rs/crypto/internal/crypto_lib/basic_sig/ed25519/src/api/tests.rs` · Ed25519 signatures · consensus · lines 65, 129, 135, 172, 223, 224, 225, 231, 285, 315, 394, 405
- `rs/crypto/internal/crypto_lib/threshold_sig/canister_threshold_sig/src/signing/eddsa.rs` · Ed25519 signatures · consensus · lines 13, 28, 79, 89, 144, 191, 226, 228, 254, 310, 348, 355
- `rs/crypto/internal/crypto_service_provider/src/types/test_utils.rs` · Ed25519 signatures · consensus · lines 4, 53, 55, 61, 63, 82, 240, 241, 254, 255, 264, 265
- `rs/crypto/internal/crypto_lib/threshold_sig/canister_threshold_sig/src/idkg/dealings.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 65, 72, 75, 76, 152, 364, 388, 416, 433, 437, 476
- `rs/crypto/internal/crypto_lib/threshold_sig/canister_threshold_sig/src/signing/ecdsa.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 112, 119, 122, 130, 133, 200, 201, 209, 210, 319, 325
- `rs/crypto/internal/crypto_service_provider/src/types.rs` · Ed25519 signatures · consensus · lines 12, 56, 83, 118, 135, 137, 166, 179, 224, 226, 236
- `rs/crypto/internal/crypto_service_provider/src/vault/local_csp_vault/basic_sig/tests.rs` · Ed25519 signatures · consensus · lines 3, 18, 20, 40, 205, 239, 262, 300, 323, 326, 337
- `rs/types/types/src/crypto/tests.rs` · Ed25519 signatures · consensus · lines 17, 51, 80, 176, 219, 220, 296, 301, 306, 348, 355
- `rs/crypto/internal/crypto_lib/threshold_sig/canister_threshold_sig/test_utils/src/lib.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 2, 27, 28, 288, 340, 428, 454, 490, 496, 508
- `rs/crypto/standalone-sig-verifier/src/sign_utils.rs` · Ed25519 signatures · consensus · lines 4, 18, 23, 31, 52, 56, 62, 63, 145, 148
- `rs/consensus/idkg/src/payload_builder/pre_signatures.rs` · Ed25519 signatures · consensus · lines 766, 787, 809, 831, 859, 1094, 1128, 1183, 1215
- `rs/crypto/internal/crypto_service_provider/src/key_id/tests.rs` · Ed25519 signatures · consensus · lines 12, 13, 14, 107, 161, 165, 169, 219, 223
- `rs/crypto/internal/crypto_service_provider/src/public_key_store/proto_pubkey_store/tests.rs` · Ed25519 signatures · consensus · lines 156, 574, 584, 833, 834, 835, 836, 837, 1005
- `rs/crypto/internal/crypto_service_provider/src/secret_key_store/proto_store/tests.rs` · Ed25519 signatures · consensus · lines 10, 288, 402, 436, 470, 502, 1423, 1548, 1554
- `rs/crypto/internal/logmon/src/metrics.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 3, 4, 5, 632, 635, 638, 781, 793, 805
- `rs/crypto/internal/test_vectors/src/ed25519.rs` · Ed25519 signatures · consensus · lines 5, 7, 14, 21, 28, 35, 42, 49, 61
- `rs/crypto/src/common/test_utils/basic_sig.rs` · Ed25519 signatures · consensus · lines 6, 20, 22, 23, 26, 32, 33, 34, 37
- `rs/types/management_canister_types/src/lib.rs` · Ed25519 signatures · consensus · lines 3164, 3165, 3174, 3186, 3197, 3218, 5568, 5763, 5796
- `rs/crypto/internal/crypto_lib/basic_sig/cose/src/lib.rs` · Ed25519 signatures · consensus · lines 14, 184, 196, 202, 206, 209, 249, 258
- `rs/crypto/internal/crypto_lib/threshold_sig/canister_threshold_sig/src/idkg/zk.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 44, 55, 56, 63, 124, 128, 187, 188
- `rs/validator/src/webauthn.rs` · Ed25519 signatures · consensus · lines 60, 67, 78, 301, 327, 373, 448, 565
- `rs/crypto/internal/crypto_lib/threshold_sig/canister_threshold_sig/src/domain_sep.rs` · ECDSA over secp256k1 · consensus · lines 46, 53, 68, 83, 133, 140, 147
- `rs/crypto/internal/crypto_lib/threshold_sig/canister_threshold_sig/src/lib.rs` · Ed25519 signatures · consensus · lines 247, 256, 266, 275, 284, 1386, 1387
- `rs/crypto/internal/crypto_service_provider/src/signer/tests.rs` · ECDSA over secp256k1 · consensus · lines 254, 268, 280, 293, 305, 317, 326

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: , Ingress message signatures (Ed25519, ECDSA k1/r1, canister signatures, WebAuthn), NNS / SNS governance and ledgers)
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Aggregated consensus signatures (BLS)** (found in: , Ingress message signatures (Ed25519, ECDSA k1/r1, canister signatures, WebAuthn), Subnet threshold keys (NIDKG / threshold BLS, chain-key ECDSA and Schnorr))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Shielded and confidential transactions** (found in: Subnet threshold keys (NIDKG / threshold BLS, chain-key ECDSA and Schnorr))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
