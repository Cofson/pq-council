# Post-quantum crypto inventory: BNB Smart Chain (bsc)

- **Revision:** `51bc0a1158d93e30c02113d188dab676c4dd1c7f`
- **Profile:** bsc
- **Source files scanned:** 1719
- **Findings:** 712 total, 389 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 12 | 176 | 1107 |
| 🟡 Grover-weakened | 1 | 1 | 18 |
| 🟢 Quantum-safe | 5 | 131 | 315 |
| 🔵 Post-quantum | 2 | 2 | 10 |

## PQ readiness: 68/100 (grade B)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| post-quantum primitives present in production code | +10 |
| mitigation: An EOA that has never sent a transaction exposes only the Keccak hash of its key | +5 |
| mitigation: EIP-7702 / ERC-4337 smart accounts can switch signature verification without a protocol-wide migration | +5 |
| migration plan: proposal | +8 |

Migration plan reference: https://www.bnbchain.org/en/blog/bnb-chains-next-steps-in-post-quantum-security

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction and EIP-7702 authorization signatures** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, KZG polynomial commitments, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 17 | Every EOA authorises transactions with ECDSA over secp256k1 and the sender is recovered from the signature. Once an account has sent one transaction its public key is on-chain, so a Shor-capable attacker could sign as that account. EIP-7702 delegations are also secp256k1-signed. An account that has never signed only exposes a Keccak hash of its key. | Next on Ethereum: EIP-8141 frame transactions, scheduled for the Hegota fork, let an account move to a hash-based signature; the draft has the protocol itself verify leanSPHINCS signatures, each 7,740 bytes against 65 for ECDSA. Geth merged a leanSPHINCS implementation on 14 December 2026 (not yet in a release). Until then, account abstraction (ERC-4337 smart accounts, or EIP-7702 delegation to a verifier contract) lets accounts switch to a PQ signature check without a hard fork. EOAs whose keys are exposed still need a way to migrate or be frozen. |
| **EVM precompiles (go-ethereum set plus BSC light-client and cross-chain precompiles)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1, Ed25519 signatures, KZG polynomial commitments, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 4 | Smart contracts inherit the weakness of the precompiles they call: ecrecover for multisigs, permits and meta-transactions; BN254 pairings for Groth16/PLONK verifiers in ZK rollups and bridges; BLS12-381 for aggregate-signature apps; P256VERIFY for passkey wallets; KZG for blob proofs. A break here hits applications even if Ethereum's own keys migrate. | No post-quantum precompile that contracts can call is scheduled on Ethereum: ML-DSA precompiles (EIP-8355) were declined for Hegota, and the leanSPHINCS verifier in EIP-8141 is not a precompile; it only checks signatures inside frame transactions. Contracts, rollups and bridges must upgrade their own verifiers, and those that cannot will need to be retired. |
| **Blob data availability (EIP-4844 KZG commitments)** | consensus | ECDSA over secp256k1, KZG polynomial commitments | 6 | KZG commitments rely on pairings and a trusted setup. Breaking them lets an attacker open a blob commitment to different data, undermining rollup data availability guarantees. | Move to hash-based commitments (FRI/STARK-style), which is on the Ethereum research roadmap but not specified yet. |
| **Beacon light client (inherited; unused on BSC mainnet)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), KZG polynomial commitments | 6 | blsync accepts chain heads signed by the sync committee's BLS aggregate signature. Forged BLS signatures would let an attacker feed a light client a fake chain. The same primitive secures validator attestations in consensus clients. | None planned in this form on Ethereum: the draft that moves validators to hash-based signatures (EIP-8530) removes sync committees and the light-client protocol built on them, so a light client like blsync stops working at that fork and needs another way to follow the chain. |
| **devp2p networking (RLPx ECIES handshake, discv4/discv5, ENR node identity)** | p2p-transport | ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, ECIES over secp256k1 (ECDH + AES), KZG polynomial commitments, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation), secp256k1 node identity (enode v4 / ENR) | 32 | Node identities are secp256k1 keys and session keys come from ECDH (ECIES in RLPx, ephemeral ECDH in discv5). A quantum attacker could impersonate nodes, which helps eclipse attacks, and decrypt recorded traffic later (harvest-now-decrypt-later). No direct theft of funds. | Hybrid ECDH + ML-KEM handshakes and a PQ identity scheme in ENR, negotiated alongside the existing v4 scheme. |
| **Accounts, keystore, Clef signer and hardware wallets** | wallet | ECDSA over secp256k1, KZG polynomial commitments, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 29 | Key generation and signing are secp256k1. Keystore v3 files are encrypted with scrypt + AES-128-CTR; Grover reduces AES-128 to roughly 64-bit security, which is weaker than ideal but is not a Shor-style break. | PQ key types once a PQ transaction or account format exists; a keystore version using AES-256 would remove the Grover margin concern. |
| **Release signing (signify / Ed25519)** | supply-chain | Ed25519 signatures | 1 | Release artefacts are signed with Ed25519 (signify). Forged signatures would allow malicious binaries to look official. | Sign releases additionally with a hash-based scheme (SLH-DSA) or an ML-DSA key. |
| **Vendored curve implementations (libsecp256k1, bn256, secp256r1)** | vendored-crypto-library | BIP340 Schnorr over secp256k1, BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, MuSig2 multisignatures (secp256k1), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 54 | Implementations behind the components above. | PQ schemes would come from separate, audited libraries. |
| **Parlia block sealing (validator secp256k1 signatures)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1 | 1 | A small validator set seals blocks with secp256k1 signatures. Forging a validator's signature lets an attacker produce blocks in its slots. | PQ sealing keys for validators, coordinated through the system staking contracts. |
| **Fast finality votes (BLS)** | consensus | — | 0 | Validators sign finality votes with BLS keys and votes are aggregated. Forged votes could finalise conflicting blocks. | Hash-based aggregate signatures or a PQ threshold scheme for votes. |

