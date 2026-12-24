# Post-quantum crypto inventory: Polkadot SDK (Polkadot relay chain, Substrate, Cumulus)

- **Revision:** `e7a14dc004d2ad9e4be2faea85d134503c3b04cf`
- **Profile:** polkadot-sdk
- **Source files scanned:** 5324
- **Findings:** 721 total, 519 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 12 | 341 | 2736 |
| 🟢 Quantum-safe | 4 | 62 | 187 |
| ⚪ Non-security | 1 | 1 | 0 |

## PQ readiness: 48/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| migration plan: proposal | +8 |

Migration plan reference: https://www.parity.io/blog/preparing-polkadot-for-the-post-quantum-era

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Account signatures (Sr25519, Ed25519, ECDSA)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, Elliptic-curve VRF (ECVRF), Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas), KZG polynomial commitments, MuSig2 multisignatures (secp256k1), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Pedersen commitments and Bulletproofs (confidential amounts), Sr25519 (Schnorrkel, Schnorr over Ristretto25519), Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), X25519 / Curve25519 (key exchange, curve operations) | 135 | Account IDs are the 32-byte public key itself (Sr25519/Ed25519), so keys are exposed from creation. A quantum attacker could sign extrinsics for any such account. | Web3 Foundation's PQ roadmap replaces signature and VRF primitives at the consensus and account layers; a draft Fellowship RFC adds host calls for FN-DSA/ML-DSA and hybrid post-quantum accounts. |
| **BABE/SASSAFRAS block production, GRANDPA finality, BEEFY** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, Elliptic-curve VRF (ECVRF), Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 33 | BABE leader election uses an Sr25519 VRF; GRANDPA votes are Ed25519; BEEFY commitments for bridges are signed with secp256k1 ECDSA. Forged VRF outputs or votes could take over block production or finality, and forged BEEFY signatures would mislead bridges. | PQ VRF and signature replacements per the W3F roadmap; needs a coordinated runtime and client upgrade. |
| **Parachain backing, availability, approvals and disputes** | consensus | Elliptic-curve VRF (ECVRF), Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 34 | Validators sign backing statements and availability bitfields, and approval assignments use VRFs. Forging them could get invalid parachain blocks approved. | Follows the validator key and VRF migration. |
| **Bridges (Snowbridge Ethereum light client with BLS, BEEFY)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures, Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 22 | Snowbridge verifies Ethereum sync-committee BLS signatures on Polkadot, and Ethereum verifies BEEFY ECDSA signatures. Both directions inherit classical exposure. | Snowbridge's Ethereum light client follows sync committees, which Ethereum's post-quantum consensus draft (EIP-8530) removes, so it will need another proof that Ethereum blocks are final; the other direction waits for Polkadot's BEEFY replacement. |
| **Cumulus (parachain collators and system parachains)** | consensus | Ed25519 signatures, Elliptic-curve VRF (ECVRF), NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Sr25519 (Schnorrkel, Schnorr over Ristretto25519), Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 40 | Collators and system chains (Asset Hub) use the same account and session keys. | Follows the relay-chain migration. |
| **libp2p networking (Ed25519 peer IDs, Noise)** | p2p-transport | ECDSA over secp256k1, Ed25519 signatures, Elliptic-curve VRF (ECVRF), Sr25519 (Schnorrkel, Schnorr over Ristretto25519), X25519 / Curve25519 (key exchange, curve operations) | 35 | Peer IDs are Ed25519 keys and sessions use Noise (X25519); identities could be forged and traffic decrypted later. | PQ peer identities and hybrid handshakes. |

## What users can do now

- Use proxy or multisig set-ups that can be re-pointed to new keys when hybrid PQ accounts arrive.
- Treat bridged assets as carrying the exposure of both chains' bridge signatures.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Sr25519 (Schnorrkel, Schnorr over Ristretto25519) | 🔴 Shor-broken | signature | 231 | 1494 | ML-DSA, SLH-DSA, FN-DSA |
| Ed25519 signatures | 🔴 Shor-broken | signature | 93 | 565 | ML-DSA, SLH-DSA, FN-DSA |
| Elliptic-curve VRF (ECVRF) | 🔴 Shor-broken | consensus-randomness | 66 | 414 | PQ VRF (research) |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 31 | 155 | ML-DSA, SLH-DSA, FN-DSA |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 12 | 49 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| MuSig2 multisignatures (secp256k1) | 🔴 Shor-broken | signature | 1 | 18 | threshold/multi-sig PQ schemes (research), SLH-DSA k-of-n |
| Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas) | 🔴 Shor-broken | privacy | 4 | 16 | STARK/FRI-based shielded protocols |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 5 | 14 | ML-DSA, ML-KEM |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 6 | 11 | X25519MLKEM768 hybrid, ML-KEM |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 2 | 0 | lattice-based or hash-based confidential-transfer schemes (research) |
| Pedersen commitments and Bulletproofs (confidential amounts) | 🔴 Shor-broken | privacy | 2 | 0 | lattice-based commitments, STARK range proofs (research) |
| KZG polynomial commitments | 🔴 Shor-broken | data-availability | 1 | 0 | FRI / hash-based commitments |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 44 | 134 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 8 | 23 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 8 | 20 | — |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 4 | 10 | — |
| SipHash | ⚪ Non-security | dos-protection | 1 | 0 | — |

