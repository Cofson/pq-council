# Post-quantum crypto inventory: reth (Ethereum execution client)

- **Revision:** `1ff1a697f8c2921ae1f54a5b5262b738804ef2c2`
- **Profile:** reth
- **Source files scanned:** 1482
- **Findings:** 212 total, 169 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 8 | 66 | 172 |
| 🟢 Quantum-safe | 3 | 91 | 497 |

## PQ readiness: 58/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: An EOA that has never sent a transaction exposes only the Keccak hash of its key | +5 |
| mitigation: EIP-7702 / ERC-4337 smart accounts can switch signature verification without a protocol-wide migration | +5 |
| migration plan: proposal | +8 |

Migration plan reference: https://blog.ethereum.org/2026/12/08/pqai-2

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction and EIP-7702 authorization signatures** | consensus | BN254 / alt_bn128 pairing (EVM precompiles, Groth16), Ed25519 signatures, KZG polynomial commitments | 48 | Every EOA authorises transactions with ECDSA over secp256k1 and the sender is recovered from the signature. Once an account has sent one transaction its public key is on-chain, so a Shor-capable attacker could sign as that account. EIP-7702 delegations are also secp256k1-signed. An account that has never signed only exposes a Keccak hash of its key. | Next on Ethereum: EIP-8141 frame transactions, scheduled for the Hegota fork, let an account move to a hash-based signature; the draft has the protocol itself verify leanSPHINCS signatures, each 7,740 bytes against 65 for ECDSA. Geth merged a leanSPHINCS implementation on 14 December 2026 (not yet in a release). Until then, account abstraction (ERC-4337 smart accounts, or EIP-7702 delegation to a verifier contract) lets accounts switch to a PQ signature check without a hard fork. EOAs whose keys are exposed still need a way to migrate or be frozen. |
| **EVM precompiles (provided by revm, a dependency)** | consensus | — | 1 | Smart contracts inherit the weakness of the precompiles they call: ecrecover for multisigs, permits and meta-transactions; BN254 pairings for Groth16/PLONK verifiers in ZK rollups and bridges; BLS12-381 for aggregate-signature apps; P256VERIFY for passkey wallets; KZG for blob proofs. A break here hits applications even if Ethereum's own keys migrate. | No post-quantum precompile that contracts can call is scheduled on Ethereum: ML-DSA precompiles (EIP-8355) were declined for Hegota, and the leanSPHINCS verifier in EIP-8141 is not a precompile; it only checks signatures inside frame transactions. Contracts, rollups and bridges must upgrade their own verifiers, and those that cannot will need to be retired. |
| **Blob data availability (EIP-4844 KZG commitments)** | consensus | KZG polynomial commitments | 4 | KZG commitments rely on pairings and a trusted setup. Breaking them lets an attacker open a blob commitment to different data, undermining rollup data availability guarantees. | Move to hash-based commitments (FRI/STARK-style), which is on the Ethereum research roadmap but not specified yet. |
| **devp2p networking (RLPx ECIES handshake, discv4/discv5, ENR node identity)** | p2p-transport | ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, ECIES over secp256k1 (ECDH + AES), KZG polynomial commitments, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 47 | Node identities are secp256k1 keys and session keys come from ECDH (ECIES in RLPx, ephemeral ECDH in discv5). A quantum attacker could impersonate nodes, which helps eclipse attacks, and decrypt recorded traffic later (harvest-now-decrypt-later). No direct theft of funds. | Hybrid ECDH + ML-KEM handshakes and a PQ identity scheme in ENR, negotiated alongside the existing v4 scheme. |

## What users can do now

- Keep long-term holdings in an address that has never sent a transaction, or in a smart account that can rotate its signer.
- Prefer wallets with a documented plan to support PQ signatures via account abstraction.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 23 | 77 | FRI / hash-based commitments |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 38 | 58 | PQ HD derivation (research) |
| ECIES over secp256k1 (ECDH + AES) | 🔴 Shor-broken | key-exchange | 3 | 18 | ML-KEM (hybrid with ECDH) |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 2 | 6 | ML-KEM (hybrid with ECDH) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 3 | 6 | ML-DSA, SLH-DSA, FN-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 1 | 4 | ML-DSA, SLH-DSA, FN-DSA |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 1 | 3 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 1 | 0 | hash-based proof systems (STARK/FRI) |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 76 | 442 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 12 | 30 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 9 | 25 | — |

**Notes**

- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| p2p-transport | 98 |
| consensus | 63 |
| test | 42 |
| other | 11 |
| bench | 2 |
| example | 2 |

## Call sites to migrate (top 40 of 64, by layer priority)

