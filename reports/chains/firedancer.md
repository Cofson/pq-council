# Post-quantum crypto inventory: Firedancer (Solana validator)

- **Revision:** `ba6d899ed8c3a44c241da7b6edea33708d9123a1`
- **Profile:** firedancer
- **Source files scanned:** 2285
- **Findings:** 470 total, 453 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 10 | 255 | 3028 |
| 🟢 Quantum-safe | 5 | 90 | 1076 |
| 🔵 Post-quantum | 2 | 1 | 20 |
| ⚪ Non-security | 1 | 2 | 0 |

## PQ readiness: 51/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: An optional hash-based (Winternitz) vault program lets users hold funds behind one-time PQ signatures today | +3 |
| migration plan: proposal | +8 |

Migration plan reference: https://solana.com/news/solana-is-going-post-quantum

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction signature verification (Ed25519)** | consensus | Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), X25519 / Curve25519 (key exchange, curve operations) | 37 | Same protocol as Agave: a Solana account address is its Ed25519 public key, so every account is exposed from the day it exists. Firedancer's verify tiles check every transaction's Ed25519 signatures. | Firedancer chose Falcon independently of Anza and published an initial implementation outside this repository (none in the main tree scanned here). Activation needs a Solana feature gate supported by both clients. |
| **Consensus votes and certificates (vote program, Alpenglow Votor)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures | 24 | Validators vote with Ed25519 signatures and Alpenglow certificates aggregate BLS signatures. Forged votes could finalise conflicting forks. | Anza's Quantumglow proposal (July 2026) replaces BLS votes with Ax, a hash-based XMSS-style signature, and drops aggregation: certificates become local events at each node, and a single-signer "approval" message replaces certificate broadcast. It needs a consensus change in both Agave and Firedancer; no date is set. |
| **Block propagation (shreds signed by the leader)** | consensus | Ed25519 signatures | 5 | Leaders sign the Merkle root of each block's shreds with Ed25519. A forged leader signature lets an attacker inject shreds in the leader's slot. | PQ leader signatures over shred Merkle roots. |
| **Signature precompiles and curve syscalls (Ed25519, secp256k1, secp256r1, BN254, BLS12-381)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), X25519 / Curve25519 (key exchange, curve operations) | 43 | Programs verify Ed25519, secp256k1 and secp256r1 signatures and pairing-based proofs through precompiles and syscalls; bridges and smart wallets built on them inherit the exposure. | PQ verification as program code (Falcon-512 runs today at about 170,000 to 183,000 compute units, unaudited); a Falcon syscall (SIMD-0461) was closed until there is more demand. |
| **Confidential balances (ZK ElGamal proof program)** | wallet | Ed25519 signatures, Pedersen commitments and Bulletproofs (confidential amounts), Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), X25519 / Curve25519 (key exchange, curve operations) | 24 | Hidden amounts use twisted ElGamal and Ristretto proofs; recorded data could be decrypted later. | Lattice-based confidential transfers (research). |
| **Gossip (CRDS values signed by node identity)** | p2p-transport | Ed25519 signatures | 4 | Gossip messages are signed with node identity keys (Ed25519). | PQ node identity keys. |
| **QUIC/TLS transport (TPU, repair)** | p2p-transport | Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, RSA, X25519 / Curve25519 (key exchange, curve operations) | 18 | QUIC sessions use X25519 key exchange and Ed25519 certificates; recorded traffic could be decrypted later. | Hybrid ML-KEM key exchange in the TLS stack. |
| **Key guard (validator identity and vote key signing tile)** | wallet | Ed25519 signatures | 8 | The keyguard tile isolates the validator's Ed25519 identity and vote keys; the keys themselves are classical. | Support for PQ key types in the signing tile. |
| **Accounts lattice hash and Proof of History** | node-integrity | — | 7 | Accounts state is committed with a lattice-based homomorphic hash and PoH is a SHA-256 chain; neither is broken by Shor. | No change required. |

## What users can do now

