# Post-quantum crypto inventory: Litecoin Core

- **Revision:** `9fe73a4bd1433f9b90ee0ea5fc6e985b6702d343`
- **Profile:** litecoin
- **Source files scanned:** 1577
- **Findings:** 301 total, 181 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 6 | 80 | 794 |
| 🟡 Grover-weakened | 2 | 14 | 38 |
| 🟢 Quantum-safe | 6 | 42 | 198 |
| ⚪ Non-security | 1 | 12 | 23 |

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
| **Script signature verification (ECDSA, Taproot)** | consensus | BIP340 Schnorr over secp256k1, ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 6 | Defines who may spend coins. A Shor-capable attacker who sees a public key can forge spends. Exposure depends on output type: P2PK and Taproot reveal the key on-chain at creation; P2PKH/P2WPKH reveal it at first spend, so address reuse leaves remaining coins exposed. | Needs a soft fork adding a PQ output type, then users must move coins. No Litecoin-specific proposal was found; Bitcoin's BIP-360/361 drafts are the nearest reference. |
| **Key generation, signing, PSBT/MuSig2 and BIP32 derivation** | wallet | ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 14 | Wallet keys and HD derivation are secp256k1-based. xpubs shared with watch-only services expose every derived public key. | New PQ key types and descriptors; HD derivation for PQ schemes is still research. Wallet must support dual (classical + PQ) keys during migration. |
| **Wallet file encryption** | wallet | — | 3 | AES-256-CBC with a SHA-512 based KDF. Not affected by Shor. | No change required. |
| **Vendored libsecp256k1** | vendored-crypto-library | — | 0 | Implementation of every secp256k1 operation above. | PQ schemes would come from a separate, audited library. |
| **MimbleWimble Extension Blocks (MWEB)** | consensus | BIP340 Schnorr over secp256k1, ECDSA over secp256k1, MuSig2 multisignatures (secp256k1), Pedersen commitments and Bulletproofs (confidential amounts), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 24 | MWEB hides amounts in Pedersen commitments with Bulletproof range proofs and uses Schnorr signatures and stealth addresses. A Shor-capable attacker could forge range proofs and open commitments, creating undetectable inflation inside MWEB, and could deanonymise recorded MWEB history. Peg-out totals bound how much could leave MWEB. | PQ commitments and range proofs are open research; a fallback is to freeze MWEB or force peg-outs before quantum attacks are practical. |
| **Scrypt proof of work** | node-integrity | — | 3 | Scrypt is hash-based; Grover gives at most a quadratic mining speed-up. | No change required. |

## What users can do now

- Do not reuse addresses; spend from an address once, change goes to a fresh one.
- Prefer coins on P2WPKH/P2PKH outputs that have never been spent from.
- Track the PQ output-type proposal and migrate once activated.
- Treat xpubs as sensitive; avoid sharing them with third-party services.
- Treat MWEB privacy as temporary and avoid holding large balances inside MWEB long term.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 41 | 450 | lattice-based commitments, STARK range proofs (research) |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 30 | 204 | PQ HD derivation (research) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 20 | 104 | ML-DSA, SLH-DSA, FN-DSA |
| BIP340 Schnorr over secp256k1 | 🔴 Shor-broken | signature | 9 | 23 | ML-DSA, SLH-DSA, FN-DSA |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 5 | 7 | ML-KEM (hybrid with ECDH) |
| MuSig2 multisignatures (secp256k1) | 🔴 Shor-broken | signature | 2 | 6 | threshold/multi-sig PQ schemes (research), SLH-DSA k-of-n |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 12 | 29 | — |
| SHA-1 | 🟡 Grover-weakened | hashing | 3 | 9 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 21 | 61 | — |
| SHA-512 / HMAC-SHA512 | 🟢 Quantum-safe | hashing | 10 | 53 | — |
| AES | 🟢 Quantum-safe | encryption | 4 | 38 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 5 | 19 | — |
| scrypt / PBKDF2 (password KDF, scrypt proof-of-work) | 🟢 Quantum-safe | key-derivation | 4 | 15 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 3 | 12 | — |
| SipHash | ⚪ Non-security | dos-protection | 12 | 23 | — |

**Notes**

- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.
- *AES:* AES-256 keeps ~128-bit security under Grover; AES-128 drops to ~64-bit.
- *SHA-1:* Classically broken for collisions; only acceptable in legacy, non-security paths.
- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 621 |
| other | 518 |
| consensus | 188 |
| wallet | 88 |
| bench | 74 |

## Call sites to migrate (top 40 of 100, by layer priority)

