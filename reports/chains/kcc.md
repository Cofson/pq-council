# Post-quantum crypto inventory: KCC (kcc-community/kcc)

- **Revision:** `793762310db110dd61fe11bb34cb5d68aaf9ef92`
- **Profile:** kcc
- **Source files scanned:** 1291
- **Findings:** 491 total, 300 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 9 | 152 | 637 |
| 🟡 Grover-weakened | 1 | 1 | 5 |
| 🟢 Quantum-safe | 5 | 85 | 196 |

## PQ readiness: 45/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: An EOA that has never sent a transaction exposes only the Keccak hash of its key | +5 |

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction and EIP-7702 authorization signatures** | consensus | ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 5 | Every EOA authorises transactions with ECDSA over secp256k1 and the sender is recovered from the signature. Once an account has sent one transaction its public key is on-chain, so a Shor-capable attacker could sign as that account. EIP-7702 delegations are also secp256k1-signed. An account that has never signed only exposes a Keccak hash of its key. | Short term: account abstraction (ERC-4337 smart accounts, or EIP-7702 delegation to a verifier contract) so accounts can switch to a PQ signature check without a hard fork. Long term: a protocol-level PQ transaction type and a way to freeze or migrate EOAs whose keys are exposed. Both still need efficient PQ verification on the EVM. |
| **EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1 | 1 | Smart contracts inherit the weakness of the precompiles they call: ecrecover for multisigs, permits and meta-transactions; BN254 pairings for Groth16/PLONK verifiers in ZK rollups and bridges; BLS12-381 for aggregate-signature apps; P256VERIFY for passkey wallets; KZG for blob proofs. A break here hits applications even if Ethereum's own keys migrate. | Add PQ verification precompiles (hash-based or lattice signatures, STARK/FRI verification) and get contracts, rollups and bridges to upgrade their verifiers. Contracts that cannot be upgraded will need to be retired. |
| **devp2p networking (RLPx ECIES handshake, discv4/discv5, ENR node identity)** | p2p-transport | ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, ECIES over secp256k1 (ECDH + AES), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation), secp256k1 node identity (enode v4 / ENR) | 32 | Node identities are secp256k1 keys and session keys come from ECDH (ECIES in RLPx, ephemeral ECDH in discv5). A quantum attacker could impersonate nodes, which helps eclipse attacks, and decrypt recorded traffic later (harvest-now-decrypt-later). No direct theft of funds. | Hybrid ECDH + ML-KEM handshakes and a PQ identity scheme in ENR, negotiated alongside the existing v4 scheme. |
| **Accounts, keystore, Clef signer and hardware wallets** | wallet | ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 28 | Key generation and signing are secp256k1. Keystore v3 files are encrypted with scrypt + AES-128-CTR; Grover reduces AES-128 to roughly 64-bit security, which is weaker than ideal but is not a Shor-style break. | PQ key types once a PQ transaction or account format exists; a keystore version using AES-256 would remove the Grover margin concern. |
| **Release signing (signify / Ed25519)** | supply-chain | Ed25519 signatures | 1 | Release artefacts are signed with Ed25519 (signify). Forged signatures would allow malicious binaries to look official. | Sign releases additionally with a hash-based scheme (SLH-DSA) or an ML-DSA key. |
| **Vendored curve implementations (libsecp256k1, bn256, secp256r1)** | vendored-crypto-library | BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 36 | Implementations behind the components above. | PQ schemes would come from separate, audited libraries. |
| **PoSA block sealing (validator secp256k1 signatures)** | consensus | ECDSA over secp256k1 | 1 | Up to 29 validators seal blocks with secp256k1 signatures. Forging a validator's signature lets an attacker produce blocks in its slots. | PQ sealing keys for validators, coordinated through the validator system contracts. |

## What users can do now

- Keep long-term holdings in an address that has never sent a transaction, or in a smart account that can rotate its signer.
- Prefer wallets with a documented plan to support PQ signatures via account abstraction.
- Check whether the rollups, bridges and multisigs you use have upgradeable verifiers and a PQ plan.
- Use a strong keystore passphrase; scrypt cost, not AES, dominates practical attacks.
- Verify release checksums from several independent sources, not only the signature.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 71 | 236 | PQ HD derivation (research) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 59 | 187 | ML-DSA, SLH-DSA, FN-DSA |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 23 | 90 | hash-based proof systems (STARK/FRI) |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 18 | 60 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| secp256k1 node identity (enode v4 / ENR) | 🔴 Shor-broken | p2p-identity | 20 | 35 | ML-DSA / SLH-DSA identity schemes |
| ECIES over secp256k1 (ECDH + AES) | 🔴 Shor-broken | key-exchange | 1 | 13 | ML-KEM (hybrid with ECDH) |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 6 | 9 | ML-KEM (hybrid with ECDH) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 1 | 4 | ML-DSA, SLH-DSA, FN-DSA |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 1 | 3 | ML-DSA, ML-KEM |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 1 | 5 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 78 | 150 | — |
| AES | 🟢 Quantum-safe | encryption | 8 | 25 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 9 | 13 | — |
| scrypt / PBKDF2 (password KDF, scrypt proof-of-work) | 🟢 Quantum-safe | key-derivation | 3 | 6 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 1 | 2 | — |

