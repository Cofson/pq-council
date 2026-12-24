# Post-quantum crypto inventory: Cronos EVM (cronos, ethermint, Cosmos SDK and CometBFT forks)

- **Revisions:** cometbft `14b7b93046e302364e62ab0f9031a1b8bc27acff`, cosmos-sdk `1e7193afaaf811954b6a7e0bf0b440c88fb54954`, cronos `f5ec24a8cacbb74b603c501b6189d5e36314987a`, ethermint `e874216e33c8d35f259ac5f103915097dfe4b5af`
- **Profile:** cronos
- **Source files scanned:** 4263
- **Findings:** 374 total, 168 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 7 | 89 | 547 |
| 🟡 Grover-weakened | 1 | 2 | 2 |
| 🟢 Quantum-safe | 3 | 49 | 78 |

## PQ readiness: 53/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: Addresses are hashes of the public key until the account first signs | +5 |
| migration plan: proposal | +8 |

Migration plan reference: https://github.com/crypto-org-chain/cronos/blob/1ad6d7e55a6b37b0da935234f5f0a902a44c88e8/docs/migrations/v1.8-to-v1.9.md

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Account signatures (eth_secp256k1 via Ethermint, Cosmos secp256k1)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, X25519 / Curve25519 (key exchange, curve operations), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 28 | Users sign Ethereum-style transactions with eth_secp256k1 keys; an account's key is on-chain after its first transaction. The SDK fork Cronos runs predates the optional ML-DSA account keys of SDK v0.55. | Upgrade to a Cosmos SDK release with ML-DSA keys and add a PQ path for Ethereum-style transactions (account abstraction or a new key type). No Cronos plan found. |
| **CometBFT consensus votes (Ed25519)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures | 12 | Validators sign votes with Ed25519. Cronos runs a CometBFT v0.39 fork, before ML-DSA consensus keys were added. | Cronos v1.9 (merged, not yet released) moves to a CometBFT fork that supports ML-DSA-65 consensus keys; validators can rotate to them only after a governance proposal allows the key type. |
| **Light clients and IBC trust** | consensus | — | 0 | IBC light clients trust validator signatures. The Hub's CometBFT (v0.38.27) can verify ML-DSA-65 signatures from counterparty chains that have rotated; counterparties verifying the Hub still see Ed25519. | Light-client and IBC updates after validators rotate. |
| **P2P (SecretConnection: X25519 + Ed25519 node keys)** | p2p-transport | Ed25519 signatures, X25519 / Curve25519 (key exchange, curve operations) | 5 | Peer sessions use X25519 key agreement authenticated by Ed25519 node keys; exposed to harvest-now-decrypt-later. | Hybrid key agreement and PQ node keys. |
| **Key types and curve libraries** | core-crypto | BLS signatures (BLS12-381 / BN254 pairings), ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, X25519 / Curve25519 (key exchange, curve operations), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 46 | Implementations behind the components above. | ML-DSA-65 exists on the default branches of Crypto.com's SDK and CometBFT forks but not in v1.8.2; the unreleased v1.9 upgrade brings it in. |
| **EVM precompiles and bridge modules (ecrecover, BN254, IBC transfer)** | consensus | — | 0 | Contracts verify secp256k1 signatures and pairing-based proofs through precompiles, and bridged assets (IBC, Crypto.com bridges) rely on signatures the same attacker could forge. | PQ precompiles, following Ethereum's roadmap. |

## What users can do now

- Keep long-term holdings in an address that has never sent a transaction.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Ed25519 signatures | 🔴 Shor-broken | signature | 48 | 218 | ML-DSA, SLH-DSA, FN-DSA |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 18 | 118 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 19 | 76 | ML-DSA, SLH-DSA, FN-DSA |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 10 | 74 | ML-DSA, ML-KEM |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 12 | 48 | PQ HD derivation (research) |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 5 | 7 | ML-KEM (hybrid with ECDH) |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 3 | 6 | X25519MLKEM768 hybrid, ML-KEM |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 2 | 2 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 34 | 47 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 3 | 17 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 14 | 14 | — |

**Notes**

- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 926 |
| core-crypto | 267 |
| rpc-api | 155 |
| consensus | 75 |
| other | 36 |
| bench | 20 |
| p2p-transport | 14 |

## Call sites to migrate (top 40 of 104, by layer priority)