- `crates/transaction-pool/src/validate/eth.rs` · KZG polynomial commitments · consensus · lines 105, 221, 222, 872, 881, 895, 1067, 1068, 1116, 1166, 1331, 1332 …
- `crates/transaction-pool/src/blobstore/mod.rs` · KZG polynomial commitments · consensus · lines 226, 379, 484, 539, 543, 544, 554, 567
- `crates/transaction-pool/src/blobstore/mem.rs` · KZG polynomial commitments · consensus · lines 431, 432, 469, 481, 494, 734
- `crates/transaction-pool/src/traits.rs` · KZG polynomial commitments · consensus · lines 71, 807, 1698, 1709, 2086, 2097
- `crates/ethereum/node/src/node.rs` · KZG polynomial commitments · consensus · lines 714, 729, 731, 732
- `crates/transaction-pool/src/blobstore/disk.rs` · KZG polynomial commitments · consensus · lines 615, 616, 1302, 1356
- `crates/transaction-pool/src/validate/mod.rs` · KZG polynomial commitments · consensus · lines 252, 312, 314, 315
- `crates/transaction-pool/src/blobstore/cells.rs` · KZG polynomial commitments · consensus · lines 5, 44, 52
- `crates/rpc/rpc/src/eth/bundle.rs` · Ed25519 signatures · consensus · lines 463, 762
- `crates/rpc/rpc/src/eth/core.rs` · Ed25519 signatures · consensus · lines 581, 2363
- `crates/transaction-pool/src/lib.rs` · KZG polynomial commitments · consensus · lines 867, 868
- `crates/transaction-pool/src/maintain.rs` · Ed25519 signatures · consensus · lines 930, 942
- `crates/transaction-pool/src/validate/task.rs` · KZG polynomial commitments · consensus · lines 326, 327
- `crates/transaction-pool/src/pool/mod.rs` · KZG polynomial commitments · consensus · lines 197
- `crates/net/ecies/src/codec.rs` · ECIES over secp256k1 (ECDH + AES) · p2p-transport · lines 81, 86, 94, 112, 115, 131, 143, 163, 176, 180, 182, 198 …
- `crates/net/peers/src/lib.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 95, 103, 109, 121, 187, 188, 370, 371
- `crates/net/peers/src/node_record.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 53, 54, 210, 213, 219, 222, 426, 438
- `crates/net/network/src/transactions/blob/fetcher.rs` · KZG polynomial commitments · p2p-transport · lines 148, 176, 189, 190, 706, 1119
- `crates/net/network/src/transactions/blob/unverified.rs` · KZG polynomial commitments · p2p-transport · lines 8, 168, 195, 248, 265, 351
- `crates/net/discv5/src/wire/crypto.rs` · ECDH over secp256k1 (incl. ElligatorSwift / BIP324) · p2p-transport · lines 124, 166, 253, 389, 403
- `crates/net/discv5/src/wire/crypto.rs` · ECDSA over secp256k1 · p2p-transport · lines 16, 163, 426, 527
- `crates/net/network/src/transactions/blob/custody.rs` · KZG polynomial commitments · p2p-transport · lines 139, 224, 388
- `crates/net/network/src/transactions/mod.rs` · KZG polynomial commitments · p2p-transport · lines 512, 3012, 3178
- `crates/net/peers/src/trusted_peer.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 36, 37, 121
- `crates/net/discv4/src/lib.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 49, 2737
- `crates/net/discv5/src/wire/packet.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 20, 561
- `crates/net/ecies/src/stream.rs` · ECIES over secp256k1 (ECDH + AES) · p2p-transport · lines 81, 113
- `crates/node/core/src/args/network.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 50, 1212
- `crates/cli/commands/src/p2p/bootnode.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 11
- `crates/cli/commands/src/p2p/enode.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 6
- `crates/net/discv4/src/proto.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 634
- `crates/net/discv4/src/test_utils.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 13
- `crates/net/discv5/src/config.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 16
- `crates/net/discv5/src/filter.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 7
- `crates/net/discv5/src/lib.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 38
- `crates/net/discv5/src/metrics.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 5
- `crates/net/discv5/src/service/query.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 7
- `crates/net/discv5/src/wire/message.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 9
- `crates/net/dns/src/lib.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 32
- `crates/net/dns/src/sync.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 5

## Value behind already-revealed keys

An Ethereum account reveals its public key the first time it sends a transaction, and keeps the same key afterwards. Just over half of the ether outside staking sits in such accounts.

Published estimates (PQ Council does not measure this; scopes differ, so the numbers do too):

| Estimate | What is counted | Data | Source |
|---|---|---|---|
| 54.6% of execution-layer ETH (about 42M of 76.7M ETH); 61% of staked ETH withdraws to exposed accounts | Externally owned accounts that have sent at least one transaction. Keys revealed only through permits or EIP-7702 authorisations are not counted, so this is a lower bound. Contracts (12.0%) are counted separately. | 3-4 November 2026 (block 26,344,089) | [Jin, Liao, Chen, Li, Liu: Correctable Enrollment and One-Transaction Seed Proofs for Ethereum's Post-Quantum Migration (arXiv 2611.25663)](https://arxiv.org/abs/2611.25663) |
| over 65% of ether | Ether in addresses whose public key has been published; ERC-20 tokens left out. | not stated (earlier analysis) | [Deloitte: Quantum risk to the Ethereum blockchain](https://www.deloitte.com/nl/en/services/consulting-risk/perspectives/quantum-risk-to-the-ethereum-blockchain.html) |

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Transaction and EIP-7702 authorization signatures)
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Pairing- or curve-based proof systems** (found in: Blob data availability (EIP-4844 KZG commitments), Transaction and EIP-7702 authorization signatures)
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
