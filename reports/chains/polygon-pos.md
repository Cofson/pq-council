# Post-quantum crypto inventory: Polygon PoS (Bor + Heimdall v2)

- **Revisions:** bor `e4c1268d92af702c1c4ac937bb38c21f4a1ae11b`, heimdall-v2 `85d41462ae1c5f71743c051d2457e161f3830c9b`
- **Profile:** polygon-pos
- **Source files scanned:** 2929
- **Findings:** 897 total, 409 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 14 | 190 | 1091 |
| 🟡 Grover-weakened | 1 | 1 | 13 |
| 🟢 Quantum-safe | 5 | 142 | 305 |

## PQ readiness: 53/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: An EOA that has never sent a transaction exposes only the Keccak hash of its key | +5 |
| mitigation: EIP-7702 / ERC-4337 smart accounts can switch signature verification without a protocol-wide migration | +5 |
| migration plan: discussion | +3 |

Migration plan reference: https://x.com/0xPolygon/status/2128574481497034859

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction signatures (EOAs, EIP-7702)** | consensus | ECDSA over secp256k1, KZG polynomial commitments, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 19 | Same model as Ethereum: secp256k1 EOAs, with the key exposed after the first transaction. EIP-7702 delegation is supported. | Account abstraction now; a PQ transaction type later, following Ethereum's roadmap. |
| **Bor block production (validator sprint signatures)** | consensus | ECDSA over secp256k1 | 4 | Block producers seal blocks with secp256k1 keys; forging them lets an attacker produce blocks in their slots. | PQ sealing keys, coordinated with Heimdall's validator set. |
| **Heimdall validator set, milestones and checkpoints to Ethereum** | consensus | ECDSA over secp256k1, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 16 | Validators sign milestones and checkpoints with secp256k1 keys, and the Ethereum contracts accept checkpoints with 2/3+ of those signatures. Forged validator signatures could checkpoint a fake state root and drain the PoS bridge. | PQ validator keys in Heimdall plus PQ verification in the Ethereum checkpoint contracts. |
| **EVM precompiles (go-ethereum set)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1, KZG polynomial commitments, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 10 | Contracts inherit ecrecover, BN254, BLS12-381, KZG and P256VERIFY exposure, as on Ethereum. | PQ verification precompiles, following Ethereum. |
| **devp2p networking (Bor) and Heimdall peers** | p2p-transport | ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, ECIES over secp256k1 (ECDH + AES), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation), secp256k1 node identity (enode v4 / ENR) | 21 | secp256k1 node identities and ECIES/ECDH handshakes, as in geth. | Hybrid ML-KEM handshakes and PQ node identities. |
| **Accounts and keystore** | wallet | ECDSA over secp256k1, KZG polynomial commitments, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 27 | secp256k1 key management for users and validators. | PQ key types once the protocol supports them. |
| **Vendored curve implementations** | vendored-crypto-library | BIP340 Schnorr over secp256k1, BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDH over secp256k1 (incl. ElligatorSwift / BIP324), ECDSA over secp256k1, MuSig2 multisignatures (secp256k1), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 54 | Implementations behind the components above. | PQ libraries. |

## What users can do now

- Keep long-term holdings in an address that has never sent a transaction, or in a smart account that can rotate its signer.
- Large bridged balances inherit the checkpoint-signature risk; watch for the bridge's PQ plan.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 74 | 292 | PQ HD derivation (research) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 74 | 232 | ML-DSA, SLH-DSA, FN-DSA |
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 21 | 122 | FRI / hash-based commitments |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 27 | 114 | hash-based proof systems (STARK/FRI) |
| MuSig2 multisignatures (secp256k1) | 🔴 Shor-broken | signature | 6 | 112 | threshold/multi-sig PQ schemes (research), SLH-DSA k-of-n |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 5 | 77 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| ECDH over secp256k1 (incl. ElligatorSwift / BIP324) | 🔴 Shor-broken | key-exchange | 6 | 51 | ML-KEM (hybrid with ECDH) |
| secp256k1 node identity (enode v4 / ENR) | 🔴 Shor-broken | p2p-identity | 16 | 31 | ML-DSA / SLH-DSA identity schemes |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 10 | 27 | ML-DSA, ML-KEM |
| BIP340 Schnorr over secp256k1 | 🔴 Shor-broken | signature | 3 | 15 | ML-DSA, SLH-DSA, FN-DSA |
| ECIES over secp256k1 (ECDH + AES) | 🔴 Shor-broken | key-exchange | 1 | 13 | ML-KEM (hybrid with ECDH) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 1 | 4 | ML-DSA, SLH-DSA, FN-DSA |
| Elliptic-curve VRF (ECVRF) | 🔴 Shor-broken | consensus-randomness | 1 | 1 | PQ VRF (research) |
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 1 | 0 | lattice-based commitments, STARK range proofs (research) |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 1 | 13 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 113 | 218 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 29 | 40 | — |
| AES | 🟢 Quantum-safe | encryption | 8 | 25 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 9 | 16 | — |
| scrypt / PBKDF2 (password KDF, scrypt proof-of-work) | 🟢 Quantum-safe | key-derivation | 3 | 6 | — |

**Notes**

