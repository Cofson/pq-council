# Post-quantum crypto inventory: Zebra (Zcash)

- **Revision:** `2549a588866b8427d021b0548d836d1b32aa83fe`
- **Profile:** zebra
- **Source files scanned:** 816
- **Findings:** 331 total, 238 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 9 | 138 | 1003 |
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
| **Transparent scripts (secp256k1 ECDSA)** | consensus | ECDSA over secp256k1, Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 3 | Bitcoin-style transparent outputs inherit Bitcoin's exposure, including address reuse. | Post-quantum signature opcodes, targeted by Zcash developers for January 2027. |
| **Transaction and block validation** | consensus | Ed25519 signatures, Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas), Pairing-based SNARKs (Groth16, PLONK-KZG), Pedersen commitments and Bulletproofs (confidential amounts), Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub), X25519 / Curve25519 (key exchange, curve operations) | 76 | Plumbing that carries the proofs and signatures above. | Follows the pool and transparent migrations. |
| **Networking, RPC and node** | p2p-transport | Ed25519 signatures, Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas), Pairing-based SNARKs (Groth16, PLONK-KZG), Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub), X25519 / Curve25519 (key exchange, curve operations) | 21 | Zcash peers do not encrypt the P2P protocol, so there is no transport key exchange to break. | None required for PQ specifically. |

## What users can do now

- Use wallets that support Orchard quantum recoverability once released.
- Migrate old Sapling/Sprout balances forward when wallets offer a PQ-recoverable target.
- Avoid transparent address reuse.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) | 🔴 Shor-broken | privacy | 102 | 594 | STARK/FRI-based shielded protocols |
| Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) | 🔴 Shor-broken | privacy | 66 | 270 | STARK/FRI-based shielded protocols |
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
| consensus | 931 |
| test | 312 |
| p2p-transport | 72 |
| bench | 28 |
| other | 0 |

## Call sites to migrate (top 40 of 168, by layer priority)

