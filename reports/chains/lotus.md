# Post-quantum crypto inventory: Lotus (Filecoin)

- **Revision:** `ba38db3175aa13e7b2a21c17e2e407e7706ab1f1`
- **Profile:** lotus
- **Source files scanned:** 1493
- **Findings:** 165 total, 117 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 6 | 60 | 253 |
| 🟢 Quantum-safe | 3 | 42 | 51 |

## PQ readiness: 40/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Storage proofs (PoRep, WinningPoSt, WindowPoSt; Groth16 over BLS12-381)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Elliptic-curve VRF (ECVRF), Pairing-based SNARKs (Groth16, PLONK-KZG) | 37 | Proofs that providers store data are Groth16 SNARKs over BLS12-381 (aggregated with SnarkPack). A quantum attacker could forge storage proofs, earning rewards and block-production power without storing data. | Hash-based (STARK/FRI) proof systems for PoRep and PoSt; no FIP found. |
| **Block production (election tickets, drand beacon, F3 finality)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Elliptic-curve VRF (ECVRF), Pairing-based SNARKs (Groth16, PLONK-KZG) | 9 | Leader election uses BLS-based tickets and the drand randomness beacon (threshold BLS); F3 fast finality aggregates BLS signatures. Forged tickets or beacon values could bias leader election. | PQ VRF / beacon and PQ finality signatures. |
| **Message signatures (BLS and secp256k1 addresses)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Elliptic-curve VRF (ECVRF), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 14 | f1 (secp256k1) and f3 (BLS) addresses sign messages; f3 addresses are the BLS public key itself. | A new PQ address type, then users move funds. |
| **FEVM (Ethereum-compatible accounts and precompiles)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1 | 3 | f4/0x accounts inherit Ethereum's secp256k1 and precompile exposure. | Follows Ethereum's account and precompile path. |
| **libp2p networking** | p2p-transport | — | 1 | libp2p peer identities and Noise handshakes are classical. | PQ peer identities and hybrid handshakes. |

## What users can do now

- Prefer f1 (secp256k1, hash-based) addresses over f3 (BLS) for holdings, since f3 addresses expose the public key.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Pairing-based SNARKs (Groth16, PLONK-KZG) | 🔴 Shor-broken | zk-proof | 25 | 140 | STARK/FRI-based proofs |
| Elliptic-curve VRF (ECVRF) | 🔴 Shor-broken | consensus-randomness | 17 | 59 | PQ VRF (research) |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 18 | 33 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 13 | 20 | ML-DSA, SLH-DSA, FN-DSA |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 1 | 1 | PQ HD derivation (research) |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 1 | 0 | lattice-based or hash-based confidential-transfer schemes (research) |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 27 | 28 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 14 | 21 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 1 | 2 | — |

**Notes**

- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 190 |
| test | 109 |
| other | 63 |

## Call sites to migrate (top 40 of 72, by layer priority)

- `storage/sealer/ffiwrapper/verifier_cgo.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 18, 37, 40, 53, 139, 142, 143, 146, 150, 152, 155, 158 …
- `chain/types/cbor_gen.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 516, 517, 520, 524, 562, 569, 572, 605, 606, 609, 613, 676 …
- `chain/proofs/ffi/verifier_cgo.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 24, 27, 28, 31, 35, 37, 40, 43, 45, 48, 51, 53
- `storage/sealer/manager_post.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 20, 24, 25, 67, 81, 85, 86, 225, 239, 243
- `storage/sealer/mock/mock.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 347, 368, 438, 442, 652, 678, 724, 729, 748
- `storage/sealer/storiface/storage.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 45, 46, 48, 49, 136, 137, 138, 139, 141
- `chain/gen/gen.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 387, 408, 410, 413, 670, 672, 675, 687
- `chain/consensus/filcns/filecoin.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 230, 283, 296, 451, 452, 455, 456
- `storage/sealer/worker_local.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 606, 648, 651, 652, 655, 737
- `chain/gen/gen.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 708, 712, 716, 720, 724
- `chain/proofs/mock/mock.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 42, 57, 61, 66, 80
- `chain/proofs/verifier.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 12, 13, 14, 15, 17
- `chain/types/blockheader.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 19, 23, 47, 48, 197
- `chain/vm/syscalls.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 256, 293, 294, 306, 307
- `chain/messagepool/selection.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 103, 136, 188, 200
- `chain/messagepool/selection.go` · ECDSA over secp256k1 · consensus · lines 111, 138, 190, 204
- `chain/vm/gas.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 327, 331, 334, 338
- `chain/consensus/utils.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 56, 64, 69
- `chain/messagepool/messagepool.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 384, 828, 996
- `chain/types/signedmessage.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 16, 34, 93
- `miner/miner.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 664, 672, 678
- `storage/sealer/ffiwrapper/sealer_cgo.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 1350, 1351, 1354
- `storage/winning_prover.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 57, 73, 77
- `chain/consensus/signatures.go` · ECDSA over secp256k1 · consensus · lines 66, 68
- `chain/gen/genesis/genesis.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 326, 331
- `chain/rand/rand.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 36, 100
- `chain/types/electionproof.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 13, 181
- `chain/types/mock/chain.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 68, 71
- `chain/types/mock/chain.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 75, 81
- `chain/types/tipset.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 184, 185
- `chain/vm/gas.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 111, 161
- `chain/vm/gas.go` · ECDSA over secp256k1 · consensus · lines 112, 162
- `lib/sigs/bls/init.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 19, 84
- `lib/sigs/secp/init.go` · ECDSA over secp256k1 · consensus · lines 31, 59
- `node/impl/eth/utils.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 93, 387
- `node/impl/eth/utils.go` · ECDSA over secp256k1 · consensus · lines 259, 281
- `storage/sealer/storiface/worker.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 154, 155
- `storage/wdpost/wdpost_run.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 417, 456
- `chain/consensus/common.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 385
- `chain/consensus/filcns/filecoin.go` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 393

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: FEVM (Ethereum-compatible accounts and precompiles), Message signatures (BLS and secp256k1 addresses), Storage proofs (PoRep, WinningPoSt, WindowPoSt; Groth16 over BLS12-381))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Block production (election tickets, drand beacon, F3 finality))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: Block production (election tickets, drand beacon, F3 finality), FEVM (Ethereum-compatible accounts and precompiles), Message signatures (BLS and secp256k1 addresses))
  - [Ethereum: Hash-based multi-signatures to replace BLS in consensus](../../docs/playbook.md#ethereum-hash-based-multisig) (research)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Block production (election tickets, drand beacon, F3 finality), Storage proofs (PoRep, WinningPoSt, WindowPoSt; Groth16 over BLS12-381))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
