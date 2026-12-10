# Research reading list

Papers, posts and research groups relevant to post-quantum migration of blockchains, collected on 2026-12-10. This is background reading, not a scoring input: PQ Council scores only on code and primary project sources (see the [playbook](playbook.md) for those).

Sources were read in full where listed; each entry says what it is useful for here.

## IOG (Input Output) research library

The full library at <https://www.iog.io/papers?type=research-paper> has about 300 papers (16 pages). All pages were read; below are the papers related to quantum attackers, hash-based or one-time signatures, key-evolving schemes and proof systems. Most of the library (consensus, economics, governance, programming languages) is out of scope.

### Quantum attackers and post-quantum security

| Year | Paper | Why it matters here |
| --- | --- | --- |
| 2020 | [One-shot Signatures and Applications to Hybrid Quantum/Classical Authentication](https://www.iog.io/papers/one-shot-signatures-and-applications-to-hybrid-quantumclassical-authentication) | Signatures whose key can sign only once, enforced by quantum mechanics; picked up by Ethereum researchers as a long-term idea |
| 2020 | [Bitcoin Crypto-Bounties for Quantum Capable Adversaries](https://www.iog.io/papers/bitcoin-crypto-bounties-for-quantum-capable-adversaries) | Treats exposed-key coins as a bounty for the first quantum attacker; context for exposure estimates |
| 2020 | [Security Limitations of Classical-Client Delegated Quantum Computing](https://www.iog.io/papers/security-limitations-of-classical-client-delegated-quantum-computing) | Background on what quantum services can and cannot prove |
| 2021 | [Post-Quantum Security of the Bitcoin Backbone and Quantum Multi-Solution Bernoulli Search](https://www.iog.io/papers/post-quantum-security-of-the-bitcoin-backbone-and-quantum-multi-solution-bernoulli-search) | Proof-of-work consensus against a quantum (Grover) miner: the "node integrity" side, separate from signatures |
| 2026 | [Proactive Secret Sharing without Erasures](https://www.iog.io/papers/proactive-secret-sharing-without-erasures) | Tagged post-quantum by IOG; relevant to threshold custody and key rotation |

### Hash-based fallbacks for wallets

| Year | Paper | Why it matters here |
| --- | --- | --- |
| 2021 | [W-OTS(+) up my Sleeve! A Hidden Secure Fallback for Cryptocurrency Wallets](https://www.iog.io/papers/w-ots-up-my-sleeve-a-hidden-secure-fallback-for-cryptocurrency-wallets) | Hides a Winternitz one-time key inside today's wallet seed so holders can prove ownership after ECDSA breaks; the "sleeve" idea behind seed-proof migration |
| 2022 | [WOTSwana: A Generalized Sleeve Construction for Multiple Proofs of Ownership](https://www.iog.io/papers/wotswana-a-generalized-sleeve-construction-for-multiple-proofs-of-ownership) | Extends the sleeve to several proofs |
| 2022 | [Tweakable Sleeve: A Novel Sleeve Construction based on Tweakable Hash Functions](https://www.iog.io/papers/tweakable-sleeve-a-novel-sleeve-construction-based-on-tweakable-hash-functions) | Same idea built on tweakable hashes (as used in SPHINCS+) |

### Signatures, VRFs and aggregation used by today's chains

These schemes are what a migration has to replace, or show where the classical assumptions sit.

| Year | Paper | Why it matters here |
| --- | --- | --- |
| 2022 | [On UC-Secure Range Extension and Batch Verification for ECVRF](https://www.iog.io/papers/on-uc-secure-range-extension-and-batch-verification-for-ecvrf) | The elliptic-curve VRF used for leader election (Cardano and others); Shor-broken |
| 2024 | [MUSEN: Aggregatable Key-Evolving Verifiable Random Functions and Applications](https://www.iog.io/papers/musen-aggregatable-key-evolving-verifiable-random-functions-and-applications) | Key-evolving, aggregatable VRFs for consensus |
| 2024 | [Mithril: Stake-based Threshold Multisignatures](https://www.iog.io/papers/mithril-stake-based-threshold-multisignatures) | Stake-weighted certificates for light clients and bridges (pairing-based) |
| 2026 | [UC4Free! Existing Threshold Signatures are UC Secure](https://www.iog.io/papers/uc4free-existing-threshold-signatures-are-uc-secure) | Security of deployed threshold signatures |
| 2026 | [Crossing with Confidence: Formal Analysis and Model Checking of Blockchain Bridges](https://www.iog.io/papers/crossing-with-confidence-formal-analysis-and-model-checking-of-blockchain-bridges) | Bridge verification, where signature schemes meet |
| 2023 | [Threshold Structure-Preserving Signatures](https://www.iog.io/papers/threshold-structure-preserving-signatures) | Pairing-based; Shor-broken |
| 2025 | [SyRA: Sybil-Resilient Anonymous Signatures](https://www.iog.io/papers/syra-sybil-resilient-anonymous-signatures-with-applications-to-decentralized-identity) | Identity schemes that would need a PQ variant |

### Proof systems and crypto-agility

| Year | Paper | Why it matters here |
| --- | --- | --- |
| 2023 | [Agile Cryptography: A Composable Approach](https://www.iog.io/papers/agile-cryptography-a-composable-approach) | Formal treatment of swapping primitives, the core of any migration |
| 2023 | [Anemoi Permutations and Jive Compression Mode](https://www.iog.io/papers/new-design-techniques-for-efficient-arithmetization-oriented-hash-functions-anemoi-permutations-and-jive-compression-mode) | Hash functions for proof systems, the building block of hash-based (post-quantum) proofs |
| 2025 | [Universally Composable SNARKs with Transparent Setup without Programmable Random Oracle](https://www.iog.io/papers/universally-composable-snarks-with-transparent-setup-without-programmable-random-oracle) | Transparent-setup SNARKs, the family that includes hash-based ones |
| 2025 | [Efficient Batch Opening Schemes for Merkle Tree Commitment](https://www.iog.io/papers/efficient-batch-opening-schemes-for-merkle-tree-commitment-with-applications-to-trustless-crosschain-bridge) | Merkle commitments in bridges; hash-based, so not Shor-broken |
| 2021 | [Another Look at Extraction and Randomization of Groth's zk-SNARK](https://www.iog.io/papers/another-look-at-extraction-and-randomization-of-groths-zk-snark) | Groth16, the pairing-based (BN254/BLS12-381) system PQ Council flags |
| 2019 | [Sonic: Zero-Knowledge SNARKs from Linear-Size Universal and Updateable SRS](https://www.iog.io/papers/sonic-zero-knowledge-snarks-from-linear-size-universal-and-updateable-structured-reference-strings) | Precursor of PLONK-style pairing SNARKs |

Related IOG posts: [Research program to harden Cardano against quantum computers](https://www.iog.io/news/research-program-to-work-on-hardening-cardano-against-quantum-computers) and [QSIG: exploring opportunities in quantum cryptography](https://www.iog.io/news/qsig-exploring-opportunities-in-quantum-cryptography).

## a16z crypto research

From <https://a16zfrontier.com/posts/focus-areas/research/>; the four post-quantum posts plus two December commentaries.

| Date | Post | Why it matters here |
| --- | --- | --- |
| 2026-09-09 | [Entering the era of lattice SNARKs, with a faster, post-quantum Jolt](https://a16zfrontier.com/posts/article/lattice-snarks-jolt-post-quantum-faster/) (Georghiades, Thaler, Tretyakov, Zhu) | Lattice Jolt replaces the curve-based Dory commitment with lattice-based Akita: post-quantum zkVM proofs under 100 KB. Papers: [Akita](https://assets.layerzero.network/pdf/akita.pdf), [Hachi, ePrint 2026/156](https://eprint.iacr.org/2026/156) |
| 2026-10-16 | [Fast post-quantum signature aggregation with lattice SNARKs](https://a16zfrontier.com/posts/article/fast-post-quantum-signature-aggregation-with-lattice-snarks/) (Centelles, Dao, Thaler, et al.) | Aerie aggregates 32,768 Falcon-512 signatures into one proof (about 42 bytes each, 54 ms to verify); an alternative to hash-based aggregation for validators. [Paper](https://assets.layerzero.network/pdf/aerie.pdf), [code](https://github.com/a16z/aerie), [Akita PCS, ePrint 2026/1983](https://eprint.iacr.org/2026/1983) |
| 2026-11-30 | [What Anthropic's quantum algorithms mean for lattice-based proof systems and Jolt](https://a16zfrontier.com/posts/article/anthropic-quantum-lattice-jolt/) (Thaler) | Current ML-KEM/ML-DSA estimates unchanged, long-term outlook for module lattices weaker; argues for several assumptions in parallel |
| 2026-12-05 | [Patch the planet](https://a16zfrontier.com/posts/article/patch-the-planet-ai-cryptography/) (Hackett, Thaler) | After the AI disclosures and the NSA advisory: inventory, prioritise by risk, test upgrades; the same workflow PQ Council supports |
| 2026-12-09 | [AI is telling us the truth about cryptography](https://a16zfrontier.com/posts/article/ai-is-telling-us-the-truth-about-cryptography/) (Kominers, Thaler, Roughgarden) | Case for crypto-agility as AI speeds up cryptanalysis |

## University research groups (Ivy League)

Groups whose work bears directly on PQ Council's questions: how strong post-quantum assumptions are, and how soon a quantum computer can run Shor.

| University | Group or people | Relevance |
| --- | --- | --- |
| Brown | Jeffrey Hoffstein, Joseph Silverman, Jill Pipher (mathematics) | Inventors of NTRU; [three of NIST's first four PQC selections rest on their work](https://www.brown.edu/news/2022-09-21/cryptography), including the lattice family behind Falcon (FN-DSA). Also [compressed lattice signatures for blockchains](https://bti.brown.edu/news/2020-04-01/creating-quantum-safe-signatures) |
| Cornell | [Noah Stephens-Davidowitz](https://www.cs.cornell.edu/people/noah-stephens-davidowitz) (computer science) | Foundations and concrete security of lattice cryptography, i.e. how much margin ML-KEM, ML-DSA and Falcon have |
| Cornell | [IC3, Initiative for CryptoCurrencies and Contracts](https://initc3.org/about) (Cornell Tech) | Blockchain security research across cryptography and systems |
| Columbia | [Cryptography Lab](https://www.cs.columbia.edu/crypto) (Tal Malkin) | Foundations of cryptography; part of the Columbia-IBM Center for Blockchain and Data Transparency |
| Harvard | Mikhail Lukin's neutral-atom group | [Error-corrected neutral-atom architecture (Nature, November 2025)](https://news.harvard.edu/gazette/story/2025/11/a-potential-quantum-leap/); alumni co-authored [Shor's algorithm with as few as 10,000 reconfigurable atomic qubits (arXiv 2603.28627)](https://arxiv.org/abs/2603.28627), which estimates P-256 discrete logs in days with 26,000 physical qubits |
| Princeton | [CAREER: Cryptography and Privacy in the Age of Quantum Computers](https://collaborate.princeton.edu/en/projects/career-cryptography-and-privacy-in-the-age-of-quantum-computers/) (NSF, 2018–2023, Mark Zhandry) | Quantum security proofs for classical constructions. Zhandry has since moved to NTT Research ([homepage](https://mzhandry.github.io/)) |

Yale, Penn and Dartmouth were checked; nothing found there was specific enough to blockchain post-quantum migration to list. Related non-Ivy work already used elsewhere in PQ Council: Caltech's 6,100-atom array and Google Quantum AI's secp256k1 estimates (see the [explainer](../pqcouncil/site/static/explainer.md)).

## Surveys

- [Quantum Disruption: an SoK of how post-quantum attackers reshape blockchain security and performance (arXiv 2512.13333)](https://arxiv.org/abs/2512.13333)
- [Lattice-based signature schemes for Bitcoin (Blockstream Research, ePrint 2026/1628)](https://eprint.iacr.org/2026/1628)
- [Hash-based multi-signatures for post-quantum Ethereum (Drake, Khovratovich, Kudinov, Wagner, ePrint 2025/055)](https://eprint.iacr.org/2025/055)
- [RFC 9958: Post-Quantum Cryptography for Engineers](https://rfc-editor.org/info/rfc9958)