- Keep large holdings under programs that support hash-based signatures, once audited ones exist.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 33 | 998 | hash-based proof systems (STARK/FRI) |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 38 | 586 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 76 | 441 | X25519MLKEM768 hybrid, ML-KEM |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 40 | 382 | lattice-based or hash-based confidential-transfer schemes (research) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 117 | 294 | ML-DSA, SLH-DSA, FN-DSA |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 34 | 270 | ML-DSA, ML-KEM |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 12 | 50 | ML-DSA, SLH-DSA, FN-DSA |
| RSA | 🔴 Shor-broken | signature | 3 | 4 | ML-DSA, ML-KEM |
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 4 | 3 | lattice-based commitments, STARK range proofs (research) |
| SM2 (Chinese national elliptic-curve standard) | 🔴 Shor-broken | signature | 1 | 0 | ML-DSA, SLH-DSA |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 75 | 1051 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 6 | 12 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 8 | 11 | — |
| AES | 🟢 Quantum-safe | encryption | 1 | 1 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 1 | 1 | — |
| ML-KEM (Kyber) | 🔵 Post-quantum | key-exchange | 1 | 15 | — |
| ML-DSA (Dilithium) | 🔵 Post-quantum | signature | 1 | 5 | — |
| SipHash | ⚪ Non-security | dos-protection | 2 | 0 | — |

**Notes**

- *AES:* AES-256 keeps ~128-bit security under Grover; AES-128 drops to ~64-bit.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.
- *ML-DSA (Dilithium):* Structured lattice; see ML-KEM note. Pair with SLH-DSA as a conservative fallback.
- *ML-KEM (Kyber):* Structured (module) lattice. Nov 2026 research lowered long-term confidence in structured lattices; deploy as a hybrid with ECDH and keep crypto agility.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 1378 |
| other | 641 |
| vendored-crypto-library | 537 |
| wallet | 362 |
| p2p-transport | 110 |
| test | 10 |
| bench | 8 |

## Call sites to migrate (top 40 of 319, by layer priority)