- `zebra-chain/src/transaction/serialize.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 6, 25, 33, 49, 51, 57, 63, 65, 71, 474, 485, 492 …
- `zebra-state/src/service/finalized_state/zebra_db/shielded.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 60, 102, 134, 142, 355, 362, 371, 387, 402, 415, 422, 427 …
- `zebra-state/src/service/non_finalized_state/chain.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 156, 164, 206, 211, 214, 220, 222, 225, 237, 1003, 1017, 1037 …
- `zebra-chain/src/sapling/keys.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 19, 52, 61, 66, 79, 80, 116, 122, 125, 130, 139, 197 …
- `zebra-chain/src/transaction/serialize.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 35, 37, 43, 128, 144, 150, 162, 164, 166, 176, 178, 182 …
- `zebra-chain/src/transaction/arbitrary/shielded.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 21, 28, 38, 43, 47, 51, 58, 60, 64, 72, 75, 86 …
- `zebra-chain/src/orchard/tree.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 21, 43, 61, 75, 79, 115, 122, 147, 195, 201, 223, 264 …
- `zebra-chain/src/orchard/commitment.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 6, 8, 17, 24, 52, 60, 61, 67, 68, 69, 110, 123 …
- `zebra-chain/src/transaction.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 455, 460, 469, 470, 481, 486, 491, 494, 527, 537, 538, 550 …
- `zebra-consensus/src/transaction/tests.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 101, 160, 232, 300, 338, 339, 426, 437, 450, 3394, 3410, 3430 …
- `zebra-chain/src/transaction/arbitrary.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 613, 616, 623, 629, 641, 645, 651, 656, 665, 671, 684, 688 …
- `zebra-consensus/src/error.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 63, 66, 67, 69, 167, 169, 174, 175, 186, 202, 311, 312 …
- `zebra-consensus/src/primitives/halo2.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 16, 95, 104, 113, 128, 146, 161, 213, 222, 236, 239, 243 …
- `zebra-consensus/src/transaction/tests.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 3176, 3221, 3344, 3386, 4509, 4540, 4655, 4685, 4686, 5880, 6080, 6088 …
- `zebra-chain/src/orchard/tree/tests.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 9, 18, 19, 37, 137, 152, 153, 154, 155, 156, 157, 176 …
- `zebra-chain/src/parallel/tree.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 28, 31, 37, 40, 56, 63, 221, 222, 225, 226, 251, 252 …
- `zebra-chain/src/primitives/proofs/groth16.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 12, 14, 16, 24, 26, 32, 34, 35, 40, 41, 46, 52 …
- `zebra-chain/src/transaction/arbitrary.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 16, 23, 154, 218, 231, 728, 733, 735, 737, 750, 755, 779 …
- `zebra-chain/src/orchard/arbitrary.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 7, 8, 25, 28, 29, 46, 102, 133, 137, 146, 149, 161 …
- `zebra-chain/src/orchard/keys.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 10, 12, 89, 95, 103, 104, 129, 135, 143, 144, 186, 191 …
- `zebra-chain/src/serialization/serde_helpers.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 2, 31, 33, 37, 39, 44, 46, 50, 52, 57, 59, 63 …
- `zebra-chain/src/serialization/serde_helpers.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 5, 7, 11, 13, 18, 20, 24, 26, 84, 85, 89, 90 …
- `zebra-consensus/src/primitives/halo2/tests.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 29, 57, 100, 117, 123, 174, 186, 199, 210, 332, 356, 392 …
- `zebra-consensus/src/primitives/redpallas.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 28, 39, 43, 56, 57, 65, 66, 175, 214, 215, 217, 218 …
- `zebra-chain/src/sapling/arbitrary.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 4, 35, 63, 114, 115, 121, 125, 134, 144, 152, 153
- `zebra-chain/src/history_tree.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 20, 54, 112, 119, 184, 185, 253, 374, 375, 399
- `zebra-consensus/src/metrics.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 42, 43, 173, 175, 178, 180, 183, 185, 188, 190
- `zebra-consensus/src/transaction.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 931, 955, 1513, 1519, 1533, 1538, 1567, 1568, 1576, 1577
- `zebra-chain/src/orchard/shielded_data.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 10, 11, 17, 33, 50, 93, 139, 145, 150
- `zebra-consensus/src/primitives/ed25519.rs` · Ed25519 signatures · consensus · lines 17, 162, 189, 202, 203, 205, 206, 210, 216
- `zebra-state/src/service/finalized_state/zebra_db/shielded.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 54, 90, 128, 229, 245, 271, 283, 781, 830
- `zebra-chain/src/block.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 5, 158, 191, 197, 198, 206, 212, 213
- `zebra-chain/src/sapling/spend.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 12, 57, 92, 129, 148, 279, 286, 354
- `zebra-consensus/src/transaction/tests.rs` · Ed25519 signatures · consensus · lines 24, 2931, 4243, 4278, 4310, 4311, 4386, 4387
- `zebra-consensus/src/transaction/tests.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 24, 2894, 2937, 2961, 4229, 4242, 4278, 4292
- `zebra-state/src/request.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 58, 85, 86, 87, 1541, 1621, 1820, 1826
- `zebra-state/src/service/finalized_state/disk_format/shielded.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 36, 40, 85, 93, 157, 167, 183, 211
- `zebra-chain/src/ironwood.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 25, 33, 34, 47, 51, 57, 63
- `zebra-chain/src/primitives/proofs/halo2.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 15, 17, 24, 26, 32, 38, 49
- `zebra-chain/src/primitives/zcash_primitives.rs` · Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) · consensus · lines 124, 129, 130, 134, 145, 301, 311

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Spend authorisation in a UTXO / script model** (found in: Transaction and block validation, Transparent scripts (secp256k1 ECDSA))
  - [Bitcoin Cash: Hash-based vaults in script today, PQ signature opcodes proposed](../../docs/playbook.md#bch-quantumroot) (live on mainnet)
  - [Pearl: An XMSS signature opcode inside P2MR script trees from genesis](../../docs/playbook.md#pearl-xmss-opcode) (live on mainnet)
- **Aggregated consensus signatures (BLS)** (found in: Sapling / Sprout shielded pools (Groth16 over BLS12-381, RedJubjub))
  - [Ethereum: Hash-based multi-signatures to replace BLS in consensus](../../docs/playbook.md#ethereum-hash-based-multisig) (research)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Orchard / Ironwood shielded pools (Halo2 over Pallas/Vesta, RedPallas), Sapling / Sprout shielded pools (Groth16 over BLS12-381, RedJubjub), Transaction and block validation)
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
