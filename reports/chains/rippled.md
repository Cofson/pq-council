# Post-quantum crypto inventory: rippled (XRP Ledger)

- **Revision:** `11de3ab5c29e4b5a985922738f21adea3ff0c312`
- **Profile:** rippled
- **Source files scanned:** 1936
- **Findings:** 229 total, 61 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 5 | 44 | 117 |
| 🟢 Quantum-safe | 1 | 1 | 1 |

## PQ readiness: 58/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: Account addresses hide the public key behind a hash until the first signed transaction | +5 |
| mitigation: Regular keys and master-key disabling allow moving control to new keys without changing address | +5 |
| migration plan: proposal | +8 |

Migration plan reference: https://ripple.com/insights/post-quantum-readiness-on-the-xrp-ledger/

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction signatures, multi-signing and regular keys** | consensus | ECDSA over secp256k1, Ed25519 signatures, Pedersen commitments and Bulletproofs (confidential amounts), Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 20 | Transactions are signed with secp256k1 ECDSA or Ed25519. An account's address is a hash of its public key, so the key is hidden until the account first signs; after that a Shor-capable attacker could sign for it. Multi-signing (SignerList) inherits the weakness of each signer's key. | Ripple's roadmap targets native PQ signatures via an amendment by 2028, with hybrid testing on Devnet first; an XRPL Foundation draft "Quantum" amendment uses ML-DSA-44. Regular-key rotation and master-key disabling give an in-protocol path to move control to new keys once a PQ key type exists. |
| **Confidential multi-purpose tokens (ElGamal + Pedersen proofs)** | wallet | Pedersen commitments and Bulletproofs (confidential amounts), Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 6 | The ConfidentialTransfer amendment (supported, not enabled by default) hides MPT balances with ElGamal encryption and Pedersen-based proofs. A Shor-capable attacker could decrypt recorded balances and forge proofs, creating hidden token supply. | PQ confidential-transfer construction (research); issuers can keep clawback and freeze as a fallback. |
| **Consensus proposals, validations and amendment/fee votes** | consensus | ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 4 | Validators sign proposals and validations with their keys. Forged validations from trusted UNL members could split or stall the network, and forged amendment votes could change protocol rules. | PQ validator keys through manifests, then PQ-signed validations; signature size affects consensus bandwidth. |
| **Validator manifests and UNL publisher lists** | consensus | — | 0 | Manifests bind validators' master keys to signing keys, and UNL publishers sign the lists of trusted validators. A forged publisher signature could install an attacker-chosen UNL on nodes that trust it. | PQ master keys for validators and UNL publishers; manifests already support key rotation. |
| **Peer overlay (TLS + node-key session signatures)** | p2p-transport | ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 3 | Peers authenticate the TLS session by signing it with their secp256k1 node key. Forged node identities enable eclipse attacks, and recorded TLS traffic is exposed to harvest-now-decrypt-later. | Hybrid ML-KEM TLS key exchange (OpenSSL 3.5+) and PQ node keys. |
| **RPC signing, channel claims and crypto-conditions** | wallet | Ed25519 signatures, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 8 | Server-side signing RPCs, payment-channel claim verification and crypto-conditions (escrow) rely on the same elliptic-curve keys. Payment-channel claims are verified with the channel's public key. | Follows the PQ key type; channel and condition formats need PQ variants. |

## What users can do now

- Use an account that has never signed for cold storage, or rotate to a fresh regular key and disable the master key once PQ keys are available.
- Watch for the PQ amendment and Ripple's documented emergency (Q-Day) migration path.
- Treat confidential MPT balances as temporarily private.
- Avoid long-lived payment channels for large amounts until PQ claims exist.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 16 | 46 | PQ HD derivation (research) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 17 | 36 | ML-DSA, SLH-DSA, FN-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 9 | 25 | ML-DSA, SLH-DSA, FN-DSA |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 12 | 10 | lattice-based or hash-based confidential-transfer schemes (research) |
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 6 | 0 | lattice-based commitments, STARK range proofs (research) |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 1 | 1 | — |

**Notes**

- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 879 |
| consensus | 86 |
| wallet | 20 |
| p2p-transport | 6 |
| other | 5 |

## Call sites to migrate (top 39 of 39, by layer priority)

