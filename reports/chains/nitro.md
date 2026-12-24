# Post-quantum crypto inventory: Arbitrum Nitro

- **Revision:** `b72783f5a8cccaf59884d78a1b1c1c0a073fa631`
- **Profile:** nitro
- **Source files scanned:** 2033
- **Findings:** 424 total, 261 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 7 | 63 | 303 |
| 🟢 Quantum-safe | 4 | 175 | 533 |

## PQ readiness: 48/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| Shor-broken crypto in node-integrity | -5 |
| mitigation: The fraud-proof system resolves disputes over Keccak-hashed state, which is not broken by Shor | +5 |
| mitigation: An EOA that has never sent a transaction exposes only the Keccak hash of its key | +5 |
| migration plan: discussion | +3 |

Migration plan reference: https://offchain.io/blog/news/Post-Quantum-Cryptography

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **L2 accounts and transaction signatures (secp256k1, EVM precompiles)** | consensus | ECDSA over secp256k1, KZG polynomial commitments | 23 | Same exposure as Ethereum: secp256k1 EOAs (exposed after the first transaction) and the EVM precompiles, including P256VERIFY (RIP-7212). | Offchain Labs favours hash-based signatures from the SPHINCS family and is working on compressing a batch's signatures into one proof, on a path aligned with Ethereum's; the Arbitrum DAO decides upgrades to Arbitrum One. |
| **Fraud proofs (BoLD) and the WAVM prover** | node-integrity | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, KZG polynomial commitments, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 104 | Disputes bisect over Keccak-hashed execution states and are resolved by one-step proofs, which is hash-based and not broken by Shor. Validators and assertion posters still act through secp256k1 L1 accounts. | Validator accounts follow Ethereum's account migration; the proof system itself needs no change. |
| **Sequencer feed, batch posting and blobs (ECDSA, KZG)** | consensus | ECDSA over secp256k1, KZG polynomial commitments, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 14 | The sequencer signs its feed messages and the batch poster submits to L1 with secp256k1 keys; batches are posted as KZG-committed blobs. A forged sequencer key could equivocate on the feed, and the L1 inbox trusts the batch poster's address. | PQ sequencer and batch-poster keys (after Ethereum supports PQ accounts) and Ethereum's PQ blob commitments. |
| **AnyTrust data availability committee (BLS)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, KZG polynomial commitments, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 14 | AnyTrust chains (such as Arbitrum Nova) rely on a committee's aggregated BLS signatures that data is available. Forged certificates could finalise batches whose data nobody can retrieve. | PQ committee signatures, or posting data to Ethereum. |
| **L1 rollup and bridge contracts (bindings in this repo)** | consensus | — | 5 | The rollup, inbox, outbox and bridge contracts on Ethereum are upgradable by governance-controlled keys (Security Council multisig). Those keys are secp256k1, so the bridge holding L2 deposits inherits their exposure. | Move admin roles to PQ-verifying smart accounts once Ethereum supports them. |

## What users can do now

- Keep long-term L2 holdings in an address that has never sent a transaction, or in a smart account.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 25 | 143 | FRI / hash-based commitments |
| Ed25519 signatures | 🔴 Shor-broken | signature | 10 | 43 | ML-DSA, SLH-DSA, FN-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 25 | 40 | ML-DSA, SLH-DSA, FN-DSA |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 3 | 34 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 14 | 24 | PQ HD derivation (research) |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 4 | 12 | ML-DSA, ML-KEM |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 2 | 7 | hash-based proof systems (STARK/FRI) |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 165 | 509 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 10 | 15 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 2 | 5 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 1 | 4 | — |

**Notes**

- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 232 |
| consensus | 142 |
| other | 69 |
| node-integrity | 64 |
| wallet | 23 |
| rpc-api | 5 |

## Call sites to migrate (top 40 of 81, by layer priority)

