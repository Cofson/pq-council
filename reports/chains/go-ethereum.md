# Post-quantum crypto inventory: go-ethereum (geth)

- **Revision:** `8f1cb1550562e2066276b9b815af025758e03926`
- **Profile:** go-ethereum
- **Source files scanned:** 1623
- **Findings:** 715 total, 381 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 12 | 178 | 1146 |
| 🟡 Grover-weakened | 1 | 1 | 8 |
| 🟢 Quantum-safe | 5 | 130 | 288 |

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
| **Transaction and EIP-7702 authorization signatures** | consensus | ECDSA over secp256k1, KZG polynomial commitments, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 17 | Every EOA authorises transactions with ECDSA over secp256k1 and the sender is recovered from the signature. Once an account has sent one transaction its public key is on-chain, so a Shor-capable attacker could sign as that account. EIP-7702 delegations are also secp256k1-signed. An account that has never signed only exposes a Keccak hash of its key. | Next on Ethereum: EIP-8141 frame transactions, scheduled for the Hegota fork, let an account move to a hash-based signature; the draft has the protocol itself verify leanSPHINCS signatures, each 7,740 bytes against 65 for ECDSA. Geth merged a leanSPHINCS implementation on 14 December 2026 (not yet in a release). Until then, account abstraction (ERC-4337 smart accounts, or EIP-7702 delegation to a verifier contract) lets accounts switch to a PQ signature check without a hard fork. EOAs whose keys are exposed still need a way to migrate or be frozen. |
| **EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1, KZG polynomial commitments, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 1 | Smart contracts inherit the weakness of the precompiles they call: ecrecover for multisigs, permits and meta-transactions; BN254 pairings for Groth16/PLONK verifiers in ZK rollups and bridges; BLS12-381 for aggregate-signature apps; P256VERIFY for passkey wallets; KZG for blob proofs. A break here hits applications even if Ethereum's own keys migrate. | No post-quantum precompile that contracts can call is scheduled on Ethereum: ML-DSA precompiles (EIP-8355) were declined for Hegota, and the leanSPHINCS verifier in EIP-8141 is not a precompile; it only checks signatures inside frame transactions. Contracts, rollups and bridges must upgrade their own verifiers, and those that cannot will need to be retired. |
| **Blob data availability (EIP-4844 KZG commitments)** | consensus | ECDSA over secp256k1, KZG polynomial commitments | 8 | KZG commitments rely on pairings and a trusted setup. Breaking them lets an attacker open a blob commitment to different data, undermining rollup data availability guarantees. | Move to hash-based commitments (FRI/STARK-style), which is on the Ethereum research roadmap but not specified yet. |
| **Beacon light client (sync committee BLS verification)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), KZG polynomial commitments | 9 | blsync accepts chain heads signed by the sync committee's BLS aggregate signature. Forged BLS signatures would let an attacker feed a light client a fake chain. The same primitive secures validator attestations in consensus clients. | None planned in this form on Ethereum: the draft that moves validators to hash-based signatures (EIP-8530) removes sync committees and the light-client protocol built on them, so a light client like blsync stops working at that fork and needs another way to follow the chain. |
| **devp2p networking (RLPx ECIES handshake, discv4/discv5, ENR node identity)** | p2p-transport | ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, ECIES over secp256k1 (ECDH + AES), KZG polynomial commitments, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation), secp256k1 node identity (enode v4 / ENR) | 37 | Node identities are secp256k1 keys and session keys come from ECDH (ECIES in RLPx, ephemeral ECDH in discv5). A quantum attacker could impersonate nodes, which helps eclipse attacks, and decrypt recorded traffic later (harvest-now-decrypt-later). No direct theft of funds. | Hybrid ECDH + ML-KEM handshakes and a PQ identity scheme in ENR, negotiated alongside the existing v4 scheme. |
| **Accounts, keystore, Clef signer and hardware wallets** | wallet | ECDSA over secp256k1, KZG polynomial commitments, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 26 | Key generation and signing are secp256k1. Keystore v3 files are encrypted with scrypt + AES-128-CTR; Grover reduces AES-128 to roughly 64-bit security, which is weaker than ideal but is not a Shor-style break. | PQ key types once a PQ transaction or account format exists; a keystore version using AES-256 would remove the Grover margin concern. |
| **Release signing (signify / Ed25519)** | supply-chain | Ed25519 signatures | 1 | Release artefacts are signed with Ed25519 (signify). Forged signatures would allow malicious binaries to look official. | Sign releases additionally with a hash-based scheme (SLH-DSA) or an ML-DSA key. |
| **Vendored curve implementations (libsecp256k1, bn256, secp256r1)** | vendored-crypto-library | BIP340 Schnorr over secp256k1, BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, MuSig2 multisignatures (secp256k1), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 54 | Implementations behind the components above. | PQ schemes would come from separate, audited libraries. |

