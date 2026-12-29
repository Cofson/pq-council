# Migration playbook

What other projects have shipped or specified for the same post-quantum problems, with primary
sources. Generated from `pqcouncil/rules/playbook.yaml` by `pqcouncil playbook`; edit the YAML,
not this file.

**Rules.** Every entry links a specification, paper, merged code or the project's own
announcement; press coverage is not a source. `Status` is what the source shows, not what was
promised. The dashboard matches entries to each chain's scan by problem type; a match is a
pointer to prior art, not a recommendation, and the trade-offs listed matter as much as the
approach.

| Status | Meaning |
|---|---|
| Live on mainnet | Enforced on a production network |
| Released in software | Shipped in a release or published program; adoption varies |
| On testnet | Running on a public test network |
| Specified | A written specification or proposal (BIP, EIP, CIP, NEP, ZIP, CHIP) |
| Research | Papers and prototypes |

## Transaction signatures in an account model

- [Algorand: Falcon accounts, first through logic signatures, then native](#algorand-falcon) (Live on mainnet)
- [NEAR: ML-DSA-65 access keys added to existing accounts](#near-ml-dsa-access-keys) (Live on mainnet)
- [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](#canton-ml-dsa) (Released in software)
- [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](#cosmos-ml-dsa) (Released in software)
- [Solana: Winternitz one-time-signature vault programs](#solana-winternitz-vault) (Released in software)
- [Ethereum and the OP Stack: Post-quantum accounts through account abstraction, then an ECDSA sunset](#ethereum-account-abstraction) (Specified)
- [Stellar: PQ verification in contract accounts first, protocol accounts next](#stellar-qpp) (Specified)
- [XRP Ledger: Phased PQ roadmap with a Q-Day contingency](#xrpl-q-day-contingency) (Specified)
- [Mysten Labs research (Sui, applicable to other EdDSA chains): Prove knowledge of the EdDSA seed in zero knowledge to bind a PQ key to an existing address](#eddsa-seed-proofs) (Research)
- [Research: Designing for algorithm agility](#crypto-agility) (Research)

## Spend authorisation in a UTXO / script model

- [Bitcoin Cash: Hash-based vaults in script today, PQ signature opcodes proposed](#bch-quantumroot) (Live on mainnet)
- [Pearl: An XMSS signature opcode inside P2MR script trees from genesis](#pearl-xmss-opcode) (Live on mainnet)
- [Bitcoin: P2MR outputs that never expose a key on-chain until spend](#bitcoin-p2mr) (Specified)
- [Cardano: ML-DSA and SLH-DSA verification builtins for Plutus scripts](#cardano-pq-builtins) (Specified)
- [Research: Choosing between lattice schemes for a UTXO chain](#bitcoin-lattice-review) (Research)
- [Research: Designing for algorithm agility](#crypto-agility) (Research)

## Validator block and vote signatures

- [Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs](#canton-ml-dsa) (Released in software)
- [Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation](#cosmos-ml-dsa) (Released in software)
- [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](#ethereum-hash-based-multisig) (Specified)
- [Stellar: PQ verification in contract accounts first, protocol accounts next](#stellar-qpp) (Specified)
- [Research: Designing for algorithm agility](#crypto-agility) (Research)

## Aggregated consensus signatures (BLS)

- [Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated](#ethereum-hash-based-multisig) (Specified)
- [Research: Designing for algorithm agility](#crypto-agility) (Research)

## Pairing- or curve-based proof systems

- [Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings](#hash-based-proofs) (Live on mainnet)

## Shielded and confidential transactions

- [Zcash: Quantum recoverability for shielded notes](#zcash-quantum-recoverability) (Live on mainnet)

## Rollup sequencer, bridge and admin keys

- [Ethereum and the OP Stack: Post-quantum accounts through account abstraction, then an ECDSA sunset](#ethereum-account-abstraction) (Specified)

## Custody, MPC and threshold signing

- [Research: Lattice-based threshold signatures for custody](#lattice-threshold-signing) (Research)

## Entries

<a id="algorand-falcon"></a>
### Algorand: Falcon accounts, first through logic signatures, then native

**Status:** Live on mainnet (since 2025-11) · **Addresses:** transaction signatures in an account model

A falcon_verify opcode (AVM v12) let a stateless logic-signature program hold a Falcon public key and authorise transactions, without a consensus change. Native Falcon-1024 accounts followed, generated from the usual 25-word mnemonic. Falcon has also signed Algorand's state proofs (compact certificates for light clients) since 2022.

**Trade-offs and limits**

- Falcon keeps keys and signatures the smallest of the NIST lattice schemes, but signing needs careful floating-point implementation.
- Consensus votes and the VRF still use Ed25519; the roadmap targets broad resilience by the end of 2027.

**What others can take from it:** A programmable verification path (opcode plus smart signature) can ship PQ accounts before a protocol-level account type exists.

**Sources**

- [Algorand specifications: FALCON](https://specs.algorand.co/crypto/crypto-falcon) (spec)
- [Technical brief: quantum-resistant transactions on Algorand with Falcon signatures](https://algorand.co/blog/technical-brief-quantum-resistant-transactions-on-algorand-with-falcon-signatures) (announcement)
- [Algorand post-quantum cryptography roadmap](https://algorand.co/blog/algorand-post-quantum-cryptography-roadmap) (announcement)

<a id="bch-quantumroot"></a>
### Bitcoin Cash: Hash-based vaults in script today, PQ signature opcodes proposed

**Status:** Live on mainnet (since 2026-05) · **Addresses:** spend authorisation in a utxo / script model

Quantumroot vaults use LM-OTS (RFC 8554) one-time signatures in Bitcoin Cash script, made practical by the May 2026 VM upgrade (loops, functions, P2S) and CashToken-based delegation. CHIP-2026-06 proposes SLH-DSA and hybrid signatures in the check-signature opcodes.

**Trade-offs and limits**

- One-time keys need careful wallet state management.
- CHIP-2026-06 is a proposal; its lock-in for May 2027 is not confirmed here.

**What others can take from it:** An expressive script VM lets users opt into hash-based protection without waiting for a new signature opcode.

**Sources**

- [Quantumroot: Quantum-Secure Vaults for Bitcoin Cash](https://bitcoincashresearch.org/t/quantumroot-quantum-secure-vaults-for-bitcoin-cash/1663) (spec)
- [CHIP-2026-06: Post-Quantum and Hybrid Signatures](https://bitcoincashresearch.org/t/chip-2026-06-post-quantum-and-hybrid-signatures/1864) (spec)

<a id="near-ml-dsa-access-keys"></a>
### NEAR: ML-DSA-65 access keys added to existing accounts

**Status:** Live on mainnet (since 2026-07) · **Addresses:** transaction signatures in an account model

ML-DSA-65 (FIPS 204) became a third access-key and transaction-signature type at protocol version 85 (neard 2.13). Because a NEAR account name is independent of its keys, a holder adds an ML-DSA key and deletes the old one in ordinary transactions: same account, no funds moved. Keys are stored on-chain as a SHA3-256 hash, so the 1,952-byte public key costs the same storage as an Ed25519 key.

**Trade-offs and limits**

- ML-DSA rests on module lattices. Anthropic's quasi-polynomial quantum algorithm for Module-LWE/Module-SIS (2026-11-30) does not threaten the standard parameter sets, which the review group calls galactically out of reach, but it lowers long-term confidence in structured lattices; keep a second scheme (hash-based or unstructured) ready.
- ML-DSA-65 signatures are 3,309 bytes against 64 for Ed25519 (measured by Fireblocks on mainnet).
- Opt-in; accounts stay exposed until their owners rotate.
- Validator consensus keys are not covered; Near One targets post-quantum consensus by the end of 2027.

**What others can take from it:** Chains whose accounts are named or abstracted from keys can migrate by key rotation alone. Storing PQ public keys by hash avoids a storage-cost penalty.

**Sources**

- [NEP-645: ML-DSA-65 Post-Quantum Transaction Signatures](https://github.com/near/neps/pull/645) (spec)
- [Fireblocks: rotating a funded NEAR account to ML-DSA-65](https://www.fireblocks.com/blog/post-quantum-key-rotation-ml-dsa-near) (report)
- [Cryptography Incident Review Group: statement on Anthropic's module-lattice algorithm (2026-11-30)](https://cirg.org/statements/1/) (report)

<a id="pearl-xmss-opcode"></a>
### Pearl: An XMSS signature opcode inside P2MR script trees from genesis

**Status:** Live on mainnet (since 2026-04) · **Addresses:** spend authorisation in a utxo / script model

A btcd-derived chain that launched with OP_CHECKXMSSSIG in tapscript and P2MR outputs, so a coin can require a hash-based signature from the first block. Mining proofs use hash-based (FRI) proof systems.

**Trade-offs and limits**

- Pearl's XMSS uses SHAKE256, not SHA-2, so the 2026 multi-target attack on SHA-256 message hashing in LMS and XMSS (ePrint 2026/2635) does not apply to it.
- XMSS is stateful; wallets must never reuse a key index.
- secp256k1 spending is still allowed and is what most outputs use.

**What others can take from it:** New chains can launch PQ-capable; for existing Bitcoin-family chains it is a working reference for BIP-360-style script leaves.

**Sources**

- [pearl-research-labs/pearl: xmss and node/txscript](https://github.com/pearl-research-labs/pearl) (code)
- [Strenzke: A Kelsey-Kohno Attack Variant against SHA-2 Message Digests in HSS/LMS and XMSS (IACR ePrint 2026/2635)](https://eprint.iacr.org/2026/2635) (paper)

<a id="hash-based-proofs"></a>
### Pearl and Ethereum research: Hash-based (FRI/STARK) proofs and commitments instead of pairings

**Status:** Live on mainnet (since 2026-04) · **Addresses:** pairing- or curve-based proof systems

Proof systems built on hash functions (FRI, STARKs, Plonky2) are not broken by Shor, unlike pairing-based SNARKs and KZG commitments. Pearl verifies every block's proof of work with Plonky2/STARKy proofs on mainnet; Ethereum's post-quantum roadmap names KZG commitments and ZK proof systems as two of four vulnerable areas, with hash-based and lattice-based commitments as the research paths.

**Trade-offs and limits**

- Hash-based proofs are tens to hundreds of kilobytes, against a few hundred bytes for pairing-based SNARKs; on-chain verification costs more.
- Lattice-based commitments are less mature.

**What others can take from it:** Where a chain or bridge verifies a pairing-based proof on-chain, plan a hash-based verifier; recursion can keep the final proof small.

**Sources**

- [pearl-research-labs/pearl: zk-pow (Plonky2/STARKy proof of work)](https://github.com/pearl-research-labs/pearl/tree/master/zk-pow) (code)
- [ethereum.org: Post-quantum cryptography on Ethereum (four vulnerable areas)](https://ethereum.org/en/roadmap/security/quantum-resistance/) (announcement)

<a id="zcash-quantum-recoverability"></a>
### Zcash: Quantum recoverability for shielded notes

**Status:** Live on mainnet (since 2026-07) · **Addresses:** shielded and confidential transactions

ZIP 2005 changes how notes in the new Ironwood pool are built so their funds can later be claimed through a post-quantum recovery protocol, even if the current shielded protocol has to be switched off.

**Trade-offs and limits**

- Not post-quantum on its own; funds left in older pools are not recoverable this way.
- The recovery protocol itself is future work.

**What others can take from it:** Privacy chains can protect funds now by committing to recoverable secrets, ahead of a full PQ proof system.

**Sources**

- [ZIP 2005: Ironwood Quantum Recoverability](https://zips.z.cash/zip-2005) (spec)

<a id="canton-ml-dsa"></a>
### Canton: ML-DSA-65 as an opt-in signing scheme next to existing key specs

**Status:** Released in software (since 2026-10) · **Addresses:** validator block and vote signatures, transaction signatures in an account model

Canton 3.6.1 adds ML-DSA-65 as a signing key and algorithm spec (FIPS 204, via Bouncy Castle) in the same scheme registry as Ed25519 and ECDSA. It is marked experimental and must be switched on per node with crypto.enable-experimental; keys are then rotated through topology transactions.

**Trade-offs and limits**

- ML-DSA rests on module lattices. Anthropic's quasi-polynomial quantum algorithm for Module-LWE/Module-SIS (2026-11-30) does not threaten the standard parameter sets, which the review group calls galactically out of reach, but it lowers long-term confidence in structured lattices; keep a second scheme (hash-based or unstructured) ready.
- Experimental and off by default, so no production synchronizer is protected yet.
- Only one parameter set; no post-quantum KEM yet for encrypted views.

**What others can take from it:** A scheme registry with explicit key and algorithm specs lets a new signature type ship behind a flag and be tested in production builds before anyone depends on it.

**Sources**

- [Canton 3.6.1 release notes: experimental post-quantum cryptography](https://github.com/digital-asset/canton/blob/main/release-notes/3.6.1.md) (spec)
- [Canton: supported cryptographic schemes](https://docs.digitalasset.com/operate/3.5/reference/crypto_schemes.html) (spec)
- [Cryptography Incident Review Group: statement on Anthropic's module-lattice algorithm (2026-11-30)](https://cirg.org/statements/1/) (report)

<a id="cosmos-ml-dsa"></a>
### Cosmos SDK / CometBFT: ML-DSA account keys and in-place validator key rotation

**Status:** Released in software (since 2026-10) · **Addresses:** transaction signatures in an account model, validator block and vote signatures

Cosmos SDK v0.55 and CometBFT v0.40 add ML-DSA-65 as an account key type and as a consensus key type, with in-place rotation of a validator's consensus key. Released in the stack; each chain decides when to upgrade and enable it.

**Trade-offs and limits**

- ML-DSA rests on module lattices. Anthropic's quasi-polynomial quantum algorithm for Module-LWE/Module-SIS (2026-11-30) does not threaten the standard parameter sets, which the review group calls galactically out of reach, but it lowers long-term confidence in structured lattices; keep a second scheme (hash-based or unstructured) ready.
- BFT consensus is only post-quantum once validators with two thirds of voting power have rotated.
- IBC light clients on counterparty chains must accept the new key types.

**What others can take from it:** Shipping PQ key types in a shared framework moves dozens of chains at once, but each chain's activation still has to be tracked.

**Sources**

- [Cosmos SDK: post-quantum keys](https://docs.cosmos.network/sdk/latest/keys/post-quantum-keys) (spec)
- [Cryptography Incident Review Group: statement on Anthropic's module-lattice algorithm (2026-11-30)](https://cirg.org/statements/1/) (report)

<a id="solana-winternitz-vault"></a>
### Solana: Winternitz one-time-signature vault programs

**Status:** Released in software (since 2025-01) · **Addresses:** transaction signatures in an account model

Open-source programs hold funds behind a hash of a Winternitz public key. Each spend reveals a one-time signature and moves the remainder to a fresh vault, so no key is used twice.

**Trade-offs and limits**

- Opt-in programs, not a protocol account type; unaudited implementations exist.
- The solana-winternitz 0.1 library signs without the Winternitz checksum, so one observed signature lets anyone forge another; the flaw was reported publicly in October 2026. Check that the vault you use includes the checksum, and move funds out of 0.1-based vaults rather than reusing their keys.

**What others can take from it:** Hash-based vaults are a stopgap any smart-contract chain can deploy, but they are easy to get subtly wrong.

**Sources**

- [winterwallet (Blueshift): Winternitz signatures for Solana, README and security model](https://github.com/blueshift-gg/winterwallet) (code)
- [solana-winternitz issue #1: signatures omit the checksum (opened 2026-10-24)](https://github.com/deanmlittle/solana-winternitz/issues/1) (code)

<a id="bitcoin-p2mr"></a>
### Bitcoin: P2MR outputs that never expose a key on-chain until spend

**Status:** Specified (since 2026-02) · **Addresses:** spend authorisation in a utxo / script model

BIP-360 defines Pay-to-Merkle-Root, a Taproot-like output without the key-path spend, so funds are committed to a script tree and no public key sits on-chain. It prepares the ground for post-quantum signature opcodes; BIP-361 drafts a sunset of legacy signatures.

**Trade-offs and limits**

- Does not add a PQ signature by itself; script-path spends are larger.
- Activation needs broad consensus; both BIPs are drafts.

**What others can take from it:** Remove long-exposure attacks first (keys at rest on-chain), then add PQ signatures as script leaves.

**Sources**

- [BIP-360: Pay to Merkle Root (P2MR)](https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki) (spec)

<a id="cardano-pq-builtins"></a>
### Cardano: ML-DSA and SLH-DSA verification builtins for Plutus scripts

**Status:** Specified (since 2026-10) · **Addresses:** spend authorisation in a utxo / script model

CIP-0206 (proposed, submitted by Quantova Inc in response to CPS-0027) adds two Plutus builtins, one lattice-based and one hash-based, with a versioned encoding that names the scheme, so script credentials can require a PQ signature.

**Trade-offs and limits**

- ML-DSA rests on module lattices. Anthropic's quasi-polynomial quantum algorithm for Module-LWE/Module-SIS (2026-11-30) does not threaten the standard parameter sets, which the review group calls galactically out of reach, but it lowers long-term confidence in structured lattices; keep a second scheme (hash-based or unstructured) ready.
- Only covers script-based credentials; key-hash credentials and block signing (KES, VRF) need separate work.

**What others can take from it:** Offering two schemes from different hardness families hedges against a break in either; a self-describing encoding keeps later schemes cheap to add.

**Sources**

- [CIP-0206: ML-DSA and SLH-DSA Signature Verification Builtins (PR #1300)](https://github.com/cardano-foundation/CIPs/pull/1300) (spec)
- [CPS-0027: post-quantum signatures](https://github.com/cardano-foundation/CIPs/tree/master/CPS-0027) (spec)
- [Cryptography Incident Review Group: statement on Anthropic's module-lattice algorithm (2026-11-30)](https://cirg.org/statements/1/) (report)

<a id="ethereum-hash-based-multisig"></a>
### Ethereum: Hash-based validator signatures, proven in STARKs instead of aggregated

**Status:** Specified (since 2025-01) · **Addresses:** aggregated consensus signatures (bls), validator block and vote signatures

EIP-8530 (draft, December 2026) replaces validator BLS signatures with hash-based leanXMSS signatures and replaces aggregation with STARK proofs over them; validators register their new keys ahead of the fork through EIP-8483. A devnet with 65,536 validators started on December 8, 2026.

**Trade-offs and limits**

- Proofs are tens to hundreds of kilobytes against 96 bytes for a BLS aggregate.
- Stateful signing moves risk from mathematics to operations - reusing a leaf for two messages lets anyone forge signatures at it.
- Sync committees and the light-client protocol are removed, so light clients and bridges need another source of finality.
- A lattice alternative exists - a16z's Aerie proves 32,768 Falcon-512 signatures in one lattice SNARK (about 42 bytes per signature, 54 ms to verify) - but it adds a lattice assumption that hash-based signatures avoid.

**What others can take from it:** Pre-registering PQ keys before they are needed lets a chain switch fast if an emergency fork is ever required.

**Sources**

- [Drake, Khovratovich, Kudinov, Wagner: Hash-Based Multi-Signatures for Post-Quantum Ethereum (IACR CiC, ePrint 2025/055)](https://eprint.iacr.org/2025/055) (paper)
- [EIP-8450: Post-Quantum Consensus Key Registry (draft)](https://eips.ethereum.org/EIPS/eip-8450) (spec)
- [EIP-8530: hash-based signatures in the consensus layer (draft, 2026-12-03)](https://eips.ethereum.org/EIPS/eip-8530) (spec)
- [EIP-8483: post-quantum key registration (draft)](https://eips.ethereum.org/EIPS/eip-8483) (spec)
- [a16z crypto: Fast post-quantum signature aggregation with lattice SNARKs (Aerie, October 2026)](https://a16zfrontier.com/posts/article/fast-post-quantum-signature-aggregation-with-lattice-snarks/) (paper)

<a id="ethereum-account-abstraction"></a>
### Ethereum and the OP Stack: Post-quantum accounts through account abstraction, then an ECDSA sunset

**Status:** Specified (since 2026-01) · **Addresses:** transaction signatures in an account model, rollup sequencer, bridge and admin keys

Instead of one protocol-wide signature swap, users move to smart accounts that can verify any scheme; the protocol later stops accepting raw ECDSA transactions. OP Labs set a ten-year window for OP Stack chains; the Ethereum Foundation favours the Hegota fork in Q1 2027 to give accounts hash-based signatures through frame transactions (EIP-8141). A second, codeless path was proposed in December 2026 as EIP-8585 (draft): an account keeps its address, stores a post-quantum key in a protocol keystore with one ECDSA-signed frame transaction, and from then on ECDSA no longer works for it, without any contract code.

**Trade-offs and limits**

- Verifying PQ signatures in contracts costs far more gas than ecrecover; EIP-8141's protocol verifier only covers its own frame transactions.
- Admin keys of bridges and contracts must migrate separately.
- EIP-8585's switch is one-way (the key record can be replaced, never removed) and per chain; losing the new key loses the account, so wallets must warn before the first switch.

**What others can take from it:** Account abstraction gives every user a path without choosing one scheme for everyone; a published sunset date gives wallets a deadline.

**Sources**

- [OP Labs: A Post-Quantum Roadmap for the Superchain](https://optimism.io/blog/a-post-quantum-roadmap-for-the-superchain) (announcement)
- [ethereum.org: Post-quantum cryptography on Ethereum](https://ethereum.org/en/roadmap/security/quantum-resistance/) (announcement)
- [EIP-8141: Frame transactions (draft, Scheduled for Inclusion in Hegota)](https://eips.ethereum.org/EIPS/eip-8141) (spec)
- [EIP-8585: Codeless Post-Quantum EOAs (draft, 2026-12-20)](https://eips.ethereum.org/EIPS/eip-8585) (spec)
- [ethresear.ch: Post-quantum codeless EOAs and a simple, clean migration path for existing accounts (Babel, Camenisch)](https://ethresear.ch/t/post-quantum-codeless-eoas-and-a-simple-clean-migration-path-for-existing-accounts/26508) (paper)
- [Ethereum Foundation: PQAI #2, Cryptographic War Mode (2026-12-08)](https://blog.ethereum.org/2026/12/08/pqai-2) (announcement)

<a id="stellar-qpp"></a>
### Stellar: PQ verification in contract accounts first, protocol accounts next

**Status:** Specified (since 2026) · **Addresses:** transaction signatures in an account model, validator block and vote signatures

The Quantum Preparedness Plan adds post-quantum signature verification to Soroban so enterprise wallets can move to PQ contract accounts in 2026, then upgrades all accounts (same address, same history) and consensus messages in a 2027 protocol release.

**Trade-offs and limits**

- Contract accounts cost more to use than native accounts until the protocol change.

**What others can take from it:** Sequence the migration: let high-value holders move early through contracts while the protocol-level change is built.

**Sources**

- [Stellar Development Foundation: Introducing the Quantum Preparedness Plan](https://stellar.org/blog/foundation-news/introducing-the-quantum-preparedness-plan) (announcement)

<a id="xrpl-q-day-contingency"></a>
### XRP Ledger: Phased PQ roadmap with a Q-Day contingency

**Status:** Specified (since 2026) · **Addresses:** transaction signatures in an account model

Ripple's roadmap targets native PQ signatures by 2028, tested in hybrid form on Devnet first, and defines a contingency: if classical signatures break early, the ledger stops accepting them and holders recover into PQ accounts.

**Trade-offs and limits**

- An emergency switch needs a recovery proof for owners whose keys are already exposed.

**What others can take from it:** Publish the emergency procedure before it is needed, so wallets and custodians can prepare.

**Sources**

- [Ripple: Post-Quantum Readiness on the XRP Ledger](https://ripple.com/insights/post-quantum-readiness-on-the-xrp-ledger/) (announcement)

<a id="eddsa-seed-proofs"></a>
### Mysten Labs research (Sui, applicable to other EdDSA chains): Prove knowledge of the EdDSA seed in zero knowledge to bind a PQ key to an existing address

**Status:** Research (since 2025-07) · **Addresses:** transaction signatures in an account model

RFC 8032 derives an Ed25519 signing scalar from a seed by hashing. An owner proves, with a hash-based (post-quantum) zero-knowledge proof, knowledge of the seed behind an address and binds a new post-quantum public key to it. Addresses do not change, and accounts that were inactive when quantum attacks became practical can still be recovered, because the seed is never exposed by signing.

**Trade-offs and limits**

- Only works where keys were derived from a seed per RFC 8032; keys imported as raw scalars, many HSM and custody setups, and ECDSA chains do not get it for free.
- Proving a SHA-512 derivation in zero knowledge is expensive, and the chain must add a verifier for the proof.
- A related, older idea plans the fallback in from the start - a Winternitz (W-OTS+) backup key hidden inside the wallet's secret key ("sleeve"), usable as proof of ownership later - but it only helps wallets created that way.

**What others can take from it:** How keys were derived, not only which curve they use, decides whether dormant accounts can be rescued after the fact.

**Sources**

- [Baldimtsi, Chalkias, Roy, Sedaghat: Post-Quantum Readiness in EdDSA Chains (IACR ePrint 2025/1368)](https://eprint.iacr.org/2025/1368) (paper)
- [Chaum, Larangeira, Yaksetig, Carter: W-OTS+ up my Sleeve! A Hidden Secure Fallback for Cryptocurrency Wallets (IACR ePrint 2021/872)](https://eprint.iacr.org/2021/872) (paper)

<a id="lattice-threshold-signing"></a>
### Research: Lattice-based threshold signatures for custody

**Status:** Research (since 2026) · **Addresses:** custody, mpc and threshold signing

Hermine is a FROST-like threshold signature built on lattices, with proactive security and identifiable aborts. It is a candidate path for MPC custodians, whose ECDSA/EdDSA threshold schemes are not post-quantum.

**Trade-offs and limits**

- Research stage; no standard and no production deployment.

**What others can take from it:** Custodians should plan for a gap: standard PQ signatures exist, standard PQ threshold signing does not yet.

**Sources**

- [Borin et al.: Hermine, An Efficient Lattice-based FROST-like Threshold Signature (ePrint 2026/419)](https://eprint.iacr.org/2026/419) (paper)

<a id="bitcoin-lattice-review"></a>
### Research: Choosing between lattice schemes for a UTXO chain

**Status:** Research (since 2026-08) · **Addresses:** spend authorisation in a utxo / script model

Blockstream Research reviews Dilithium (ML-DSA), Falcon and Hawk for Bitcoin's transition, including what each offers for threshold and multi-signatures compared with hash-based constructions.

**Trade-offs and limits**

- A review, not a proposal.

**What others can take from it:** Useful background for any chain picking a scheme for script-level verification.

**Sources**

- [Zakharov, Kudinov, Balatska, Chopa: Lattice-based Signature Schemes for Bitcoin (ePrint 2026/1628)](https://eprint.iacr.org/2026/1628) (paper)

<a id="crypto-agility"></a>
### Research: Designing for algorithm agility

**Status:** Research (since 2026) · **Addresses:** transaction signatures in an account model, spend authorisation in a utxo / script model, validator block and vote signatures, aggregated consensus signatures (bls)

A framework for spreading algorithm choice across blockchain components so schemes can be swapped later, with block size, not computation, identified elsewhere as the limiting factor for larger PQ signatures.

**Trade-offs and limits**

- The 2026-11-30 review of Anthropic's lattice result recommends exactly this: hybrids of different math and systems that can swap a scheme quickly.
- Agility adds code paths and test surface.
- Input | Output's chief scientist adds that agility must preserve history: an authenticated registry of what was signed under the old scheme, a separate conservative key for authorising the switch, and verifiers that see one consistent history. Data already captured stays exposed whatever the upgrade.

**What others can take from it:** Version keys and signatures with an explicit scheme identifier from the start, and decide before the old scheme is forgeable how records signed under it stay trustworthy; that is what makes the next migration cheap.

**Sources**

- [Santos, Ferrin, Kahat, Lodder: Post-Quantum Blockchains with Agility in Mind (ePrint 2026/609)](https://eprint.iacr.org/2026/609) (paper)
- [Cryptography Incident Review Group: statement on Anthropic's module-lattice algorithm (2026-11-30)](https://cirg.org/statements/1/) (report)
- [Kiayias (Input | Output): Threats against cryptography and the case for agility (2026-12-04)](https://www.iog.io/news/threats-against-cryptography-and-the-case-for-agility) (report)
