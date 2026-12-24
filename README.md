<img src="pqcouncil/site/static/logo.svg" alt="PQ Council logo: a magnifying glass whose lens is a lattice" width="72" align="right">

# PQ Council

[![ci](https://github.com/Cofson/pq-council/actions/workflows/ci.yml/badge.svg)](https://github.com/Cofson/pq-council/actions/workflows/ci.yml)
[![license](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

**Post-quantum readiness of crypto networks and financial institutions: who is replacing the cryptography a quantum computer would break, how far each has got, and where every claim comes from.**

PQ Council has three parts, each a section of the [dashboard](https://pqcouncil.com/):

| Part | What it covers | On the dashboard | In this repository |
|---|---|---|---|
| **Learn** | What a quantum computer breaks and what it does not, the replacement schemes, timelines, and researchers' latest work | [Explainer](https://pqcouncil.com/explainer.html), [Learning path](https://pqcouncil.com/learn.html), [News](https://pqcouncil.com/news.html) | [`docs/learn.md`](docs/learn.md), [`docs/research.md`](docs/research.md) |
| **Crypto** | The CoinGecko top 100: chains scanned from source, tokens through their host chains, issuer keys, scores and plans (the rest of this README) | [Crypto overview](https://pqcouncil.com/crypto.html), [Portfolio report](https://pqcouncil.com/portfolio.html), [Playbook](https://pqcouncil.com/playbook.html), [Method](https://pqcouncil.com/method.html) | `pqcouncil/`, `registry/coingecko-top100.yaml`, `reports/` |
| **Institutions** | The 100 largest banks, 64 internationally active insurance groups and 20 payment networks: public TLS and what they document, scored, with one page per institution | [Institutions](https://pqcouncil.com/institutions.html) | [`docs/institutions-plan.md`](docs/institutions-plan.md), `registry/largest-banks-2026.yaml`, `registry/payment-networks-2026.yaml`, `tools/tlsprobe/` |

## Crypto: the CoinGecko top 100

**Which parts of a blockchain break when elliptic curves do, how far each chain is from fixing it, and what holders can do today.**

PQ Council scans the source code of blockchain clients and produces, for each chain:

- an **inventory** of every quantum-vulnerable primitive, located down to file and line, grouped by protocol layer;
- a **component map** covering spending authority, consensus, block propagation, P2P, privacy features and precompiles, with what an attacker gains in each and how it can migrate;
- a **PQ readiness score** (0–100) with a breakdown that shows where every point came from;
- **user actions**: concrete steps holders can take before the protocol migrates;
- for tokens, an **issuer contract review**: admin keys, ECDSA signature paths, ERC-1271 support and the levers an issuer has for a migration.

It runs across the **CoinGecko top 100** from a reviewed registry and publishes a leaderboard, plus a **dashboard for business readers**: a plain-language briefing per asset and a portfolio exposure report that exports to PDF.

> **Status: v1.0.** Every score is reviewed and locked ([changelog](CHANGELOG.md)); the method is open for [independent review](docs/review.md). 35 top-100 chains are scanned directly (Ethereum with four clients, Solana with two; plus the OP Stack as host for Base, OP Mainnet and World Chain tokens), from 58 repositories, plus host chains for exchange tokens (X Layer, Whitechain, Morph, KCC). 95 of the 100 tracked assets are covered: 35 directly and 60 through their host chains, 18 of which also have an issuer contract review. Every chain report links prior art from the [migration playbook](docs/playbook.md), and Bitcoin, Ethereum and Solana show published estimates of the value behind already-revealed keys. See the [roadmap](#roadmap).

---

## Why now

In December 2026 the NSA told operators of national security systems to accelerate their move to post-quantum cryptography, and Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI and Oracle publicly backed NIST's PQC standards. Cryptocurrencies are exposed in a particular way: their public keys are published on-chain, signatures authorise irreversible transfers, and migration needs coordinated forks plus action from every holder.

For a blockchain, "migrating to PQC" is not a single library swap. Signatures, validator votes, block propagation, P2P handshakes, stealth addresses, confidential amounts, ZK proof systems and the precompiles that smart contracts call can each rest on elliptic curves or pairings. Each chain combines these differently, and PQ Council shows that combination chain by chain.

## Leaderboard (snapshot, 6 Dec 2026; scores locked in [`data/score-lock.json`](data/score-lock.json))

Full table with per-asset coverage: [`reports/index.md`](reports/index.md).

| Asset | Client(s) | Score | Prod. files with Shor-broken crypto | Migration plan |
|---|---|---|---|---|
| PEARL | [pearl](reports/chains/pearl.md) | 90 | 11 | activated |
| ALGO | [go-algorand](reports/chains/go-algorand.md) | 85 | 121 | activated |
| NEAR | [nearcore](reports/chains/nearcore.md) | 80 | 53 | activated |
| SUI | [sui](reports/chains/sui.md) | 63 | 140 | proposal |
| XLM | [stellar-core](reports/chains/stellar-core.md) | 63 | 25 | proposal |
| ATOM | [cosmos-hub](reports/chains/cosmos-hub.md) | 63 | 64 | proposal |
| CC | [canton](reports/chains/canton.md) | 58 | 36 | proposal |
| TRX | [java-tron](reports/chains/java-tron.md) | 58 | 70 | proposal |
| XRP | [rippled](reports/chains/rippled.md) | 58 | 25 | proposal |
| BNB | [bsc](reports/chains/bsc.md) | 58 | 170 | proposal |
| BCH | [bitcoin-cash-node](reports/chains/bitcoin-cash-node.md) | 53 | 35 | proposal |
| BTC | [bitcoin-core](reports/chains/bitcoin-core.md) | 53 | 68 | proposal |
| HBAR | [hedera](reports/chains/hedera.md) | 53 | 63 | proposal |
| XDC | [xdposchain](reports/chains/xdposchain.md) | 53 | 149 | proposal |
| POL | [polygon-pos](reports/chains/polygon-pos.md) | 53 | 186 | discussion |
| ADA | [cardano](reports/chains/cardano.md) | 51 | 228 | discussion |
| SOL | [agave](reports/chains/agave.md) + [firedancer](reports/chains/firedancer.md) | 51 | 453 | proposal |
| M | [memecore](reports/chains/memecore.md) | 50 | 158 | none found |
| TAO | [subtensor](reports/chains/subtensor.md) | 50 | 181 | none found |
| DOT | [polkadot-sdk](reports/chains/polkadot-sdk.md) | 48 | 316 | proposal |
| ETH | [go-ethereum](reports/chains/go-ethereum.md) + [reth](reports/chains/reth.md) + [lighthouse](reports/chains/lighthouse.md) + [prysm](reports/chains/prysm.md) | 48 | 692 | proposal |
| ZEC | [zebra](reports/chains/zebra.md) | 48 | 100 | proposal |
| ARB | [nitro](reports/chains/nitro.md) | 48 | 54 | discussion |
| CRO | [cronos](reports/chains/cronos.md) | 45 | 83 | none found |
| DOGE | [dogecoin](reports/chains/dogecoin.md) | 45 | 27 | none found |
| ETC | [core-geth](reports/chains/core-geth.md) | 45 | 146 | none found |
| LTC | [litecoin](reports/chains/litecoin.md) | 45 | 76 | none found |
| AVAX | [avalanchego](reports/chains/avalanchego.md) | 43 | 155 | discussion |
| BDX | [beldex](reports/chains/beldex.md) | 43 | 160 | discussion |
| ICP | [ic](reports/chains/ic.md) | 43 | 216 | discussion |
| KAS | [rusty-kaspa](reports/chains/rusty-kaspa.md) | 43 | 55 | discussion |
| NIGHT | [midnight](reports/chains/midnight.md) | 43 | 93 | discussion |
| STX | [stacks-core](reports/chains/stacks-core.md) | 43 | 62 | discussion |
| XMR | [monero](reports/chains/monero.md) | 43 | 126 | discussion |
| FIL | [lotus](reports/chains/lotus.md) | 40 | 57 | none found |
| GRAM | [ton](reports/chains/ton.md) | 40 | 107 | none found |
| MNT | [mantle](reports/chains/mantle.md) | 40 | 307 | none found |

Plan statuses are sourced from public announcements or from the code; each chain report links its source.

**How to read it.** Every chain loses the same 60 points, because some Shor-broken primitive authorises spends or consensus on all of them. The spread comes from post-quantum code that is already live, from mitigations (key rotation, hash-hidden keys, account abstraction) and from how far each migration plan has got. **Algorand** (native Falcon-1024 transactions since consensus v42), **NEAR** (ML-DSA access keys since protocol 2.13) and **Pearl** (an XMSS signature opcode in P2MR scripts since its April 2026 launch) are the scanned chains with PQ signatures activated on mainnet. Bitcoin Cash users can already opt into hash-based Quantumroot vaults in script. The **Cosmos stack** has shipped ML-DSA for accounts and consensus keys; the Hub runs an earlier SDK and verifies ML-DSA only for counterparty chains. A chain with several clients takes its weakest client's score; Ethereum is scanned as go-ethereum, reth, Lighthouse and Prysm, and Solana as Agave and Firedancer. Tokens score as their weakest host chain.

### Selected findings

- **Solana:** an address *is* its Ed25519 public key, so every account is exposed from creation. The QUIC transport is explicitly restricted to X25519 (`tls-utils`), which rules out hybrid ML-KEM.
- **Ethereum:** beyond EOAs, the EVM precompiles (ecrecover, BN254, BLS12-381, KZG, P256VERIFY) pass their weakness on to every rollup verifier, bridge and smart wallet that uses them.
- **XRP Ledger:** the `ConfidentialTransfer` amendment hides token balances with ElGamal and Pedersen proofs. A quantum attacker could decrypt recorded balances and forge hidden supply.
- **Litecoin:** MWEB's Pedersen commitments and Bulletproofs could be forged, allowing undetectable inflation *inside* MWEB.
- **Bitcoin:** BIP324 P2P encryption is exposed to harvest-now-decrypt-later, a privacy risk rather than a risk to funds. MuHash UTXO-set commitments rest on discrete log.
- **Ethereum consensus:** every attestation, sync-committee signature and builder bid is BLS. Validators with legacy 0x00 withdrawal credentials are controlled by a BLS key, so moving them to an execution address is an action stakers can take today.
- **Monero:** a public address carries the spend and view keys, and amounts sit in Pedersen commitments with no turnstile. A quantum attacker could spend outputs, inflate supply undetectably and deanonymise recorded history. FCMP++ adds some forward secrecy but is not post-quantum.
- **Zcash:** Orchard and Ironwood use Halo2 over Pallas/Vesta, and Sapling uses Groth16 over BLS12-381; all of them fall to Shor, but the turnstile bounds what can leave a pool. Zebra's code has no PQ primitives yet; PQ signature opcodes are targeted for January 2027.
- **Kaspa:** addresses are public keys (P2PK), so every used address is exposed, and block headers commit to the UTXO set with MuHash.
- **Hedera:** consensus events are signed with RSA-3072 node keys, while hashing (SHA-384) is already quantum-safe.
- **Arbitrum (L2):** fraud proofs bisect over Keccak-hashed state and are not broken by Shor. Exposure sits in EOAs, sequencer and batch-poster keys, the AnyTrust BLS committee, and the L1 contracts' admin keys.
- **Bittensor:** the code contains a hashed-accounts pallet with ML-DSA and Falcon verification; whether it is enabled on mainnet was not verified.
- **Cardano:** block signing uses Sum-KES built on Ed25519. Forward security protects past periods from key theft, not from Shor, because the KES verification key is published in the operational certificate. Leader election uses an elliptic-curve VRF, and IOR is researching a post-quantum replacement.

### Issuer contracts

Tokens inherit their host chain's exposure and add their own: privileged keys, and paths that move value on an ECDSA signature. [`reports/index.md`](reports/index.md#issuer-contract-reviews) has the full table.

| Token | Admin roles | ECDSA signature paths | ERC-1271 | Upgradeable | Freeze |
|---|---|---|---|---|---|
| USDC, EURC (Circle) | 4 | permit, EIP-3009, ecrecover | yes | yes | yes |
| PYUSD, PAXG, USDG (Paxos) | 4 | permit, EIP-3009, ecrecover | yes | yes | yes |
| DAI (Maker `dss`) | wards | permit, ecrecover | no | no | no |
| UNI | minter | permit, delegateBySig, ecrecover | no | no | no |
| LINK | none | none | no | no | no |
| USDS, SKY (Sky) | wards (+ proxy upgrade for USDS) | permit, ecrecover | yes | USDS only | no |
| USDe (Ethena) | owner, roles, minter | permit, ecrecover (minting orders) | no | no | no |
| ENA | owner | permit | no | no | no |
| GHO (Aave) | roles (facilitators) | permit, ecrecover | no | yes (upgradeable variant) | no |
| AAVE | none | permit, ecrecover (delegation by signature) | no | no | no |
| USDY (Ondo) | owner, roles, minter | ecrecover | no | yes | yes (blocklist) |

Circle and Paxos accept ERC-1271 in permit and EIP-3009, so holders who move to post-quantum smart accounts keep those features, and both can upgrade, freeze and reissue. Their quantum risk is concentrated in the keys that hold those roles. DAI and UNI only accept EOA signatures and cannot be upgraded, so their signature paths stay exposed for as long as the contracts exist. LINK has no admin and no signature paths, so its exposure equals Ethereum's. Sky's USDS and SKY follow Circle's pattern of accepting ERC-1271 in permit. USDe and USDY concentrate power in minting and admin roles (for USDY, also blocklist and reissue), so their issuers' key management matters most; AAVE has no admin path, so its remaining exposure is permit and delegation by EOA signature. Reviews cover source in public repositories (Ethena's bug-bounty assets, BGD Labs' aave-token-v3); deployed bytecode and current role holders are not verified.

## How it works

```mermaid
flowchart LR
    R[registry/coingecko-top100.yaml] --> B[pqcouncil batch]
    B -->|shallow clone, pinned commit| S[source tree]
    S --> I[Crypto Inventory agent<br/>deterministic scan]
    C[rules/primitives.yaml<br/>40 primitives] --> I
    P[profiles/*.yaml<br/>components, impact,<br/>mitigations, plans] --> I
    I --> L[optional LLM classifier<br/>call-site purpose]
    I --> SC[readiness score]
    L --> RP[reports/chains/*.md]
    SC --> RP
    RP --> IDX[reports/index.md<br/>leaderboard]
    R -->|token contracts| T[Issuer Contract agent<br/>admin, signatures, levers]
    T --> IDX
```

1. **Catalogue** (`rules/primitives.yaml`). Each primitive has code patterns across C/C++, Rust, Go, Java, Solidity, TS/JS, Python and Haskell, plus its quantum status and its PQ replacement.
2. **Profiles** (`profiles/*.yaml`). Protocol knowledge that a regex cannot infer: which paths form which component, what an attacker gains there, how it can migrate, what users can do, which mitigations exist, and the status of the public migration plan, with a source link.
3. **Inventory agent.** A deterministic scan: the same commit always gives the same output, so results can be diffed and used as a CI gate.
4. **Classifier** (optional, `--llm`). Claude labels each vulnerable call site by purpose (spending authority, consensus, transport, privacy, and so on). Its output is labelled as model output and kept separate from the deterministic scan.
5. **Issuer Contract agent** (`agents/contracts.py`, `rules/contract_features.yaml`). For tokens listed with `contracts:` in the registry, it scans the Solidity sources for admin roles, ECDSA signature paths (permit, EIP-3009, delegate-by-signature, ecrecover), ERC-1271 support and migration levers (upgradeability, pause, freeze, wipe and reissue).
6. **Score and reports.** One Markdown and one JSON report per chain, one report per reviewed token, and a leaderboard.

### Quantum status

| Status | Meaning | Examples |
|---|---|---|
| 🔴 Shor-broken | Factoring or discrete log, including elliptic curves and pairings | ECDSA, Schnorr, Ed25519, BLS, KZG, Groth16, ECDH, Pedersen |
| 🟠 Needs review | Impact depends on how it is used | MuHash |
| 🟡 Grover-weakened | Security margin roughly halved | RIPEMD-160, SHA-1, AES-128 |
| 🟢 Quantum-safe | No efficient quantum attack known | SHA-2/3, AES-256, ChaCha20, scrypt, LtHash |
| 🔵 Post-quantum | Already migrated | ML-KEM, ML-DSA, Falcon, SLH-DSA, XMSS |

### Readiness score

| Factor | Points |
|---|---|
| Baseline | 100 |
| Shor-broken crypto authorises spends or consensus (consensus or wallet layer) | −60 |
| Shor-broken crypto protects node integrity (state commitments) | −5 |
| Post-quantum primitives present in production code | +10 |
| Declared mitigations (hash-hidden keys, key rotation, account abstraction, ...) | up to +20 |
| Migration plan: discussion / proposal / scheduled / activated | +3 / +8 / +15 / +25 |

Transport encryption is reported but **not scored**, so that a chain without P2P encryption cannot score better than one with classical encryption. Release signing is reported but not scored, because most projects sign releases outside their source tree. Plumbing layers (RPC, crypto helpers) are not scored either, to avoid double counting. Exposure does not depend on how a profile names its layers, so mapping fewer wallet paths cannot raise a score. The weights live in [`pqcouncil/scoring.py`](pqcouncil/scoring.py). The score compares migration progress; it is not a security rating.

## Dashboard

`pqcouncil site` turns the batch output into a static site with no external scripts or fonts, written for people who will not read a code report:

- **Overview:** each chain grouped by migration stage (live on mainnet, released, plan announced, discussion only, nothing public), with its main exposure and its plan and timing in one sentence each, plus a searchable list of all tracked assets.
- **Asset briefing:** what is at risk (high: funds or consensus, medium: node integrity, low: traffic privacy), where the migration stands with a linked source, what holders, treasuries and builders can do now, and the technical details (commits scanned, score breakdown, link to the full report) at the bottom. Tokens show their host chains and the issuer-key review.
- **Portfolio report:** pick holdings and weights; get the share on chains with live PQ signatures, the share with a published plan, weighted progress, a table per holding and an action list. It runs in the browser, keeps the portfolio in the URL and prints to PDF.

Each profile carries a two-sentence `briefing:` (headline and plan) that the dashboard uses; everything else comes from the profile components and the scan.

## Migration playbook

[`docs/playbook.md`](docs/playbook.md) collects what other projects have already shipped or specified for each post-quantum problem: NEAR's ML-DSA access keys, Algorand's Falcon accounts, the Cosmos stack's ML-DSA keys and in-place validator rotation, Bitcoin Cash's Quantumroot vaults, Pearl's XMSS opcode, Zcash's quantum recoverability, Ethereum's hash-based multi-signatures and account-abstraction path, Bitcoin's P2MR, Canton's opt-in ML-DSA-65 signing, Mysten's research on proving the EdDSA seed in zero knowledge, Cardano's proposed PQ Plutus builtins, Stellar's and XRPL's plans, and research on lattice threshold signing and algorithm agility.

- **Sources.** Every entry cites specifications, papers, merged code or the project's own announcement (BIPs, EIPs, NEPs, CIPs, ZIPs, CHIPs, IACR ePrint). Press coverage is not used as a source, and an entry's status reflects what the source shows.
- **Matching.** Each chain's problems are derived from its scan (for example, Ed25519 in a validator component is a validator-signature problem, BLS in consensus is an aggregation problem), and the chain's page and report list prior art from *other* projects for each problem, with the components that triggered it. It is a pointer to study, not a recommendation.
- Edit [`pqcouncil/rules/playbook.yaml`](pqcouncil/rules/playbook.yaml) and run `pqcouncil playbook`; a test fails if the document is stale or an entry has no source.

## Research reading

[`docs/research.md`](docs/research.md) collects background research: the post-quantum, hash-based-wallet and proof-system papers from IOG's library, a16z crypto's lattice SNARK and signature-aggregation work, and university groups (Brown, Cornell, Columbia, Harvard, Princeton) working on lattice security and quantum resource estimates. It also lists researchers to follow, grouped by question (Bitcoin, Ethereum, the schemes, quantum timelines, engineering). [`docs/learn.md`](docs/learn.md) is a learning path from "what does Shor break" to reading Delving Bitcoin and All Core Devs notes. Both are reading, not scoring inputs. The dashboard's **News** page puts their latest posts in one place: a hand-written digest (short summaries in our words, each linking the original) plus titles from their blogs and forums, fetched by `pqcouncil news` in the weekly batch and filtered to post-quantum topics; feeds are listed in [`pqcouncil/rules/research_news.yaml`](pqcouncil/rules/research_news.yaml).

## Disclosure checklist

Six top-100 assets cannot be assessed from public code (closed node software, an off-chain exchange balance), and tokenized funds and exchange tokens depend on keys nobody can see. [`docs/disclosure-checklist.md`](docs/disclosure-checklist.md) lists the questions to ask their issuers (who holds mint, freeze and upgrade keys and under which schemes, whether a dated plan names NIST standards and a hybrid phase, what happens on an early Q-Day, which ledger is legally authoritative), each with the reason it matters. The dashboard shows the relevant questions on those assets' pages.

## Who holds the keys

Issuer reviews say which powers exist; [`data/key-holders.json`](data/key-holders.json) says who holds them on Ethereum, and `data/key-holders-bnb.json`, `data/key-holders-solana.json` and `data/key-holders-tron.json` do the same for BNB Chain (USD1, Binance-Peg USDT and USDC), Solana mints (USDC, USDT, PYUSD, USD1, EURC) and TRON (USDT). On Solana an authority is either an Ed25519 key, exposed from the start because the address is the public key, or a program-derived address with no key of its own; on TRON an account can itself be a multisig through its owner permission. `pqcouncil keyholders` checks each token's `symbol()` first (an address that does not answer with the expected symbol is not trusted), then asks common role getters (`owner()`, `masterMinter()`, `pauser()`, `blacklister()`, `minter()`, ...) and reads the EIP-1967 and ZeppelinOS proxy-admin slots. Each holder is classified as a single key (and whether that key has signed a transaction, which reveals its public key), an EIP-7702 account, a Safe or older multisig (threshold and owners), a timelock (delay) or another contract (followed through its own `owner()`). Ripple's weighted `MultiSign` (RLUSD) is read through `quorum()`, `signers()` and `signerWeight()`; its signers sign off-chain, so their keys count as unknown rather than unrevealed when they have sent no transaction. On TRON, a key counts as revealed once its account has paid bandwidth or energy for a transaction it sent. Paxos' supply-control and USDG rewards roles (`MULT_*`, `PAYOUT_GROUP_*`, `CLAIM_*`) are named; any other role id is shown by its hash. Only read calls are made. The snapshot records the block it was read at; the weekly batch refreshes it and every PR prints a live one. Roles kept in registries are listed too: AccessControlEnumerable members directly, and AccessControl members, Maker-style wards and timelock proposers, executors and cancellers from event logs (on every timelock in the tree, not only the top one), which needs a free Etherscan API key in the `ETHERSCAN_API_KEY` repository secret (public RPC nodes refuse whole-history log queries).

## Explorer-verified sources

Some issuers do not publish the code they deployed. For those, [`explorer-sources/`](explorer-sources) keeps the source that a block explorer verified against the deployed bytecode, one folder per address. Each folder's `source.yaml` gives the chain, address, proxy (if any), contract name, compiler, explorer link, match type, retrieval date, who retrieved it, and a SHA-256 for every file; the scanner refuses a folder whose files no longer match. USDT (TetherToken, 2017) and USD1 (StablecoinV2 behind its proxy) are reviewed this way.

## Reviewed scores

Every chain's score was reviewed by hand for v1.0 (December 2026) and locked in [`data/score-lock.json`](data/score-lock.json), with a note where the review changed something. CI fails if a profile's mitigations or migration plan change without the lock; the weekly batch runs `pqcouncil score-lock check` and the dashboard shows any unreviewed change until a reviewed PR updates the lock with `pqcouncil score-lock update`. The review changed two scores: the Cosmos Hub (70 → 63; its SDK and CometBFT are now scanned at the versions it runs, and its plan stage is a proposal, not scheduled) and Pearl (85 → 90; its Plonky2 proofs are FRI-based, not pairing-based). It also linked sources for the two plan stages that had none (Beldex, Midnight) and stopped Hedera's test-framework "Falcon" from being reported as FN-DSA.

## Freshness and pinned sources

Every weekly batch writes `reports/run.json` (when it ran, and which repositories or issuer sources it could not fetch) and `reports/pins.json`. The dashboard shows a warning on the overview, and on the affected page, when ranks are more than 14 days old (the registry refresh PR was not merged), when a chain's key-holder snapshot is more than 14 days old (its RPC reads kept failing), when a scan was skipped, or when a pinned source is out of date. Chain pages show the date of the scan itself, not the ranking snapshot.

Some repositories are scanned at a fixed commit: a chain's fork of the Cosmos SDK or go-ethereum at the version its `go.mod` uses, or a reviewed commit of an issuer's contracts. [`pqcouncil/rules/pins.yaml`](pqcouncil/rules/pins.yaml) lists each pin with its source of truth, and `pqcouncil pins` checks them: a `gomod` pin must match the commit or tag the parent chain's `go.mod` names, a `head` pin is noted when the default branch moves, and every pin is re-reviewed at least every 120 days. A test fails if a pinned ref in a profile or the registry has no entry in that file.

## On-chain exposure

How much value already sits behind public keys that a quantum computer could attack is a measurement of chain data, which PQ Council does not do. [`pqcouncil/rules/exposure.yaml`](pqcouncil/rules/exposure.yaml) copies published estimates instead, each with what it counts, the date of its data and its source: Glassnode, Chaincode Labs, Project Eleven, CoinShares and the Quantum Horizon paper for Bitcoin; the Pittsburgh/SeQure measurement (arXiv 2611.25663) and Deloitte for Ethereum; Project Eleven's structural finding for Solana. The estimates sit side by side because they count different things (all exposed outputs, only pay-to-public-key outputs, or only coins large enough to move the market). They appear on the chain's page and in its report; token pages point to them for tokens held on those chains. Exposure does not change the score.

## Quick start

```bash
git clone https://github.com/Cofson/pq-council && cd pq-council
pip install -e ".[dev]"                     # Python 3.10+

# one codebase
git clone --depth 1 https://github.com/bitcoin/bitcoin /tmp/bitcoin
pqcouncil inventory /tmp/bitcoin --markdown btc.md --json btc.json
pqcouncil inventory /tmp/bitcoin --skip-vendored --fail-on-shor     # CI gate
ANTHROPIC_API_KEY=... pqcouncil inventory /tmp/bitcoin --llm        # call-site purposes

# the whole registry (clones every covered client)
pqcouncil batch registry/coingecko-top100.yaml --workdir .pqc-cache --out reports --jobs 4
pqcouncil batch registry/coingecko-top100.yaml --only SOL,XRP

# the dashboard (static site in ./site, built from the batch output)
pqcouncil site registry/coingecko-top100.yaml --reports reports --out site
python -m http.server -d site 8000

# keep the registry current
pqcouncil registry-refresh registry/coingecko-top100.yaml
pqcouncil profiles
pqcouncil playbook                          # validate the playbook, regenerate docs/playbook.md
```

### Automation

| Workflow | When | What |
|---|---|---|
| `ci.yml` | every push and PR | tests on Python 3.10/3.12/3.13, plus a real Bitcoin Core scan through `batch` |
| `batch.yml` | about twice a day (a check every 4 hours starts a run if the last successful one is 10+ hours old) and on demand | full top-100 run (parallel clones and scans); reports uploaded as an artifact; dashboard built and deployed to GitHub Pages (enable once: Settings → Pages → Source: GitHub Actions) |
| `pins` step in `batch.yml` | with every batch | checks pinned sources against the chains' `go.mod` and default branches; drift is a workflow warning and a note on the site |
| `tls-probe.yml` | by hand only | v2 (banks) passive TLS probe: for each host given, one handshake offering only X25519MLKEM768 and one classical handshake; results in the run summary and as an artifact; nothing published ([tools/tlsprobe](tools/tlsprobe)) |
| `banks.yml` | monthly (day 1, 03:17 UTC) and by hand | v2: rebuilds `registry/largest-banks-2026.yaml` from PostQuantumSecurity.org's bank tracker CSV (CC BY 4.0) and pushes a branch if it changed; probes every bank host with `tools/tlsprobe`; cross-check report (ours vs theirs, host by host) in the run summary and as an artifact; nothing published |
| `insurers.yml` | monthly (day 2, 03:17 UTC) and by hand | Institutions (insurers): collects login and portal links from each insurer's own pages as candidates for review, probes the reviewed hosts, compares the run with the committed snapshot, and pushes the refreshed snapshot and lock to a dated branch for review |
| `payments.yml` | monthly (day 3, 03:17 UTC) and by hand | Institutions (payment networks): the same steps as `insurers.yml` for the 20 networks in `registry/payment-networks-2026.yaml` (`--key networks`); the snapshot and lock it pushes go through review before they replace the published ones |
| `fmi.yml` | monthly (day 4, 03:17 UTC) and by hand | Institutions (market infrastructure): the same steps for the 24 exchange groups, CSDs and CCPs in `registry/market-infrastructure-2026.yaml` (`--key fmis`); published since M76 |
| `neobanks.yml` | monthly (day 5, 03:17 UTC) and by hand | Institutions (neobanks): the same steps for the 14 digital-only banks in `registry/neobanks-2026.yaml` (`--key neobanks`); published since M79 |
| `custodians.yml` | monthly (day 6, 03:17 UTC) and by hand | Institutions (custodians and issuers): the same steps for the 22 companies behind custodial, fiat-backed and RWA tokens in `registry/custodians-2026.yaml` (`--key custodians`); published since M82 |

`banks.yml` (snapshot), `insurers.yml`, `payments.yml`, `fmi.yml`, `neobanks.yml` and `custodians.yml` open a pull request for their snapshot branch (or update it on a rerun the same day). Each runs once a month on its own day (1st banks, 2nd insurers, 3rd payment networks, 4th market infrastructure, 5th neobanks, 6th custodians and issuers), so the published scores are at most about a month old. Its description lists score and host changes against main, warns when an institution lost its score because no host answered, and includes the two-run comparison. Merge it, or ask for a review when it warns. Pull requests opened by workflows do not run CI by themselves; the data files they change are checked by the tests on main.
| `registry.yml` | weekly and on demand | refreshes ranks from CoinGecko and opens a PR; new assets arrive as `kind: unknown` for human review |
| `reports.yml` | weekly (Sunday, 05:17 UTC) and on demand | copies the Markdown reports of the latest successful batch run (`reports/index.md`, `reports/chains/*.md`, `reports/tokens/*.md`) into a dated branch and opens a PR; nothing is scanned again |

## Adding a chain

A profile is YAML. Most chains need no Python changes:

```yaml
# pqcouncil/profiles/mychain.yaml
project: MyChain node
repo: https://github.com/org/mychain
chain: mychain
detect: [src/consensus/validator.rs]          # paths that identify the codebase
components:
  - id: tx-signatures
    name: Transaction signatures
    layer: consensus                            # consensus | wallet | p2p-transport | node-integrity | ...
    globs: ["src/tx/*", "src/crypto/sig*"]
    impact: What an attacker gains if this primitive breaks here.
    migration: The realistic path, with links to proposals.
    user_actions: ["What a holder can do today."]
mitigations:
  - {id: key-rotation, description: Accounts can rotate keys without changing address, points: 5}
migration_plan:
  status: proposal                              # none | discussion | proposal | scheduled | activated
  url: https://link-to-the-public-plan
```

Projects split across several repositories (such as Cardano) list them under `repos:` (`name: url`); globs are then relative to the folder that holds the checkouts. For forks, use `extends: <parent>` and override only what differs (components merge by `id`, and `remove_components` drops what the fork lacks). See [`bsc.yaml`](pqcouncil/profiles/bsc.yaml), [`dogecoin.yaml`](pqcouncil/profiles/dogecoin.yaml) and [`litecoin.yaml`](pqcouncil/profiles/litecoin.yaml). If the chain uses a primitive the catalogue does not know, add it to `rules/primitives.yaml` with a test case. Then add the asset's `profile` to the registry (or `profiles: [a, b]` when a chain has several clients) and open a PR. To review a token's contracts, add `contracts: {repo: <url>, include: ["contracts/**"]}`. In `include`, `*` stays within one folder and `**` crosses folders.

## Repository layout

```
pqcouncil/
  agents/inventory.py      deterministic Crypto Inventory agent
  agents/classifier.py     optional LLM call-site classifier
  agents/contracts.py      Issuer Contract agent (Solidity)
  rules/primitives.yaml    primitive catalogue (patterns, status, replacements)
  rules/layers.yaml        generic path → layer heuristics
  rules/contract_features.yaml   admin / signature / ERC-1271 / lever features
  rules/playbook.yaml      prior art: what other chains shipped, with sources
  rules/disclosure.yaml    questions for closed, custodial and RWA assets
  playbook.py              problem detection and playbook matching
  profiles/*.yaml          per-chain protocol knowledge (supports extends:)
  scoring.py               readiness score
  batch.py                 registry runner and leaderboard
  registry.py              CoinGecko refresh
  report/markdown.py       report renderer
  site/                    static dashboard generator (pqcouncil site)
registry/coingecko-top100.yaml   classified top-100 snapshot
reports/                         generated reports (index.md + chains/)
docs/top100-plan.md              coverage plan and milestones
docs/playbook.md                 migration playbook (generated)
docs/disclosure-checklist.md     disclosure checklist (generated)
tests/                           fixtures and tests
```

## Roadmap

Coverage milestones are listed in [`docs/top100-plan.md`](docs/top100-plan.md):

| Milestone | Scope | Status |
|---|---|---|
| M1 | Engine (inheritance, batch, score, registry refresh) + Solana, XRP, TRON, BSC, DOGE, LTC | ✅ |
| M2 | Ethereum consensus client (Lighthouse), Cardano (multi-repository), Issuer Contract agent with 8 token reviews | ✅ |
| M3 | 18 more L1s (Zcash, Monero, Stellar, NEAR, Avalanche, TON, Sui, Hedera, Polkadot SDK, Cosmos Hub, ICP, Kaspa, Algorand, Filecoin, Stacks, ETC, XDC, Polygon PoS, Bittensor) and the first L2 profile (Arbitrum Nitro) | ✅ |
| M4 | Dashboard for business readers: overview by migration stage, plain-language page per asset, portfolio report with PDF export, weekly deploy to GitHub Pages | ✅ |
| M5 | Bitcoin Cash, Cronos, Mantle, Beldex, Midnight, Pearl, OP Stack as host (Base, OP Mainnet); host chains for 22 more tokens, RWAs and exchange tokens; parallel batch; pinned dependency commits | ✅ |
| M6 | Migration playbook with primary sources, matched to each chain's problems; disclosure checklist for closed, custodial and RWA assets; MemeCore; issuer reviews for USDe, ENA, USDS, SKY, GHO, AAVE and USDY | ✅ |
| M7 | Client diversity: Firedancer for Solana, reth and Prysm for Ethereum (each chain scores as its weakest client); stricter FN-DSA/Falcon detection; host chains verified for BUIDL, USDY, WLD, VVV and USD1; World Chain as a host | ✅ |
| M8 | Canton (Scala support, opt-in ML-DSA-65 found), sourced on-chain exposure for Bitcoin, Ethereum and Solana, RLUSD issuer review, every `verify: true` entry resolved (HYPE, PI closed; LIT, OKB, BGB, WBT, WLFI, HTX, KCS, GT hosts confirmed) | ✅ |
| M9 | Canton Coin's Splice apps (Super Validator onboarding signs with ECDSA P-256), profile-level excludes; host chains for exchange tokens: X Layer and Whitechain (both OP Stack) for OKB and WBT, Morph for BGB, KCC for KCS; Glassnode exposure estimate; EdDSA seed-proof playbook entry; 4-byte selector database no longer counted as Falcon code | ✅ |
| M10 | USDT and USD1 issuer reviews from explorer-verified source kept in `explorer-sources/` with address, compiler, retrieval date and SHA-256 per file; detection of Tether's `BlackList`/`deprecate`, OpenZeppelin upgradeable permit, `ECDSAUpgradeable` and reinitializers; USD1's owner-only `drain` and `reallocate` of frozen balances | ✅ |
| M11 | Who holds issuer admin keys, read from Ethereum: role getters and proxy-admin slots, holders classified as single key (revealed or not), EIP-7702, Safe or older multisig (threshold, owners), timelock (delay) or contract; snapshot in `data/key-holders.json`, refreshed by the weekly batch and printed on every PR | ✅ |
| M12 | Role registries (all 18 tokens listed since the key was added): AccessControlEnumerable members read directly; AccessControl members, Maker-style wards and timelock proposers from event logs through Etherscan when `ETHERSCAN_API_KEY` is set (public RPC nodes cap log ranges); RPC fallback across public endpoints | ✅ |
| M13 | Key holders on Solana (mint, freeze and Token-2022 extension authorities; Ed25519 keys told apart from program-derived addresses) and TRON (TRC-20 role getters, multisig contracts, account permissions); one snapshot per chain | ✅ |
| M14 | Key holders on BNB Chain (USD1, Binance-Peg USDT and USDC); INJ confirmed closed (its public repository holds only a notice that the source is private from 2026-09-09) | ✅ |
| M15 | "In plain words" on every asset page: how a holder's coins are exposed (address reuse, first transaction, address is the key), the published exposure estimate, whether a post-quantum option already works on mainnet, and for tokens who holds the issuer's keys (Binance-Peg tokens attributed to Binance) | ✅ |
| M16 | Long-form explainer on the site ([explainer.html](https://pqcouncil.com/explainer.html), source in `pqcouncil/site/static/explainer.md`): what quantum computers break, timelines, exposed supply, the NIST schemes, the November 30 lattice result, chain progress, token key holders and what to do | ✅ |
| M17 | v1.0: every score reviewed and locked (`data/score-lock.json`, checked by CI and the weekly batch); independent review package (`docs/review.md`); key-holder gaps closed (Paxos role names, timelock executors and cancellers, RLUSD MultiSign, TRON revealed keys); stale-data warnings and pinned-source policy; changelog, contributing guide, issue templates | ✅ |
| M18 | Gate: GT hosted on Gate Layer (OP Stack, read as upstream, a best case) and a prepared disclosure request for GateChain and Gate Layer ([docs/disclosures/gate.md](docs/disclosures/gate.md)); XRP exposure from a full-history validator scan (indicative, data unpublished) | ✅ |
| M19 | December 2026 update: plan stages and sources after the NSA advisory (BNB Chain BEP-713 to proposal, Polygon devnet to discussion; new targets for Solana, Bitcoin, Ethereum, Zcash, Avalanche, Injective); ECDSA.fail record and a "first week of December" section in the explainer | ✅ |
| M21 | December accuracy pass: Ethereum's Q1 2027 Hegota target and the EIP-8530/8483 consensus drafts, Solana's Winternitz 0.1 checksum flaw and multi-scheme recovery keys, the BN254 classical warning, qubit counts and the ECDSA.fail record corrected, Polkadot's signature schemes corrected | ✅ |
| M20 | Findings from the independent review; Gate's reply to the disclosure request; January 2027 checks (Bitcoin Waystone, Ethereum timeline review, BNB mainnet); profiles for Starknet and Provenance (new in the top 100) | next |
| M22-M53 | Banks (v2): TLS probe and bank registry from the PostQuantumSecurity.org tracker, host-by-host comparison, published-plan review for all 100 (4 proposal, 31 discussion), score lock; Banks table published on 23 December 2026; Firedancer release pin | ✅ |
| M54-M61 | Insurers (v2.1): 64 groups (IAIS register plus three AM Best non-IAIGs), hosts found by hand (55 with a login or portal), two probe runs that agree (111 of 112 hosts), evidence review (Meiji Yasuda proposal; Allianz, AXA, Zurich discussion), published on 23 December 2026; one page per bank and insurer | ✅ |
| M62-M64 | Logo and favicon; News as its own tab, on the home page and fed by a daily news task; Waystone and crypto-notes in the explainer; shorter home page; "Banks & insurers" section | ✅ |
| M65 | Correction channel for banks and insurers (prefilled issue form from every page); roadmap refresh | ✅ |
| M66 | Provenance profile: Figure's HELOC token scored through its chain | ✅ |
| M67–M69 | Payment networks (V2-M3): 20 card schemes, messaging networks and payment systems; hosts reviewed by hand, two probe runs agree (31 of 31 hosts), evidence reviewed, table and one page per network published | ✅ |
| M72 | V2-M4: "Your chain next to your bank" page (Learn > Chain vs bank): pick a crypto asset and an institution and see both scores and stages side by side, why the two scores measure different things, and the groups at a glance | ✅ |
| M73 | V2.2 market infrastructure, step 1: 24 exchange groups, CSDs and CCPs with homepage hosts, `fmi.yml` workflow | ✅ |
| M74 | V2.2 market infrastructure, host review: login, portal and API hosts from the groups' own pages (38 hosts) | ✅ |
| M75 | Probe workflows open their own pull requests with a change report | ✅ |
| M76 | V2.2 market infrastructure published: evidence for all 24 groups, table on the Financial system page, one page per group | ✅ |
| M77 | V2.2 neobanks, step 1: 15 digital-only banks with at least 10 million customers, homepage hosts, `neobanks.yml` workflow | ✅ |
| M78 | V2.2 neobanks, host review: login and API hosts from the banks' own homepages (24 hosts) | ✅ |
| M79 | V2.2 neobanks published: evidence for all 15 banks, table on the Financial system page, one page per bank | ✅ |
| M80 | V2.2 custodians and issuers, step 1: 22 companies behind custodial, fiat-backed and RWA tokens in the top 100, homepage hosts, `custodians.yml` workflow | ✅ |
| M81 | V2.2 custodians and issuers, host review: login and app hosts from the companies' own homepages (34 hosts) | ✅ |
| M82 | V2.2 custodians and issuers published: evidence for all 22 companies, table on the Financial system page, one page per company, token pages link their issuer or custodian | ✅ |
| Next | Repository cleanup and release 1.1.0. Plan: [docs/institutions-plan.md](docs/institutions-plan.md) | next |

Agents beyond the inventory:

| Agent | Role |
|---|---|
| Protocol Analyst | Map findings to attack outcomes such as theft, forged blocks and deanonymisation |
| Migration Planner | Replacement per component, fork type, links to live BIPs/EIPs/CIPs |
| Adversary | Challenge the plan: signature sizes vs. throughput and fees, lattice-break fallback, coordination risk |
| On-chain exposure | Value held behind already-revealed public keys (P2PK, reused addresses, Taproot, EOAs, Solana accounts) |

## Review

Before v1.0 the method, the playbook and the explainer go to independent reviewers in post-quantum cryptography and chain engineering. [`docs/review.md`](docs/review.md) lists what is asked, the status of each area and how findings are handled; findings can be filed with the **Methodology review** issue template.

## Limits

- The scan is pattern-based. It shows where a primitive is **referenced**, not that a code path is reachable in production.
- Issuer reviews read source from public repositories or explorer-verified source. Deployed bytecode behind an upgradeable proxy can change after a review. Key holders are read from chain state for 18 Ethereum tokens and a few on BNB Chain, Solana and TRON; other chains and tokens are not covered yet.
- Profiles encode human judgement about impact and migration. Treat them as a reviewed starting point, not an audit.
- Migration-plan statuses come from public announcements linked in each profile, and announcements can run ahead of code.
- Structured-lattice schemes (ML-KEM, ML-DSA, Falcon) are the leading replacements, but November 2026 research lowered long-term confidence in them. Hybrid or hash-based fallbacks are noted where relevant.
- **Not investment advice.** The project makes no claim about when a cryptographically relevant quantum computer will exist.

## Contributing

Corrections are the most useful contribution: see [CONTRIBUTING.md](CONTRIBUTING.md) for score and data corrections, [SECURITY.md](SECURITY.md) for anything sensitive, and [CHANGELOG.md](CHANGELOG.md) for what changed in each release. To cite the data or method, use [CITATION.cff](CITATION.cff).

## License

[Apache-2.0](LICENSE) for the code. Third-party data keeps its own terms; see [`NOTICE`](NOTICE) and the [legal and terms review](docs/legal-review.md). Built by [Filip Dimitrijević](https://github.com/Cofson).
