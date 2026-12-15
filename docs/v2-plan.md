# v2 plan: beyond blockchains

Status: plan, no code yet. v1 (the CoinGecko top 100) stays the priority. Decided 15 December 2026: v2 starts directly with the 100 largest banks by total assets (V2-M1 below), so its numbers can be compared one-to-one with the existing public scans.

## Why

Blockchains are not the only systems whose security rests on RSA and elliptic curves. Banks, insurers, card and payment networks, exchanges and clearing houses authenticate customers and each other, sign transactions and encrypt traffic with the same Shor-broken cryptography. Their data has a long shelf life, so "harvest now, decrypt later" matters before a quantum computer exists.

Regulators already set the frame:

- **G7 Cyber Expert Group** (co-chaired by the US Treasury and the Bank of England): *Advancing a Coordinated Roadmap for the Transition to Post-Quantum Cryptography in the Financial Sector*, published 12-13 January 2026. High-level, non-binding, phased (awareness and preparation, discovery and inventory, risk assessment, migration, validation). <https://www.gov.uk/government/publications/advancing-a-coordinated-roadmap-for-the-transition-to-post-quantum-cryptography-in-the-financial-sector>
- **EU Coordinated Implementation Roadmap** (23 June 2025): national PQC roadmaps by end of 2026; high-risk use cases (critical infrastructure, finance included) migrated by end of 2030; medium- and low-risk use cases as far as feasible by end of 2035. <https://digital-strategy.ec.europa.eu/en/library/coordinated-implementation-roadmap-transition-post-quantum-cryptography>
- **NIST IR 8547** (draft): quantum-vulnerable algorithms deprecated after 2030 and disallowed after 2035 for US federal use.
- **UK NCSC** migration timelines (discovery by 2028, priority migration by 2031, complete by 2035): <https://www.ncsc.gov.uk/guidance/pqc-migration-timelines>
- **NSA CNSA 2.0** for national security systems.

These give v2 a yardstick that v1 lacks: public dates against which an institution's published plan can be compared.

## Prior art, and what v2 adds

Others already scan banks from outside. v2 should reuse their method, cite them, and add what they do not do.

| Source | What it measures | Gap v2 fills |
|---|---|---|
| PostQuantumSecurity.org (monthly) | Hybrid key exchange on the homepage and retail login host of the 100 largest banks by assets. 1 December 2026: 52 of 97 login hosts, 64 of 100 homepages. | TLS only; no plans, certificates, authentication or vendors; no per-institution narrative. |
| F5 Labs (top 1M sites) | ML-KEM hybrid handshakes across the web; 4 of 145 banks in the sample. | One-off, sector-level. |
| arXiv 2606.16473 | Hybrid KEX on about half of scanned domains, 0% hybrid PQ certificates. | Academic snapshot. |
| arXiv 2608.02147, 2612.10319, 2612.02245; IACR ePrint 2026/959 | UK sectors; SMTP; banks vs VASPs (Brazil, US); operating hybrid TLS in a bank (OCBC/NTU). | Method references, not a tracker. |

What v2 adds: one page per institution that combines what can be observed (TLS, certificates, authentication) with what the institution has published (roadmap, disclosures), scored on the same plan-stage scale as v1, with every point linked to evidence, and the same score lock and review discipline. Crypto readers get a direct comparison: their bank next to their chain.

## Scope

- **V2.0:** the 100 largest banks in the world by total assets, as ranked by S&P Global Market Intelligence (April 2026 edition, mostly year-end 2025 assets, as reported). <https://www.spglobal.com/market-intelligence/en/news-insights/research/2026/04/the-worlds-largest-banks-by-assets-2026> This is the same population PostQuantumSecurity.org scans, so every host-level result can be cross-checked. The ranking is refreshed each April; the registry records which edition it follows.
  - Each bank also carries its G-SIB status and bucket from the FSB's 2026 list (29 banks, published 25 November 2026, unchanged from 2025) as a column and filter. <https://www.fsb.org/2026/11/2026-list-of-global-systemically-important-banks/> Any G-SIB that falls outside the asset top 100 is added so the G-SIB filter is complete.
- **V2.1:** the insurers on the FSB's list of insurers subject to its resolution standards; the card schemes (Visa, Mastercard, ...), SWIFT and the large instant-payment systems.
- **V2.2:** central securities depositories, CCPs and exchanges; large neobanks; selected custodians already in v1's orbit (for example the custodians behind wrapped assets).
- **Later:** identity providers, governments, healthcare.

## Signals and how each is observed

All observation is passive: ordinary connections and public documents, exactly what any browser or reader does.

