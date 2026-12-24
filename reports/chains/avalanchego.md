# Post-quantum crypto inventory: AvalancheGo (Avalanche)

- **Revision:** `088d735d20a9f6b5362cfe0b2740275f8e9cc53d`
- **Profile:** avalanchego
- **Source files scanned:** 2819
- **Findings:** 529 total, 218 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 6 | 155 | 628 |
| 🟡 Grover-weakened | 1 | 1 | 1 |
| 🟢 Quantum-safe | 3 | 40 | 59 |

## PQ readiness: 43/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| migration plan: discussion | +3 |

Migration plan reference: https://forum.avax.network/t/acp-idea-staged-transition-to-quantum-resistant-cryptography-aip-qr-001/7055

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **X-Chain and P-Chain signatures (secp256k1fx)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 75 | UTXO outputs on the X- and P-Chains are spent with secp256k1 signatures; addresses are hashes of public keys, so a key is exposed after its first spend. Staking and delegation transactions use the same keys. | A new PQ output owner type in secp256k1fx's place, then users move funds. |
| **C-Chain and subnet EVMs (coreth, subnet-evm)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, KZG polynomial commitments, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 68 | Same exposure as Ethereum EOAs and precompiles (ecrecover, BN254, KZG, P256VERIFY). | Follows Ethereum's account-abstraction and PQ-precompile path. |
| **Validator BLS keys, Warp/ICM messages and Simplex certificates** | consensus | BLS signatures (BLS12-381 / BN254 pairings), secp256k1 key generation / tweaking (incl. BIP32 derivation) | 25 | Validators register BLS keys; Avalanche Warp (ICM) messages between L1s and Simplex consensus certificates are BLS aggregates. Forged aggregates could authorise cross-chain messages, which is a bridge risk. | PQ aggregate or threshold signatures for Warp; Ava Labs is researching hash-based approaches. |
| **Node identity (staking TLS certificates) and networking** | p2p-transport | BLS signatures (BLS12-381 / BN254 pairings), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, RSA, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 10 | NodeIDs derive from TLS staking certificates (RSA or ECDSA P-256), and peers authenticate with them; forged certificates allow impersonating validators on the network layer. | PQ certificate keys and hybrid TLS key exchange. |
| **Crypto utilities (secp256k1, BLS)** | core-crypto | ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 1 | Implementations behind the components above. | PQ implementations behind the same interfaces. |

## What users can do now

- Avoid reusing X/P-Chain addresses after spending from them.
- Keep long-term C-Chain holdings in an address that has never sent a transaction, or in a smart account.
- Treat cross-L1 bridges that rely on Warp signatures as carrying BLS exposure.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 93 | 416 | PQ HD derivation (research) |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 47 | 128 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 24 | 59 | ML-DSA, SLH-DSA, FN-DSA |
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 3 | 15 | FRI / hash-based commitments |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 6 | 6 | ML-DSA, ML-KEM |
| RSA | 🔴 Shor-broken | signature | 3 | 4 | ML-DSA, ML-KEM |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 1 | 1 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 30 | 44 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 9 | 12 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 2 | 3 | — |

**Notes**

- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 2210 |
| consensus | 577 |
| example | 39 |
| p2p-transport | 30 |
| other | 13 |
| core-crypto | 8 |

## Call sites to migrate (top 40 of 176, by layer priority)

