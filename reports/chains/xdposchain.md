# Post-quantum crypto inventory: XDPoSChain (XDC Network)

- **Revision:** `e74d25c2b528e908b35f7ac4af7a352d62d6f696`
- **Profile:** xdposchain
- **Source files scanned:** 1673
- **Findings:** 646 total, 305 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 11 | 151 | 941 |
| 🟡 Grover-weakened | 1 | 1 | 8 |
| 🟢 Quantum-safe | 5 | 93 | 186 |

## PQ readiness: 53/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: An EOA that has never sent a transaction exposes only the Keccak hash of its key | +5 |
| migration plan: proposal | +8 |

Migration plan reference: https://xdc.network/quantum-roadmap

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction and EIP-7702 authorization signatures** | consensus | ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 16 | Every EOA authorises transactions with ECDSA over secp256k1 and the sender is recovered from the signature. Once an account has sent one transaction its public key is on-chain, so a Shor-capable attacker could sign as that account. EIP-7702 delegations are also secp256k1-signed. An account that has never signed only exposes a Keccak hash of its key. | Next on Ethereum: EIP-8141 frame transactions, scheduled for the Hegota fork, let an account move to a hash-based signature; the draft has the protocol itself verify leanSPHINCS signatures, each 7,740 bytes against 65 for ECDSA. Geth merged a leanSPHINCS implementation on 14 December 2026 (not yet in a release). Until then, account abstraction (ERC-4337 smart accounts, or EIP-7702 delegation to a verifier contract) lets accounts switch to a PQ signature check without a hard fork. EOAs whose keys are exposed still need a way to migrate or be frozen. |
| **EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1, KZG polynomial commitments, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 2 | Smart contracts inherit the weakness of the precompiles they call: ecrecover for multisigs, permits and meta-transactions; BN254 pairings for Groth16/PLONK verifiers in ZK rollups and bridges; BLS12-381 for aggregate-signature apps; P256VERIFY for passkey wallets; KZG for blob proofs. A break here hits applications even if Ethereum's own keys migrate. | No post-quantum precompile that contracts can call is scheduled on Ethereum: ML-DSA precompiles (EIP-8355) were declined for Hegota, and the leanSPHINCS verifier in EIP-8141 is not a precompile; it only checks signatures inside frame transactions. Contracts, rollups and bridges must upgrade their own verifiers, and those that cannot will need to be retired. |
| **devp2p networking (RLPx ECIES handshake, discv4/discv5, ENR node identity)** | p2p-transport | ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, ECIES over secp256k1 (ECDH + AES), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation), secp256k1 node identity (enode v4 / ENR) | 32 | Node identities are secp256k1 keys and session keys come from ECDH (ECIES in RLPx, ephemeral ECDH in discv5). A quantum attacker could impersonate nodes, which helps eclipse attacks, and decrypt recorded traffic later (harvest-now-decrypt-later). No direct theft of funds. | Hybrid ECDH + ML-KEM handshakes and a PQ identity scheme in ENR, negotiated alongside the existing v4 scheme. |
| **Accounts, keystore, Clef signer and hardware wallets** | wallet | ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 24 | Key generation and signing are secp256k1. Keystore v3 files are encrypted with scrypt + AES-128-CTR; Grover reduces AES-128 to roughly 64-bit security, which is weaker than ideal but is not a Shor-style break. | PQ key types once a PQ transaction or account format exists; a keystore version using AES-256 would remove the Grover margin concern. |
| **Release signing (signify / Ed25519)** | supply-chain | — | 0 | Release artefacts are signed with Ed25519 (signify). Forged signatures would allow malicious binaries to look official. | Sign releases additionally with a hash-based scheme (SLH-DSA) or an ML-DSA key. |
| **Vendored curve implementations (libsecp256k1, bn256, secp256r1)** | vendored-crypto-library | BIP340 Schnorr over secp256k1, BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, MuSig2 multisignatures (secp256k1), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 54 | Implementations behind the components above. | PQ schemes would come from separate, audited libraries. |
| **XDPoS consensus (masternode block signatures and votes)** | consensus | ECDSA over secp256k1 | 4 | Masternodes sign blocks, votes and timeouts with secp256k1 keys. Forged masternode signatures let an attacker finalise blocks in their names. | PQ masternode keys coordinated through the validator contract. |
| **XDCx / XDCx lending (signed orders)** | wallet | ECDSA over secp256k1, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 8 | Orders and lending requests are ECDSA-signed by users; forged signatures could place or cancel orders for them. | Follows the account signature migration. |

## What users can do now

- Keep long-term holdings in an address that has never sent a transaction, or in a smart account that can rotate its signer.
- Prefer wallets with a documented plan to support PQ signatures via account abstraction.
- Check whether the rollups, bridges and multisigs you use have upgradeable verifiers and a PQ plan.
- Use a strong keystore passphrase; scrypt cost, not AES, dominates practical attacks.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 75 | 314 | PQ HD derivation (research) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 55 | 189 | ML-DSA, SLH-DSA, FN-DSA |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 28 | 113 | hash-based proof systems (STARK/FRI) |
| MuSig2 multisignatures (secp256k1) | 🔴 Shor-broken | signature | 6 | 112 | threshold/multi-sig PQ schemes (research), SLH-DSA k-of-n |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 4 | 83 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 6 | 51 | ML-KEM (hybrid with ECDH) |
| secp256k1 node identity (enode v4 / ENR) | 🔴 Shor-broken | p2p-identity | 14 | 29 | ML-DSA / SLH-DSA identity schemes |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 4 | 15 | ML-DSA, ML-KEM |
| BIP340 Schnorr over secp256k1 | 🔴 Shor-broken | signature | 3 | 15 | ML-DSA, SLH-DSA, FN-DSA |
| ECIES over secp256k1 (ECDH + AES) | 🔴 Shor-broken | key-exchange | 1 | 13 | ML-KEM (hybrid with ECDH) |
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 2 | 7 | FRI / hash-based commitments |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 1 | 8 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 81 | 133 | — |
| AES | 🟢 Quantum-safe | encryption | 8 | 25 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 13 | 20 | — |
| scrypt / PBKDF2 (password KDF, scrypt proof-of-work) | 🟢 Quantum-safe | key-derivation | 3 | 6 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 1 | 2 | — |

