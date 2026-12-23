# Post-quantum crypto inventory: Provenance Blockchain (provenance, Provenance's Cosmos SDK fork, CometBFT)

- **Revisions:** cometbft `94d77f9f51a72e2b7d832798859f6222f08028f8`, cosmos-sdk `9668a2b74846e06a82135de30ed3994dab002e0d`, provenance `bace73a35eb91c36b7cb46a30d3bda6fb1eb8cfa`
- **Profile:** provenance
- **Source files scanned:** 4003
- **Findings:** 301 total, 146 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 8 | 73 | 461 |
| 🟡 Grover-weakened | 1 | 2 | 2 |
| 🟢 Quantum-safe | 2 | 40 | 71 |
| 🔵 Post-quantum | 1 | 7 | 71 |

## PQ readiness: 63/100 (grade B)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| post-quantum primitives present in production code | +10 |
| mitigation: Addresses are hashes of the public key until the account first signs | +5 |
| migration plan: proposal | +8 |

Migration plan reference: https://www.globenewswire.com/news-release/2026/12/09/3418779/0/en/figure-provenance-blockchain-publish-post-quantum-migration-plan.html

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Account signatures and ante handler (secp256k1)** | consensus | Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 14 | Accounts sign with secp256k1; an account's public key is on-chain after its first transaction. The SDK fork v1.32.1 runs has no post-quantum account key type. | Figure and the Provenance Blockchain Foundation plan to upgrade to Cosmos SDK v0.55 (ML-DSA accounts), make ML-DSA the default for new accounts and offer existing accounts a migration path, from Q2 2027 (targets, set through governance). |
| **CometBFT consensus votes (Ed25519)** | consensus | Ed25519 signatures | 13 | Validators sign prevotes and precommits with Ed25519 consensus keys. Consensus becomes post-quantum only once validators holding two thirds of voting power have rotated to ML-DSA keys. | Phase one of the plan enables ML-DSA as a validator key type after the SDK v0.55 / CometBFT v0.40 upgrade (target Q1 2027); validators rotate in phase two (target Q2 2027). v1.32.1 runs CometBFT v0.38.26, which can only verify ML-DSA-65 from other chains over IBC. |
| **Light clients and IBC trust** | consensus | — | 0 | IBC light clients trust validator signatures. CometBFT v0.38.26 can verify ML-DSA-65 signatures from counterparty chains that have rotated; counterparties verifying Provenance still see Ed25519. | Light-client and IBC updates after validators rotate. |
| **P2P (SecretConnection: X25519 + Ed25519 node keys)** | p2p-transport | Ed25519 signatures, X25519 / Curve25519 (key exchange, curve operations) | 4 | Peer sessions use X25519 key agreement authenticated by Ed25519 node keys; exposed to harvest-now-decrypt-later. | Hybrid key agreement and PQ node keys. |
| **Key types and curve libraries** | core-crypto | BLS signatures (BLS12-381 / BN254 pairings), ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Sr25519 (Schnorrkel, Schnorr over Ristretto25519), X25519 / Curve25519 (key exchange, curve operations), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 45 | Implementations behind the components above. | ML-DSA is added alongside the classical types in CometBFT v0.40 and SDK v0.55, not in the versions Provenance runs (v0.38.26 only verifies ML-DSA-65 from other chains). |
| **Markers, metadata and registered assets (secp256k1 administrators)** | consensus | BLS signatures (BLS12-381 / BN254 pairings) | 6 | Tokenised loans and securities are markers whose issuers and administrators act through ordinary secp256k1 accounts; a forged administrator key could mint, transfer or freeze. Ownership of a registered asset is also recorded off-chain, which the plan names as a recovery backstop. | Administrator accounts follow the account migration; the plan relies on the registered-asset model to restore ownership if a key is lost or forged. |
| **CosmWasm contracts and IBC hooks** | consensus | — | 0 | Contracts act on behalf of secp256k1 accounts and trust IBC packets signed by counterparties' validators. | Follows the account and IBC migration. |

## What users can do now

- Keep holdings in an account that has never sent a transaction until ML-DSA accounts are enabled, then move to one.
- Delegators can prefer validators that have rotated to ML-DSA consensus keys.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Ed25519 signatures | 🔴 Shor-broken | signature | 43 | 202 | ML-DSA, SLH-DSA, FN-DSA |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 10 | 73 | ML-DSA, ML-KEM |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 13 | 69 | ML-DSA, SLH-DSA, FN-DSA |
| Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 🔴 Shor-broken | signature | 8 | 42 | ML-DSA, SLH-DSA, FN-DSA |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 8 | 39 | PQ HD derivation (research) |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 3 | 21 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 5 | 8 | X25519MLKEM768 hybrid, ML-KEM |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 5 | 7 | ML-KEM (hybrid with ECDH) |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 2 | 2 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 39 | 54 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 3 | 17 | — |
| ML-DSA (Dilithium) | 🔵 Post-quantum | signature | 7 | 71 | — |

**Notes**

- *ML-DSA (Dilithium):* Structured lattice; see ML-KEM note. Pair with SLH-DSA as a conservative fallback.
- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 614 |
| core-crypto | 239 |
| rpc-api | 109 |
| consensus | 82 |
| bench | 20 |
| other | 19 |
| p2p-transport | 12 |

## Call sites to migrate (top 40 of 85, by layer priority)

