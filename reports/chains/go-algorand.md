# Post-quantum crypto inventory: go-algorand (Algorand)

- **Revision:** `ea4fb39a870de590de6a06064944d6fdb0a04f05`
- **Profile:** go-algorand
- **Source files scanned:** 1889
- **Findings:** 400 total, 234 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 10 | 140 | 1035 |
| 🟢 Quantum-safe | 4 | 18 | 30 |
| 🔵 Post-quantum | 2 | 23 | 273 |

## PQ readiness: 85/100 (grade A)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| post-quantum primitives present in production code | +10 |
| mitigation: Accounts can rekey to a new authorising key without changing address | +5 |
| mitigation: State proofs for light clients already use Falcon signatures | +5 |
| migration plan: activated | +25 |

Migration plan reference: https://tools.prnewswire.com/en-us/live/20813/release/20260618EN87050

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction signatures (Ed25519, multisig, logic sigs, native Falcon)** | consensus | Ed25519 signatures, Elliptic-curve VRF (ECVRF), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 12 | Addresses are Ed25519 public keys, so classical keys are exposed from creation. The code defines native Falcon-1024 transaction signatures, enabled from consensus version v42 (Falcon-512 is in vFuture), and accounts can rekey to a new authorising key without changing address. | Algorand Foundation roadmap: native PQ accounts (Falcon) in 2026, PQ multisig and staking from PQ accounts, broad quantum resilience by the end of 2027. |
| **Agreement protocol (VRF sortition, participation keys)** | consensus | Ed25519 signatures, Elliptic-curve VRF (ECVRF) | 16 | Committee selection uses an elliptic-curve VRF and votes are signed with Ed25519-based one-time participation keys. Forged VRF proofs or votes could bias or take over agreement. | PQ VRF and participation keys (part of the 2027 roadmap). |
| **State proofs (Falcon-based compact certificates)** | consensus | — | 11 | State proofs already use Falcon signatures and hash-based Merkle commitments, which makes them a post-quantum path for light clients and bridges. Note the November 2026 structured-lattice research when relying on Falcon alone. | Already post-quantum. |
| **AVM crypto opcodes (ed25519verify, ecdsa_verify, BN254/BLS12-381, falcon_verify)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), Ed25519 signatures, Elliptic-curve VRF (ECVRF), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 8 | Contracts using classical opcodes inherit their exposure; Falcon verification is available to contracts. | Contracts switch to the PQ opcodes. |
| **Crypto library (libsodium fork, secp256k1)** | vendored-crypto-library | ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, Ed25519 signatures, Elliptic-curve VRF (ECVRF), X25519 / Curve25519 (key exchange, curve operations), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 77 | Implementations behind the components above. | PQ schemes are added alongside. |
| **Networking (WebSocket and libp2p)** | p2p-transport | Ed25519 signatures | 1 | Peer identities on the libp2p path are Ed25519; traffic relies on TLS where configured. | PQ peer identities and hybrid TLS. |

## What users can do now

- Rekey accounts to a Falcon (post-quantum) key once your wallet supports it; the address stays the same.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 38 | 392 | X25519MLKEM768 hybrid, ML-KEM |
| Ed25519 signatures | 🔴 Shor-broken | signature | 53 | 213 | ML-DSA, SLH-DSA, FN-DSA |
| Elliptic-curve VRF (ECVRF) | 🔴 Shor-broken | consensus-randomness | 45 | 125 | PQ VRF (research) |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 6 | 86 | hash-based proof systems (STARK/FRI) |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 5 | 81 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 11 | 67 | ML-DSA, SLH-DSA, FN-DSA |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 8 | 39 | PQ HD derivation (research) |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 9 | 24 | ML-DSA, ML-KEM |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 5 | 7 | ML-KEM (hybrid with ECDH) |
| RSA | 🔴 Shor-broken | signature | 1 | 1 | ML-DSA, ML-KEM |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 10 | 19 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 4 | 9 | — |
| scrypt / PBKDF2 (password KDF, scrypt proof-of-work) | 🟢 Quantum-safe | key-derivation | 1 | 2 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 4 | 0 | — |
| FN-DSA (Falcon) | 🔵 Post-quantum | signature | 22 | 142 | — |
| ML-DSA (Dilithium) | 🔵 Post-quantum | signature | 12 | 131 | — |

**Notes**

