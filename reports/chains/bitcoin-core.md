# Post-quantum crypto inventory: Bitcoin Core

- **Revision:** `f53ba7ee780a5d49b8bdaf0339c8a8c40fd2f55b`
- **Profile:** bitcoin-core
- **Source files scanned:** 2066
- **Findings:** 401 total, 216 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 8 | 71 | 937 |
| 🟠 Needs review | 1 | 8 | 43 |
| 🟡 Grover-weakened | 2 | 16 | 39 |
| 🟢 Quantum-safe | 5 | 49 | 237 |
| ⚪ Non-security | 1 | 18 | 54 |

## PQ readiness: 53/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: P2PKH/P2WPKH/P2SH outputs hide the public key behind a hash until first spend | +5 |
| migration plan: proposal | +8 |

Migration plan reference: https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Script signature verification (OP_CHECKSIG, Taproot)** | consensus | BIP340 Schnorr over secp256k1, ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 6 | Defines who may spend coins. A Shor-capable attacker who sees a public key can forge spends. Exposure depends on output type: P2PK and Taproot reveal the key on-chain at creation; P2PKH/P2WPKH reveal it at first spend, so address reuse leaves remaining coins exposed. | BIP-360 (Pay-to-Merkle-Root, draft) proposes a Taproot-like output with no key path, protecting coins against long-exposure attacks; real post-quantum signatures are left to a later proposal. BIP-361 (draft) proposes a migration window and a sunset of legacy signatures. Both need soft forks, and users must move their coins. |
| **Key generation, signing, PSBT/MuSig2 and BIP32 derivation** | wallet | BIP340 Schnorr over secp256k1, ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, MuSig2 multisignatures (secp256k1), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 31 | Wallet keys and HD derivation are secp256k1-based. xpubs shared with watch-only services expose every derived public key. | New PQ key types and descriptors; HD derivation for PQ schemes is still research. Wallet must support dual (classical + PQ) keys during migration. |
| **Wallet file encryption** | wallet | — | 3 | AES-256-CBC with a SHA-512 based KDF. Not affected by Shor. | No change required. |
| **BIP324 v2 P2P transport encryption** | p2p-transport | ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 9 | ElligatorSwift ECDH key agreement. A future quantum adversary that records traffic today can decrypt it later (harvest-now-decrypt-later), revealing which node relayed which transaction first. Privacy, not funds. | Hybrid ECDH + ML-KEM handshake, as TLS did with X25519MLKEM768. |
| **BIP352 silent payments** | wallet | BIP340 Schnorr over secp256k1, BIP352 silent payments (ECDH-based addresses), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 2 | ECDH-derived one-time addresses; a quantum attacker can link and spend them. | Needs a PQ stealth-address construction; open research. |
| **MuHash UTXO set commitments** | node-integrity | MuHash3072 (multiplicative set hash) | 6 | Discrete-log based set hash used to verify UTXO snapshots. Breaking it enables forged snapshots, not theft; nodes doing full validation are unaffected. | Replace with a hash-based set commitment. |
| **Vendored libsecp256k1** | vendored-crypto-library | BIP340 Schnorr over secp256k1, BIP352 silent payments (ECDH-based addresses), ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, MuSig2 multisignatures (secp256k1), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 29 | Implementation of every secp256k1 operation above. | PQ schemes would come from a separate, audited library. |

## What users can do now

- Do not reuse addresses; spend from an address once, change goes to a fresh one.
- Prefer coins on P2WPKH/P2PKH outputs that have never been spent from.
- Track the PQ output-type proposal and migrate once activated.
- Treat xpubs as sensitive; avoid sharing them with third-party services.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 43 | 295 | PQ HD derivation (research) |
| MuSig2 multisignatures (secp256k1) | 🔴 Shor-broken | signature | 17 | 205 | threshold/multi-sig PQ schemes (research), SLH-DSA k-of-n |
| BIP340 Schnorr over secp256k1 | 🔴 Shor-broken | signature | 21 | 139 | ML-DSA, SLH-DSA, FN-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 18 | 107 | ML-DSA, SLH-DSA, FN-DSA |
| BIP352 silent payments (ECDH-based addresses) | 🔴 Shor-broken | key-exchange | 4 | 107 | PQ stealth-address constructions (research) |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 13 | 84 | ML-KEM (hybrid with ECDH) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 1 | 0 | ML-DSA, SLH-DSA, FN-DSA |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 1 | 0 | ML-DSA, ML-KEM |
| MuHash3072 (multiplicative set hash) | 🟠 Needs review | utxo-set-hash | 8 | 43 | hash-based incremental set commitments |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 14 | 30 | — |
| SHA-1 | 🟡 Grover-weakened | hashing | 3 | 9 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 27 | 71 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 11 | 64 | — |
| SHA-512 / HMAC-SHA512 | 🟢 Quantum-safe | hashing | 10 | 52 | — |
| AES | 🟢 Quantum-safe | encryption | 4 | 38 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 3 | 12 | — |
| SipHash | ⚪ Non-security | dos-protection | 18 | 54 | — |

