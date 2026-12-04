# Post-quantum crypto inventory: reth (Ethereum execution client)

- **Revision:** `0f88b6850a8ac4a0ab5516303b4ff5da4003db02`
- **Profile:** reth
- **Source files scanned:** 1433
- **Findings:** 184 total, 152 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 8 | 53 | 121 |
| 🟢 Quantum-safe | 3 | 86 | 465 |

## PQ readiness: 58/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: An EOA that has never sent a transaction exposes only the Keccak hash of its key | +5 |
| mitigation: EIP-7702 / ERC-4337 smart accounts can switch signature verification without a protocol-wide migration | +5 |
| migration plan: proposal | +8 |

Migration plan reference: https://pq.ethereum.org/

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction and EIP-7702 authorization signatures** | consensus | Ed25519 signatures, KZG polynomial commitments | 43 | Every EOA authorises transactions with ECDSA over secp256k1 and the sender is recovered from the signature. Once an account has sent one transaction its public key is on-chain, so a Shor-capable attacker could sign as that account. EIP-7702 delegations are also secp256k1-signed. An account that has never signed only exposes a Keccak hash of its key. | Short term: account abstraction (ERC-4337 smart accounts, or EIP-7702 delegation to a verifier contract) so accounts can switch to a PQ signature check without a hard fork. Long term: a protocol-level PQ transaction type and a way to freeze or migrate EOAs whose keys are exposed. Both still need efficient PQ verification on the EVM. |
| **EVM precompiles (provided by revm, a dependency)** | consensus | — | 1 | Smart contracts inherit the weakness of the precompiles they call: ecrecover for multisigs, permits and meta-transactions; BN254 pairings for Groth16/PLONK verifiers in ZK rollups and bridges; BLS12-381 for aggregate-signature apps; P256VERIFY for passkey wallets; KZG for blob proofs. A break here hits applications even if Ethereum's own keys migrate. | Add PQ verification precompiles (hash-based or lattice signatures, STARK/FRI verification) and get contracts, rollups and bridges to upgrade their verifiers. Contracts that cannot be upgraded will need to be retired. |
| **Blob data availability (EIP-4844 KZG commitments)** | consensus | KZG polynomial commitments | 3 | KZG commitments rely on pairings and a trusted setup. Breaking them lets an attacker open a blob commitment to different data, undermining rollup data availability guarantees. | Move to hash-based commitments (FRI/STARK-style), which is on the Ethereum research roadmap but not specified yet. |
| **devp2p networking (RLPx ECIES handshake, discv4/discv5, ENR node identity)** | p2p-transport | ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, ECIES over secp256k1 (ECDH + AES), KZG polynomial commitments, secp256k1 key generation / tweaking (incl. BIP32 derivation), secp256k1 node identity (enode v4 / ENR) | 40 | Node identities are secp256k1 keys and session keys come from ECDH (ECIES in RLPx, ephemeral ECDH in discv5). A quantum attacker could impersonate nodes, which helps eclipse attacks, and decrypt recorded traffic later (harvest-now-decrypt-later). No direct theft of funds. | Hybrid ECDH + ML-KEM handshakes and a PQ identity scheme in ENR, negotiated alongside the existing v4 scheme. |

## What users can do now

- Keep long-term holdings in an address that has never sent a transaction, or in a smart account that can rotate its signer.
- Prefer wallets with a documented plan to support PQ signatures via account abstraction.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 33 | 53 | PQ HD derivation (research) |
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 18 | 28 | FRI / hash-based commitments |
| secp256k1 node identity (enode v4 / ENR) | 🔴 Shor-broken | p2p-identity | 3 | 17 | ML-DSA / SLH-DSA identity schemes |
| ECIES over secp256k1 (ECDH + AES) | 🔴 Shor-broken | key-exchange | 3 | 16 | ML-KEM (hybrid with ECDH) |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 1 | 3 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| Ed25519 signatures | 🔴 Shor-broken | signature | 1 | 2 | ML-DSA, SLH-DSA, FN-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 1 | 1 | ML-DSA, SLH-DSA, FN-DSA |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 1 | 1 | ML-KEM (hybrid with ECDH) |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 75 | 422 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 8 | 22 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 8 | 21 | — |

