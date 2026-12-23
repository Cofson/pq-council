# Changelog

All notable changes to PQ Council. Scores are only comparable between runs of the same version: a change that moves a score names the chain here and updates the score lock (`data/score-lock.json`) in the same pull request.

## 1.1.0 (unreleased)

- Registry refresh of December 7, 2026: Figure Heloc (rank 8, on Provenance, not scored yet), TrueUSD, 币安人生, Spiko EU T-Bills and Starknet (scored on Ethereum for now) join; Filecoin, Stacks, WLFI and ether.fi leave, and the Lotus and Stacks locks are dropped. 95 of 100 assets covered.
- The weekly registry workflow pushes a dated branch and links it in the run summary instead of opening the PR itself, which GitHub refused for Actions and which would have skipped CI.

- December 2026 update (M19), after the NSA advisory of December 2 and the chains' responses:
  - BNB Chain 50 → 58: BEP-713's four-phase roadmap counts as a written proposal.
  - Polygon 50 → 53: post-quantum verification on a devnet, with a roadmap promised for early 2027, counts as discussion.
  - Solana, Bitcoin, Ethereum, Zcash and Avalanche: plan notes and sources updated (Solana's March 31, 2027 target, the Bitcoin developers' January 2027 drafts, Ethereum's accelerated aims, Zcash's Bonsai, Avalanche's announcement); stages unchanged, because none is a scheduled activation.
  - Injective: its announced lattice-based plan is noted; the chain stays unscannable.
  - Explainer: ECDSA.fail's December record in the estimates table, and a "first week of December" section on the advisories, the chains' answers, custodians moving cold funds and two new papers.

- December accuracy pass (M21), checked against primary sources on December 10, 2026; no score changes:
  - Ethereum: the Foundation favours the Hegota fork on mainnet in Q1 2027 (accounts move to hash-based signatures through EIP-8141; pq.ethereum.org shows H1 2027), replacing the December 2029 wording. The stage stays proposal: no fork date is set. EIP-8530 (validators on leanXMSS, sync committees removed) and EIP-8483 (only 0x02 validators register a PQ key) are reflected in the Lighthouse, go-ethereum and Polkadot bridge texts, with new user actions on light clients, key reuse and 0x00 credentials; no contract-callable PQ precompile is scheduled (EIP-8355 declined).
  - Solana: the solana-winternitz 0.1 checksum flaw (public since October 24) in the playbook; the Falcon syscall (SIMD-0461) closed until there is more demand, with Falcon-512 already verifying inside a program; the Foundation's multi-scheme recovery keys.
  - BN254: the Ethereum Foundation's December 6 warning that the curve is weak against classical attackers too, as a primitive note and in the explainer.
  - Explainer: ECDSA.fail record 0.877 billion as of December 10; qubit counts corrected (Willow 105, IBM Condor 1,121, a Caltech 6,100-atom array; the gap is two to three orders of magnitude, not three to four).
  - Polkadot: the summary no longer says Polkadot signs with BLS; BEEFY uses secp256k1 ECDSA.
- Research reading (M22): `docs/research.md` lists post-quantum-relevant work from IOG's library, a16z crypto and university groups. Three items also go into the content: the neutral-atom estimate for Shor (arXiv 2603.28627, as few as 10,000 atomic qubits) in the explainer's estimates table, with the hardware-gap paragraph rewritten around it; the W-OTS+ "sleeve" fallback (ePrint 2021/872) in the seed-proof playbook entry; a16z's Aerie lattice aggregation as an alternative in the Ethereum validator-signature entry. No score changes.
- Researchers and learning path (M28): `docs/research.md` gains "Researchers to follow" (Bitcoin, Ethereum, the schemes, quantum timelines, engineering), each with one piece of their own work; new `docs/learn.md`, a five-step reading path from Shor's algorithm to the current blockchain proposals. Linked from the README and the explainer.
- News page (M28): `news.html` on the dashboard collects what those researchers and teams publish - a hand-written digest (date, who, one or two sentences in our words, link to the original) from `rules/research_news.yaml`, and the latest post-quantum titles from their feeds, fetched by the new `pqcouncil news` command in the weekly batch (titles and links only; a failed feed is listed and skipped).
- Stakers (M22c): the Ethereum drafts exit every validator without a registered post-quantum key at the migration fork, not only 0x00 ones; Lighthouse and Prysm user actions and the explainer's "What to do now" now say so, including the 0x01 → 0x02 consolidation step.
- Pins (M23), after the 10 December batch flagged Cronos 45 → 55 and six stale pins:
  - Cronos is now scanned at its latest release, v1.8.2, and the fork commits its go.mod names, instead of the default branch. The jump came from Cronos' unreleased v1.9 upgrade (merged 9 December: SDK v0.55, ML-DSA-65 consensus keys behind a governance vote), whose integration tests and build files mention ML-DSA. Score back to the locked 45; the plan text notes v1.9. Gomod pin checks can now compare against a parent's release tag (`parent_ref`).
  - Cosmos Hub: SDK v0.53.9 and CometBFT v0.38.27, the versions in gaia v29.2.1 (7 December). Score unchanged at 63.
- Cronos 45 → 53 (M24): the v1.9 upgrade, merged on 9 December with a migration guide, brings ML-DSA-65 validator keys behind a governance vote; written and merged but not released or scheduled, so it counts as a proposal. The score lock is updated with that note.
- Detection (M24): `integration_tests/` directories now count as tests, not production code. A full local batch showed no other score change.
- Overview (M25): the two tables ("Migration progress by chain" and "All tracked assets") are now one table of the CoinGecko top 100, ordered by market cap. Every column sorts (select its heading) and has its own filter: name or symbol, type, stage, main exposure, plan text and progress band. Long text is shortened to three lines; the asset page has it in full.
- Internet Computer 43 → 48 (M26): the 11 December batch showed 43 → 53 because DFINITY added an unused `AlgorithmId::MlDsa65` value (PR #12460), which the detector read as post-quantum code. That PR starts a described series for ML-DSA-65 ingress signatures, so the stage moves from discussion (+3) to proposal (+8); the repo is pinned to the commit before the enum, so the +10 waits until verification is wired in.
- Second week of December (M27), checked against primary sources on December 15, 2026:
  - Bittensor 50 → 75: opt-in ML-DSA-65 and Falcon accounts have been live on mainnet since runtime 488 (Opentensor Foundation), so the stage moves from none to activated; texts cover V500's same-address binding (irreversible, no released wallet signs for it yet) and the December 17 switch of block keys. Score lock updated.
  - Bitcoin: the December 7 design (mandatory SHRINCS path, optional P-521) and the SHRINCS submission to the BIPs repository (pull request 2407). Stage unchanged (proposal).
  - Polkadot: Parity's December 9 target of ML-DSA account keys by the end of Q1 2027 is now the plan source. Stage unchanged.
  - Ethereum: hegota-devnet-0 (December 14) and the post-quantum-only Hegotá scope (EIP-8141, EIP-7851, EIP-8151, EIP-8483); final scope due December 17. Stage unchanged.
  - Solana: the December 14 update (SIMD-0759, SIMD-0742, an 18,000 TPS post-quantum prototype cluster, a Squads Falcon-512 signer on mainnet). Stage unchanged.
  - Explainer: a "second week of December" section, Chainalysis's count of US$30 billion moved out of exposed addresses, and the grade and stage counts (3 A, 4 B, 28 C; 4 activated, 17 proposal, 7 discussion, 7 none).
- Schedule and pins (M29):
  - The batch now runs twice a day (04:17 and 16:17 UTC) instead of weekly, one run at a time, so score changes and pin drift show on the dashboard within hours.
  - go-ethereum is scanned at its latest release, v1.17.11, instead of master. On 14 December master gained a leanSPHINCS implementation (#36137) for Hegotá devnets, which the 14 December batch credited as post-quantum code in production (58 → 68); no released node ships it and no fork is scheduled, so the score stays at the locked 58. The ingress text notes the new code.
  - Morph's tendermint pin moves to b286d1e (v0.3.13; a sequencer fix, no cryptography change).
- Schedule watchdog (M30): GitHub delays and sometimes drops scheduled runs (the 16:17 UTC run on 15 December never started). The batch workflow now ticks every four hours, and a small gate job starts a full run only when the last successful one began 10 or more hours ago, so a dropped tick costs a few hours instead of half a day. Manual runs are unaffected.
- December follow-up to M21 (M38, from #46), sources checked on December 16, 2026:
  - Arbitrum 45 → 48: Offchain Labs' own post of December 4, "Preparing Arbitrum for Post-Quantum Cryptography" on offchain.io (a post-quantum working group, SPHINCS-family signatures as the leading candidate, a roadmap aligned with Ethereum's to follow), counts as discussion (no written proposal or date). Score lock updated. Stage counts become 4 activated, 17 proposal, 8 discussion, 6 none.
  - Solana: Agave and Firedancer consensus votes follow Anza's Quantumglow proposal (hash-based Ax votes without aggregation) instead of a hash-based aggregate.
  - go-ethereum: a user action for blsync users, whose light client stops working when EIP-8530 removes sync committees; BSC and MemeCore, where the inherited light client is unused, do not show it.
  - Playbook: EIP-8450's current title (Post-Quantum Consensus Key Registry).
- v2 plan (no code): extend PQ Council beyond blockchains to banks, insurers and other financial institutions, in `docs/v2-plan.md`.
- v2 decisions (M32): only live deployments count toward a bank's score (authentication -60 until PQ certificates, +10 hybrid key exchange on every observed host, +5 on some, +25 documented live deployment beyond TLS); published plans are shown as a star with their stage and add no points; v2 stays in this repository; PostQuantumSecurity.org is cited (CC BY 4.0 data) and contacted about cooperation.
- v2 plan expanded (M31): regulatory frame (G7 CEG January 2026, EU 2026/2030/2035, NIST IR 8547, UK NCSC), prior art (PostQuantumSecurity.org, F5 Labs, academic scans) and what v2 adds, scope starting with the 100 largest banks by assets (S&P Global, April 2026) with FSB G-SIB status as a filter, passive signals, draft scoring, architecture reuse, legal limits, milestones V2-M1 to V2-M4 and open decisions.
- v2 TLS probe (M33, first part of V2-M1): `tools/tlsprobe`, a small Go tool (Go 1.24 `crypto/tls` speaks X25519MLKEM768 natively). Per host it makes one TLS 1.3 handshake offering only the hybrid group and one classical handshake for the TLS version and certificate algorithms, sends no application data, and prints JSON. Unit tests run against local TLS servers in CI; `tls-probe.yml` runs it by hand on given hosts. Not wired into the batch or the site yet.
- v2 bank registry and cross-check (M34, V2-M1): `pqcouncil banks import` builds `registry/largest-banks-2026.yaml` from PostQuantumSecurity.org's bank adoption CSV (CC BY 4.0): the S&P 100 largest banks, their homepage, login and API hosts and the tracker's result per host, tagged with the FSB 2026 G-SIB bucket (`rules/gsib_2026.yaml`, 29 banks). `pqcouncil banks hosts` lists the hosts for the probe; `pqcouncil banks crosscheck` compares our probe with the tracker host by host (agree / disagree / not comparable). Manual `banks.yml` runs all three and pushes a registry branch when it changed. `tools/tlsprobe` gains `-parallel`. 15 new tests.
- `banks.yml` fix (M35): the job no longer switches back to main after pushing the registry branch, which removed the new registry file before the probe step (first run failed with "largest-banks-2026.yaml does not exist"). `banks import` now prints the tracker's hybrid / classical / undetermined counts per host kind, shown in the run summary next to a link to the tracker's own headline figures; the first import matched them exactly (15 December 2026: homepage 65 of 100, login 53 of 97).
- Third week of December (M39), checked on December 17, 2026; no score changes:
  - Explainer: a new section separates two kinds of news from the quantum threat. The nonce study by Umezulike et al. (arXiv 2612.18307, NDSS 2027): 410,566 private keys computed from badly generated or reused nonces, most of them empty Cardano keys, 678 Bitcoin Taproot keys holding about 102.8 BTC; Ledger's separate Taproot nonce fix (Bitcoin app before 2.6.0). And the unconfirmed claims of classical attacks on elliptic curves: Kaiyi Zhang's subexponential ECDLP preprint (December 16, the third such claim in about a month) and Justin Drake's report of an unpublished Ethereum Foundation attack (only BN254 named). Scores stay on the quantum threat until a classical break is confirmed.
  - News: the same three items in the curated digest, under new topics "Elliptic curves" and "Implementation flaws".
- Cross-check detail (M37): the first full run (15 December 2026) compared 224 bank hosts: 206 agree with PostQuantumSecurity.org, 0 disagree, 18 not comparable. The report now says why a host is not comparable (the tracker could not decide, our probe got no answer, not probed), lists hosts where the tracker was undetermined with our probe's answer, and lists probe errors; the non-agreeing hosts are also printed in the job log.
- Insurers plan (M40, V2.1-M1): the Institutions plan gains an insurer section. Population: the 61 groups on the IAIS register of Internationally Active Insurance Groups (14 October 2026, 19 jurisdictions), stored with supervisor and jurisdiction in `registry/insurers-iaig-2026.yaml`; hosts follow in V2.1-M2 with a source URL each. Covers why insurers (long-lived policy and health data), the register's gap (large mainland Chinese life insurers, Japan Post Insurance), reinsurers without retail logins, the lack of a partner tracker (two probe runs and a manual check instead), supervisors that already ask for post-quantum work (FINMA Guidance 05/2026, NYDFS letter of 3 December 2026, EU and UK frameworks), and milestones V2.1-M1 to M4.
- Insurer host discovery (M41, V2.1-M2 start): the insurer registry gains `sites` (each group's own websites), our `line` classification, and the three AM Best top-10 insurers that are not IAIGs (China Life, Ping An, LIC of India; `iaig: false`, 64 groups in all). New `pqcouncil institutions discover` collects login and portal links from those pages as candidates for review; the manual `insurers.yml` workflow runs it, probes the site hosts and pushes the report to a dated work branch. `tools/tlsprobe` records `client_cert_requested` and treats a TLS 1.3 certificate request during the hybrid handshake as proof the hybrid group was negotiated; the bank cross-check reports such hosts as "client certificate required". The plan records the first bank cross-check (206 agree, 0 disagree; 12 tracker-undetermined hosts resolved as classical; 6 unreachable).
- Insurer hosts (M42, V2.1-M2): reviewed the first discovery run (17 December 2026: 97 pages, 20 refused). Every one of the 64 groups now has a homepage host, and 37 have a login or portal host with the linking page, the link and its kind in `host_sources` (two found by hand where the request was refused); 27 remain to be found by hand and are listed in the plan. New `pqcouncil institutions hosts` and `pqcouncil institutions summary` (per-group probe view); `insurers.yml` probes the reviewed hosts, writes the summary, and commits the JSON work files (ignored by `*.json` otherwise).
- All 100 banks reviewed (M53, 23 December 2026): the remaining 56 banks (ranks 43 to 100) get evidence entries. 15 discussion (ANZ, Westpac, OCBC, ABN AMRO, CaixaBank, Capital One, Bank of Jiangsu, Bank of Nanjing, the five large Korean groups, Bradesco, Erste) and 41 no star with `searched` notes. QKD at DBS, UOB, Nomura and Erste earns nothing. Totals for the 100: 4 proposal, 31 discussion, 65 no star; none with a documented live deployment beyond public TLS. The score lock is rebuilt from the same probe snapshot (scores unchanged), so the site shows no "not yet reviewed" any more.
- Largest non-G-SIB banks, first batch (M51, 23 December 2026): the 16 banks outside the G-SIB list ranked 10 to 42 are reviewed. BBVA proposal (its Cryptography Transformation Journey); Postal Savings Bank of China, Industrial Bank, Intesa Sanpaolo, Lloyds and Scotiabank discussion; China Merchants Bank, Japan Post Bank, China Citic, Crédit Mutuel, Shanghai Pudong Development, China Minsheng, Bank of Montreal, China Everbright, UniCredit and NatWest no star. The score lock is rebuilt from the same probe snapshot (scores unchanged; stars and review dates added). 44 of 100 banks reviewed.
- Banks published (M50, 23 December 2026): the first probe snapshot and score lock (probe of 23 December 2026) with `published: true`, so the Institutions page shows the Banks table. All 100 banks answered on at least one host; every score is a C, because every public certificate is still classical: 49 banks at 50 (hybrid key exchange on every observed host), 18 at 45 (on some), 33 at 40 (on none). 28 G-SIBs reviewed for published plans (3 proposal, 11 discussion); the other 72 banks show "not yet reviewed".
- Bank publishing machinery, switched off (M49, V2-M2): `pqcouncil banks lock` writes `data/bank-score-lock.json` from a probe snapshot (`data/banks-probe.json`) and the evidence file; the `banks` workflow can push both on a `chore/bank-snapshot-DATE` branch for review. `tests/test_bank_lock.py` keeps the lock in step with the snapshot and the evidence. The Institutions page renders a Banks table (G-SIB and region filters, sortable, stars linked to their source, tracker attribution) only when the lock says `published: true`; it is false, so the site does not change. The plan describes what the probe does for the terms-of-use question.
- G-SIB bucket 1 (M47, 23 December 2026): `rules/bank_evidence.yaml` adds the 15 bucket-1 G-SIBs in the list. Santander and Royal Bank of Canada proposal; BNY, Wells Fargo, Bank of Communications, ING, Société Générale and Mizuho discussion; Deutsche Bank, BPCE, Morgan Stanley, MUFG, Sumitomo Mitsui, Standard Chartered and Toronto-Dominion no star, each with a `searched` note. QKD in RBC's programme and at Bank of Communications earns no points. All 28 G-SIBs in the list are now reviewed (3 proposal, 11 discussion, 14 no star; none with a documented live deployment beyond public TLS). Still a work file: nothing is published on the site yet.
- Dashboard fixes, BSC and Mantle reviews, Anthropic sources (M46, 23 December 2026):
  - Asset pages for symbols without ASCII letters were all written to `asset-.html` (rank 95, 币安人生 / BinanceLife, linked to a missing page); the page name now falls back to the CoinGecko id (`asset-bianrensheng.html`), then to the rank. A doubled full stop in the overview footnote is gone; the crypto eyebrow says "100 listed, 95 covered" instead of "100 tracked"; KPI labels and values are separated for screen readers and text extraction.
  - BNB Smart Chain 58 -> 68 (B), reviewed: bsc v1.8.3 (17 December, tag = commit 51bc0a1) ships the BEP-736 ML-DSA-65 and SLH-DSA-SHA2-128s precompiles behind the Hooke hard fork, active on the Chapel testnet since 21 December; mainnet is only targeted for mid to late January 2027, so the stage stays proposal. Profile, briefing, explainer (grades now 3 A, 5 B, 27 C) and score lock updated.
  - Mantle 40 -> 45, reviewed: Mantle removed its unused Go fault-proof code (mantle-v2 PR #443, 22 December), so node-integrity has no Shor-broken code left; the live OP Succinct verifier over BN254, outside the scan, is still Shor-broken, as the profile says.
  - Anthropic research as primary sources: the lattice papers (anthropics/formal-math, 30 November) and the Frontier Red Team's "Discovering cryptographic weaknesses with Claude" (28 July) on the News page (new topic "Cryptanalysis"), in the explainer's sources and in a new "Anthropic research" section of `docs/research.md`.
- Fix the batch gate (M45): since M30 the gate looked for the latest successful run of `batch.yml`, but runs in which the gate itself skipped the batch also end as "success". From the first skipped tick on, every later tick saw a run under 10 hours old and skipped too, so the scheduled batch never ran again: the last completed batch started on 16 December 2026 at 21:04 UTC and the dashboard was not refreshed until a manual run. The gate now walks back through up to 40 successful runs and uses the latest one whose `batch` job succeeded. Checked against the live API: it finds the 16 December run, 98 hours old, so the next tick runs.
- Faster CI (M48): the `keyholders` job (about 7 minutes of public-RPC reads, informational and allowed to fail) moves out of `ci.yml` into its own `keyholders.yml`, which runs only when the key-holder code or rules change, on main for those paths, or by hand. The scheduled batch still takes the key-holder snapshot for the dashboard. A new push to a PR cancels the CI run it replaces. A PR's checks now take about 1 to 2 minutes instead of 7.
- Bank evidence and scores (M43, V2-M2 start): `rules/bank_evidence.yaml` with the first review (18 December 2026) of the six G-SIBs in buckets 3 and 4: JPMorgan Chase proposal; Bank of America, Citigroup, HSBC and BNP Paribas discussion; ICBC no star; none with a documented production deployment beyond public TLS. QKD (JPMorgan Chase, ICBC) is noted but earns no points. New `pqcouncil/bank_score.py` and `pqcouncil banks score` apply the decided rules (-60 classical certificates, +10/+5 hybrid key exchange on observed hosts, +25 documented live deployment, plans as a star); the `banks` workflow writes the scores as a work file. Not published yet.
- G-SIB bucket 2 and probe results (M44): `rules/bank_evidence.yaml` adds the seven bucket-2 G-SIBs (18 December 2026): Agricultural Bank of China discussion; Bank of China, Barclays, China Construction Bank, Goldman Sachs, Crédit Agricole and UBS no star, each with a `searched` note because nothing the bank published was found. Tests check that every evidence entry matches exactly one bank in the registry. The plan records the first insurer probe (50 of 64 groups hybrid on every observed host, 3 on some, 9 on none, 2 no answer) and the second bank run (205 agree, 1 disagree: Woori's homepage is now hybrid for our probe, classical in the tracker's 15 December scan).
- Three parts (M36): PQ Council is no longer only about crypto. The dashboard and README are organised as **Learn** (explainer, a new learning-path page rendered from `docs/learn.md`, news), **Crypto** (the CoinGecko top 100: overview, portfolio report, playbook, method) and **Institutions** (the 100 largest banks, a page marked "in preparation" with scope, method, scoring rules and sources, no results). The header shows the three parts, with a second row for the pages of the current part.
  - The home page (`index.html`) is a new landing page with a card per part; the crypto table moved to `crypto.html`, and old `index.html#...` links are sent there. Asset pages link back to `crypto.html`.
  - `docs/v2-plan.md` is renamed `docs/institutions-plan.md` (the old path keeps a pointer). Package description, CITATION keywords and the page meta description now cover both crypto and institutions.

- GT is now hosted on Gate Layer (OP Stack, read as the upstream OP Stack because Gate publishes binaries only) as well as Ethereum; a disclosure request for GateChain and Gate Layer is prepared in `docs/disclosures/gate.md`.
- XRP Ledger exposure: a full-history scan by an XRPL validator (76.82B XRP exposed, 2.94% of supply exposed and dormant for 5+ years), marked indicative because its data is unpublished. Added to the XRP page and the explainer.

## 1.0.0 (2026-12-05)

The first stable release: every score reviewed by hand and locked, the method opened for independent review, the known gaps in key-holder data closed, and stale data shown as stale.

### Scores (M17a)

- Every chain's score reviewed against its findings and sources, and locked in `data/score-lock.json`. The weekly batch compares each run with the lock and shows any unreviewed change as a warning on the dashboard; CI fails if a profile's mitigations or plan change without the lock.
- Cosmos Hub: 70 → 63. The Cosmos SDK and CometBFT are now scanned at the versions gaia runs (v0.53.8 and v0.38.26), not their main branches; the plan stage is `proposal`, not `scheduled`, because the Hub has not proposed moving to SDK v0.55. The Hub still gets post-quantum credit: its CometBFT verifies ML-DSA-65 for counterparty chains.
- Pearl: 85 → 90. Its Plonky2 proofs use FRI (hashes), so they are no longer matched as pairing-based PLONK; the detection pattern skips Plonky2/Plonky3 and the vendored fork is excluded.
- Hedera: "Falcon" matches from the Otter test framework's recorder are no longer reported as FN-DSA (no score change; they were in tests and comments).
- Beldex and Midnight: their discussion-stage plans now link a source; a test requires a source for every credited plan stage.
- Playbook: the crypto-agility entry cites Aggelos Kiayias (Input | Output, 2026-12-04) on keeping records trustworthy across a scheme change.

### Method review (M17b)

- `docs/review.md`: what independent reviewers are asked, a status table per area, and how findings are handled; a *Methodology review* issue template; linked from the Method page.

### Key holders (M17c)

- The six Paxos role ids shown by hash are named (USDG's rewards roles), plus Paxos supply-control roles.
- Timelocks anywhere in the holder tree list proposers, executors and cancellers.
- Ripple's weighted `MultiSign` contracts (RLUSD) show quorum, weights and signers.
- TRON keys show whether they have signed a transaction.

### Freshness (M17d)

- The dashboard warns when ranks or a key-holder snapshot are more than 14 days old, a scan was skipped, or a pinned source is out of date; chain pages show the scan date.
- `pqcouncil pins` checks pinned repositories against the parent chain's `go.mod` or default branch, with a 120-day review policy (`rules/pins.yaml`).

### Release (M17e)

- `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CITATION.cff`, issue templates for score and data corrections, a pull request template and `docs/releasing.md`.

## Before 1.0

Milestones M1 to M16 were released as 0.x versions between 3 and 5 December 2026. In short:

| Milestone | Date | Highlights |
|---|---|---|
| M1 | 2026-12-03 | Engine (profile inheritance, batch, score, registry refresh); Bitcoin, Solana, XRP, TRON, BNB Chain, Dogecoin, Litecoin |
| M2 | 2026-12-03 | Lighthouse, Cardano (multi-repository), issuer contract agent with 8 token reviews |
| M3 | 2026-12-03 | 18 more layer-1 chains and Arbitrum Nitro |
| M4 | 2026-12-03 | Dashboard for business readers, portfolio report, weekly GitHub Pages deploy |
| M5 | 2026-12-04 | Bitcoin Cash, Cronos, Mantle, Beldex, Midnight, Pearl, OP Stack as host; pinned dependency commits |
| M6 | 2026-12-04 | Migration playbook, disclosure checklist, MemeCore, 7 more issuer reviews |
| M7 | 2026-12-04 | Client diversity (Firedancer, reth, Prysm); stricter Falcon detection |
| M8 | 2026-12-04 | Canton, sourced on-chain exposure, RLUSD review, all `verify` entries resolved |
| M9 | 2026-12-04 | Splice, profile excludes, exchange-token host chains |
| M10 | 2026-12-04 | Explorer-verified sources for USDT and USD1 |
| M11 | 2026-12-04 | Who holds issuer admin keys on Ethereum |
| M12 | 2026-12-04 | Role registries through event logs |
| M13 | 2026-12-04 | Key holders on Solana and TRON |
| M14 | 2026-12-04 | Key holders on BNB Chain; Injective confirmed closed |
| M15 | 2026-12-05 | "In plain words" on every asset page; dark theme by default |
| M16 | 2026-12-05 | Long-form explainer on the site |

Details for each are in the [roadmap](README.md#roadmap) and in the git history.
