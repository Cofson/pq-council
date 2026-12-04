# Post-quantum crypto inventory: Pearl (pearld, Oyster wallet)

- **Revision:** `81327bd264529c8482991980bb15ed74808f067e`
- **Profile:** pearl
- **Source files scanned:** 1512
- **Findings:** 332 total, 291 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 7 | 242 | 1275 |
| 🟠 Needs review | 1 | 1 | 2 |
| 🟡 Grover-weakened | 1 | 6 | 11 |
| 🟢 Quantum-safe | 4 | 21 | 72 |
| 🔵 Post-quantum | 1 | 18 | 82 |
| ⚪ Non-security | 1 | 1 | 0 |

## PQ readiness: 85/100 (grade A)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| Shor-broken crypto in node-integrity | -5 |
| post-quantum primitives present in production code | +10 |
| mitigation: P2MR outputs commit only to a Merkle root of scripts; keys are revealed at spend time | +5 |
| mitigation: OP_CHECKXMSSSIG lets outputs require a hash-based (XMSS) signature, live since genesis | +10 |
| migration plan: activated | +25 |

Migration plan reference: https://github.com/pearl-research-labs/pearl/tree/master/xmss

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Script signature verification (Schnorr/ECDSA over secp256k1, OP_CHECKXMSSSIG)** | consensus | ECDSA over secp256k1, MuHash3072 (multiplicative set hash), MuSig2 multisignatures (secp256k1), secp256k1 node identity (enode v4 / ENR) | 9 | Most outputs are still spent with secp256k1 signatures (Taproot key path or ECDSA), which a quantum attacker could forge. Outputs whose script path requires OP_CHECKXMSSSIG (XMSS, hash-based) inside a P2MR tree are not exposed that way. | The post-quantum path already exists in consensus: P2MR outputs with XMSS script leaves. Remaining work is wallet defaults and, eventually, retiring secp256k1 spending. |
| **Oyster wallet keys and HD derivation (secp256k1)** | wallet | BIP340 Schnorr over secp256k1 | 5 | The wallet derives secp256k1 keys with BIP32; addresses that reveal those keys are exposed. | Wallet support for XMSS state management and PQ-default addresses. |
| **ZK proof-of-useful-work (Plonky2/STARKy, Blake3)** | node-integrity | Pairing-based SNARKs (Groth16, PLONK-KZG) | 228 | Mining proofs use hash-based (FRI) proof systems; Shor does not break them. | No change required. |
| **P2P v2 transport (ElligatorSwift ECDH)** | p2p-transport | — | 2 | Encrypted transport keyed with secp256k1 ECDH; recorded traffic could be decrypted later. | Hybrid ML-KEM key exchange. |

## What users can do now

