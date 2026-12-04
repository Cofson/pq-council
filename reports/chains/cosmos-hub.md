# Post-quantum crypto inventory: Cosmos Hub (gaia, Cosmos SDK, CometBFT)

- **Revisions:** cometbft `05dbaef8511712aabd088fcf91cc2ca1151452b3`, cosmos-sdk `be8b1c4119dda1d94bbdab5cfd906971bd7b9e60`, gaia `05af2f38784b7d57e23462ca5d704d38ffc829fd`
- **Profile:** cosmos-hub
- **Source files scanned:** 3461
- **Findings:** 397 total, 189 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 9 | 84 | 539 |
| 🟡 Grover-weakened | 1 | 2 | 2 |
| 🟢 Quantum-safe | 3 | 36 | 66 |
| 🔵 Post-quantum | 1 | 33 | 238 |

## PQ readiness: 70/100 (grade B)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| post-quantum primitives present in production code | +10 |
| mitigation: Addresses are hashes of the public key until the account first signs | +5 |
| migration plan: scheduled | +15 |

Migration plan reference: https://docs.cosmos.network/sdk/latest/keys/post-quantum-keys

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Account signatures and ante handler (secp256k1, ML-DSA option)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Sr25519 (Schnorrkel, Schnorr over Ristretto25519), Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 20 | Accounts sign with secp256k1 by default; addresses are hashes of the public key, which is stored on-chain after the first transaction. The SDK now supports ML-DSA-65 account keys as an option, so each account is only as safe as the key type it uses. | Ledger Security 2026.1 (Cosmos SDK v0.55, CometBFT v0.40) adds ML-DSA keys for accounts and consensus; each chain must upgrade, enable the key type and have users and validators rotate. Hub adoption is not verified here. |
| **CometBFT consensus votes (Ed25519, ML-DSA option)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures | 14 | Validators sign prevotes and precommits with Ed25519 consensus keys. Consensus becomes post-quantum only once validators holding two thirds of voting power have rotated to ML-DSA keys. | In-place consensus key rotation to ML-DSA (CometBFT v0.40 / SDK v0.55). |
| **Light clients and IBC trust** | consensus | — | 0 | IBC light clients on counterparty chains trust validator signatures; they must accept the new key types too. | Light-client and IBC updates after validators rotate. |
| **P2P (SecretConnection: X25519 + Ed25519 node keys)** | p2p-transport | Ed25519 signatures, X25519 / Curve25519 (key exchange, curve operations) | 5 | Peer sessions use X25519 key agreement authenticated by Ed25519 node keys; exposed to harvest-now-decrypt-later. | Hybrid key agreement and PQ node keys. |
| **Key types and curve libraries** | core-crypto | BLS signatures (BLS12-381 / BN254 pairings), ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, X25519 / Curve25519 (key exchange, curve operations), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 53 | Implementations behind the components above. | ML-DSA already added alongside the classical types. |

## What users can do now

- Once the Hub enables ML-DSA accounts, move funds to an ML-DSA account.
- Delegators can prefer validators that have rotated to ML-DSA consensus keys.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Ed25519 signatures | 🔴 Shor-broken | signature | 51 | 214 | ML-DSA, SLH-DSA, FN-DSA |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 22 | 125 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 10 | 74 | ML-DSA, ML-KEM |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 14 | 71 | ML-DSA, SLH-DSA, FN-DSA |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 9 | 41 | PQ HD derivation (research) |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 5 | 7 | ML-KEM (hybrid with ECDH) |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 2 | 5 | X25519MLKEM768 hybrid, ML-KEM |
| Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 🔴 Shor-broken | signature | 1 | 1 | ML-DSA, SLH-DSA, FN-DSA |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 1 | 1 | lattice-based or hash-based confidential-transfer schemes (research) |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 2 | 2 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 32 | 44 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 3 | 17 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 4 | 5 | — |
| ML-DSA (Dilithium) | 🔵 Post-quantum | signature | 33 | 238 | — |

**Notes**

- *ML-DSA (Dilithium):* Structured lattice; see ML-KEM note. Pair with SLH-DSA as a conservative fallback.
- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 1115 |
| core-crypto | 271 |
| rpc-api | 152 |
| consensus | 75 |
| other | 27 |
| bench | 20 |
| p2p-transport | 14 |

## Call sites to migrate (top 40 of 98, by layer priority)