- `ethermint/crypto/ethsecp256k1/ethsecp256k1.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 61, 88, 147, 148, 162, 167
- `cosmos-sdk/crypto/codec/amino.go` · Ed25519 signatures · consensus · lines 8, 18, 19, 27, 28
- `cosmos-sdk/crypto/codec/cmt.go` · Ed25519 signatures · consensus · lines 11, 21, 22, 41, 44
- `cometbft/types/params.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 8, 27, 36, 37
- `cosmos-sdk/crypto/codec/amino.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 4, 7, 24, 31
- `cronos/app/test_helpers.go` · Ed25519 signatures · consensus · lines 29, 157, 335, 338
- `cometbft/privval/socket_listeners.go` · Ed25519 signatures · consensus · lines 7, 47, 55
- `cometbft/types/params.go` · Ed25519 signatures · consensus · lines 9, 25, 31
- `cometbft/types/priv_validator.go` · Ed25519 signatures · consensus · lines 9, 57, 157
- `cosmos-sdk/crypto/codec/cmt.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 10, 30, 54
- `cosmos-sdk/crypto/codec/proto.go` · Ed25519 signatures · consensus · lines 6, 17, 25
- `cosmos-sdk/x/auth/ante/sigverify.go` · Ed25519 signatures · consensus · lines 15, 580, 581
- `cosmos-sdk/x/auth/ante/sigverify.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 18, 588, 589
- `cometbft/privval/file.go` · Ed25519 signatures · consensus · lines 13, 180
- `cometbft/privval/utils.go` · Ed25519 signatures · consensus · lines 8, 42
- `cometbft/types/signable.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 4, 14
- `cometbft/types/signable.go` · Ed25519 signatures · consensus · lines 5, 13
- `cosmos-sdk/crypto/codec/proto.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 9, 27
- `cosmos-sdk/x/genutil/client/cli/init.go` · Ed25519 signatures · consensus · lines 22, 202
- `ethermint/crypto/ethsecp256k1/ethsecp256k1.go` · ECDSA over secp256k1 · consensus · lines 143, 260
- `cosmos-sdk/crypto/hd/algo.go` · Ed25519 signatures · consensus · lines 20
- `cosmos-sdk/crypto/hd/algo.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 23
- `cosmos-sdk/x/auth/autocli.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 9
- `cosmos-sdk/x/genutil/utils.go` · Ed25519 signatures · consensus · lines 11
- `cosmos-sdk/x/slashing/autocli.go` · Ed25519 signatures · consensus · lines 27
- `cosmos-sdk/x/staking/autocli.go` · Ed25519 signatures · consensus · lines 7
- `cosmos-sdk/x/staking/client/cli/tx.go` · Ed25519 signatures · consensus · lines 72
- `cronos/app/block_address.go` · ECDSA over secp256k1 · consensus · lines 59
- `cronos/app/proposal.go` · ECDSA over secp256k1 · consensus · lines 313
- `cronos/x/e2ee/client/cli/generate.go` · X25519 / Curve25519 (key exchange, curve operations) · consensus · lines 20
- `ethermint/x/evm/keeper/grpc_query.go` · ECDSA over secp256k1 · consensus · lines 1071
- `ethermint/x/evm/keeper/set_code_authorizations.go` · ECDSA over secp256k1 · consensus · lines 25
- `cometbft/p2p/conn/secret_connection.go` · X25519 / Curve25519 (key exchange, curve operations) · p2p-transport · lines 18, 20, 378
- `cometbft/p2p/conn/secret_connection.go` · Ed25519 signatures · p2p-transport · lines 25, 183, 184
- `cometbft/lp2p/utils.go` · Ed25519 signatures · p2p-transport · lines 8, 23
- `cometbft/p2p/key.go` · Ed25519 signatures · p2p-transport · lines 10, 59
- `cometbft/p2p/mock/peer.go` · Ed25519 signatures · p2p-transport · lines 6, 30
- `cometbft/p2p/test_util.go` · Ed25519 signatures · p2p-transport · lines 9, 185
- `cosmos-sdk/api/cosmos/crypto/secp256r1/keys.pulsar.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · rpc-api · lines 2, 22, 23, 36, 113, 117, 119, 131, 135, 137, 149, 154 …
- `cosmos-sdk/api/cosmos/crypto/bls12_381/keys.pulsar.go` · BLS signatures (BLS12-381 / BN254 pairings) · rpc-api · lines 2, 114, 118, 120, 132, 136, 138, 150, 155, 157, 173, 177 …

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Account signatures (eth_secp256k1 via Ethermint, Cosmos secp256k1))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: CometBFT consensus votes (Ed25519))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
- **Aggregated consensus signatures (BLS)** (found in: Account signatures (eth_secp256k1 via Ethermint, Cosmos secp256k1), CometBFT consensus votes (Ed25519))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