## What users can do now

- Keep long-term holdings in an address that has never sent a transaction, or in a smart account that can rotate its signer.
- Prefer wallets with a documented plan to support PQ signatures via account abstraction.
- Check whether the rollups, bridges and multisigs you use have upgradeable verifiers and a PQ plan.
- If you run geth with blsync instead of a consensus client, plan to run a consensus client before Ethereum's post-quantum consensus fork.
- Use a strong keystore passphrase; scrypt cost, not AES, dominates practical attacks.
- Verify release checksums from several independent sources, not only the signature.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 69 | 278 | PQ HD derivation (research) |
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 31 | 246 | FRI / hash-based commitments |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 63 | 196 | ML-DSA, SLH-DSA, FN-DSA |
| MuSig2 multisignatures (secp256k1) | 🔴 Shor-broken | signature | 6 | 112 | threshold/multi-sig PQ schemes (research), SLH-DSA k-of-n |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 27 | 111 | hash-based proof systems (STARK/FRI) |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 5 | 73 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 6 | 51 | ML-KEM (hybrid with ECDH) |
| secp256k1 node identity (enode v4 / ENR) | 🔴 Shor-broken | p2p-identity | 13 | 27 | ML-DSA / SLH-DSA identity schemes |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 6 | 20 | ML-DSA, ML-KEM |
| BIP340 Schnorr over secp256k1 | 🔴 Shor-broken | signature | 3 | 15 | ML-DSA, SLH-DSA, FN-DSA |
| ECIES over secp256k1 (ECDH + AES) | 🔴 Shor-broken | key-exchange | 1 | 13 | ML-KEM (hybrid with ECDH) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 1 | 4 | ML-DSA, SLH-DSA, FN-DSA |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 1 | 8 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 109 | 213 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 22 | 33 | — |
| AES | 🟢 Quantum-safe | encryption | 8 | 25 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 7 | 11 | — |
| scrypt / PBKDF2 (password KDF, scrypt proof-of-work) | 🟢 Quantum-safe | key-derivation | 3 | 6 | — |

**Notes**

- *AES:* AES-256 keeps ~128-bit security under Grover; AES-128 drops to ~64-bit.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.
- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 1634 |
| vendored-crypto-library | 430 |
| consensus | 333 |
| p2p-transport | 160 |
| other | 109 |
| wallet | 62 |
| example | 56 |
| bench | 34 |
| rpc-api | 25 |
| core-crypto | 23 |
| supply-chain | 4 |

## Call sites to migrate (top 40 of 225, by layer priority)

