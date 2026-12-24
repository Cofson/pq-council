# Post-quantum crypto inventory: Cardano (cardano-node, ledger, consensus, base)

- **Revisions:** cardano-base `f871acfedffd707f8cc4d14d683bf5e70140c495`, cardano-ledger `ee2f709102d1aeab90997d2fb402e2cfbcbba91b`, cardano-node `d9ee5c7aae585c611c1f16111da100955451b998`, ouroboros-consensus `ea09ca5b783e3a71c3d71a131235d0fa053ab900`
- **Profile:** cardano
- **Source files scanned:** 2865
- **Findings:** 426 total, 343 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 9 | 236 | 3144 |
| 🟢 Quantum-safe | 4 | 12 | 33 |
| ⚪ Non-security | 1 | 3 | 1 |

## PQ readiness: 51/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: Addresses commit to a hash of the payment/stake key, hiding it until the first witness | +5 |
| mitigation: Script credentials let funds move to new verification logic without a new address format | +3 |
| migration plan: discussion | +3 |

Migration plan reference: https://github.com/cardano-foundation/CIPs/tree/master/CPS-0027

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction witnesses, native scripts and governance signatures** | consensus | Ed25519 signatures, Elliptic-curve VRF (ECVRF), Key-evolving signatures built on Ed25519 (Sum KES, operational certificates) | 100 | Payment and stake credentials are verified with Ed25519 (plus Byron bootstrap witnesses). Addresses commit to a hash of the key, so a key is hidden until its first witness; after that a Shor-capable attacker could spend, delegate or vote for that credential. Constitutional Committee and DRep votes are Ed25519 witnesses too. | A new credential type with a PQ signature (CPS-0027 collects approaches), then users move funds and re-delegate. Script credentials give a path once Plutus can verify a PQ signature. |
| **Praos block production (VRF leader election, KES block signatures, operational certificates)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures, Elliptic-curve VRF (ECVRF), Key-evolving signatures built on Ed25519 (Sum KES, operational certificates), Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), X25519 / Curve25519 (key exchange, curve operations) | 72 | Slot leaders are elected with an elliptic-curve VRF, blocks are signed with Sum-KES built on Ed25519, and pool cold keys (Ed25519) certify KES keys through operational certificates. A quantum attacker could fake leadership proofs, sign blocks for any pool, or issue new operational certificates from a pool's cold verification key. | IOR's Vision 2026 programme includes designing a post-quantum VRF for leader election; KES needs a hash-based key-evolving scheme. Both are research items, not specified yet. |
| **Peras / Leios voting crypto (in development)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures | 2 | Upcoming consensus extensions add committee votes and certificates. If they use BLS12-381 aggregation, they inherit pairing-based exposure. | Choose PQ-ready aggregation before mainnet, or plan its replacement. |
| **Smart-contract crypto builtins (secp256k1 ECDSA/Schnorr, BLS12-381, Ed25519)** | consensus | BIP340 Schnorr over secp256k1, BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, secp256k1 key generation / tweaking (incl. BIP32 derivation) | 5 | Plutus scripts verify secp256k1 signatures (bridges, cross-chain) and do BLS12-381 pairings (ZK verifiers, aggregate signatures). dApps relying on them inherit the weakness. | PQ signature and hash-based proof builtins in Plutus, then dApp migrations. |
| **HD wallet keys (BIP32-Ed25519)** | wallet | Ed25519 signatures, X25519 / Curve25519 (key exchange, curve operations) | 13 | Wallet keys use BIP32-Ed25519. Sharing an account public key (xpub) exposes every derived public key, even before those addresses sign. | PQ key derivation for new credential types (research). |
| **Node, networking and tooling** | p2p-transport | Elliptic-curve VRF (ECVRF), Key-evolving signatures built on Ed25519 (Sum KES, operational certificates) | 10 | Node-to-node mini-protocols run without transport encryption, so there is no harvest-now-decrypt-later exposure, but also no confidentiality today. | None required for PQ specifically. |
| **Crypto class library (DSIGN, KES, VRF, hashing)** | vendored-crypto-library | BIP340 Schnorr over secp256k1, BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, Elliptic-curve VRF (ECVRF), Key-evolving signatures built on Ed25519 (Sum KES, operational certificates) | 38 | Implementations behind the components above. | PQ DSIGN/KES/VRF instances behind the same type classes. |

