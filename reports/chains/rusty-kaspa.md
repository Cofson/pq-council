# Post-quantum crypto inventory: rusty-kaspa (Kaspa)

- **Revision:** `2607c4629fe3eddad4e957247c6955358fc96e04`
- **Profile:** rusty-kaspa
- **Source files scanned:** 1095
- **Findings:** 114 total, 87 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 5 | 44 | 268 |
| 🟠 Needs review | 1 | 14 | 97 |
| 🟢 Quantum-safe | 4 | 19 | 47 |

## PQ readiness: 43/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| migration plan: discussion | +3 |

Migration plan reference: https://www.criptonoticias.com/tecnologia/kaspa-blindaje-cuantico-pruebas-conocimiento-cero/

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Script signatures (Schnorr and ECDSA over secp256k1) and ZK opcodes** | consensus | BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1, Ed25519 signatures, MuHash3072 (multiplicative set hash), Pairing-based SNARKs (Groth16, PLONK-KZG), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 18 | Kaspa addresses encode the public key directly (P2PK-style), so keys are exposed from creation. txscript also verifies Groth16 proofs over BN254 for the KIP-16 ZK opcodes. | Community proposals only: an unmerged KIP-22 (P2MR-style outputs) and PQ verification through ZK opcodes on testnet. A post-quantum output type needs a hard fork. |
| **UTXO-set commitments (MuHash)** | node-integrity | MuHash3072 (multiplicative set hash) | 7 | Block headers commit to the UTXO set with MuHash, whose collision resistance rests on discrete log. A quantum attacker could forge UTXO commitments, which pruned nodes syncing from headers would trust. | Replace MuHash with a hash-based set commitment (hard fork). |
| **Wallet keys and PSKT** | wallet | ECDSA over secp256k1, Ed25519 signatures, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 34 | BIP32 secp256k1 keys; xpubs expose every derived address. | PQ key types once the protocol supports them. |
| **P2P and RPC** | p2p-transport | MuHash3072 (multiplicative set hash) | 1 | No transport key exchange to break; consensus messages carry the signatures above. | None required for PQ specifically. |

## What users can do now

- Funds at any used Kaspa address are exposed by design; watch for a hash-committed output type.
- Treat xpubs as sensitive.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 33 | 189 | PQ HD derivation (research) |
| Pairing-based SNARKs (Groth16, PLONK-KZG) | 🔴 Shor-broken | zk-proof | 7 | 43 | STARK/FRI-based proofs |
| Ed25519 signatures | 🔴 Shor-broken | signature | 6 | 20 | ML-DSA, SLH-DSA, FN-DSA |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 4 | 13 | hash-based proof systems (STARK/FRI) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 3 | 3 | ML-DSA, SLH-DSA, FN-DSA |
| MuHash3072 (multiplicative set hash) | 🟠 Needs review | utxo-set-hash | 14 | 97 | hash-based incremental set commitments |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 12 | 32 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 5 | 10 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 1 | 3 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 2 | 2 | — |

**Notes**

- *MuHash3072 (multiplicative set hash):* Collision resistance rests on discrete log in a 3072-bit group, which Shor breaks. Used for UTXO-set commitments (assumeutxo / coinstatsindex), not for spending authority, so impact is integrity of snapshots rather than theft.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| wallet | 184 |
| consensus | 79 |
| bench | 64 |
| test | 62 |
| example | 10 |
| other | 5 |

## Call sites to migrate (top 40 of 64, by layer priority)