- `cosmos-sdk/x/genutil/utils.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 12, 184, 186, 188, 192, 194
- `cosmos-sdk/crypto/codec/amino.go` · Ed25519 signatures · consensus · lines 10, 22, 23, 33, 34
- `cosmos-sdk/crypto/codec/cmt.go` · Ed25519 signatures · consensus · lines 11, 23, 24, 51, 54
- `cometbft/types/params.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 8, 29, 42, 43
- `cosmos-sdk/crypto/codec/amino.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 4, 9, 28, 37
- `cometbft/privval/socket_listeners.go` · Ed25519 signatures · consensus · lines 7, 47, 55
- `cometbft/types/params.go` · Ed25519 signatures · consensus · lines 9, 27, 35
- `cometbft/types/priv_validator.go` · Ed25519 signatures · consensus · lines 9, 57, 157
- `cosmos-sdk/crypto/codec/cmt.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 10, 32, 64
- `cosmos-sdk/crypto/codec/proto.go` · Ed25519 signatures · consensus · lines 6, 19, 29
- `cosmos-sdk/x/auth/ante/sigverify.go` · Ed25519 signatures · consensus · lines 15, 585, 586
- `cosmos-sdk/x/auth/ante/sigverify.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 19, 593, 594
- `gaia/cmd/gaiad/cmd/testnet_set_local_validator.go` · Ed25519 signatures · consensus · lines 19, 33, 257
- `cometbft/privval/file.go` · Ed25519 signatures · consensus · lines 13, 180
- `cometbft/privval/utils.go` · Ed25519 signatures · consensus · lines 10, 45
- `cometbft/types/signable.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 4, 14
- `cometbft/types/signable.go` · Ed25519 signatures · consensus · lines 5, 14
- `cosmos-sdk/crypto/codec/proto.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 11, 33
- `cosmos-sdk/types/simulation/account.go` · Ed25519 signatures · consensus · lines 7, 57
- `cosmos-sdk/x/genutil/client/cli/init.go` · Ed25519 signatures · consensus · lines 22, 202
- `cosmos-sdk/x/staking/autocli.go` · Ed25519 signatures · consensus · lines 7, 189
- `cosmos-sdk/x/staking/client/cli/tx.go` · Ed25519 signatures · consensus · lines 73, 192
- `gaia/docs/docs/governance/current-parameters.js` · Ed25519 signatures · consensus · lines 14, 44
- `cosmos-sdk/crypto/hd/algo.go` · Ed25519 signatures · consensus · lines 20
- `cosmos-sdk/crypto/hd/algo.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 23
- `cosmos-sdk/x/auth/autocli.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 9
- `cosmos-sdk/x/genutil/utils.go` · Ed25519 signatures · consensus · lines 13
- `cosmos-sdk/x/slashing/autocli.go` · Ed25519 signatures · consensus · lines 27
- `gaia/docs/docs/governance/current-parameters.js` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 14
- `gaia/docs/docs/governance/current-parameters.js` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 14
- `cometbft/p2p/conn/secret_connection.go` · X25519 / Curve25519 (key exchange, curve operations) · p2p-transport · lines 18, 20, 378
- `cometbft/p2p/conn/secret_connection.go` · Ed25519 signatures · p2p-transport · lines 25, 183, 184
- `cometbft/lp2p/utils.go` · Ed25519 signatures · p2p-transport · lines 8, 23
- `cometbft/p2p/key.go` · Ed25519 signatures · p2p-transport · lines 10, 59
- `cometbft/p2p/mock/peer.go` · Ed25519 signatures · p2p-transport · lines 6, 30
- `cometbft/p2p/test_util.go` · Ed25519 signatures · p2p-transport · lines 9, 185
- `cosmos-sdk/api/cosmos/crypto/secp256r1/keys.pulsar.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · rpc-api · lines 2, 22, 23, 36, 113, 117, 119, 131, 135, 137, 149, 154 …
- `cosmos-sdk/api/cosmos/crypto/bls12_381/keys.pulsar.go` · BLS signatures (BLS12-381 / BN254 pairings) · rpc-api · lines 2, 114, 118, 120, 132, 136, 138, 150, 155, 157, 173, 177 …
- `cosmos-sdk/api/cosmos/crypto/ed25519/keys.pulsar.go` · Ed25519 signatures · rpc-api · lines 2, 114, 118, 120, 132, 136, 138, 150, 155, 157, 173, 177 …
- `cosmos-sdk/api/tendermint/crypto/keys.pulsar.go` · Ed25519 signatures · rpc-api · lines 25, 97, 125, 157, 177, 181, 213, 215, 239, 240, 256, 279 …

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Account signatures and ante handler (secp256k1, ML-DSA option))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: CometBFT consensus votes (Ed25519, ML-DSA option))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Stellar: PQ verification in contract accounts first, protocol accounts next](../../docs/playbook.md#stellar-qpp) (specified)
- **Aggregated consensus signatures (BLS)** (found in: Account signatures and ante handler (secp256k1, ML-DSA option), CometBFT consensus votes (Ed25519, ML-DSA option))
  - [Ethereum: Hash-based multi-signatures to replace BLS in consensus](../../docs/playbook.md#ethereum-hash-based-multisig) (research)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Shielded and confidential transactions** (found in: Account signatures and ante handler (secp256k1, ML-DSA option))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