- `src/libmw/src/crypto/Pedersen.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 4, 10, 15, 17, 18, 23, 24, 33, 51, 54, 72, 75 …
- `src/libmw/src/crypto/Bulletproofs.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 1, 17, 19, 22, 23, 36, 53, 56, 59, 65, 69, 93 …
- `src/pubkey.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 180, 187, 188, 197, 225, 235, 243, 248, 262, 265, 270, 275 …
- `src/pubkey.cpp` · ECDSA over secp256k1 · consensus · lines 9, 36, 159, 165, 191, 205, 206, 209, 215, 217, 220, 307
- `src/libmw/include/mw/consensus/KernelSumValidator.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 5, 67, 100, 106, 108, 159, 160, 179, 183, 189
- `src/libmw/src/crypto/ConversionUtil.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 10, 13, 72, 74, 75, 87, 90, 102, 104
- `src/libmw/src/crypto/PublicKeys.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 12, 18, 39, 59, 69, 85, 91, 106, 112
- `src/libmw/src/crypto/MuSig.cpp` · MuSig2 multisignatures (secp256k1) · consensus · lines 1, 11, 26, 56, 83
- `src/libmw/src/crypto/MuSig.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 14, 20, 37, 69, 95
- `src/script/interpreter.cpp` · ECDSA over secp256k1 · consensus · lines 363, 1191, 1645, 1657, 1672
- `src/script/interpreter.cpp` · BIP340 Schnorr over secp256k1 · consensus · lines 1651, 1653, 1690, 1837, 1838
- `src/script/interpreter.h` · ECDSA over secp256k1 · consensus · lines 227, 260, 266, 283, 285
- `src/libmw/src/crypto/Context.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 15, 20, 37, 41
- `src/libmw/src/crypto/secp256k1-zkp.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 4, 5, 7, 8
- `src/libmw/src/models/crypto/Commitment.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 3, 14, 19, 24
- `src/pubkey.cpp` · BIP340 Schnorr over secp256k1 · consensus · lines 170, 176, 181, 184
- `src/pubkey.h` · BIP340 Schnorr over secp256k1 · consensus · lines 210, 217, 223, 224
- `src/pubkey.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 231, 238, 247, 254
- `src/libmw/include/mw/consensus/Aggregation.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 3, 54, 55
- `src/libmw/include/mw/crypto/Blinds.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 3, 80, 81
- `src/libmw/include/mw/crypto/Pedersen.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 6, 47, 51
- `src/libmw/src/crypto/ConversionUtil.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 13, 20, 21
- `src/libmw/src/models/tx/Output.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 4, 5, 58
- `src/libmw/include/mw/models/tx/OutputMask.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 4, 30
- `src/libmw/src/crypto/ConversionUtil.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 30, 47
- `src/libmw/src/crypto/ConversionUtil.cpp` · ECDSA over secp256k1 · consensus · lines 117, 178
- `src/libmw/src/crypto/SecretKeys.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 8, 10
- `src/libmw/src/wallet/TxBuilder.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 96, 136
- `src/script/interpreter.h` · BIP340 Schnorr over secp256k1 · consensus · lines 17, 261
- `src/script/sigcache.cpp` · BIP340 Schnorr over secp256k1 · consensus · lines 56, 114
- `src/script/sigcache.cpp` · ECDSA over secp256k1 · consensus · lines 101, 107
- `src/libmw/include/mw/crypto/Bulletproofs.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 11
- `src/libmw/include/mw/crypto/MuSig.h` · MuSig2 multisignatures (secp256k1) · consensus · lines 8
- `src/libmw/include/mw/models/tx/TxBody.h` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 14
- `src/libmw/src/crypto/Schnorr.cpp` · BIP340 Schnorr over secp256k1 · consensus · lines 21
- `src/libmw/src/crypto/Schnorr.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 59
- `src/libmw/src/models/tx/TxBody.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 166
- `src/libmw/src/node/CoinsViewCache.cpp` · Pedersen commitments and Bulletproofs (confidential amounts) · consensus · lines 185
- `src/pubkey.h` · ECDSA over secp256k1 · consensus · lines 201
- `src/script/sigcache.h` · ECDSA over secp256k1 · consensus · lines 52

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Spend authorisation in a UTXO / script model** (found in: Key generation, signing, PSBT/MuSig2 and BIP32 derivation, MimbleWimble Extension Blocks (MWEB), Script signature verification (ECDSA, Taproot))
  - [Bitcoin Cash: Hash-based vaults in script today, PQ signature opcodes proposed](../../docs/playbook.md#bch-quantumroot) (live on mainnet)
  - [Pearl: An XMSS signature opcode inside P2MR script trees from genesis](../../docs/playbook.md#pearl-xmss-opcode) (live on mainnet)
- **Shielded and confidential transactions** (found in: MimbleWimble Extension Blocks (MWEB))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
