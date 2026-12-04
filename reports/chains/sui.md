# Post-quantum crypto inventory: Sui

- **Revision:** `6ef368436d4e95a1ba7fc75d8912e211c5647fd8`
- **Profile:** sui
- **Source files scanned:** 8504
- **Findings:** 505 total, 372 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 12 | 153 | 2468 |
| 🟢 Quantum-safe | 3 | 81 | 250 |
| 🔵 Post-quantum | 1 | 25 | 171 |
| ⚪ Non-security | 1 | 1 | 2 |

## PQ readiness: 63/100 (grade B)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| post-quantum primitives present in production code | +10 |
| mitigation: Addresses are hashes of the public key, hiding it until the first signature | +5 |
| migration plan: proposal | +8 |

Migration plan reference: https://www.sui.io/blog/suis-post-quantum-signature-schemes

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **User signatures (Ed25519, secp256k1, secp256r1, multisig, zkLogin, passkeys, ML-DSA)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Pairing-based SNARKs (Groth16, PLONK-KZG) | 31 | Addresses are hashes of a flag and public key, so a key is hidden until it first signs. zkLogin verifies Groth16 proofs over BN254 and relies on the OpenID provider's RSA signatures; passkeys use secp256r1. ML-DSA signature support is present in the code but not yet enabled on mainnet. | Mysten's plan: ML-DSA-65 for native accounts (testnet by end of 2026, mainnet targeted for Q1 2027) and SLH-DSA inside Move contracts for high-value vaults, keeping existing addresses and recovery phrases through a zero-knowledge proof of the EdDSA seed. |
| **Mysticeti consensus and authority certificates (Ed25519, BLS12-381)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), Ed25519 signatures, Elliptic-curve multiset hash (ECMH), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Pedersen commitments and Bulletproofs (confidential amounts) | 23 | Validators sign consensus blocks with Ed25519 and transaction certificates and checkpoints with aggregated BLS12-381 signatures; the randomness beacon uses threshold BLS. Forged authority signatures could certify invalid checkpoints, which light clients and bridges trust. | PQ authority signatures with aggregation; part of Mysten's longer-term plan. |
| **Move crypto natives (BLS12-381, ECDSA k1/r1, Ed25519, Groth16, ECVRF, Ristretto)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), Ed25519 signatures, Elliptic-curve VRF (ECVRF), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Pairing-based SNARKs (Groth16, PLONK-KZG), Pedersen commitments and Bulletproofs (confidential amounts), Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), X25519 / Curve25519 (key exchange, curve operations), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 99 | Contracts using classical signature checks, pairing-based proofs or ECVRF inherit their exposure. | PQ natives (SLH-DSA verification inside Move is the plan for vaults), then contract migrations. |
| **Sui Bridge (committee ECDSA signatures)** | consensus | Ed25519 signatures | 10 | Bridge transfers are authorised by a committee of secp256k1 signatures; forging them would release bridged funds. | PQ committee keys on both sides of the bridge. |
| **Networking and TLS (Ed25519 peer identities)** | p2p-transport | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures | 13 | Peers authenticate with Ed25519 self-signed TLS certificates; identities could be forged and recorded traffic decrypted later. | Hybrid ML-KEM TLS and PQ peer identities. |

## What users can do now

- Move high-value holdings to SLH-DSA vaults when they launch on mainnet.
- Switch accounts to ML-DSA authentication when it is enabled; addresses stay the same.
- Treat bridged balances as carrying the bridge committee's key exposure.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 46 | 774 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| Ed25519 signatures | 🔴 Shor-broken | signature | 79 | 482 | ML-DSA, SLH-DSA, FN-DSA |
| Pairing-based SNARKs (Groth16, PLONK-KZG) | 🔴 Shor-broken | zk-proof | 21 | 345 | STARK/FRI-based proofs |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 12 | 303 | lattice-based or hash-based confidential-transfer schemes (research) |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 45 | 281 | hash-based proof systems (STARK/FRI) |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 25 | 180 | ML-DSA, ML-KEM |
| Elliptic-curve VRF (ECVRF) | 🔴 Shor-broken | consensus-randomness | 7 | 72 | PQ VRF (research) |
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 7 | 18 | lattice-based commitments, STARK range proofs (research) |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 7 | 10 | PQ HD derivation (research) |
| Elliptic-curve multiset hash (ECMH) | 🔴 Shor-broken | utxo-set-hash | 1 | 1 | MuHash3072 or lattice/hash-based set commitments |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 1 | 1 | ML-DSA, SLH-DSA, FN-DSA |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 1 | 1 | X25519MLKEM768 hybrid, ML-KEM |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 38 | 98 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 29 | 79 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 27 | 73 | — |
| ML-DSA (Dilithium) | 🔵 Post-quantum | signature | 25 | 171 | — |
| SipHash | ⚪ Non-security | dos-protection | 1 | 2 | — |