- `core/vm/contracts.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 30, 31, 32, 137, 138, 139, 140, 141, 142, 143, 161, 162 …
- `core/vm/contracts.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 39, 76, 77, 78, 89, 90, 91, 103, 104, 105, 117, 118 …
- `beacon/types/committee.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 28, 33, 52, 53, 55, 56, 70, 73, 75, 78, 89, 95 …
- `core/txpool/blobpool/cache.go` · KZG polynomial commitments · consensus · lines 31, 55, 57, 58, 59, 187, 191, 192, 193, 253, 255, 256 …
- `core/types/tx_blob.go` · KZG polynomial commitments · consensus · lines 28, 73, 74, 75, 79, 93, 100, 107, 108, 111, 120, 122 …
- `crypto/kzg4844/kzg4844_gokzg.go` · KZG polynomial commitments · consensus · lines 17, 23, 76, 86, 97, 123, 124, 130, 135, 157, 158, 160 …
- `core/txpool/blobpool/blobpool.go` · KZG polynomial commitments · consensus · lines 41, 64, 173, 195, 237, 316, 324, 379, 1895, 1897, 1898, 1899 …
- `core/vm/contracts.go` · KZG polynomial commitments · consensus · lines 40, 121, 136, 160, 1547, 1550, 1563, 1567, 1576, 1577, 1585, 1587 …
- `core/txpool/blobpool/buffer.go` · KZG polynomial commitments · consensus · lines 31, 71, 94, 264, 500, 505, 530, 542, 544, 547, 554, 555 …
- `crypto/kzg4844/kzg4844_ckzg_cgo.go` · KZG polynomial commitments · consensus · lines 19, 26, 27, 201, 205, 220, 260, 263, 266, 294, 296, 299
- `core/txpool/legacypool/legacypool.go` · ECDSA over secp256k1 · consensus · lines 270, 598, 676, 733, 754, 983, 1054, 1182, 1286, 1410, 1623
- `core/vm/contracts.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 41, 169, 175, 1623, 1626, 1634, 1645, 1651, 1652, 1655, 1658
- `core/txpool/blobpool/blobpool.go` · ECDSA over secp256k1 · consensus · lines 648, 850, 1448, 1460, 1473, 1483, 1661, 1737, 2137, 2166
- `core/vm/contracts.go` · ECDSA over secp256k1 · consensus · lines 62, 71, 84, 98, 112, 127, 151, 332
- `core/txpool/validation.go` · KZG polynomial commitments · consensus · lines 29, 178, 179, 199, 210, 213, 217
- `core/types/custody_bitmap.go` · KZG polynomial commitments · consensus · lines 25, 60, 70, 81, 87, 98
- `core/types/transaction_marshalling.go` · KZG polynomial commitments · consensus · lines 26, 53, 54, 55
- `core/txpool/locals/tx_tracker.go` · ECDSA over secp256k1 · consensus · lines 65, 100, 156
- `core/types/transaction_signing.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 110, 120, 126
- `core/types/tx_setcode.go` · ECDSA over secp256k1 · consensus · lines 115, 117, 156
- `beacon/light/api/light_api.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 264, 313
- `beacon/params/params.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 23, 24
- `core/state_processor.go` · ECDSA over secp256k1 · consensus · lines 106, 361
- `core/state_transition.go` · KZG polynomial commitments · consensus · lines 30, 651
- `core/state_transition.go` · ECDSA over secp256k1 · consensus · lines 334, 1144
- `core/txpool/validation.go` · ECDSA over secp256k1 · consensus · lines 117, 255
- `core/types/transaction_signing.go` · ECDSA over secp256k1 · consensus · lines 112, 494
- `beacon/light/test_helpers.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 146
- `core/sender_cacher.go` · ECDSA over secp256k1 · consensus · lines 74
- `core/txpool/errors.go` · KZG polynomial commitments · consensus · lines 81
- `core/txpool/legacypool/queue.go` · ECDSA over secp256k1 · consensus · lines 128
- `core/types/transaction.go` · ECDSA over secp256k1 · consensus · lines 582
- `core/types/tx_setcode.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 115
- `crypto/kzg4844/kzg4844.go` · KZG polynomial commitments · consensus · lines 18
- `crypto/kzg4844/kzg4844_ckzg_nocgo.go` · KZG polynomial commitments · consensus · lines 19
- `signer/core/apitypes/types.go` · KZG polynomial commitments · wallet · lines 39, 112, 113, 114, 172, 246, 250, 252, 256, 261, 263, 269 …
- `accounts/keystore/keystore.go` · ECDSA over secp256k1 · wallet · lines 277, 291, 292, 304, 316, 317
- `accounts/keystore/key.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 47, 121, 132, 139
- `accounts/scwallet/wallet.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 934, 940, 1003, 1007
- `cmd/ethkey/generate.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 76, 80, 86, 99

## Value behind already-revealed keys

An Ethereum account reveals its public key the first time it sends a transaction, and keeps the same key afterwards. Just over half of the ether outside staking sits in such accounts.

Published estimates (PQ Council does not measure this; scopes differ, so the numbers do too):

| Estimate | What is counted | Data | Source |
|---|---|---|---|
| 54.6% of execution-layer ETH (about 42M of 76.7M ETH); 61% of staked ETH withdraws to exposed accounts | Externally owned accounts that have sent at least one transaction. Keys revealed only through permits or EIP-7702 authorisations are not counted, so this is a lower bound. Contracts (12.0%) are counted separately. | 3-4 November 2026 (block 26,344,089) | [Jin, Liao, Chen, Li, Liu: Correctable Enrollment and One-Transaction Seed Proofs for Ethereum's Post-Quantum Migration (arXiv 2611.25663)](https://arxiv.org/abs/2611.25663) |
| over 65% of ether | Ether in addresses whose public key has been published; ERC-20 tokens left out. | not stated (earlier analysis) | [Deloitte: Quantum risk to the Ethereum blockchain](https://www.deloitte.com/nl/en/services/consulting-risk/perspectives/quantum-risk-to-the-ethereum-blockchain.html) |

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Accounts, keystore, Clef signer and hardware wallets, Blob data availability (EIP-4844 KZG commitments), EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Aggregated consensus signatures (BLS)** (found in: Beacon light client (sync committee BLS verification), EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY))
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Blob data availability (EIP-4844 KZG commitments), EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY), Transaction and EIP-7702 authorization signatures)
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
