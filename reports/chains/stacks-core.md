# Post-quantum crypto inventory: stacks-core (Stacks)

- **Revision:** `0248d7c7e3aefcfc5d020f9b51209301f01abfec`
- **Profile:** stacks-core
- **Source files scanned:** 993
- **Findings:** 270 total, 166 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 8 | 69 | 623 |
| 🟡 Grover-weakened | 1 | 47 | 309 |
| 🟢 Quantum-safe | 3 | 21 | 84 |
| ⚪ Non-security | 1 | 2 | 4 |

## PQ readiness: 43/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| migration plan: discussion | +3 |

Migration plan reference: https://cryptobriefing.com/stacks-labs-post-quantum-sbtc-transfer/

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction signatures (secp256k1) and Clarity crypto builtins** | consensus | ECDSA over secp256k1, Ed25519 signatures, Elliptic-curve VRF (ECVRF), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, SM2 (Chinese national elliptic-curve standard), Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), X25519 / Curve25519 (key exchange, curve operations), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 61 | STX accounts sign with secp256k1; addresses are hashes of keys, which are exposed after the first transaction. Clarity's secp256k1-verify and secp256r1-verify builtins pass the same exposure to contracts. | Stacks Labs lists post-quantum security as a roadmap pillar and has run a mainnet proof of concept: a Clarity vault that releases sBTC only against a hash-based Lamport signature, without a protocol upgrade. |
| **Miner election (VRF), Nakamoto signers and Bitcoin anchoring** | consensus | Ed25519 signatures, Elliptic-curve VRF (ECVRF) | 27 | Miners prove election with an Ed25519-based VRF and Nakamoto signers approve blocks with secp256k1 signatures; Stacks also inherits Bitcoin's exposure through the anchoring transactions. Forged signer approvals could finalise invalid Stacks blocks. | PQ signer keys and VRF, and Bitcoin's own PQ output types for anchoring. |
| **Clarity VM integration** | consensus | Elliptic-curve VRF (ECVRF) | 2 | Plumbing for the Clarity builtins above. | PQ verification builtins (Clarity already supports hash functions for Lamport-style schemes). |

## What users can do now

- For large holdings, watch for audited hash-based vault contracts like the Lamport proof of concept.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Elliptic-curve VRF (ECVRF) | 🔴 Shor-broken | consensus-randomness | 45 | 432 | PQ VRF (research) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 16 | 125 | ML-DSA, SLH-DSA, FN-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 7 | 30 | ML-DSA, SLH-DSA, FN-DSA |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 14 | 26 | ML-DSA, ML-KEM |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 2 | 5 | PQ HD derivation (research) |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 1 | 3 | X25519MLKEM768 hybrid, ML-KEM |
| SM2 (Chinese national elliptic-curve standard) | 🔴 Shor-broken | signature | 2 | 2 | ML-DSA, SLH-DSA |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 1 | 0 | lattice-based or hash-based confidential-transfer schemes (research) |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 47 | 309 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 19 | 60 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 9 | 22 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 1 | 2 | — |
| SipHash | ⚪ Non-security | dos-protection | 2 | 4 | — |

**Notes**

- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 600 |
| test | 262 |
| other | 23 |

## Call sites to migrate (top 40 of 78, by layer priority)

