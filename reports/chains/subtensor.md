# Post-quantum crypto inventory: Subtensor (Bittensor)

- **Revision:** `24df82f16984c684f0380344c27c3715995cb1dd`
- **Profile:** subtensor
- **Source files scanned:** 1866
- **Findings:** 595 total, 379 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 10 | 189 | 971 |
| 🟢 Quantum-safe | 4 | 34 | 97 |
| 🔵 Post-quantum | 4 | 68 | 753 |
| ⚪ Non-security | 1 | 1 | 0 |

## PQ readiness: 50/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| post-quantum primitives present in production code | +10 |

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Coldkeys, hotkeys and extrinsic signatures (Sr25519 / Ed25519)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, Elliptic-curve VRF (ECVRF), Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub), Sr25519 (Schnorrkel, Schnorr over Ristretto25519), Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), X25519 / Curve25519 (key exchange, curve operations) | 41 | Coldkeys and hotkeys are Substrate accounts whose IDs are the public key itself, so they are exposed from creation. Coldkeys hold TAO and stake; hotkeys register miners and validators and set weights. | The code contains a hashed-accounts pallet with ML-DSA and Falcon verification, which can authorise accounts with post-quantum keys; whether it is enabled on mainnet was not verified. Otherwise follows Substrate's PQ account work. |
| **EVM compatibility (Frontier precompiles, ECDSA accounts)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 6 | EVM accounts and precompiles inherit Ethereum's secp256k1 and precompile exposure. | Follows Ethereum's account and precompile path. |
| **Node service (Aura/GRANDPA block production, networking)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures, Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 14 | Block authoring and finality use Substrate's Sr25519/Ed25519 session keys. | Follows Substrate's VRF/signature replacements. |

## What users can do now

- Keep coldkeys offline and separate from hotkeys; plan to rotate both when PQ accounts are available.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 🔴 Shor-broken | signature | 129 | 496 | ML-DSA, SLH-DSA, FN-DSA |
| Ed25519 signatures | 🔴 Shor-broken | signature | 72 | 345 | ML-DSA, SLH-DSA, FN-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 19 | 43 | ML-DSA, SLH-DSA, FN-DSA |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 8 | 18 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) | 🔴 Shor-broken | privacy | 6 | 17 | STARK/FRI-based shielded protocols |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 5 | 17 | X25519MLKEM768 hybrid, ML-KEM |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 2 | 17 | lattice-based or hash-based confidential-transfer schemes (research) |
| RSA | 🔴 Shor-broken | signature | 4 | 12 | ML-DSA, ML-KEM |
| SM2 (Chinese national elliptic-curve standard) | 🔴 Shor-broken | signature | 1 | 5 | ML-DSA, SLH-DSA |
| Elliptic-curve VRF (ECVRF) | 🔴 Shor-broken | consensus-randomness | 2 | 1 | PQ VRF (research) |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 21 | 67 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 8 | 17 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 6 | 8 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 2 | 5 | — |
| ML-DSA (Dilithium) | 🔵 Post-quantum | signature | 54 | 562 | — |
| FN-DSA (Falcon) | 🔵 Post-quantum | signature | 20 | 129 | — |
| ML-KEM (Kyber) | 🔵 Post-quantum | key-exchange | 17 | 60 | — |
| Hash-based signatures (SLH-DSA/SPHINCS+, XMSS, LMS, Winternitz) | 🔵 Post-quantum | signature | 2 | 2 | — |
| SipHash | ⚪ Non-security | dos-protection | 1 | 0 | — |

**Notes**

- *ML-KEM (Kyber):* Structured (module) lattice. Nov 2026 research lowered long-term confidence in structured lattices; deploy as a hybrid with ECDH and keep crypto agility.
- *ML-DSA (Dilithium):* Structured lattice; see ML-KEM note. Pair with SLH-DSA as a conservative fallback.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub):* A Shor-capable attacker could break proof soundness (forging shielded value) and recover keys from published values; shielded history is exposed to retroactive analysis.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| other | 599 |
| test | 355 |
| consensus | 205 |
| vendored-crypto-library | 167 |
| bench | 47 |

## Call sites to migrate (top 40 of 234, by layer priority)

