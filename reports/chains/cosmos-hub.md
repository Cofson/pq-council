# Post-quantum crypto inventory: Cosmos Hub (gaia, Cosmos SDK, CometBFT)

- **Revisions:** cometbft `94d77f9f51a72e2b7d832798859f6222f08028f8`, cosmos-sdk `102db7cd8c9ade54b770e0f2eea1ca597fa97ed3`, gaia `05af2f38784b7d57e23462ca5d704d38ffc829fd`
- **Profile:** cosmos-hub
- **Source files scanned:** 3387
- **Findings:** 295 total, 138 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 9 | 71 | 438 |
| 🟡 Grover-weakened | 1 | 2 | 2 |
| 🟢 Quantum-safe | 2 | 32 | 61 |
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

Migration plan reference: https://docs.cosmos.network/sdk/latest/keys/post-quantum-keys

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Account signatures and ante handler (secp256k1)** | consensus | Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Sr25519 (Schnorrkel, Schnorr over Ristretto25519), Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 14 | Accounts sign with secp256k1; addresses are hashes of the public key, which is stored on-chain after the first transaction. The SDK version the Hub runs has no post-quantum account key type. | Ledger Security 2026.1 (Cosmos SDK v0.55, CometBFT v0.40) adds ML-DSA keys for accounts and consensus; each chain must upgrade, enable the key type and have users and validators rotate. The Hub still runs SDK v0.53 and has no upgrade proposal for v0.55 yet. |
| **CometBFT consensus votes (Ed25519)** | consensus | Ed25519 signatures | 13 | Validators sign prevotes and precommits with Ed25519 consensus keys. Consensus becomes post-quantum only once validators holding two thirds of voting power have rotated to ML-DSA keys. | In-place consensus key rotation to ML-DSA (CometBFT v0.40 / SDK v0.55). |
| **Light clients and IBC trust** | consensus | — | 0 | IBC light clients trust validator signatures. The Hub's CometBFT (v0.38.26) can verify ML-DSA-65 signatures from counterparty chains that have rotated; counterparties verifying the Hub still see Ed25519. | Light-client and IBC updates after validators rotate. |
| **P2P (SecretConnection: X25519 + Ed25519 node keys)** | p2p-transport | Ed25519 signatures, X25519 / Curve25519 (key exchange, curve operations) | 4 | Peer sessions use X25519 key agreement authenticated by Ed25519 node keys; exposed to harvest-now-decrypt-later. | Hybrid key agreement and PQ node keys. |
| **Key types and curve libraries** | core-crypto | BLS signatures (BLS12-381 / BN254 pairings), ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Sr25519 (Schnorrkel, Schnorr over Ristretto25519), X25519 / Curve25519 (key exchange, curve operations), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 45 | Implementations behind the components above. | ML-DSA is added alongside the classical types in CometBFT v0.40 and SDK v0.55, not in the versions the Hub runs. |

## What users can do now

- Once the Hub enables ML-DSA accounts, move funds to an ML-DSA account.
- Delegators can prefer validators that have rotated to ML-DSA consensus keys.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Ed25519 signatures | 🔴 Shor-broken | signature | 43 | 198 | ML-DSA, SLH-DSA, FN-DSA |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 10 | 73 | ML-DSA, ML-KEM |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 13 | 69 | ML-DSA, SLH-DSA, FN-DSA |
| Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 🔴 Shor-broken | signature | 9 | 43 | ML-DSA, SLH-DSA, FN-DSA |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 8 | 39 | PQ HD derivation (research) |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 5 | 8 | X25519MLKEM768 hybrid, ML-KEM |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 5 | 7 | ML-KEM (hybrid with ECDH) |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 1 | 1 | lattice-based or hash-based confidential-transfer schemes (research) |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 1 | 0 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 2 | 2 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 31 | 44 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 3 | 17 | — |
| ML-DSA (Dilithium) | 🔵 Post-quantum | signature | 7 | 71 | — |

**Notes**

- *ML-DSA (Dilithium):* Structured lattice; see ML-KEM note. Pair with SLH-DSA as a conservative fallback.
- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 610 |
| core-crypto | 239 |
| rpc-api | 109 |
| consensus | 59 |
| bench | 20 |
| other | 19 |
| p2p-transport | 12 |

## Call sites to migrate (top 40 of 85, by layer priority)

- `cosmos-sdk/crypto/codec/amino.go` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 4, 17, 18, 27, 28
- `cosmos-sdk/crypto/codec/amino.go` · Ed25519 signatures · consensus · lines 7, 19, 20, 29, 30
- `cosmos-sdk/crypto/codec/cmt.go` · Ed25519 signatures · consensus · lines 10, 20, 21, 35, 38
- `cometbft/privval/socket_listeners.go` · Ed25519 signatures · consensus · lines 7, 47, 55
- `cometbft/types/params.go` · Ed25519 signatures · consensus · lines 8, 25, 31
- `cometbft/types/priv_validator.go` · Ed25519 signatures · consensus · lines 9, 57, 157
- `cosmos-sdk/crypto/codec/proto.go` · Ed25519 signatures · consensus · lines 5, 16, 23
- `cosmos-sdk/x/auth/ante/sigverify.go` · Ed25519 signatures · consensus · lines 17, 581, 582
- `cosmos-sdk/x/auth/ante/sigverify.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 20, 589, 590
- `gaia/cmd/gaiad/cmd/testnet_set_local_validator.go` · Ed25519 signatures · consensus · lines 19, 33, 257
- `cometbft/privval/file.go` · Ed25519 signatures · consensus · lines 13, 181
- `cometbft/privval/utils.go` · Ed25519 signatures · consensus · lines 8, 42
- `cometbft/types/signable.go` · Ed25519 signatures · consensus · lines 4, 13
- `cosmos-sdk/crypto/codec/proto.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 8, 24
- `cosmos-sdk/types/simulation/account.go` · Ed25519 signatures · consensus · lines 7, 57
- `cosmos-sdk/x/genutil/client/cli/init.go` · Ed25519 signatures · consensus · lines 22, 195
- `gaia/docs/docs/governance/current-parameters.js` · Ed25519 signatures · consensus · lines 14, 44
- `cosmos-sdk/crypto/hd/algo.go` · Ed25519 signatures · consensus · lines 20
- `cosmos-sdk/crypto/hd/algo.go` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 22
- `cosmos-sdk/x/auth/autocli.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 9
- `cosmos-sdk/x/genutil/utils.go` · Ed25519 signatures · consensus · lines 11
- `cosmos-sdk/x/slashing/autocli.go` · Ed25519 signatures · consensus · lines 27
- `cosmos-sdk/x/staking/autocli.go` · Ed25519 signatures · consensus · lines 7
- `cosmos-sdk/x/staking/client/cli/tx.go` · Ed25519 signatures · consensus · lines 72
- `gaia/docs/docs/governance/current-parameters.js` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 14
- `gaia/docs/docs/governance/current-parameters.js` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 14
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
  - [Stellar: PQ verification in contract accounts first, protocol accounts next](../../docs/playbook.md#stellar-qpp) (specified)
- **Shielded and confidential transactions** (found in: Account signatures and ante handler (secp256k1))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
