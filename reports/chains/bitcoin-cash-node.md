# Post-quantum crypto inventory: Bitcoin Cash Node

- **Revision:** `07576013c91ff4a3a74acd85f189c69121cdad1b`
- **Profile:** bitcoin-cash-node
- **Source files scanned:** 1345
- **Findings:** 197 total, 122 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 5 | 37 | 323 |
| 🟠 Needs review | 1 | 6 | 37 |
| 🟡 Grover-weakened | 2 | 10 | 32 |
| 🟢 Quantum-safe | 6 | 35 | 163 |
| ⚪ Non-security | 1 | 12 | 28 |

## PQ readiness: 53/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| Shor-broken crypto in node-integrity | -5 |
| mitigation: P2PKH and P2SH outputs hide the public key behind a hash until first spend | +5 |
| mitigation: Quantumroot vaults let users protect coins with hash-based (LM-OTS) signatures in script, live since the May 2026 upgrade | +5 |
| migration plan: proposal | +8 |

Migration plan reference: https://bitcoincashresearch.org/t/chip-2026-06-post-quantum-and-hybrid-signatures/1864

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Script signature verification (ECDSA and Schnorr over secp256k1)** | consensus | BIP340 Schnorr over secp256k1, ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 4 | Coins are spent with ECDSA or Schnorr signatures over secp256k1. P2PKH outputs reveal the key at first spend, so reused addresses leave the remaining coins exposed. Bitcoin Cash has no Taproot, so key-path exposure does not apply. | CHIP-2026-06 proposes post-quantum (SLH-DSA first) and hybrid signatures in the check-signature opcodes, with a May 2027 activation target if it locks in. Quantumroot vaults already allow hash-based (LM-OTS) protection in script today. |
| **Key generation, signing and BIP32 derivation** | wallet | BIP340 Schnorr over secp256k1, ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 9 | Wallet keys and HD derivation are secp256k1-based. xpubs shared with watch-only services expose every derived public key. | New PQ key types and descriptors; HD derivation for PQ schemes is still research. Wallet must support dual (classical + PQ) keys during migration. |
| **Wallet file encryption** | wallet | — | 3 | AES-256-CBC with a SHA-512 based KDF. Not affected by Shor. | No change required. |
| **Vendored libsecp256k1** | vendored-crypto-library | ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, Elliptic-curve multiset hash (ECMH), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 15 | Implementation of every secp256k1 operation above. | PQ schemes would come from a separate, audited library. |
| **Double-spend proofs (DSProof)** | node-integrity | BIP340 Schnorr over secp256k1 | 1 | Double-spend proofs relay two conflicting signed spends. They rely on the same secp256k1 signatures, so a quantum attacker who can forge those could also fabricate proofs; merchants using 0-conf would be misled. | Follows the signature migration. |
| **Elliptic-curve multiset hash (ECMH) for UTXO commitments** | node-integrity | Elliptic-curve multiset hash (ECMH), MuHash3072 (multiplicative set hash) | 7 | The UTXO set hash used for fast-sync snapshots adds points on secp256k1. With discrete logarithms, collisions can be constructed, so a forged snapshot could match a published commitment. | Switch to a hash-based multiset (MuHash or LtHash), as Bitcoin Core did. |

## What users can do now

- For long-term savings, use a wallet that supports Quantumroot vaults (hash-based signatures, live since the May 2026 upgrade).
- Avoid address reuse so public keys stay hidden until spending.
- Treat xpubs as sensitive; avoid sharing them with third-party services.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Elliptic-curve multiset hash (ECMH) | 🔴 Shor-broken | utxo-set-hash | 8 | 120 | MuHash3072 or lattice/hash-based set commitments |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 17 | 99 | PQ HD derivation (research) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 17 | 89 | ML-DSA, SLH-DSA, FN-DSA |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 6 | 8 | ML-KEM (hybrid with ECDH) |
| BIP340 Schnorr over secp256k1 | 🔴 Shor-broken | signature | 7 | 7 | ML-DSA, SLH-DSA, FN-DSA |
| MuHash3072 (multiplicative set hash) | 🟠 Needs review | utxo-set-hash | 6 | 37 | hash-based incremental set commitments |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 8 | 22 | — |
| SHA-1 | 🟡 Grover-weakened | hashing | 3 | 10 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 17 | 51 | — |
| AES | 🟢 Quantum-safe | encryption | 4 | 38 | — |
| SHA-512 / HMAC-SHA512 | 🟢 Quantum-safe | hashing | 8 | 35 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 4 | 22 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 3 | 12 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 2 | 5 | — |
| SipHash | ⚪ Non-security | dos-protection | 12 | 28 | — |

**Notes**

- *Elliptic-curve multiset hash (ECMH):* Adds hashed elements as points on secp256k1. Discrete logarithms let an attacker construct collisions, so commitments to a UTXO set can be forged. Integrity of snapshots, not spending authority.
- *MuHash3072 (multiplicative set hash):* Collision resistance rests on discrete log in a 3072-bit group, which Shor breaks. Used for UTXO-set commitments (assumeutxo / coinstatsindex), not for spending authority, so impact is integrity of snapshots rather than theft.
- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.
- *AES:* AES-256 keeps ~128-bit security under Grover; AES-128 drops to ~64-bit.
- *SHA-1:* Classically broken for collisions; only acceptable in legacy, non-security paths.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 386 |
| vendored-crypto-library | 140 |
| node-integrity | 86 |
| wallet | 57 |
| consensus | 30 |
| bench | 24 |
| rpc-api | 6 |
| other | 4 |

