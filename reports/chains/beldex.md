# Post-quantum crypto inventory: Beldex

- **Revision:** `0ec0fb2b07bd16b5a9331960a262edaadfa1b54e`
- **Profile:** beldex
- **Source files scanned:** 918
- **Findings:** 278 total, 221 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 5 | 164 | 1591 |
| 🟢 Quantum-safe | 1 | 4 | 3 |

## PQ readiness: 43/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| migration plan: discussion | +3 |

Migration plan reference: https://blockchainreporter.net/beldex-2026-building-the-next-phase-of-privacy-infrastructure/

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Spend authorisation and anonymity (CLSAG ring signatures, key images, FCMP++)** | consensus | Ed25519 signatures, Pedersen commitments and Bulletproofs (confidential amounts), Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images), X25519 / Curve25519 (key exchange, curve operations) | 24 | A Monero address publishes the public spend and view keys (Ed25519), and every output's one-time key is on-chain. A Shor-capable attacker could derive one-time private keys and spend any output, and link recorded transactions retroactively. FCMP++ (in testing) replaces rings with full-chain membership proofs over a curve cycle and adds some forward secrecy, but it is not a post-quantum scheme. | No Beldex-specific plan. Beldex's 2026 roadmap lists post-quantum research (mainly for BChat messaging) without a protocol design or date; Monero's FCMP++/Jamtis-PQ research is the nearest reference. |
| **Confidential amounts (Pedersen commitments, Bulletproofs+)** | consensus | Ed25519 signatures, Pedersen commitments and Bulletproofs (confidential amounts), Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) | 8 | Amounts are hidden in Pedersen commitments with Bulletproofs+ range proofs. Breaking discrete log enables undetectable inflation and opening of recorded amounts. Monero has no turnstile to bound it. | Post-quantum confidential transactions are an open research problem. |
| **Ed25519 / Curve25519 implementation and key derivation** | core-crypto | Ed25519 signatures, Pedersen commitments and Bulletproofs (confidential amounts), Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images), X25519 / Curve25519 (key exchange, curve operations) | 37 | ref10-based curve operations, key derivation and hardware-wallet paths behind the components above. | PQ key derivation (Jamtis-PQ) and new signature schemes. |
| **Wallet, view keys and output scanning** | wallet | Ed25519 signatures, Pedersen commitments and Bulletproofs (confidential amounts), Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) | 20 | Wallets scan with ECDH-derived view tags; a quantum attacker holding a public address can compute everything the private view key can see. | Jamtis-PQ addresses. |
| **P2P and RPC** | p2p-transport | Ed25519 signatures, Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images), X25519 / Curve25519 (key exchange, curve operations) | 9 | The Levin P2P protocol is unencrypted (privacy relies on Tor/I2P transports), so there is no key exchange for harvest-now-decrypt-later; RPC can use TLS. | None required for PQ specifically. |
| **Master node quorums, POS block signing, flash transactions and uptime proofs (Ed25519)** | consensus | Ed25519 signatures, Pedersen commitments and Bulletproofs (confidential amounts), Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images), X25519 / Curve25519 (key exchange, curve operations) | 8 | Master nodes sign blocks, quorum votes and instant-confirmation (flash) approvals with Ed25519 keys. Forging them would let an attacker produce blocks or approve conflicting flash transactions. | PQ master-node keys and a hard fork; none proposed. |
| **Beldex Name System (BNS) ownership signatures** | wallet | Ed25519 signatures | 2 | Name ownership and updates are authorised with Ed25519 signatures, which a quantum attacker could forge. | Follows the account migration. |

## What users can do now

- Treat on-chain privacy as time-limited against future quantum analysis.
- Do not publish your address where it is not needed; it carries your public keys.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) | 🔴 Shor-broken | privacy | 113 | 729 | lattice-based ring signatures or hash-based membership proofs (research) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 69 | 434 | ML-DSA, SLH-DSA, FN-DSA |
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 22 | 303 | lattice-based commitments, STARK range proofs (research) |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 12 | 123 | X25519MLKEM768 hybrid, ML-KEM |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 1 | 2 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 4 | 3 | — |

