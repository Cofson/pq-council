# Post-quantum crypto inventory: Subtensor (Bittensor)

- **Revision:** `ee1d28f7eff803d0dedc43e2d48a6b9079b1ca04`
- **Profile:** subtensor
- **Source files scanned:** 7090
- **Findings:** 1647 total, 1145 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 16 | 583 | 4097 |
| 🟢 Quantum-safe | 4 | 108 | 321 |
| 🔵 Post-quantum | 4 | 164 | 1843 |
| ⚪ Non-security | 1 | 1 | 0 |

## PQ readiness: 75/100 (grade B)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| post-quantum primitives present in production code | +10 |
| migration plan: activated | +25 |

Migration plan reference: https://x.com/opentensor/status/2129320891284627885

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Coldkeys, hotkeys and extrinsic signatures (Sr25519 / Ed25519)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, Elliptic-curve VRF (ECVRF), Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub), Sr25519 (Schnorrkel, Schnorr over Ristretto25519), Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), X25519 / Curve25519 (key exchange, curve operations) | 55 | Coldkeys and hotkeys are Substrate accounts whose IDs are the public key itself, so they are exposed from creation. Coldkeys hold TAO and stake; hotkeys register miners and validators and set weights. | Live on mainnet since runtime 488 (November 2026): opt-in accounts that sign with ML-DSA-65, Falcon-512 or Falcon-1024, with optional key rotation after every transaction. V500 (December 2026) also lets an existing address bind a post-quantum key without changing address, and adds a governance switch that could stop funds leaving classical accounts (no date set). Existing sr25519/Ed25519 accounts and the EVM stay classical unless their holders move. |
| **EVM compatibility (Frontier precompiles, ECDSA accounts)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1, Ed25519 signatures, Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 6 | EVM accounts and precompiles inherit Ethereum's secp256k1 and precompile exposure. | Follows Ethereum's account and precompile path. |
| **Node service (Aura/GRANDPA block production, networking)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, Elliptic-curve VRF (ECVRF), Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 16 | Block authoring and finality use Substrate's Sr25519/Ed25519 session keys. | Follows Substrate's VRF/signature replacements. |

## What users can do now

- Large holders can move TAO to a post-quantum (ML-DSA-65 or Falcon) account now; check that your wallet supports it first.
- Do not bind a post-quantum key to an existing address until a released wallet can sign for bound addresses - binding cannot be undone.
- Keep coldkeys offline and separate from hotkeys.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 🔴 Shor-broken | signature | 390 | 2056 | ML-DSA, SLH-DSA, FN-DSA |
| Ed25519 signatures | 🔴 Shor-broken | signature | 197 | 983 | ML-DSA, SLH-DSA, FN-DSA |
| Elliptic-curve VRF (ECVRF) | 🔴 Shor-broken | consensus-randomness | 72 | 468 | PQ VRF (research) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 55 | 225 | ML-DSA, SLH-DSA, FN-DSA |
| Pairing-based SNARKs (Groth16, PLONK-KZG) | 🔴 Shor-broken | zk-proof | 17 | 138 | STARK/FRI-based proofs |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 21 | 71 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) | 🔴 Shor-broken | privacy | 17 | 54 | STARK/FRI-based shielded protocols |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 12 | 31 | X25519MLKEM768 hybrid, ML-KEM |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 5 | 23 | lattice-based or hash-based confidential-transfer schemes (research) |
| MuSig2 multisignatures (secp256k1) | 🔴 Shor-broken | signature | 1 | 18 | threshold/multi-sig PQ schemes (research), SLH-DSA k-of-n |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 6 | 12 | hash-based proof systems (STARK/FRI) |
| RSA | 🔴 Shor-broken | signature | 4 | 12 | ML-DSA, ML-KEM |
| SM2 (Chinese national elliptic-curve standard) | 🔴 Shor-broken | signature | 1 | 5 | ML-DSA, SLH-DSA |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 1 | 1 | PQ HD derivation (research) |
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 2 | 0 | lattice-based commitments, STARK range proofs (research) |
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 1 | 0 | FRI / hash-based commitments |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 47 | 147 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 49 | 136 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 13 | 27 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 5 | 11 | — |
| ML-DSA (Dilithium) | 🔵 Post-quantum | signature | 135 | 1467 | — |
| FN-DSA (Falcon) | 🔵 Post-quantum | signature | 34 | 208 | — |
| ML-KEM (Kyber) | 🔵 Post-quantum | key-exchange | 28 | 137 | — |
| Hash-based signatures (SLH-DSA/SPHINCS+, XMSS, LMS, Winternitz) | 🔵 Post-quantum | signature | 31 | 31 | — |
| SipHash | ⚪ Non-security | dos-protection | 1 | 0 | — |

**Notes**

- *ML-DSA (Dilithium):* Structured lattice; see ML-KEM note. Pair with SLH-DSA as a conservative fallback.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub):* A Shor-capable attacker could break proof soundness (forging shielded value) and recover keys from published values; shielded history is exposed to retroactive analysis.
- *ML-KEM (Kyber):* Structured (module) lattice. Nov 2026 research lowered long-term confidence in structured lattices; deploy as a hybrid with ECDH and keep crypto agility.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.
- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| vendored-crypto-library | 2918 |
| test | 1170 |
| other | 813 |
| consensus | 366 |
| bench | 104 |
| example | 45 |