- `pallets/drand/src/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 53, 97, 146, 183, 237, 283, 324, 374, 403, 437, 470, 504 …
- `precompiles/src/sr25519.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 5, 12, 14, 21, 39, 44, 69, 72, 75, 77, 84, 86 …
- `pallets/hashed-accounts/src/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 171, 172, 175, 176, 193, 200, 222, 228, 229, 232, 237, 313
- `precompiles/src/ed25519.rs` · Ed25519 signatures · consensus · lines 6, 11, 13, 20, 70, 73, 76, 78, 85, 87, 103, 119
- `node/src/chain_spec/localnet.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 80, 84, 88, 92, 96, 100, 104, 108, 112, 153
- `precompiles/src/lib.rs` · Ed25519 signatures · consensus · lines 14, 62, 191, 224, 328, 329, 459, 578, 592
- `pallets/drand/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 114, 117, 120, 127, 128, 131, 135, 136
- `precompiles/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 47, 72, 192, 225, 331, 332
- `precompiles/src/mock.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 244, 366, 368, 372, 378, 379
- `chain-extensions/src/mock.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 651, 654, 658, 664, 665
- `pallets/commitments/src/mock.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 227, 229, 235, 241, 242
- `pallets/shield/src/lib.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 26, 591, 617, 637, 674
- `pallets/subtensor/src/guards/check_evm_key_association.rs` · ECDSA over secp256k1 · consensus · lines 94, 101, 112, 127, 132
- `primitives/hashed/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 83, 200, 227, 235, 254
- `node/src/chain_spec/finney.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 31, 39, 56
- `node/src/clone_spec.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 432, 463, 639
- `pallets/drand/src/mock.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 8, 38, 99
- `pallets/drand/src/verifier.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 22, 30, 103
- `pallets/limit-orders/src/authorization.rs` · Ed25519 signatures · consensus · lines 81, 98, 110
- `pallets/limit-orders/src/authorization.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 83, 99, 111
- `pallets/limit-orders/src/lib.rs` · Ed25519 signatures · consensus · lines 867, 891, 1016
- `pallets/limit-orders/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 867, 891, 1016
- `pallets/shield/src/mock.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 8, 9, 130
- `pallets/subtensor/src/macros/genesis.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 8, 14, 17
- `runtime/src/hashed_auth.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 214, 685, 914
- `runtime/src/hashed_extrinsic.rs` · Ed25519 signatures · consensus · lines 254, 266, 297
- `runtime/src/lib.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 89, 2981, 2989
- `node/src/chain_spec/mod.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 12, 15
- `node/src/command.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 184, 231
- `node/src/consensus/aura_consensus.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 22, 23
- `node/src/consensus/hybrid_import_queue.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 35, 36
- `node/src/service.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 397, 400
- `node/src/service/warp_sync_checkpoint.rs` · Ed25519 signatures · consensus · lines 293, 405
- `pallets/shield/src/extension.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 1, 74
- `pallets/shield/src/tests.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 11, 372
- `precompiles/src/lib.rs` · ECDSA over secp256k1 · consensus · lines 39, 308
- `primitives/hashed/src/falcon.rs` · Ed25519 signatures · consensus · lines 406, 500
- `primitives/hashed/src/lib.rs` · Ed25519 signatures · consensus · lines 85, 212
- `primitives/hashed/src/mldsa.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 7, 309
- `runtime/src/hashed_extrinsic.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 412, 420

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Coldkeys, hotkeys and extrinsic signatures (Sr25519 / Ed25519), EVM compatibility (Frontier precompiles, ECDSA accounts), Node service (Aura/GRANDPA block production, networking))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Aggregated consensus signatures (BLS)** (found in: Coldkeys, hotkeys and extrinsic signatures (Sr25519 / Ed25519), EVM compatibility (Frontier precompiles, ECDSA accounts), Node service (Aura/GRANDPA block production, networking))
  - [Ethereum: Hash-based multi-signatures to replace BLS in consensus](../../docs/playbook.md#ethereum-hash-based-multisig) (research)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Coldkeys, hotkeys and extrinsic signatures (Sr25519 / Ed25519))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)
- **Shielded and confidential transactions** (found in: Coldkeys, hotkeys and extrinsic signatures (Sr25519 / Ed25519))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