- *ML-DSA (Dilithium):* Structured lattice; see ML-KEM note. Pair with SLH-DSA as a conservative fallback.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 636 |
| vendored-crypto-library | 550 |
| consensus | 302 |
| core-crypto | 132 |
| other | 41 |
| bench | 20 |
| p2p-transport | 7 |
| rpc-api | 3 |
| wallet | 0 |

## Call sites to migrate (top 40 of 155, by layer priority)

- `data/transactions/logic/pairing.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 24, 25, 26, 63, 64, 65, 66, 102, 103, 104, 105, 139 …
- `data/transactions/logic/pairing.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 27, 28, 29, 59, 60, 61, 62, 98, 99, 100, 101, 134 …
- `crypto/onetimesig.go` · Ed25519 signatures · consensus · lines 45, 46, 54, 59, 60, 61, 70, 71, 74, 76, 78, 122 …
- `data/account/participationRegistry.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 85, 136, 137, 138, 139, 166, 691, 692, 693, 694, 695, 731 …
- `data/transactions/logic/opcodes.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 75, 1000, 1005, 1019, 1022, 1024, 1027, 1042, 1047, 1056, 1060, 1067 …
- `data/transactions/logic/opcodes.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 75, 999, 1004, 1009, 1012, 1014, 1017, 1032, 1037, 1055, 1059, 1062 …
- `data/account/participation.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 51, 70, 95, 96, 138, 139, 171, 245, 257, 282, 294
- `data/transactions/logic/fields.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 800, 802, 837, 838, 871, 904, 936, 969
- `data/transactions/logic/fields.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 804, 806, 839, 840, 873, 905, 938, 970
- `agreement/proposal.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 142, 163, 184, 186, 259, 261, 306
- `data/transactions/logic/fields_string.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 296, 297, 303, 318, 323, 338, 343
- `crypto/vrf.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 41, 44, 49, 52, 60, 61
- `data/account/msgp_gen.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 61, 96, 141, 143, 192, 198
- `data/transactions/logic/crypto.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 31, 32, 63, 64, 106, 107
- `data/transactions/logic/crypto.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 33, 34, 65, 66, 104, 105
- `agreement/msgp_gen.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 5162, 5205, 5207, 5232, 5238
- `data/transactions/logic/opcodes.go` · Ed25519 signatures · consensus · lines 708, 709, 710, 864, 865
- `data/account/account.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 139, 159, 173, 174
- `data/account/registeryDbOps.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 148, 151, 152, 174
- `data/transactions/logic/crypto.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 349, 390, 392, 433
- `data/transactions/logic/fields_string.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 298, 299, 319, 339
- `agreement/pseudonode.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 302, 310, 330
- `data/transactions/logic/doc.go` · Ed25519 signatures · consensus · lines 80, 81, 399
- `data/transactions/logic/fields.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 307, 1289, 1338
- `data/transactions/logic/opcodes.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 70, 979, 980
- `ledger/store/trackerdb/msgp_gen.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 536, 783, 955
- `crypto/onetimesigpersist.go` · Ed25519 signatures · consensus · lines 67, 68
- `data/basics/msgp_gen.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 1004, 3041
- `data/basics/userBalance.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 75, 151
- `data/committee/credential.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 94, 139
- `data/transactions/logic/crypto.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 540, 548
- `data/transactions/logic/doc.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 113, 114
- `data/transactions/logic/doc.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 321, 399
- `data/transactions/msgp_gen.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 2658, 6299
- `agreement/agreementtest/keyManager.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 43
- `agreement/vote.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 169
- `data/transactions/keyreg.go` · Elliptic-curve VRF (ECVRF) · consensus · lines 34
- `data/transactions/logic/fields.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 769
- `data/transactions/logic/opcodes.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 69
- `data/transactions/sig_scheme.go` · Ed25519 signatures · consensus · lines 114

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: AVM crypto opcodes (ed25519verify, ecdsa_verify, BN254/BLS12-381, falcon_verify), Agreement protocol (VRF sortition, participation keys), Transaction signatures (Ed25519, multisig, logic sigs, native Falcon))
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
  - [Solana: Winternitz one-time-signature vault programs](../../docs/playbook.md#solana-winternitz-vault) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: AVM crypto opcodes (ed25519verify, ecdsa_verify, BN254/BLS12-381, falcon_verify))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: AVM crypto opcodes (ed25519verify, ecdsa_verify, BN254/BLS12-381, falcon_verify))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