## What users can do now

- Use a fresh address for each receipt and avoid reusing addresses whose keys have already signed.
- Keep long-term funds under credentials that have never signed, or under scripts that can switch verification logic.
- Stake pool operators should keep cold keys offline and expect a cold-key and KES-scheme rotation at a PQ hard fork.
- Check whether bridges and dApps you use verify secp256k1 or BLS signatures on-chain and have a PQ plan.
- Treat account xpubs as sensitive; avoid sharing them with third-party services.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Elliptic-curve VRF (ECVRF) | 🔴 Shor-broken | consensus-randomness | 137 | 1592 | PQ VRF (research) |
| Ed25519 signatures | 🔴 Shor-broken | signature | 99 | 796 | ML-DSA, SLH-DSA, FN-DSA |
| Key-evolving signatures built on Ed25519 (Sum KES, operational certificates) | 🔴 Shor-broken | consensus-signature | 50 | 348 | hash-based key-evolving or one-time signatures (XMSS/Winternitz-style) |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 13 | 173 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 10 | 111 | X25519MLKEM768 hybrid, ML-KEM |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 6 | 51 | ML-DSA, SLH-DSA, FN-DSA |
| BIP340 Schnorr over secp256k1 | 🔴 Shor-broken | signature | 9 | 49 | ML-DSA, SLH-DSA, FN-DSA |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 2 | 17 | lattice-based or hash-based confidential-transfer schemes (research) |
| secp256k1 key generation / tweaking (incl. BIP32 derivation) | 🔴 Shor-broken | key-management | 1 | 7 | PQ HD derivation (research) |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 8 | 25 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 1 | 5 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 3 | 2 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 1 | 1 | — |
| SipHash | ⚪ Non-security | dos-protection | 3 | 1 | — |

**Notes**

- *Key-evolving signatures built on Ed25519 (Sum KES, operational certificates):* Forward security protects past periods against key theft, not against Shor: the KES verification key is published in the operational certificate, so a quantum attacker can sign current periods.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 1979 |
| vendored-crypto-library | 873 |
| test | 393 |
| wallet | 198 |
| bench | 160 |
| other | 59 |
| p2p-transport | 35 |

## Call sites to migrate (top 40 of 317, by layer priority)