**Notes**

- *Halo2 proofs over the Pallas/Vesta cycle (Orchard, RedPallas):* Halo2 uses inner-product-argument commitments over Pallas/Vesta (no trusted setup, but discrete-log based). Shor breaks proof soundness and RedPallas spend-authorisation signatures.
- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *Pedersen commitments and Bulletproofs (confidential amounts):* Binding of Pedersen commitments rests on discrete log. A Shor-capable attacker could open commitments to other values and forge range proofs, creating hidden inflation, and could analyse recorded history.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 2099 |
| test | 695 |
| other | 335 |
| p2p-transport | 268 |
| bench | 97 |
| example | 36 |
| rpc-api | 34 |

## Call sites to migrate (top 40 of 395, by layer priority)

- `polkadot/node/core/approval-voting/src/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 49, 389, 392, 403, 411, 509, 511, 619, 855, 893, 999, 1646 …
- `polkadot/runtime/parachains/src/inclusion/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 46, 113, 136, 246, 252, 733, 734, 735, 736, 737, 741, 919 …
- `substrate/client/consensus/grandpa/src/tests.rs` · Ed25519 signatures · consensus · lines 43, 283, 287, 290, 306, 364, 408, 439, 468, 543, 545, 547 …
- `substrate/frame/bulletin/hop-promotion/src/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 40, 46, 51, 52, 81, 94, 119, 120, 187, 206, 219, 233 …
- `substrate/primitives/keystore/src/testing.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 30, 148, 149, 152, 156, 157, 160, 163, 165, 166, 169, 172 …
- `polkadot/runtime/parachains/src/scheduler/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 28, 140, 141, 142, 143, 144, 145, 146, 208, 209, 210, 323 …
- `substrate/primitives/keystore/src/testing.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 22, 23, 239, 240, 241, 244, 245, 249, 250, 253, 254, 257 …
- `polkadot/runtime/parachains/src/paras_inherent/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 3326, 3343, 3344, 3345, 3346, 3349, 3607, 3608, 3609, 3610, 3611, 3612 …
- `polkadot/node/core/approval-voting/src/criteria.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 26, 41, 70, 73, 82, 84, 96, 148, 149, 150, 156, 176 …
- `substrate/frame/identity/src/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 34, 1181, 1182, 1184, 1220, 1221, 1223, 1278, 1279, 1281, 1328, 1329 …
- `substrate/primitives/keystore/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 33, 68, 74, 78, 88, 91, 93, 102, 105, 106, 107, 116 …
- `substrate/primitives/io/src/relay_chain.rs` · ECDSA over secp256k1 · consensus · lines 1097, 1113, 1128, 1130, 1145, 1147, 1164, 1166, 1169, 1181, 1183, 1185 …
- `substrate/client/keystore/src/local.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 25, 189, 190, 196, 200, 201, 204, 207, 209, 210, 213, 216 …
- `substrate/primitives/keystore/src/lib.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 27, 28, 195, 196, 202, 203, 207, 217, 218, 221, 223, 232 …
- `polkadot/node/core/approval-voting/src/tests.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 26, 64, 238, 254, 389, 667, 699, 839, 840, 1157, 2051, 2116 …
- `substrate/client/keystore/src/local.rs` · Ed25519 signatures · consensus · lines 25, 231, 232, 238, 242, 243, 246, 249, 251, 252, 655, 684 …
- `substrate/primitives/io/src/relay_chain.rs` · Ed25519 signatures · consensus · lines 37, 858, 861, 864, 873, 877, 881, 882, 889, 892, 894, 897 …
- `polkadot/node/core/candidate-validation/src/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 46, 47, 121, 193, 263, 317, 383, 519, 755, 1045, 1095, 1300 …
- `substrate/client/keystore/src/local.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 36, 37, 293, 294, 295, 301, 305, 306, 309, 312, 314, 315 …
- `polkadot/node/core/approval-voting/src/criteria.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 41, 271, 272, 306, 378, 459, 576, 578, 582, 586, 592, 597 …
- `cumulus/pallets/aura-ext/src/test.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 32, 35, 126, 575, 638, 663, 665, 680, 682, 703, 704, 705 …
- `substrate/primitives/core/src/bandersnatch.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 35, 57, 60, 67, 121, 150, 171, 176, 183, 191, 206, 294 …
- `substrate/primitives/core/src/sr25519.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 32, 33, 44, 61, 63, 66, 138, 144, 145, 155, 157, 178 …
- `substrate/primitives/io/src/relay_chain.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 41, 963, 964, 966, 968, 985, 987, 989, 991, 1037, 1040, 1043 …
- `substrate/primitives/statement-store/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 266, 268, 269, 307, 333, 495, 498, 516, 519, 590, 592, 593 …
- `substrate/primitives/runtime/src/lib.rs` · Ed25519 signatures · consensus · lines 77, 272, 281, 282, 283, 287, 290, 339, 356, 368, 375, 387 …
- `substrate/primitives/runtime/src/lib.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 79, 274, 298, 299, 300, 304, 307, 341, 357, 376, 388, 422 …
- `substrate/primitives/runtime/src/traits/mod.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 98, 142, 143, 145, 146, 2550, 2593, 2595, 2707, 2708, 2729, 2730 …
- `cumulus/parachains/runtimes/bulletin/bulletin-westend/src/genesis_config_presets.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 24, 84, 85, 86, 89, 90, 91, 94, 98, 100, 102, 107 …
- `substrate/frame/nfts/src/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 3775, 3776, 3788, 3796, 3805, 3806, 3818, 3905, 3941, 3964, 3980, 3981 …
- `substrate/primitives/runtime/src/traits/mod.rs` · Ed25519 signatures · consensus · lines 91, 134, 135, 137, 138, 2548, 2702, 2703, 2734, 2735, 2736, 2748 …
- `polkadot/runtime/parachains/src/paras/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 24, 37, 38, 39, 40, 41, 42, 47, 48, 49, 50, 51 …
- `substrate/primitives/keystore/src/lib.rs` · Ed25519 signatures · consensus · lines 33, 124, 130, 134, 144, 147, 149, 420, 421, 423, 495, 496 …
- `substrate/primitives/statement-store/src/lib.rs` · Ed25519 signatures · consensus · lines 275, 277, 278, 314, 334, 528, 531, 544, 547, 600, 602, 603 …
- `cumulus/parachains/runtimes/assets/asset-hub-westend/src/genesis_config_presets.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 29, 85, 90, 177, 178, 179, 182, 183, 184, 187, 206, 220 …
- `substrate/primitives/core/src/sr25519.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 315, 319, 396, 406, 407, 413, 418, 427, 437, 438, 444, 449 …
- `substrate/primitives/core/src/sr25519.rs` · MuSig2 multisignatures (secp256k1) · consensus · lines 523, 524, 526, 527, 529, 530, 532, 533, 535, 536, 538, 539 …
- `polkadot/runtime/parachains/src/shared/tests.rs` · Sr25519 (Schnorrkel, Schnorr over Ristretto25519) · consensus · lines 26, 455, 456, 457, 458, 459, 473, 474, 475, 476, 477, 499 …
- `substrate/client/consensus/grandpa/src/justification.rs` · Ed25519 signatures · consensus · lines 378, 379, 415, 419, 447, 453, 479, 500, 501, 504, 510, 558 …
- `polkadot/node/primitives/src/approval/mod.rs` · Elliptic-curve VRF (ECVRF) · consensus · lines 44, 47, 50, 64, 83, 97, 103, 115, 132, 141, 149, 179 …

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Account signatures (Sr25519, Ed25519, ECDSA), Bridges (Snowbridge Ethereum light client with BLS, BEEFY), Cumulus (parachain collators and system parachains))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: BABE/SASSAFRAS block production, GRANDPA finality, BEEFY)
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: Account signatures (Sr25519, Ed25519, ECDSA), BABE/SASSAFRAS block production, GRANDPA finality, BEEFY, Bridges (Snowbridge Ethereum light client with BLS, BEEFY))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Account signatures (Sr25519, Ed25519, ECDSA))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