- Use P2MR outputs with an XMSS leaf for long-term holdings, where your wallet supports it.
- XMSS keys are stateful; never reuse a one-time key index (follow the wallet's guidance).

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Pairing-based SNARKs (Groth16, PLONK-KZG) | 🔴 Shor-broken | zk-proof | 229 | 1249 | STARK/FRI-based proofs |
| BIP340 Schnorr over secp256k1 | 🔴 Shor-broken | signature | 5 | 16 | ML-DSA, SLH-DSA, FN-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 2 | 5 | ML-DSA, SLH-DSA, FN-DSA |
| MuSig2 multisignatures (secp256k1) | 🔴 Shor-broken | signature | 2 | 3 | threshold/multi-sig PQ schemes (research), SLH-DSA k-of-n |
| secp256k1 node identity (enode v4 / ENR) | 🔴 Shor-broken | p2p-identity | 1 | 1 | ML-DSA / SLH-DSA identity schemes |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 1 | 1 | ML-DSA, ML-KEM |
| Ed25519 signatures | 🔴 Shor-broken | signature | 2 | 0 | ML-DSA, SLH-DSA, FN-DSA |
| MuHash3072 (multiplicative set hash) | 🟠 Needs review | utxo-set-hash | 1 | 2 | hash-based incremental set commitments |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 6 | 11 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 15 | 48 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 6 | 21 | — |
| scrypt / PBKDF2 (password KDF, scrypt proof-of-work) | 🟢 Quantum-safe | key-derivation | 1 | 2 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 1 | 1 | — |
| Hash-based signatures (SLH-DSA/SPHINCS+, XMSS, LMS, Winternitz) | 🔵 Post-quantum | signature | 18 | 82 | — |
| SipHash | ⚪ Non-security | dos-protection | 1 | 0 | — |

**Notes**

- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.
- *MuHash3072 (multiplicative set hash):* Collision resistance rests on discrete log in a 3072-bit group, which Shor breaks. Used for UTXO-set commitments (assumeutxo / coinstatsindex), not for spending authority, so impact is integrity of snapshots rather than theft.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| node-integrity | 1247 |
| example | 48 |
| test | 36 |
| bench | 26 |
| other | 18 |
| consensus | 8 |
| wallet | 2 |
| p2p-transport | 0 |

## Call sites to migrate (top 40 of 229, by layer priority)

- `node/btcec/ecdsa/signature.go` · ECDSA over secp256k1 · consensus · lines 235, 238, 245, 246
- `node/btcec/schnorr/musig2/keys.go` · MuHash3072 (multiplicative set hash) · consensus · lines 120, 122
- `node/btcec/schnorr/musig2/nonces.go` · MuSig2 multisignatures (secp256k1) · consensus · lines 31, 35
- `node/btcec/schnorr/musig2/context.go` · secp256k1 node identity (enode v4 / ENR) · consensus · lines 361
- `node/btcec/schnorr/musig2/sign.go` · MuSig2 multisignatures (secp256k1) · consensus · lines 20
- `wallet/wallet/psbt.go` · BIP340 Schnorr over secp256k1 · wallet · lines 313, 357
- `plonky2/plonky2/src/plonk/proof.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 11, 28, 29, 30, 31, 32, 44, 57, 68, 76, 144, 166 …
- `plonky2/plonky2/src/plonk/get_challenges.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 16, 17, 18, 19, 34, 58, 59, 63, 68, 69, 77, 78 …
- `plonky2/plonky2/src/util/serialization/mod.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 43, 44, 48, 49, 50, 365, 366, 378, 379, 389, 391, 392 …
- `plonky2/plonky2/src/recursion/recursive_verifier.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 6, 7, 8, 9, 10, 13, 14, 70, 71, 74, 85, 91 …
- `plonky2/starky/src/batch_universal.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60 …
- `zk-pow/src/v4/circuit/driver.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 61, 62, 63, 64, 65, 66, 67, 68, 394, 396, 408, 698 …
- `plonky2/plonky2/src/plonk/verifier.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 9, 10, 11, 12, 13, 14, 15, 60, 61, 64, 70, 78 …
- `zk-pow/src/v4/circuit/wrapper.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94 …
- `plonky2/plonky2/src/batch_fri/oracle.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 7, 8, 9, 10, 11, 12, 13, 24, 29, 30, 643, 644 …
- `plonky2/plonky2/src/plonk/circuit_data.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 45, 46, 47, 48, 49, 50, 637, 641, 645, 649, 658, 669 …
- `plonky2/starky/src/batch_stark_testing.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 9, 10, 11, 12, 13, 14, 500, 501, 502, 503, 504, 505 …
- `plonky2/starky/src/pair_stark/test_pair.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24 …
- `plonky2/starky/src/prover.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19 …
- `zk-pow/src/v4/circuit/circuit_utils.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 10, 11, 12, 13, 14, 15, 296, 297, 298, 305, 306, 308 …
- `plonky2/starky/src/batch_prover.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23 …
- `plonky2/starky/src/verifier.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 7, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23 …
- `zk-pow/src/v4/circuit/blake3_stark/stark.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 43, 44, 45, 46, 47, 48, 437, 457, 532, 533, 898, 1370 …
- `plonky2/plonky2/src/plonk/prover.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 10, 26, 27, 30, 31, 32, 33, 34, 218, 266, 270, 287 …
- `plonky2/plonky2/src/recursion/conditional_recursive_verifier.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 15, 16, 17, 18, 78, 89, 100, 101, 112, 198, 200, 201 …
- `plonky2/starky/src/cross_table_lookup.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 1245 …
- `plonky2/starky/src/fibonacci_stark.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 9, 10, 11, 12, 13, 14, 142, 143, 144, 145, 146, 147 …
- `plonky2/starky/src/get_challenges.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16 …
- `plonky2/starky/src/lookup.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24 …
- `plonky2/starky/src/permutation_stark.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 8, 9, 10, 11, 12, 13, 104, 105, 106, 107, 108, 109 …
- `zk-pow/src/v1/api/proof_utils.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 2, 3, 4, 5, 6, 881, 1006, 1014, 1044, 1050, 1054, 1093 …
- `zk-pow/src/v2/api/proof_utils.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 3, 4, 5, 6, 7, 1036, 1430, 1438, 1467, 1473, 1477, 1517 …
- `zk-pow/src/v4/api/zk.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 82, 83, 84, 85, 86, 87, 88, 303, 544, 546, 578, 590 …
- `plonky2/starky/src/unconstrained_stark.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 8, 9, 10, 11, 12, 13, 85, 86, 87, 88, 89, 90 …
- `zk-pow/src/v4/circuit/input_quant_stark/stark.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 198, 199, 200, 201, 202, 203, 316, 533, 570, 622, 2316, 2317 …
- `plonky2/starky/src/proof.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 9, 10, 11, 12, 15, 16, 17, 18, 19, 20, 21, 22
- `zk-pow/src/v4/circuit/matmul_h100/stark.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 50, 51, 52, 53, 54, 55, 191, 491, 1593, 1594, 1595, 1596
- `plonky2/plonky2/src/batch_fri/prover.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 5, 6, 7, 18, 19, 319, 320, 334, 335, 336, 876
- `plonky2/plonky2/src/plonk/validate_shape.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 5, 6, 7, 40, 49, 51, 52, 61, 64, 66, 67
- `plonky2/starky/src/batch_prover/polynomials.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · node-integrity · lines 7, 8, 9, 10, 11, 12, 13, 14, 15, 166, 167

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Spend authorisation in a UTXO / script model** (found in: Oyster wallet keys and HD derivation (secp256k1), Script signature verification (Schnorr/ECDSA over secp256k1, OP_CHECKXMSSSIG))
  - [Bitcoin Cash: Hash-based vaults in script today, PQ signature opcodes proposed](../../docs/playbook.md#bch-quantumroot) (live on mainnet)
  - [Bitcoin: P2MR outputs that never expose a key on-chain until spend](../../docs/playbook.md#bitcoin-p2mr) (specified)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
