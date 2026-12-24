# Post-quantum crypto inventory: OP Stack (optimism monorepo + op-geth)

- **Revisions:** op-geth `79e9d244748a1201fe686ca8a882b5fe7e173348`, optimism `107f14f685e73365880828d383bc8918b7d004ce`
- **Profile:** op-stack
- **Source files scanned:** 5875
- **Findings:** 1438 total, 831 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 14 | 315 | 1830 |
| 🟡 Grover-weakened | 1 | 1 | 12 |
| 🟢 Quantum-safe | 5 | 385 | 1067 |

## PQ readiness: 53/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| Shor-broken crypto in node-integrity | -5 |
| mitigation: An EOA that has never sent a transaction exposes only the Keccak hash of its key | +5 |
| mitigation: The fault-proof game resolves disputes over Keccak-hashed traces, which is not broken by Shor | +5 |
| migration plan: proposal | +8 |

Migration plan reference: https://optimism.io/blog/a-post-quantum-roadmap-for-the-superchain

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **L2 accounts and transaction signatures (secp256k1, EVM precompiles)** | consensus | BIP340 Schnorr over secp256k1, BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, Ed25519 signatures, KZG polynomial commitments, MuSig2 multisignatures (secp256k1), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 108 | Same exposure as Ethereum: secp256k1 externally owned accounts (exposed after the first transaction) and the EVM precompiles, including the secp256r1 (P-256) verifier. | OP Labs' Superchain roadmap (January 2026) moves users to post-quantum smart accounts and deprecates ECDSA-signed EOA transactions after a ten-year window, with pluggable PQ schemes. |
| **Sequencer block gossip signatures (op-node, op-conductor)** | consensus | ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation), secp256k1 node identity (enode v4 / ENR) | 9 | The sequencer signs unsafe blocks it gossips to other nodes with a secp256k1 key. A forged key could feed nodes conflicting pre-confirmed blocks until L1 data settles them. | PQ sequencer keys, listed in the Superchain roadmap. |
| **Batch submission and output proposals to L1 (ECDSA, blobs)** | consensus | KZG polynomial commitments | 5 | The batcher posts L2 data to Ethereum as KZG-committed blobs from a secp256k1 account the rollup trusts; the proposer posts output roots. Both inherit Ethereum's account and blob exposure. | PQ batcher and proposer keys once Ethereum supports PQ accounts, and Ethereum's PQ blob commitments. |
| **Fault proofs (Cannon MIPS VM, op-challenger, preimage oracle)** | node-integrity | KZG polynomial commitments | 25 | Disputes bisect over Keccak-hashed execution traces and finish in a one-step MIPS proof, which Shor does not break. Challengers and proposers still act through secp256k1 L1 accounts. The KZG point evaluation precompile is used to read blob data. | Accounts follow Ethereum; the proof game itself needs no change. |
| **L1 bridge, portal and upgrade contracts (contracts-bedrock)** | consensus | KZG polynomial commitments | 49 | OptimismPortal, the standard bridge and the system config on Ethereum are upgradable by governance and Security Council multisigs (Safe), and several roles are single secp256k1 keys. Deposits held by the bridge inherit those keys' exposure. | Move admin roles to PQ-verifying smart accounts once Ethereum supports them. |
| **Node networking (libp2p secp256k1 identities, devp2p)** | p2p-transport | ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, ECIES over secp256k1 (ECDH + AES), secp256k1 key generation / tweaking (incl. BIP32 derivation), secp256k1 node identity (enode v4 / ENR) | 18 | Peer identities and handshakes use secp256k1 and X25519; recorded traffic could be decrypted later. | PQ or hybrid transport once libp2p supports it. |

## What users can do now

