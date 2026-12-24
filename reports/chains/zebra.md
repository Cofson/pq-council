# Post-quantum crypto inventory: Zebra (Zcash)

- **Revision:** `42a0218c6989c665aa28cce9c634e9777cbb8bc8`
- **Profile:** zebra
- **Source files scanned:** 899
- **Findings:** 380 total, 249 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 9 | 148 | 1101 |
| 🟢 Quantum-safe | 1 | 7 | 22 |
| ⚪ Non-security | 1 | 2 | 2 |

## PQ readiness: 48/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| migration plan: proposal | +8 |

Migration plan reference: https://www.coindesk.com/tech/2026/05/08/zcash-to-roll-out-quantum-recoverable-wallets-within-a-month-go-quantum-proof-by-2027

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Orchard / Ironwood shielded pools (Halo2 over Pallas/Vesta, RedPallas)** | consensus | Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas), Pairing-based SNARKs (Groth16, PLONK-KZG), Pedersen commitments and Bulletproofs (confidential amounts) | 20 | Orchard (and Ironwood, which reuses it) proves spends with Halo2 over the Pallas/Vesta cycle and authorises them with RedPallas. A quantum attacker could break proof soundness and forge value inside the pool; the turnstile (pool balance checks) bounds how much can leave it. Recorded shielded history could also be analysed retroactively. | Zcash's announced plan adds post-quantum signature opcodes for transparent payments and "quantum recoverability" for Orchard, so users can re-secure funds without revealing them; a fully PQ shielded protocol is longer-term research. |
| **Sapling / Sprout shielded pools (Groth16 over BLS12-381, RedJubjub)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), Pairing-based SNARKs (Groth16, PLONK-KZG), Pedersen commitments and Bulletproofs (confidential amounts), Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub), X25519 / Curve25519 (key exchange, curve operations) | 19 | Sapling uses Groth16 proofs over BLS12-381 with RedJubjub spend authorisation; both fall to Shor, allowing counterfeit inside the pool and forged spends. The turnstile again limits outflow. | Move funds to the pool that gains PQ recoverability first; retire legacy pools. |
| **Transparent scripts (secp256k1 ECDSA)** | consensus | ECDSA over secp256k1, Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 4 | Bitcoin-style transparent outputs inherit Bitcoin's exposure, including address reuse. | Post-quantum signature opcodes, targeted by Zcash developers for January 2027. |
| **Transaction and block validation** | consensus | Ed25519 signatures, Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas), Pairing-based SNARKs (Groth16, PLONK-KZG), Pedersen commitments and Bulletproofs (confidential amounts), Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub), X25519 / Curve25519 (key exchange, curve operations) | 81 | Plumbing that carries the proofs and signatures above. | Follows the pool and transparent migrations. |
| **Networking, RPC and node** | p2p-transport | Ed25519 signatures, Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas), Pairing-based SNARKs (Groth16, PLONK-KZG), Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub), X25519 / Curve25519 (key exchange, curve operations) | 25 | Zcash peers do not encrypt the P2P protocol, so there is no transport key exchange to break. | None required for PQ specifically. |

## What users can do now

- Use wallets that support Orchard quantum recoverability once released.
- Migrate old Sapling/Sprout balances forward when wallets offer a PQ-recoverable target.
- Avoid transparent address reuse.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) | 🔴 Shor-broken | privacy | 112 | 681 | STARK/FRI-based shielded protocols |
| Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) | 🔴 Shor-broken | privacy | 67 | 281 | STARK/FRI-based shielded protocols |
| Pairing-based SNARKs (Groth16, PLONK-KZG) | 🔴 Shor-broken | zk-proof | 29 | 70 | STARK/FRI-based proofs |
| Ed25519 signatures | 🔴 Shor-broken | signature | 15 | 49 | ML-DSA, SLH-DSA, FN-DSA |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 6 | 8 | X25519MLKEM768 hybrid, ML-KEM |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 3 | 6 | PQ HD derivation (research) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 1 | 4 | ML-DSA, SLH-DSA, FN-DSA |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 2 | 2 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 5 | 0 | lattice-based commitments, STARK range proofs (research) |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 7 | 22 | — |
| SipHash | ⚪ Non-security | dos-protection | 2 | 2 | — |

**Notes**

- *Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub):* A Shor-capable attacker could break proof soundness (forging shielded value) and recover keys from published values; shielded history is exposed to retroactive analysis.
- *Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas):* Halo2 uses inner-product-argument commitments over Pallas/Vesta (no trusted setup, but discrete-log based). Shor breaks proof soundness and RedPallas spend-authorisation signatures.
- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 989 |
| test | 474 |
| p2p-transport | 112 |
| bench | 28 |
| other | 0 |

## Call sites to migrate (top 40 of 178, by layer priority)

