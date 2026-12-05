# Post-quantum crypto inventory: Pearl (pearld, Oyster wallet)

- **Revision:** `81327bd264529c8482991980bb15ed74808f067e`
- **Profile:** pearl
- **Source files scanned:** 1322
- **Findings:** 86 total, 62 outside tests/benchmarks

## Summary

Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.

| Status | Primitives | Files | Code hits |
|---|---|---|---|
| 🔴 Shor-broken | 7 | 14 | 26 |
| 🟠 Needs review | 1 | 1 | 2 |
| 🟡 Grover-weakened | 1 | 6 | 11 |
| 🟢 Quantum-safe | 4 | 20 | 72 |
| 🔵 Post-quantum | 1 | 18 | 82 |
| ⚪ Non-security | 1 | 1 | 0 |

## PQ readiness: 90/100 (grade A)

Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.

| Factor | Points |
|---|---|
| baseline | 100 |
| Shor-broken crypto authorises spends or consensus | -60 |
| post-quantum primitives present in production code | +10 |
| mitigation: P2MR outputs commit only to a Merkle root of scripts; keys are revealed at spend time | +5 |
| mitigation: OP_CHECKXMSSSIG lets outputs require a hash-based (XMSS) signature, live since genesis | +10 |
| migration plan: activated | +25 |

Migration plan reference: https://github.com/pearl-research-labs/pearl/tree/master/xmss

## Exposure by protocol component

| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |
|---|---|---|---|---|---|
| **Script signature verification (Schnorr/ECDSA over secp256k1, OP_CHECKXMSSSIG)** | consensus | ECDSA over secp256k1, MuHash3072 (multiplicative set hash), MuSig2 multisignatures (secp256k1), secp256k1 node identity (enode v4 / ENR) | 9 | Most outputs are still spent with secp256k1 signatures (Taproot key path or ECDSA), which a quantum attacker could forge. Outputs whose script path requires OP_CHECKXMSSSIG (XMSS, hash-based) inside a P2MR tree are not exposed that way. | The post-quantum path already exists in consensus: P2MR outputs with XMSS script leaves. Remaining work is wallet defaults and, eventually, retiring secp256k1 spending. |
| **Oyster wallet keys and HD derivation (secp256k1)** | wallet | BIP340 Schnorr over secp256k1 | 5 | The wallet derives secp256k1 keys with BIP32; addresses that reveal those keys are exposed. | Wallet support for XMSS state management and PQ-default addresses. |
| **ZK proof-of-useful-work (Plonky2/STARKy, Blake3)** | node-integrity | Pairing-based SNARKs (Groth16, PLONK-KZG) | 6 | Mining proofs use hash-based (FRI) proof systems; Shor does not break them. | No change required. |
| **P2P v2 transport (ElligatorSwift ECDH)** | p2p-transport | — | 2 | Encrypted transport keyed with secp256k1 ECDH; recorded traffic could be decrypted later. | Hybrid ML-KEM key exchange. |

## What users can do now