- `crypto/txscript/src/zk_precompiles/groth16/mod.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 3, 7, 24, 38, 57, 64, 65, 66, 108, 112, 115, 118 …
- `crypto/txscript/src/lib.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 89, 895, 1366, 1991, 2171, 2235, 2258, 2282, 2347, 2370
- `crypto/txscript/src/zk_precompiles/groth16/mod.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 2, 24, 106, 112, 115, 131, 170, 186
- `crypto/txscript/src/zk_precompiles/tags.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 9, 19, 34, 58, 62, 86, 87
- `consensus/core/src/sign.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 83, 109, 143, 172, 318, 324
- `crypto/txscript/src/zk_precompiles/groth16/error.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 4, 7, 9, 11, 13, 15
- `consensus/src/consensus/mod.rs` · MuHash3072 (multiplicative set hash) · consensus · lines 70, 92, 1145, 1151, 1160
- `consensus/src/consensus/utxo_set_override.rs` · MuHash3072 (multiplicative set hash) · consensus · lines 7, 10, 15, 27
- `consensus/core/src/api/mod.rs` · MuHash3072 (multiplicative set hash) · consensus · lines 5, 323, 327
- `consensus/core/src/muhash.rs` · MuHash3072 (multiplicative set hash) · consensus · lines 6, 8, 15
- `consensus/src/processes/transaction_validator/tx_validation_in_utxo_context.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 351, 427, 1119
- `crypto/txscript/src/zk_precompiles/fields/mod.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 13, 16, 30
- `crypto/txscript/src/zk_precompiles/mod.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 3, 12, 39
- `crypto/txscript/src/lib.rs` · ECDSA over secp256k1 · consensus · lines 83, 896
- `crypto/txscript/src/zk_precompiles/error.rs` · Pairing-based SNARKs (Groth16, PLONK-KZG) · consensus · lines 6, 7
- `consensus/core/src/lib.rs` · MuHash3072 (multiplicative set hash) · consensus · lines 50
- `crypto/txscript/src/opcodes/mod.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 793
- `crypto/txscript/src/standard/multisig.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 85
- `crypto/txscript/src/standard/multisig.rs` · Ed25519 signatures · consensus · lines 105
- `crypto/txscript/src/wasm/opcodes.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 215
- `wallet/keys/src/derivation/gen0/hd.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 26, 35, 44, 50, 67, 92, 111, 122, 126, 160, 182, 189 …
- `wallet/keys/src/derivation/gen1/hd.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 29, 40, 51, 57, 62, 74, 107, 108, 115, 129, 136, 144 …
- `wallet/core/src/derivation.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 108, 304, 305, 313, 314, 323, 324, 425, 426, 442, 443, 448 …
- `wallet/core/src/message.rs` · Ed25519 signatures · wallet · lines 29, 94, 96, 109, 110, 129, 131, 154, 156, 204, 234, 264 …
- `wallet/keys/src/derivation/traits.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 24, 33, 34, 36, 37, 39, 40, 52, 53, 56, 60
- `wallet/keys/src/publickey.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 35, 43, 119, 126, 133, 134, 140, 141, 173
- `wallet/keys/src/privatekey.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 14, 23, 24, 40, 46, 67, 76, 89
- `wallet/keys/src/xpub.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 24, 28, 37, 105, 106, 130, 144
- `wallet/core/src/account/variants/keypair.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 8, 37, 42, 77, 96, 197
- `wallet/bip32/src/lib.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 5, 44, 48, 49, 50
- `wallet/core/src/account/mod.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 587, 819, 844, 847, 888
- `wallet/keys/src/keypair.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 31, 32, 38, 98, 99
- `wallet/bip32/src/private_key.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 4, 28, 44
- `wallet/core/src/storage/keydata/data.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 9, 204, 210
- `cli/src/modules/message.rs` · Ed25519 signatures · wallet · lines 6, 93
- `wallet/bip32/src/public_key.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 26, 28
- `wallet/core/src/account/pskb.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 71, 82
- `wallet/core/src/message.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 33, 72
- `wallet/keys/src/keypair.rs` · Ed25519 signatures · wallet · lines 90, 101
- `wallet/pskt/src/input.rs` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 45, 163

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Spend authorisation in a UTXO / script model** (found in: Script signatures (Schnorr and ECDSA over secp256k1) and ZK opcodes, Wallet keys and PSKT)
  - [Bitcoin Cash: Hash-based vaults in script today, PQ signature opcodes proposed](../../docs/playbook.md#bch-quantumroot) (live on mainnet)
  - [Pearl: An XMSS signature opcode inside P2MR script trees from genesis](../../docs/playbook.md#pearl-xmss-opcode) (live on mainnet)
- **Pairing- or curve-based proof systems** (found in: Script signatures (Schnorr and ECDSA over secp256k1) and ZK opcodes)
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
