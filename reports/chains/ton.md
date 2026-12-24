# Post-quantum crypto inventory: TON

- **Revision:** `0488cdb7cd63d23a7b06df1d0ff009195c5f335d`
- **Profile:** ton
- **Source files scanned:** 1453
- **Findings:** 147 total, 121 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 7 | 111 | 600 |
| ⚪ Non-security | 1 | 5 | 4 |

## PQ readiness: 40/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Wallet contracts and message signatures (Ed25519)** | consensus | Ed25519 signatures | 37 | Wallets are smart contracts that store the owner's Ed25519 public key in their state and check external messages against it, so keys are exposed from deployment. Whether a key can be rotated depends on the wallet contract version. | Wallet contracts that verify a PQ signature, enabled by a TVM instruction for it, then users move to them (or rotate keys where the wallet supports extensions). |
| **TVM crypto instructions (Ed25519, secp256k1 ecrecover, BLS12-381, Ristretto)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures, Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 6 | Contracts using classical signature checks, BLS or Ristretto operations inherit their exposure. | PQ signature verification instructions, then contract migrations. |
| **Validator consensus and block signatures (Ed25519)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures | 24 | Validators sign blocks and consensus messages with Ed25519 keys, and lite clients trust those signatures. Forged signatures could finalise invalid blocks or mislead light clients. | PQ validator keys and signature aggregation; requires a coordinated network upgrade. |
| **ADNL, overlays, DHT and QUIC (Ed25519 identities, X25519 channels)** | p2p-transport | Ed25519 signatures | 30 | Node addresses are hashes of Ed25519 keys and channels use Curve25519 key agreement; recorded traffic is exposed to harvest-now-decrypt-later and identities could be forged. | Hybrid ML-KEM channels and PQ node identities. |
| **Curve implementations** | core-crypto | ECDSA over secp256k1, Ed25519 signatures, X25519 / Curve25519 (key exchange, curve operations), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 3 | Implementations behind the components above. | PQ implementations behind the same interfaces. |

## What users can do now

- Prefer wallet versions that support key rotation or extensions, so control can move to a PQ signer later.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Ed25519 signatures | 🔴 Shor-broken | signature | 100 | 426 | ML-DSA, SLH-DSA, FN-DSA |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 9 | 110 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 1 | 36 | lattice-based or hash-based confidential-transfer schemes (research) |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 1 | 16 | X25519MLKEM768 hybrid, ML-KEM |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 3 | 6 | PQ HD derivation (research) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 1 | 4 | ML-DSA, SLH-DSA, FN-DSA |
| RSA | 🔴 Shor-broken | signature | 1 | 2 | ML-DSA, ML-KEM |
| SipHash | ⚪ Non-security | dos-protection | 5 | 4 | — |

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 375 |
| p2p-transport | 139 |
| test | 120 |
| core-crypto | 54 |
| other | 32 |

## Call sites to migrate (top 40 of 114, by layer priority)