- `src/libxrpl/protocol/SecretKey.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 91, 151, 165, 166, 170, 172, 191, 201, 210, 245, 294, 310 …
- `src/libxrpl/protocol/SecretKey.cpp` · ECDSA over secp256k1 · consensus · lines 208, 215, 222, 226, 227, 251, 258, 262, 264
- `src/libxrpl/protocol/PublicKey.cpp` · Ed25519 signatures · consensus · lines 15, 53, 57, 68, 164, 227, 229, 234
- `src/libxrpl/tx/transactors/token/MPTokenIssuanceSet.cpp` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 50, 51, 62, 84, 118, 128, 132, 135
- `src/libxrpl/protocol/SecretKey.cpp` · Ed25519 signatures · consensus · lines 20, 240, 242, 286, 326, 329, 347
- `src/libxrpl/protocol/PublicKey.cpp` · ECDSA over secp256k1 · consensus · lines 174, 181, 193, 202, 216, 225
- `include/xrpl/protocol/KeyType.h` · Ed25519 signatures · consensus · lines 10, 19, 20, 31, 32
- `src/libxrpl/protocol/PublicKey.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 167, 180, 210, 224
- `include/xrpl/protocol/SecretKey.h` · ECDSA over secp256k1 · consensus · lines 160, 163, 165
- `src/xrpld/app/misc/detail/ValidatorKeys.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 33, 67, 68
- `include/xrpl/protocol/KeyType.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 17, 28
- `include/xrpl/protocol/PublicKey.h` · Ed25519 signatures · consensus · lines 282, 283
- `include/xrpl/protocol/STValidation.h` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 216, 260
- `src/libxrpl/tx/Transactor.cpp` · Ed25519 signatures · consensus · lines 153, 172
- `include/xrpl/protocol/PublicKey.h` · ECDSA over secp256k1 · consensus · lines 237
- `include/xrpl/protocol/STValidation.h` · ECDSA over secp256k1 · consensus · lines 271
- `src/libxrpl/protocol/STValidation.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 116
- `src/libxrpl/protocol/STValidation.cpp` · ECDSA over secp256k1 · consensus · lines 139
- `src/libxrpl/tx/transactors/account/AccountSet.cpp` · Ed25519 signatures · consensus · lines 153
- `src/xrpld/app/consensus/RCLConsensus.cpp` · ECDSA over secp256k1 · consensus · lines 250
- `src/xrpld/app/consensus/RCLCxPeerPos.cpp` · ECDSA over secp256k1 · consensus · lines 38
- `src/xrpld/app/misc/NetworkOPs.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 1189
- `src/libxrpl/protocol/ConfidentialTransfer.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 138, 156, 189, 287
- `src/xrpld/rpc/detail/RPCHelpers.cpp` · Ed25519 signatures · wallet · lines 435, 437, 441, 476
- `src/libxrpl/protocol/ConfidentialTransfer.cpp` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · wallet · lines 205, 228
- `src/xrpld/rpc/detail/RPCHelpers.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 446, 476
- `src/xrpld/rpc/handlers/admin/keygen/ValidationCreate.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 42, 45
- `src/xrpld/rpc/handlers/admin/keygen/WalletPropose.cpp` · Ed25519 signatures · wallet · lines 99, 102
- `include/xrpl/conditions/Condition.h` · Ed25519 signatures · wallet · lines 21
- `src/libxrpl/conditions/Condition.cpp` · Ed25519 signatures · wallet · lines 187
- `src/libxrpl/conditions/Fulfillment.cpp` · Ed25519 signatures · wallet · lines 106
- `src/xrpld/rpc/handlers/admin/keygen/WalletPropose.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 125
- `src/libxrpl/server/Wallet.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 175, 181
- `src/xrpld/overlay/detail/Handshake.cpp` · ECDSA over secp256k1 · p2p-transport · lines 205, 317
- `src/xrpld/overlay/detail/Handshake.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 293
- `src/xrpld/overlay/detail/PeerImp.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · p2p-transport · lines 2592
- `conanfile.py` · Ed25519 signatures · other · lines 38, 236
- `src/xrpld/app/main/NodeIdentity.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · other · lines 48, 49
- `src/libxrpl/ledger/Ledger.cpp` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · other · lines 169

## Value behind already-revealed keys

An XRP Ledger account reveals its public key when it first signs, but unlike Ethereum it can move signing to a new key (a regular key or a signer list) and disable the old one without moving funds. About three quarters of XRP sits in accounts whose current signing key is revealed.

Published estimates (PQ Council does not measure this; scopes differ, so the numbers do too):

| Estimate | What is counted | Data | Source |
|---|---|---|---|
| 76.82B XRP in about 5.6M accounts exposed; about 23.16B safe; 2.94% of supply exposed and dormant for 5+ years; 0.024% in exposed genesis-era (2013) accounts | Full-history scan of 7,810,364 accounts. Exposed: the account has signed with a key now visible on-ledger. Safe: never signed, or the master key is disabled and signing moved to an unrevealed regular key or signer list. Multisig accounts (36.6B XRP in 242 wallets, including Ripple's escrow distribution wallets) are reported as a separate category. A community analysis by an XRPL validator; its data and code are not published, so treat it as indicative. | not stated (published April 29, 2026) | [XRPL validator Vet (@Vet_X0): full-history quantum exposure scan, as reported by Bitcoinist](https://bitcoinist.com/new-ledger-scan-much-xrp-is-quantum-exposed/) |

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Confidential multi-purpose tokens (ElGamal + Pedersen proofs), RPC signing, channel claims and crypto-conditions, Transaction signatures, multi-signing and regular keys)
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Consensus proposals, validations and amendment/fee votes)
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Shielded and confidential transactions** (found in: Transaction signatures, multi-signing and regular keys)
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