- `provenance/x/metadata/types/p8e/p8e.pb.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 957, 961, 962, 963, 964, 967, 970, 982, 985, 988, 994, 1569 …
- `cosmos-sdk/crypto/codec/amino.go` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 4, 17, 18, 27, 28
- `cosmos-sdk/crypto/codec/amino.go` · Ed25519 signatures · consensus · lines 7, 19, 20, 29, 30
- `cosmos-sdk/crypto/codec/cmt.go` · Ed25519 signatures · consensus · lines 10, 20, 21, 35, 38
- `provenance/app/upgrades_cons_key_rotation.go` · Ed25519 signatures · consensus · lines 19, 157, 158, 160, 398
- `provenance/app/test_helpers.go` · Ed25519 signatures · consensus · lines 31, 370, 516, 519
- `cometbft/privval/socket_listeners.go` · Ed25519 signatures · consensus · lines 7, 47, 55
- `cometbft/types/params.go` · Ed25519 signatures · consensus · lines 8, 25, 31
- `cometbft/types/priv_validator.go` · Ed25519 signatures · consensus · lines 9, 57, 157
- `cosmos-sdk/crypto/codec/proto.go` · Ed25519 signatures · consensus · lines 5, 16, 23
- `cosmos-sdk/x/auth/ante/sigverify.go` · Ed25519 signatures · consensus · lines 17, 581, 582
- `cosmos-sdk/x/auth/ante/sigverify.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 20, 589, 590
- `cometbft/privval/file.go` · Ed25519 signatures · consensus · lines 13, 181
- `cometbft/privval/utils.go` · Ed25519 signatures · consensus · lines 8, 42
- `cometbft/types/signable.go` · Ed25519 signatures · consensus · lines 4, 13
- `cosmos-sdk/crypto/codec/proto.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 8, 24
- `cosmos-sdk/types/simulation/account.go` · Ed25519 signatures · consensus · lines 7, 57
- `cosmos-sdk/x/genutil/client/cli/init.go` · Ed25519 signatures · consensus · lines 22, 195
- `provenance/x/metadata/types/tx.pb.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 2180, 11769
- `cosmos-sdk/crypto/hd/algo.go` · Ed25519 signatures · consensus · lines 20
- `cosmos-sdk/crypto/hd/algo.go` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 22
- `cosmos-sdk/x/auth/autocli.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 9
- `cosmos-sdk/x/genutil/utils.go` · Ed25519 signatures · consensus · lines 11
- `cosmos-sdk/x/slashing/autocli.go` · Ed25519 signatures · consensus · lines 27
- `cosmos-sdk/x/staking/autocli.go` · Ed25519 signatures · consensus · lines 7
- `cosmos-sdk/x/staking/client/cli/tx.go` · Ed25519 signatures · consensus · lines 72
- `cometbft/p2p/conn/secret_connection.go` · X25519 / Curve25519 (key exchange, curve operations) · p2p-transport · lines 17, 19, 369
- `cometbft/p2p/conn/secret_connection.go` · Ed25519 signatures · p2p-transport · lines 24, 175, 176
- `cometbft/p2p/key.go` · Ed25519 signatures · p2p-transport · lines 10, 59
- `cometbft/p2p/mock/peer.go` · Ed25519 signatures · p2p-transport · lines 6, 30
- `cometbft/p2p/test_util.go` · Ed25519 signatures · p2p-transport · lines 9, 185
- `cosmos-sdk/api/cosmos/crypto/secp256r1/keys.pulsar.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · rpc-api · lines 2, 22, 23, 36, 113, 117, 119, 131, 135, 137, 149, 154 …
- `cosmos-sdk/api/cosmos/crypto/ed25519/keys.pulsar.go` · Ed25519 signatures · rpc-api · lines 2, 114, 118, 120, 132, 136, 138, 150, 155, 157, 173, 177 …
- `cosmos-sdk/api/tendermint/crypto/keys.pulsar.go` · Ed25519 signatures · rpc-api · lines 25, 97, 125, 157, 177, 181, 213, 215, 239, 240, 256, 279 …
- `cosmos-sdk/crypto/keys/secp256k1/internal/secp256k1/libsecp256k1/src/secp256k1.c` · ECDSA over secp256k1 · core-crypto · lines 186, 200, 210, 218, 226, 240, 247, 255, 259, 266, 272, 279 …
- `cometbft/crypto/sr25519/privkey.go` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · core-crypto · lines 1, 8, 16, 23, 28, 29, 43, 50, 55, 64, 69, 107 …
- `cometbft/crypto/ed25519/ed25519.go` · Ed25519 signatures · core-crypto · lines 1, 10, 11, 27, 28, 48, 80, 99, 130, 145, 174, 201 …
- `cosmos-sdk/crypto/keys/secp256k1/internal/secp256k1/libsecp256k1/src/modules/recovery/main_impl.h` · ECDSA over secp256k1 · core-crypto · lines 10, 12, 27, 38, 53, 60, 68, 74, 82, 83, 123, 163 …
- `cometbft/proto/tendermint/crypto/keys.pb.go` · Ed25519 signatures · core-crypto · lines 79, 101, 244, 358, 450, 451, 452, 453, 520, 521, 588
- `cosmos-sdk/crypto/keys/secp256k1/internal/secp256k1/libsecp256k1/src/java/org_bitcoin_NativeSecp256k1.c` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · core-crypto · lines 61, 123, 138, 144, 253, 256, 260, 297, 300, 304, 349

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Account signatures and ante handler (secp256k1))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: CometBFT consensus votes (Ed25519))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: Markers, metadata and registered assets (secp256k1 administrators))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
