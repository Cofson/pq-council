# Post-quantum crypto inventory: Agave (Solana validator)

- **Revision:** `f38fae587587ac14bff370ee8dd7155e4ebfa56b`
- **Profile:** agave
- **Source files scanned:** 1299
- **Findings:** 381 total, 312 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 7 | 233 | 2478 |
| 🟢 Quantum-safe | 3 | 15 | 191 |

## PQ readiness: 51/100 (grade C)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| mitigation: An optional hash-based (Winternitz) vault program lets users hold funds behind one-time PQ signatures today | +3 |
| migration plan: proposal | +8 |

Migration plan reference: https://solana.com/news/solana-is-going-post-quantum

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Transaction signature verification (Ed25519)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 33 | A Solana account address is its Ed25519 public key, so every account's key is public from the moment the address exists, even before it has signed anything. A Shor-capable attacker could sign for any Ed25519-controlled account. Program-derived addresses have no private key, but the authorities that control them usually do. | The Solana Foundation's December 2026 plan lets users pre-register recovery keys under several post-quantum signature schemes, so the network can stop accepting a scheme that breaks; post-quantum asset security on mainnet is targeted for March 31, 2027. Anza and Firedancer have Falcon implementations, and Falcon-512 already verifies inside a program. Until then, optional Winternitz vault programs give hash-based protection (check that the vault signs with a checksum); only their upgrade authority stays classical. |
| **Consensus votes and certificates (Alpenglow BLS, vote program)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures | 42 | Alpenglow certificates aggregate validator BLS signatures; legacy TowerBFT votes are Ed25519-signed transactions. Forged votes or certificates could finalise conflicting blocks. | Anza's Quantumglow proposal (July 2026) replaces BLS votes with Ax, a hash-based XMSS-style signature, and drops aggregation: certificates become local events at each node, and a single-signer "approval" message replaces certificate broadcast. It needs a consensus change in both Agave and Firedancer; no date is set. |
| **Block propagation (Turbine shreds signed by the leader)** | consensus | Ed25519 signatures | 10 | Shreds carry the leader's Ed25519 signature over a Merkle root. A forged leader signature lets an attacker inject fake shreds during its slots. | PQ leader signatures on shred Merkle roots (one signature per batch keeps the cost bounded). |
| **Signature precompiles and curve syscalls (Ed25519, secp256k1, secp256r1, BN254, BLS12-381, Curve25519)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), X25519 / Curve25519 (key exchange, curve operations) | 26 | On-chain programs verify Ed25519, secp256k1 (Ethereum-style bridges) and secp256r1 (passkeys) signatures through precompiles, and do ZK and pairing maths through BN254, BLS12-381 and Curve25519 syscalls. Programs inherit these weaknesses. | No post-quantum syscall is planned for now: a Falcon syscall (SIMD-0461) was closed until there is more demand, and Falcon-512 already verifies inside a program at about 170,000 to 183,000 compute units (those libraries are not audited). Bridges, wallets and ZK programs still have to migrate their own verifiers. |
| **Confidential balances (ZK ElGamal proof program)** | wallet | Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 1 | Confidential transfers encrypt amounts with twisted ElGamal over Ristretto and prove validity with Sigma proofs. Recorded ciphertexts could be decrypted later, and proof soundness could break, which would allow minting hidden balances. | PQ confidential-transfer scheme (research); until then treat confidential amounts as temporarily private. |
| **Validator pipeline (banking, replay, ledger, snapshots)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 53 | Code that moves signed transactions, votes and shreds through the validator. It mostly handles signatures produced and checked by the components above, so it changes when they change. | Follows the signature and vote migrations. |
| **Gossip (CRDS values signed by node identity)** | p2p-transport | Ed25519 signatures | 12 | Cluster state such as contact info, votes and epoch slots is signed with Ed25519 node identities. Forged entries enable eclipse attacks and misdirected traffic. | PQ node identity signatures, negotiated alongside Ed25519. |
| **QUIC/TLS transport (TPU, repair, Turbine over QUIC)** | p2p-transport | Ed25519 signatures, X25519 / Curve25519 (key exchange, curve operations) | 8 | TLS certificates carry Ed25519 node identities, and the crypto provider is explicitly restricted to X25519 key exchange (tls-utils), which rules out hybrid X25519MLKEM768. Recorded traffic is exposed to harvest-now-decrypt-later. | Allow the X25519MLKEM768 hybrid group in the rustls provider (available in current rustls releases), then PQ identity certificates. |
| **Key generation, CLI and hardware wallets** | wallet | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures, Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 33 | Ed25519 keypairs (BIP39 / SLIP-10 derivation) for every user and validator. | PQ key types once the protocol supports them. |
| **Accounts lattice hash and Proof of History** | node-integrity | — | 3 | Accounts state is committed with a lattice-based homomorphic hash and PoH is a SHA-256 chain; neither is broken by Shor. | No change required. |