## What users can do now

- Keep long-term holdings in an address that has never sent a transaction, or in a smart account that can rotate its signer.
- Prefer wallets with a documented plan to support PQ signatures via account abstraction.
- Check whether the rollups, bridges and multisigs you use have upgradeable verifiers and a PQ plan.
- Use a strong keystore passphrase; scrypt cost, not AES, dominates practical attacks.
- Verify release checksums from several independent sources, not only the signature.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 72 | 287 | PQ HD derivation (research) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 65 | 226 | ML-DSA, SLH-DSA, FN-DSA |
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 24 | 141 | FRI / hash-based commitments |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 27 | 117 | hash-based proof systems (STARK/FRI) |
| MuSig2 multisignatures (secp256k1) | 🔴 Shor-broken | signature | 6 | 112 | threshold/multi-sig PQ schemes (research), SLH-DSA k-of-n |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 9 | 87 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 6 | 51 | ML-KEM (hybrid with ECDH) |
| secp256k1 node identity (enode v4 / ENR) | 🔴 Shor-broken | p2p-identity | 13 | 27 | ML-DSA / SLH-DSA identity schemes |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 5 | 21 | ML-DSA, ML-KEM |
| BIP340 Schnorr over secp256k1 | 🔴 Shor-broken | signature | 3 | 15 | ML-DSA, SLH-DSA, FN-DSA |
| ECIES over secp256k1 (ECDH + AES) | 🔴 Shor-broken | key-exchange | 1 | 13 | ML-KEM (hybrid with ECDH) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 3 | 10 | ML-DSA, SLH-DSA, FN-DSA |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 1 | 18 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 109 | 236 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 25 | 38 | — |
| AES | 🟢 Quantum-safe | encryption | 8 | 25 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 6 | 10 | — |
| scrypt / PBKDF2 (password KDF, scrypt proof-of-work) | 🟢 Quantum-safe | key-derivation | 3 | 6 | — |
| ML-DSA (Dilithium) | 🔵 Post-quantum | signature | 2 | 9 | — |
| Hash-based signatures (SLH-DSA/SPHINCS+, XMSS, LMS, Winternitz) | 🔵 Post-quantum | signature | 1 | 1 | — |

**Notes**

- *AES:* AES-256 keeps ~128-bit security under Grover; AES-128 drops to ~64-bit.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.
- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.
- *ML-DSA (Dilithium):* Structured lattice; see ML-KEM note. Pair with SLH-DSA as a conservative fallback.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 1571 |
| vendored-crypto-library | 430 |
| consensus | 309 |
| p2p-transport | 145 |
| other | 100 |
| wallet | 66 |
| example | 56 |
| bench | 34 |
| rpc-api | 31 |
| core-crypto | 22 |
| supply-chain | 4 |

## Call sites to migrate (top 40 of 224, by layer priority)