- Keep long-term L2 holdings in an address that has never sent a transaction, or in a smart account that can switch signature schemes.
- Bridged funds depend on the L1 contracts' admin keys; check each chain's Security Council or owner setup.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 145 | 487 | PQ HD derivation (research) |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 24 | 267 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 55 | 260 | FRI / hash-based commitments |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 86 | 245 | ML-DSA, SLH-DSA, FN-DSA |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 38 | 232 | hash-based proof systems (STARK/FRI) |
| MuSig2 multisignatures (secp256k1) | 🔴 Shor-broken | signature | 6 | 112 | threshold/multi-sig PQ schemes (research), SLH-DSA k-of-n |
| secp256k1 node identity (enode v4 / ENR) | 🔴 Shor-broken | p2p-identity | 27 | 86 | ML-DSA / SLH-DSA identity schemes |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 6 | 51 | ML-KEM (hybrid with ECDH) |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 8 | 34 | ML-DSA, ML-KEM |
| BIP340 Schnorr over secp256k1 | 🔴 Shor-broken | signature | 3 | 15 | ML-DSA, SLH-DSA, FN-DSA |
| Ed25519 signatures | 🔴 Shor-broken | signature | 6 | 14 | ML-DSA, SLH-DSA, FN-DSA |
| ECIES over secp256k1 (ECDH + AES) | 🔴 Shor-broken | key-exchange | 1 | 13 | ML-KEM (hybrid with ECDH) |
| Pairing-based SNARKs (Groth16, PLONK-KZG) | 🔴 Shor-broken | zk-proof | 4 | 12 | STARK/FRI-based proofs |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 2 | 2 | X25519MLKEM768 hybrid, ML-KEM |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 1 | 12 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 340 | 913 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 62 | 113 | — |
| AES | 🟢 Quantum-safe | encryption | 8 | 25 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 6 | 10 | — |
| scrypt / PBKDF2 (password KDF, scrypt proof-of-work) | 🟢 Quantum-safe | key-derivation | 3 | 6 | — |

**Notes**

- *AES:* AES-256 keeps ~128-bit security under Grover; AES-128 drops to ~64-bit.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.
- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 1824 |
| other | 876 |
| consensus | 778 |
| p2p-transport | 109 |
| example | 63 |
| rpc-api | 35 |
| bench | 34 |
| wallet | 20 |
| node-integrity | 8 |
| core-crypto | 4 |

## Call sites to migrate (top 40 of 401, by layer priority)

