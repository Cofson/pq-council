# Post-quantum crypto inventory: Hiero consensus node (Hedera)

- **Revision:** `c98aa3bd856aa45e2c59a15e664c7403f402ee3c`
- **Profile:** hedera
- **Source files scanned:** 8119
- **Findings:** 522 total, 150 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 8 | 79 | 197 |
| 🟢 Quantum-safe | 2 | 52 | 127 |
| 🔵 Post-quantum | 1 | 2 | 0 |

## PQ readiness: 53/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: Account and admin keys can be replaced with an update transaction without changing the account ID | +5 |
| migration plan: proposal | +8 |

Migration plan reference: https://hedera.com/blog/post-quantum-cryptography-and-blockchain/

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Account keys and transaction signatures (Ed25519, ECDSA secp256k1)** | consensus | ECDSA over secp256k1, Ed25519 signatures | 32 | Account keys (Ed25519 or ECDSA secp256k1, including threshold and key lists) are stored in network state, so they are public. Keys can be replaced with a CryptoUpdate, which gives an in-protocol path to new keys. | Hedera's published roadmap: PQ TLS for node-to-node and client connections first, then hybrid Ed25519 + FN-DSA signing for consensus events, then PQ account signatures. A draft HIP proposes ML-DSA-87. |
| **Hashgraph consensus events (node signatures)** | consensus | ECDSA over secp256k1, Ed25519 signatures, Pedersen commitments and Bulletproofs (confidential amounts), RSA, X25519 / Curve25519 (key exchange, curve operations) | 23 | Nodes sign gossip events with node keys (RSA-3072 / SHA-384 in the platform code). Forged event signatures could inject events in another node's name. Hashing uses SHA-384, which is quantum-safe. | Hybrid classical + FN-DSA event signatures (stage 3 of Hedera's roadmap). |
| **Smart Contract Service (EVM precompiles, ECDSA accounts)** | consensus | ECDSA over secp256k1, Ed25519 signatures, KZG polynomial commitments, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 27 | The EVM exposes ecrecover, BN254, KZG and P256VERIFY like Ethereum; contracts inherit their exposure. | Follows Ethereum precompile changes plus native PQ keys. |
| **CLPR cross-ledger protocol** | consensus | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 29 | Cross-ledger proofs rely on classical signatures; forged proofs would be a bridge risk. | PQ signatures for cross-ledger proofs. |
| **Address book, roster and node administration** | wallet | ECDSA over secp256k1, Ed25519 signatures | 10 | Node keys and admin keys are managed here with the same classical schemes. | PQ node and admin keys. |

## What users can do now

- Use key lists or threshold keys you can update, and rotate to PQ keys when supported.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Ed25519 signatures | 🔴 Shor-broken | signature | 47 | 112 | ML-DSA, SLH-DSA, FN-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 31 | 58 | ML-DSA, SLH-DSA, FN-DSA |
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 6 | 13 | FRI / hash-based commitments |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 4 | 6 | ML-DSA, ML-KEM |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 3 | 4 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| RSA | 🔴 Shor-broken | signature | 2 | 3 | ML-DSA, ML-KEM |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 1 | 1 | X25519MLKEM768 hybrid, ML-KEM |
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 1 | 0 | lattice-based commitments, STARK range proofs (research) |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 47 | 112 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 6 | 15 | — |
| FN-DSA (Falcon) | 🔵 Post-quantum | signature | 2 | 0 | — |

**Notes**

- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 763 |
| consensus | 154 |
| wallet | 42 |
| bench | 8 |
| other | 1 |

## Call sites to migrate (top 40 of 75, by layer priority)

