# Post-quantum crypto inventory: Prysm (Ethereum consensus client)

- **Revision:** `536398569e03cf34f2cfd6d171ff0c47690d3e18`
- **Profile:** prysm
- **Source files scanned:** 3820
- **Findings:** 746 total, 371 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 7 | 287 | 1767 |
| 🟢 Quantum-safe | 5 | 52 | 1089 |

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
| **Block, attestation and slashing verification (BLS signature sets)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), KZG polynomial commitments | 112 | Every block proposal, attestation, aggregate, slashing and voluntary exit is a BLS12-381 signature. A Shor-capable attacker who forges validator signatures can propose and attest in other validators' names, finalise conflicting checkpoints or get honest validators slashed. | A draft (EIP-8530, December 2026) replaces BLS with hash-based leanXMSS signatures and replaces aggregate signatures with STARK proofs. It needs a consensus-layer hard fork, and every validator must register a new key beforehand (EIP-8483). |
| **Validator client signing and slashing protection** | wallet | BLS signatures (BLS12-381 / BN254 pairings), KZG polynomial commitments, Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 42 | The validator client holds BLS signing keys and signs duties. Keys can be derived from a mnemonic, so a broken BLS public key exposes the signing key but not other keys from the same mnemonic. | leanXMSS keys are stateful: signing two different messages at one leaf lets anyone forge signatures at it (EIP-8530). Running one key on several machines, or restoring it without its signing history, becomes more dangerous than with BLS. |
| **Validator keys, deposits and withdrawal credentials** | wallet | BLS signatures (BLS12-381 / BN254 pairings), KZG polynomial commitments | 23 | Validators with legacy 0x00 withdrawal credentials are controlled by a BLS withdrawal key: forging it redirects the stake. 0x01/0x02 credentials point to an execution address, which inherits that address's secp256k1 exposure. EIP-2335 keystores use scrypt/PBKDF2 and AES-128-CTR (Grover-weakened, not Shor-broken). | Withdrawal credentials pointing to PQ-capable smart accounts once those exist on the execution layer. |
| **Sync committees and light-client data** | consensus | BLS signatures (BLS12-381 / BN254 pairings) | 5 | Sync committees sign chain heads with aggregated BLS signatures, and light clients and bridges trust them. Forged aggregates let an attacker feed light clients a fake chain. | No post-quantum sync committee is planned: the draft that replaces BLS (EIP-8530) removes sync committees and the light-client protocol, so light clients and bridges that follow Ethereum through them stop working at that fork. |
| **Blobs and PeerDAS (KZG commitments and cell proofs)** | consensus | KZG polynomial commitments | 6 | Blob commitments and PeerDAS cell proofs are KZG (pairings plus a trusted setup). Breaking them lets an attacker open commitments to different data, undermining rollup data availability. | Hash-based (FRI/STARK-style) data-availability commitments, listed as "PQ blobs" on the EF roadmap. |
| **Builder API (MEV-Boost bids and payloads)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), KZG polynomial commitments | 2 | Builder bids and validator registrations are BLS-signed; forged bids or registrations could redirect proposer payments. | Follows the validator signature migration. |
| **libp2p networking (discv5 ENR identity, Noise handshake, gossipsub)** | p2p-transport | KZG polynomial commitments, secp256k1 key generation / tweaking (incl. BIP32 derivation), secp256k1 node identity (enode v4 / ENR) | 6 | Node identities are secp256k1 ENR keys and libp2p sessions use the Noise handshake (X25519). Forged identities help eclipse attacks, and recorded gossip is exposed to harvest-now-decrypt-later (low sensitivity, since most gossip is public). | PQ libp2p identities and a hybrid Noise/ML-KEM handshake. |
| **BLS and KZG library wrappers** | vendored-crypto-library | BLS signatures (BLS12-381 / BN254 pairings) | 9 | Implementations (blst) behind the components above. | PQ signature library behind the same interface. |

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
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 126 | 1021 | FRI / hash-based commitments |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 172 | 710 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 8 | 20 | PQ HD derivation (research) |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 3 | 9 | lattice-based or hash-based confidential-transfer schemes (research) |
| secp256k1 node identity (enode v4 / ENR) | 🔴 Shor-broken | p2p-identity | 3 | 5 | ML-DSA / SLH-DSA identity schemes |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 1 | 1 | ML-DSA, SLH-DSA, FN-DSA |
| Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) | 🔴 Shor-broken | privacy | 1 | 1 | STARK/FRI-based shielded protocols |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 40 | 1058 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 5 | 12 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 8 | 11 | — |
| scrypt / PBKDF2 (password KDF, scrypt proof-of-work) | 🟢 Quantum-safe | key-derivation | 2 | 5 | — |
| AES | 🟢 Quantum-safe | encryption | 2 | 3 | — |

