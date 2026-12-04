# Post-quantum crypto inventory: java-tron (TRON)

- **Revision:** `71654e1700b56712815d922e781538d18a648953`
- **Profile:** java-tron
- **Source files scanned:** 1535
- **Findings:** 227 total, 101 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 6 | 70 | 701 |
| 🟢 Quantum-safe | 3 | 7 | 9 |

## PQ readiness: 58/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: Addresses are derived from a hash of the public key, hiding it until the first signed transaction | +5 |
| mitigation: Owner/active permissions allow rotating keys and requiring multiple signatures without changing address | +5 |
| migration plan: proposal | +8 |

Migration plan reference: https://www.theblock.co/post/397572/justin-sun-says-tron-launching-post-quantum-upgrade-plan

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction signatures and account permissions** | consensus | ECDSA over secp256k1, Pedersen commitments and Bulletproofs (confidential amounts), Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) | 8 | Transactions are signed with ECDSA over secp256k1 (SM2 is supported as an alternative engine). TRON addresses derive from a hash of the public key, so a key is exposed from its first signed transaction. Owner and active permissions (multisig) inherit the weakness of each key. | TRON has announced NIST-standard PQ signatures and reports them live on the Nile testnet; they are not in the java-tron main branch scanned here. Account permission updates give an in-protocol way to move control to new keys. |
| **Block production and PBFT (Super Representatives)** | consensus | ECDSA over secp256k1 | 3 | The 27 Super Representatives sign blocks and PBFT messages with secp256k1 keys. A forged SR signature lets an attacker produce blocks or PBFT votes in that SR's name. | PQ witness keys, coordinated across the SR set. |
| **TVM precompiles (ecrecover, BN128, multi-sign validation, shielded proofs)** | consensus | BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) | 3 | Smart contracts, including token contracts, use ecrecover, ValidateMultiSign and BatchValidateSign (secp256k1), BN128 pairings for ZK verifiers, and shielded-TRC20 proof verification. They inherit the precompiles' weaknesses. | PQ verification precompiles; contracts must upgrade their verifiers. |
| **Shielded transactions (Sapling-style zk-SNARKs)** | wallet | BN254 / alt_bn128 pairing (EVM precompiles, Groth16), Pedersen commitments and Bulletproofs (confidential amounts), Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) | 31 | Shielded TRC-20 transfers use Groth16 over BLS12-381 with Jubjub keys. Shor breaks soundness (forged shielded value) and privacy of recorded history. | STARK/FRI-based shielded protocol or retirement of the shielded pool. |
| **P2P network and relay** | p2p-transport | ECDSA over secp256k1 | 3 | Node identities and relay messages are signed with secp256k1; forged identities enable eclipse attacks. | PQ node identities; hybrid key exchange for any encrypted channels. |
| **Keystore, wallet APIs and tools** | wallet | ECDSA over secp256k1, Pedersen commitments and Bulletproofs (confidential amounts), SM2 (Chinese national elliptic-curve standard), Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) | 14 | Key generation and server-side helpers are secp256k1/SM2 based. | PQ key types once the protocol supports them. |
| **Crypto library (ECKey, SM2, hashing)** | core-crypto | ECDSA over secp256k1, SM2 (Chinese national elliptic-curve standard) | 7 | Implementations behind the components above. | Add an audited PQ signature implementation behind SignInterface. |

## What users can do now

- Use account permissions (multisig, separate owner key kept offline) and rotate to PQ keys when mainnet support ships.
- Check whether token contracts you rely on (for example stablecoins) can migrate admin and minter keys to PQ.
- Do not rely on shielded transfers for long-term privacy.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) | 🔴 Shor-broken | privacy | 45 | 318 | STARK/FRI-based shielded protocols |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 26 | 127 | ML-DSA, SLH-DSA, FN-DSA |
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 7 | 104 | lattice-based commitments, STARK range proofs (research) |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 8 | 96 | hash-based proof systems (STARK/FRI) |
| SM2 (Chinese national elliptic-curve standard) | 🔴 Shor-broken | signature | 7 | 52 | ML-DSA, SLH-DSA |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 1 | 4 | ML-DSA, ML-KEM |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 5 | 7 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 1 | 2 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 1 | 0 | — |

