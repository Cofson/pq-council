# Post-quantum crypto inventory: Agave (Solana validator)

- **Revision:** `1e809a7adad6b413f70c3e2171ab7a89b4fa9e87`
- **Profile:** agave
- **Source files scanned:** 1298
- **Findings:** 385 total, 318 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 7 | 237 | 2514 |
| 🟢 Quantum-safe | 3 | 15 | 190 |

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
| **Transaction signature verification (Ed25519)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 35 | A Solana account address is its Ed25519 public key, so every account's key is public from the moment the address exists, even before it has signed anything. A Shor-capable attacker could sign for any Ed25519-controlled account. Program-derived addresses have no private key, but the authorities that control them usually do. | Anza and Firedancer have both chosen Falcon as the PQ signature scheme and published initial implementations outside the main client. The Solana Foundation's plan is to adopt it for new wallets and then migrate existing ones when the threat becomes credible. Note the November 2026 structured-lattice research when relying on Falcon alone. Until then, optional Winternitz vault programs give hash-based protection; only their upgrade authority stays classical. |
| **Consensus votes and certificates (Alpenglow BLS, vote program)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures | 41 | Alpenglow certificates aggregate validator BLS signatures; legacy TowerBFT votes are Ed25519-signed transactions. Forged votes or certificates could finalise conflicting blocks. | Hash-based aggregate or threshold signatures for votes; needs a consensus change coordinated across Agave and Firedancer. |
| **Block propagation (Turbine shreds signed by the leader)** | consensus | Ed25519 signatures | 10 | Shreds carry the leader's Ed25519 signature over a Merkle root. A forged leader signature lets an attacker inject fake shreds during its slots. | PQ leader signatures on shred Merkle roots (one signature per batch keeps the cost bounded). |
| **Signature precompiles and curve syscalls (Ed25519, secp256k1, secp256r1, BN254, BLS12-381, Curve25519)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), BN254 / alt_bn128 pairing (EVM precompiles, Groth16), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH, Twisted ElGamal / Ristretto (confidential balances, Sigma proofs), X25519 / Curve25519 (key exchange, curve operations) | 28 | On-chain programs verify Ed25519, secp256k1 (Ethereum-style bridges) and secp256r1 (passkeys) signatures through precompiles, and do ZK and pairing maths through BN254, BLS12-381 and Curve25519 syscalls. Programs inherit these weaknesses. | Add PQ signature and hash-based proof-verification syscalls, then migrate bridges, wallets and ZK programs to them. |
| **Confidential balances (ZK ElGamal proof program)** | wallet | Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 1 | Confidential transfers encrypt amounts with twisted ElGamal over Ristretto and prove validity with Sigma proofs. Recorded ciphertexts could be decrypted later, and proof soundness could break, which would allow minting hidden balances. | PQ confidential-transfer scheme (research); until then treat confidential amounts as temporarily private. |
| **Validator pipeline (banking, replay, ledger, snapshots)** | consensus | BLS signatures (BLS12-381 / BN254 pairings), ECDSA over secp256k1, Ed25519 signatures, NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 54 | Code that moves signed transactions, votes and shreds through the validator. It mostly handles signatures produced and checked by the components above, so it changes when they change. | Follows the signature and vote migrations. |
| **Gossip (CRDS values signed by node identity)** | p2p-transport | Ed25519 signatures | 12 | Cluster state such as contact info, votes and epoch slots is signed with Ed25519 node identities. Forged entries enable eclipse attacks and misdirected traffic. | PQ node identity signatures, negotiated alongside Ed25519. |
| **QUIC/TLS transport (TPU, repair, Turbine over QUIC)** | p2p-transport | Ed25519 signatures, X25519 / Curve25519 (key exchange, curve operations) | 8 | TLS certificates carry Ed25519 node identities, and the crypto provider is explicitly restricted to X25519 key exchange (tls-utils), which rules out hybrid X25519MLKEM768. Recorded traffic is exposed to harvest-now-decrypt-later. | Allow the X25519MLKEM768 hybrid group in the rustls provider (available in current rustls releases), then PQ identity certificates. |
| **Key generation, CLI and hardware wallets** | wallet | BLS signatures (BLS12-381 / BN254 pairings), Ed25519 signatures, Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 32 | Ed25519 keypairs (BIP39 / SLIP-10 derivation) for every user and validator. | PQ key types once the protocol supports them. |
| **Accounts lattice hash and Proof of History** | node-integrity | — | 3 | Accounts state is committed with a lattice-based homomorphic hash and PoH is a SHA-256 chain; neither is broken by Shor. | No change required. |

## What users can do now