- `op-geth/core/vm/contracts.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 30, 31, 32, 137, 138, 139, 140, 141, 142, 143, 163, 164 …
- `op-geth/crypto/secp256k1/libsecp256k1/src/modules/musig/session_impl.h` · MuSig2 multisignatures (secp256k1) · consensus · lines 24, 42, 55, 57, 58, 64, 66, 80, 86, 90, 94, 96 …
- `op-geth/core/vm/contracts.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 39, 76, 77, 78, 89, 90, 91, 103, 104, 105, 117, 118 …
- `op-geth/crypto/secp256k1/libsecp256k1/src/modules/ellswift/main_impl.h` · ECDH over secp256k1 (incl. ElligatorSwift / BIP324) · consensus · lines 15, 17, 19, 21, 24, 115, 116, 135, 137, 143, 145, 168 …
- `op-geth/crypto/secp256k1/libsecp256k1/src/modules/extrakeys/main_impl.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 14, 18, 22, 40, 44, 52, 59, 74, 99, 114, 118, 127 …
- `op-geth/crypto/secp256k1/libsecp256k1/include/secp256k1_musig.h` · MuSig2 multisignatures (secp256k1) · consensus · lines 43, 45, 59, 61, 68, 70, 77, 79, 87, 89, 96, 98 …
- `op-geth/crypto/secp256k1/libsecp256k1/src/modules/musig/keyagg_impl.h` · MuSig2 multisignatures (secp256k1) · consensus · lines 19, 31, 33, 46, 48, 64, 79, 83, 99, 118, 129, 147 …
- `op-geth/crypto/secp256k1/libsecp256k1/src/secp256k1.c` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 250, 268, 291, 306, 317, 318, 323, 336, 580, 591, 604, 614 …
- `op-geth/beacon/types/committee.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 28, 33, 52, 53, 55, 56, 70, 73, 75, 78, 89, 95 …
- `op-geth/core/vm/contracts.go` · KZG polynomial commitments · consensus · lines 40, 121, 136, 162, 192, 208, 222, 243, 1626, 1629, 1642, 1646 …
- `op-geth/core/types/tx_blob.go` · KZG polynomial commitments · consensus · lines 28, 73, 74, 75, 79, 93, 100, 107, 108, 111, 120, 122 …
- `op-geth/crypto/secp256k1/libsecp256k1/src/secp256k1.c` · ECDSA over secp256k1 · consensus · lines 345, 359, 369, 377, 385, 399, 406, 414, 418, 425, 431, 438 …
- `op-geth/crypto/secp256k1/libsecp256k1/include/secp256k1.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 406, 428, 445, 459, 670, 683, 699, 710, 718, 738, 751, 766 …
- `op-geth/crypto/bn256/google/bn256.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 22, 59, 132, 140, 144, 157, 188, 257, 265, 269, 273, 277 …
- `op-geth/crypto/secp256k1/libsecp256k1/src/modules/recovery/main_impl.h` · ECDSA over secp256k1 · consensus · lines 10, 12, 27, 38, 53, 60, 68, 74, 82, 83, 123, 133 …
- `op-geth/core/vm/contracts.go` · ECDSA over secp256k1 · consensus · lines 62, 71, 84, 98, 112, 127, 153, 183, 199, 213, 234, 419
- `op-geth/core/txpool/legacypool/legacypool.go` · ECDSA over secp256k1 · consensus · lines 296, 692, 770, 827, 848, 1091, 1162, 1290, 1388, 1540, 1764
- `op-geth/crypto/secp256k1/libsecp256k1/include/secp256k1_extrakeys.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 47, 61, 76, 93, 120, 150, 169, 182, 195, 214, 240
- `op-geth/crypto/secp256k1/libsecp256k1/include/secp256k1_recovery.h` · ECDSA over secp256k1 · consensus · lines 24, 26, 36, 38, 50, 53, 64, 68, 86, 102, 105
- `op-geth/core/txpool/blobpool/blobpool.go` · ECDSA over secp256k1 · consensus · lines 401, 588, 1035, 1047, 1060, 1070, 1255, 1331, 1601, 1628
- `op-geth/core/vm/contracts.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 41, 171, 177, 1699, 1709, 1712, 1717, 1729, 1735, 1736
- `op-geth/crypto/crypto.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 91, 98, 106, 131, 139, 153, 161, 172, 228, 234
- `op-geth/crypto/bn256/cloudflare/bn256.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 19, 54, 133, 163, 186, 269, 304, 343, 437
- `op-geth/crypto/kzg4844/kzg4844_gokzg.go` · KZG polynomial commitments · consensus · lines 17, 23, 76, 86, 97, 123, 124, 130, 135
- `op-geth/crypto/secp256k1/libsecp256k1/src/modules/recovery/tests_exhaustive_impl.h` · ECDSA over secp256k1 · consensus · lines 11, 24, 39, 62, 63, 90, 131, 132, 136
- `op-geth/core/txpool/blobpool/blobpool.go` · KZG polynomial commitments · consensus · lines 40, 63, 1460, 1462, 1463, 1464, 1517, 1520
- `op-geth/crypto/secp256k1/libsecp256k1/include/secp256k1_ellswift.h` · ECDH over secp256k1 (incl. ElligatorSwift / BIP324) · consensus · lines 64, 75, 83, 107, 123, 154, 185, 192
- `op-geth/crypto/secp256k1/libsecp256k1/src/modules/extrakeys/tests_exhaustive_impl.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 31, 32, 35, 36, 39, 40, 44, 46
- `op-geth/crypto/secp256k1/libsecp256k1/src/modules/schnorrsig/main_impl.h` · BIP340 Schnorr over secp256k1 · consensus · lines 135, 199, 201, 204, 205, 208, 220, 223
- `optimism/op-service/txmgr/txmgr.go` · KZG polynomial commitments · consensus · lines 20, 595, 602, 604, 606, 609, 610, 612
- `op-geth/crypto/bn256/gnark/pairing.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 4, 36, 52, 53, 65, 66
- `op-geth/crypto/secp256k1/libsecp256k1/include/secp256k1.h` · ECDSA over secp256k1 · consensus · lines 480, 501, 519, 535, 566, 614, 647
- `op-geth/accounts/keystore/keystore.go` · ECDSA over secp256k1 · consensus · lines 268, 282, 283, 295, 307, 308
- `op-geth/crypto/signature_nocgo.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 42, 59, 81, 89, 129, 152
- `op-geth/core/txpool/validation.go` · KZG polynomial commitments · consensus · lines 29, 242, 250, 251, 253
- `op-geth/crypto/bn256/bn256_slow.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 9, 11, 15, 19, 23
- `op-geth/crypto/bn256/gnark/gt.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 7, 15, 28, 33
- `op-geth/crypto/secp256k1/ext.h` · ECDSA over secp256k1 · consensus · lines 24, 27, 30, 56, 62
- `op-geth/crypto/secp256k1/libsecp256k1/include/secp256k1_schnorrsig.h` · BIP340 Schnorr over secp256k1 · consensus · lines 119, 129, 136, 159, 178
- `optimism/op-service/crypto/signature.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 23, 24, 73, 95, 103

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: , L2 accounts and transaction signatures (secp256k1, EVM precompiles))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Sequencer block gossip signatures (op-node, op-conductor))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: , L2 accounts and transaction signatures (secp256k1, EVM precompiles))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Batch submission and output proposals to L1 (ECDSA, blobs), L2 accounts and transaction signatures (secp256k1, EVM precompiles))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