**Notes**

- *AES:* AES-256 keeps ~128-bit security under Grover; AES-128 drops to ~64-bit.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 1918 |
| vendored-crypto-library | 430 |
| consensus | 172 |
| p2p-transport | 158 |
| other | 100 |
| example | 56 |
| wallet | 47 |
| bench | 34 |
| core-crypto | 22 |
| rpc-api | 12 |

## Call sites to migrate (top 40 of 195, by layer priority)

- `core/vm/contracts_bls12381.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 27, 28, 29, 40, 43, 47, 55, 75, 80, 83, 101, 109 …
- `core/vm/contracts.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 32, 68, 69, 70, 83, 84, 85, 99, 100, 101, 113, 114 …
- `core/vm/contracts.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 146, 147, 148, 149, 150, 151, 152, 173, 174, 175, 176, 177 …
- `core/txpool/legacypool/legacypool.go` · ECDSA over secp256k1 · consensus · lines 292, 669, 748, 817, 838, 1198, 1315, 1372, 1513, 1647, 1791, 2087
- `core/vm/contracts.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 33, 181, 748, 751, 759, 770, 776, 777
- `core/vm/contracts.go` · ECDSA over secp256k1 · consensus · lines 54, 63, 78, 94, 108, 136, 163, 319
- `core/state_processor.go` · ECDSA over secp256k1 · consensus · lines 209, 314, 562, 743, 769
- `core/vm/contracts.go` · KZG polynomial commitments · consensus · lines 145, 172, 882, 900, 901
- `consensus/XDPoS/engines/engine_v2/utils.go` · ECDSA over secp256k1 · consensus · lines 63, 124, 254
- `core/txpool/legacypool/batch.go` · ECDSA over secp256k1 · consensus · lines 41, 92, 111
- `core/txpool/locals/tx_tracker.go` · ECDSA over secp256k1 · consensus · lines 75, 110, 241
- `core/types/transaction_signing.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 102, 112, 118
- `core/types/tx_setcode.go` · ECDSA over secp256k1 · consensus · lines 91, 93, 131
- `core/state_transition.go` · ECDSA over secp256k1 · consensus · lines 320, 713
- `core/txpool/validation.go` · ECDSA over secp256k1 · consensus · lines 123, 247
- `core/types/lending_signing.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 75, 217
- `core/types/lending_signing.go` · ECDSA over secp256k1 · consensus · lines 82, 213
- `core/types/order_signing.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 75, 189
- `core/types/order_signing.go` · ECDSA over secp256k1 · consensus · lines 82, 185
- `core/types/transaction_signing.go` · ECDSA over secp256k1 · consensus · lines 104, 572
- `consensus/XDPoS/engines/engine_v1/engine.go` · ECDSA over secp256k1 · consensus · lines 1021
- `consensus/XDPoS/engines/engine_v1/utils.go` · ECDSA over secp256k1 · consensus · lines 127
- `core/sender_cacher.go` · ECDSA over secp256k1 · consensus · lines 74
- `core/txpool/legacypool/queue.go` · ECDSA over secp256k1 · consensus · lines 149
- `core/types/transaction.go` · ECDSA over secp256k1 · consensus · lines 473
- `core/types/tx_setcode.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 91
- `accounts/keystore/keystore.go` · ECDSA over secp256k1 · wallet · lines 279, 293, 294, 306, 318, 319
- `accounts/keystore/key.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 46, 120, 131, 138
- `accounts/scwallet/wallet.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 934, 940, 1003, 1007
- `cmd/ethkey/generate.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 71, 75, 81, 94
- `accounts/abi/bind/old.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 99, 101, 145
- `accounts/abi/bind/v2/auth.go` · ECDSA over secp256k1 · wallet · lines 41, 65, 72
- `accounts/scwallet/securechannel.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 66, 70, 78
- `accounts/abi/bind/v2/auth.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 60, 64
- `accounts/keystore/keystore.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 463, 517
- `accounts/keystore/passphrase.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 228, 238
- `accounts/scwallet/wallet.go` · ECDSA over secp256k1 · wallet · lines 715, 1089
- `accounts/usbwallet/ledger.go` · ECDSA over secp256k1 · wallet · lines 431, 441
- `cmd/ethkey/message.go` · ECDSA over secp256k1 · wallet · lines 71, 116
- `cmd/ethkey/message.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · wallet · lines 120, 121

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Accounts, keystore, Clef signer and hardware wallets, EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY), Transaction and EIP-7702 authorization signatures)
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Aggregated consensus signatures (BLS)** (found in: EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: EVM precompiles (ecrecover, BN254, BLS12-381, KZG point evaluation, P256VERIFY))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