**Notes**

- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.
- *MuHash3072 (multiplicative set hash):* Collision resistance rests on discrete log in a 3072-bit group, which Shor breaks. Used for UTXO-set commitments (assumeutxo / coinstatsindex), not for spending authority, so impact is integrity of snapshots rather than theft.
- *AES:* AES-256 keeps ~128-bit security under Grover; AES-128 drops to ~64-bit.
- *SHA-1:* Classically broken for collisions; only acceptable in legacy, non-security paths.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 778 |
| vendored-crypto-library | 430 |
| wallet | 400 |
| consensus | 92 |
| example | 83 |
| bench | 69 |
| p2p-transport | 14 |
| rpc-api | 1 |
| other | 0 |

## Call sites to migrate (top 40 of 116, by layer priority)

- `src/pubkey.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 233, 240, 260, 262, 268, 271, 275, 276, 288, 315, 324, 331 …
- `src/pubkey.h` · BIP340 Schnorr over secp256k1 · consensus · lines 235, 244, 247, 249, 250, 262, 265, 271, 285, 288, 309, 310 …
- `src/pubkey.cpp` · ECDSA over secp256k1 · consensus · lines 12, 53, 176, 182, 283, 296, 297, 300, 306, 307, 310, 398
- `src/pubkey.cpp` · BIP340 Schnorr over secp256k1 · consensus · lines 195, 197, 200, 214, 223, 230, 236, 241, 246, 257, 265, 273
- `src/script/interpreter.cpp` · ECDSA over secp256k1 · consensus · lines 349, 1173, 1694, 1706, 1724
- `src/script/interpreter.cpp` · BIP340 Schnorr over secp256k1 · consensus · lines 1700, 1702, 1742, 1922, 1924
- `src/script/interpreter.h` · ECDSA over secp256k1 · consensus · lines 278, 325, 331, 348, 350
- `src/pubkey.h` · ECDH over secp256k1 (incl. ElligatorSwift / BIP324) · consensus · lines 317, 325, 328, 339
- `src/pubkey.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 345, 353, 362, 392
- `src/pubkey.cpp` · ECDH over secp256k1 (incl. ElligatorSwift / BIP324) · consensus · lines 365, 371, 374
- `src/script/sigcache.h` · BIP340 Schnorr over secp256k1 · consensus · lines 24, 57, 74
- `src/script/interpreter.h` · BIP340 Schnorr over secp256k1 · consensus · lines 27, 326
- `src/script/sigcache.cpp` · BIP340 Schnorr over secp256k1 · consensus · lines 45, 76
- `src/script/sigcache.cpp` · ECDSA over secp256k1 · consensus · lines 63, 69
- `src/pubkey.h` · ECDSA over secp256k1 · consensus · lines 226
- `src/script/sigcache.h` · ECDSA over secp256k1 · consensus · lines 73
- `src/musig.cpp` · MuSig2 multisignatures (secp256k1) · wallet · lines 16, 36, 42, 46, 57, 68, 70, 71, 85, 89, 92, 95 …
- `src/script/descriptor.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 274, 343, 364, 370, 383, 402, 415, 416, 417, 428, 429, 482 …
- `src/key.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 80, 101, 125, 151, 160, 163, 184, 189, 191, 231, 265, 269 …
- `src/common/bip352.cpp` · BIP352 silent payments (ECDH-based addresses) · wallet · lines 39, 40, 47, 108, 109, 110, 116, 117, 128, 134, 140, 235 …
- `src/musig.h` · MuSig2 multisignatures (secp256k1) · wallet · lines 15, 16, 17, 24, 25, 41, 44, 47, 48, 49, 50, 53 …
- `src/script/sign.cpp` · BIP340 Schnorr over secp256k1 · wallet · lines 108, 118, 288, 306, 319, 334, 341, 381, 516, 527, 529, 536 …
- `src/script/signingprovider.h` · BIP340 Schnorr over secp256k1 · wallet · lines 45, 120, 121, 138, 164, 177, 178, 185, 193, 201, 225, 226 …
- `src/script/descriptor.cpp` · BIP340 Schnorr over secp256k1 · wallet · lines 298, 1162, 1341, 1483, 1574, 1587, 1657, 1734, 2193, 2271, 2746, 2757 …
- `src/key.cpp` · ECDSA over secp256k1 · wallet · lines 16, 201, 210, 219, 224, 227, 233, 251, 256, 259, 267
- `src/wallet/rpc/wallet.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 702, 703, 712, 795, 813, 870, 875, 992, 1001, 1036, 1041
- `src/common/bip352.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 241, 254, 336, 338, 395, 422, 428, 438, 484, 512
- `src/wallet/wallet.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 3376, 3390, 3410, 3616, 3641, 3679, 3719, 3721, 3743, 3746
- `src/script/descriptor.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 28, 46, 52, 59, 66, 72, 78, 148, 288
- `src/script/signingprovider.h` · MuSig2 multisignatures (secp256k1) · wallet · lines 30, 181, 182, 229, 230, 241, 242, 253, 254
- `src/common/bip352.cpp` · BIP340 Schnorr over secp256k1 · wallet · lines 170, 232, 253, 280, 299, 397, 467, 482
- `src/common/bip352.h` · BIP352 silent payments (ECDH-based addresses) · wallet · lines 30, 31, 44, 47, 56, 107, 115, 157
- `src/key_io.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 252, 254, 265, 273, 275, 289, 291, 308
- `src/musig.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 26, 53, 74, 76, 141, 168, 193, 281
- `src/psbt.h` · BIP340 Schnorr over secp256k1 · wallet · lines 308, 310, 311, 798, 834, 948, 950, 1179
- `src/script/signingprovider.cpp` · BIP340 Schnorr over secp256k1 · wallet · lines 53, 57, 102, 111, 332, 340, 452, 492
- `src/key.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 238, 245, 254, 255, 278, 279, 287
- `src/script/descriptor.cpp` · MuSig2 multisignatures (secp256k1) · wallet · lines 575, 591, 628, 662, 769, 2100, 2129
- `src/key.cpp` · BIP340 Schnorr over secp256k1 · wallet · lines 274, 277, 415, 421, 426, 431
- `src/key.cpp` · ECDH over secp256k1 (incl. ElligatorSwift / BIP324) · wallet · lines 313, 317, 319, 329, 336, 342

## Value behind already-revealed keys

Roughly a third of all bitcoin sits in outputs whose public key is already on-chain, mostly because addresses were reused; coins in fresh hashed addresses are only exposed while a spend is in flight.

Published estimates (PQ Council does not measure this; scopes differ, so the numbers do too):

| Estimate | What is counted | Data | Source |
|---|---|---|---|
| 6.04M BTC (30.2% of issued supply): 1.92M structural, 4.12M operational | Coins whose spending key is already visible at rest. Structural: output types that reveal the key by design (early pay-to-public-key, bare multisig, Taproot). Operational: keys revealed by address reuse, partial spends or custody practice. | not stated (published May 2026) | [Glassnode: Measuring Bitcoin's quantum-exposed supply](https://research.glassnode.com/measuring-bitcoins-quantum-exposed-supply/) |
| about 6.9M BTC (about one third of supply) | Project Eleven's Bitcoin Risq List: reused addresses (~4.99M BTC), pay-to-public-key outputs (~1.72M) and Taproot outputs (~0.2M). | 2026 (live list; snapshot date not stated in the report) | [Project Eleven: The Quantum Threat to Blockchains, 2026 report](https://blog.projecteleven.com/posts/the-quantum-threat-to-blockchains---2026-report) |
| about 6.0M BTC (about 30% of supply), of which about 2.3M cannot be moved by owners | Exposed at rest, split into coins whose owners could migrate and coins presumed lost or dormant (early pay-to-public-key outputs). | not stated | [Quantum Horizon: an evaluation of quantum computing as a threat to Bitcoin and Ethereum (arXiv 2606.14484)](https://arxiv.org/abs/2606.14484) |
| about 1.6M BTC in pay-to-public-key outputs; about 10,200 BTC in outputs large enough to move the market | Only legacy pay-to-public-key outputs; reused hashed addresses are left out on the grounds that owners can move them. | February 2026 | [CoinShares research on Bitcoin quantum exposure (reported by The Block)](https://www.theblock.co/post/388969/coinshares-says-only-10200-btc-face-real-quantum-risk) |
| about 6.51M BTC (32.7% of supply) | Pay-to-public-key, bare multisig, Taproot and reused addresses. | 2025 | [Chaincode Labs: Bitcoin and quantum computing (Milton, Schickelmann)](https://chaincode.com/bitcoin-post-quantum.pdf) |

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Spend authorisation in a UTXO / script model** (found in: BIP352 silent payments, Key generation, signing, PSBT/MuSig2 and BIP32 derivation, Script signature verification (OP_CHECKSIG, Taproot))
  - [Bitcoin Cash: Hash-based vaults in script today, PQ signature opcodes proposed](../../docs/playbook.md#bch-quantumroot) (live on mainnet)
  - [Pearl: An XMSS signature opcode inside P2MR script trees from genesis](../../docs/playbook.md#pearl-xmss-opcode) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
