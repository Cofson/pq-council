# Post-quantum crypto inventory: Lighthouse (Ethereum consensus client)

- **Revision:** `b31bb4ede94963a33392ab1925f530650dd70ea0`
- **Profile:** lighthouse
- **Source files scanned:** 973
- **Findings:** 350 total, 264 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 7 | 214 | 1382 |
| 🟢 Quantum-safe | 3 | 12 | 31 |
| ⚪ Non-security | 1 | 1 | 0 |

## PQ readiness: 48/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| migration plan: proposal | +8 |

Migration plan reference: https://pq.ethereum.org/

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Block, attestation and slashing verification (BLS signature sets)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), KZG polynomial commitments | 110 | Every block proposal, attestation, aggregate, slashing and voluntary exit is a BLS12-381 signature. A Shor-capable attacker who forges validator signatures can propose and attest in other validators' names, finalise conflicting checkpoints or get honest validators slashed. | A draft (EIP-8530, December 2026) replaces BLS with hash-based leanXMSS signatures and replaces aggregate signatures with STARK proofs. It needs a consensus-layer hard fork, and every validator must register a new key beforehand (EIP-8483). |
| **Validator client signing and slashing protection** | wallet | BLS signatures (BLS12-381 / BN254 pairings), KZG polynomial commitments | 34 | The validator client holds BLS signing keys and signs duties. Keys can be derived from a mnemonic, so a broken BLS public key exposes the signing key but not other keys from the same mnemonic. | leanXMSS keys are stateful: signing two different messages at one leaf lets anyone forge signatures at it (EIP-8530). Running one key on several machines, or restoring it without its signing history, becomes more dangerous than with BLS. |
| **Validator keys, deposits and withdrawal credentials** | wallet | BLS signatures (BLS12-381 / BN254 pairings) | 7 | Validators with legacy 0x00 withdrawal credentials are controlled by a BLS withdrawal key: forging it redirects the stake. 0x01/0x02 credentials point to an execution address, which inherits that address's secp256k1 exposure. EIP-2335 keystores use scrypt/PBKDF2 and AES-128-CTR (Grover-weakened, not Shor-broken). | Withdrawal credentials pointing to PQ-capable smart accounts once those exist on the execution layer. |
| **Sync committees and light-client data** | consensus | BLS signatures (BLS12-381 / BN254 pairings) | 1 | Sync committees sign chain heads with aggregated BLS signatures, and light clients and bridges trust them. Forged aggregates let an attacker feed light clients a fake chain. | No post-quantum sync committee is planned: the draft that replaces BLS (EIP-8530) removes sync committees and the light-client protocol, so light clients and bridges that follow Ethereum through them stop working at that fork. |
| **Blobs and PeerDAS (KZG commitments and cell proofs)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), KZG polynomial commitments | 9 | Blob commitments and PeerDAS cell proofs are KZG (pairings plus a trusted setup). Breaking them lets an attacker open commitments to different data, undermining rollup data availability. | Hash-based (FRI/STARK-style) data-availability commitments, listed as "PQ blobs" on the EF roadmap. |
| **Builder API (MEV-Boost bids and payloads)** | consensus | BLS signatures (BLS12-381 / BN254 pairings) | 7 | Builder bids and validator registrations are BLS-signed; forged bids or registrations could redirect proposer payments. | Follows the validator signature migration. |
| **libp2p networking (discv5 ENR identity, Noise handshake, gossipsub)** | p2p-transport | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, KZG polynomial commitments, X25519 / Curve25519 (key exchange, curve operations), secp256k1 key generation / tweaking (incl. BIP32 derivation), secp256k1 node identity (enode v4 / ENR) | 24 | Node identities are secp256k1 ENR keys and libp2p sessions use the Noise handshake (X25519). Forged identities help eclipse attacks, and recorded gossip is exposed to harvest-now-decrypt-later (low sensitivity, since most gossip is public). | PQ libp2p identities and a hybrid Noise/ML-KEM handshake. |
| **BLS and KZG library wrappers** | vendored-crypto-library | BLS signatures (BLS12-381 / BN254 pairings) | 6 | Implementations (blst) behind the components above. | PQ signature library behind the same interface. |

## What users can do now

- Under the current drafts, register a post-quantum key for each validator before the migration fork. A validator with no registered key is exited at the fork and becomes withdrawable only after a long delay (EIP-8530). Only compounding (0x02) validators can register, so 0x01 validators must first switch with a consolidation request (EIP-7251) and 0x00 validators must first change to an execution address (EIP-8483).
- Keep mnemonic backups available and offline; the registration is sent from the withdrawal address.
- With post-quantum validator keys, never run one key in two places at once and never restore a key without its slashing-protection and signing history.
- Move any remaining 0x00 (BLS) withdrawal credentials to an execution address now. Under the current post-quantum draft (EIP-8530), stake still on 0x00 at that fork has no withdrawal address and stays locked.
- Prefer a withdrawal address that has never sent a transaction, or a smart account that can rotate its signer.
- If you rely on a light client, or on a bridge that follows Ethereum through sync-committee signatures, ask how it will follow Ethereum after a post-quantum fork.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 80 | 908 | FRI / hash-based commitments |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 147 | 391 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| secp256k1 node identity (enode v4 / ENR) | 🔴 Shor-broken | p2p-identity | 13 | 48 | ML-DSA / SLH-DSA identity schemes |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 7 | 20 | PQ HD derivation (research) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 1 | 9 | ML-DSA, SLH-DSA, FN-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 2 | 4 | ML-DSA, SLH-DSA, FN-DSA |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 1 | 2 | X25519MLKEM768 hybrid, ML-KEM |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 7 | 19 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 2 | 7 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 3 | 5 | — |
| SipHash | ⚪ Non-security | dos-protection | 1 | 0 | — |