## Call sites to migrate (top 40 of 719, by layer priority)

- `node/src/pq_keystore.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 636, 637, 638, 640, 641, 645, 646, 648, 649, 652, 654, 655 …
- `node/src/pq_keystore.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 73, 149, 214, 558, 559, 561, 565, 566, 568, 571, 573, 574 …
- `pallets/drand/src/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 53, 97, 146, 183, 237, 283, 324, 374, 403, 437, 470, 504 …
- `pallets/hashed-accounts/src/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 187, 188, 191, 192, 209, 216, 238, 244, 245, 248, 253, 329 …
- `precompiles/src/sr25519.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 5, 12, 14, 21, 39, 44, 69, 72, 75, 77, 84, 86 …
- `node/src/pq_keystore.rs` · Ed25519 signatures · consensus · lines 592, 593, 595, 599, 600, 602, 605, 607, 608, 1217, 1222, 1228 …
- `precompiles/src/ed25519.rs` · Ed25519 signatures · consensus · lines 6, 11, 13, 20, 52, 70, 73, 76, 78, 85, 87, 103 …
- `node/src/chain_spec/localnet.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 106, 110, 114, 118, 122, 126, 130, 134, 138, 142, 177, 190
- `node/src/clone_spec.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 465, 528, 577, 582, 620, 688, 857, 914, 915, 1064, 1186
- `pallets/drand/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 114, 117, 120, 131, 132, 140, 141, 144, 148, 149
- `precompiles/src/lib.rs` · Ed25519 signatures · consensus · lines 14, 62, 207, 240, 347, 348, 478, 597, 611, 1128
- `pallets/pq-keys/src/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 66, 97, 109, 147, 189, 198, 699, 768, 770
- `common/src/pq_signature.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 14, 64, 84, 85, 86, 90, 95, 111
- `precompiles/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 47, 72, 208, 241, 350, 351, 1129
- `common/src/pq_signature.rs` · Ed25519 signatures · consensus · lines 12, 63, 78, 79, 80, 110
- `node/src/pq_keystore.rs` · ECDSA over secp256k1 · consensus · lines 610, 617, 623, 625, 631, 633
- `precompiles/src/mock.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 246, 381, 383, 387, 393, 394
- `chain-extensions/src/mock.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 653, 656, 660, 666, 667
- `pallets/commitments/src/mock.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 261, 263, 269, 275, 276
- `pallets/pq-keys/src/tests.rs` · Ed25519 signatures · consensus · lines 616, 618, 695, 769, 813
- `pallets/shield/src/lib.rs` · Sapling-style shielded transactions (Groth16 / BLS12-381 / Jubjub) · consensus · lines 26, 638, 665, 724, 766
- `pallets/subtensor/src/guards/check_evm_key_association.rs` · ECDSA over secp256k1 · consensus · lines 108, 115, 126, 141, 146
- `precompiles/src/lib.rs` · ECDSA over secp256k1 · consensus · lines 39, 325, 1116, 1163, 1166
- `primitives/hashed/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 138, 255, 282, 290, 324
- `runtime/src/authority_codec_migration.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 79, 85, 728, 733, 734
- `pallets/limit-orders/src/authorization.rs` · Ed25519 signatures · consensus · lines 82, 99, 103, 116
- `primitives/hashed/src/mldsa.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 7, 338, 339, 350
- `runtime/src/hashed_extrinsic.rs` · Ed25519 signatures · consensus · lines 573, 576, 656, 710
- `runtime/src/hashed_owner.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 205, 262, 300, 343
- `runtime/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 332, 635, 2787, 2792
- `common/src/pq_signature.rs` · ECDSA over secp256k1 · consensus · lines 16, 101, 102
- `node/src/chain_spec/finney.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 31, 39, 56
- `node/src/chain_spec/mod.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 12, 16, 195
- `node/src/clone_spec.rs` · Ed25519 signatures · consensus · lines 471, 924, 928
- `pallets/drand/src/mock.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 8, 38, 99
- `pallets/drand/src/verifier.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 22, 30, 103
- `pallets/limit-orders/src/authorization.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 84, 105, 117
- `pallets/limit-orders/src/lib.rs` · Ed25519 signatures · consensus · lines 903, 928, 1078
- `pallets/limit-orders/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 903, 928, 1078
- `pallets/pq-keys/src/crypto.rs` · ECDSA over secp256k1 · consensus · lines 92, 94, 267

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Coldkeys, hotkeys and extrinsic signatures (Sr25519 / Ed25519), EVM compatibility (Frontier precompiles, ECDSA accounts), Node service (Aura/GRANDPA block production, networking))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Aggregated consensus signatures (BLS)** (found in: Coldkeys, hotkeys and extrinsic signatures (Sr25519 / Ed25519), EVM compatibility (Frontier precompiles, ECDSA accounts), Node service (Aura/GRANDPA block production, networking))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Coldkeys, hotkeys and extrinsic signatures (Sr25519 / Ed25519))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)
- **Shielded and confidential transactions** (found in: Coldkeys, hotkeys and extrinsic signatures (Sr25519 / Ed25519))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