- `stacks-common/src/util/vrf.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 35, 38, 40, 47, 48, 50, 51, 55, 61, 62, 67, 69 …
- `stackslib/src/chainstate/burn/operations/leader_block_commit.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 21, 42, 93, 134, 226, 1390, 1393, 1558, 2151, 2346, 2368, 2393 …
- `stacks-common/src/util/ed25519.rs` · Ed25519 signatures · consensus · lines 16, 30, 45, 48, 52, 55, 90, 93, 94, 98, 100, 104 …
- `stackslib/src/net/chat.rs` · Ed25519 signatures · consensus · lines 926, 3556, 3837, 4021, 4163, 4327, 4461, 4513, 4658, 4796, 4809, 4958 …
- `stackslib/src/chainstate/coordinator/tests.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 39, 220, 239, 257, 298, 606, 631, 653, 713, 738, 766, 797 …
- `stackslib/src/chainstate/burn/sortition.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 19, 125, 138, 160, 169, 739, 799, 801, 895, 913, 1145, 1201 …
- `stackslib/src/chainstate/nakamoto/mod.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 40, 46, 209, 1280, 1584, 1614, 1620, 1625, 1722, 1735, 1740, 1744 …
- `stackslib/src/chainstate/stacks/block.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 26, 56, 87, 139, 166, 228, 232, 252, 265, 275, 384, 591 …
- `stacks-common/src/util/vrf.rs` · Ed25519 signatures · consensus · lines 29, 35, 38, 115, 125, 162, 219, 220, 243, 247, 252, 271 …
- `stackslib/src/chainstate/burn/db/sortdb.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 27, 247, 276, 973, 1433, 6715, 6820, 7662, 7741, 7765, 7969, 7970 …
- `stacks-common/src/types/chainstate.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 30, 181, 182, 183, 184, 185, 186, 464, 470, 471, 473, 474 …
- `stacks-node/src/neon_node.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 210, 216, 231, 1075, 1719, 1724, 1736, 1746, 2093, 2159, 3558, 4160 …
- `stacks-common/src/util/secp256k1.rs` · ECDSA over secp256k1 · consensus · lines 24, 222, 234, 251, 493, 560, 582, 934, 939, 1098, 1104, 1105 …
- `stacks-node/src/nakamoto_node/relayer.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 54, 61, 1134, 1232, 1236, 1312, 1332, 1380, 1382, 1511, 1512, 2368 …
- `stackslib/src/chainstate/burn/operations/leader_key_register.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 20, 26, 35, 41, 61, 63, 113, 116, 223, 283, 297, 485 …
- `stackslib/src/clarity_vm/database/mod.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 19, 22, 250, 262, 263, 410, 422, 423, 619, 631, 632
- `stacks-node/src/nakamoto_node.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 58, 110, 111, 125, 217, 219, 402, 405, 418, 422
- `stacks-node/src/nakamoto_node/miner.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 62, 71, 1550, 1697, 1702, 1714, 1724, 2183, 2539, 2540
- `stackslib/src/chainstate/burn/distribution.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 433, 509, 809, 834, 859, 887, 933, 979
- `stacks-node/src/keychain.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 11, 79, 89, 94, 121, 123, 133
- `stackslib/src/chainstate/stacks/miner.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 1499, 1546, 1570, 1604, 2140, 2195, 2310
- `clarity/src/vm/docs/mod.rs` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 1535, 1537, 1538, 1545, 1546, 1549
- `clarity/src/vm/docs/mod.rs` · Ed25519 signatures · consensus · lines 1630, 1632, 1633, 1638, 1641, 3324
- `stacks-codec/src/transaction.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 49, 2724, 2996, 3170, 3769, 3785
- `stacks-node/src/burnchains/bitcoin_regtest_controller.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 2528, 2544, 2639, 2779, 2780, 2921
- `stackslib/src/burnchains/burnchain.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 32, 342, 1016, 1019, 1022, 1028
- `stackslib/src/chainstate/burn/db/mod.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 20, 41, 46, 50, 51, 53
- `clarity/src/vm/docs/mod.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 2046, 2155, 3445, 3494, 3496
- `stackslib/src/chainstate/burn/db/processing.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 304, 373, 376, 409, 428
- `stackslib/src/chainstate/stacks/mod.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 47, 486, 818, 954, 1046
- `clarity/src/vm/database/clarity_db.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 25, 177, 299, 1452
- `stacks-common/src/types/sqlite.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 19, 26, 57, 59
- `stacks-common/src/util/secp256r1.rs` · ECDSA over secp256k1 · consensus · lines 17, 18, 20, 21
- `stacks-node/src/operations.rs` · Ed25519 signatures · consensus · lines 78, 167, 181, 195
- `stackslib/src/chainstate/burn/operations/mod.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 23, 27, 224, 274
- `stackslib/src/chainstate/stacks/sbtc.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 1027, 1028, 1433, 1435
- `stackslib/src/net/p2p.rs` · Ed25519 signatures · consensus · lines 2274, 2775, 2996, 3189
- `clarity/src/vm/costs/cost_functions.rs` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 163, 345, 506
- `clarity/src/vm/functions/crypto.rs` · Ed25519 signatures · consensus · lines 22, 346, 367
- `clarity/src/vm/functions/crypto.rs` · ECDSA over secp256k1 · consensus · lines 25, 142, 190

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Transaction signatures (secp256k1) and Clarity crypto builtins)
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Miner election (VRF), Nakamoto signers and Bitcoin anchoring)
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
