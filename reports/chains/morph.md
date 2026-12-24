# Post-quantum crypto inventory: Morph (node, contracts, go-ethereum and Tendermint forks)

- **Revisions:** go-ethereum `830ffb64cb6e219952ba620a792a8ae5f094ee5e`, morph `6c0ed5e1de0b3ac1fa50452c20240a3e799f7daa`, tendermint `b286d1e407e69323c0efd50336e640b2c54b7d22`
- **Profile:** morph
- **Source files scanned:** 2779
- **Findings:** 797 total, 484 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 14 | 243 | 1007 |
| 🟡 Grover-weakened | 1 | 2 | 9 |
| 🟢 Quantum-safe | 6 | 161 | 379 |

## PQ readiness: 40/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **L2 accounts and transaction signatures (secp256k1, EVM precompiles)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, Ed25519 signatures, KZG polynomial commitments, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 103 | Same exposure as Ethereum: secp256k1 accounts are exposed after their first transaction, and the EVM precompiles include ecrecover and the BN254 pairing. | Follows Ethereum's account migration (smart accounts with PQ signatures, then deprecating ECDSA-signed transactions). |
| **Sequencer network (Tendermint fork, Ed25519 and BLS signatures)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, Sr25519 (Schnorrkel, Schnorr over Ristretto25519), X25519 / Curve25519 (key exchange, curve operations), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 39 | Sequencers agree on L2 blocks with Tendermint, signing votes with Ed25519, and sign batches with BLS keys registered in the staking contracts. Forged sequencer signatures could finalise blocks or batches in their names until the batch is challenged on L1. | PQ sequencer keys registered through L1/L2 staking, and a PQ replacement for BLS batch signatures. |
| **Rollup batches, challenges and zk verifiers on Ethereum** | consensus | BN254 / alt_bn128 pairing (EVM precompiles, Groth16), KZG polynomial commitments, Pairing-based SNARKs (Groth16, PLONK-KZG) | 36 | Disputed batches are settled with an SP1 proof wrapped in PLONK over BN254 and checked on Ethereum. Pairing-based verification falls to a quantum attacker, who could prove an invalid state root and drain the bridge. | Verify proofs without a pairing-based wrapper (for example a STARK verifier on L1), and move L1 admin multisigs to PQ-capable accounts. |

## What users can do now

- Hold BGB and other Morph assets in accounts that have not sent transactions, or in smart accounts that can change signature scheme.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 78 | 241 | PQ HD derivation (research) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 67 | 209 | ML-DSA, SLH-DSA, FN-DSA |
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 27 | 133 | FRI / hash-based commitments |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 34 | 132 | hash-based proof systems (STARK/FRI) |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 22 | 98 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| Ed25519 signatures | 🔴 Shor-broken | signature | 26 | 76 | ML-DSA, SLH-DSA, FN-DSA |
| secp256k1 node identity (enode v4 / ENR) | 🔴 Shor-broken | p2p-identity | 20 | 35 | ML-DSA / SLH-DSA identity schemes |
| Pairing-based SNARKs (Groth16, PLONK-KZG) | 🔴 Shor-broken | zk-proof | 14 | 27 | STARK/FRI-based proofs |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 4 | 15 | ML-DSA, ML-KEM |
| Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 🔴 Shor-broken | signature | 3 | 14 | ML-DSA, SLH-DSA, FN-DSA |
| ECIES over secp256k1 (ECDH + AES) | 🔴 Shor-broken | key-exchange | 1 | 13 | ML-KEM (hybrid with ECDH) |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 6 | 9 | ML-KEM (hybrid with ECDH) |
| RSA | 🔴 Shor-broken | signature | 3 | 3 | ML-DSA, ML-KEM |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 1 | 2 | X25519MLKEM768 hybrid, ML-KEM |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 2 | 9 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 130 | 293 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 31 | 41 | — |
| AES | 🟢 Quantum-safe | encryption | 8 | 24 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 2 | 12 | — |
| scrypt / PBKDF2 (password KDF, scrypt proof-of-work) | 🟢 Quantum-safe | key-derivation | 3 | 6 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 2 | 3 | — |

**Notes**

- *AES:* AES-256 keeps ~128-bit security under Grover; AES-128 drops to ~64-bit.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.
- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 1079 |
| consensus | 605 |
| other | 273 |
| p2p-transport | 108 |
| bench | 20 |
| rpc-api | 18 |
| wallet | 3 |
| example | 0 |

## Call sites to migrate (top 40 of 291, by layer priority)

