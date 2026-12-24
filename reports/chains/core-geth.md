# Post-quantum crypto inventory: core-geth (Ethereum Classic)

- **Revision:** `3d6f5039a58c6176d91ffff0c93f6d19a18752ec`
- **Profile:** core-geth
- **Source files scanned:** 1383
- **Findings:** 516 total, 307 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 12 | 149 | 673 |
| 🟡 Grover-weakened | 1 | 1 | 2 |
| 🟢 Quantum-safe | 5 | 94 | 200 |

## PQ readiness: 45/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: An EOA that has never sent a transaction exposes only the Keccak hash of its key | +5 |

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction signatures** | consensus | ECDSA over secp256k1, KZG polynomial commitments, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 10 | Every EOA authorises transactions with ECDSA over secp256k1 and the sender is recovered from the signature. Once an account has sent one transaction its public key is on-chain, so a Shor-capable attacker could sign as that account. EIP-7702 delegations are also secp256k1-signed. An account that has never signed only exposes a Keccak hash of its key. | No account abstraction at the protocol level (no EIP-7702), so moving users to PQ verification needs either smart-contract wallets or a new transaction type via an ECIP hard fork. |
| **EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1, KZG polynomial commitments | 1 | Smart contracts inherit the weakness of the precompiles they call: ecrecover for multisigs, permits and meta-transactions; BN254 pairings for Groth16/PLONK verifiers in ZK rollups and bridges; BLS12-381 for aggregate-signature apps; P256VERIFY for passkey wallets; KZG for blob proofs. A break here hits applications even if Ethereum's own keys migrate. | No post-quantum precompile that contracts can call is scheduled on Ethereum: ML-DSA precompiles (EIP-8355) were declined for Hegota, and the leanSPHINCS verifier in EIP-8141 is not a precompile; it only checks signatures inside frame transactions. Contracts, rollups and bridges must upgrade their own verifiers, and those that cannot will need to be retired. |
| **Blob data availability (EIP-4844 KZG commitments)** | consensus | ECDSA over secp256k1, KZG polynomial commitments | 6 | KZG commitments rely on pairings and a trusted setup. Breaking them lets an attacker open a blob commitment to different data, undermining rollup data availability guarantees. | Move to hash-based commitments (FRI/STARK-style), which is on the Ethereum research roadmap but not specified yet. |
| **devp2p networking (RLPx ECIES handshake, discv4/discv5, ENR node identity)** | p2p-transport | ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, ECIES over secp256k1 (ECDH + AES), KZG polynomial commitments, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation), secp256k1 node identity (enode v4 / ENR) | 32 | Node identities are secp256k1 keys and session keys come from ECDH (ECIES in RLPx, ephemeral ECDH in discv5). A quantum attacker could impersonate nodes, which helps eclipse attacks, and decrypt recorded traffic later (harvest-now-decrypt-later). No direct theft of funds. | Hybrid ECDH + ML-KEM handshakes and a PQ identity scheme in ENR, negotiated alongside the existing v4 scheme. |
| **Accounts, keystore, Clef signer and hardware wallets** | wallet | ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 27 | Key generation and signing are secp256k1. Keystore v3 files are encrypted with scrypt + AES-128-CTR; Grover reduces AES-128 to roughly 64-bit security, which is weaker than ideal but is not a Shor-style break. | PQ key types once a PQ transaction or account format exists; a keystore version using AES-256 would remove the Grover margin concern. |
| **Release signing (signify / Ed25519)** | supply-chain | Ed25519 signatures | 1 | Release artefacts are signed with Ed25519 (signify). Forged signatures would allow malicious binaries to look official. | Sign releases additionally with a hash-based scheme (SLH-DSA) or an ML-DSA key. |
| **Vendored curve implementations (libsecp256k1, bn256, secp256r1)** | vendored-crypto-library | BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 36 | Implementations behind the components above. | PQ schemes would come from separate, audited libraries. |
| **Proof of work (Etchash)** | node-integrity | — | 4 | Hash-based proof of work; Grover gives at most a quadratic mining speed-up. | No change required. |

## What users can do now

- Keep long-term holdings in an address that has never sent a transaction, or in a smart account that can rotate its signer.
- Prefer wallets with a documented plan to support PQ signatures via account abstraction.
- Check whether the rollups, bridges and multisigs you use have upgradeable verifiers and a PQ plan.
- Use a strong keystore passphrase; scrypt cost, not AES, dominates practical attacks.
- Verify release checksums from several independent sources, not only the signature.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 63 | 214 | PQ HD derivation (research) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 53 | 163 | ML-DSA, SLH-DSA, FN-DSA |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 24 | 87 | hash-based proof systems (STARK/FRI) |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 21 | 85 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 12 | 66 | FRI / hash-based commitments |
| secp256k1 node identity (enode v4 / ENR) | 🔴 Shor-broken | p2p-identity | 13 | 28 | ML-DSA / SLH-DSA identity schemes |
| ECIES over secp256k1 (ECDH + AES) | 🔴 Shor-broken | key-exchange | 1 | 13 | ML-KEM (hybrid with ECDH) |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 6 | 9 | ML-KEM (hybrid with ECDH) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 1 | 4 | ML-DSA, SLH-DSA, FN-DSA |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 1 | 3 | ML-DSA, ML-KEM |
| Elliptic-curve VRF (ECVRF) | 🔴 Shor-broken | consensus-randomness | 1 | 1 | PQ VRF (research) |
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 1 | 0 | lattice-based commitments, STARK range proofs (research) |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 1 | 2 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 79 | 143 | — |
| AES | 🟢 Quantum-safe | encryption | 8 | 25 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 18 | 25 | — |
| scrypt / PBKDF2 (password KDF, scrypt proof-of-work) | 🟢 Quantum-safe | key-derivation | 3 | 6 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 1 | 1 | — |

