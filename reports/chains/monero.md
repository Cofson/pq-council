# Post-quantum crypto inventory: Monero

- **Revision:** `4e838fba13ff4f0f279b072d9ab60c38af7a94b6`
- **Profile:** monero
- **Source files scanned:** 989
- **Findings:** 288 total, 172 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 5 | 131 | 1642 |
| 🟢 Quantum-safe | 2 | 3 | 3 |
| 🔵 Post-quantum | 1 | 1 | 0 |
| ⚪ Non-security | 1 | 1 | 2 |

## PQ readiness: 43/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| migration plan: discussion | +3 |

Migration plan reference: https://www.monero.how/monero-weekly-roundup/issue-6

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Spend authorisation and anonymity (CLSAG ring signatures, key images, FCMP++)** | consensus | Ed25519 signatures, MuSig2 multisignatures (secp256k1), Pedersen commitments and Bulletproofs (confidential amounts), Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) | 47 | A Monero address publishes the public spend and view keys (Ed25519), and every output's one-time key is on-chain. A Shor-capable attacker could derive one-time private keys and spend any output, and link recorded transactions retroactively. FCMP++ (in testing) replaces rings with full-chain membership proofs over a curve cycle and adds some forward secrecy, but it is not a post-quantum scheme. | MRL's roadmap: FCMP++ and Carrot first, then Jamtis-PQ for post-quantum privacy (not soundness), then a fully post-quantum protocol. Developers have proposed contracting a dedicated research team. |
| **Confidential amounts (Pedersen commitments, Bulletproofs+)** | consensus | Ed25519 signatures, Pedersen commitments and Bulletproofs (confidential amounts), Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) | 8 | Amounts are hidden in Pedersen commitments with Bulletproofs+ range proofs. Breaking discrete log enables undetectable inflation and opening of recorded amounts. Monero has no turnstile to bound it. | Post-quantum confidential transactions are an open research problem. |
| **Ed25519 / Curve25519 implementation and key derivation** | core-crypto | Ed25519 signatures, Pedersen commitments and Bulletproofs (confidential amounts), Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images), X25519 / Curve25519 (key exchange, curve operations) | 43 | ref10-based curve operations, key derivation and hardware-wallet paths behind the components above. | PQ key derivation (Jamtis-PQ) and new signature schemes. |
| **Wallet, view keys and output scanning** | wallet | Ed25519 signatures, Pedersen commitments and Bulletproofs (confidential amounts), Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) | 16 | Wallets scan with ECDH-derived view tags; a quantum attacker holding a public address can compute everything the private view key can see. | Jamtis-PQ addresses. |
| **P2P and RPC** | p2p-transport | Ed25519 signatures, Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images), X25519 / Curve25519 (key exchange, curve operations) | 12 | The Levin P2P protocol is unencrypted (privacy relies on Tor/I2P transports), so there is no key exchange for harvest-now-decrypt-later; RPC can use TLS. | None required for PQ specifically. |

## What users can do now

- Treat on-chain privacy as time-limited against future quantum analysis.
- Do not publish your address where it is not needed; it carries your public keys.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) | 🔴 Shor-broken | privacy | 85 | 1012 | lattice-based ring signatures or hash-based membership proofs (research) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 52 | 300 | ML-DSA, SLH-DSA, FN-DSA |
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 23 | 299 | lattice-based commitments, STARK range proofs (research) |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 5 | 31 | X25519MLKEM768 hybrid, ML-KEM |
| MuSig2 multisignatures (secp256k1) | 🔴 Shor-broken | signature | 2 | 0 | threshold/multi-sig PQ schemes (research), SLH-DSA k-of-n |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 2 | 3 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 1 | 0 | — |
| ML-KEM (Kyber) | 🔵 Post-quantum | key-exchange | 1 | 0 | — |
| SipHash | ⚪ Non-security | dos-protection | 1 | 2 | — |

**Notes**

- *Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images):* Spend authorisation and sender anonymity rest on discrete log over Ed25519 (and the Helios/Selene curve cycle for FCMP++). A quantum attacker could forge spends and link recorded history; FCMP++ adds forward secrecy for some outputs but is not a post-quantum scheme.
- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.
- *ML-KEM (Kyber):* Structured (module) lattice. Nov 2026 research lowered long-term confidence in structured lattices; deploy as a hybrid with ECDH and keep crypto agility.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 901 |
| test | 749 |
| core-crypto | 338 |
| wallet | 318 |
| other | 49 |
| p2p-transport | 36 |

## Call sites to migrate (top 40 of 156, by layer priority)