**Notes**

- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| p2p-transport | 82 |
| consensus | 28 |
| test | 26 |
| other | 11 |
| example | 2 |
| bench | 1 |

## Call sites to migrate (top 40 of 50, by layer priority)

- `crates/transaction-pool/src/validate/eth.rs` · KZG polynomial commitments · consensus · lines 108, 224, 225, 873, 885, 1096, 1146, 1311, 1312, 1393, 1432
- `crates/ethereum/node/src/node.rs` · KZG polynomial commitments · consensus · lines 711, 726, 728, 729
- `crates/transaction-pool/src/blobstore/cells.rs` · KZG polynomial commitments · consensus · lines 6, 45, 53
- `crates/transaction-pool/src/blobstore/mem.rs` · KZG polynomial commitments · consensus · lines 417, 428, 441
- `crates/transaction-pool/src/traits.rs` · KZG polynomial commitments · consensus · lines 68, 1637, 2002
- `crates/rpc/rpc/src/eth/core.rs` · Ed25519 signatures · consensus · lines 563, 2101
- `crates/transaction-pool/src/blobstore/disk.rs` · KZG polynomial commitments · consensus · lines 1118, 1172
- `crates/net/ecies/src/codec.rs` · ECIES over secp256k1 (ECDH + AES) · p2p-transport · lines 64, 82, 85, 101, 113, 132, 137, 141, 143, 159, 164, 168 …
- `crates/net/discv5/src/lib.rs` · secp256k1 node identity (enode v4 / ENR) · p2p-transport · lines 37, 178, 215, 742, 753, 901, 928, 960, 983, 998, 1092
- `crates/net/peers/src/lib.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 95, 103, 109, 121, 187, 188, 370, 371
- `crates/net/peers/src/node_record.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 53, 54, 210, 213, 219, 222, 426, 438
- `crates/net/discv5/src/enr.rs` · secp256k1 node identity (enode v4 / ENR) · p2p-transport · lines 64, 70, 88
- `crates/net/discv5/src/filter.rs` · secp256k1 node identity (enode v4 / ENR) · p2p-transport · lines 95, 104, 111
- `crates/net/peers/src/trusted_peer.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 36, 37, 121
- `crates/net/discv4/src/lib.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 46, 2678
- `crates/net/discv5/src/enr.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 32, 74
- `crates/net/ecies/src/stream.rs` · ECIES over secp256k1 (ECDH + AES) · p2p-transport · lines 82, 114
- `crates/node/core/src/args/network.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 50, 1178
- `crates/cli/commands/src/p2p/bootnode.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 14
- `crates/cli/commands/src/p2p/enode.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 6
- `crates/net/discv4/src/proto.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 634
- `crates/net/discv4/src/test_utils.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 12
- `crates/net/discv5/src/enr.rs` · ECDSA over secp256k1 · p2p-transport · lines 135
- `crates/net/discv5/src/lib.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 26
- `crates/net/dns/src/lib.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 28
- `crates/net/dns/src/sync.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 4
- `crates/net/dns/src/tree.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 27
- `crates/net/ecies/src/algorithm.rs` · ECDH over secp256k1 (incl. ElligatorSwift / BIP324) · p2p-transport · lines 744
- `crates/net/ecies/src/codec.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 5
- `crates/net/ecies/src/stream.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 11
- `crates/net/eth-wire/src/ethstream.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 541
- `crates/net/eth-wire/src/hello.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 267
- `crates/net/eth-wire/src/test_utils.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 13
- `crates/net/network-api/src/lib.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 117
- `crates/net/network-api/src/noop.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 17
- `crates/net/network/src/config.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 36
- `crates/net/network/src/discovery.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 19
- `crates/net/network/src/manager.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 58
- `crates/net/network/src/network.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 27
- `crates/net/network/src/session/active.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 1401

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