**Notes**

- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 996 |
| test | 441 |
| other | 127 |
| p2p-transport | 113 |
| vendored-crypto-library | 85 |
| wallet | 61 |
| bench | 15 |

## Call sites to migrate (top 40 of 245, by layer priority)

- `beacon_node/beacon_chain/src/kzg_utils.rs` · KZG polynomial commitments · consensus · lines 2, 3, 14, 17, 23, 25, 33, 37, 42, 44, 45, 46 …
- `consensus/state_processing/src/per_block_processing/signature_sets.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 5, 98, 105, 148, 176, 183, 187, 202, 210, 216, 239, 247 …
- `beacon_node/beacon_chain/src/test_utils.rs` · KZG polynomial commitments · consensus · lines 5, 42, 43, 62, 121, 122, 123, 126, 127, 128, 129, 132 …
- `consensus/types/src/data/blob_sidecar.rs` · KZG polynomial commitments · consensus · lines 6, 25, 65, 66, 68, 116, 123, 126, 129, 134, 135, 137 …
- `consensus/types/src/data/partial_data_column_sidecar.rs` · KZG polynomial commitments · consensus · lines 6, 10, 55, 56, 58, 59, 69, 91, 127, 131, 146, 148 …
- `beacon_node/beacon_chain/src/data_availability_checker/overflow_lru_cache.rs` · KZG polynomial commitments · consensus · lines 3, 8, 9, 18, 30, 71, 72, 80, 96, 140, 151, 163 …
- `beacon_node/beacon_chain/src/data_availability_checker.rs` · KZG polynomial commitments · consensus · lines 1, 11, 32, 35, 37, 82, 117, 139, 338, 340, 360, 361 …
- `consensus/types/src/data/data_column_sidecar.rs` · KZG polynomial commitments · consensus · lines 6, 31, 98, 99, 100, 102, 103, 108, 125, 127, 128, 183 …
- `crypto/kzg/src/lib.rs` · KZG polynomial commitments · consensus · lines 1, 2, 10, 11, 32, 34, 44, 46, 57, 63, 67, 99 …
- `beacon_node/beacon_chain/src/data_column_verification.rs` · KZG polynomial commitments · consensus · lines 3, 14, 34, 77, 372, 430, 463, 483, 514, 522, 527, 547 …
- `beacon_node/beacon_chain/src/partial_data_column_assembler.rs` · KZG polynomial commitments · consensus · lines 2, 32, 33, 40, 60, 98, 175, 186, 188, 283, 284, 287 …
- `beacon_node/beacon_chain/src/pending_payload_cache/mod.rs` · KZG polynomial commitments · consensus · lines 15, 21, 37, 38, 41, 105, 113, 120, 319, 322, 328, 331 …
- `beacon_node/beacon_chain/src/blob_verification.rs` · KZG polynomial commitments · consensus · lines 1, 3, 15, 21, 27, 33, 36, 38, 39, 47, 48, 85 …
- `beacon_node/beacon_chain/src/fetch_blobs/mod.rs` · KZG polynomial commitments · consensus · lines 16, 20, 35, 44, 76, 78, 100, 114, 133, 136, 138, 192 …
- `beacon_node/beacon_chain/src/builder.rs` · KZG polynomial commitments · consensus · lines 12, 31, 113, 133, 155, 497, 580, 1055, 1065, 1072, 1480, 1486 …
- `beacon_node/beacon_chain/src/beacon_chain.rs` · KZG polynomial commitments · consensus · lines 33, 34, 119, 549, 614, 3388, 3633, 3648, 3743, 3953, 3987, 4344 …
- `crypto/kzg/src/kzg_commitment.rs` · KZG polynomial commitments · consensus · lines 17, 19, 27, 31, 32, 37, 51, 69, 78, 88, 95, 96 …
- `crypto/kzg/src/kzg_proof.rs` · KZG polynomial commitments · consensus · lines 12, 14, 23, 29, 35, 36, 41, 59, 68, 78, 85, 86 …
- `consensus/state_processing/src/per_block_processing/block_signature_verifier.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 8, 98, 101, 102, 196, 214, 240, 299, 332, 359, 373, 395 …
- `beacon_node/beacon_chain/src/test_utils.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 26, 28, 92, 2178, 2276, 2868, 2874, 2880, 2947, 2953, 2964, 2970 …
- `beacon_node/beacon_chain/src/metrics.rs` · KZG polynomial commitments · consensus · lines 2103, 2105, 2106, 2109, 2111, 2112, 2120, 2125, 2129, 2135, 2171, 2179 …
- `consensus/types/src/core/eth_spec.rs` · KZG polynomial commitments · consensus · lines 108, 114, 326, 327, 330, 341, 342, 396, 397, 501, 502, 503 …
- `beacon_node/beacon_chain/src/fetch_blobs/tests.rs` · KZG polynomial commitments · consensus · lines 3, 355, 373, 397, 419, 707, 708, 769, 906, 907, 935, 940
- `beacon_node/http_api/src/beacon/execution_payload_envelopes.rs` · KZG polynomial commitments · consensus · lines 35, 212, 216, 218, 220, 223, 284, 503, 534, 538, 543
- `consensus/types/src/block/beacon_block_body.rs` · KZG polynomial commitments · consensus · lines 36, 228, 340, 343, 344, 345, 355, 356, 368, 375, 377
- `consensus/types/src/kzg_ext/mod.rs` · KZG polynomial commitments · consensus · lines 3, 18, 20, 21, 27, 30, 38, 40, 41, 50, 78
- `beacon_node/beacon_chain/src/pending_payload_cache/pending_column.rs` · KZG polynomial commitments · consensus · lines 1, 9, 23, 36, 59, 67, 81, 94, 101, 109
- `beacon_node/beacon_chain/src/pending_payload_cache/pending_components.rs` · KZG polynomial commitments · consensus · lines 5, 79, 86, 96, 99, 111, 122, 125, 178, 179
- `consensus/types/src/attestation/attestation.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 6, 90, 139, 157, 170, 330, 793, 839, 857
- `beacon_node/beacon_chain/src/data_availability_checker/error.rs` · KZG polynomial commitments · consensus · lines 1, 7, 9, 10, 11, 12, 13, 60
- `beacon_node/beacon_chain/src/attestation_verification/batch.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 17, 19, 20, 71, 81, 108, 194
- `beacon_node/beacon_chain/src/historical_data_columns.rs` · KZG polynomial commitments · consensus · lines 6, 8, 11, 32, 141, 182, 192
- `beacon_node/beacon_chain/src/sync_committee_verification.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 33, 34, 41, 632, 640, 665, 686
- `beacon_node/beacon_chain/src/block_verification.rs` · KZG polynomial commitments · consensus · lines 61, 107, 708, 818, 832, 834
- `beacon_node/beacon_chain/src/attestation_verification.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 43, 56, 1521, 1529, 1548
- `beacon_node/beacon_chain/src/block_production/gloas.rs` · KZG polynomial commitments · consensus · lines 34, 67, 867, 874, 882
- `beacon_node/beacon_chain/src/fetch_blobs/fetch_blobs_beacon_adapter.rs` · KZG polynomial commitments · consensus · lines 1, 10, 35, 36, 127
- `beacon_node/beacon_chain/src/observed_data_sidecars.rs` · KZG polynomial commitments · consensus · lines 279, 280, 282, 284, 301
- `beacon_node/beacon_chain/src/pending_payload_envelopes.rs` · KZG polynomial commitments · consensus · lines 9, 13, 72, 190, 193
- `consensus/state_processing/src/per_block_processing.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 8, 9, 311, 339, 783