## What users can do now

- Keep large holdings under programs that support hash-based signatures, once audited ones exist.
- Prefer programs whose upgrade authority is held by a multisig with a documented PQ plan, or is frozen.
- Check whether the bridges and smart wallets you use depend on secp256k1/secp256r1 verification and have a PQ plan.
- Do not rely on confidential balances for long-term privacy.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Ed25519 signatures | 🔴 Shor-broken | signature | 162 | 1262 | ML-DSA, SLH-DSA, FN-DSA |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 65 | 460 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 12 | 288 | hash-based proof systems (STARK/FRI) |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 19 | 229 | lattice-based or hash-based confidential-transfer schemes (research) |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 6 | 113 | X25519MLKEM768 hybrid, ML-KEM |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 15 | 69 | ML-DSA, SLH-DSA, FN-DSA |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 16 | 57 | ML-DSA, ML-KEM |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 13 | 184 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 1 | 5 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 3 | 2 | — |

**Notes**

- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.
- *BN254 / alt_bn128 pairing (EVM precompiles, Groth16):* Weak even without a quantum computer: the IRTF CFRG draft on pairing-friendly curves puts BN254 at about 100 bits instead of 128, and on December 6, 2026 the Ethereum Foundation said it should be treated as insecure against classical attackers too, so forged proofs against Groth16 or PLONK verifiers on this curve are a present risk. Ethereum L1 itself is not at risk.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 1814 |
| wallet | 478 |
| test | 412 |
| bench | 129 |
| p2p-transport | 102 |
| other | 84 |
| example | 1 |

## Call sites to migrate (top 40 of 286, by layer priority)

