# Roadmap

Every milestone so far, newest at the bottom. **The forward plan for 2027 (P1–P8) is in [`plan-2027.md`](plan-2027.md).** The current plan for each part is in [`top100-plan.md`](top100-plan.md) (crypto) and [`institutions-plan.md`](institutions-plan.md) (financial system); release notes are in the [changelog](../CHANGELOG.md).

Coverage milestones are listed in [`top100-plan.md`](top100-plan.md):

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
| M18 | Gate: GT hosted on Gate Layer (OP Stack, read as upstream, a best case) and a prepared disclosure request for GateChain and Gate Layer ([docs/disclosures/gate.md](disclosures/gate.md)); XRP exposure from a full-history validator scan (indicative, data unpublished) | ✅ |
| M19 | December 2026 update: plan stages and sources after the NSA advisory (BNB Chain BEP-713 to proposal, Polygon devnet to discussion; new targets for Solana, Bitcoin, Ethereum, Zcash, Avalanche, Injective); ECDSA.fail record and a "first week of December" section in the explainer | ✅ |
| M21 | December accuracy pass: Ethereum's Q1 2027 Hegota target and the EIP-8530/8483 consensus drafts, Solana's Winternitz 0.1 checksum flaw and multi-scheme recovery keys, the BN254 classical warning, qubit counts and the ECDSA.fail record corrected, Polkadot's signature schemes corrected | ✅ |
| M20 | Findings from the independent review once it is sent; Gate's reply to the disclosure request; January 2027 checks (Bitcoin Waystone, Ethereum timeline review, BNB mainnet, Provenance's SDK v0.55 upgrade proposal). The Provenance profile shipped in M66; Starknet left the top 100 in the 23 December 2026 registry refresh, so it needs no profile of its own | next |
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
| M83 | Repository cleanup: README leaderboard generated from the score lock, roadmap moved to `docs/roadmap.md`, stale status lines refreshed | ✅ |
| M84 | Closed-source chains (Hyperliquid, Injective, Pi Network) scored from their own documentation with the same formula and no mitigation points; BFUSD stays linked to Binance's custodian page | ✅ |
| V3.0–V3.3 | Security track, first sets: what it takes to control each token and a bridges page (V3.0), past incidents (V3.1), post-quantum library advisories (V3.2), hardware wallets and custody HSMs (V3.3); facts only, no score | ✅ |
| V3.4 and follow-ups | Deeper TLS for institutions (V3.4), software wallets, CCTP threshold read on-chain, tokens mapped to bridges, library versions read from each chain's code, second set of incidents | ✅ |
| Bridges on-chain and new home page | Wormhole and Chainlink CCIP read on-chain (CCTP since V3.4), third set of incidents, landing page with a Web3 / Financial system switch, faster batch cache | ✅ |
| Decision | Security facts stay facts: no security score and no effect on readiness scores (`docs/security-plan.md`). TLS set-up details refresh monthly with each institution group's probe run | ✅ |
| All bridges on-chain (1.6.0) | LayerZero DVN sets per route (USDT0 from Arbitrum, USDS from Solana), GHO/USD1/ENA/USDT/XAUT/USDS mapped to bridges, EIP-8585 in the playbook, security facts stay unscored | ✅ |
| P1 Evidence levels (plan 2027) | Every chain in the top 100 carries a reviewed evidence level (announced → specified → in code → testnet → mainnet opt-in → default) with the artifacts that prove it; tokens follow their host with the weakest evidence; shown on every asset page and the Method page, in `data.json`, the API, the markdown twins and the MCP server; rules enforced by tests | ✅ |
| P3 Freshness + P4 Score history (plan 2027) | Weekly link checks and watchers (node releases, post-quantum specification pull requests) that open re-review issues; "last verified" on every asset page; median time to update from closed re-review issues; score history with reasons from the git history of the score lock; RSS for all changes and per chain; news tagged with affected assets | ✅ |
| P2 Comparison audit + P6 Full-stack view (plan 2027) | The 20 largest chains against CoinMarketCap and DefiLlama, with verdicts and sources, and data updated where the trackers were ahead (Sui, Stellar, Zcash and Canton now count as activated); one full-stack view per chain joining code layers, plan, bridges, libraries, tokens and other trackers | ✅ |
| P5 Disputes + P7 Funding + P8 API (plan 2027) | Public dispute process with published response times (3 days to reply, 7 days to change); embeddable readiness badge per asset; funding and conflict-of-interest page; API documentation with versioned JSON Schemas checked in every build | ✅ |
| MCP tool descriptions + release 1.7.0 | Every MCP tool argument described, read-only annotations, server icon; the 2027 plan, agent layer and new layout released as 1.7.0 | ✅ |
| Next | More LayerZero routes once issuers publish their adapter addresses (USDe, PYUSD), Wormhole and CCIP on more chains, and the wallet-by-chain matrix once a vendor ships chain support | next |

Agents beyond the inventory:

| Agent | Role |
|---|---|
| Protocol Analyst | Map findings to attack outcomes such as theft, forged blocks and deanonymisation |
| Migration Planner | Replacement per component, fork type, links to live BIPs/EIPs/CIPs |
| Adversary | Challenge the plan: signature sizes vs. throughput and fees, lattice-break fallback, coordination risk |
| On-chain exposure | Value held behind already-revealed public keys (P2PK, reused addresses, Taproot, EOAs, Solana accounts) |