- `wallet/chain/p/builder/builder.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 83, 114, 140, 151, 221, 303, 304, 320, 346, 347, 348, 477 …
- `vms/avm/utxo/spender.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 39, 44, 50, 56, 62, 66, 72, 77, 83, 89, 111, 116 …
- `wallet/chain/x/builder/builder.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 29, 100, 113, 124, 144, 314, 328, 341, 366, 386, 401, 402 …
- `wallet/chain/p/wallet/wallet.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 61, 95, 123, 135, 208, 290, 291, 307, 334, 335, 336, 406 …
- `vms/avm/txs/txstest/builder.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 47, 57, 72, 79, 95, 96, 105, 118, 119, 126, 140, 147 …
- `vms/platformvm/service.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 260, 262, 365, 367, 428, 430, 740, 747, 768, 770, 796, 899 …
- `graft/subnet-evm/core/txpool/legacypool/legacypool.go` · ECDSA over secp256k1 · consensus · lines 287, 770, 828, 849, 929, 1133, 1185, 1324, 1411, 1910, 1924
- `graft/subnet-evm/internal/ethapi/api.go` · ECDSA over secp256k1 · consensus · lines 564, 942, 1379, 1380, 1593, 1727, 1733, 1802, 1803, 1963, 2002
- `utils/crypto/bls/signer/localsigner/localsigner.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 23, 30, 43, 63, 68, 93, 113, 118, 119, 123, 124
- `wallet/chain/p/builder/with_options.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 72, 108, 137, 148, 222, 284, 285, 303, 318, 319, 320
- `wallet/chain/p/wallet/with_options.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 61, 97, 126, 137, 211, 273, 274, 292, 307, 308, 309
- `graft/subnet-evm/internal/ethapi/transaction_args.go` · KZG polynomial commitments · consensus · lines 46, 83, 84, 85, 344, 345, 347, 352, 362, 371
- `vms/avm/genesis.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 26, 27, 28, 29, 30, 118, 120, 127, 128, 177
- `wallet/chain/x/signer/visitor.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 102, 103, 122, 149, 151, 152, 189, 245, 247, 248
- `vms/secp256k1fx/keychain.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 36, 40, 52, 89, 90, 100, 124, 129, 164
- `simplex/qc.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 36, 74, 92, 102, 144, 177, 188, 197
- `utils/crypto/bls/signer/rpcsigner/client.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 21, 25, 55, 70, 74, 80, 90, 97
- `wallet/chain/x/wallet.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 70, 83, 94, 114, 208, 221, 233, 256
- `vms/evm/imp/cchain/tx/txtest/fuzzer.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 141, 143, 153, 155, 209, 267, 274
- `wallet/chain/c/builder.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 76, 204, 205, 207, 251, 263, 393
- `simplex/bls.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 28, 40, 105, 115, 124, 131
- `vms/avm/txs/tx.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 108, 116, 137, 145, 166, 174
- `vms/evm/imp/cchain/tx/txtest/wallet.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 24, 27, 28, 64, 65, 67
- `vms/platformvm/genesis/genesis.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 187, 189, 225, 227, 256, 324
- `vms/platformvm/genesis/genesistest/genesis.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 67, 109, 111, 122, 142, 165
- `vms/platformvm/signer/proof_of_possession.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 28, 31, 50, 54, 66, 101
- `vms/platformvm/warp/signertest/signertest.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 18, 25, 41, 57, 70, 75
- `wallet/chain/p/signer/visitor.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 270, 294, 318, 331, 368, 372
- `graft/subnet-evm/eth/tracers/api.go` · ECDSA over secp256k1 · consensus · lines 302, 567, 656, 689, 798
- `vms/evm/imp/cchain/warp/warptest/validators.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 33, 75, 125, 136, 137
- `vms/platformvm/client.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 222, 223, 278, 283, 573
- `vms/platformvm/platform/codec.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 80, 82, 85, 86, 87
- `vms/platformvm/txs/executor/standard_tx_executor.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 1117, 1119, 1238, 1311, 1313
- `graft/subnet-evm/accounts/abi/bind/auth.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 96, 98, 155, 156
- `graft/subnet-evm/accounts/abi/bind/auth.go` · ECDSA over secp256k1 · consensus · lines 106, 136, 160, 167
- `graft/subnet-evm/cmd/simulator/txs/tx_generator.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 20, 22, 45, 57
- `snow/validators/manager.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 28, 34, 48, 128
- `vms/evm/saetest/wallet.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 23, 33, 40, 58
- `vms/nftfx/fx.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 25, 46, 69, 87
- `vms/platformvm/txs/fee/complexity.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 305, 350, 422, 448

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: C-Chain and subnet EVMs (coreth, subnet-evm), X-Chain and P-Chain signatures (secp256k1fx))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Validator BLS keys, Warp/ICM messages and Simplex certificates)
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: C-Chain and subnet EVMs (coreth, subnet-evm), Validator BLS keys, Warp/ICM messages and Simplex certificates, X-Chain and P-Chain signatures (secp256k1fx))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: C-Chain and subnet EVMs (coreth, subnet-evm))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