**Notes**

- *Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub):* A Shor-capable attacker could break proof soundness (forging shielded value) and recover keys from published values; shielded history is exposed to retroactive analysis.
- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 874 |
| wallet | 413 |
| consensus | 176 |
| core-crypto | 97 |
| other | 8 |
| p2p-transport | 7 |

## Call sites to migrate (top 40 of 93, by layer priority)

- `actuator/src/main/java/org/tron/core/vm/PrecompiledContracts.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 56, 57, 58, 59, 60, 61, 71, 72, 103, 104, 105, 1273 …
- `actuator/src/main/java/org/tron/core/vm/PrecompiledContracts.java` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 56, 57, 58, 59, 96, 97, 98, 143, 145, 147, 245, 246 …
- `chainbase/src/main/java/org/tron/core/capsule/PedersenHashCapsule.java` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 10, 14, 16, 18, 19, 22, 23, 26, 28, 34, 41, 42 …
- `actuator/src/main/java/org/tron/core/actuator/ShieldedTransferActuator.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 19, 20, 21, 22, 23, 24, 291, 294, 304, 313, 320, 342 …
- `actuator/src/main/java/org/tron/core/vm/PrecompiledContracts.java` · ECDSA over secp256k1 · consensus · lines 91, 100, 101, 378, 381, 385, 582, 616, 619, 1051, 1131, 1138 …
- `chainbase/src/main/java/org/tron/core/capsule/IncrementalMerkleTreeCapsule.java` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 9, 32, 36, 48, 52, 64, 72, 76, 82
- `consensus/src/main/java/org/tron/consensus/pbft/message/PbftMessage.java` · ECDSA over secp256k1 · consensus · lines 5, 6, 59, 66, 99, 108
- `chainbase/src/main/java/org/tron/core/capsule/TransactionCapsule.java` · ECDSA over secp256k1 · consensus · lines 45, 47, 465, 590, 612
- `actuator/src/main/java/org/tron/core/vm/PrecompiledContracts.java` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 118, 297, 2350, 2352
- `chainbase/src/main/java/org/tron/common/utils/LocalWitnesses.java` · ECDSA over secp256k1 · consensus · lines 24, 25, 56, 113
- `chainbase/src/main/java/org/tron/core/capsule/PedersenHashCapsule.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 7, 8, 38, 50
- `chainbase/src/main/java/org/tron/core/capsule/BlockCapsule.java` · ECDSA over secp256k1 · consensus · lines 35, 169, 189
- `chainbase/src/main/java/org/tron/core/capsule/IncrementalMerkleVoucherCapsule.java` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 11, 42, 46
- `actuator/src/main/java/org/tron/core/vm/program/invoke/ProgramInvokeMockImpl.java` · ECDSA over secp256k1 · consensus · lines 82, 92
- `consensus/src/main/java/org/tron/consensus/pbft/message/PbftBaseMessage.java` · ECDSA over secp256k1 · consensus · lines 8, 99
- `chainbase/src/main/java/org/tron/core/capsule/IncrementalMerkleTreeCapsule.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 7
- `chainbase/src/main/java/org/tron/core/capsule/IncrementalMerkleVoucherCapsule.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 7
- `framework/src/main/java/org/tron/core/consensus/ConsensusService.java` · ECDSA over secp256k1 · consensus · lines 67
- `framework/src/main/java/org/tron/core/db/Manager.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 86
- `chainbase/src/main/java/org/tron/common/zksnark/JLibrustzcash.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · wallet · lines 1, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16 …
- `chainbase/src/main/java/org/tron/common/zksnark/IncrementalMerkleTreeContainer.java` · Pedersen commitments and Bulletproofs (confidential amounts) · wallet · lines 13, 15, 30, 43, 44, 61, 80, 81, 92, 101, 102, 107 …
- `framework/src/main/java/org/tron/core/Wallet.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · wallet · lines 101, 102, 124, 125, 126, 127, 128, 129, 130, 207, 208, 2602 …
- `framework/src/main/java/org/tron/core/zen/ShieldedTRC20ParametersBuilder.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · wallet · lines 16, 21, 22, 23, 40, 50, 55, 77, 81, 84, 87, 90 …
- `crypto/src/main/java/org/tron/common/crypto/zksnark/PairingCheck.java` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · wallet · lines 63, 98, 102, 119, 120, 122, 134, 156, 161, 186, 227, 259 …
- `crypto/src/main/java/org/tron/common/crypto/zksnark/BN128.java` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · wallet · lines 45, 51, 61, 63, 72, 75, 92, 93, 116, 162, 173, 187 …
- `framework/src/main/java/org/tron/core/zen/ZenTransactionBuilder.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · wallet · lines 15, 16, 17, 18, 19, 20, 140, 173, 183, 200, 222, 240 …
- `framework/src/main/java/org/tron/core/zen/note/NoteEncryption.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · wallet · lines 3, 19, 20, 21, 22, 23, 24, 25, 58, 59, 60, 77 …
- `framework/src/main/java/org/tron/core/zen/note/Note.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · wallet · lines 17, 18, 19, 20, 55, 75, 136, 137, 141, 165, 189, 200 …
- `crypto/src/main/java/org/tron/common/crypto/zksnark/BN128G2.java` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · wallet · lines 40, 44, 48, 56, 58, 70, 73, 74, 79, 80, 83, 89
- `framework/src/main/java/org/tron/core/Wallet.java` · Pedersen commitments and Bulletproofs (confidential amounts) · wallet · lines 155, 248, 2037, 2039, 2061, 2063, 2110, 2112, 2148, 2150
- `crypto/src/main/java/org/tron/common/crypto/zksnark/BN128Fp2.java` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · wallet · lines 32, 35, 37, 41, 50, 60, 71, 76, 77
- `framework/src/main/java/org/tron/core/services/RpcApiService.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · wallet · lines 58, 59, 2270, 2274, 2392, 2394, 2412, 2414, 2492
- `framework/src/main/java/org/tron/core/zen/address/SpendingKey.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · wallet · lines 9, 10, 11, 12, 13, 86, 90, 108, 116
- `crypto/src/main/java/org/tron/common/crypto/zksnark/BN128Fp.java` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · wallet · lines 30, 33, 35, 45, 55, 66, 71, 72
- `chainbase/src/main/java/org/tron/common/zksnark/JLibsodium.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · wallet · lines 1, 4, 5, 6, 7, 8, 9
- `crypto/src/main/java/org/tron/common/crypto/zksnark/BN128G1.java` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · wallet · lines 30, 32, 40, 42, 48, 52, 53
- `crypto/src/main/java/org/tron/keystore/Wallet.java` · ECDSA over secp256k1 · wallet · lines 22, 66, 86, 91, 97, 175, 219
- `chainbase/src/main/java/org/tron/common/zksnark/IncrementalMerkleVoucherContainer.java` · Pedersen commitments and Bulletproofs (confidential amounts) · wallet · lines 10, 29, 30, 38, 77, 85
- `framework/src/main/java/org/tron/core/zen/ZksnarkInitService.java` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · wallet · lines 11, 12, 24, 27, 49, 50
- `crypto/src/main/java/org/tron/keystore/Credentials.java` · ECDSA over secp256k1 · wallet · lines 4, 13, 16, 21, 31

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Keystore, wallet APIs and tools, TVM precompiles (ecrecover, BN128, multi-sign validation, shielded proofs), Transaction signatures and account permissions)
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Block production and PBFT (Super Representatives))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Pairing- or curve-based proof systems** (found in: TVM precompiles (ecrecover, BN128, multi-sign validation, shielded proofs), Transaction signatures and account permissions)
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)
- **Shielded and confidential transactions** (found in: TVM precompiles (ecrecover, BN128, multi-sign validation, shielded proofs), Transaction signatures and account permissions)
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