**Notes**

- *AES:* AES-256 keeps ~128-bit security under Grover; AES-128 drops to ~64-bit.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.
- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 934 |
| vendored-crypto-library | 166 |
| p2p-transport | 148 |
| consensus | 147 |
| other | 101 |
| wallet | 47 |
| core-crypto | 37 |
| rpc-api | 23 |
| bench | 20 |
| supply-chain | 4 |

## Call sites to migrate (top 40 of 191, by layer priority)

- `core/vm/contracts.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 30, 54, 55, 56, 57, 58, 59, 60, 61, 62, 603, 606 …
- `core/vm/contracts.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 31, 84, 85, 87, 88, 93, 95, 368, 369, 378, 379, 397 …
- `core/vm/contracts.go` · KZG polynomial commitments · consensus · lines 32, 106, 1021, 1024, 1037, 1041, 1050, 1051, 1059, 1061, 1066, 1069 …
- `core/txpool/legacypool/legacypool.go` · ECDSA over secp256k1 · consensus · lines 251, 689, 747, 768, 848, 1052, 1100, 1239, 1326, 1746, 1760
- `core/types/tx_blob.go` · KZG polynomial commitments · consensus · lines 25, 57, 58, 59, 67, 91, 92, 93, 144, 145, 146
- `crypto/kzg4844/kzg4844_gokzg.go` · KZG polynomial commitments · consensus · lines 17, 23, 76, 86, 97
- `core/types/transaction_marshalling.go` · KZG polynomial commitments · consensus · lines 26, 52, 53, 54
- `core/txpool/validation.go` · KZG polynomial commitments · consensus · lines 29, 159, 167
- `core/types/transaction_signing.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 100, 110, 122
- `core/types/transaction_signing.go` · ECDSA over secp256k1 · consensus · lines 102, 113, 562
- `crypto/kzg4844/kzg4844_ckzg_cgo.go` · KZG polynomial commitments · consensus · lines 19, 26, 27
- `core/state_processor.go` · ECDSA over secp256k1 · consensus · lines 80, 171
- `core/state_transition.go` · KZG polynomial commitments · consensus · lines 28, 334
- `core/txpool/blobpool/blobpool.go` · ECDSA over secp256k1 · consensus · lines 329, 1264
- `core/vm/contracts.go` · ECDSA over secp256k1 · consensus · lines 47, 155
- `core/sender_cacher.go` · ECDSA over secp256k1 · consensus · lines 65
- `core/state_transition.go` · ECDSA over secp256k1 · consensus · lines 171
- `core/txpool/validation.go` · ECDSA over secp256k1 · consensus · lines 103
- `crypto/kzg4844/kzg4844.go` · KZG polynomial commitments · consensus · lines 18
- `crypto/kzg4844/kzg4844_ckzg_nocgo.go` · KZG polynomial commitments · consensus · lines 19
- `accounts/keystore/keystore.go` · ECDSA over secp256k1 · wallet · lines 273, 287, 288, 300, 312, 313
- `accounts/abi/bind/auth.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 85, 87, 144, 145
- `accounts/abi/bind/auth.go` · ECDSA over secp256k1 · wallet · lines 95, 125, 149, 156
- `accounts/keystore/key.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 47, 121, 132, 139
- `accounts/scwallet/wallet.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 921, 927, 990, 994
- `cmd/ethkey/generate.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 76, 80, 86, 99
- `accounts/scwallet/securechannel.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 66, 70, 78
- `accounts/keystore/keystore.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 457, 510
- `accounts/keystore/passphrase.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 228, 238
- `accounts/scwallet/wallet.go` · ECDSA over secp256k1 · wallet · lines 702, 1076
- `cmd/ethkey/message.go` · ECDSA over secp256k1 · wallet · lines 72, 117
- `cmd/ethkey/message.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 121, 122
- `accounts/keystore/presale.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 93
- `accounts/usbwallet/ledger.go` · ECDSA over secp256k1 · wallet · lines 391
- `accounts/usbwallet/trezor.go` · ECDSA over secp256k1 · wallet · lines 272
- `cmd/clef/main.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 562
- `cmd/ethkey/inspect.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 78
- `signer/core/signed_data.go` · ECDSA over secp256k1 · wallet · lines 314
- `signer/core/signed_data.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 318
- `signer/core/uiapi.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 126

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Accounts, keystore, Clef signer and hardware wallets, Blob data availability (EIP-4844 KZG commitments), EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Aggregated consensus signatures (BLS)** (found in: EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Blob data availability (EIP-4844 KZG commitments), EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY), Transaction signatures)
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