- `src/ballet/bls/ref/fd_bls.c` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 8, 16, 24, 25, 27, 36, 37, 38, 42, 47, 50, 55 …
- `src/ballet/bn254/fd_bn254.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 6, 9, 10, 13, 29, 30, 38, 47, 49, 64, 65 …
- `src/ballet/bn254/fd_bn254_final_exp.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 5, 6, 7, 12, 14, 15, 16, 17, 18, 19, 21 …
- `src/ballet/bn254/fd_bn254_internal.h` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 2, 4, 8, 12, 13, 15, 17, 18, 20, 22, 23 …
- `src/ballet/bn254/fd_bn254_pairing.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 6, 7, 8, 11, 13, 14, 15, 16, 17, 18, 19 …
- `src/ballet/bn254/fd_poseidon_params.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 9, 140, 147, 345, 357, 616, 635, 978, 1006, 1417, 1456, 1956 …
- `src/ballet/secp256r1/fd_secp256r1_s2n.c` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 20, 26, 31, 32, 35, 36, 40, 46, 47, 51, 58, 65 …
- `src/ballet/secp256r1/test_secp256r1.c` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 2, 15, 18, 20, 21, 22, 30, 33, 40, 43, 48, 50 …
- `src/flamenco/vm/syscall/fd_vm_syscall_crypto.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 3, 4, 8, 23, 24, 25, 26, 29, 30, 31, 32, 35 …
- `src/ballet/bn254/fd_bn254_g2_inl.h` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 2, 6, 9, 10, 11, 12, 14, 18, 19, 21, 22 …
- `src/ballet/secp256r1/fd_secp256r1.c` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 1, 3, 5, 6, 19, 28, 38, 39, 42, 43, 51, 54 …
- `src/ballet/bn254/fd_bn254_g2.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 8, 9, 10, 11, 12, 15, 16, 17, 20, 21, 22 …
- `src/ballet/bn254/test_bn254.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 2, 16, 22, 29, 86, 103, 104, 105, 107, 112, 132, 146 …
- `src/ballet/bls/fd_bls12_381.c` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 8, 16, 18, 20, 28, 29, 50, 69, 74, 87, 110, 113 …
- `src/ballet/bn254/fd_bn254_field_inl.h` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 2, 5, 11, 12, 23, 24, 25, 26, 27, 28, 29 …
- `src/ballet/bn254/fd_bn254_fp12.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 8, 9, 10, 11, 12, 13, 14, 21, 22, 23, 24 …
- `src/ballet/bn254/fd_bn254_g2_check.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 2, 9, 10, 11, 12, 13, 14, 18, 19, 29, 30 …
- `src/ballet/bn254/fd_bn254_g1.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 2, 7, 11, 15, 16, 17, 18, 19, 20, 24, 25 …
- `src/ballet/bn254/fd_bn254_scalar.h` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 2, 15, 25, 30, 35, 44, 45, 48, 49, 50, 51 …
- `src/ballet/bn254/fd_bn254_field_ext.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 10, 26, 55, 64, 65, 66, 68, 76, 78, 84, 85 …
- `src/ballet/bn254/fd_poseidon.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 7, 9, 11, 16, 20, 21, 22, 23, 28, 34, 36, 37 …
- `src/flamenco/vm/syscall/fd_vm_syscall.h` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 833, 834, 835, 836, 837, 838, 839, 840, 841, 842, 843, 844 …
- `src/flamenco/vm/syscall/fd_vm_syscall_curve.c` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 3, 46, 326, 327, 330, 335, 336, 342, 343, 346, 351, 352 …
- `src/ballet/secp256k1/test_secp256k1.c` · ECDSA over secp256k1 · consensus · lines 27, 42, 54, 77, 101, 117, 123, 131, 135, 136, 137, 138 …
- `src/ballet/secp256r1/fd_secp256r1_private.h` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 1, 2, 6, 12, 15, 20, 21, 22, 23, 25, 28, 35 …
- `src/ballet/bn254/fd_bn254_glv.h` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 2, 6, 12, 24, 79, 97, 98, 116, 117, 134, 146 …
- `src/ballet/bls/avx512/fd_bls.c` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 21, 25, 32, 33, 77, 88, 89, 173, 174, 175, 184, 193 …
- `src/ballet/bn254/fd_bn254_field.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 4, 9, 15, 21, 27, 33, 39, 46, 53, 59, 73 …
- `src/ballet/bn254/fd_bn254.h` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 2, 8, 10, 16, 22, 28, 34, 40, 53, 65, 70 …
- `src/flamenco/vm/syscall/test_vm_syscall_curve.c` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 689, 695, 705, 709, 717, 721, 729, 733, 738, 743, 752, 756 …
- `src/ballet/bn254/fd_poseidon.h` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 2, 11, 23, 30, 31, 32, 33, 34, 35, 36, 37 …
- `src/ballet/secp256r1/fd_secp256r1.h` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 1, 2, 21, 27, 34, 38, 46, 67, 76, 85, 96, 107 …
- `src/flamenco/runtime/program/fd_precompiles.c` · Ed25519 signatures · consensus · lines 9, 12, 16, 72, 73, 75, 78, 89, 92, 122, 236
- `src/flamenco/runtime/program/fd_precompiles.c` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 7, 16, 28, 340, 371, 413, 423, 453
- `src/flamenco/vm/syscall/fd_vm_syscall_curve.c` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 5, 73, 460, 472, 484, 683, 727, 806
- `src/ballet/bn254/test_poseidon.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 48, 49, 50, 51, 57, 60
- `src/flamenco/vm/syscall/fd_vm_syscall.h` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 946, 947, 948, 949, 950, 951
- `src/flamenco/vm/syscall/fd_vm_syscall_curve.c` · X25519 / Curve25519 (key exchange, curve operations) · consensus · lines 2, 311, 359, 521, 535, 575
- `src/ballet/bls/fd_bls.h` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 36, 44, 45, 46, 47
- `src/ballet/secp256r1/fd_secp256r1_ref.c` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 2, 13, 18, 23, 27

## Value behind already-revealed keys

A Solana address is the Ed25519 public key itself, so every account that holds value is exposed from the moment it receives funds.

Published estimates (PQ Council does not measure this; scopes differ, so the numbers do too):

| Estimate | What is counted | Data | Source |
|---|---|---|---|
| 100% of SOL in key-controlled accounts (structural) | Follows from the address format rather than from counting; program derived accounts have no private key and are governed by their program. | not applicable | [Project Eleven: The Quantum Threat to Blockchains, 2026 report](https://blog.projecteleven.com/posts/the-quantum-threat-to-blockchains---2026-report) |

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Block propagation (shreds signed by the leader), Confidential balances (ZK ElGamal proof program), Key guard (validator identity and vote key signing tile))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Consensus votes and certificates (vote program, Alpenglow Votor))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: Consensus votes and certificates (vote program, Alpenglow Votor), Signature precompiles and curve syscalls (Ed25519, secp256k1, secp256r1, BN254, BLS12-381))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Signature precompiles and curve syscalls (Ed25519, secp256k1, secp256r1, BN254, BLS12-381))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)
- **Shielded and confidential transactions** (found in: Signature precompiles and curve syscalls (Ed25519, secp256k1, secp256r1, BN254, BLS12-381), Transaction signature verification (Ed25519))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
