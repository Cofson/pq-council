# Post-quantum crypto inventory: nearcore (NEAR Protocol)

- **Revision:** `3b1a759484e290695991c4deb9cafc8039b0287f`
- **Profile:** nearcore
- **Source files scanned:** 1564
- **Findings:** 274 total, 201 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 9 | 69 | 777 |
| 🟢 Quantum-safe | 4 | 38 | 130 |
| 🔵 Post-quantum | 1 | 51 | 368 |
| ⚪ Non-security | 1 | 2 | 4 |

## PQ readiness: 80/100 (grade A)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| post-quantum primitives present in production code | +10 |
| mitigation: Accounts add and delete access keys natively, so control can move to new keys without changing the account | +5 |
| migration plan: activated | +25 |

Migration plan reference: https://cryptobriefing.com/near-protocol-post-quantum-key-support/

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Account access keys and transaction signatures (Ed25519, secp256k1, ML-DSA)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1, Ed25519 signatures, Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), X25519 / Curve25519 (key exchange, curve operations), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 37 | Access keys are stored on-chain in account state, so classical keys are exposed from the moment they are added. Accounts can add and delete keys at will, and since protocol 2.13 an ML-DSA key can replace them. | Activated: ML-DSA (FIPS 204) access keys on mainnet since July 2026; users rotate with one transaction. Remaining work covers efficiency, more schemes and consensus. |
| **Block and chunk production, approvals and endorsements (Ed25519)** | consensus | Ed25519 signatures | 8 | Block producers and chunk validators sign with Ed25519. Validators can protect their staking accounts with ML-DSA, but the protocol still uses Ed25519 for block production. | Post-quantum consensus is targeted by the end of 2027 on NEAR's roadmap. |
| **Contract host functions (Ed25519 verify, secp256k1 ecrecover, BLS12-381, alt_bn128)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 17 | Contracts using classical signature checks or pairing-based ZK verification inherit their exposure. | PQ verification host functions, then contract migrations. |
| **Peer network (Ed25519 node keys)** | p2p-transport | Ed25519 signatures | 6 | Node identities and handshakes are signed with Ed25519; forged identities enable eclipse attacks. | PQ node keys. |
| **RPC, Rosetta and tooling** | rpc-api | Ed25519 signatures, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 9 | Passes keys and signatures through; follows the key types above. | Already supports ML-DSA in several paths. |

## What users can do now

- Add an ML-DSA access key and delete Ed25519/secp256k1 full-access keys for accounts you want protected.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 14 | 362 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| Ed25519 signatures | 🔴 Shor-broken | signature | 52 | 223 | ML-DSA, SLH-DSA, FN-DSA |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 21 | 155 | hash-based proof systems (STARK/FRI) |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 4 | 12 | PQ HD derivation (research) |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 7 | 9 | ML-DSA, ML-KEM |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 4 | 8 | X25519MLKEM768 hybrid, ML-KEM |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 3 | 6 | lattice-based or hash-based confidential-transfer schemes (research) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 2 | 2 | ML-DSA, SLH-DSA, FN-DSA |
| Elliptic-curve VRF (ECVRF) | 🔴 Shor-broken | consensus-randomness | 1 | 0 | PQ VRF (research) |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 13 | 44 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 11 | 35 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 10 | 31 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 6 | 20 | — |
| ML-DSA (Dilithium) | 🔵 Post-quantum | signature | 51 | 368 | — |
| SipHash | ⚪ Non-security | dos-protection | 2 | 4 | — |

**Notes**

- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *ML-DSA (Dilithium):* Structured lattice; see ML-KEM note. Pair with SLH-DSA as a conservative fallback.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 525 |
| other | 209 |
| test | 184 |
| rpc-api | 26 |
| p2p-transport | 15 |
| bench | 2 |
| core-crypto | 2 |
| example | 0 |

## Call sites to migrate (top 40 of 96, by layer priority)

