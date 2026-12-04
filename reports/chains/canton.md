# Post-quantum crypto inventory: Canton and Splice (participant, sequencer, mediator; Canton Coin apps)

- **Revisions:** canton `3694e3fb1cbb003008975ad4084381003e6e1af9`, splice `e5cbf85bad3898e5a3cc6bd4d1f12e80adc7eecd`
- **Profile:** canton
- **Source files scanned:** 7351
- **Findings:** 314 total, 145 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 4 | 40 | 247 |
| 🟢 Quantum-safe | 3 | 65 | 177 |
| 🔵 Post-quantum | 2 | 14 | 103 |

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
| **Node, topology and transaction-protocol signatures** | consensus | Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, RSA | 46 | Namespace keys, topology transactions, sequencer authentication, mediator verdicts and confirmation responses are signed with Ed25519 or ECDSA (P-256, P-384, secp256k1). A Shor-capable attacker holding a namespace or node public key could forge topology changes (new keys, party-to-participant mappings) or protocol messages for that node. | ML-DSA-65 signing keys exist in the codebase as an experimental, opt-in scheme. Operators would need it stable, enabled on the synchronizer, and then rotate namespace and node signing keys through topology transactions. |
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
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 27 | 167 | ML-DSA, ML-KEM |
| Ed25519 signatures | 🔴 Shor-broken | signature | 25 | 46 | ML-DSA, SLH-DSA, FN-DSA |
| RSA | 🔴 Shor-broken | signature | 8 | 30 | ML-DSA, ML-KEM |
| Elliptic-curve VRF (ECVRF) | 🔴 Shor-broken | consensus-randomness | 2 | 4 | PQ VRF (research) |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 22 | 116 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 45 | 60 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 1 | 1 | — |
| ML-DSA (Dilithium) | 🔵 Post-quantum | signature | 14 | 103 | — |
| Hash-based signatures (SLH-DSA/SPHINCS+, XMSS, LMS, Winternitz) | 🔵 Post-quantum | signature | 1 | 0 | — |

**Notes**

- *ML-DSA (Dilithium):* Structured lattice; see ML-KEM note. Pair with SLH-DSA as a conservative fallback.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 255 |
| consensus | 137 |
| other | 61 |
| rpc-api | 28 |
| p2p-transport | 12 |
| wallet | 8 |
| example | 2 |
| core-crypto | 1 |

## Call sites to migrate (top 40 of 56, by layer priority)

- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/Signing.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 254, 718, 988, 992, 999, 1003, 1043, 1045, 1084, 1086, 1136, 1139 …
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/kms/driver/v1/KmsDriverSpecsConverter.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 20, 21, 28, 29, 37, 38, 46, 55, 56, 66, 67, 76 …
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/kms/gcp/GcpKms.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 381, 383, 395, 405, 416, 417, 642, 644, 658, 666, 768, 769 …
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/kms/aws/AwsKms.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 297, 299, 313, 315, 325, 335, 344, 345, 602, 603, 612, 613
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/Signing.scala` · Ed25519 signatures · consensus · lines 257, 721, 981, 1120, 1121, 1129, 1203, 1222
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JcePrivateCrypto.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 151, 153, 430, 431, 432, 433, 451, 452
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JceJwks.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 57, 58, 64, 82, 86, 104
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JcePureCrypto.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 275, 356, 489, 544, 586, 626
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/CryptoKeyValidation.scala` · Ed25519 signatures · consensus · lines 20, 131, 162, 168
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JceJavaKeyConverter.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 60, 67, 108, 116
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JceJwks.scala` · Ed25519 signatures · consensus · lines 121, 128, 138, 140
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JcePrivateCrypto.scala` · RSA · consensus · lines 31, 249, 372, 386
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/CryptoKeyValidation.scala` · RSA · consensus · lines 23, 301, 330
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JcePrivateCrypto.scala` · Ed25519 signatures · consensus · lines 25, 173, 299
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/CryptoKeyValidation.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 248, 252
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/kms/aws/AwsKms.scala` · Ed25519 signatures · consensus · lines 311, 614
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/kms/driver/v1/KmsDriverSpecsConverter.scala` · Ed25519 signatures · consensus · lines 19, 54
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/kms/gcp/GcpKms.scala` · Ed25519 signatures · consensus · lines 673, 780
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JcePureCrypto.scala` · Ed25519 signatures · consensus · lines 269, 350
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JcePureCrypto.scala` · RSA · consensus · lines 501, 679
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/verifier/SyncCryptoVerifier.scala` · Ed25519 signatures · consensus · lines 20, 90
- `splice/apps/sv/src/main/scala/org/lfdecentralizedtrust/splice/sv/util/SvOnboardingToken.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 56, 76
- `splice/apps/sv/src/main/scala/org/lfdecentralizedtrust/splice/sv/util/SvUtil.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 278, 284
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/provider/jce/JceSecurityProvider.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 12
- `canton/community/ledger/ledger-api-core/src/main/scala/com/digitalasset/canton/ledger/api/auth/PartyJWTAuthService.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · wallet · lines 235, 248
- `canton/community/ledger/ledger-api-core/src/main/scala/com/digitalasset/canton/ledger/api/validation/CryptoValidator.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · wallet · lines 72, 74
- `canton/community/ledger/ledger-api-tools/src/main/scala/com/digitalasset/canton/ledger/api/auth/Main.scala` · RSA · wallet · lines 20, 68
- `canton/community/ledger/ledger-api-core/src/main/scala/com/digitalasset/canton/ledger/api/auth/PartyJWTAuthService.scala` · Ed25519 signatures · wallet · lines 222
- `canton/community/ledger/ledger-api-core/src/main/scala/com/digitalasset/canton/ledger/api/validation/CryptoValidator.scala` · Ed25519 signatures · wallet · lines 70
- `canton/community/base/src/main/scala/com/digitalasset/canton/crypto/Encryption.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · p2p-transport · lines 291, 296, 320, 351, 353, 385, 389, 420, 711, 722, 864, 875
- `canton/community/ledger-test-tool/src/main/scala/com/daml/ledger/api/testtool/infrastructure/ExternalPartyKeySpec.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · rpc-api · lines 39, 40, 49, 59, 60, 69, 90, 105, 106
- `canton/community/kms-driver-api/src/main/scala/com/digitalasset/canton/crypto/kms/driver/api/v1/KmsDriverSpecs.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · rpc-api · lines 18, 23, 41, 46, 55, 68
- `canton/community/app-base/src/main/scala/com/digitalasset/canton/admin/api/client/data/crypto/Signing.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · rpc-api · lines 40, 44, 73, 77
- `canton/community/app-base/src/main/scala/com/digitalasset/canton/admin/api/client/data/crypto/Encryption.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · rpc-api · lines 36, 57
- `canton/community/app-base/src/main/scala/com/digitalasset/canton/admin/api/client/data/crypto/Signing.scala` · Ed25519 signatures · rpc-api · lines 69, 70
- `canton/community/ledger-test-tool/src/main/scala/com/daml/ledger/api/testtool/infrastructure/ExternalPartyAllocationHelper.scala` · Ed25519 signatures · rpc-api · lines 19, 46
- `canton/community/ledger-test-tool/src/main/scala/com/daml/ledger/api/testtool/infrastructure/ExternalPartyKeySpec.scala` · Ed25519 signatures · rpc-api · lines 26, 29
- `canton/community/kms-driver-api/src/main/scala/com/digitalasset/canton/crypto/kms/driver/api/v1/KmsDriverSpecs.scala` · Ed25519 signatures · rpc-api · lines 36
- `canton/community/aws-kms-driver/src/main/scala/com/digitalasset/canton/crypto/kms/driver/v1/aws/AwsKmsDriver.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · core-crypto · lines 212
- `canton/community/base/src/main/scala/com/digitalasset/canton/config/CryptoProvider.scala` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · other · lines 60, 61, 72, 73, 81, 84, 91, 94, 165, 169, 170, 177 …

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Canton Coin Super Validator onboarding and governance (Splice), Externally signed transactions (wallet parties), Node, topology and transaction-protocol signatures)
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
