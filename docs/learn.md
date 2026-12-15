# Learning path: post-quantum cryptography for blockchains

Five steps, from "what does a quantum computer actually break" to reading Bitcoin and Ethereum proposals on your own. Each step has one easy read and one deeper one; the easy reads together take an afternoon. Checked on 2026-12-15.

This is background reading, not a scoring input. For the people behind the work, see [Researchers to follow](research.md#researchers-to-follow).

## 1. What a quantum computer breaks, and what it does not

Shor's algorithm breaks the maths behind every signature in use on blockchains today (elliptic curves, RSA, pairings). Grover's algorithm only weakens hashes and symmetric keys, and not by enough to matter in practice.

- Easy: Scott Aaronson, [Shor, I'll do it](https://scottaaronson.blog/?p=208). Shor's algorithm explained with nothing beyond arithmetic.
- Easy: PQ Council's [explainer](https://cofson.github.io/pq-council/explainer.html), sections "What a quantum computer actually breaks" and "How far away it is".
- Deeper: Craig Gidney, [How to factor 2048 bit RSA integers with less than a million noisy qubits](https://arxiv.org/abs/2505.15917) (arXiv 2505.15917). How resource estimates are made, and why they keep falling.
- Deeper: Filippo Valsorda, [A Cryptography Engineer's Perspective on Quantum Computing Timelines](https://words.filippo.io/crqc-timeline/). Why the deadline moved to around 2029.

You are done with this step when you can say why a Bitcoin address that has never spent is safer than one that has, and why SHA-256 itself is not the problem.

## 2. Hash-based signatures

The most conservative replacement: security rests only on the hash function, which blockchains already trust. Bitcoin's SHRINCS and Ethereum's leanXMSS and leanSPHINCS are all in this family.

- Easy: Mikhail Kudinov and Jonas Nick, [Hash-based Signature Schemes for Bitcoin](https://eprint.iacr.org/2025/2203) (ePrint 2025/2203), first sections. The authors describe it as a gentle introduction, from one-time signatures (Lamport, Winternitz) to SPHINCS+.
- Easy: PQ Council's [migration playbook](playbook.md), entries on Winternitz vaults and hash-based validator signatures, for what goes wrong in practice (missing checksums, reused leaves).
- Deeper: NIST [FIPS 205 (SLH-DSA)](https://csrc.nist.gov/pubs/fips/205/final), the standardised stateless scheme.

You are done when you can explain "stateful" versus "stateless", and why reusing a one-time key is fatal.

## 3. Lattice signatures and key exchange

Smaller and faster than hash-based signatures, and the basis of most deployed post-quantum cryptography (ML-KEM in TLS, ML-DSA and Falcon in NEAR, Algorand, Bittensor and the Cosmos SDK). They rest on a newer assumption, which is why the November 30, 2026 lattice result drew attention.

- Easy: Cloudflare, [Post-quantum cryptography is still safe](https://blog.cloudflare.com/pq-is-still-safe/) (December 2026). What the lattice result does and does not change.
- Easy: PQ Council's explainer, section "The November 30 lattice result, and what it changes".
- Deeper: Chris Peikert, [A Decade of Lattice Cryptography](https://eprint.iacr.org/2015/939) (ePrint 2015/939). The standard survey of SIS and LWE.
- Deeper: NIST [FIPS 203 (ML-KEM)](https://csrc.nist.gov/pubs/fips/203/final) and [FIPS 204 (ML-DSA)](https://csrc.nist.gov/pubs/fips/204/final).

You are done when you can say why some projects keep a hash-based fallback next to a lattice scheme.

## 4. Standards and the engineering of a transition

Picking an algorithm is the easy part. Key sizes, hybrid modes, wallets, hardware and old keys that nobody moves are the hard part.

- Easy: Filippo Valsorda, [(Post-Quantum) Cryptographic Right Answers](https://words.filippo.io/right-answers/). What to use today, in one page.
- Easy: [RFC 9958: Post-Quantum Cryptography for Engineers](https://rfc-editor.org/info/rfc9958).
- Deeper: Daniel J. Bernstein and Tanja Lange, [Post-quantum cryptography](https://eprint.iacr.org/2017/314) (Nature 549, 2017; free on ePrint). The classic overview, including the case for hybrid deployment.

You are done when you can explain what a hybrid signature is and why it costs more bytes.

## 5. How blockchains are doing it

Each chain combines the pieces above differently: new output types, account abstraction, keys added to existing accounts, or emergency recovery.

- Easy: PQ Council's [dashboard](https://cofson.github.io/pq-council/) and the explainer section "What the chains are doing", for where each chain stands.
- Bitcoin: [Design for a Bitcoin Cryptography Upgrade](https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338) (Delving Bitcoin, 2026-12-07), then [BIP-360](https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki) and [BIP-361](https://github.com/bitcoin/bips/blob/master/bip-0361.mediawiki).
- Ethereum: [lean Ethereum](https://blog.ethereum.org/2025/07/31/lean-ethereum), the roadmap at [pq.ethereum.org](https://pq.ethereum.org/), and Vitalik Buterin's [quantum emergency hard fork](https://ethresear.ch/t/how-to-hard-fork-to-save-most-users-funds-in-a-quantum-emergency/18901).
- Chains already live: [NEAR's ML-DSA access keys (NEP-645)](https://github.com/near/neps/pull/645) and [Algorand's Falcon specification](https://specs.algorand.co/crypto/crypto-falcon).

You are done when you can read a new proposal and place it in PQ Council's stages: discussion, proposal, scheduled, activated.

## Following the news

Primary sources move first; most press coverage repeats them a day later.

- Bitcoin: [Delving Bitcoin](https://delvingbitcoin.org/), the [bitcoindev mailing list](https://groups.google.com/g/bitcoindev) and [open BIP pull requests](https://github.com/bitcoin/bips/pulls).
- Ethereum: [ethresear.ch](https://ethresear.ch/), [Forkcast's PQAI page](https://forkcast.org/pqai/) and All Core Devs call notes on [Ethereum Magicians](https://ethereum-magicians.org/).
- Cryptography: the [IACR ePrint archive](https://eprint.iacr.org/) and the blogs listed in [Researchers to follow](research.md#researchers-to-follow).
- This project: the [CHANGELOG](../CHANGELOG.md) records every change to a score or a stage, with its source.
