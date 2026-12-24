# Post-quantum crypto inventory: Canton and Splice (participant, sequencer, mediator; Canton Coin apps)

- **Revisions:** canton `b2faf0559f2781ec39cca9b3c4769027d5e9af08`, splice `e5cbf85bad3898e5a3cc6bd4d1f12e80adc7eecd`
- **Profile:** canton
- **Source files scanned:** 7512
- **Findings:** 359 total, 161 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 4 | 41 | 251 |
| 🟢 Quantum-safe | 3 | 67 | 186 |
| 🔵 Post-quantum | 3 | 26 | 163 |

## PQ readiness: 58/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| post-quantum primitives present in production code | +10 |
| migration plan: proposal | +8 |

Migration plan reference: https://github.com/digital-asset/canton/blob/main/release-notes/3.6.1.md

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Encryption of transaction views to participants** | p2p-transport | NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 1 | Views are encrypted with ECIES on P-256 or RSA-OAEP. Ciphertexts pass through the sequencer, so recorded traffic could be decrypted later by a quantum attacker (harvest now, decrypt later). This affects privacy, not who can move assets. | A PQ or hybrid KEM (for example ML-KEM) for view encryption; none is in the codebase yet. |
| **Node, topology and transaction-protocol signatures** | consensus | Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, RSA | 48 | Namespace keys, topology transactions, sequencer authentication, mediator verdicts and confirmation responses are signed with Ed25519 or ECDSA (P-256, P-384, secp256k1). A Shor-capable attacker holding a namespace or node public key could forge topology changes (new keys, party-to-participant mappings) or protocol messages for that node. | ML-DSA-65 signing keys exist in the codebase as an experimental, opt-in scheme. Operators would need it stable, enabled on the synchronizer, and then rotate namespace and node signing keys through topology transactions. |
| **Externally signed transactions (wallet parties)** | wallet | Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, RSA | 11 | External parties sign transaction hashes with their own keys through the interactive submission service, using the same Ed25519/ECDSA set. A recovered key lets an attacker authorise any transaction for that party. | Accept ML-DSA keys for external parties once the scheme leaves experimental status, then have parties rotate keys. |
| **Canton Coin Super Validator onboarding and governance (Splice)** | consensus | NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 2 | Super Validators run the Global Synchronizer and govern Canton Coin. A new SV proves control of an approved key by signing an onboarding token with ECDSA on P-256 (JWT ES256). Someone who could recover an approved SV candidate's private key from its public key could onboard in its place; SV node keys are Canton keys and share the exposure above. | Accept a PQ signature for SV onboarding tokens and move SV namespace and node keys to ML-DSA once Canton enables it. |
| **Canton Coin validators and wallets (Splice)** | wallet | Ed25519 signatures | 1 | Validators host Canton Coin parties. Externally signed parties use Ed25519 or ECDSA keys through Canton's interactive submission, so a recovered key lets an attacker transfer that party's coins. | Rotate party keys to ML-DSA once Canton supports it outside experimental mode. |

## What users can do now

- Treat Canton privacy as time-limited against a future quantum attacker when the transaction data must stay confidential for many years.
- Node operators should track the ML-DSA status in Canton release notes and plan namespace-key rotation.
- Keep namespace root keys offline or in a KMS so a rotation can be signed without exposing them.
- Wallet users should expect a key rotation for their party once PQ keys are supported.
- Canton Coin holders with externally signed parties should plan a party key rotation when PQ keys are available.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 27 | 171 | ML-DSA, ML-KEM |
| Ed25519 signatures | 🔴 Shor-broken | signature | 26 | 46 | ML-DSA, SLH-DSA, FN-DSA |
| RSA | 🔴 Shor-broken | signature | 8 | 30 | ML-DSA, ML-KEM |
| Elliptic-curve VRF (ECVRF) | 🔴 Shor-broken | consensus-randomness | 2 | 4 | PQ VRF (research) |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 22 | 117 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 47 | 68 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 1 | 1 | — |
| ML-DSA (Dilithium) | 🔵 Post-quantum | signature | 26 | 163 | — |
| ML-KEM (Kyber) | 🔵 Post-quantum | key-exchange | 1 | 0 | — |
| Hash-based signatures (SLH-DSA/SPHINCS+, XMSS, LMS, Winternitz) | 🔵 Post-quantum | signature | 1 | 0 | — |

**Notes**

- *ML-DSA (Dilithium):* Structured lattice; see ML-KEM note. Pair with SLH-DSA as a conservative fallback.
- *ML-KEM (Kyber):* Structured (module) lattice. Nov 2026 research lowered long-term confidence in structured lattices; deploy as a hybrid with ECDH and keep crypto agility.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 297 |
| consensus | 137 |
| other | 62 |
| rpc-api | 28 |
| p2p-transport | 12 |
| wallet | 11 |
| example | 5 |
| core-crypto | 1 |

## Call sites to migrate (top 40 of 56, by layer priority)

- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/Signing.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 258, 743, 1015, 1019, 1027, 1031, 1071, 1073, 1110, 1112, 1163, 1166 …
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/kms/driver/v1/KmsDriverSpecsConverter.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 20, 21, 29, 30, 39, 40, 48, 57, 58, 67, 68, 76 …
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/kms/gcp/GcpKms.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 404, 406, 418, 428, 439, 440, 666, 668, 682, 690, 800, 801 …
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/kms/aws/AwsKms.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 292, 294, 308, 310, 320, 330, 339, 340, 606, 607, 616, 617
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/Signing.scala` · Ed25519 signatures · consensus · lines 260, 745, 1007, 1146, 1147, 1155, 1230, 1249
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JcePrivateCrypto.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 153, 155, 432, 433, 434, 435, 453, 454
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JceJwks.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 65, 66, 72, 90, 94, 112
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JcePureCrypto.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 276, 357, 490, 545, 587, 627
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/CryptoKeyValidation.scala` · Ed25519 signatures · consensus · lines 38, 158, 189, 195
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JceJavaKeyConverter.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 60, 67, 108, 116
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JceJwks.scala` · Ed25519 signatures · consensus · lines 129, 136, 146, 148
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JcePrivateCrypto.scala` · RSA · consensus · lines 33, 251, 374, 388
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/CryptoKeyValidation.scala` · RSA · consensus · lines 41, 398, 427
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JcePrivateCrypto.scala` · Ed25519 signatures · consensus · lines 27, 175, 301
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/CryptoKeyValidation.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 278, 282
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/kms/aws/AwsKms.scala` · Ed25519 signatures · consensus · lines 306, 618
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/kms/driver/v1/KmsDriverSpecsConverter.scala` · Ed25519 signatures · consensus · lines 19, 56
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/kms/gcp/GcpKms.scala` · Ed25519 signatures · consensus · lines 697, 812
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JcePureCrypto.scala` · Ed25519 signatures · consensus · lines 270, 351
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JcePureCrypto.scala` · RSA · consensus · lines 502, 682
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/verifier/SyncCryptoVerifier.scala` · Ed25519 signatures · consensus · lines 21, 93
- `splice/apps/sv/src/main/scala/org/lfdecentralizedtrust/splice/sv/util/SvOnboardingToken.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 56, 76
- `splice/apps/sv/src/main/scala/org/lfdecentralizedtrust/splice/sv/util/SvUtil.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 278, 284
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JceSecurityProvider.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 12
- `canton/community/ledger/ledger-api-core/src/main/scala/com/digitalasset/canton/ledger/api/auth/PartyJWTAuthService.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · wallet · lines 237, 238, 251, 252, 265
- `canton/community/ledger/ledger-api-core/src/main/scala/com/digitalasset/canton/ledger/api/validation/CryptoValidator.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · wallet · lines 72, 74
- `canton/community/ledger/ledger-api-tools/src/main/scala/com/digitalasset/canton/ledger/api/auth/Main.scala` · RSA · wallet · lines 20, 68
- `canton/community/ledger/ledger-api-core/src/main/scala/com/digitalasset/canton/ledger/api/auth/PartyJWTAuthService.scala` · Ed25519 signatures · wallet · lines 223
- `canton/community/ledger/ledger-api-core/src/main/scala/com/digitalasset/canton/ledger/api/validation/CryptoValidator.scala` · Ed25519 signatures · wallet · lines 70
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/Encryption.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · p2p-transport · lines 305, 310, 336, 367, 369, 401, 405, 438, 752, 763, 918, 929
- `canton/community/ledger-test-tool/src/main/scala/com/daml/ledger/api/testtool/infrastructure/ExternalPartyKeySpec.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · rpc-api · lines 43, 44, 53, 63, 64, 73, 94, 128, 129
- `canton/community/kms-driver-api/src/main/scala/com/digitalasset/canton/crypto/kms/driver/api/v1/KmsDriverSpecs.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · rpc-api · lines 18, 23, 46, 51, 63, 76
- `canton/community/app-base/src/main/scala/com/digitalasset/canton/admin/api/client/data/crypto/Signing.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · rpc-api · lines 40, 44, 73, 77
- `canton/community/app-base/src/main/scala/com/digitalasset/canton/admin/api/client/data/crypto/Encryption.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · rpc-api · lines 36, 57
- `canton/community/app-base/src/main/scala/com/digitalasset/canton/admin/api/client/data/crypto/Signing.scala` · Ed25519 signatures · rpc-api · lines 69, 70
- `canton/community/ledger-test-tool/src/main/scala/com/daml/ledger/api/testtool/infrastructure/ExternalPartyAllocationHelper.scala` · Ed25519 signatures · rpc-api · lines 19, 46
- `canton/community/ledger-test-tool/src/main/scala/com/daml/ledger/api/testtool/infrastructure/ExternalPartyKeySpec.scala` · Ed25519 signatures · rpc-api · lines 30, 33
- `canton/community/kms-driver-api/src/main/scala/com/digitalasset/canton/crypto/kms/driver/api/v1/KmsDriverSpecs.scala` · Ed25519 signatures · rpc-api · lines 41
- `canton/community/aws-kms-driver/src/main/scala/com/digitalasset/canton/crypto/kms/driver/v1/aws/AwsKmsDriver.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · core-crypto · lines 217
- `canton/community/base/src/main/scala/com/digitalasset/canton/config/CryptoProvider.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · other · lines 68, 69, 80, 81, 89, 92, 99, 102, 173, 177, 178, 185 …

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Canton Coin Super Validator onboarding and governance (Splice), Externally signed transactions (wallet parties), Node, topology and transaction-protocol signatures)
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