- `zebra-chain/src/transaction/serialize.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 6, 25, 33, 49, 51, 57, 63, 65, 71, 474, 485, 492 …
- `zebra-state/src/service/finalized_state/zebra_db/shielded.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 60, 102, 134, 142, 355, 362, 371, 387, 402, 415, 422, 427 …
- `zebra-state/src/service/non_finalized_state/chain.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 159, 167, 209, 214, 217, 223, 225, 228, 240, 1010, 1024, 1044 …
- `zebra-chain/src/sapling/keys.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 19, 52, 61, 66, 79, 80, 116, 122, 125, 130, 139, 197 …
- `zebra-chain/src/transaction/serialize.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 35, 37, 43, 128, 144, 150, 162, 164, 166, 176, 178, 182 …
- `zebra-chain/src/transaction/arbitrary/shielded.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 21, 28, 38, 43, 47, 51, 58, 60, 64, 72, 75, 86 …
- `zebra-chain/src/orchard/tree.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 21, 43, 61, 75, 79, 115, 122, 147, 195, 201, 223, 264 …
- `zebra-chain/src/transaction.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 639, 644, 653, 654, 665, 670, 675, 678, 711, 721, 722, 734 …
- `zebra-chain/src/orchard/commitment.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 6, 8, 17, 24, 52, 60, 61, 67, 68, 69, 110, 123 …
- `zebra-consensus/src/primitives/halo2/tests.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 30, 31, 61, 108, 125, 131, 190, 294, 295, 328, 340, 353 …
- `zebra-chain/src/transaction/arbitrary.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 613, 616, 623, 629, 641, 645, 651, 656, 665, 671, 684, 688 …
- `zebra-consensus/src/error.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 67, 73, 74, 76, 174, 176, 181, 182, 193, 212, 353, 354 …
- `zebra-consensus/src/primitives/halo2.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 16, 95, 104, 113, 128, 150, 166, 197, 255, 267, 286, 289 …
- `zebra-consensus/src/transaction/tests.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 104, 163, 235, 303, 341, 342, 453, 936, 947, 960, 3958, 3974 …
- `zebra-consensus/src/transaction/tests.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 3740, 3785, 3908, 3950, 5526, 5557, 5672, 5702, 5703, 6897, 7100, 7108 …
- `zebra-chain/src/orchard/tree/tests.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 9, 18, 19, 37, 137, 152, 153, 154, 155, 156, 157, 176 …
- `zebra-chain/src/parallel/tree.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 28, 31, 37, 40, 56, 63, 221, 222, 225, 226, 251, 252 …
- `zebra-chain/src/primitives/proofs/groth16.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 12, 14, 16, 24, 26, 32, 34, 35, 40, 41, 46, 52 …
- `zebra-chain/src/transaction/arbitrary.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 16, 23, 154, 218, 231, 728, 733, 735, 737, 750, 755, 779 …
- `zebra-chain/src/orchard/arbitrary.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 7, 8, 25, 28, 29, 46, 102, 133, 137, 146, 149, 161 …
- `zebra-chain/src/orchard/keys.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 10, 12, 89, 95, 103, 104, 129, 135, 143, 144, 186, 191 …
- `zebra-chain/src/serialization/serde_helpers.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 2, 31, 33, 37, 39, 44, 46, 50, 52, 57, 59, 63 …
- `zebra-chain/src/serialization/serde_helpers.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 5, 7, 11, 13, 18, 20, 24, 26, 84, 85, 89, 90 …
- `zebra-consensus/src/primitives/redpallas.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 28, 39, 43, 56, 57, 65, 66, 175, 214, 215, 217, 218 …
- `zebra-consensus/src/transaction.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 1334, 1358, 2064, 2070, 2084, 2089, 2105, 2113, 2120, 2153, 2154, 2162 …
- `zebra-chain/src/sapling/arbitrary.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 4, 35, 63, 114, 115, 121, 125, 134, 144, 152, 153
- `zebra-chain/src/history_tree.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 20, 54, 112, 119, 184, 185, 253, 374, 375, 399
- `zebra-chain/src/parameters/tests.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 723, 727, 742, 756, 757, 766, 786, 803, 821, 851
- `zebra-chain/src/primitives/zcash_primitives.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 128, 133, 134, 138, 149, 252, 468, 481, 536, 542
- `zebra-consensus/src/metrics.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 42, 43, 173, 175, 178, 180, 183, 185, 188, 190
- `zebra-chain/src/orchard/shielded_data.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 10, 11, 17, 33, 50, 93, 139, 145, 150
- `zebra-consensus/src/primitives/ed25519.rs` · Ed25519 signatures · consensus · lines 17, 162, 189, 202, 203, 205, 206, 210, 216
- `zebra-state/src/service/finalized_state/zebra_db/shielded.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 54, 90, 128, 229, 245, 271, 283, 781, 830
- `zebra-chain/src/block.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 5, 154, 187, 193, 194, 202, 208, 209
- `zebra-chain/src/sapling/spend.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 12, 57, 92, 129, 148, 279, 286, 354
- `zebra-consensus/src/error/tests.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 25, 28, 29, 53, 54, 58, 107, 140
- `zebra-consensus/src/transaction/tests.rs` · Ed25519 signatures · consensus · lines 24, 3495, 5248, 5289, 5321, 5322, 5397, 5398
- `zebra-consensus/src/transaction/tests.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 24, 3458, 3501, 3525, 5234, 5247, 5289, 5303
- `zebra-state/src/request.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 58, 85, 86, 87, 1619, 1699, 1954, 1960
- `zebra-state/src/service/finalized_state/disk_format/shielded.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 36, 40, 85, 93, 157, 167, 183, 211

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Spend authorisation in a UTXO / script model** (found in: Transaction and block validation, Transparent scripts (secp256k1 ECDSA))
  - [Bitcoin Cash: Hash-based vaults in script today, PQ signature opcodes proposed](../../docs/playbook.md#bch-quantumroot) (live on mainnet)
  - [Pearl: An XMSS signature opcode inside P2MR script trees from genesis](../../docs/playbook.md#pearl-xmss-opcode) (live on mainnet)
- **Aggregated consensus signatures (BLS)** (found in: Sapling / Sprout shielded pools (Groth16 over BLS12-381, RedJubjub))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Orchard / Ironwood shielded pools (Halo2 over Pallas/Vesta, RedPallas), Sapling / Sprout shielded pools (Groth16 over BLS12-381, RedJubjub), Transaction and block validation)
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
