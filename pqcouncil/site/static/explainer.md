# Post-quantum, explained for crypto: what breaks, what doesn't, and what the November lattice result changes

Dec 4, 2026, updated Dec 6, 2026 · Filip Dimitrijević

Quantum computers will not break blockchains. They will break the signatures that decide who owns what on them, and in most chains those signatures are the same kind that a large enough quantum computer solves outright.

This post explains, without assuming any physics or cryptography, what that means for crypto: what breaks and what does not, how far away it is, whose coins are already exposed, what "post-quantum" actually changes, and what the projects in the CoinGecko top 100 are doing about it. The numbers come from [PQ Council](https://github.com/Cofson/pq-council), an open-source tool that scans each project's code and on-chain admin keys, and from published research linked throughout.

It also covers the news of November 30, 2026, when Anthropic published a new quantum algorithm against the lattice problems behind two of the new post-quantum standards. The short version: it does not break anything in use, and it is a good reason to build systems that can change their cryptography without starting over.

## What a quantum computer actually breaks

A wallet is a pair of numbers: a private key you keep and a public key everyone can see. Spending means signing with the private key; the network checks the signature against the public key. The whole system rests on one assumption: you cannot work backwards from the public key to the private one.

For the signatures crypto uses today (ECDSA on secp256k1 in Bitcoin and Ethereum, Ed25519 in Solana, BLS in Ethereum's validators), that assumption is a math problem called the discrete logarithm. In 1994 Peter Shor showed that a quantum computer solves it, and factoring (RSA), efficiently. Not faster by a constant: efficiently, the way a calculator multiplies. Whoever runs Shor's algorithm on a public key gets the private key and can sign anything as its owner.

Two things are *not* broken in the same way:

- **Hash functions** (SHA-256, Keccak), which build addresses, mining and Merkle trees. The relevant quantum attack, Grover's algorithm, only gives a square-root speedup, and it parallelises badly. 256-bit hashes keep a comfortable margin.
- **Symmetric encryption** (AES), for the same reason.

So the quantum problem in crypto is narrow and serious: it is about **who can sign**. That covers users' accounts, validators' votes, bridges' multisigs, and the admin keys that can mint, freeze or upgrade a token.

There is a second, quieter problem for anything encrypted with today's key exchange: an attacker can record the traffic now and decrypt it once a quantum computer exists. This "harvest now, decrypt later" risk matters for privacy chains and encrypted messages, less for public ledgers, where the data is public anyway.

## How far away it is

Nobody knows the date. What is known is that the estimated size of the machine keeps shrinking, mostly through better algorithms and error correction rather than better hardware.

| Year | Target | Estimate | Source |
| --- | --- | --- | --- |
| 2019 | RSA-2048 | about 20 million noisy qubits, 8 hours | Gidney and Ekerå, as recapped in [Gidney 2025](https://arxiv.org/abs/2505.15917) |
| 2025 | RSA-2048 | under 1 million noisy qubits, under a week | [Gidney 2025](https://arxiv.org/abs/2505.15917) |
| 2026 | secp256k1 (Bitcoin, Ethereum) | 1,200 logical qubits and 90 million Toffoli gates, or fewer than 500,000 physical qubits | [Google Quantum AI, Babbush et al., ePrint 2026/625](https://eprint.iacr.org/2026/625) |
| 2026 | P-256 (a 256-bit curve like secp256k1) on neutral atoms | as few as 10,000 reconfigurable atomic qubits; a few days with 26,000 (RSA-2048 takes one to two orders of magnitude longer) | [Cain et al., arXiv 2603.28627](https://arxiv.org/abs/2603.28627) |
| Dec 2026 | secp256k1, the attack's core step (point addition) | 0.877 billion (as of December 10) on a qubits-times-Toffoli score, against 2.99 billion for Google's March circuit | [ECDSA.fail open benchmark](https://quantum.starkware.co/research/ecdsa-resource-estimates) |

The last row is an open competition that keeps shaving the core step of the attack: its record fell by about three and a half times between March and December 2026. It measures logical resources only; the hardware gap below is unchanged.

Chips good enough for error correction have about a hundred physical qubits (Google's Willow has 105, [PC Gamer](https://www.pcgamer.com/hardware/google-says-quantum-computing-will-crack-bitcoin-cryptography-sooner-than-expected-estimating-a-10-percent-chance-of-q-day-by-2032)). The largest devices hold more, but are not yet error-corrected computers: IBM's Condor chip has 1,121 qubits ([IBM, 2023](https://www.ibm.com/quantum/blog/quantum-roadmap-2033)) and a Caltech array trapped 6,100 atoms as qubits ([Caltech, 2025](https://www.pma.caltech.edu/news/caltech-team-sets-record-with-6100-qubit-array)). On qubit count alone the gap is no longer large: against the neutral-atom estimate of 10,000 to 26,000 qubits, the 6,100-atom array is short by a factor of about 1.6 to 4, and against Google's superconducting estimate of under 500,000 qubits, today's error-correctable chips are three to four orders of magnitude short. What is missing is running thousands of qubits as one error-corrected computer for days, which nobody has shown. But the target has moved by more than one order of magnitude in seven years, and building it is now an engineering race between several well-funded labs.

Two readings of the same facts are both honest. Ethereum Foundation researcher Justin Drake, a co-author of the Google paper, [put at least a 10% chance](https://www.pcgamer.com/hardware/google-says-quantum-computing-will-crack-bitcoin-cryptography-sooner-than-expected-estimating-a-10-percent-chance-of-q-day-by-2032) on a secp256k1 key being recovered by 2032. Others point out that no one has yet shown error-corrected qubits at anything near that scale. For a blockchain, the deciding fact is a different one: migrating takes years, because every user has to move their own funds. Google's paper and the November 30 review group both say to start now.

## Whose keys are already public

Shor's algorithm needs a public key. Whether yours is already on-chain depends on the chain, and on habits.

- **Bitcoin.** Modern addresses are a hash of the public key, so the key only appears when you spend. Coins become exposed at rest when an address is reused, when they sit in old pay-to-public-key outputs, or in Taproot outputs, which show the key by design.
- **Ethereum.** An account's public key can be recovered from the first transaction it sends, and the account keeps the same key forever. Every active account is exposed.
- **Solana.** The address *is* the Ed25519 public key. Every account that holds funds is exposed from the moment it receives them.

How much value that is, according to published measurements:

| Chain | Exposed today | What is counted | Source |
| --- | --- | --- | --- |
| Bitcoin | 6.04M BTC, 30.2% of supply (1.92M by output type, 4.12M by reuse and custody habits) | Coins whose key is visible at rest | [Glassnode, May 2026](https://research.glassnode.com/measuring-bitcoins-quantum-exposed-supply/) |
| Bitcoin | about 6.9M BTC | Reused addresses, pay-to-public-key, Taproot | [Project Eleven, 2026](https://blog.projecteleven.com/posts/the-quantum-threat-to-blockchains---2026-report) |
| Bitcoin | about 1.6M BTC in pay-to-public-key; about 10,200 BTC in outputs large enough to move the market | Legacy outputs only | [CoinShares, via The Block](https://www.theblock.co/post/388969/coinshares-says-only-10200-btc-face-real-quantum-risk) |
| Ethereum | 54.6% of execution-layer ETH; 61% of staked ETH withdraws to exposed accounts | Accounts that have sent a transaction (a lower bound) | [Jin et al., arXiv 2611.25663, November 2026 data](https://arxiv.org/abs/2611.25663) |
| Solana | all key-controlled accounts | Follows from the address format | [Project Eleven, 2026](https://blog.projecteleven.com/posts/the-quantum-threat-to-blockchains---2026-report) |
| XRP Ledger | 76.82B XRP (about three quarters of supply); 2.94% of supply exposed and dormant for 5+ years | Accounts that have signed with their current key; a community scan whose data is not published | [XRPL validator Vet, via Bitcoinist, April 2026](https://bitcoinist.com/new-ledger-scan-much-xrp-is-quantum-exposed/) |

The Bitcoin estimates differ by a factor of four because they count different things. The useful takeaway is the habit: a Bitcoin address used once and emptied once gives an attacker nothing to work with until you spend. On Ethereum and Solana there is no such habit; protection has to come from the protocol. The XRP Ledger sits in between: an account can switch to a new, never-revealed signing key and disable the old one without moving its funds, which is why its exposed share can shrink before any post-quantum upgrade.

## What "post-quantum" means

Post-quantum cryptography is ordinary software, run on ordinary computers, built on math problems for which no efficient quantum algorithm is known. It is not quantum technology. It replaces the signature and key-exchange schemes; hashes stay.

NIST published the first standards in August 2024 and has more in the pipeline:

| Scheme | What it does | Built on | Public key / signature | Status |
| --- | --- | --- | --- | --- |
| ML-KEM (Kyber) | Key exchange | Module lattices | 800 B key (level 1) | FIPS 203 |
| ML-DSA (Dilithium) | Signatures | Module lattices | 1,312 B / 2,420 B (ML-DSA-44) | FIPS 204 |
| FN-DSA (Falcon) | Signatures | NTRU lattices | 897 B / about 666 B (Falcon-512) | Being standardised |
| SLH-DSA (SPHINCS+) | Signatures | Hashes only | 32 B / 7,856 B (smallest set) | FIPS 205 |
| LMS, XMSS | Signatures, limited number per key | Hashes only | Small key / 1 to 3 KB | NIST SP 800-208 |
| For comparison: ECDSA | Signatures | Elliptic curves | 33 B / about 72 B | Broken by Shor |

Three things make this harder for blockchains than for websites:

1. **Size.** Signatures are 10 to 100 times larger. Every byte is stored by every node forever, so fees and block space change.
2. **Users move their own funds.** A website swaps its certificate overnight. A chain can add a new signature type, but each holder has to move coins to a new address, and lost or dormant coins never move.
3. **Trust in young math.** Lattices are the efficient choice, but they are younger than hash functions as a security assumption. Hash-based signatures rest on the most conservative assumption, at the price of size or of state that must never be reused.

The third point is exactly where the November news lands.

## The November 30 lattice result, and what it changes

On November 30, 2026, Anthropic published four theoretical papers on lattice cryptography, with a machine-checked Lean 4 formalization. The lead paper gives a quantum algorithm for random Module-LWE and Module-SIS over power-of-two cyclotomic rings, the problems under ML-KEM and ML-DSA, in quasi-polynomial time for small module rank ([report with links to the papers](https://quantumcomputingreport.com/anthropic-publishes-ai-discovered-quasi-polynomial-quantum-algorithm-for-structured-lattices/)). Claude models found the central result.

What it does **not** do: break ML-KEM or ML-DSA as deployed. The independent [Cryptography Incident Review Group](https://cirg.org/statements/1/) calls the attack "galactic": at the smallest standard parameters it costs vastly more than the best attacks known before, which were already far out of reach. The standards fix the ring degree at 256 and raise security by raising the rank, which this algorithm does not exploit well.

What it **does** change is long-term confidence. The speedup grows with the ring degree, so "bigger ring = safer" buys less against a quantum attacker than assumed. Justin Thaler of a16z, who leads the lattice-based Jolt proof system, [summed it up](https://techflowpost.com/en-US/article/35815/anthropic-quantum-algorithm-lattice-cryptography-a16z-zkp-security-boundaries) as good news for unstructured lattices, whose foundations the companion papers strengthen, and a worrying sign for module lattices in the long run, while today's security estimates stay where they were.

Two details matter for crypto specifically:

- **Signing keys in hardware.** ML-DSA protects its signing key with Module-LWE. If parameters ever need to change, a key inside a hardware wallet or HSM can only move once the device supports the new parameters. Proof systems have no such key.
- **Hashes are not automatically safe either.** In a separate result, Falko Strenzke found a classical multi-target attack on the SHA-256 message hashing of LMS and XMSS that cuts nominal security from 2^256 to about 2^156 at the limit ([IACR ePrint 2026/2635](https://eprint.iacr.org/2026/2635)). Still wildly impractical, but no SHA-2 parameter set stays at the level it claimed.

The papers also treat NTRU rank-one submodules; the review statement does not discuss Falcon (FN-DSA), so its position is open.

The review group's advice is the most useful part: keep migrating, because waiting prolongs reliance on schemes that quantum computers do break; use the highest security level you can; combine schemes with different math (hybrids); and design systems that can swap a scheme quickly. For blockchains, that last point is the whole game.

## What the chains are doing

PQ Council scans the code of the 35 top-100 chains whose source is public and scores each from 0 to 100: Shor-broken cryptography in the paths that decide ownership or consensus costs the most points, post-quantum code in production and an adopted migration plan earn them back ([method](https://cofson.github.io/pq-council/method.html)). As of mid-December 2026:

- **3 chains score A**: Pearl (90), Algorand (85) and NEAR (80), each with post-quantum signatures already usable on mainnet.
- **5 score B**: Bittensor (75), whose opt-in post-quantum accounts are live on mainnet; BNB Smart Chain (68), whose released client ships post-quantum signature checks for smart accounts (on testnet since December 21); and the Cosmos Hub, Stellar and Sui (63 each).
- **27 score C**, Bitcoin and Ethereum among them.
- By plan: 4 have activated one, 17 have a written proposal, 8 are at discussion, 6 have nothing public. None has scheduled an activation; several now have target dates (below).

The approaches worth copying, all with primary sources in the [migration playbook](https://github.com/Cofson/pq-council/blob/main/docs/playbook.md):

| Approach | Who | Stage |
| --- | --- | --- |
| Add a PQ key to an existing account instead of moving funds | [NEAR, ML-DSA-65 access keys](https://github.com/near/neps/pull/645) | Mainnet |
| Native PQ accounts, first through scripts | [Algorand, Falcon](https://specs.algorand.co/crypto/crypto-falcon) | Mainnet |
| Opt-in PQ accounts plus binding a PQ key to an existing address | [Bittensor, ML-DSA-65 and Falcon](https://x.com/opentensor/status/2129320891284627885) | Mainnet |
| PQ account keys plus in-place validator key rotation | [Cosmos SDK, ML-DSA](https://docs.cosmos.network/sdk/latest/keys/post-quantum-keys) | Released |
| Outputs that never show a key until spent | [Bitcoin BIP-360 (P2MR)](https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki) | Specification |
| Hash-based vaults with what the chain already has | [Solana Winternitz vaults](https://github.com/blueshift-gg/winterwallet), [Bitcoin Cash Quantumroot](https://bitcoincashresearch.org/t/quantumroot-quantum-secure-vaults-for-bitcoin-cash/1663) | Released / mainnet |
| Smart accounts first, then retire ECDSA | [Ethereum and the OP Stack](https://optimism.io/blog/a-post-quantum-roadmap-for-the-superchain) | Specification |
| Rescue dormant accounts by proving the seed in zero knowledge | [Mysten Labs research, ePrint 2025/1368](https://eprint.iacr.org/2025/1368) | Research |
| A plan for the day the attack arrives early | [XRP Ledger roadmap](https://ripple.com/insights/post-quantum-readiness-on-the-xrp-ledger/) | Specification |

The November result reorders this list a little. Chains that bet on one module-lattice scheme (ML-DSA) are fine today and should keep a second option ready. Chains that kept hash-based or multi-scheme paths, and above all chains that can rotate keys in place, are the ones best placed to follow whatever cryptanalysis finds next.

## The first week of December: deadlines move

Three days after the lattice papers, the story changed from mathematics to schedules.

- **December 2.** The NSA told owners of US national security systems to "immediately accelerate" the move to post-quantum cryptography, citing discoveries disclosed by frontier AI companies; a joint statement with CISA and the National Cyber Director said they "do not present an immediate and widespread threat". Eight technology companies, Anthropic, OpenAI, Google, Microsoft, Apple, Amazon, Cloudflare and Oracle among them, asked every organisation to accelerate its migration.
- **December 5.** OpenAI and Anthropic said the weaknesses their unreleased models found are in the underlying mathematics of some internet cryptography, have always existed, do not affect the NIST post-quantum standards and are unrelated to the lattice papers. They did not name the algorithms. Both moved their own migration up to the first half of 2027 ([The Block](https://www.theblock.co/news/ecosystems/2026-12-05-openai-anthropic-say-their-ai-models-found-weaknesses-in-internet-cryptography-as-binance-river-move-coins-450786)).
- **December 6.** The Ethereum Foundation said BN254, the pairing curve behind most zero-knowledge proof verifiers on Ethereum (Groth16, PLONK), should now be treated as insecure even against classical, non-quantum attackers; Ethereum L1 itself is not at risk. It asked Tornado Cash users to withdraw calmly in the coming weeks, RAILGUN and Privacy Pools users to follow those projects' guidance, and rollups, bridges and apps that use BN254 proofs on any chain to re-examine their defences ([Ethereum Foundation](https://blog.ethereum.org/2026/12/06/bn254-security-warning)). PQ Council already counts BN254 as Shor-broken; this moves it from a quantum risk to a present one.

The chains answered within days:

| Chain | What was announced (December 2026) | Stage in PQ Council |
| --- | --- | --- |
| Bitcoin | Nine developers, including Pieter Wuille and Matt Corallo, made post-quantum signatures their top priority; drafts for a scheme, Script support and a new output type by the end of January 2027 | Proposal (BIP-360, BIP-361), unchanged |
| Ethereum | A draft moving validators to hash-based signatures (EIP-8530) on December 3; on December 8 the Foundation said it favours the Hegota fork on mainnet in Q1 2027, giving accounts hash-based signatures, with the consensus layer to follow ([Ethereum Foundation](https://blog.ethereum.org/2026/12/08/pqai-2)) | Proposal: a favoured target, no fork date yet |
| Solana | Post-quantum protection for assets on mainnet targeted by March 31, 2027 through pre-registered recovery keys; post-quantum consensus by the end of 2027 ([Solana Foundation](https://solana.com/news/solana-is-going-post-quantum)) | Proposal: a target, not a scheduled activation |
| BNB Chain | BEP-713: four phases, from verification tools on testnet around January 2027 to opt-in post-quantum keys that keep addresses ([BNB Chain](https://www.bnbchain.org/en/blog/bnb-chains-next-steps-in-post-quantum-security)) | Proposal, was none (score 50 to 58). Since December 17 the client ships ML-DSA and SLH-DSA verification for smart accounts (BEP-736, Hooke hard fork), live on testnet December 21, mainnet targeted for mid to late January 2027: 68 |
| Zcash | "Bonsai", a hash-based SPHINCS variant for transparent payments, possibly before the end of 2026 ([Bonsai](https://bonsai.zakura.com/)) | Proposal, unchanged |
| Polygon | Post-quantum signature verification on a devnet; roadmap due early 2027 | Discussion, was none (score 50 to 53) |
| Arbitrum | Offchain Labs (December 4) has a post-quantum working group, names a hash-based SPHINCS-family scheme as the leading candidate and will publish a roadmap aligned with Ethereum's ([Offchain Labs](https://offchain.io/blog/news/Post-Quantum-Cryptography)) | Discussion, was none (score 45 to 48) |
| Avalanche | Post-quantum authentication for smart-contract wallets and signing on the P-Chain and X-Chain, no date | Discussion, unchanged |
| Injective | Will adopt NIST lattice-based signatures | Not scannable: source is private |

Custodians moved first. Binance began moving cold-wallet funds to addresses whose public keys have never appeared on-chain and committed at least US$10 million to post-quantum grants; River moved about 32,000 BTC off a cold address whose key was public. That is the advice of the "Whose keys are already public" section, applied at scale.

Two new papers are worth knowing. A Hamburg physicist counted the quantum states the November lattice algorithm would need and confirmed it cannot run at standard sizes ([arXiv 2612.02416](https://arxiv.org/abs/2612.02416)). A Tsinghua team gave a quasi-polynomial quantum algorithm for the lattice isomorphism problem on Z^n ([ePrint 2026/3129](https://eprint.iacr.org/2026/3129)); it hits schemes built on that problem, whose best-known candidate, HAWK, had already been withdrawn, and not ML-DSA, Falcon or SLH-DSA.

## The second week of December: from pledges to drafts

- **December 7.** Ten Bitcoin developers, led by Antoine Poinsot and including Pieter Wuille, posted a [design for a Bitcoin cryptography upgrade](https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338): a new output type in which every coin must carry a SHRINCS spending path (hash-based, built only on SHA-256) and may add a path on the larger P-521 curve that the network could later switch off. secp256k1 is left out. On December 10 SHRINCS itself was [submitted to the BIPs repository](https://github.com/bitcoin/bips/pull/2407) (no BIP number yet). Bitcoin stays at proposal: no activation is scheduled.
- **December 17.** After pushback, Pieter Wuille posted a revision called Waystone on Delving Bitcoin ([report](https://decrypt.co/385362/bitcoin-developers-drop-tripwire-in-revised-quantum-era-upgrade-plan-dubbed-waystone)). It drops the Tripwire, the rule that would have switched off P-521 paths, and makes the SHRINCS path optional rather than required; wallets can use P-521, SHRINCS or both. A voluntary Tripwire is left for separate discussion. Still a draft: Bitcoin stays at proposal.
- **December 9.** Figure and the Provenance Blockchain Foundation [published a three-phase plan](https://www.globenewswire.com/news-release/2026/12/09/3418779/0/en/figure-provenance-blockchain-publish-post-quantum-migration-plan.html) to move Provenance's validator and account keys to ML-DSA through Cosmos SDK v0.55, with targets of Q1 2027 for the upgrade and Q2 2027 for validators and new accounts; no governance vote yet, so proposal. The same day Parity [set a target](https://www.parity.io/blog/preparing-polkadot-for-the-post-quantum-era) to make ML-DSA account keys available for adoption across Polkadot's parachains by the end of Q1 2027. Proposal, unchanged.
- **December 11.** Chainalysis [counted](https://www.chainalysis.com/blog/quantum-vulnerable-bitcoin-addresses-december-2026/) more than US$30 billion of bitcoin moved out of addresses with exposed public keys in about a week, across more than 610,000 transactions, cutting the share of supply in such addresses from 35.9% to 33%. Moving to a fresh address hides the key again; it does not make the coins post-quantum.
- **December 14.** Ethereum launched hegota-devnet-0, the first devnet with the post-quantum-only Hegotá scope: hash-based frame transactions (EIP-8141), a way for an existing account to switch off its ECDSA key (EIP-7851), a limit on ecrecover (EIP-8151) and validator key registration (EIP-8483). The final scope is due on December 17 ([Forkcast](https://forkcast.org/pqai/)). The Solana Foundation's [update](https://solana.com/news/post-quantum-update-december-14) the same day listed proposals to pay fees with post-quantum signatures and double the transaction size, an Anza prototype cluster at 18,000 transactions per second, and a Squads Falcon-512 signer on mainnet.
- **Bittensor** is the one chain whose stage changed this week: its opt-in ML-DSA-65 and Falcon accounts have been live on mainnet since November ([Opentensor Foundation](https://x.com/opentensor/status/2129320891284627885)), which PQ Council now counts as activated (score 50 to 75). Its block-production and finality keys are due to switch to post-quantum on December 17; existing accounts stay classical unless their holders move.

## The third week of December: claims about the curves themselves

Two kinds of news this week are easy to confuse with the quantum threat. Neither changes a score.

- **December 11. A key leak without any new mathematics.** Researchers from Fraunhofer SIT, Ruhr University Bochum and other German institutions [recovered 410,566 private keys](https://arxiv.org/abs/2612.18307) from about 10.7 billion public signatures, because the signing software produced predictable or repeated one-time numbers (nonces). Most of the keys were empty Cardano keys; 678 Bitcoin Taproot keys held about 102.8 BTC, 98% of the funds found. The lesson is about wallet software, not about the curves: a key signed with a broken nonce generator stays exposed after the software is fixed, so the funds have to move. Ledger fixed a nonce flaw in its Bitcoin app (versions before 2.6.0, Taproot sends) the same week and told affected users to move their coins; whether those were among the 678 keys has not been shown.
- **December 16. Claims of faster classical attacks on elliptic curves.** Kaiyi Zhang (Tsinghua University) posted a preprint claiming a subexponential classical algorithm for the elliptic-curve discrete logarithm, the third such claim in about a month, after papers from Ruhr University Bochum and Zhejiang University. The same day, Justin Drake [said](https://www.theblock.co/news/ecosystems/2026-12-17-ethereum-foundation-researchers-found-a-much-more-devastating-attack-on-elliptic-curve-cryptography-justin-drake-says-455926) seven Ethereum Foundation researchers had found an unpublished, "much more devastating" attack and were assessing it before going public; he named only BN254 and told custodians holding others' funds under exposed keys to move them. None of these results has been independently confirmed or published in a form others can check.

If any of them holds up, the risk would no longer wait for a quantum computer: every exposed elliptic-curve key would be in scope, and the migrations tracked here would become urgent rather than early. PQ Council keeps its scores on the quantum threat until a classical break is confirmed, and will say so here when that changes.

**December 22: notes on the Bitcoin design.** Anthropic published [crypto-notes](https://github.com/anthropics/crypto-notes), 222 working notes shared without peer review. One reviews the December 7 Bitcoin design: it reports that wallets could in effect opt out of the Tripwire, and that a backup path alone is not enough for coins shared by two or more parties, such as payment channels. The developers had already dropped the Tripwire in Waystone on December 17, so that point is settled; the point about shared coins still applies to the optional SHRINCS path. Another note asks whether Zcash could be rebuilt from post-quantum parts. These are review comments on a draft, not a break, and Bitcoin's stage does not change.

## The part nobody talks about: who holds the master keys

A chain can migrate every user and still be exposed through its tokens. Stablecoins and tokenised assets have admin keys that can mint, freeze, seize or upgrade the contract. Those are ordinary keys too, and a quantum attacker who recovers one can act in that role.

PQ Council reads who holds those roles straight from chain state, on Ethereum, BNB Chain, Solana and TRON. A snapshot from early December 2026:

| Token | Who holds the keys |
| --- | --- |
| USDT on Ethereum | Owner is a 3-of-6 multisig of single keys |
| USDT on TRON | Owner is a 2-of-3 multisig of single keys |
| USDC, EURC on Ethereum | Owner, blacklister and proxy admin are single keys; some keys have never signed, so their public key is not yet on-chain |
| USDC, USDT, PYUSD, USD1, EURC on Solana | Mint and freeze authorities are single Ed25519 keys, exposed from the start |
| PYUSD, USDG, PAXG on Ethereum | Pause and asset-protection roles are single keys; USDG and PAXG changes go through a 1-day timelock proposed by a single key |
| USDe, ENA | Behind a 1-day timelock controlled by a 5-of-10 Safe |
| USDY | Admin held by a 4-of-7 Safe; one pauser is a 1-of-9 Safe |
| RLUSD | Ripple's own weighted multisigs of single keys: admin and upgrades need 7 of 26 weight across 11 signers; pause, clawback and one minter need only 2 signatures out of 22 or 31 |
| DAI, USDS, SKY | Controlled by governance contracts; USDS and SKY behind a 2-day timelock |

Three things to read from this. A multisig of ECDSA keys is not post-quantum: it raises the bar from one key to several, and each one falls the same way. A key held in an HSM or by MPC custody is still one key on-chain. And a timelock does not remove the exposure; it gives holders a day or two to react.

The full tables, with addresses and block numbers, are on each token's page on the [PQ Council dashboard](https://cofson.github.io/pq-council/).

## What to do now

**If you hold crypto**

- Bitcoin: use each address once, and never leave a balance on an address you have spent from. Coins in fresh addresses give an attacker nothing until you spend.
- Ethereum and Solana: you cannot hide your key, so follow your wallet's post-quantum plans and move when your chain offers PQ accounts. Smart-contract wallets that can change their signature scheme are the easiest path.
- Staking ETH: under the December drafts (EIP-8530, EIP-8483), each validator must register a post-quantum key before the migration fork, and only compounding (0x02) validators can register. Unregistered validators are exited at the fork and wait a long time to withdraw; 0x00 validators, which have no withdrawal address, stay locked. No fork date is set yet, but switching 0x00 and 0x01 credentials is possible today. If you stake through a provider, ask how they will register.
- Keep seed phrases. Several rescue designs, like the EdDSA seed proof above, work only if you still hold the seed, not just the key.

**If you build a chain or a wallet**

- Make the signature scheme a parameter, not a constant. Accounts that can add or rotate a key in place (NEAR, Cosmos) migrate without moving funds.
- Ship more than one PQ option, ideally on different math: a lattice scheme for size, a hash-based one as the conservative fallback.
- Plan for the coins that will never move. Every chain will have to decide what happens to them.

**If you issue a token**

- Publish who holds your admin roles and how you would rotate them. Put upgrade and mint powers behind a timelock and a multisig, and plan for keys that can switch to PQ signatures.
- Remove signature paths that only accept ECDSA, like permit and transfer-with-authorization, or make them accept smart-account signatures (ERC-1271), so holders who move to PQ accounts are not left exposed.

The common thread is the one the review group named on November 30: crypto agility. Nobody can promise which math will hold for fifty years. A system that can change its cryptography without a hard reset can follow whatever the research finds.

## Learn more

What researchers are publishing is collected on the [News page](https://cofson.github.io/pq-council/news.html). New to this? The [learning path](https://github.com/Cofson/pq-council/blob/main/docs/learn.md) goes from what Shor's algorithm breaks to reading Bitcoin and Ethereum proposals in five steps, and the [reading list](https://github.com/Cofson/pq-council/blob/main/docs/research.md) names the researchers worth following.

## Method, limits and sources

PQ Council finds cryptography by scanning source code; it does not run nodes or test exploits. Scores measure readiness to migrate, not how secure a chain is today. Exposure figures are copied from the publications linked above, not measured by PQ Council. Key-holder data comes from read-only calls against public nodes; it shows which keys hold which role, not who the people or companies behind them are. Four of the top 100 cannot be scanned: three because their code is closed (Hyperliquid, Pi Network, Injective), and one because there is no on-chain token (BFUSD). Figure's HELOC token is covered through its chain, Provenance, profiled since December 23.

Sources:

- [Gidney, How to factor 2048 bit RSA integers with less than a million noisy qubits (2025)](https://arxiv.org/abs/2505.15917)
- [Babbush et al., Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities (IACR ePrint 2026/625)](https://eprint.iacr.org/2026/625)
- [Google Research, Safeguarding cryptocurrency by disclosing quantum vulnerabilities responsibly (March 31, 2026)](https://research.google/blog/safeguarding-cryptocurrency-by-disclosing-quantum-vulnerabilities-responsibly/)
- [Cryptography Incident Review Group, statement of November 30, 2026](https://cirg.org/statements/1/)
- [Quantum Computing Report on Anthropic's lattice papers](https://quantumcomputingreport.com/anthropic-publishes-ai-discovered-quasi-polynomial-quantum-algorithm-for-structured-lattices/)
- [Justin Thaler on lattice Jolt and the new attack (TechFlow translation)](https://techflowpost.com/en-US/article/35815/anthropic-quantum-algorithm-lattice-cryptography-a16z-zkp-security-boundaries)
- [Strenzke, A Kelsey–Kohno Attack Variant against SHA-2 Message Digests in HSS/LMS and XMSS (IACR ePrint 2026/2635)](https://eprint.iacr.org/2026/2635)
- [Glassnode, Measuring Bitcoin's quantum-exposed supply](https://research.glassnode.com/measuring-bitcoins-quantum-exposed-supply/)
- [Project Eleven, The Quantum Threat to Blockchains, 2026 report](https://blog.projecteleven.com/posts/the-quantum-threat-to-blockchains---2026-report)
- [Jin et al., Correctable Enrollment and One-Transaction Seed Proofs for Ethereum's Post-Quantum Migration (arXiv 2611.25663)](https://arxiv.org/abs/2611.25663)
- [ECDSA.fail: resource estimates for the core step of Shor's algorithm on secp256k1](https://quantum.starkware.co/research/ecdsa-resource-estimates)
- [The Block: OpenAI and Anthropic disclosure; Binance and River move coins (December 5, 2026)](https://www.theblock.co/news/ecosystems/2026-12-05-openai-anthropic-say-their-ai-models-found-weaknesses-in-internet-cryptography-as-binance-river-move-coins-450786)
- [Ethereum Foundation: BN254 security warning (December 6, 2026)](https://blog.ethereum.org/2026/12/06/bn254-security-warning)
- [IRTF CFRG: Pairing-Friendly Curves (draft 16), BN254 at about 100 bits](https://datatracker.ietf.org/doc/html/draft-irtf-cfrg-pairing-friendly-curves)
- [Solana Foundation: Solana is going post-quantum](https://solana.com/news/solana-is-going-post-quantum)
- [BNB Chain: next steps in post-quantum security (BEP-713)](https://www.bnbchain.org/en/blog/bnb-chains-next-steps-in-post-quantum-security)
- [Offchain Labs: Preparing Arbitrum for Post-Quantum Cryptography](https://offchain.io/blog/news/Post-Quantum-Cryptography)
- [Zakura: Bonsai, a post-quantum signature for Zcash transparent](https://bonsai.zakura.com/)
- [Umezulike et al., private keys recovered from flawed signature nonces (arXiv 2612.18307)](https://arxiv.org/abs/2612.18307)
- [The Block: Justin Drake on an unpublished Ethereum Foundation attack on elliptic curves (December 17, 2026)](https://www.theblock.co/news/ecosystems/2026-12-17-ethereum-foundation-researchers-found-a-much-more-devastating-attack-on-elliptic-curve-cryptography-justin-drake-says-455926)
- [Kaiyi Zhang: Elliptic Curve Discrete Logarithms in L[1/2] Time (preprint)](https://github.com/kzoacn/math/releases)
- [BNB Chain: Introducing the Hooke hardfork (December 17, 2026)](https://www.bnbchain.org/en/blog)
- [Anthropic Frontier Red Team: Discovering cryptographic weaknesses with Claude (July 28, 2026)](https://www.anthropic.com/research/discovering-cryptographic-weaknesses)
- [Anthropic: Four papers on lattices, a Lean 4 formalization (November 30, 2026)](https://github.com/anthropics/formal-math/tree/main/lattices)
- [Riedinger, Thermodynamic limits of a quasi-polynomial quantum algorithm for module lattices (arXiv 2612.02416)](https://arxiv.org/abs/2612.02416)
- [Jiang, Wang, Wang, Quantum Algorithms for Orthogonal Lattice Decomposition (IACR ePrint 2026/3129)](https://eprint.iacr.org/2026/3129)
- [PQ Council source, reports and migration playbook](https://github.com/Cofson/pq-council)
