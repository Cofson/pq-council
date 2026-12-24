# Post-quantum crypto inventory: Midnight node

- **Revision:** `10b98ec6a167327eab52afc86c4cee65166ceb84`
- **Profile:** midnight
- **Source files scanned:** 746
- **Findings:** 161 total, 149 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 8 | 100 | 490 |
| 🟢 Quantum-safe | 3 | 20 | 55 |

## PQ readiness: 43/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| migration plan: discussion | +3 |

Migration plan reference: https://lf-decentralized-trust-labs.github.io/labs/lfdt/nightstream.html

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Ledger transactions (Schnorr-signed unshielded intents, ZK-proven shielded transfers)** | consensus | ECDSA over secp256k1, Pedersen commitments and Bulletproofs (confidential amounts), Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub), Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 57 | Unshielded tokens and DUST are authorised with elliptic-curve Schnorr signatures, and shielded transfers with zero-knowledge proofs (PLONK over BLS12-381) and elliptic-curve commitments. A quantum attacker could forge signatures and proofs, and break the privacy of recorded transactions. | Input Output has announced research to replace the PLONK/Halo2 core with a lattice-based design (Nightstream); no specification or date. |
| **Block production and finality (AURA, GRANDPA, BEEFY session keys)** | consensus | ECDSA over secp256k1, Ed25519 signatures, Elliptic-curve VRF (ECVRF), Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas), Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 20 | Committee members author blocks and vote on finality with sr25519, Ed25519 and ECDSA (BEEFY) session keys. Forged votes could finalise conflicting histories. | PQ session keys via Substrate; Polkadot SDK work (draft RFC) would be the source. |
| **Cardano partner-chain links (committee selection, cNIGHT observation, federated authority)** | consensus | ECDSA over secp256k1, Ed25519 signatures, Sr25519 (Schnorrkel, Schnorr over Ristretto25519), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 16 | Midnight reads Cardano for its block-producer committee and bridged NIGHT, and governance acts through federated-authority signatures. It inherits Cardano's Ed25519 exposure and adds secp256k1 committee keys. | Depends on Cardano's and the partner-chain toolkit's migration. |

## What users can do now

- Treat shielded privacy as time-limited against future quantum analysis.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 🔴 Shor-broken | signature | 36 | 196 | ML-DSA, SLH-DSA, FN-DSA |
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 46 | 134 | lattice-based commitments, STARK range proofs (research) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 18 | 74 | ML-DSA, SLH-DSA, FN-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 16 | 58 | ML-DSA, SLH-DSA, FN-DSA |
| Elliptic-curve VRF (ECVRF) | 🔴 Shor-broken | consensus-randomness | 6 | 11 | PQ VRF (research) |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 3 | 8 | PQ HD derivation (research) |
| Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) | 🔴 Shor-broken | privacy | 1 | 6 | STARK/FRI-based shielded protocols |
| Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) | 🔴 Shor-broken | privacy | 3 | 3 | STARK/FRI-based shielded protocols |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 15 | 42 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 3 | 11 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 2 | 2 | — |

**Notes**

- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.
- *Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub):* A Shor-capable attacker could break proof soundness (forging shielded value) and recover keys from published values; shielded history is exposed to retroactive analysis.
- *Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas):* Halo2 uses inner-product-argument commitments over Pallas/Vesta (no trusted setup, but discrete-log based). Shor breaks proof soundness and RedPallas spend-authorisation signatures.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 434 |
| other | 45 |
| test | 18 |
| p2p-transport | 11 |
| bench | 4 |

## Call sites to migrate (top 40 of 121, by layer priority)