1. **TLS key exchange (observed).** For each institution's homepage, retail login host and public API host: does a TLS 1.3 client offering only `X25519MLKEM768` (and a second time offering only classical groups) complete the handshake? One normal handshake per host per run. Hosts are listed in the registry with the source that names them (the institution's own site).
2. **Certificates (observed).** Leaf and intermediate signature algorithms and key sizes from the same handshake. Expected to be classical everywhere today (no public CA issues PQ certificates yet); recorded so the change is visible when it comes.
3. **Customer authentication (observed, light).** Whether the login offers passkeys/WebAuthn, and the public-key algorithms the relying party accepts, where that is visible without signing in. No account creation, no sign-in.
4. **Published plans (read).** PQC roadmaps, annual-report and Pillar 3 / 10-K risk disclosures, statements to supervisors, crypto-agility programmes, membership in industry PQC groups (FS-ISAC, Europol's Quantum Safe Financial Forum, GSMA PQTN where relevant). Each claim links to the document and quotes nothing longer than a short phrase.
5. **Vendors (read, optional).** Publicly named core-banking, HSM and PKI vendors and those vendors' PQC status. Only where the institution names them.
6. **Disclosure request.** As with Gate in v1: a short, public questionnaire sent through each institution's official channel, answers published as given. Claude never sends these; Filip does.

## Scoring (draft, to be reviewed before any code)

Keep v1's shape so the two lists can sit side by side, but replace the code-based parts:

- Baseline 100.
- **Exposure:** -60 when the observed public endpoints negotiate only classical key exchange (the HNDL exposure for customer traffic). Partial credit if the homepage is hybrid but the login host is not: -45.
- **Deployed PQ:** +10 when the login host and API host both negotiate hybrid key exchange (the v2 counterpart of v1's "PQ primitives in production").
- **Plan stage** from published evidence, same points as v1: discussion +3 (the institution has publicly named PQC as a risk), proposal +8 (a published migration plan or programme with scope), scheduled +15 (a dated plan with milestones that meet or beat the regulatory dates above), activated +25 (a production PQ deployment beyond TLS that the institution itself documents, for example PQ-signed internal PKI or payment messaging).
- Press releases and conference talks alone count as discussion at most. A target date alone is not "scheduled" (same rule as v1).
- Grades: A >= 80, B >= 60, C >= 40, as in v1.

Open point: whether TLS on public hosts should weigh this much, since the systems that matter most (interbank messaging, card authorisation, HSMs) are not observable. The page must say plainly what the score covers and what it cannot see, as PostQuantumSecurity.org does.

## Architecture reuse

- `registry/largest-banks-2026.yaml`: rank and total assets (S&P edition), institution, country, G-SIB bucket (or none), hosts (with the URL on the bank's own site that names each host), documents.
- New profile kind `institution` next to `chain`; same `profiles/` layout and score lock (`data/score-lock.json` gains an `institutions` map).
- TLS probe: `tools/tlsprobe`, a small Go tool (built in M33). Go's `crypto/tls` (1.24+) negotiates X25519MLKEM768 natively, while Python's `ssl` module cannot select groups and the runners' OpenSSL 3.0 does not know ML-KEM. Two ordinary handshakes per host (hybrid-only, then classical for TLS version and certificate), one host at a time, JSON output.
- Site: a second table "Financial institutions" with the same sortable/filterable columns, plus a v1-vs-v2 comparison note on the explainer.
- Batch: the TLS probe runs in the existing twice-daily batch; documents are reviewed by hand like v1's plan stages.

## Legal and ethics

- Passive only: normal TLS handshakes to public hosts at a browser's rate (a few per host per day), and public documents. No scanning of ports, paths or internal ranges; no sign-in; no load testing; nothing that looks like probing someone else's systems.
- Publish method and code, as in v1, and offer a correction channel for each institution.
- Identify the probe with a descriptive SNI-only connection and a public page explaining it.
- No legal advice is implied; before V2-M2 goes public, check the terms of use of each host type that is probed.

## Milestones

- **V2-M1 (offline):** registry of all 100 banks with homepage, retail login and public API hosts, each host sourced from the bank's own site; TLS probe CLI and tests; one run compared host by host with PostQuantumSecurity.org's latest monthly scan, with every disagreement explained (different host, date, or method). Nothing published on the site yet.
- **V2-M2:** published-plan review (stages) for all 100, starting with the 29 G-SIBs; score lock; institution pages; "Banks" table on the site with G-SIB, country and region filters.
- **V2-M3:** disclosure questionnaire and correction channel; insurers and payment networks (V2.1).
- **V2-M4:** v1-vs-v2 comparison on the explainer ("your chain vs your bank").

## Open decisions

1. Same project (a second tab in PQ Council) or a sibling repo? Recommendation: same project, shared engine and site; split later if it grows.
2. ~~Pilot set~~ - decided: the 100 largest banks by assets, with G-SIB status as a filter.
3. Weight of TLS versus published plans in the score (see the open point above).
4. Whether to collaborate with, or only cite, PostQuantumSecurity.org.