- Keep large holdings under programs that support hash-based signatures, once audited ones exist.
- Prefer programs whose upgrade authority is held by a multisig with a documented PQ plan, or is frozen.
- Check whether the bridges and smart wallets you use depend on secp256k1/secp256r1 verification and have a PQ plan.
- Do not rely on confidential balances for long-term privacy.

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| Ed25519 signatures | 🔴 Shor-broken | signature | 163 | 1269 | ML-DSA, SLH-DSA, FN-DSA |
| BLS signatures (BLS12-381 / BN254 pairings) | 🔴 Shor-broken | signature | 69 | 479 | hash-based aggregate signatures (e.g. XMSS-style), SLH-DSA |
| BN254 / alt_bn128 pairing (EVM precompiles, Groth16) | 🔴 Shor-broken | zk-proof | 14 | 309 | hash-based proof systems (STARK/FRI) |
| Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) | 🔴 Shor-broken | privacy | 18 | 218 | lattice-based or hash-based confidential-transfer schemes (research) |
| X25519 / Curve25519 (key exchange, curve operations) | 🔴 Shor-broken | key-exchange | 6 | 113 | X25519MLKEM768 hybrid, ML-KEM |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 15 | 69 | ML-DSA, SLH-DSA, FN-DSA |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 16 | 57 | ML-DSA, ML-KEM |
| Lattice-based homomorphic set hash (LtHash) | 🟢 Quantum-safe | state-commitment | 13 | 183 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 1 | 5 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 3 | 2 | — |

**Notes**

- *Lattice-based homomorphic set hash (LtHash):* Security reduces to a lattice (SIS-style) problem over hash outputs; no Shor-type attack is known.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| consensus | 1860 |
| wallet | 466 |
| test | 407 |
| bench | 129 |
| p2p-transport | 102 |
| other | 86 |
| example | 1 |

## Call sites to migrate (top 40 of 292, by layer priority)