- `core/parameters/src/cost.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 226, 227, 228, 229, 230, 231, 232, 233, 234, 235, 236, 237 …
- `runtime/near-vm-runner/src/logic/bls12381.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 24, 27, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45 …
- `core/parameters/src/view.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 257, 285, 495, 496, 497, 498, 499, 500, 501, 502, 503, 504 …
- `runtime/near-vm-runner/src/logic/host.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 12, 127, 132, 133, 144, 150, 162, 164, 165, 169, 1213, 1237 …
- `core/crypto/src/signature.rs` · Ed25519 signatures · consensus · lines 5, 61, 74, 133, 301, 310, 329, 366, 386, 397, 444, 488 …
- `core/crypto/src/staking_key.rs` · Ed25519 signatures · consensus · lines 9, 30, 32, 40, 42, 51, 58, 59, 61, 62, 82, 89 …
- `core/parameters/src/view.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 473, 475, 477, 479, 481, 483, 602, 603, 604, 605, 606, 607 …
- `core/parameters/src/cost.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 220, 221, 222, 223, 224, 225, 334, 335, 336, 337, 338, 339 …
- `core/primitives/src/profile_data_v3.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 354, 355, 356, 357, 358, 359, 360, 361, 362, 363, 364, 365 …
- `runtime/near-vm-runner/src/profile.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 362, 363, 364, 365, 366, 367, 368, 369, 370, 371, 372, 373 …
- `runtime/near-vm-runner/src/logic/host.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 11, 1083, 1090, 1099, 1100, 1102, 1135, 1142, 1151, 1152, 1154, 1190 …
- `runtime/near-vm-runner/src/logic/host.rs` · Ed25519 signatures · consensus · lines 2101, 2111, 2113, 2115, 2123, 2124, 2131, 2134, 2144, 2146, 2154, 2155 …
- `runtime/runtime/src/actions.rs` · Ed25519 signatures · consensus · lines 67, 69, 72, 74, 1285, 1287, 1402, 2643, 2645, 2652, 2662, 2663 …
- `core/primitives/src/profile_data_v2.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 217, 218, 219, 220, 221, 222, 321, 322, 323, 324, 325, 326
- `runtime/near-vm-runner/src/imports.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 387, 388, 389, 390, 391, 392, 393, 394, 395
- `core/crypto/src/test_utils.rs` · Ed25519 signatures · consensus · lines 11, 13, 14, 16, 50, 73, 85, 91
- `core/crypto/src/key_file.rs` · Ed25519 signatures · consensus · lines 60, 63, 64, 113, 114, 115, 130
- `core/parameters/src/cost.rs` · Ed25519 signatures · consensus · lines 173, 174, 340, 341, 476, 477, 562
- `runtime/runtime/src/action_validation.rs` · Ed25519 signatures · consensus · lines 377, 378, 380, 1015, 1018, 1019, 1020
- `core/parameters/src/parameter.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 183, 184, 185, 186, 187, 188
- `core/parameters/src/view.rs` · Ed25519 signatures · consensus · lines 370, 372, 555, 556, 671, 672
- `core/primitives/src/profile_data_v3.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 342, 343, 344, 345, 346, 347
- `runtime/near-vm-runner/src/profile.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 350, 351, 352, 353, 354, 355
- `core/crypto/src/signature.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 800, 824, 869, 968, 1182
- `core/primitives/src/views.rs` · Ed25519 signatures · consensus · lines 4110, 4118, 4220, 4221, 4223
- `core/chain-configs/src/genesis_config.rs` · Ed25519 signatures · consensus · lines 1109, 1157, 1179, 1236
- `core/crypto/src/util.rs` · X25519 / Curve25519 (key exchange, curve operations) · consensus · lines 4, 5, 6, 7
- `core/crypto/src/util.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 4, 5, 48
- `core/primitives/src/challenge.rs` · Ed25519 signatures · consensus · lines 378, 379, 382
- `runtime/near-vm-runner/src/imports.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 381, 382, 383
- `core/crypto/src/key_conversion.rs` · X25519 / Curve25519 (key exchange, curve operations) · consensus · lines 2, 3
- `core/crypto/src/key_conversion.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 3, 26
- `core/crypto/src/public_key_or_handle.rs` · Ed25519 signatures · consensus · lines 139, 146
- `core/crypto/src/test_utils.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 20, 28
- `core/parameters/src/vm.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 297, 340
- `core/primitives/src/profile_data_v3.rs` · Ed25519 signatures · consensus · lines 348, 349
- `runtime/near-vm-runner/src/logic/errors.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 368, 666
- `runtime/near-vm-runner/src/logic/errors.rs` · Ed25519 signatures · consensus · lines 372, 668
- `runtime/near-vm-runner/src/logic/errors.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 389, 677
- `runtime/near-vm-runner/src/profile.rs` · Ed25519 signatures · consensus · lines 356, 357

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Account access keys and transaction signatures (Ed25519, secp256k1, ML-DSA), Contract host functions (Ed25519 verify, secp256k1 ecrecover, BLS12-381, alt_bn128))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [Solana: Winternitz one-time-signature vault programs](../../docs/playbook.md#solana-winternitz-vault) (released in software)
- **Validator block and vote signatures** (found in: Block and chunk production, approvals and endorsements (Ed25519))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: Account access keys and transaction signatures (Ed25519, secp256k1, ML-DSA), Contract host functions (Ed25519 verify, secp256k1 ecrecover, BLS12-381, alt_bn128))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Account access keys and transaction signatures (Ed25519, secp256k1, ML-DSA), Contract host functions (Ed25519 verify, secp256k1 ecrecover, BLS12-381, alt_bn128))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)
- **Shielded and confidential transactions** (found in: Account access keys and transaction signatures (Ed25519, secp256k1, ML-DSA))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