- `core/vm/contracts.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 42, 94, 95, 96, 109, 110, 111, 124, 125, 126, 139, 140 …
- `core/vm/contracts.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 32, 33, 34, 314, 315, 316, 317, 318, 319, 320, 349, 350 …
- `beacon/types/committee.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 28, 33, 52, 53, 55, 56, 70, 73, 75, 78, 89, 95 …
- `core/vm/contracts.go` · KZG polynomial commitments · consensus · lines 43, 267, 289, 313, 348, 408, 442, 1880, 1883, 1896, 1900, 1909 …
- `core/types/tx_blob.go` · KZG polynomial commitments · consensus · lines 28, 76, 77, 78, 82, 96, 103, 110, 111, 114, 123, 125 …
- `crypto/kzg4844/kzg4844_gokzg.go` · KZG polynomial commitments · consensus · lines 17, 23, 76, 86, 97, 123, 124, 130, 135, 157, 158, 160 …
- `core/vm/contracts.go` · ECDSA over secp256k1 · consensus · lines 80, 89, 104, 119, 134, 149, 166, 185, 204, 218, 237, 258 …
- `core/txpool/legacypool/legacypool.go` · ECDSA over secp256k1 · consensus · lines 273, 557, 584, 626, 704, 761, 782, 1011, 1082, 1210, 1309, 1434 …
- `core/vm/contracts.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 45, 298, 329, 364, 424, 461, 476, 1949, 1954, 1964, 1976, 1982 …
- `core/txpool/blobpool/blobpool.go` · ECDSA over secp256k1 · consensus · lines 401, 584, 1038, 1050, 1063, 1073, 1250, 1276, 1352, 1635, 1664
- `crypto/kzg4844/kzg4844_ckzg_cgo.go` · KZG polynomial commitments · consensus · lines 19, 26, 27, 201, 205, 220, 260, 263, 266
- `core/txpool/blobpool/blobpool.go` · KZG polynomial commitments · consensus · lines 40, 63, 1481, 1483, 1484, 1485, 1538, 1541
- `core/types/vote.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 16, 22, 39, 49, 68, 83
- `core/txpool/validation.go` · KZG polynomial commitments · consensus · lines 29, 209, 217, 218, 220
- `core/types/transaction_marshalling.go` · KZG polynomial commitments · consensus · lines 26, 53, 54, 55
- `consensus/parlia/parlia.go` · ECDSA over secp256k1 · consensus · lines 218, 317, 330
- `consensus/parlia/parlia.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 550, 568, 1148
- `core/txpool/locals/tx_tracker.go` · ECDSA over secp256k1 · consensus · lines 65, 100, 148
- `core/types/builder/bid.go` · ECDSA over secp256k1 · consensus · lines 34, 110, 216
- `core/types/transaction_signing.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 110, 120, 126
- `core/types/tx_setcode.go` · ECDSA over secp256k1 · consensus · lines 91, 93, 132
- `core/vm/lightclient/v1/types.go` · Ed25519 signatures · consensus · lines 9, 66, 117
- `core/vm/lightclient/v2/lightclient.go` · Ed25519 signatures · consensus · lines 10, 141, 242
- `beacon/params/params.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 23, 24
- `core/state_processor.go` · ECDSA over secp256k1 · consensus · lines 110, 329
- `core/state_transition.go` · KZG polynomial commitments · consensus · lines 32, 499
- `core/state_transition.go` · ECDSA over secp256k1 · consensus · lines 244, 742
- `core/txpool/validation.go` · ECDSA over secp256k1 · consensus · lines 120, 258
- `core/types/builder/bid.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 39, 220
- `core/types/transaction_signing.go` · ECDSA over secp256k1 · consensus · lines 112, 494
- `core/sender_cacher.go` · ECDSA over secp256k1 · consensus · lines 74
- `core/txpool/errors.go` · KZG polynomial commitments · consensus · lines 76
- `core/txpool/legacypool/queue.go` · ECDSA over secp256k1 · consensus · lines 128
- `core/types/transaction.go` · ECDSA over secp256k1 · consensus · lines 571
- `core/types/tx_setcode.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 91
- `crypto/kzg4844/kzg4844.go` · KZG polynomial commitments · consensus · lines 18
- `crypto/kzg4844/kzg4844_ckzg_nocgo.go` · KZG polynomial commitments · consensus · lines 19
- `signer/core/apitypes/types.go` · KZG polynomial commitments · wallet · lines 39, 112, 113, 114, 172, 246, 250, 252, 256, 261, 263, 269 …
- `accounts/keystore/keystore.go` · ECDSA over secp256k1 · wallet · lines 268, 282, 283, 295, 307, 308
- `accounts/keystore/key.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 47, 121, 132, 139

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Accounts, keystore, Clef signer and hardware wallets, Blob data availability (EIP-4844 KZG commitments), EVM precompiles (go-ethereum set plus BSC light-client and cross-chain precompiles))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Parlia block sealing (validator secp256k1 signatures))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: Beacon light client (inherited; unused on BSC mainnet), EVM precompiles (go-ethereum set plus BSC light-client and cross-chain precompiles), Parlia block sealing (validator secp256k1 signatures))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Blob data availability (EIP-4844 KZG commitments), EVM precompiles (go-ethereum set plus BSC light-client and cross-chain precompiles), Transaction and EIP-7702 authorization signatures)
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