- `cardano-base/cardano-crypto-praos/testlib/Test/Crypto/VRF.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 9, 16, 17, 18, 19, 20, 50, 51, 52, 53, 54, 55 …
- `cardano-ledger/libs/cardano-protocol-tpraos/src/Cardano/Protocol/TPraos/Rules/Overlay.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 25, 97, 98, 99, 101, 102, 103, 104, 105, 106, 107, 108 …
- `cardano-base/cardano-crypto-class/src/Cardano/Crypto/EllipticCurve/BLS12_381/Internal.hs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 13, 197, 724, 726, 727, 728, 730, 732, 737, 739, 741, 743 …
- `cardano-ledger/libs/cardano-protocol-tpraos/testlib/Test/Cardano/Protocol/Crypto/VRF/Fake.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 15, 17, 18, 19, 27, 28, 29, 30, 31, 32, 33, 63 …
- `cardano-base/cardano-crypto-praos/src/Cardano/Crypto/VRF/Praos.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 16, 18, 21, 22, 23, 24, 50, 51, 52, 72, 73, 202 …
- `cardano-ledger/eras/shelley/impl/testlib/Test/Cardano/Ledger/Shelley/Imp/PoolSpec.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 52, 128, 138, 150, 191, 200, 216, 232, 236, 245, 247, 253 …
- `cardano-base/cardano-crypto-praos/src/Cardano/Crypto/VRF/PraosBatchCompat.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 18, 20, 37, 38, 39, 40, 64, 65, 66, 84, 216, 217 …
- `cardano-ledger/eras/dijkstra/impl/testlib/Test/Cardano/Ledger/Dijkstra/Imp/PoolSpec.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 142, 144, 154, 158, 161, 167, 169, 175, 178, 181, 185, 189 …
- `ouroboros-consensus/ouroboros-consensus-protocol/src/ouroboros-consensus-protocol/Ouroboros/Consensus/Protocol/PolyPraos.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 68, 82, 90, 115, 116, 117, 118, 193, 221, 222, 262, 270 …
- `ouroboros-consensus/ouroboros-consensus/src/ouroboros-consensus/Ouroboros/Consensus/Peras/Crypto/BLS.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 21, 22, 60, 61, 66, 160, 164, 212, 213, 214, 216, 217 …
- `cardano-ledger/libs/cardano-protocol/src/Cardano/Protocol/Praos/VRF.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 12, 13, 14, 15, 34, 35, 36, 42, 56, 60, 61, 64 …
- `ouroboros-consensus/ouroboros-consensus/src/unstable-mock-block/Ouroboros/Consensus/Mock/Protocol/Praos.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 60, 61, 62, 185, 186, 334, 337, 339, 345, 346, 355, 368 …
- `cardano-base/cardano-crypto-class/src/Cardano/Crypto/DSIGN/EcdsaSecp256k1.hs` · Ed25519 signatures · consensus · lines 33, 34, 35, 47, 48, 50, 54, 55, 158, 163, 168, 182 …
- `cardano-base/cardano-crypto-class/src/Cardano/Crypto/DSIGN/SchnorrSecp256k1.hs` · BIP340 Schnorr over secp256k1 · consensus · lines 23, 24, 96, 98, 99, 100, 101, 106, 107, 111, 112, 125 …
- `cardano-ledger/libs/cardano-protocol-tpraos/testlib/Test/Cardano/Protocol/TPraos/Create.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 19, 22, 25, 30, 68, 69, 74, 80, 128, 129, 130, 142 …
- `ouroboros-consensus/ouroboros-consensus/src/ouroboros-consensus/Ouroboros/Consensus/Committee/WFALS.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 84, 85, 90, 203, 226, 246, 259, 266, 369, 381, 382, 392 …
- `cardano-base/cardano-crypto-class/src/Cardano/Crypto/DSIGN/SchnorrSecp256k1.hs` · Ed25519 signatures · consensus · lines 25, 26, 27, 40, 42, 45, 49, 50, 101, 106, 111, 133 …
- `cardano-ledger/eras/byron/crypto/src/Cardano/Crypto/Orphans.hs` · Ed25519 signatures · consensus · lines 20, 41, 44, 48, 50, 53, 56, 60, 62, 65, 69, 72 …
- `cardano-ledger/libs/cardano-ledger-binary/src/Cardano/Ledger/Binary/Decoding/DecCBOR.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 40, 41, 42, 43, 44, 45, 46, 47, 49, 50, 51, 580 …
- `cardano-base/cardano-crypto-class/src/Cardano/Crypto/DSIGN/EcdsaSecp256k1.hs` · ECDSA over secp256k1 · consensus · lines 27, 32, 153, 155, 156, 157, 158, 163, 168, 182, 195, 204 …
- `ouroboros-consensus/ouroboros-consensus/src/ouroboros-consensus/Ouroboros/Consensus/Committee/Crypto.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 19, 20, 21, 25, 93, 94, 95, 98, 101, 102, 107, 109 …
- `cardano-ledger/libs/cardano-ledger-core/src/Cardano/Ledger/State/CertState.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 49, 52, 53, 54, 249, 277, 280, 285, 292, 514, 515, 522 …
- `cardano-ledger/libs/cardano-protocol/src/Cardano/Protocol/TPraos/OCert.hs` · Key-evolving signatures built on Ed25519 (Sum KES, operational certificates) · consensus · lines 11, 12, 13, 14, 62, 69, 74, 84, 91, 95, 96, 98 …
- `ouroboros-consensus/ouroboros-consensus-protocol/src/ouroboros-consensus-protocol/Ouroboros/Consensus/Protocol/TPraos.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 48, 54, 130, 131, 133, 164, 274, 275, 276, 371, 382, 391 …
- `cardano-ledger/eras/dijkstra/impl/testlib/Test/Cardano/Ledger/Dijkstra/Imp/SubPoolSpec.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 73, 94, 132, 161, 186, 196, 210, 212, 221, 227, 233, 251 …
- `cardano-ledger/eras/shelley/test-suite/src/Test/Cardano/Ledger/Shelley/Utils.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 16, 26, 50, 51, 52, 53, 55, 57, 59, 65, 94, 175 …
- `cardano-ledger/libs/cardano-ledger-canonical-state/src/Cardano/Ledger/CanonicalState/Namespace/EntitiesStakePools/VRFKeyHashes/V0.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 16, 17, 18, 24, 25, 26, 27, 47, 48, 52, 53, 58 …
- `ouroboros-consensus/ouroboros-consensus-protocol/src/unstable-protocol-testlib/Test/Ouroboros/Consensus/Protocol/Praos/Header.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 41, 42, 43, 45, 46, 47, 77, 78, 79, 196, 198, 312 …
- `ouroboros-consensus/ouroboros-consensus-protocol/src/ouroboros-consensus-protocol/Ouroboros/Consensus/Protocol/Praos/Common.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 30, 41, 42, 49, 100, 106, 110, 111, 116, 117, 133, 139 …
- `cardano-ledger/libs/cardano-ledger-binary/src/Cardano/Ledger/Binary/Encoding/EncCBOR.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 44, 45, 46, 47, 48, 49, 50, 52, 53, 54, 394, 397 …
- `ouroboros-consensus/ouroboros-consensus-cardano/src/byron/Ouroboros/Consensus/Byron/Crypto/DSIGN.hs` · Ed25519 signatures · consensus · lines 14, 15, 16, 49, 54, 78, 80, 82, 84, 86, 88, 90 …
- `cardano-ledger/libs/cardano-ledger-binary/src/Cardano/Ledger/Binary/Crypto.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 23, 24, 25, 26, 27, 28, 33, 119, 120, 124, 125, 129 …
- `cardano-ledger/libs/cardano-protocol-tpraos/testlib/Test/Cardano/Protocol/TPraos/Examples.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 24, 35, 66, 136, 137, 170, 192, 197, 198, 200, 201, 212 …
- `cardano-ledger/eras/shelley/impl/src/Cardano/Ledger/Shelley/Rules/Pool.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 41, 98, 102, 158, 195, 213, 254, 255, 256, 257, 258, 267 …
- `ouroboros-consensus/ouroboros-consensus-cardano/src/unstable-shelley-testlib/Test/ThreadNet/Infra/Shelley.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 56, 57, 58, 59, 60, 75, 113, 180, 225, 245, 260, 266 …
- `ouroboros-consensus/ouroboros-consensus-protocol/src/ouroboros-consensus-protocol/Ouroboros/Consensus/Protocol/PolyPraos.hs` · Key-evolving signatures built on Ed25519 (Sum KES, operational certificates) · consensus · lines 127, 129, 130, 132, 192, 225, 473, 477, 487, 488, 734, 1067 …
- `cardano-ledger/eras/conway/impl/testlib/Test/Cardano/Ledger/Conway/Imp/HardForkSpec.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 28, 31, 33, 35, 42, 46, 50, 52, 54, 57, 65, 71 …
- `ouroboros-consensus/ouroboros-consensus/src/ouroboros-consensus/Ouroboros/Consensus/Committee/Crypto/BLS.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 48, 51, 80, 89, 219, 220, 322, 340, 341, 342, 343, 344 …
- `cardano-ledger/libs/cardano-ledger-core/src/Cardano/Ledger/Hashes.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 60, 61, 62, 63, 102, 211, 212, 213, 214, 217, 218, 233 …
- `cardano-ledger/eras/dijkstra/impl/src/Cardano/Ledger/Dijkstra/Rules/Pool.hs` · Elliptic-curve VRF (ECVRF) · consensus · lines 73, 77, 103, 131, 157, 214, 264, 265, 281, 295, 297, 298 …

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Spend authorisation in a UTXO / script model** (found in: HD wallet keys (BIP32-Ed25519), Peras / Leios voting crypto (in development), Smart-contract crypto builtins (secp256k1 ECDSA/Schnorr, BLS12-381, Ed25519))
  - [Bitcoin Cash: Hash-based vaults in script today, PQ signature opcodes proposed](../../docs/playbook.md#bch-quantumroot) (live on mainnet)
  - [Pearl: An XMSS signature opcode inside P2MR script trees from genesis](../../docs/playbook.md#pearl-xmss-opcode) (live on mainnet)
- **Validator block and vote signatures** (found in: Praos block production (VRF leader election, KES block signatures, operational certificates))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: Peras / Leios voting crypto (in development), Praos block production (VRF leader election, KES block signatures, operational certificates), Smart-contract crypto builtins (secp256k1 ECDSA/Schnorr, BLS12-381, Ed25519))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Shielded and confidential transactions** (found in: Praos block production (VRF leader election, KES block signatures, operational certificates))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