- `feature-set/src/lib.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 25, 26, 31, 41, 52, 53, 56, 106, 107, 108, 116, 117 …
- `programs/sbf/rust/alt_bn128/src/lib.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 4, 5, 6, 7, 8, 14, 16, 40, 64, 86, 104, 123 …
- `runtime/src/bank/tests.rs` · Ed25519 signatures · consensus · lines 95, 752, 918, 963, 1118, 1384, 1429, 1430, 1431, 1760, 1784, 1827 …
- `syscalls/src/lib.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 1037, 1040, 1049, 1055, 1065, 1068, 1077, 1083, 1148, 1151, 1158, 1164 …
- `syscalls/src/lib.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 320, 321, 473, 474, 475, 497, 498, 499, 2222, 2223, 2233, 2234 …
- `votor-transport/src/endpoint.rs` · Ed25519 signatures · consensus · lines 709, 710, 734, 735, 758, 759, 760, 805, 809, 824, 852, 856 …
- `syscalls/src/lib.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 990, 1022, 1025, 1031, 1269, 1365, 1370, 1372, 1374, 1378, 1389, 1394 …
- `ledger/src/blockstore_processor.rs` · Ed25519 signatures · consensus · lines 2151, 2606, 2667, 2668, 2701, 2702, 2703, 2759, 2760, 2761, 2762, 3031 …
- `syscalls/src/lib.rs` · X25519 / Curve25519 (key exchange, curve operations) · consensus · lines 990, 1007, 1022, 1267, 1289, 1313, 1337, 1365, 1389, 1415, 1749, 1776 …
- `compute-budget/src/compute_budget.rs` · X25519 / Curve25519 (key exchange, curve operations) · consensus · lines 54, 56, 58, 60, 63, 66, 68, 70, 72, 74, 77, 80 …
- `precompiles/src/ed25519.rs` · Ed25519 signatures · consensus · lines 5, 39, 155, 180, 188, 212, 227, 229, 236, 238, 245, 247 …
- `compute-budget/src/compute_budget.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 128, 130, 132, 134, 136, 138, 140, 142, 144, 146, 148, 150 …
- `core/src/banking_stage/transaction_scheduler/greedy_scheduler.rs` · Ed25519 signatures · consensus · lines 458, 495, 517, 531, 532, 548, 549, 564, 565, 591, 594, 652 …
- `votor/src/consensus_pool.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 13, 26, 49, 117, 575, 582, 583, 584, 724, 783, 1117, 1226 …
- `core/src/repair/serve_repair.rs` · Ed25519 signatures · consensus · lines 1871, 1951, 1960, 1979, 2010, 2049, 2050, 2109, 2310, 2311, 2316, 2480 …
- `compute-budget/src/compute_budget.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 89, 91, 93, 95, 98, 99, 120, 122, 124, 126, 226, 227 …
- `ledger/src/blockstore/tests.rs` · Ed25519 signatures · consensus · lines 53, 98, 132, 189, 211, 309, 1743, 1826, 2267, 2852, 3271, 4349 …
- `runtime/src/epoch_stakes.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 8, 9, 30, 36, 47, 51, 60, 61, 63, 70, 87, 97 …
- `svm/src/account_loader.rs` · Ed25519 signatures · consensus · lines 795, 851, 889, 929, 968, 1009, 1098, 1126, 1460, 1514, 1515, 1558 …
- `runtime/src/snapshot_bank_utils.rs` · Ed25519 signatures · consensus · lines 1075, 1076, 1077, 1169, 1170, 1171, 1172, 1173, 1290, 1291, 1292, 1293 …
- `bls-cert-verify/src/cert_verify.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 10, 11, 13, 25, 78, 149, 164, 181, 184, 246, 261, 262 …
- `ledger/src/shredder.rs` · Ed25519 signatures · consensus · lines 298, 314, 315, 392, 402, 403, 429, 435, 436, 464, 470, 471 …
- `program-runtime/src/execution_budget.rs` · X25519 / Curve25519 (key exchange, curve operations) · consensus · lines 117, 119, 121, 123, 126, 129, 131, 133, 135, 137, 140, 143 …
- `program-runtime/src/execution_budget.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 189, 191, 193, 195, 197, 199, 201, 203, 205, 207, 209, 211 …
- `programs/sbf/rust/alt_bn128_compression/src/lib.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 4, 5, 6, 7, 13, 30, 31, 36, 53, 54, 59, 82 …
- `compute-budget/src/compute_budget.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 68, 70, 72, 74, 77, 80, 216, 217, 218, 219, 220, 221 …
- `program-runtime/src/execution_budget.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 150, 152, 154, 156, 159, 160, 181, 183, 185, 187, 257, 258 …
- `votor/src/consensus_pool_service.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 23, 699, 708, 709, 710, 835, 891, 974, 1022, 1071, 1109, 1148 …
- `feature-set/src/lib.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 45, 46, 138, 139, 326, 327, 394, 395, 528, 1205, 1331, 1335 …
- `ledger/src/shred/merkle.rs` · Ed25519 signatures · consensus · lines 1359, 1391, 1743, 1832, 1882, 1960, 1981, 2102, 2129, 2161, 2289, 2335 …
- `programs/sbf/rust/curve25519/src/lib.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 4, 48, 53, 58, 59, 61, 63, 64, 67, 69, 70, 71 …
- `core/src/replay_stage/tests.rs` · Ed25519 signatures · consensus · lines 239, 326, 359, 395, 432, 712, 713, 714, 715, 746, 836, 900 …
- `entry/src/block_component.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 126, 127, 147, 262, 263, 275, 283, 288, 300, 312, 319, 320 …
- `builtins/src/lib.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 93, 94, 95, 96, 103, 104, 105, 106, 107, 253, 273, 289 …
- `program-runtime/src/invoke_context.rs` · Ed25519 signatures · consensus · lines 1169, 1173, 1708, 1828, 2577, 2586, 2587, 2588, 2596, 2618, 2619, 2632 …
- `programs/sbf/c/src/poseidon/poseidon.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 24, 48, 75, 97, 120, 144, 169, 193, 218, 243, 269, 295 …
- `programs/sbf/rust/poseidon/src/lib.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 14, 28, 50, 60, 73, 86, 99, 112, 125, 138, 153, 168 …
- `svm-feature-set/src/lib.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 11, 12, 22, 23, 30, 31, 34, 62, 63, 73, 74, 81 …
- `precompiles/src/secp256r1.rs` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 11, 174, 175, 360, 376, 411, 427, 467, 486, 522, 533, 549 …
- `programs/sbf/c/inc/sol/alt_bn128_compression.h` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 15, 20, 25, 30, 35, 40, 45, 50, 63, 70, 76, 82 …