- `src/fcmp_pp/tower_cycle.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 34, 46, 48, 49, 51, 54, 56, 59, 61, 64, 66, 67 …
- `src/ringct/rctSigs.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 38, 39, 57, 85, 88, 116, 128, 134, 140, 142, 147, 149 …
- `src/fcmp_pp/curve_trees.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 33, 34, 45, 46, 47, 51, 71, 72, 73, 74, 140, 142 …
- `src/fcmp_pp/fcmp_pp_rust/fcmp++.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 44, 45, 53, 56, 57, 63, 66, 67, 69, 70, 71, 72 …
- `src/fcmp_pp/fcmp_pp_rust/src/lib.rs` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 15, 16, 17, 21, 52, 53, 55, 56, 58, 59, 61, 62 …
- `src/ringct/rctSigs.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 42, 43, 119, 123, 246, 247, 266, 317, 356, 365, 371, 372 …
- `src/ringct/rctTypes.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 200, 208, 210, 212, 215, 237, 244, 245, 247, 250, 269, 270 …
- `src/fcmp_pp/fcmp_pp_types.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 29, 34, 62, 65, 69, 72, 76, 81, 82, 84, 86, 88 …
- `src/fcmp_pp/fcmp_pp_types.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 39, 42, 48, 49, 50, 51, 53, 55, 56, 57, 58, 61 …
- `src/ringct/rctOps.cpp` · Ed25519 signatures · consensus · lines 274, 277, 374, 396, 397, 405, 406, 414, 415, 423, 424, 434 …
- `src/cryptonote_basic/cryptonote_format_utils.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 94, 150, 151, 152, 154, 156, 159, 161, 164, 167, 172, 174 …
- `src/multisig/multisig_tx_builder_ringct.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 106, 595, 712, 714, 718, 728, 741, 743, 760, 761, 764, 765 …
- `src/ringct/rctTypes.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 232, 233, 236, 237, 238, 239, 243, 244, 246, 249, 252, 260 …
- `src/blockchain_db/lmdb/db_lmdb.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 47, 1358, 1375, 1395, 1408, 1436, 1448, 1484, 1701, 1740, 1865, 2031 …
- `src/ringct/bulletproofs.cc` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 45, 48, 475, 477, 480, 482, 486, 773, 776, 796, 810, 828 …
- `src/ringct/bulletproofs_plus.cc` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 52, 55, 502, 504, 507, 509, 513, 775, 778, 788, 799, 820 …
- `src/cryptonote_core/tx_pool.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 520, 550, 553, 1346, 1352, 1353, 1384, 1399, 1404, 1409, 1410, 1438 …
- `src/fcmp_pp/verify.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 31, 32, 36, 38, 42, 44, 45, 49, 51, 53, 55, 57 …
- `src/ringct/rctSigs.cpp` · Ed25519 signatures · consensus · lines 219, 223, 233, 234, 257, 410, 437, 508, 585, 587, 595, 872 …
- `src/ringct/rctTypes.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 169, 415, 491, 493, 494, 504, 505, 509, 516, 520, 609, 737 …
- `src/fcmp_pp/tower_cycle.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 32, 33, 38, 72, 76, 77, 78, 79, 104, 108, 109, 110 …
- `src/cryptonote_basic/cryptonote_format_utils.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 418, 447, 522, 1986, 2003, 2021, 2090, 2097, 2098, 2099, 2100, 2101 …
- `src/blockchain_db/blockchain_db.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 43, 44, 538, 550, 559, 594, 603, 696, 737, 751, 1683, 1692 …
- `src/cryptonote_core/blockchain.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 113, 2846, 2852, 2854, 2860, 3154, 3235, 3238, 3384, 4015, 5058, 5070 …
- `src/blockchain_db/lmdb/db_lmdb.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 33, 207, 306, 308, 331, 432, 434, 440, 442, 453, 455, 473
- `src/cryptonote_core/cryptonote_core.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 906, 908, 911, 981, 1019, 1046, 1525, 1527, 1530, 1532
- `src/fcmp_pp/fcmp_pp_serialization.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 31, 40, 45, 50, 51, 53, 54, 56, 57, 59
- `src/multisig/multisig_tx_builder_ringct.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 40, 41, 538, 539, 542, 544, 570, 572, 576, 578
- `src/cryptonote_core/blockchain.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 3023, 3024, 3026, 3109, 3110, 3112, 3122, 3123, 3125
- `src/cryptonote_core/tx_verification_utils.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 64, 70, 74, 75, 80, 82, 167, 168, 198
- `src/blockchain_db/testdb.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 38, 115, 121, 122, 124, 127, 128, 138
- `src/fcmp_pp/curve_trees.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 32, 40, 227, 228, 229, 236, 237, 241
- `src/ringct/bulletproofs.cc` · Ed25519 signatures · consensus · lines 106, 123, 125, 281, 639, 640, 643, 644
- `src/ringct/rctSigs.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 49, 77, 78, 80, 81, 82, 83, 144
- `src/blockchain_db/blockchain_db.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 34, 335, 370, 403, 628, 633, 700
- `src/cryptonote_basic/cryptonote_boost_serialization.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 228, 245, 331, 344, 346, 374, 376
- `src/cryptonote_core/tx_pool.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 311, 322, 332, 522, 592, 594, 605
- `src/fcmp_pp/verify.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 36, 38, 41, 44, 46, 48, 50
- `src/multisig/multisig.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 70, 74, 84, 93, 96, 105, 110
- `src/ringct/bulletproofs.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 41, 42, 43, 44, 45, 46, 47

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Spend authorisation in a UTXO / script model** (found in: Confidential amounts (Pedersen commitments, Bulletproofs+), Spend authorisation and anonymity (CLSAG ring signatures, key images, FCMP++), Wallet, view keys and output scanning)
  - [Bitcoin Cash: Hash-based vaults in script today, PQ signature opcodes proposed](../../docs/playbook.md#bch-quantumroot) (live on mainnet)
  - [Pearl: An XMSS signature opcode inside P2MR script trees from genesis](../../docs/playbook.md#pearl-xmss-opcode) (live on mainnet)
- **Shielded and confidential transactions** (found in: Confidential amounts (Pedersen commitments, Bulletproofs+), Spend authorisation and anonymity (CLSAG ring signatures, key images, FCMP++))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