- *AES:* AES-256 keeps ~128-bit security under Grover; AES-128 drops to ~64-bit.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.
- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.
- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 2189 |
| vendored-crypto-library | 430 |
| consensus | 266 |
| other | 156 |
| p2p-transport | 109 |
| example | 56 |
| wallet | 54 |
| core-crypto | 40 |
| rpc-api | 36 |
| bench | 34 |

## Call sites to migrate (top 40 of 239, by layer priority)

- `bor/core/vm/contracts.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 30, 31, 32, 137, 138, 139, 140, 141, 142, 143, 165, 166 …
- `bor/core/vm/contracts.go` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 42, 77, 78, 79, 90, 91, 92, 104, 105, 106, 118, 119 …
- `bor/beacon/types/committee.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 25, 34, 53, 54, 56, 57, 71, 74, 76, 79, 90, 96 …
- `bor/core/types/tx_blob.go` · KZG polynomial commitments · consensus · lines 30, 74, 75, 76, 80, 94, 101, 108, 109, 112, 121, 123 …
- `bor/core/vm/contracts.go` · KZG polynomial commitments · consensus · lines 43, 164, 194, 216, 239, 1607, 1612, 1627, 1633, 1642, 1643, 1651 …
- `bor/core/vm/contracts.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 44, 122, 144, 173, 179, 224, 247, 269, 291, 1684, 1689, 1697 …
- `bor/core/vm/contracts.go` · ECDSA over secp256k1 · consensus · lines 63, 72, 85, 99, 113, 128, 154, 185, 207, 230, 253, 275 …
- `bor/core/txpool/blobpool/blobpool.go` · KZG polynomial commitments · consensus · lines 45, 66, 1540, 1542, 1543, 1544, 1597, 1601, 1603, 1607, 1611
- `bor/core/txpool/legacypool/legacypool.go` · ECDSA over secp256k1 · consensus · lines 379, 784, 938, 1055, 1081, 1333, 1408, 1537, 1657, 2044, 2302
- `bor/core/txpool/blobpool/blobpool.go` · ECDSA over secp256k1 · consensus · lines 371, 538, 1119, 1131, 1144, 1154, 1339, 1413, 1749
- `bor/core/txpool/locals/tx_tracker.go` · ECDSA over secp256k1 · consensus · lines 122, 175, 227, 346, 442
- `bor/core/txpool/validation.go` · KZG polynomial commitments · consensus · lines 28, 197, 205, 206, 208
- `bor/core/types/transaction_marshalling.go` · KZG polynomial commitments · consensus · lines 28, 54, 55, 56
- `bor/core/types/transaction_signing.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 109, 119, 125
- `bor/core/types/tx_setcode.go` · ECDSA over secp256k1 · consensus · lines 92, 94, 130
- `bor/beacon/light/api/light_api.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 234, 287
- `bor/beacon/params/params.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 23, 24
- `bor/core/state_processor.go` · ECDSA over secp256k1 · consensus · lines 89, 336
- `bor/core/state_transition.go` · KZG polynomial commitments · consensus · lines 32, 430
- `bor/core/state_transition.go` · ECDSA over secp256k1 · consensus · lines 193, 708
- `bor/core/txpool/validation.go` · ECDSA over secp256k1 · consensus · lines 117, 246
- `bor/core/types/transaction_signing.go` · ECDSA over secp256k1 · consensus · lines 111, 584
- `bor/beacon/light/test_helpers.go` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 146
- `bor/consensus/bor/bor.go` · ECDSA over secp256k1 · consensus · lines 181
- `bor/consensus/clique/clique.go` · ECDSA over secp256k1 · consensus · lines 164
- `bor/core/txpool/errors.go` · KZG polynomial commitments · consensus · lines 76
- `bor/core/txpool/legacypool/filtered.go` · ECDSA over secp256k1 · consensus · lines 175
- `bor/core/txpool/legacypool/legacypool_floor.go` · ECDSA over secp256k1 · consensus · lines 415
- `bor/core/txpool/legacypool/queue.go` · ECDSA over secp256k1 · consensus · lines 125
- `bor/core/types/transaction.go` · ECDSA over secp256k1 · consensus · lines 535
- `bor/core/types/tx_setcode.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 92
- `heimdall-v2/helper/tx.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 64
- `heimdall-v2/x/checkpoint/autocli.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 6
- `heimdall-v2/x/checkpoint/types/signature.go` · ECDSA over secp256k1 · consensus · lines 30
- `heimdall-v2/x/checkpoint/types/signature.go` · secp256k1 key generation / tweaking (incl. BIP32 derivation) · consensus · lines 31
- `heimdall-v2/x/clerk/autocli.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 6
- `heimdall-v2/x/milestone/autocli.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 6
- `heimdall-v2/x/stake/autocli.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 6
- `heimdall-v2/x/topup/autocli.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 6
- `bor/signer/core/apitypes/types.go` · KZG polynomial commitments · wallet · lines 41, 114, 115, 116, 177, 254, 255, 257, 262, 272, 281

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Accounts and keystore, EVM precompiles (go-ethereum set), Heimdall validator set, milestones and checkpoints to Ethereum)
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Bor block production (validator sprint signatures))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: , EVM precompiles (go-ethereum set))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: EVM precompiles (go-ethereum set), Transaction signatures (EOAs, EIP-7702))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