- `platform-sdk/base-crypto/src/main/java/org/hiero/base/crypto/Ed25519.java` · Ed25519 signatures · consensus · lines 10, 23, 24, 29, 37, 51, 57, 58, 64, 65, 66
- `platform-sdk/base-crypto/src/main/java/org/hiero/base/crypto/engine/EcdsaSecp256k1VerificationProvider.java` · ECDSA over secp256k1 · consensus · lines 19, 20, 22, 27, 46, 61, 63, 71, 84
- `hedera-node/hedera-file-service-impl/src/main/java/com/hedera/node/app/service/file/impl/schemas/V0490FileSchema.java` · Ed25519 signatures · consensus · lines 165, 271, 312, 363, 392, 465, 573
- `platform-sdk/base-crypto/src/timingSensitive/java/org/hiero/base/crypto/CryptographyTests.java` · Ed25519 signatures · consensus · lines 37, 92, 96, 140, 141, 166, 167
- `hedera-node/hedera-app/src/main/java/com/hedera/node/app/signature/impl/SignatureExpanderImpl.java` · ECDSA over secp256k1 · consensus · lines 4, 58, 109, 190, 192, 220
- `hedera-node/hedera-clpr-service-impl/src/main/java/com/hedera/node/app/service/clpr/impl/verifier/sei/SeiHashing.java` · Ed25519 signatures · consensus · lines 129, 130, 131, 136, 139
- `hedera-node/hedera-smart-contract-service-impl/src/main/java/com/hedera/node/app/service/contract/impl/exec/utils/KeyValueWrapper.java` · Ed25519 signatures · consensus · lines 26, 40, 45, 64, 104
- `platform-sdk/base-crypto/src/main/java/org/hiero/base/crypto/engine/CryptoEngine.java` · Ed25519 signatures · consensus · lines 40, 53, 134, 150, 173
- `platform-sdk/base-crypto/src/main/java/org/hiero/base/crypto/engine/CryptoEngine.java` · ECDSA over secp256k1 · consensus · lines 45, 54, 131, 147, 170
- `hedera-node/hapi-utils/src/main/java/com/hedera/node/app/hapi/utils/SignatureGenerator.java` · Ed25519 signatures · consensus · lines 12, 33, 34, 35
- `hedera-node/hedera-clpr-service-impl/src/main/java/com/hedera/node/app/service/clpr/impl/verifier/canton/P256Verify.java` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 29, 40, 45, 48
- `hedera-node/hedera-clpr-service-impl/src/main/java/com/hedera/node/app/service/clpr/impl/verifier/sei/SeiCometBftProofVerifier.java` · Ed25519 signatures · consensus · lines 22, 915, 916, 923
- `hedera-node/hapi-utils/src/main/java/com/hedera/node/app/hapi/utils/keys/KeyUtils.java` · Ed25519 signatures · consensus · lines 4, 313, 322
- `hedera-node/hedera-app/src/main/java/com/hedera/node/app/signature/impl/SignatureExpanderImpl.java` · Ed25519 signatures · consensus · lines 104, 186, 219
- `hedera-node/hedera-app/src/main/java/com/hedera/node/app/signature/impl/SignatureVerifierImpl.java` · ECDSA over secp256k1 · consensus · lines 4, 68, 74
- `hedera-node/hedera-schedule-service-impl/src/main/java/com/hedera/node/app/service/schedule/impl/handlers/AbstractScheduleHandler.java` · ECDSA over secp256k1 · consensus · lines 316, 325, 390
- `hedera-node/hedera-smart-contract-service-impl/src/main/java/com/hedera/node/app/service/contract/impl/exec/utils/KeyValueWrapper.java` · ECDSA over secp256k1 · consensus · lines 20, 93, 105
- `hedera-node/hedera-smart-contract-service-impl/src/main/java/com/hedera/node/app/service/contract/impl/exec/v067/V067Module.java` · KZG polynomial commitments · consensus · lines 49, 66, 127
- `platform-sdk/base-crypto/src/main/java/org/hiero/base/crypto/engine/Ed25519VerificationProvider.java` · Ed25519 signatures · consensus · lines 18, 21, 36
- `hedera-node/hapi-utils/src/main/java/com/hedera/node/app/hapi/utils/keys/Ed25519Utils.java` · Ed25519 signatures · consensus · lines 23, 75
- `hedera-node/hapi-utils/src/main/java/com/hedera/node/app/hapi/utils/keys/KeyComparator.java` · Ed25519 signatures · consensus · lines 100, 101
- `hedera-node/hedera-app/src/main/java/com/hedera/node/app/signature/DefaultKeyVerifier.java` · ECDSA over secp256k1 · consensus · lines 71, 155
- `hedera-node/hedera-clpr-service-impl/src/main/java/com/hedera/node/app/service/clpr/impl/verifier/Ed25519Verify.java` · Ed25519 signatures · consensus · lines 19, 30
- `hedera-node/hedera-clpr-service-impl/src/main/java/com/hedera/node/app/service/clpr/impl/verifier/canton/CantonMediators.java` · Ed25519 signatures · consensus · lines 10, 153
- `hedera-node/hedera-clpr-service-impl/src/main/java/com/hedera/node/app/service/clpr/impl/verifier/ethereum/EthereumSyncCommitteeProofVerifier.java` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 87, 98
- `hedera-node/hedera-consensus-service-impl/src/main/java/com/hedera/node/app/service/consensus/impl/handlers/ConsensusSubmitMessageHandler.java` · ECDSA over secp256k1 · consensus · lines 369, 376
- `hedera-node/hedera-smart-contract-service-impl/src/main/java/com/hedera/node/app/service/contract/impl/exec/systemcontracts/has/isauthorizedraw/IsAuthorizedRawCall.java` · Ed25519 signatures · consensus · lines 181, 182
- `hedera-node/hedera-smart-contract-service-impl/src/main/java/com/hedera/node/app/service/contract/impl/exec/utils/TokenKeyUtils.java` · Ed25519 signatures · consensus · lines 53, 63
- `hedera-node/hedera-smart-contract-service-impl/src/main/java/com/hedera/node/app/service/contract/impl/exec/v050/V050Module.java` · KZG polynomial commitments · consensus · lines 59, 78
- `hedera-node/hedera-smart-contract-service-impl/src/main/java/com/hedera/node/app/service/contract/impl/exec/v051/V051Module.java` · KZG polynomial commitments · consensus · lines 59, 78
- `hedera-node/hedera-smart-contract-service-impl/src/main/java/com/hedera/node/app/service/contract/impl/exec/v065/V065Module.java` · KZG polynomial commitments · consensus · lines 60, 77
- `hedera-node/hedera-smart-contract-service-impl/src/main/java/com/hedera/node/app/service/contract/impl/exec/v066/V066Module.java` · KZG polynomial commitments · consensus · lines 59, 77
- `hedera-node/hedera-smart-contract-service-impl/src/main/java/com/hedera/node/app/service/contract/impl/exec/v070/V070Module.java` · KZG polynomial commitments · consensus · lines 65, 82
- `hedera-node/hedera-smart-contract-service-impl/src/main/java/com/hedera/node/app/service/contract/impl/utils/SignatureMapUtils.java` · ECDSA over secp256k1 · consensus · lines 43, 100
- `platform-sdk/base-crypto/src/main/java/org/hiero/base/crypto/CryptoConstants.java` · RSA · consensus · lines 20, 21
- `platform-sdk/base-crypto/src/main/java/org/hiero/base/crypto/SignatureType.java` · ECDSA over secp256k1 · consensus · lines 15, 92
- `platform-sdk/base-crypto/src/main/java/org/hiero/base/crypto/SigningSchema.java` · Ed25519 signatures · consensus · lines 23, 99
- `platform-sdk/base-crypto/src/main/java/org/hiero/base/crypto/engine/EcdsaSecp256k1Verifier.java` · ECDSA over secp256k1 · consensus · lines 16, 61
- `platform-sdk/base-crypto/src/timingSensitive/java/org/hiero/base/crypto/CryptographyTests.java` · ECDSA over secp256k1 · consensus · lines 126, 134
- `hedera-node/hapi-utils/src/main/java/com/hedera/node/app/hapi/utils/keys/KeyComparator.java` · ECDSA over secp256k1 · consensus · lines 44

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: , Account keys and transaction signatures (Ed25519, ECDSA secp256k1), Address book, roster and node administration)
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Aggregated consensus signatures (BLS)** (found in: CLPR cross-ledger protocol)
  - [Ethereum: Hash-based multi-signatures to replace BLS in consensus](../../docs/playbook.md#ethereum-hash-based-multisig) (research)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Smart Contract Service (EVM precompiles, ECDSA accounts))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