- `blsSignatures/blsSignatures.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 14, 18, 19, 24, 27, 39, 49, 50, 70, 71, 75, 76 …
- `util/headerreader/blob_client.go` · KZG polynomial commitments · consensus · lines 23, 82, 181, 195, 212, 239, 249, 280, 281, 312, 345, 387 …
- `arbnode/batch_poster.go` · KZG polynomial commitments · consensus · lines 30, 82, 493, 496, 1149, 1167, 1171, 1192, 1236, 1288, 1292, 1813 …
- `arbnode/dataposter/txns.go` · KZG polynomial commitments · consensus · lines 18, 39, 61, 70, 81, 93, 94, 115, 170, 179, 181, 183 …
- `util/blobs/blobs.go` · KZG polynomial commitments · consensus · lines 12, 61, 66, 68, 80, 107, 115, 116, 121, 134, 139, 141
- `execution/gethexec/sequencer.go` · ECDSA over secp256k1 · consensus · lines 818, 865, 866, 925, 931, 949, 950
- `arbnode/dataposter/externalsigner/tx.go` · KZG polynomial commitments · consensus · lines 12, 32, 33, 34
- `arbnode/dataposter/externalsigner/signer.go` · ECDSA over secp256k1 · consensus · lines 62, 73, 74
- `daprovider/reader.go` · KZG polynomial commitments · consensus · lines 182, 191, 201
- `arbos/block_processor.go` · ECDSA over secp256k1 · consensus · lines 497, 504
- `daprovider/anytrust/key_utils.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 115, 124
- `daprovider/referenceda/provider_factory.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 69, 79
- `daprovider/util.go` · KZG polynomial commitments · consensus · lines 12, 22
- `execution/gethexec/sequencer.go` · KZG polynomial commitments · consensus · lines 30, 1773
- `execution/gethexec/tx_pre_checker.go` · ECDSA over secp256k1 · consensus · lines 174, 414
- `timeboost/bid_validator.go` · ECDSA over secp256k1 · consensus · lines 454, 459
- `timeboost/bid_validator.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 458, 459
- `daprovider/anytrust/signature_verifier.go` · ECDSA over secp256k1 · consensus · lines 59
- `daprovider/anytrust/store_signing.go` · ECDSA over secp256k1 · consensus · lines 24
- `daprovider/anytrust/store_signing.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 28
- `daprovider/referenceda/certificate.go` · ECDSA over secp256k1 · consensus · lines 110
- `daprovider/referenceda/certificate.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 115
- `execution/gethexec/api.go` · ECDSA over secp256k1 · consensus · lines 106
- `execution/gethexec/full_sequencing_hooks.go` · ECDSA over secp256k1 · consensus · lines 117
- `execution/gethexec/provisional_receipt.go` · ECDSA over secp256k1 · consensus · lines 22
- `execution/gethexec/tx_orderer.go` · ECDSA over secp256k1 · consensus · lines 54
- `system_tests/v2/validation/bold.go` · ECDSA over secp256k1 · consensus · lines 119
- `timeboost/types.go` · ECDSA over secp256k1 · consensus · lines 255
- `timeboost/types.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 259
- `cmd/filtering-report/signer/signertest/pki.go` · Ed25519 signatures · wallet · lines 8, 27, 32, 76, 78, 101, 112
- `cmd/filtering-report/signer/pem.go` · Ed25519 signatures · wallet · lines 7, 20, 39, 41, 71, 73
- `cmd/filtering-report/signer/signertest/verifier.go` · Ed25519 signatures · wallet · lines 7, 83, 84, 124, 126, 129
- `cmd/filtering-report/signer/signer.go` · Ed25519 signatures · wallet · lines 8, 46, 61, 133
- `crates/prover/src/kzg.rs` · KZG polynomial commitments · node-integrity · lines 7, 13, 14, 15, 37, 41, 44, 73, 75, 79, 87, 94
- `crates/prover/src/machine.rs` · KZG polynomial commitments · node-integrity · lines 34, 35, 2781, 2786, 3422, 3425, 3427, 3429
- `crates/precompiles/src/lib.rs` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · node-integrity · lines 205, 207, 214, 216, 488, 502
- `crates/test-harness/src/messaging/signed_tx.rs` · Ed25519 signatures · node-integrity · lines 5, 120, 136, 153, 189, 203
- `crates/prover/src/utils.rs` · KZG polynomial commitments · node-integrity · lines 9, 10, 83, 93, 95
- `crates/executor-tests/src/helpers.rs` · Ed25519 signatures · node-integrity · lines 9, 191, 219, 246
- `crates/prover/test-cases/go/main.go` · KZG polynomial commitments · node-integrity · lines 196, 201, 202, 209

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: , AnyTrust data availability committee (BLS), L2 accounts and transaction signatures (secp256k1, EVM precompiles))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Sequencer feed, batch posting and blobs (ECDSA, KZG))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: AnyTrust data availability committee (BLS))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: AnyTrust data availability committee (BLS), L2 accounts and transaction signatures (secp256k1, EVM precompiles), Sequencer feed, batch posting and blobs (ECDSA, KZG))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)
- **Rollup sequencer, bridge and admin keys** (found in: Sequencer feed, batch posting and blobs (ECDSA, KZG))
  - [Ethereum and the OP Stack: Post-quantum accounts through account abstraction, then an ECDSA sunset](../../docs/playbook.md#ethereum-account-abstraction) (specified)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