## Value behind already-revealed keys

An Ethereum account reveals its public key the first time it sends a transaction, and keeps the same key afterwards. Just over half of the ether outside staking sits in such accounts.

Published estimates (PQ Council does not measure this; scopes differ, so the numbers do too):

| Estimate | What is counted | Data | Source |
|---|---|---|---|
| 54.6% of execution-layer ETH (about 42M of 76.7M ETH); 61% of staked ETH withdraws to exposed accounts | Externally owned accounts that have sent at least one transaction. Keys revealed only through permits or EIP-7702 authorisations are not counted, so this is a lower bound. Contracts (12.0%) are counted separately. | 3-4 November 2026 (block 26,344,089) | [Jin, Liao, Chen, Li, Liu: Correctable Enrollment and One-Transaction Seed Proofs for Ethereum's Post-Quantum Migration (arXiv 2611.25663)](https://arxiv.org/abs/2611.25663) |
| over 65% of ether | Ether in addresses whose public key has been published; ERC-20 tokens left out. | not stated (earlier analysis) | [Deloitte: Quantum risk to the Ethereum blockchain](https://www.deloitte.com/nl/en/services/consulting-risk/perspectives/quantum-risk-to-the-ethereum-blockchain.html) |

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Aggregated consensus signatures (BLS)** (found in: , Blobs and PeerDAS (KZG commitments and cell proofs), Block, attestation and slashing verification (BLS signature sets))
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: , Blobs and PeerDAS (KZG commitments and cell proofs), Block, attestation and slashing verification (BLS signature sets))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