- Use P2MR outputs with an XMSS leaf for long-term holdings, where your wallet supports it.
- XMSS keys are stateful; never reuse a one-time key index (follow the wallet's guidance).

## Primitives found

| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |
|---|---|---|---|---|---|
| BIP340 Schnorr over secp256k1 | 🔴 Shor-broken | signature | 5 | 16 | ML-DSA, SLH-DSA, FN-DSA |
| ECDSA over secp256k1 | 🔴 Shor-broken | signature | 2 | 5 | ML-DSA, SLH-DSA, FN-DSA |
| MuSig2 multisignatures (secp256k1) | 🔴 Shor-broken | signature | 2 | 3 | threshold/multi-sig PQ schemes (research), SLH-DSA k-of-n |
| secp256k1 node identity (enode v4 / ENR) | 🔴 Shor-broken | p2p-identity | 1 | 1 | ML-DSA / SLH-DSA identity schemes |
| NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH | 🔴 Shor-broken | signature | 1 | 1 | ML-DSA, ML-KEM |
| Ed25519 signatures | 🔴 Shor-broken | signature | 2 | 0 | ML-DSA, SLH-DSA, FN-DSA |
| Pairing-based SNARKs (Groth16, PLONK-KZG) | 🔴 Shor-broken | zk-proof | 1 | 0 | STARK/FRI-based proofs |
| MuHash3072 (multiplicative set hash) | 🟠 Needs review | utxo-set-hash | 1 | 2 | hash-based incremental set commitments |
| RIPEMD-160 / HASH160 (160-bit) | 🟡 Grover-weakened | address-commitment | 6 | 11 | — |
| SHA-256 (incl. double-SHA256, HMAC/HKDF-SHA256) | 🟢 Quantum-safe | hashing | 15 | 48 | — |
| ChaCha20 / Poly1305 AEAD | 🟢 Quantum-safe | encryption | 5 | 21 | — |
| scrypt / PBKDF2 (password KDF, scrypt proof-of-work) | 🟢 Quantum-safe | key-derivation | 1 | 2 | — |
| SHA-3 / Keccak-256 | 🟢 Quantum-safe | hashing | 1 | 1 | — |
| Hash-based signatures (SLH-DSA/SPHINCS+, XMSS, LMS, Winternitz) | 🔵 Post-quantum | signature | 18 | 82 | — |
| SipHash | ⚪ Non-security | dos-protection | 1 | 0 | — |

**Notes**

- *RIPEMD-160 / HASH160 (160-bit):* 160-bit output: quantum collision search (BHT) is ~2^53 and preimage ~2^80. Hashing a public key still hides it from Shor until it is revealed on spend, which is why unused P2PKH/P2WPKH outputs are less exposed.
- *MuHash3072 (multiplicative set hash):* Collision resistance rests on discrete log in a 3072-bit group, which Shor breaks. Used for UTXO-set commitments (assumeutxo / coinstatsindex), not for spending authority, so impact is integrity of snapshots rather than theft.

## Quantum-vulnerable code by layer

| Layer | Code hits |
|---|---|
| test | 30 |
| other | 16 |
| consensus | 8 |
| wallet | 2 |
| p2p-transport | 0 |
| node-integrity | 0 |

## Call sites to migrate (top 12 of 12, by layer priority)

- `node/btcec/ecdsa/signature.go` · ECDSA over secp256k1 · consensus · lines 235, 238, 245, 246
- `node/btcec/schnorr/musig2/keys.go` · MuHash3072 (multiplicative set hash) · consensus · lines 120, 122
- `node/btcec/schnorr/musig2/nonces.go` · MuSig2 multisignatures (secp256k1) · consensus · lines 31, 35
- `node/btcec/schnorr/musig2/context.go` · secp256k1 node identity (enode v4 / ENR) · consensus · lines 361
- `node/btcec/schnorr/musig2/sign.go` · MuSig2 multisignatures (secp256k1) · consensus · lines 20
- `wallet/wallet/psbt.go` · BIP340 Schnorr over secp256k1 · wallet · lines 313, 357
- `node/btcutil/psbt/taproot.go` · BIP340 Schnorr over secp256k1 · other · lines 26, 34, 41, 49, 78, 95, 187
- `node/btcutil/psbt/partial_input.go` · BIP340 Schnorr over secp256k1 · other · lines 252, 332, 507, 563
- `node/btcutil/psbt/partial_output.go` · BIP340 Schnorr over secp256k1 · other · lines 139, 248
- `node/btcutil/certgen.go` · NIST curves (P-256/P-384, secp256r1) ECDSA/ECDH · other · lines 36
- `node/btcutil/psbt/taproot_multi_a.go` · BIP340 Schnorr over secp256k1 · other · lines 41
- `node/rpcserver.go` · ECDSA over secp256k1 · other · lines 3714

## What other chains have done for the same problems

Prior art matched by what this scan found; a pointer, not a recommendation. Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).

- **Spend authorisation in a UTXO / script model** (found in: Oyster wallet keys and HD derivation (secp256k1), Script signature verification (Schnorr/ECDSA over secp256k1, OP_CHECKXMSSSIG))
  - [Bitcoin Cash: Hash-based vaults in script today, PQ signature opcodes proposed](../../docs/playbook.md#bch-quantumroot) (live on mainnet)
  - [Bitcoin: P2MR outputs that never expose a key on-chain until spend](../../docs/playbook.md#bitcoin-p2mr) (specified)

## Method and limits

Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a primitive is *referenced*, not proof that a path is reachable in production. Components and impact statements come from the project profile. Matches in comments are counted separately as low confidence. Purposes, when present, come from the optional LLM classifier and should be reviewed by a human.