**Notes**

- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *AES:* AES-256 keeps ~128-bit security under Grover; AES-128 drops to ~64-bit.
- *Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas):* Halo2 uses inner-product-argument commitments over Pallas/Vesta (no trusted setup, but discrete-log based). Shor breaks proof soundness and RedPallas spend-authorisation signatures.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 2166 |
| other | 732 |
| consensus | 575 |
| wallet | 366 |
| rpc-api | 43 |
| p2p-transport | 25 |
| vendored-crypto-library | 21 |
| core-crypto | 5 |

## Call sites to migrate (top 40 of 291, by layer priority)

- `beacon-chain/core/peerdas/reconstruction.go` · KZG polynomial commitments · consensus · lines 9, 70, 74, 80, 84, 88, 107, 111, 112, 117, 121, 125 …
- `consensus-types/blocks/partialdatacolumn.go` · KZG polynomial commitments · consensus · lines 62, 64, 67, 145, 146, 154, 155, 156, 158, 169, 179, 181 …
- `beacon-chain/core/peerdas/validator.go` · KZG polynomial commitments · consensus · lines 7, 20, 76, 77, 141, 162, 166, 184, 185, 187, 189, 207 …
- `beacon-chain/core/peerdas/p2p_interface.go` · KZG polynomial commitments · consensus · lines 4, 13, 17, 19, 42, 44, 46, 53, 59, 60, 76, 78 …
- `beacon-chain/blockchain/kzg/validation.go` · KZG polynomial commitments · consensus · lines 1, 7, 8, 18, 23, 34, 36, 37, 40, 41, 44, 45 …
- `beacon-chain/rpc/prysm/v1alpha1/validator/proposer_payload_envelope.go` · KZG polynomial commitments · consensus · lines 8, 72, 163, 196, 291, 299, 321, 322, 324, 326, 350, 353 …
- `consensus-types/blocks/kzg.go` · KZG polynomial commitments · consensus · lines 17, 18, 19, 25, 30, 47, 49, 79, 109, 123, 131, 140 …
- `beacon-chain/rpc/eth/beacon/handlers.go` · KZG polynomial commitments · consensus · lines 22, 952, 954, 1079, 1082, 1085, 1112, 1126, 1135, 1567, 1568, 1590
- `beacon-chain/rpc/prysm/v1alpha1/validator/proposer_bellatrix.go` · KZG polynomial commitments · consensus · lines 277, 283, 301, 302, 368, 370, 377, 388, 408, 410, 412, 413
- `consensus-types/blocks/rodatacolumn.go` · KZG polynomial commitments · consensus · lines 24, 114, 116, 118, 150, 157, 163, 170, 174, 239, 241, 243
- `api/client/builder/types.go` · KZG polynomial commitments · consensus · lines 356, 361, 365, 434, 443, 444, 445, 530, 535, 547
- `beacon-chain/blockchain/kzg/kzg.go` · KZG polynomial commitments · consensus · lines 1, 6, 7, 39, 40, 42, 70, 71, 73, 151
- `beacon-chain/blockchain/process_block.go` · KZG polynomial commitments · consensus · lines 478, 480, 482, 939, 941, 943, 1139, 1141, 1144, 1149
- `beacon-chain/core/blocks/genesis.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 27, 55, 71, 79, 99, 131, 164, 241, 245, 287
- `beacon-chain/state/state-native/getters_validator.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 144, 155, 167, 173, 181, 186, 192, 196, 200, 205
- `beacon-chain/verification/data_column_gloas.go` · KZG polynomial commitments · consensus · lines 37, 79, 89, 119, 123, 140, 141, 145, 147, 148
- `consensus-types/hdiff/state_diff.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 191, 192, 722, 723, 724, 725, 726, 946, 949, 950
- `beacon-chain/blockchain/kzg/trusted_setup.go` · KZG polynomial commitments · consensus · lines 1, 7, 8, 17, 18, 34, 39, 60, 63
- `api/client/builder/types.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 358, 359, 414, 415, 421, 422, 532, 533
- `beacon-chain/blockchain/chain_info.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 52, 103, 104, 376, 386, 390, 394
- `beacon-chain/sync/validate_partial_header.go` · KZG polynomial commitments · consensus · lines 15, 16, 17, 40, 66, 88, 93
- `beacon-chain/core/blocks/signature.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 38, 57, 180, 229, 237, 277
- `beacon-chain/core/signing/signing_root.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 58, 64, 140, 160, 185, 210
- `beacon-chain/rpc/prysm/v1alpha1/validator/proposer_gloas.go` · KZG polynomial commitments · consensus · lines 103, 106, 108, 117, 123, 130
- `beacon-chain/rpc/prysm/v1alpha1/validator/unblinder.go` · KZG polynomial commitments · consensus · lines 36, 41, 49, 53, 67, 68
- `beacon-chain/state/state-native/getters_gloas.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 89, 91, 99, 102, 392, 399
- `beacon-chain/core/gloas/payload.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 240, 277, 305, 312, 325
- `beacon-chain/core/helpers/deposit.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 131, 141, 241, 349, 390
- `beacon-chain/rpc/eth/beacon/handlers_gloas.go` · KZG polynomial commitments · consensus · lines 215, 220, 229, 234, 243
- `beacon-chain/rpc/prysm/v1alpha1/validator/proposer_altair.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 77, 96, 108, 209, 221
- `beacon-chain/rpc/prysm/v1alpha1/validator/proposer_deneb.go` · KZG polynomial commitments · consensus · lines 13, 22, 23, 45, 46
- `beacon-chain/state/interfaces.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 127, 143, 144, 145, 146
- `beacon-chain/verification/data_column.go` · KZG polynomial commitments · consensus · lines 665, 667, 674, 676, 678
- `beacon-chain/blockchain/log_helpers.go` · KZG polynomial commitments · consensus · lines 59, 61, 62, 63
- `beacon-chain/core/altair/block.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 78, 92, 138, 153
- `beacon-chain/core/peerdas/verification.go` · KZG polynomial commitments · consensus · lines 33, 49, 51, 57
- `beacon-chain/das/availability_blobs.go` · KZG polynomial commitments · consensus · lines 150, 156, 160, 161
- `beacon-chain/das/blob_cache.go` · KZG polynomial commitments · consensus · lines 79, 110, 118, 119
- `beacon-chain/operations/payloadattestation/pool.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 208, 213, 227, 231
- `beacon-chain/state/state-native/setters_gloas.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 53, 54, 376, 388

## Value behind already-revealed keys

An Ethereum account reveals its public key the first time it sends a transaction, and keeps the same key afterwards. Just over half of the ether outside staking sits in such accounts.

Published estimates (PQ Council does not measure this; scopes differ, so the numbers do too):

| Estimate | What is counted | Data | Source |
|---|---|---|---|
| 54.6% of execution-layer ETH (about 42M of 76.7M ETH); 61% of staked ETH withdraws to exposed accounts | Externally owned accounts that have sent at least one transaction. Keys revealed only through permits or EIP-7702 authorisations are not counted, so this is a lower bound. Contracts (12.0%) are counted separately. | 3-4 November 2026 (block 26,344,089) | [Jin, Liao, Chen, Li, Liu: Correctable Enrollment and One-Transaction Seed Proofs for Ethereum's Post-Quantum Migration (arXiv 2611.25663)](https://arxiv.org/abs/2611.25663) |
| over 65% of ether | Ether in addresses whose public key has been published; ERC-20 tokens left out. | not stated (earlier analysis) | [Deloitte: Quantum risk to the Ethereum blockchain](https://www.deloitte.com/nl/en/services/consulting-risk/perspectives/quantum-risk-to-the-ethereum-blockchain.html) |

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Aggregated consensus signatures (BLS)** (found in: , Block, attestation and slashing verification (BLS signature sets), Builder API (MEV-Boost bids and payloads))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: , Blobs and PeerDAS (KZG commitments and cell proofs), Block, attestation and slashing verification (BLS signature sets))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