- `go-ethereum/core/vm/contracts.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 28, 29, 30, 166, 167, 168, 169, 170, 171, 172, 997, 1000 …
- `go-ethereum/core/vm/contracts.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 37, 79, 80, 81, 92, 93, 94, 106, 107, 108, 120, 121 …
- `tendermint/proto/tendermint/types/types.pb.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 510, 604, 684, 750, 1520, 1521, 1522, 1523, 1659, 1660, 1661, 1662 …
- `go-ethereum/core/types/tx_blob.go` · KZG polynomial commitments · consensus · lines 30, 74, 75, 76, 80, 94, 101, 108, 109, 112, 121, 123 …
- `go-ethereum/crypto/secp256k1/libsecp256k1/src/secp256k1.c` · ECDSA over secp256k1 · consensus · lines 186, 200, 210, 218, 226, 240, 247, 255, 259, 266, 272, 279 …
- `go-ethereum/crypto/bn256/google/bn256.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 22, 59, 132, 140, 144, 157, 188, 257, 265, 269, 273, 277 …
- `go-ethereum/crypto/secp256k1/libsecp256k1/src/modules/recovery/main_impl.h` · ECDSA over secp256k1 · consensus · lines 10, 12, 27, 38, 53, 60, 68, 74, 82, 83, 123, 163 …
- `go-ethereum/crypto/secp256k1/libsecp256k1/src/java/org_bitcoin_NativeSecp256k1.c` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 61, 123, 138, 144, 253, 256, 260, 297, 300, 304, 349
- `morph/prover/bin/host/src/lib.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 22, 186, 188, 190, 239, 275, 357, 436, 437, 438, 477
- `tendermint/proto/tendermint/crypto/keys.pb.go` · Ed25519 signatures · consensus · lines 78, 96, 226, 310, 378, 379, 380, 381, 432, 433, 488
- `go-ethereum/crypto/crypto.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 121, 128, 136, 161, 169, 177, 185, 196, 252, 258
- `go-ethereum/crypto/secp256k1/libsecp256k1/include/secp256k1_recovery.h` · ECDSA over secp256k1 · consensus · lines 26, 36, 38, 49, 52, 63, 67, 83, 99, 102
- `go-ethereum/core/vm/contracts.go` · ECDSA over secp256k1 · consensus · lines 65, 74, 87, 101, 115, 129, 143, 157, 322
- `go-ethereum/crypto/bn256/cloudflare/bn256.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 19, 54, 133, 163, 186, 269, 304, 343, 437
- `go-ethereum/crypto/kzg4844/kzg4844_gokzg.go` · KZG polynomial commitments · consensus · lines 17, 23, 76, 86, 97, 123, 124, 130, 135
- `go-ethereum/core/vm/contracts.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 38, 174, 1433, 1436, 1441, 1453, 1459, 1460
- `tendermint/crypto/ed25519/ed25519.go` · Ed25519 signatures · consensus · lines 1, 9, 34, 58, 77, 115, 125, 154
- `go-ethereum/crypto/bn256/gnark/pairing.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 4, 36, 52, 53, 65, 66
- `go-ethereum/crypto/secp256k1/libsecp256k1/include/secp256k1.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 251, 273, 469, 482, 513, 540, 566
- `go-ethereum/crypto/secp256k1/libsecp256k1/include/secp256k1.h` · ECDSA over secp256k1 · consensus · lines 296, 317, 335, 351, 375, 424, 453
- `go-ethereum/crypto/secp256k1/libsecp256k1/src/secp256k1.c` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 148, 163, 389, 402, 448, 494, 525
- `morph/node/l1sequencer/signer.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 37, 43, 48, 55, 68, 69, 75
- `morph/prover/crates/executor/client/src/verifier/blob_verifier.rs` · KZG polynomial commitments · consensus · lines 3, 37, 38, 46, 47, 49, 60
- `tendermint/crypto/encoding/codec.go` · Ed25519 signatures · consensus · lines 7, 23, 26, 45, 47, 49, 50
- `tendermint/crypto/sr25519/privkey.go` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 1, 10, 28, 34, 49, 95, 107
- `go-ethereum/accounts/keystore/keystore.go` · ECDSA over secp256k1 · consensus · lines 273, 287, 288, 300, 312, 313
- `tendermint/crypto/sr25519/pubkey.go` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 1, 10, 18, 42, 50, 52
- `tendermint/types/block.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 632, 647, 687, 761, 772, 839
- `tendermint/types/vote.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 59, 83, 203, 208, 231, 272
- `go-ethereum/crypto/bn256/bn256_fast.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 9, 12, 17, 21, 25
- `go-ethereum/crypto/bn256/bn256_slow.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 9, 11, 15, 19, 23
- `go-ethereum/crypto/bn256/gnark/gt.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 1, 7, 15, 28, 33
- `go-ethereum/crypto/secp256k1/ext.h` · ECDSA over secp256k1 · consensus · lines 24, 27, 30, 56, 62
- `go-ethereum/crypto/secp256k1/libsecp256k1/src/java/org/bitcoin/NativeSecp256k1.java` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 137, 169, 438, 440, 442
- `go-ethereum/crypto/secp256k1/libsecp256k1/src/java/org_bitcoin_NativeSecp256k1.c` · ECDSA over secp256k1 · consensus · lines 7, 58, 64, 86, 92
- `tendermint/abci/types/pubkey.go` · Ed25519 signatures · consensus · lines 6, 11, 12, 28, 29
- `go-ethereum/accounts/abi/bind/auth.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 86, 88, 145, 146
- `go-ethereum/accounts/abi/bind/auth.go` · ECDSA over secp256k1 · consensus · lines 96, 126, 150, 157
- `go-ethereum/accounts/keystore/key.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 49, 123, 134, 141
- `go-ethereum/accounts/scwallet/wallet.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 934, 940, 1003, 1007

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: , L2 accounts and transaction signatures (secp256k1, EVM precompiles))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Sequencer network (Tendermint fork, Ed25519 and BLS signatures))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: L2 accounts and transaction signatures (secp256k1, EVM precompiles), Sequencer network (Tendermint fork, Ed25519 and BLS signatures))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: L2 accounts and transaction signatures (secp256k1, EVM precompiles), Rollup batches, challenges and zk verifiers on Ethereum)
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