**Notes**

- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.
- *Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images):* Spend authorisation and sender anonymity rest on discrete log over Ed25519 (and the Helios/Selene curve cycle for FCMP++). A quantum attacker could forge spends and link recorded history; FCMP++ adds forward secrecy for some outputs but is not a post-quantum scheme.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 737 |
| wallet | 349 |
| core-crypto | 328 |
| test | 275 |
| other | 139 |
| p2p-transport | 38 |

## Call sites to migrate (top 40 of 207, by layer priority)

- `src/ringct/rctSigs.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 36, 39, 48, 76, 79, 107, 112, 118, 124, 126, 131, 133 …
- `src/ringct/rctTypes.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 202, 210, 212, 214, 217, 235, 239, 246, 247, 249, 252, 267 …
- `src/ringct/rctSigs.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 229, 230, 259, 274, 276, 299, 320, 359, 368, 379, 380, 388 …
- `src/cryptonote_core/master_node_list.cpp` · X25519 / Curve25519 (key exchange, curve operations) · consensus · lines 75, 76, 77, 2866, 2904, 2939, 2942, 2943, 2951, 2981, 2988, 2990 …
- `src/cryptonote_core/blockchain.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 149, 2988, 3084, 3100, 3190, 3192, 3194, 3204, 3205, 3207, 3209, 3280 …
- `src/cryptonote_core/tx_pool.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 159, 264, 286, 895, 896, 898, 915, 917, 920, 931, 932, 934 …
- `src/cryptonote_basic/cryptonote_format_utils.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 85, 96, 152, 153, 155, 157, 159, 162, 164, 167, 170, 175 …
- `src/ringct/rctOps.cpp` · Ed25519 signatures · consensus · lines 243, 246, 353, 354, 362, 363, 371, 372, 380, 381, 391, 400 …
- `src/ringct/rctTypes.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 193, 194, 197, 198, 199, 200, 204, 205, 207, 210, 213, 221 …
- `src/ringct/rctTypes.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 171, 304, 308, 309, 312, 335, 352, 378, 387, 405, 426, 428 …
- `src/ringct/bulletproofs.cc` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 44, 47, 474, 476, 479, 481, 485, 772, 775, 795, 809, 827 …
- `src/ringct/bulletproofs_plus.cc` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 52, 56, 504, 506, 509, 511, 515, 777, 780, 790, 801, 822 …
- `src/cryptonote_core/blockchain.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 3146, 3147, 3149, 3169, 3171, 3180, 3182, 3217, 3218, 3220, 3230, 3231 …
- `src/cryptonote_core/master_node_list.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 275, 284, 399, 494, 495, 549, 551, 554, 556, 686, 687, 688 …
- `src/cryptonote_core/cryptonote_core.cpp` · X25519 / Curve25519 (key exchange, curve operations) · consensus · lines 918, 919, 920, 938, 939, 940, 981, 985, 1004, 1022, 1025, 1026 …
- `src/cryptonote_core/master_node_list.cpp` · Ed25519 signatures · consensus · lines 368, 472, 861, 2399, 2401, 2821, 2903, 2936, 2942, 2944, 2978, 2983 …
- `src/cryptonote_core/master_node_list.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 222, 223, 227, 228, 232, 233, 360, 364, 368, 369, 370, 372 …
- `src/ringct/rctSigs.cpp` · Ed25519 signatures · consensus · lines 202, 206, 216, 217, 242, 431, 496, 524, 604, 606, 614, 946 …
- `src/cryptonote_core/cryptonote_core.cpp` · Ed25519 signatures · consensus · lines 915, 916, 917, 920, 932, 933, 939, 961, 962, 965, 978, 2005
- `src/cryptonote_core/master_node_list.h` · X25519 / Curve25519 (key exchange, curve operations) · consensus · lines 158, 169, 171, 415, 416, 464, 474, 533, 536, 730, 731
- `src/cryptonote_basic/cryptonote_boost_serialization.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 241, 258, 349, 353, 366, 368, 383, 396, 398, 403
- `src/cryptonote_core/cryptonote_core.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 1200, 1210, 1273, 1274, 1276, 1278, 1286, 1287, 1289, 1313
- `src/cryptonote_core/cryptonote_tx_utils.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 617, 739, 822, 855, 857, 863, 880, 881, 944, 1135
- `src/cryptonote_core/cryptonote_core.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 1275, 1313, 1734, 1736, 1739, 1754, 1887, 1912, 2592
- `src/cryptonote_basic/cryptonote_boost_serialization.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 71, 73, 288, 349, 372, 383, 402, 403
- `src/cryptonote_basic/tx_extra.h` · Ed25519 signatures · consensus · lines 101, 105, 118, 130, 141, 143, 151, 155
- `src/cryptonote_core/blockchain.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 301, 620, 841, 1071, 1091, 1243, 1486, 1497
- `src/cryptonote_core/pos.cpp` · Ed25519 signatures · consensus · lines 392, 425, 706, 1472, 1523, 1561, 1620, 1642
- `src/ringct/bulletproofs.cc` · Ed25519 signatures · consensus · lines 105, 122, 124, 280, 638, 639, 642, 643
- `src/ringct/bulletproofs.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 41, 42, 43, 44, 45, 46, 47
- `src/ringct/bulletproofs_plus.cc` · Ed25519 signatures · consensus · lines 117, 158, 209, 214, 335, 736, 746
- `src/ringct/bulletproofs_plus.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 39, 40, 41, 42, 43, 44, 45
- `src/cryptonote_core/master_node_voting.cpp` · Ed25519 signatures · consensus · lines 82, 89, 101, 231, 346, 521
- `src/multisig/multisig.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 146, 150, 157, 160, 165, 168
- `src/ringct/rctSigs.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 73, 74, 76, 77, 78, 79
- `src/blockchain_db/lmdb/db_lmdb.cpp` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 1329, 1346, 3448, 3463, 3483
- `src/cryptonote_basic/cryptonote_format_utils.cpp` · Ed25519 signatures · consensus · lines 72, 73, 79, 1650, 1661
- `src/cryptonote_basic/tx_extra.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 505, 508, 519, 537, 540
- `src/cryptonote_core/master_node_list.h` · Ed25519 signatures · consensus · lines 163, 171, 321, 409, 410
- `src/cryptonote_core/tx_pool.h` · Ring signatures and membership proofs (CLSAG/MLSAG, FCMP++ curve trees, key images) · consensus · lines 446, 551, 557, 586, 698

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Spend authorisation in a UTXO / script model** (found in: Beldex Name System (BNS) ownership signatures, Confidential amounts (Pedersen commitments, Bulletproofs+), Spend authorisation and anonymity (CLSAG ring signatures, key images, FCMP++))
  - [Bitcoin Cash: Hash-based vaults in script today, PQ signature opcodes proposed](../../docs/playbook.md#bch-quantumroot) (live on mainnet)
  - [Pearl: An XMSS signature opcode inside P2MR script trees from genesis](../../docs/playbook.md#pearl-xmss-opcode) (live on mainnet)
- **Validator block and vote signatures** (found in: Master node quorums, POS block signing, flash transactions and uptime proofs (Ed25519))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Shielded and confidential transactions** (found in: Confidential amounts (Pedersen commitments, Bulletproofs+), Master node quorums, POS block signing, flash transactions and uptime proofs (Ed25519), Spend authorisation and anonymity (CLSAG ring signatures, key images, FCMP++))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