- `feature-set/src/lib.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 25, 26, 34, 44, 55, 56, 59, 106, 107, 108, 121, 122 …
- `ledger/src/blockstore_processor.rs` · Ed25519 signatures · consensus · lines 2563, 2833, 2900, 2953, 2971, 3030, 3435, 3477, 3484, 3517, 3584, 3585 …
- `programs/sbf/rust/alt_bn128/src/lib.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 4, 5, 6, 7, 8, 14, 16, 40, 64, 86, 104, 123 …
- `runtime/src/bank/tests.rs` · Ed25519 signatures · consensus · lines 100, 1049, 1215, 1260, 1415, 1681, 1726, 1727, 1728, 1835, 1836, 2105 …
- `syscalls/src/lib.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 1025, 1028, 1037, 1043, 1053, 1056, 1065, 1071, 1136, 1139, 1146, 1152 …
- `syscalls/src/lib.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 319, 320, 470, 471, 472, 502, 503, 504, 2210, 2211, 2221, 2222 …
- `votor-transport/src/endpoint.rs` · Ed25519 signatures · consensus · lines 709, 710, 734, 735, 758, 759, 760, 805, 809, 824, 852, 856 …
- `syscalls/src/lib.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 978, 1010, 1013, 1019, 1257, 1353, 1358, 1360, 1362, 1366, 1377, 1382 …
- `syscalls/src/lib.rs` · X25519 / Curve25519 (key exchange, curve operations) · consensus · lines 978, 995, 1010, 1255, 1277, 1301, 1325, 1353, 1377, 1403, 1737, 1764 …
- `compute-budget/src/compute_budget.rs` · X25519 / Curve25519 (key exchange, curve operations) · consensus · lines 54, 56, 58, 60, 63, 66, 68, 70, 72, 74, 77, 80 …
- `precompiles/src/ed25519.rs` · Ed25519 signatures · consensus · lines 5, 39, 155, 180, 188, 212, 227, 229, 236, 238, 245, 247 …
- `compute-budget/src/compute_budget.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 128, 130, 132, 134, 136, 138, 140, 142, 144, 146, 148, 150 …
- `votor/src/consensus_pool.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 13, 28, 51, 123, 592, 599, 600, 601, 742, 801, 1135, 1244 …
- `core/src/repair/serve_repair.rs` · Ed25519 signatures · consensus · lines 1871, 1951, 1960, 1979, 2010, 2049, 2050, 2109, 2310, 2311, 2316, 2480 …
- `compute-budget/src/compute_budget.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 89, 91, 93, 95, 98, 99, 120, 122, 124, 126, 226, 227 …
- `core/src/banking_stage/transaction_scheduler/greedy_scheduler.rs` · Ed25519 signatures · consensus · lines 411, 448, 470, 488, 489, 509, 510, 534, 535, 560, 561, 586 …
- `ledger/src/blockstore/tests.rs` · Ed25519 signatures · consensus · lines 51, 96, 130, 187, 209, 307, 1741, 1831, 2287, 2889, 3308, 4386 …
- `runtime/src/epoch_stakes.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 8, 9, 30, 36, 47, 51, 60, 61, 63, 70, 87, 97 …
- `svm/src/account_loader.rs` · Ed25519 signatures · consensus · lines 794, 850, 888, 928, 967, 1008, 1097, 1125, 1459, 1513, 1514, 1557 …
- `runtime/src/snapshot_bank_utils.rs` · Ed25519 signatures · consensus · lines 1075, 1076, 1077, 1169, 1170, 1171, 1172, 1173, 1290, 1291, 1292, 1293 …
- `bls-cert-verify/src/cert_verify.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 10, 11, 13, 25, 78, 149, 164, 181, 184, 246, 261, 262 …
- `ledger/src/shredder.rs` · Ed25519 signatures · consensus · lines 298, 314, 315, 392, 402, 403, 429, 435, 436, 464, 470, 471 …
- `program-runtime/src/execution_budget.rs` · X25519 / Curve25519 (key exchange, curve operations) · consensus · lines 117, 119, 121, 123, 126, 129, 131, 133, 135, 137, 140, 143 …
- `program-runtime/src/execution_budget.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 189, 191, 193, 195, 197, 199, 201, 203, 205, 207, 209, 211 …
- `entry/src/block_component.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 141, 142, 163, 166, 272, 317, 318, 330, 338, 343, 355, 367 …
- `programs/sbf/rust/alt_bn128_compression/src/lib.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 4, 5, 6, 7, 13, 30, 31, 36, 53, 54, 59, 82 …
- `compute-budget/src/compute_budget.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 68, 70, 72, 74, 77, 80, 216, 217, 218, 219, 220, 221 …
- `program-runtime/src/execution_budget.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 150, 152, 154, 156, 159, 160, 181, 183, 185, 187, 257, 258 …
- `votor/src/consensus_pool_service.rs` · BLS signatures (BLS12-381 / BN254 pairings) · consensus · lines 23, 729, 738, 739, 740, 875, 931, 1014, 1062, 1111, 1149, 1188 …
- `feature-set/src/lib.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 48, 49, 143, 144, 335, 336, 408, 409, 544, 1233, 1369, 1373 …
- `accounts-db/src/accounts.rs` · Ed25519 signatures · consensus · lines 580, 601, 657, 658, 659, 660, 774, 775, 776, 855, 856, 857 …
- `ledger/src/shred/merkle.rs` · Ed25519 signatures · consensus · lines 1359, 1391, 1743, 1832, 1882, 1960, 1981, 2102, 2129, 2161, 2289, 2335 …
- `programs/sbf/rust/curve25519/src/lib.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 4, 48, 53, 58, 59, 61, 63, 64, 67, 69, 70, 71 …
- `core/src/replay_stage/tests.rs` · Ed25519 signatures · consensus · lines 232, 319, 352, 388, 425, 694, 695, 696, 697, 728, 818, 885 …
- `builtins/src/lib.rs` · Twisted ElGamal / Ristretto (confidential balances, Sigma proofs) · consensus · lines 93, 94, 95, 96, 103, 104, 105, 106, 107, 253, 273, 289 …
- `program-runtime/src/invoke_context.rs` · Ed25519 signatures · consensus · lines 1156, 1160, 1694, 1814, 2566, 2575, 2576, 2577, 2585, 2607, 2608, 2621 …
- `programs/sbf/c/src/poseidon/poseidon.c` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 24, 48, 75, 97, 120, 144, 169, 193, 218, 243, 269, 295 …
- `programs/sbf/rust/poseidon/src/lib.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 14, 28, 50, 60, 73, 86, 99, 112, 125, 138, 153, 168 …
- `svm-feature-set/src/lib.rs` · BN254 / alt_bn128 pairing (EVM precompiles, Groth16) · consensus · lines 13, 14, 25, 26, 33, 34, 37, 65, 66, 77, 78, 85 …
- `precompiles/src/secp256r1.rs` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · consensus · lines 11, 174, 175, 360, 376, 411, 427, 467, 486, 522, 533, 549 …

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
  - [Ethereum: Hash-based multi-signatures to replace BLS in consensus](../../docs/playbook.md#ethereum-hash-based-multisig) (research)
  - [Research: Designing for algorithm agility](../../docs/playbook.md#crypto-agility) (research)
- **Pairing- or curve-based proof systems** (found in: Signature precompiles and curve syscalls (Ed25519, secp256k1, secp256r1, BN254, BLS12-381, Curve25519))
  - [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](../../docs/playbook.md#hash-based-proofs) (live on mainnet)
- **Shielded and confidential transactions** (found in: Signature precompiles and curve syscalls (Ed25519, secp256k1, secp256r1, BN254, BLS12-381, Curve25519), Transaction signature verification (Ed25519))
  - [Zcash: Quantum recoverability for shielded notes](../../docs/playbook.md#zcash-quantum-recoverability) (live on mainnet)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
