# Post-quantum crypto inventory: Dogecoin Core

- **Revision:** `138f7a8517d3a9553ee99e0909ada2a620fc77d4`
- **Profile:** dogecoin
- **Source files scanned:** 881
- **Findings:** 140 total, 97 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 4 | 28 | 267 |
| 🟡 Grover-weakened | 2 | 12 | 36 |
| 🟢 Quantum-safe | 5 | 32 | 143 |
| ⚪ Non-security | 1 | 9 | 18 |

## PQ readiness: 45/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: P2PKH/P2WPKH/P2SH outputs hide the public key behind a hash until first spend | +5 |

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Script signature verification (OP_CHECKSIG, ECDSA only)** | consensus | ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 4 | Coins are spent with ECDSA over secp256k1. P2PK outputs reveal the key at creation; P2PKH outputs reveal it at first spend, so address reuse leaves remaining coins exposed. Dogecoin has no Taproot, so key-path exposure from Taproot does not apply. | Needs a soft or hard fork adding a PQ output type and signature check, then users must move coins. No Dogecoin-specific proposal was found; Bitcoin's BIP-360/361 drafts are the nearest reference. |
| **Key generation, signing, PSBT/MuSig2 and BIP32 derivation** | wallet | ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 6 | Wallet keys and HD derivation are secp256k1-based. xpubs shared with watch-only services expose every derived public key. | New PQ key types and descriptors; HD derivation for PQ schemes is still research. Wallet must support dual (classical + PQ) keys during migration. |
| **Wallet file encryption** | wallet | — | 3 | AES-256-CBC with a SHA-512 based KDF. Not affected by Shor. | No change required. |
| **Vendored libsecp256k1** | vendored-crypto-library | BIP340 Schnorr over secp256k1, ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 17 | Implementation of every secp256k1 operation above. | PQ schemes would come from a separate, audited library. |
| **Scrypt proof of work (AuxPoW merged mining)** | node-integrity | — | 3 | Scrypt and SHA-256 are hash-based; Grover gives at most a quadratic mining speed-up. | No change required. |

## What users can do now

- Do not reuse addresses; spend from an address once, change goes to a fresh one.
- Prefer coins on P2WPKH/P2PKH outputs that have never been spent from.
- Track the PQ output-type proposal and migrate once activated.
- Treat xpubs as sensitive; avoid sharing them with third-party services.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 16 | 153 | PQ HD derivation (research) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 16 | 92 | ML-DSA, SLH-DSA, FN-DSA |
| BIP340 Schnorr over secp256k1 | 🔴 Shor-broken | signature | 4 | 16 | ML-DSA, SLH-DSA, FN-DSA |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 4 | 6 | ML-KEM (hybrid with ECDH) |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 10 | 27 | — |
| SHA-1 | 🟡 Grover-weakened | hashing | 3 | 9 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 16 | 60 | — |
| AES | 🟢 Quantum-safe | encryption | 4 | 37 | — |
| SHA-512 / HMAC-SHA512 | 🟢 Quantum-safe | hashing | 8 | 21 | — |
| scrypt / PBKDF2 (password KDF, scrypt proof-of-work) | 🟢 Quantum-safe | key-derivation | 4 | 15 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 3 | 10 | — |
| SipHash | ⚪ Non-security | dos-protection | 9 | 18 | — |

**Notes**

- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.
- *AES:* AES-256 keeps ~128-bit security under Grover; AES-128 drops to ~64-bit.
- *SHA-1:* Classically broken for collisions; only acceptable in legacy, non-security paths.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 327 |
| vendored-crypto-library | 195 |
| wallet | 35 |
| consensus | 29 |
| bench | 24 |
| example | 22 |
| other | 6 |
| rpc-api | 2 |

## Call sites to migrate (top 39 of 39, by layer priority)

