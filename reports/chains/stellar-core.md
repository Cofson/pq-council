# Post-quantum crypto inventory: stellar-core (Stellar)

- **Revision:** `3c9814a3f4f4ad2acd85ba053836c110d9700c78`
- **Profile:** stellar-core
- **Source files scanned:** 914
- **Findings:** 70 total, 43 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 3 | 27 | 122 |
| 🟢 Quantum-safe | 3 | 6 | 15 |
| 🔵 Post-quantum | 1 | 1 | 21 |
| ⚪ Non-security | 1 | 7 | 10 |

## PQ readiness: 63/100 (grade B)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| post-quantum primitives present in production code | +10 |
| mitigation: Accounts support multiple weighted signers, so a new key can take control without changing the address | +5 |
| migration plan: proposal | +8 |

Migration plan reference: https://stellar.org/blog/foundation-news/introducing-the-quantum-preparedness-plan

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction signatures and account signers** | consensus | BN254 / alt_bn128 pairing (EVM precompiles, Groth16), Ed25519 signatures | 11 | A Stellar G-address encodes the account's Ed25519 public key directly, so every account is exposed from creation. Accounts can hold several weighted signers, which gives an in-protocol way to add new keys. | SDF's Quantum Preparedness Plan: ML-DSA-44/65 verification as Soroban host functions in 2026 (quantum-safe contract accounts), a protocol upgrade in 2027 letting every account add a quantum-safe signer while keeping its address, and later deprecation of Ed25519. |
| **Stellar Consensus Protocol (signed SCP envelopes)** | consensus | — | 0 | Validators sign SCP envelopes with Ed25519; forged envelopes could make nodes externalise conflicting values. | PQ validator keys within the same protocol upgrade track. |
| **Soroban host crypto (Ed25519, secp256k1/r1, BN254, BLS12-381)** | consensus | Ed25519 signatures | 5 | Contracts verifying classical signatures or pairing-based ZK proofs inherit their exposure. | PQ host functions (ML-DSA first), then contract migrations. |
| **Overlay network (Curve25519 ECDH + HMAC peer authentication)** | p2p-transport | Ed25519 signatures, X25519 / Curve25519 (key exchange, curve operations) | 3 | Peer sessions use Curve25519 key agreement authenticated by Ed25519 node keys; recorded traffic is exposed to harvest-now-decrypt-later. | Hybrid ML-KEM key agreement and PQ node keys. |
| **Crypto helpers (SecretKey, Curve25519)** | core-crypto | Ed25519 signatures, X25519 / Curve25519 (key exchange, curve operations) | 7 | Implementations behind the components above. | PQ key types behind the same interfaces. |

## What users can do now

- Custodians and large holders can move to quantum-safe Soroban contract accounts as host support ships.
- Plan to add a quantum-safe signer to existing accounts when the protocol upgrade is enabled.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Ed25519 signatures | 🔴 Shor-broken | signature | 23 | 64 | ML-DSA, SLH-DSA, FN-DSA |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 1 | 39 | hash-based proof systems (STARK/FRI) |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 5 | 19 | X25519MLKEM768 hybrid, ML-KEM |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 2 | 6 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 3 | 5 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 1 | 4 | — |
| ML-DSA (Dilithium) | 🔵 Post-quantum | signature | 1 | 21 | — |
| SipHash | ⚪ Non-security | dos-protection | 7 | 10 | — |

**Notes**

- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.
- *ML-DSA (Dilithium):* Structured lattice; see ML-KEM note. Pair with SLH-DSA as a conservative fallback.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 125 |
| consensus | 72 |
| core-crypto | 34 |
| other | 8 |
| p2p-transport | 8 |

## Call sites to migrate (top 25 of 25, by layer priority)

- `src/ledger/NetworkConfig.cpp` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 573, 581, 584, 587, 590, 593, 596, 599, 602, 605, 609, 612 …
- `src/transactions/TransactionUtils.cpp` · Ed25519 signatures · consensus · lines 1191, 1194, 1212, 1219, 1895, 2286, 2293, 2332, 2349
- `src/ledger/LedgerHashUtils.h` · Ed25519 signatures · consensus · lines 53, 61, 113, 151, 157, 163
- `src/transactions/SignatureUtils.cpp` · Ed25519 signatures · consensus · lines 26, 41, 52, 58, 96
- `src/ledger/InternalLedgerEntry.cpp` · Ed25519 signatures · consensus · lines 211, 215, 219
- `src/transactions/TransactionFrame.cpp` · Ed25519 signatures · consensus · lines 224, 236, 1290
- `src/rust/src/ed25519_verify.rs` · Ed25519 signatures · consensus · lines 5, 39
- `src/rust/src/bridge.rs` · Ed25519 signatures · consensus · lines 489
- `src/rust/src/lib.rs` · Ed25519 signatures · consensus · lines 32
- `src/transactions/EventManager.cpp` · Ed25519 signatures · consensus · lines 267
- `src/transactions/SetOptionsOpFrame.cpp` · Ed25519 signatures · consensus · lines 311
- `src/transactions/TransactionBridge.cpp` · Ed25519 signatures · consensus · lines 34
- `src/overlay/SurveyManager.cpp` · X25519 / Curve25519 (key exchange, curve operations) · p2p-transport · lines 171, 172, 433, 607, 612
- `src/overlay/PeerAuth.cpp` · X25519 / Curve25519 (key exchange, curve operations) · p2p-transport · lines 38, 39, 81
- `src/crypto/SecretKey.cpp` · Ed25519 signatures · core-crypto · lines 76, 172, 305, 328, 428, 440, 459, 500, 514, 515, 532, 575 …
- `src/crypto/Curve25519.h` · X25519 / Curve25519 (key exchange, curve operations) · core-crypto · lines 30, 33, 45, 50, 56, 71
- `src/crypto/SignerKey.cpp` · Ed25519 signatures · core-crypto · lines 102, 114, 126, 132, 145, 154
- `src/crypto/Curve25519.cpp` · X25519 / Curve25519 (key exchange, curve operations) · core-crypto · lines 20, 31, 51, 78, 96
- `src/crypto/SignerKeyUtils.cpp` · Ed25519 signatures · core-crypto · lines 45, 49, 50
- `src/crypto/SignerKeyUtils.h` · Ed25519 signatures · core-crypto · lines 23
- `src/util/XDRCereal.cpp` · Ed25519 signatures · other · lines 38, 39, 40
- `src/main/SettingsUpgradeUtils.cpp` · Ed25519 signatures · other · lines 127, 128
- `src/main/dumpxdr.cpp` · Ed25519 signatures · other · lines 439
- `src/simulation/TxGenerator.cpp` · Ed25519 signatures · other · lines 985
- `src/util/xdrquery/XDRFieldResolver.h` · Ed25519 signatures · other · lines 121

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Soroban host crypto (Ed25519, secp256k1/r1, BN254, BLS12-381), Transaction signatures and account signers)
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Pairing- or curve-based proof systems** (found in: Transaction signatures and account signers)
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