**Notes**

- *AES:* AES-256 keeps ~128-bit security under Grover; AES-128 drops to ~64-bit.
- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 779 |
| vendored-crypto-library | 166 |
| p2p-transport | 137 |
| other | 134 |
| consensus | 100 |
| wallet | 46 |
| core-crypto | 37 |
| bench | 20 |
| rpc-api | 13 |
| supply-chain | 4 |

## Call sites to migrate (top 40 of 196, by layer priority)

- `core/vm/contracts.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 29, 96, 97, 98, 99, 100, 101, 102, 103, 104, 628, 631 …
- `core/vm/contracts.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 30, 60, 61, 62, 73, 74, 75, 87, 88, 89, 393, 394 …
- `core/vm/contracts.go` · ECDSA over secp256k1 · consensus · lines 46, 55, 68, 82, 186
- `miner/stress/beacon/main.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 389, 391, 425, 443, 454
- `core/types/transaction_signing.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 94, 104, 116
- `core/types/transaction_signing.go` · ECDSA over secp256k1 · consensus · lines 96, 107, 497
- `core/state_processor.go` · ECDSA over secp256k1 · consensus · lines 77, 145
- `consensus/posa/posa.go` · ECDSA over secp256k1 · consensus · lines 170
- `miner/stress/beacon/main.go` · ECDSA over secp256k1 · consensus · lines 425
- `accounts/keystore/keystore.go` · ECDSA over secp256k1 · wallet · lines 273, 287, 288, 300, 312, 313
- `accounts/abi/bind/auth.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 85, 87, 144, 145
- `accounts/abi/bind/auth.go` · ECDSA over secp256k1 · wallet · lines 95, 125, 149, 156
- `accounts/keystore/key.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 47, 121, 132, 139
- `accounts/scwallet/wallet.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 920, 926, 989, 993
- `cmd/ethkey/generate.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 76, 80, 86, 99
- `accounts/abi/bind/backends/simulated.go` · ECDSA over secp256k1 · wallet · lines 665, 666
- `accounts/keystore/keystore.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 457, 502
- `accounts/scwallet/securechannel.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 66, 70
- `accounts/scwallet/wallet.go` · ECDSA over secp256k1 · wallet · lines 702, 1073
- `cmd/ethkey/message.go` · ECDSA over secp256k1 · wallet · lines 72, 117
- `cmd/ethkey/message.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 121, 122
- `accounts/keystore/passphrase.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 235
- `accounts/keystore/presale.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 93
- `accounts/usbwallet/ledger.go` · ECDSA over secp256k1 · wallet · lines 383
- `accounts/usbwallet/trezor.go` · ECDSA over secp256k1 · wallet · lines 272
- `cmd/ethkey/inspect.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 78
- `signer/core/signed_data.go` · ECDSA over secp256k1 · wallet · lines 283
- `signer/core/signed_data.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 287
- `signer/core/uiapi.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 122
- `p2p/rlpx/rlpx.go` · ECIES over secp256k1 (ECDH + AES) · p2p-transport · lines 352, 380, 382, 383, 451, 507, 516, 552, 613, 639, 644, 660 …
- `p2p/rlpx/rlpx.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 51, 94, 300, 374, 414, 439, 506, 514, 544, 570, 597, 656
- `p2p/dnsdisc/tree.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 43, 57, 245, 279, 281, 297, 298, 356, 417
- `p2p/enode/idscheme.go` · secp256k1 node identity (enode v4 / ENR) · p2p-transport · lines 33, 37, 42, 45, 58, 64, 80, 124
- `p2p/discover/v5wire/crypto.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 44, 47, 54, 60, 77, 117, 139
- `p2p/enode/urlv4.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 85, 112, 158, 166, 179, 198
- `p2p/server.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 72, 172, 237, 497, 1005
- `crypto/ecies/ecies.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 62, 67, 83, 90
- `p2p/discover/v4_udp.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 71, 192, 260, 633
- `p2p/enode/idscheme.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 45, 99, 108, 132
- `cmd/devp2p/internal/ethtest/helpers.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 56, 99, 455

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: , Accounts, keystore, Clef signer and hardware wallets, EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: PoSA block sealing (validator secp256k1 signatures))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY))
  - [Ethereum: Hash-based multi-signatures to replace BLS in consensus](../../docs/playbook.md#ethereum-hash-based-multisig) (research)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