## Value behind already-revealed keys

A Solana address is the Ed25519 public key itself, so every account that holds value is exposed from the moment it receives funds.

Published estimates (PQ Council does not measure this; scopes differ, so the numbers do too):

| Estimate | What is counted | Data | Source |
|---|---|---|---|
| 100% of SOL in key-controlled accounts (structural) | Follows from the address format rather than from counting; program derived accounts have no private key and are governed by their program. | not applicable | [Project Eleven: The Quantum Threat to Blockchains, 2026 report](https://blog.projecteleven.com/posts/the-quantum-threat-to-blockchains---2026-report) |

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Transaction signatures in an account model** (found in: Block propagation (Turbine shreds signed by the leader), Key generation, CLI and hardware wallets, Signature precompiles and curve syscalls (Ed25519, secp256k1, secp256r1, BN254, BLS12-381, Curve25519))
  - [Algorand: Falcon accounts, first through logic signatures, then native](../../docs/playbook.md#algorand-falcon) (live on mainnet)
  - [NEAR: ML-DSA-65 access keys added to existing accounts](../../docs/playbook.md#near-ml-dsa-access-keys) (live on mainnet)
- **Validator block and vote signatures** (found in: Consensus votes and certificates (Alpenglow BLS, vote program), Validator pipeline (banking, replay, ledger, snapshots))
  - [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](../../docs/playbook.md#canton-ml-dsa) (released in software)
  - [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](../../docs/playbook.md#cosmos-ml-dsa) (released in software)
- **Aggregated consensus signatures (BLS)** (found in: Consensus votes and certificates (Alpenglow BLS, vote program), Signature precompiles and curve syscalls (Ed25519, secp256k1, secp256r1, BN254, BLS12-381, Curve25519), Transaction signature verification (Ed25519))
  - [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](../../docs/playbook.md#ethereum-hash-based-multisig) (specified)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Signature precompiles and curve syscalls (Ed25519, secp256k1, secp256r1, BN254, BLS12-381, Curve25519))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)
- **Shielded and confidential transactions** (found in: Signature precompiles and curve syscalls (Ed25519, secp256k1, secp256r1, BN254, BLS12-381, Curve25519), Transaction signature verification (Ed25519))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