- `src/pubkey.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 173, 203, 212, 219, 223, 232, 237, 250, 253, 258, 263, 273 …
- `src/pubkey.cpp` · ECDSA over secp256k1 · consensus · lines 9, 35, 157, 163, 168, 184, 185, 188, 194, 195, 198, 294
- `src/pubkey.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 207, 214, 225
- `src/pubkey.h` · ECDSA over secp256k1 · consensus · lines 169
- `src/key.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 57, 67, 91, 116, 124, 127, 156, 161, 163, 225, 239, 245 …
- `src/key.cpp` · ECDSA over secp256k1 · wallet · lines 15, 169, 177, 179, 198, 203, 206
- `src/key.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 144, 151, 162, 163
- `src/wallet/wallet.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 136, 137, 138, 139
- `src/key.h` · ECDSA over secp256k1 · wallet · lines 129
- `src/wallet/rpcdump.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 652
- `src/wallet/rpcwallet.cpp` · ECDSA over secp256k1 · wallet · lines 539
- `src/rpc/misc.cpp` · ECDSA over secp256k1 · rpc-api · lines 383, 425
- `src/base58.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · other · lines 167, 168
- `src/qt/signverifymessagedialog.cpp` · ECDSA over secp256k1 · other · lines 154, 229
- `contrib/devtools/copyright_header.py` · ECDH over secp256k1 (incl. ElligatorSwift / BIP324) · other · lines 20
- `contrib/devtools/copyright_header.py` · ECDSA over secp256k1 · other · lines 21
- `src/secp256k1/src/modules/extrakeys/main_impl.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · vendored-crypto-library · lines 13, 17, 21, 39, 43, 51, 58, 73, 98, 113, 117, 126 …
- `src/secp256k1/src/secp256k1.c` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · vendored-crypto-library · lines 228, 246, 269, 284, 528, 539, 551, 561, 569, 585, 588, 604 …
- `src/secp256k1/src/secp256k1.c` · ECDSA over secp256k1 · vendored-crypto-library · lines 295, 309, 319, 327, 335, 349, 356, 364, 368, 375, 381, 388 …
- `src/secp256k1/include/secp256k1.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · vendored-crypto-library · lines 372, 394, 411, 620, 633, 649, 660, 668, 688, 701, 716, 735 …
- `src/secp256k1/src/modules/recovery/main_impl.h` · ECDSA over secp256k1 · vendored-crypto-library · lines 10, 12, 27, 38, 53, 60, 68, 74, 82, 83, 123, 133 …
- `src/secp256k1/include/secp256k1_extrakeys.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · vendored-crypto-library · lines 47, 61, 76, 93, 120, 150, 166, 179, 193, 213, 239
- `src/secp256k1/include/secp256k1_recovery.h` · ECDSA over secp256k1 · vendored-crypto-library · lines 26, 36, 38, 50, 53, 64, 68, 86, 102, 105
- `src/secp256k1/src/valgrind_ctime_test.c` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · vendored-crypto-library · lines 89, 93, 123, 128, 134, 140, 147, 153, 159, 166
- `src/secp256k1/src/modules/recovery/tests_exhaustive_impl.h` · ECDSA over secp256k1 · vendored-crypto-library · lines 11, 24, 39, 63, 64, 91, 132, 133, 137
- `src/secp256k1/src/modules/extrakeys/tests_exhaustive_impl.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · vendored-crypto-library · lines 31, 32, 35, 36, 39, 40, 44, 46
- `src/secp256k1/src/modules/schnorrsig/main_impl.h` · BIP340 Schnorr over secp256k1 · vendored-crypto-library · lines 132, 195, 197, 200, 201, 204, 216, 219
- `src/secp256k1/include/secp256k1.h` · ECDSA over secp256k1 · vendored-crypto-library · lines 432, 453, 471, 487, 518, 566, 599
- `src/secp256k1/include/secp256k1_schnorrsig.h` · BIP340 Schnorr over secp256k1 · vendored-crypto-library · lines 119, 129, 136, 151, 170
- `src/secp256k1/src/valgrind_ctime_test.c` · ECDSA over secp256k1 · vendored-crypto-library · lines 19, 76, 97, 101, 118
- `src/secp256k1/contrib/lax_der_privatekey_parsing.c` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · vendored-crypto-library · lines 48, 58, 82, 107
- `src/secp256k1/src/modules/schnorrsig/tests_exhaustive_impl.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · vendored-crypto-library · lines 196, 205, 206, 207
- `src/secp256k1/contrib/lax_der_parsing.c` · ECDSA over secp256k1 · vendored-crypto-library · lines 19, 140, 144
- `src/secp256k1/src/modules/ecdh/main_impl.h` · ECDH over secp256k1 (incl. ElligatorSwift / BIP324) · vendored-crypto-library · lines 10, 29
- `src/secp256k1/src/modules/schnorrsig/main_impl.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · vendored-crypto-library · lines 154, 244
- `src/secp256k1/src/modules/schnorrsig/tests_exhaustive_impl.h` · BIP340 Schnorr over secp256k1 · vendored-crypto-library · lines 126, 172
- `src/secp256k1/src/valgrind_ctime_test.c` · ECDH over secp256k1 (incl. ElligatorSwift / BIP324) · vendored-crypto-library · lines 15, 106
- `src/secp256k1/include/secp256k1_ecdh.h` · ECDH over secp256k1 (incl. ElligatorSwift / BIP324) · vendored-crypto-library · lines 50
- `src/secp256k1/src/valgrind_ctime_test.c` · BIP340 Schnorr over secp256k1 · vendored-crypto-library · lines 169

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Spend authorisation in a UTXO / script model** (found in: Key generation, signing, PSBT/MuSig2 and BIP32 derivation, Script signature verification (OP_CHECKSIG, ECDSA only))
  - [Bitcoin Cash: Hash-based vaults in script today, PQ signature opcodes proposed](../../docs/playbook.md#bch-quantumroot) (live on mainnet)
  - [Pearl: An XMSS signature opcode inside P2MR script trees from genesis](../../docs/playbook.md#pearl-xmss-opcode) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