- `node/src/aura_to_babe_migration_keystore.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 58, 68, 82, 85, 86, 88, 92, 102, 106, 107, 110, 113 …
- `node/src/babe_key_readiness/probe.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 30, 129, 130, 151, 152, 153, 168, 174, 215, 229, 231, 256 …
- `partner-chains/toolkit/committee-selection/authority-selection-inherents/src/filter_invalid_candidates.rs` · ECDSA over secp256k1 · consensus · lines 109, 130, 148, 233, 257, 260, 319, 333, 448, 522, 524, 539 …
- `node/src/aura_to_babe_migration_keystore.rs` · Ed25519 signatures · consensus · lines 149, 152, 153, 156, 160, 161, 164, 167, 169, 170, 476, 478 …
- `node/src/committee_membership.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 36, 38, 129, 158, 173, 176, 200, 222, 223, 226, 228
- `partner-chains/toolkit/sidechain/domain/src/lib.rs` · Ed25519 signatures · consensus · lines 43, 572, 574, 577, 599, 600, 1138, 1139, 1143, 1144
- `ledger/helpers/src/ledger_10/types.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 30, 191, 202, 209, 210, 222, 225, 232
- `ledger/helpers/src/ledger_8/types.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 30, 191, 202, 209, 210, 222, 225, 232
- `ledger/helpers/src/ledger_9/types.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 30, 191, 202, 209, 210, 222, 225, 232
- `primitives/mainchain-follower/src/data_source/federated_authority_observation_mock.rs` · Ed25519 signatures · consensus · lines 17, 21, 42, 46, 50, 55, 59, 63
- `primitives/mainchain-follower/src/data_source/federated_authority_observation_mock.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 20, 21, 40, 44, 48, 53, 57, 61
- `ledger/helpers/unsafe/src/ledger_10/transaction.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 19, 28, 32, 84, 205, 528, 544
- `ledger/helpers/unsafe/src/ledger_8/transaction.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 19, 28, 32, 84, 205, 528, 544
- `ledger/helpers/unsafe/src/ledger_9/transaction.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 19, 28, 32, 84, 205, 528, 544
- `node/src/session_key_check.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 26, 101, 137, 138, 152, 159, 168
- `pallets/consensus-engine/src/mock.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 96, 151, 154, 170, 171, 230, 246
- `primitives/federated-authority-observation/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 37, 73, 92, 103, 107, 108, 256
- `ledger/helpers/unsafe/src/indexer_client.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 98, 700, 1024, 1026, 1048, 1470
- `node/src/aura_to_babe_migration_keystore.rs` · ECDSA over secp256k1 · consensus · lines 173, 181, 188, 190, 197, 199
- `partner-chains/toolkit/cli/commands/src/key_params.rs` · Ed25519 signatures · consensus · lines 28, 34, 39, 41, 46, 49
- `partner-chains/toolkit/committee-selection/authority-selection-inherents/src/filter_invalid_candidates.rs` · Ed25519 signatures · consensus · lines 11, 310, 311, 451, 508, 700
- `partner-chains/toolkit/committee-selection/authority-selection-inherents/src/tests.rs` · ECDSA over secp256k1 · consensus · lines 59, 61, 62, 74, 162, 163
- `partner-chains/toolkit/sidechain/domain/src/lib.rs` · ECDSA over secp256k1 · consensus · lines 668, 669, 757, 758, 760, 761
- `ledger/helpers/unsafe/src/ledger_10/proving.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 15, 28, 32, 55, 59
- `ledger/helpers/unsafe/src/ledger_8/proving.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 15, 28, 32, 55, 59
- `ledger/helpers/unsafe/src/ledger_9/proving.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 15, 102, 106, 129, 133
- `pallets/consensus-engine/src/mock.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 25, 119, 231, 247, 250
- `partner-chains/toolkit/committee-selection/authority-selection-inherents/src/tests.rs` · Ed25519 signatures · consensus · lines 12, 85, 106, 370, 446
- `partner-chains/toolkit/sidechain/domain/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 43, 1113, 1114, 1118, 1119
- `primitives/mainchain-follower/src/data_source/federated_authority_observation.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 308, 317, 319, 320, 326
- `runtime/src/mock.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 28, 34, 163, 167, 480
- `runtime/src/mock.rs` · ECDSA over secp256k1 · consensus · lines 68, 80, 93, 541, 542
- `ledger/helpers/unsafe/src/ledger_10/intent.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 17, 136, 360, 361
- `ledger/helpers/unsafe/src/ledger_8/intent.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 17, 136, 360, 361
- `ledger/helpers/unsafe/src/ledger_9/intent.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 17, 136, 360, 361
- `node/src/aura_to_babe_migration_keystore.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 373, 384, 394, 405
- `partner-chains/toolkit/cli/commands/src/key_params.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 7, 11, 12, 21
- `runtime/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 69, 166, 228, 232
- `ledger/helpers/unsafe/src/ledger_10/contract/call.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 19, 39, 40
- `ledger/helpers/unsafe/src/ledger_10/contract/deploy.rs` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 19, 38, 39

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Cardano partner-chain links (committee selection, cNIGHT observation, federated authority), Ledger transactions (Schnorr-signed unshielded intents, ZK-proven shielded transfers))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Block production and finality (AURA, GRANDPA, BEEFY session keys))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Pairing- or curve-based proof systems** (found in: Ledger transactions (Schnorr-signed unshielded intents, ZK-proven shielded transfers))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)
- **Shielded and confidential transactions** (found in: Ledger transactions (Schnorr-signed unshielded intents, ZK-proven shielded transfers))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