**Notes**

- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *ML-DSA (Dilithium):* Structured lattice; see ML-KEM note. Pair with SLH-DSA as a conservative fallback.
- *Elliptic-curve multiset hash (ECMH):* Adds hashed elements as points on secp256k1. Discrete logarithms let an attacker construct collisions, so commitments to a UTXO set can be forged. Integrity of snapshots, not spending authority.
- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 2321 |
| test | 528 |
| example | 111 |
| p2p-transport | 109 |
| other | 28 |
| rpc-api | 10 |
| bench | 2 |

## Call sites to migrate (top 40 of 229, by layer priority)

- `sui-execution/historical-versions/v2/sui-move-natives/src/crypto/group_ops.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 7, 42, 43, 44, 45, 47, 48, 49, 50, 52, 53, 54 …
- `sui-execution/historical-versions/v3/sui-move-natives/src/crypto/group_ops.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 8, 47, 50, 136, 137, 139, 140, 142, 143, 145, 146, 148 …
- `sui-execution/historical-versions/v3/sui-move-natives/src/crypto/group_ops.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 8, 89, 90, 91, 92, 94, 95, 96, 97, 99, 100, 101 …
- `sui-execution/historical-versions/v4/sui-move-natives/src/crypto/group_ops.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 8, 50, 53, 139, 140, 142, 143, 145, 146, 148, 149, 151 …
- `sui-execution/historical-versions/v4/sui-move-natives/src/crypto/group_ops.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 8, 92, 93, 94, 95, 97, 98, 99, 100, 102, 103, 104 …
- `sui-execution/latest/sui-move-natives/src/crypto/group_ops.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 8, 38, 41, 110, 111, 113, 114, 116, 117, 119, 120, 122 …
- `sui-execution/latest/sui-move-natives/src/crypto/group_ops.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 8, 63, 64, 65, 66, 68, 69, 70, 71, 73, 74, 75 …
- `sui-execution/historical-versions/v2/sui-move-natives/src/lib.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 6, 8, 118, 119, 342, 343, 344, 346, 347, 349, 350, 353 …
- `sui-execution/historical-versions/v3/sui-move-natives/src/lib.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 7, 9, 152, 153, 473, 474, 475, 477, 478, 480, 481, 484 …
- `sui-execution/historical-versions/v4/sui-move-natives/src/lib.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 8, 10, 186, 187, 547, 548, 549, 551, 552, 554, 555, 558 …
- `sui-execution/latest/sui-move-natives/src/lib.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 8, 10, 186, 187, 547, 548, 549, 551, 552, 554, 555, 558 …
- `crates/sui-protocol-config/src/lib.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 755, 759, 2203, 2204, 2205, 2206, 2207, 2208, 2209, 2210, 2211, 2212 …
- `crates/sui-types/src/crypto.rs` · Ed25519 signatures · consensus · lines 17, 18, 19, 77, 78, 79, 81, 82, 83, 141, 150, 159 …
- `sui-execution/historical-versions/v0/sui-move-natives/src/crypto/bls12381.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 4, 21, 26, 28, 30, 41, 50, 53, 58, 72, 73, 75 …
- `sui-execution/historical-versions/v1/sui-move-natives/src/crypto/bls12381.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 4, 21, 26, 28, 30, 41, 50, 53, 58, 72, 73, 75 …
- `sui-execution/historical-versions/v2/sui-move-natives/src/crypto/bls12381.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 4, 21, 26, 28, 30, 41, 50, 53, 58, 72, 73, 75 …
- `sui-execution/historical-versions/v3/sui-move-natives/src/crypto/bls12381.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 4, 21, 26, 28, 30, 41, 50, 51, 56, 70, 71, 73 …
- `sui-execution/historical-versions/v4/sui-move-natives/src/crypto/bls12381.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 4, 20, 25, 27, 29, 40, 49, 50, 55, 69, 70, 72 …
- `sui-execution/latest/sui-move-natives/src/crypto/bls12381.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 4, 20, 25, 27, 29, 40, 49, 50, 55, 69, 70, 72 …
- `sui-execution/historical-versions/v4/sui-move-natives/src/lib.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 836, 837, 839, 840, 842, 843, 845, 846, 848, 849, 851, 852 …
- `sui-execution/latest/sui-move-natives/src/lib.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 836, 837, 839, 840, 842, 843, 845, 846, 848, 849, 851, 852 …
- `sui-execution/historical-versions/v0/sui-move-natives/src/lib.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 6, 16, 17, 122, 123, 124, 430, 431, 432, 434, 435, 438 …
- `sui-execution/historical-versions/v1/sui-move-natives/src/lib.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 6, 16, 17, 133, 134, 135, 448, 449, 450, 452, 453, 456 …
- `sui-execution/historical-versions/v2/sui-move-natives/src/lib.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 6, 16, 17, 137, 138, 139, 458, 459, 460, 462, 463, 466 …
- `sui-execution/historical-versions/v3/sui-move-natives/src/lib.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 7, 17, 18, 171, 172, 173, 589, 590, 591, 593, 594, 597 …
- `sui-execution/historical-versions/v4/sui-move-natives/src/lib.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 8, 18, 19, 205, 206, 207, 663, 664, 665, 667, 668, 671 …
- `sui-execution/latest/sui-move-natives/src/lib.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 8, 18, 19, 205, 206, 207, 663, 664, 665, 667, 668, 671 …
- `sui-execution/historical-versions/v0/sui-move-natives/src/crypto/groth16.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 28, 29, 30, 49, 52, 64, 65, 68, 103, 104, 105, 107 …
- `sui-execution/historical-versions/v1/sui-move-natives/src/crypto/groth16.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 28, 29, 30, 49, 52, 64, 65, 68, 103, 104, 105, 107 …
- `sui-execution/historical-versions/v2/sui-move-natives/src/crypto/groth16.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 28, 29, 30, 49, 52, 64, 65, 68, 103, 104, 105, 107 …
- `sui-execution/historical-versions/v3/sui-move-natives/src/crypto/groth16.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 28, 29, 30, 49, 52, 64, 65, 68, 103, 104, 105, 107 …
- `sui-execution/historical-versions/v4/sui-move-natives/src/crypto/groth16.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 31, 32, 33, 52, 55, 67, 68, 71, 123, 124, 125, 127 …
- `sui-execution/latest/sui-move-natives/src/crypto/groth16.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 31, 32, 33, 52, 55, 67, 68, 71, 118, 119, 120, 122 …
- `sui-execution/historical-versions/v0/sui-move-natives/src/lib.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 6, 8, 103, 104, 314, 315, 316, 318, 319, 321, 322, 325 …
- `sui-execution/historical-versions/v1/sui-move-natives/src/lib.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 6, 8, 114, 115, 332, 333, 334, 336, 337, 339, 340, 343 …
- `crates/sui-protocol-config/src/lib.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 2142, 2143, 2146, 2147, 2148, 2149, 2150, 3147, 3148, 3151, 3152, 3153 …
- `sui-execution/historical-versions/v3/sui-move-natives/src/lib.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 754, 755, 757, 758, 760, 761, 763, 764, 766, 767, 769, 770 …
- `crates/sui-protocol-config/src/lib.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 2143, 2148, 2149, 2163, 2164, 3148, 3153, 3154, 3167, 3168, 3668, 3669 …
- `sui-execution/historical-versions/v4/sui-move-natives/src/crypto/groth16.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 25, 33, 70, 71, 89, 102, 103, 127, 128, 199, 201, 203 …
- `sui-execution/latest/sui-move-natives/src/crypto/groth16.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 25, 33, 70, 71, 85, 97, 98, 122, 123, 194, 196, 198 …

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Move crypto natives (BLS12-381, ECDSA k1/r1, Ed25519, Groth16, ECVRF, Ristretto), Sui Bridge (committee ECDSA signatures), User signatures (Ed25519, secp256k1, secp256r1, multisig, zkLogin, passkeys, ML-DSA))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Mysticeti consensus and authority certificates (Ed25519, BLS12-381))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: Move crypto natives (BLS12-381, ECDSA k1/r1, Ed25519, Groth16, ECVRF, Ristretto), Mysticeti consensus and authority certificates (Ed25519, BLS12-381), User signatures (Ed25519, secp256k1, secp256r1, multisig, zkLogin, passkeys, ML-DSA))
  - [Ethereum: Hash-based multi-signatures to replace BLS in consensus](../../docs/playbook.md#ethereum-hash-based-multisig) (research)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Move crypto natives (BLS12-381, ECDSA k1/r1, Ed25519, Groth16, ECVRF, Ristretto), Mysticeti consensus and authority certificates (Ed25519, BLS12-381), User signatures (Ed25519, secp256k1, secp256r1, multisig, zkLogin, passkeys, ML-DSA))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)
- **Shielded and confidential transactions** (found in: Move crypto natives (BLS12-381, ECDSA k1/r1, Ed25519, Groth16, ECVRF, Ristretto), Mysticeti consensus and authority certificates (Ed25519, BLS12-381))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