- `crypto/vm/bls.cpp` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 30, 34, 47, 49, 64, 69, 71, 81, 82, 95, 96, 98 …
- `crypto/vm/tonops.cpp` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 1113, 1114, 1116, 1121, 1122, 1124, 1129, 1130, 1132, 1137, 1138, 1140 …
- `crypto/vm/tonops.cpp` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 912, 913, 914, 915, 916, 917, 919, 933, 940, 946, 959, 967 …
- `tonlib/tonlib/TonlibClient.cpp` · Ed25519 signatures · consensus · lines 72, 675, 720, 2643, 2780, 3233, 3237, 3707, 3719, 3749, 3761, 3900 …
- `validator-engine/validator-engine.cpp` · Ed25519 signatures · consensus · lines 36, 870, 874, 957, 1081, 1205, 1513, 1832, 1841, 1926, 1937, 1964 …
- `crypto/fift/words.cpp` · Ed25519 signatures · consensus · lines 48, 1438, 1453, 1455, 1467, 1469, 1482, 1486, 1488, 1500, 1503, 1505 …
- `tonlib/tonlib/keys/SimpleEncryption.cpp` · Ed25519 signatures · consensus · lines 110, 112, 127, 128, 130, 142, 144, 149, 150, 151, 209, 215
- `crypto/smc-envelope/TestWallet.h` · Ed25519 signatures · consensus · lines 27, 34, 39, 40, 41, 46, 47, 52, 61, 65
- `crypto/smc-envelope/Wallet.h` · Ed25519 signatures · consensus · lines 27, 34, 39, 40, 41, 46, 47, 52, 61, 65
- `crypto/smc-envelope/ManualDns.h` · Ed25519 signatures · consensus · lines 30, 184, 216, 225, 227, 244, 245, 252, 255
- `crypto/smc-envelope/TestWallet.cpp` · Ed25519 signatures · consensus · lines 26, 32, 42, 79, 83, 102, 106, 113, 115
- `crypto/smc-envelope/Wallet.cpp` · Ed25519 signatures · consensus · lines 30, 36, 48, 86, 90, 106, 110, 117, 119
- `crypto/smc-envelope/HighloadWalletV2.cpp` · Ed25519 signatures · consensus · lines 31, 52, 110, 111, 117, 119
- `crypto/smc-envelope/ManualDns.cpp` · Ed25519 signatures · consensus · lines 245, 258, 447, 459, 470, 565
- `crypto/smc-envelope/HighloadWallet.cpp` · Ed25519 signatures · consensus · lines 31, 81, 82, 88, 90
- `crypto/smc-envelope/WalletV3.cpp` · Ed25519 signatures · consensus · lines 30, 76, 77, 83, 85
- `crypto/smc-envelope/WalletV3.h` · Ed25519 signatures · consensus · lines 27, 43, 49, 115, 148
- `tonlib/tonlib/keys/SimpleEncryption.h` · Ed25519 signatures · consensus · lines 21, 46, 53, 55, 56
- `validator/validator-registry-watcher.cpp` · Ed25519 signatures · consensus · lines 64, 79, 173, 839, 981
- `crypto/block/check-proof.cpp` · Ed25519 signatures · consensus · lines 29, 576, 580, 582
- `crypto/smc-envelope/HighloadWalletV2.h` · Ed25519 signatures · consensus · lines 27, 41, 45, 50
- `crypto/smc-envelope/WalletInterface.h` · Ed25519 signatures · consensus · lines 28, 66, 72, 74
- `crypto/vm/tonops.cpp` · Ed25519 signatures · consensus · lines 37, 773, 776, 794
- `crypto/block/block.cpp` · Ed25519 signatures · consensus · lines 42, 51, 67
- `crypto/block/signature-set.cpp` · Ed25519 signatures · consensus · lines 122, 153, 381
- `crypto/smc-envelope/GenericAccount.cpp` · Ed25519 signatures · consensus · lines 166, 171, 177
- `crypto/smc-envelope/HighloadWallet.h` · Ed25519 signatures · consensus · lines 27, 42, 48
- `crypto/smc-envelope/MultisigWallet.h` · Ed25519 signatures · consensus · lines 24, 42, 45
- `tonlib/tonlib/KeyStorage.cpp` · Ed25519 signatures · consensus · lines 77, 170, 192
- `tonlib/tonlib/keys/Mnemonic.cpp` · Ed25519 signatures · consensus · lines 22, 61, 62
- `validator/consensus/simplex/certificate.cpp` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 72, 83, 92
- `crypto/block/mc-config.h` · Ed25519 signatures · consensus · lines 40, 51
- `crypto/smc-envelope/GenericAccount.h` · Ed25519 signatures · consensus · lines 23, 43
- `crypto/smc-envelope/MultisigWallet.cpp` · Ed25519 signatures · consensus · lines 35, 65
- `crypto/smc-envelope/WalletInterface.cpp` · Ed25519 signatures · consensus · lines 34, 46
- `crypto/smc-envelope/WalletV4.h` · Ed25519 signatures · consensus · lines 25, 41
- `tonlib/tonlib/keys/DecryptedKey.cpp` · Ed25519 signatures · consensus · lines 30, 34
- `tonlib/tonlib/keys/DecryptedKey.h` · Ed25519 signatures · consensus · lines 52, 56
- `tonlib/tonlib/keys/EncryptedKey.h` · Ed25519 signatures · consensus · lines 23, 31
- `tonlib/tonlib/keys/Mnemonic.h` · Ed25519 signatures · consensus · lines 21, 46

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: TVM crypto instructions (Ed25519, secp256k1 ecrecover, BLS12-381, Ristretto), Wallet contracts and message signatures (Ed25519))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Validator consensus and block signatures (Ed25519))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: TVM crypto instructions (Ed25519, secp256k1 ecrecover, BLS12-381, Ristretto), Validator consensus and block signatures (Ed25519))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Shielded and confidential transactions** (found in: TVM crypto instructions (Ed25519, secp256k1 ecrecover, BLS12-381, Ristretto))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