## Call sites to migrate (top 40 of 57, by layer priority)

- `src/pubkey.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 182, 210, 239, 251, 260, 266, 281, 285, 291, 297, 309, 317
- `src/pubkey.cpp` · ECDSA over secp256k1 · consensus · lines 10, 40, 163, 169, 194, 195, 219, 228, 229, 233, 330
- `src/pubkey.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 185, 192, 202
- `src/pubkey.cpp` · BIP340 Schnorr over secp256k1 · consensus · lines 199
- `src/pubkey.h` · BIP340 Schnorr over secp256k1 · consensus · lines 165
- `src/pubkey.h` · ECDSA over secp256k1 · consensus · lines 174
- `src/script/interpreter.cpp` · BIP340 Schnorr over secp256k1 · consensus · lines 2572
- `src/key.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 87, 110, 140, 173, 183, 186, 209, 215, 217, 337, 359, 367 …
- `src/key.cpp` · ECDSA over secp256k1 · wallet · lines 16, 228, 253, 260, 265, 301, 308, 313
- `src/script/descriptor.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 142, 146, 174, 182, 198, 232, 621, 622
- `src/key_io.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 54, 55, 68, 78, 79, 92
- `src/wallet/wallet.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 320, 322, 324, 326, 5095
- `src/key.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 154, 161, 171, 172
- `src/key_io.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 21, 22, 23, 24
- `src/key.cpp` · BIP340 Schnorr over secp256k1 · wallet · lines 271
- `src/key.h` · BIP340 Schnorr over secp256k1 · wallet · lines 122
- `src/key.h` · ECDSA over secp256k1 · wallet · lines 136
- `src/script/sign.cpp` · BIP340 Schnorr over secp256k1 · wallet · lines 37
- `src/wallet/rpcdump.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 920
- `src/wallet/rpcwallet.cpp` · ECDSA over secp256k1 · wallet · lines 668
- `src/ec_multiset.cpp` · Elliptic-curve multiset hash (ECMH) · node-integrity · lines 5, 11, 29, 30, 33, 36, 38, 40, 42, 45, 46, 53 …
- `src/ec_multiset.h` · Elliptic-curve multiset hash (ECMH) · node-integrity · lines 19, 25, 29, 33, 39, 42, 44, 45, 47, 53, 59, 62 …
- `src/crypto/muhash.cpp` · MuHash3072 (multiplicative set hash) · node-integrity · lines 6, 283, 294, 298, 300, 308, 314, 320, 325
- `src/crypto/muhash.h` · MuHash3072 (multiplicative set hash) · node-integrity · lines 91, 99, 102, 105, 108, 111, 114, 119
- `src/coinstats.cpp` · Elliptic-curve multiset hash (ECMH) · node-integrity · lines 22, 99, 103, 135, 160, 229, 230
- `src/index/coinstatsindex.cpp` · Elliptic-curve multiset hash (ECMH) · node-integrity · lines 38, 48, 77, 78, 79, 231, 275
- `src/coinstats.cpp` · MuHash3072 (multiplicative set hash) · node-integrity · lines 67, 107, 111, 136, 164, 226
- `src/coinstats.h` · Elliptic-curve multiset hash (ECMH) · node-integrity · lines 9, 27, 72, 81, 92, 94
- `src/index/coinstatsindex.cpp` · MuHash3072 (multiplicative set hash) · node-integrity · lines 39, 49, 82, 83, 230, 274
- `src/coinstats.h` · MuHash3072 (multiplicative set hash) · node-integrity · lines 8, 81, 97, 99
- `src/dsproof/dsproof_validate.cpp` · BIP340 Schnorr over secp256k1 · node-integrity · lines 68
- `src/rpc/blockchain.cpp` · MuHash3072 (multiplicative set hash) · rpc-api · lines 1193, 1211, 1228, 1311
- `src/rpc/blockchain.cpp` · Elliptic-curve multiset hash (ECMH) · rpc-api · lines 1172, 1192, 1312, 1314
- `src/rpc/misc.cpp` · ECDSA over secp256k1 · rpc-api · lines 229, 276
- `src/qt/signverifymessagedialog.cpp` · ECDSA over secp256k1 · other · lines 159, 236
- `contrib/devtools/copyright_header.py` · ECDH over secp256k1 (incl. ElligatorSwift / BIP324) · other · lines 21
- `contrib/devtools/copyright_header.py` · ECDSA over secp256k1 · other · lines 22
- `src/secp256k1/include/secp256k1_multiset.h` · Elliptic-curve multiset hash (ECMH) · vendored-crypto-library · lines 22, 34, 36, 49, 51, 66, 68, 82, 84, 85, 97, 100 …
- `src/secp256k1/src/secp256k1.c` · ECDSA over secp256k1 · vendored-crypto-library · lines 289, 303, 313, 321, 329, 343, 350, 358, 362, 369, 375, 382 …
- `src/secp256k1/src/modules/recovery/main_impl.h` · ECDSA over secp256k1 · vendored-crypto-library · lines 10, 12, 27, 38, 53, 60, 68, 74, 82, 83, 123, 129 …

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Spend authorisation in a UTXO / script model** (found in: Key generation, signing and BIP32 derivation, Script signature verification (ECDSA and Schnorr over secp256k1))
  - [Pearl: An XMSS signature opcode inside P2MR script trees from genesis](../../docs/playbook.md#pearl-xmss-opcode) (live on mainnet)
  - [Bitcoin: P2MR outputs that never expose a key on-chain until spend](../../docs/playbook.md#bitcoin-p2mr) (specified)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
