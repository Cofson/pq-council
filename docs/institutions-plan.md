# Institutions plan (v2): beyond blockchains

PQ Council has three parts: Learn, Crypto (v1, the CoinGecko top 100) and Institutions (v2, this plan). On the dashboard this part is [Institutions](https://pqcouncil.com/institutions.html), shown as "in preparation" until V2-M2.

Status: V2-M1 in progress (TLS probe in M33, bank registry and cross-check in M34); nothing published on the site yet. v1 (the CoinGecko top 100) stays the priority. Decided 15 December 2026: v2 starts directly with the 100 largest banks by total assets (V2-M1 below), so its numbers can be compared one-to-one with the existing public scans; only live deployments count toward the score, plans are shown as a star; v2 lives in this repository; PostQuantumSecurity.org is cited, and we ask them about working together.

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

PostQuantumSecurity.org publishes its tracker data as CSV under CC BY 4.0 and takes corrections at contact@postquantumsecurity.org (methodology: <https://www.postquantumsecurity.org/methodology.html>, bank tracker: <https://www.postquantumsecurity.org/trackers/bank-adoption.html>). Its scanner, CipherScope, uses OpenSSL 3.6 and offers the standardised hybrid ML-KEM groups first, with classical fallbacks. v2 cites it on every bank page and in the cross-check (V2-M1), and the project contacts them about cooperation: sharing host lists, comparing results and pointing readers to each other.

What v2 adds: one page per institution that combines what can be observed (TLS, certificates, authentication) with what the institution has published (roadmap, disclosures), scored on the same plan-stage scale as v1, with every point linked to evidence, and the same score lock and review discipline. Crypto readers get a direct comparison: their bank next to their chain.

## Scope

- **V2.0:** the 100 largest banks in the world by total assets, as ranked by S&P Global Market Intelligence (April 2026 edition, mostly year-end 2025 assets, as reported). <https://www.spglobal.com/market-intelligence/en/news-insights/research/2026/04/the-worlds-largest-banks-by-assets-2026> This is the same population PostQuantumSecurity.org scans, so every host-level result can be cross-checked. The ranking is refreshed each April; the registry records which edition it follows.
  - Each bank also carries its G-SIB status and bucket from the FSB's 2026 list (29 banks, published 25 November 2026, unchanged from 2025) as a column and filter. <https://www.fsb.org/2026/11/2026-list-of-global-systemically-important-banks/> Any G-SIB that falls outside the asset top 100 is added so the G-SIB filter is complete.
- **V2.1:** insurers: the 61 groups on the IAIS register of Internationally Active Insurance Groups (see [Insurers](#insurers-v21) below). Then the card schemes (Visa, Mastercard, ...), SWIFT and the large instant-payment systems.
- **V2.2:** central securities depositories, CCPs and exchanges (M73 to M76, see [Market infrastructure](#market-infrastructure-v22-m1)); large neobanks (M77 to M79, see [Neobanks](#neobanks-v22-m4)); selected custodians already in v1's orbit (started in M80, see [Custodians and issuers](#custodians-and-issuers-v22-m6)).
- **Later:** identity providers, governments, healthcare.

## Insurers (V2.1)

Planned 17 December 2026.

### Why insurers

Insurers hold some of the longest-lived sensitive data in finance: life and pension policies run for decades, and health, claims and underwriting records stay sensitive for a lifetime. That makes "harvest now, decrypt later" more relevant to them than to most banks' session traffic. Their customer portals, broker portals and data exchanges use the same TLS and certificates as banks.

### Population

- **The IAIS register of Internationally Active Insurance Groups (IAIGs)**, as of 14 October 2026: 61 groups from 19 jurisdictions, each with its group-wide supervisor. <https://www.iais.org/register-of-iaigs/> It is public, kept by the insurance supervisors' own standard setter, updated at least once a year, and plays the role the FSB's G-SIB list plays for banks. It replaces the earlier idea of using the FSB's list of insurers under its resolution standards, which is shorter and less clearly published.
- `registry/insurers-iaig-2026.yaml` holds the 61 groups with supervisor and jurisdiction (V2.1-M1). Hosts are empty until V2.1-M2.
- **Gap, decided 17 December 2026:** the register leaves out some of the largest insurers by assets. The three groups in AM Best's top 10 by non-banking assets (January 2026) that are not IAIGs are added with `iaig: false`: China Life (3rd), Ping An (4th) and Life Insurance Corporation of India (10th). China Re is the only mainland Chinese IAIG.

### Hosts and evidence

- Per group: the main homepage; the policyholder login of its largest retail market; a customer-data API host where the group publishes one. Reinsurers (Swiss Re, Munich Re, SCOR, RGA, RenaissanceRe, China Re) have no retail login; their client or broker portal is used instead, and marked so.
- Every host carries the URL on the insurer's own site that names it (`host_sources`), as decided for hosts we add ourselves.
- **No partner tracker exists for insurers** (PostQuantumSecurity.org tracks banks, qubit estimates and deadlines only), so there is no cross-check. Instead: two probe runs on different days must agree, every host is checked by hand once, and the method note says plainly that this part has no independent comparison.

### Finding hosts (V2.1-M2)

- `sites` in the registry lists each group's own websites: the group site, and its main retail site where the group site has no customer login. The `line` field (life, P&C, composite, health, reinsurance) is our own classification and is checked in review.
- `pqcouncil institutions discover` fetches those pages (one ordinary request each) and lists every link that looks like a customer, policyholder, client or broker login or portal, with the page it was found on. The manual `insurers` workflow runs it, probes the site hosts, and pushes the report to a dated work branch for review.
- A person reviews the candidates; accepted hosts go into `hosts`, with the linking page in `host_sources`. Pages that build their links with JavaScript yield no candidates; those hosts are found by hand and sourced the same way.

### Evidence review (23 December 2026, M58-M60)

- All 64 groups reviewed in `pqcouncil/rules/insurer_evidence.yaml`, after the second probe run agreed with the first (111 of 112 hosts).
- Stars: Meiji Yasuda **proposal** (its own published policy on safe cryptography, in force 1 March 2026: migration to post-quantum cryptography, an inventory of where cryptography is used, monitoring, suppliers); Allianz, AXA and Zurich **discussion** (a pilot with the Banque de France and Quantum Safe Financial Forum membership; an interview in a consultancy report; a CEO-confirmed task force). The other 60: none found.
- KPMG Switzerland's Insurance Insights 2026 (October 2026) describes no named insurer with migration work, which matches.
- What remains before publishing: the site switch (M61).

### Manual pass (23 December 2026)

- The 27 groups without a login host after the discovery run were checked by hand in a browser, so pages that build their links with JavaScript count too. 17 got a login or portal host with the page that links to it: 13 customer logins, 2 corporate-customer portals (Meiji Yasuda, China Life), Swiss Re's client portal, and HDI's partner portal (hdi.de links no customer login).
- 10 have none, recorded as `login_search` with the pages checked and why: reinsurers (Arch, RenaissanceRe, China Re, SCOR), holding companies (Athora, Fairfax, W. R. Berkley), bancassurers whose policies are serviced in partner-bank portals (CNP, Crédit Agricole Assurances), and Old Mutual, whose site rendered nothing to our browser (found later the same day from the page's HTML: `my.oldmutual.co.za`).
- Result: login or portal hosts for 55 of 64 groups (54, plus Old Mutual in M63). Groups without one are scored on their homepage alone, and the insurer page says so.

### First discovery run (17 December 2026)

- 97 pages of 64 groups fetched: 77 answered, 20 failed (mostly HTTP 403 from bot protection, e.g. Allianz, Sun Life, Swiss Life, Sompo, Old Mutual; one refused connection, HDI's group site; ERGO answered 503). 40 groups had at least one candidate link.
- After review, **every group has a homepage host** and **37 groups have a login or portal host**, each with the page that links to it, the link itself and its kind (customer, corporate customer, client portal, agent, partner) in `host_sources`. Two were found by hand where the discovery request was refused (Allianz: the Meine Allianz sign-in service; QBE Australia: the customer hub).
- Candidates rejected in review: links that only matched a keyword (articles of association, "associations", careers and brand portals), quote tools, and pages about the customer area rather than the sign-in.
- **27 groups still need a login or portal host**, by hand: QBE is done; open are VIG, Ageas, Arch, Athora, RenaissanceRe, Canada Life, Intact, Manulife, Sun Life, China Re, FWD, CNP, Covéa, Crédit Agricole Assurances, SCOR, HDI, Munich Re (ERGO), Sompo, Meiji Yasuda, Old Mutual, Sanlam, Swiss Life, Swiss Re, Bupa, Fairfax, W. R. Berkley and China Life. Reinsurers and holding companies among them (Arch, Athora, RenaissanceRe, China Re, SCOR, Swiss Re, Fairfax) may have no customer login at all; that is recorded, not guessed.
- **First insurer probe (18 December 2026, work file):** of 64 groups, 50 negotiate hybrid key exchange on every observed host, 3 on some, 9 on none (among them QBE, Athora, Crédit Agricole Assurances, Groupama, Sompo, Prudential Financial, China Life and Ping An's group site), and 2 did not answer (China Re, HDI's group site). A second run on another day must agree before anything is published.
- The `insurers` workflow now probes the reviewed hosts and writes a per-group summary (`insurer-probe.md`) to the work branch, with the JSON files committed too.

### Supervisors that already ask for post-quantum work

Each IAIG's group-wide supervisor is in the registry, so a bank-style "why now" can be specific per group:

- **FINMA** (Switzerland; Helvetia Baloise, Swiss Life, Swiss Re, Zurich): Guidance 05/2026 (9 July 2026) expects a board-approved post-quantum roadmap by mid-2027.
- **New York DFS** (AIG, MetLife): industry letter of 3 December 2026 on transitioning to post-quantum cryptography. <https://www.dfs.ny.gov/industry-guidance/industry-letters/il20261203-transitioning-to-post-quantum-cryptography>
- **EU supervisors** (the French, German, Italian, Dutch, Belgian, Austrian, Spanish and Swedish groups): DORA's requirement to keep cryptography up to date, the EU's coordinated roadmap (finance migrated by the end of 2030), and the European Supervisory Authorities' warning about "harvest now, decrypt later".
- **UK PRA** groups: the NCSC timelines and the G7 Cyber Expert Group roadmap.

### Scoring and display

Same rules as banks (only live counts; plans are a star). Insurers get their own table under Institutions, with filters for life / non-life / reinsurance, jurisdiction and supervisor.

### Insurer milestones

- **V2.1-M1** (this plan, 17 December 2026): population registry from the IAIS register; plan section.
- **V2.1-M2 (done 23 December 2026):** homepage hosts for all 64 groups, login or portal hosts for 54 with sources, a recorded search for the other 10; reinsurers' portals marked; non-IAIG giants added.
- **V2.1-M3:** generalise `pqcouncil banks` to institutions (one registry format, one probe run, a cross-check only where a partner tracker exists); two probe runs; manual review of every host.
- **M54 (machinery for V2.1-M3/M4, built, switched off):** one lock format for banks and insurers; `pqcouncil institutions lock` and `compare`; the `insurers` workflow compares every run with the committed snapshot (`data/insurers-probe.json`) and refreshes the snapshot and lock on its report branch. Merging that branch makes the run the new snapshot; the next run's comparison is the second-run check. The insurer table appears on the Institutions page only with `published: true` in `data/insurer-score-lock.json`.
- **V2.1-M4 (done 23 December 2026, M58-M61):** published plans reviewed (stars) for all 64 groups; scores, the insurer table and one page per group on the site (`published: true`).

## Payment networks (V2-M3)

### Why payment networks

Card authorisation, interbank messaging and instant payments move most of the world's money, and every bank and insurer above depends on them. Their member and API connections are long-lived, and their messages are signed; both rest on the same Shor-broken cryptography.

### Population (M67, 23 December 2026)

Twenty networks in `registry/payment-networks-2026.yaml` (key `networks`), a selection rather than a ranking:

- Card schemes: Visa, Mastercard, American Express, UnionPay, JCB, Discover Global Network, and NPCI (RuPay and UPI).
- Financial messaging and cross-border: SWIFT, CIPS.
- Large-value and instant payments: Fedwire and FedNow, The Clearing House (CHIPS, RTP), TARGET Services (T2, TIPS), EBA CLEARING (EURO1, STEP2, RT1), Pay.UK (Faster Payments, Bacs), Bank of England RTGS and CHAPS, Pix, Australian Payments Plus (NPP, eftpos), Interac, Payments Canada (Lynx, RTR), Zengin-Net.

Missing on purpose for now: national card schemes beyond these, SEPA's EPI (wero), mobile wallets (Alipay, WeChat Pay, M-Pesa), and SIC (Switzerland) and SPFS (Russia). Candidates for a later pass.

### Hosts and what the score means

Each network has its homepage host, checked by hand. Login, member-portal and developer-API hosts come from the first `payments` discovery run (workflow `payments.yml`, the same steps as `insurers.yml`) and are reviewed by hand before they count (M68). Where a central bank runs the system (Fedwire and FedNow, T2 and TIPS, RTGS and CHAPS, Pix) the settlement network is not on the public internet, so the score says only how the operator's public site and portals are protected; the page says so.

Scoring, stars and evidence rules are the banks' (`pqcouncil/rules/network_evidence.yaml`). Nothing is published before two probe runs agree and every network's published plans are reviewed.

### First run and host review (23 December 2026, M68)

The first `payments` run fetched each network's page: 16 of 20 homepages negotiate the hybrid key exchange; UnionPay, CIPS, EBA CLEARING and Zengin-Net do not. Discovery found login links for only 5 networks (several pages answer bots with 403 or build their menus in JavaScript), so each network's own pages were then checked in a browser. Hosts were taken only from links on those pages:

- Login or member portal (9): American Express, UnionPay (`inst.unionpayintl.com`), Discover (`servicecenter.discovernetwork.com`), SWIFT (`www2.swift.com`, MySwift), CIPS (`service.cips.com.cn`), Federal Reserve (`www.federalreserve.org`, FedLine), The Clearing House (sign-in on its own site), EBA CLEARING (`www.ebaportal.eu`), Australian Payments Plus (`members.auspayplus.com.au`).
- Developer API (4): Mastercard (`developer.mastercard.com`), NPCI (`nfinite.in`), Australian Payments Plus (`www.developers.auspayplus.com.au`), Interac (`innovation.interac.ca`).
- The other 11 carry a `login_search` record. Most settlement systems (T2 and TIPS, RTGS and CHAPS, Pix, Zengin) are reached only over private networks, so there is no public login to find. Visa's public pages link no client or developer login.

The Bank of England source page moved, so the registry now points to `/payments/payment-settlement`.

### Payment-network milestones

- **M67 (done):** registry with 20 networks and homepage hosts; `institutions lock` and `compare` take `--key networks`; `payments.yml`; empty evidence file; tests.
- **M68 (done):** first `payments` run; login, member-portal and API hosts reviewed by hand (31 hosts).
- **M69 (done, 23 December 2026):** the run on the 31 reviewed hosts was committed and a second run agreed on all 31; evidence reviewed for all 20 networks; table on the Financial system page (renamed from Banks & insurers) and one page per network published.

### Evidence review and first scores (23 December 2026, M69)

No network documents a production post-quantum deployment beyond public TLS, so no network earns the +25. Stars:

- **Proposal:** Visa (dedicated team, a roadmap under way for over five years, a phased move to TLS 1.3 for client connections) and SWIFT (implementation started on core services; partner in BIS Project Leap Phase 2).
- **Discussion:** Mastercard (its own network tests and a QKD pilot; its white papers advise the sector), TARGET Services (the Eurosystem central banks that run T2 tested post-quantum signatures on it in Project Leap Phase 2) and Pix (the central bank's 2022 feasibility study).
- **None** for the other 15, each with a record of what was searched. Requests from governments or supervisors (India's to NPCI, the Bank of Canada's letter to payment providers) and vendors' case studies (Entrust on Pay.UK) are noted but are not the network's own plan.

Scores: 14 networks score 50 (C, every observed host hybrid); Mastercard (developer portal classical) and the Federal Reserve (FedLine host classical) 45; UnionPay, CIPS, EBA CLEARING and Zengin-Net 40 (no host hybrid).

## Market infrastructure (V2.2-M1)

Planned 24 December 2026.

### Why market infrastructure

Exchanges, central securities depositories (CSDs) and central counterparties (CCPs) sit under every bank and broker: they hold the record of who owns which securities and stand between the two sides of most trades. Their member links run for decades and carry signed instructions, the same pattern as payment networks.

### Population (M73)

Twenty-four operator groups in `registry/market-infrastructure-2026.yaml` (key `fmis`), one entry per group, so an exchange group that also runs a CCP or CSD is counted once (Deutsche Börse covers Xetra, Eurex Clearing and Clearstream; LSEG covers LCH; Japan Exchange Group covers JSCC):

- United States: DTCC, CME Group, Intercontinental Exchange (NYSE, ICE Clear), Nasdaq, Cboe, OCC.
- Europe: LSEG, Euroclear, Deutsche Börse Group, Euronext, SIX Group.
- Asia-Pacific: Japan Exchange Group, JASDEC, HKEX, Shanghai and Shenzhen stock exchanges, China Securities Depository and Clearing, NSE and BSE (India), Korea Exchange, ASX.
- Others: Saudi Tadawul Group, TMX Group, B3.

A selection, not a ranking. Missing on purpose for now: smaller national exchanges and CSDs, derivatives-only venues outside these groups, and crypto exchanges (covered by v1 where they issue a token).

### Hosts and what the score means

One homepage host per group, from the group's own site. Login, member-portal and API hosts come from the first `fmi` discovery run (workflow `fmi.yml`, the same steps as `payments.yml`) and are reviewed by hand before they count. Clearing and settlement links run over private networks, so the score covers only the operator's public sites and portals and what it publishes; the page will say so. Scoring, stars and evidence rules are the banks' (`pqcouncil/rules/fmi_evidence.yaml`).

### First run and host review (24 December 2026, M74)

The first `fmi` run read every homepage: 17 of 24 negotiate the hybrid key exchange; Deutsche Börse, SIX, JPX, JASDEC, the Shanghai and Shenzhen exchanges and CSDC do not. Discovery found login links for 8 groups; the rest were checked in a browser where the run could not read the page. Result: a login or member-portal host for 12 groups (DTCC MyDTCC, CME Customer Center, ICE, OCC MyOCC, LCH Portal, Euroclear Nordics portal, Deutsche Börse member section, Euronext Connect, SIX member section, JPX Client Portal, HKEX Client Connect, CSDC custody platform) and a developer-API host for 2 (ICE, SIX). The other 12 carry a `login_search` record; for 6 of them (SSE, SZSE, NSE, BSE, KRX, Saudi Tadawul) that record is from the run only and still needs a browser check before publishing.

### Second run, evidence and publish (24 December 2026, M76)

The second run agreed with the first on 37 of 38 hosts; CSDC's custody platform did not answer the second time and is shown as "no answer" on its page. The six run-only `login_search` records were checked in a browser: the Shanghai, Shenzhen, BSE and Korea Exchange sites link membership pages but no member login; Saudi Tadawul's site refused the browser as well (HTTP 403), and NSE redirected to another domain, so nothing was taken from either.

Evidence (`pqcouncil/rules/fmi_evidence.yaml`, all 24 reviewed): **discussion** for DTCC (its 2022 white paper on post-quantum security), Nasdaq (a staff paper on exchanges in the quantum era, July 2026), LSEG (a job posting for a PQC technical lead to run its post-quantum programme), Euroclear (contributor to the Europol Quantum Safe Financial Forum report), SIX (trade-press report that SDX is building in post-quantum encryption) and NSE (press report of its chief on a network review and the quantum threat). The other 18 have no published post-quantum plan found; each carries a `searched` note with the languages used. Regulators' frameworks (HKMA, RBI, KISA) and sector papers (WFE, SIFMA, IOSCO) are not a group's own words and are not counted.

Scores: 16 groups at 50 (hybrid on every host), Euroclear and JPX at 45 (hybrid on some), Deutsche Börse, SIX, JASDEC, the Shanghai and Shenzhen exchanges and CSDC at 40 (classical only). Published as the fourth table on the Financial system page, with one page per group (`fmi-*.html`) and a row on compare.html.

### Market-infrastructure milestones

- **M73 (done):** registry with 24 groups and homepage hosts; `--key fmis` for `institutions` commands; `fmi.yml`; empty evidence file; tests.
- **M74 (done):** first `fmi` run; login, portal and API hosts reviewed by hand (38 hosts).
- **M76 (done):** second run (37 of 38 hosts agree); browser check of the six run-only login searches; evidence for all 24 groups; published (table on the Financial system page, one page per group, compare page).
- **Then:** large neobanks (below), and the custodians behind wrapped assets in v1's orbit.

## Neobanks (V2.2-M4)

Started 24 December 2026 (M77).

### Who

Digital-only banks that meet three conditions: a banking licence of their own (a group's banking subsidiary counts), no branch network, and at least 10 million customers in the bank's own latest report. Fifteen banks qualify; fourteen are listed in `registry/neobanks-2026.yaml` (key `neobanks`), ordered by that figure: WeBank, Nubank, MYbank, PicPay, Revolut, Inter&Co, C6 Bank, KakaoBank, Rakuten Bank, SoFi, Toss Bank, K Bank, Monzo, PayPay Bank. Each entry records the figure, its date and the page it was read from. Banks count differently (customers, members, deposit accounts, small businesses served), so the figures decide who is in, not an order of size.

T-Bank also meets the rule but is held back from the list for now (maintainer's decision, 24 December 2026); it can be added back without other changes. Left out, with the reason and a source in the registry: Airtel Payments Bank (a payments-bank licence and about 500,000 physical banking points) and Mercado Pago (its Argentine licence is approved but the bank is not operating yet, and the Mexican application was still pending).

### Hosts and scoring

One homepage host per bank, checked in a browser on 24 December 2026. Login and API hosts come from the first `neobanks` run (workflow `neobanks.yml`, the same steps as `fmi.yml`) and are reviewed by hand. Neobanks run their service mostly in apps, so the public web login may be missing or thin; the page will say so. Scoring, stars and evidence rules are the banks' (`pqcouncil/rules/neobank_evidence.yaml`). T-Bank's homepage presents a certificate from a national root that browsers do not trust; the probe records the certificate either way.

### First run and host review (24 December 2026, M78)

The first `neobanks` run read every homepage: 8 of 15 negotiate the hybrid key exchange (Nubank, PicPay, Revolut, Inter&Co, C6 Bank, SoFi, Monzo, PayPay Bank); WeBank, MYbank, T-Bank, KakaoBank, Rakuten Bank, Toss Bank and K Bank do not. Discovery could not read Revolut, Rakuten Bank and SoFi (HTTP 403) or T-Bank (certificate not trusted), so those and every bank without a candidate were checked in a browser.

Result: a login host for 8 banks, each linked from the bank's own homepage: Nubank (`app.nubank.com.br`, the business-account login; personal accounts are app-only), MYbank (`e.mybank.cn`, enterprise online banking), Revolut (`app.revolut.com`), Inter&Co (`contadigital.inter.co`), KakaoBank (`auth.kakaobank.com`, its authentication-certificate service), Rakuten Bank (`fes.rakuten-bank.co.jp`), Monzo (`web.monzo.com`) and PayPay Bank (`login.paypay-bank.co.jp`); and a developer-API host for Revolut (`developer.revolut.com`). The other 7 carry a `login_search` record: WeBank, PicPay, C6 Bank, Toss Bank and K Bank link no web login (their service is in the app); SoFi's login stays on `www.sofi.com`; T-Bank's page could not be read. 24 hosts in all.

### Evidence and publish (24 December 2026, M79)

Evidence (`pqcouncil/rules/neobank_evidence.yaml`, all 15 reviewed): **discussion** for Nubank, whose CISO told its first Investor Day (December 2026, as reported by the Brazilian press) that the bank's own move to post-quantum cryptography began more than a year earlier and should take less than five years. The other 14 have no published post-quantum plan found; each carries a `searched` note with the languages used. Toss Payments, a sister company of Toss Bank, announced post-quantum cryptography across its payment service in April 2026; it is not the bank and is not counted.

Scores: 8 banks at 50 (hybrid on every host), 6 at 40 (classical only: WeBank, MYbank, KakaoBank, Rakuten Bank, Toss Bank, K Bank). T-Bank, scored 40 in M79, was taken off the list on 24 December 2026 (see Who). Published as the fifth table on the Financial system page, with one page per bank (`neobank-*.html`) that shows the customer figure and its source, and a row on compare.html.

### Neobank milestones

- **M77 (done):** registry with 15 banks, customer figures and homepage hosts; `--key neobanks`; `neobanks.yml`; empty evidence file; tests.
- **M78 (done):** first run; login and API hosts reviewed by hand (24 hosts).
- **M79 (done):** second run and comparison; evidence for all 15 banks; published (table, one page per bank, compare page).
- **Then:** the custodians and issuers behind tokens in the CoinGecko top 100 (below).

## Custodians and issuers (V2.2-M6)

Started 24 December 2026 (M80).

### Who

The off-chain companies that the Crypto section's tokens rest on. Every token in `registry/coingecko-top100.yaml` of kind `custodial` or `rwa`, and every fiat-backed stablecoin of kind `token`, maps to the company that issues it or holds its reserves; one entry per company, in `registry/custodians-2026.yaml` (key `custodians`), with the top-100 symbols it stands behind. Twenty-two companies:

- Stablecoin issuers: Tether (USDT, XAUT), Circle (USDC, EURC, USYC), Paxos (PAXG, USDG, PYUSD), Ripple (RLUSD), World Liberty Financial (USD1), Anchorage Digital (USDGO), Societe Generale-FORGE (EURCV), TrueUSD (TUSD).
- Tokenized-fund and loan issuers: BlackRock (BUIDL), Ondo Finance (USDY), Superstate (USTB), Spiko (EUTBL, EURSAFO), Centrifuge (JAAA), Figure (FIGR_HELOC).
- Exchanges and platforms behind custodial tokens: Binance (BFUSD), OKX (OKB), Bitfinex (LEO), Bitget (BGB), Gate (GT), HTX (HTX), WhiteBIT (WBT), Nexo (NEXO).

Left out: crypto-collateralised and synthetic dollars (DAI, USDS, USDe, GHO, USDF, USDD, USD0), which have no such company; SoFiUSD, because SoFi is already in the neobank list; United Stables (U) and Open USD (OUSD), whose issuer and reserve holder are not yet identified in our registry. A test checks that every custodial, RWA and fiat-backed token is either mapped to exactly one company or listed as left out.

### Hosts and scoring

One homepage host per company, checked in a browser on 24 December 2026 where we were not sure of the address. Login and API hosts come from the first `custodians` run (workflow `custodians.yml`, the same steps as `neobanks.yml`) and are reviewed by hand. The score covers the company's own public services and what it documents; the tokens themselves keep their chain scores in the Crypto section, and a company page will link the two. Scoring, stars and evidence rules are the banks' (`pqcouncil/rules/custodian_evidence.yaml`).

### First run and host review (24 December 2026, M81)

The first `custodians` run read every homepage: 19 of 22 negotiate the hybrid key exchange; Societe Generale-FORGE, TrueUSD and HTX do not. Discovery found login links for 10 companies and could not read WhiteBIT (HTTP 403); every company without a usable candidate was checked in a browser.

Result: a login or app host for 12 companies, each linked from the company's own homepage: Tether (`app.tether.to`), Circle (`app.circle.com`), Paxos (`dashboard.paxos.com`), Ripple (`home.ripple.com`), Anchorage Digital (`anchoragelogin.com`), TrueUSD (`login.tusd.io`), Ondo Finance (`app.ondo.finance`), Spiko (`app.spiko.io`), Centrifuge (`app.centrifuge.io`), Binance (`accounts.binance.com`), OKX (`app.okx.com`) and Nexo (`platform.nexo.com`). The other 10 carry a `login_search` record: World Liberty Financial, Societe Generale-FORGE and BlackRock link no client login of their own (BlackRock's only candidate was a third-party mutual-fund portal); Figure's only login link goes to Figure Markets, a separate company; Superstate, Bitfinex, Bitget, Gate, HTX and WhiteBIT keep their login on the homepage host. Documentation sites (`docs.*`) are not taken as API hosts. 34 hosts in all.

### Evidence, second run and publication (24 December 2026, M82)

The second run measured the 12 new login hosts for the first time; the third run (24 December 2026) agreed on all 34 of 34 hosts. Login results: Ripple's `home.ripple.com` and TrueUSD's `login.tusd.io` are classical, the other ten are hybrid.

Evidence for all 22 companies is in `pqcouncil/rules/custodian_evidence.yaml`, reviewed on 24 December 2026, under the same rules as banks (the company's own publications only; press counts as discussion at most; work by sister companies, DAOs or partners is noted but not counted):

- **Scheduled (4):** Circle (readiness targets for its issuance, administration and custody keys by 31 March 2027), Ripple (XRP Ledger readiness plan to 2028), OKX (X Layer plan with dates), Bitget (dated plan in a commissioned release).
- **Proposal (2):** Anchorage Digital, which also documents post-quantum cryptography in production inside its HSM infrastructure and hybrid internal TLS (`live_beyond_tls`, +25); Binance (a programme with scope; deadlines appear only in the press).
- **Discussion (4):** BlackRock, Gate, WhiteBIT, Nexo.
- **None (12):** Tether, Paxos, World Liberty Financial, Societe Generale-FORGE, TrueUSD, Ondo Finance, Superstate, Spiko, Centrifuge, Figure, Bitfinex, HTX, each with a `searched` note.

Scores: Anchorage Digital 75; 17 companies at 50 (hybrid on every host); Ripple 45 (hybrid homepage, classical login); Societe Generale-FORGE, TrueUSD and HTX 40 (classical only). Published as the sixth table on the Financial system page, with one page per company that lists its tokens, and each token page links back to its issuer or custodian.

### Custodian milestones

- **M80 (done):** registry with 22 companies, their tokens and homepage hosts; `--key custodians`; `custodians.yml`; empty evidence file; tests, including the token-coverage check.
- **M81 (done):** first run; login and app hosts reviewed by hand (34 hosts).
- **M82 (done):** second and third runs (34 of 34 hosts agree); evidence for all 22 companies; published (table, one page per company, links between token and company pages, compare page).

## Signals and how each is observed

All observation is passive: ordinary connections and public documents, exactly what any browser or reader does.

1. **TLS key exchange (observed).** For each institution's homepage, retail login host and public API host: does a TLS 1.3 client offering only `X25519MLKEM768` (and a second time offering only classical groups) complete the handshake? One normal handshake per host per run. Hosts are listed in the registry with the source that names them (the institution's own site).
2. **Certificates (observed).** Leaf and intermediate signature algorithms and key sizes from the same handshake. Expected to be classical everywhere today (no public CA issues PQ certificates yet); recorded so the change is visible when it comes.
3. **Customer authentication (observed, light).** Whether the login offers passkeys/WebAuthn, and the public-key algorithms the relying party accepts, where that is visible without signing in. No account creation, no sign-in.
4. **Published plans (read).** PQC roadmaps, annual-report and Pillar 3 / 10-K risk disclosures, statements to supervisors, crypto-agility programmes, membership in industry PQC groups (FS-ISAC, Europol's Quantum Safe Financial Forum, GSMA PQTN where relevant). Each claim links to the document and quotes nothing longer than a short phrase.
5. **Vendors (read, optional).** Publicly named core-banking, HSM and PKI vendors and those vendors' PQC status. Only where the institution names them.
6. **Disclosure request.** As with Gate in v1: a short, public questionnaire sent through each institution's official channel, answers published as given. Claude never sends these; Filip does.

## Scoring (decided 15 December 2026)

Only what is live counts. Published plans are shown, but they do not move the score until the thing they promise is deployed.

- Baseline 100.
- **Authentication:** -60 while the observed endpoints authenticate with Shor-broken signatures (classical RSA or ECDSA certificates). Today that is every bank, because no public CA issues post-quantum certificates yet; the deduction goes away when a bank's public hosts serve post-quantum or hybrid certificates. This mirrors v1's -60 for Shor-broken crypto authorising spends.
- **Key exchange:** +10 when every observed host of the bank (homepage, retail login, and the customer-data API host where one is published) negotiates a hybrid post-quantum group (X25519MLKEM768 or another standardised hybrid ML-KEM group); +5 when some do; 0 when none do. Only some banks publish an API host (PostQuantumSecurity.org tests one for 27 of 100), so a missing API host is not held against a bank.
- **Live beyond TLS:** +25 when the bank itself documents a production post-quantum deployment beyond public TLS (for example PQ-signed internal PKI, payment messaging or customer authentication), with a source. This is v1's "activated".
- **Plans: a star, not points.** A published discussion, proposal or dated plan earns a ★ next to the score, labelled with its stage (discussion, proposal, scheduled) and linked to the source. It adds nothing to the score. Press releases and conference talks alone are "discussion" at most; a target date alone is not "scheduled" (same rules as v1).
- Grades: A >= 80, B >= 60, C >= 40, as in v1.

So today a bank with hybrid key exchange on all its observed hosts scores 50 (C), one with none scores 40 (C), and only a documented live deployment beyond TLS lifts a bank into B. The table can be sorted by score or filtered by star stage.

Why plans do not count for banks when they do for chains: a chain's plan is a public proposal in a repository we can read, while a bank's plan is a statement we cannot check against code. The star keeps the information visible without rewarding announcements.

Every bank page says plainly what the score covers (public endpoints and what the bank itself documents) and what it cannot see (interbank messaging, card authorisation, HSMs, internal systems), as PostQuantumSecurity.org does.

## Architecture reuse

- `registry/largest-banks-2026.yaml` (M34): generated by `pqcouncil banks import` from PostQuantumSecurity.org's bank adoption CSV (CC BY 4.0, attributed in the file): rank, name, country, region and total assets (S&P April 2026 edition), the homepage, retail login and (where they test one) API host, their result per host, and the G-SIB bucket from `pqcouncil/rules/gsib_2026.yaml`. Using their hosts makes the cross-check like-for-like; hosts we add or change later will carry the URL on the bank's own site that names them.
- New profile kind `institution` next to `chain`; same `profiles/` layout and score lock (`data/score-lock.json` gains an `institutions` map).
- TLS probe: `tools/tlsprobe`, a small Go tool (built in M33). Go's `crypto/tls` (1.24+) negotiates X25519MLKEM768 natively, while Python's `ssl` module cannot select groups and the runners' OpenSSL 3.0 does not know ML-KEM. Two ordinary handshakes per host (hybrid-only, then classical for TLS version and certificate), one host at a time, JSON output.
- Site: a second table "Financial institutions" with the same sortable/filterable columns, plus a v1-vs-v2 comparison note on the explainer.
- Batch: the TLS probe runs in the existing twice-daily batch; documents are reviewed by hand like v1's plan stages.

## Legal and ethics

- Passive only: normal TLS handshakes to public hosts at a browser's rate (a few per host per day), and public documents. No scanning of ports, paths or internal ranges; no sign-in; no load testing; nothing that looks like probing someone else's systems.
- Publish method and code, as in v1, and offer a correction channel for each institution.
- Identify the probe with a descriptive SNI-only connection and a public page explaining it.
- No legal advice is implied; before V2-M2 goes public, check the terms of use of each host type that is probed.

## First bank cross-check (15-16 December 2026)

- All 224 host entries were probed. **206 agree** with PostQuantumSecurity.org, **0 disagree**.
- **12 hosts the tracker marked undetermined** got a clear answer from our probe, all classical: mostly mainland Chinese banks (Agricultural Bank, China Construction Bank, Postal Savings Bank, Bank of Communications, Shanghai Pudong Development Bank, China Minsheng, Bank of Beijing, China Zheshang) and Sberbank.
- **6 hosts our probe could not reach:** two PSD2 open-banking API gateways (Crédit Agricole Italia, Intesa Sanpaolo) that refuse handshakes without a client certificate, and four hosts that time out or refuse connections from GitHub's runners (China Everbright Bank twice, Shinhan, Bank of Shanghai), which suggests geographic filtering. The probe now records `client_cert_requested`, and a certificate request during the hybrid handshake counts as proof that the hybrid group was negotiated.

## Bank review and scores (V2-M2, started 18 December 2026)

- `pqcouncil/rules/bank_evidence.yaml` records, per bank, what the bank itself documents: the star stage of its published plans, whether a production post-quantum deployment beyond public TLS is documented, the sources, and the review date. Banks without an entry show as "not yet reviewed".
- First review: the six G-SIBs in buckets 3 and 4. JPMorgan Chase: proposal (a named PQC modernization function and published supplier requirements, no dated plan). Bank of America, Citigroup, HSBC, BNP Paribas: discussion. ICBC: no star. None documents a production post-quantum deployment beyond public TLS; pilots (HSBC's tokenised gold) earn nothing.
- Second review (18 December 2026), the seven G-SIBs in bucket 2: Agricultural Bank of China discussion (a branch executive's article); Bank of China, Barclays, China Construction Bank, Goldman Sachs, Crédit Agricole and UBS no star, because nothing the banks themselves published was found. Entries with no evidence carry a `searched` note: not found is not the same as does not exist, and banks can correct us.
- Third review (23 December 2026), the 15 G-SIBs in bucket 1 that are in the list (State Street is not): Santander and Royal Bank of Canada proposal (the Santander Quantum Threat Program, a long-term roadmap since 2022; RBC's Quantum-Safe Security Program, announced 28 September 2026, for quantum-safe client services within several years; neither has dated milestones). BNY, Wells Fargo, Bank of Communications, ING, Société Générale and Mizuho discussion (careers pages, conference talks, interviews, an executive's article, a group research journal). Deutsche Bank, BPCE, Morgan Stanley, MUFG, Sumitomo Mitsui, Standard Chartered and Toronto-Dominion no star, each with a `searched` note. None documents a production post-quantum deployment beyond public TLS. With this, all 28 G-SIBs in the list are reviewed: 3 proposal, 11 discussion, 14 no star.
- Second full bank run (18 December 2026): 205 agree, **1 disagrees**: Woori Financial Group's homepage negotiated hybrid key exchange for our probe and was classical in the tracker's 15 December scan. A change since their scan is the likely reason; the next run and the tracker's next scan will show it.
- **Quantum key distribution is recorded but earns no points.** JPMorgan Chase and ICBC run QKD links in production; QKD is not post-quantum cryptography and is not recommended by the NSA, NCSC or ANSSI as a replacement, so it stays in the notes. This is a decision to confirm.
- `pqcouncil banks score` computes scores from our probe and the evidence file; the `banks` workflow writes them to the run summary and the artifact as a work file. All 28 G-SIBs in the list are reviewed (23 December 2026).
- **Publishing machinery (M49, built, switched off).** The `banks` workflow can push a branch `chore/bank-snapshot-DATE` with `data/banks-probe.json` (the probe output) and `data/bank-score-lock.json` (`pqcouncil banks lock`: per bank the hosts, score, grade, star, its source and the breakdown). `tests/test_bank_lock.py` rebuilds the lock from the committed snapshot and the evidence file, so changing either needs `pqcouncil banks lock registry/largest-banks-2026.yaml --probe data/banks-probe.json` in the same PR (offline, no new probe). The Institutions page shows the Banks table (rank, bank, country, G-SIB bucket, hosts, score, star linked to its source; region and G-SIB filters; sortable) only when the lock says `"published": true`; until then the page stays "in preparation". Turning it on is one line in a PR, and Filip's call.
- **Published (M50, 23 December 2026).** First snapshot and lock (probe of 23 December 2026), `published: true`, at Filip's decision. 100 of 100 banks scored, all C (49 at 50, 18 at 45, 33 at 40); the 28 G-SIBs carry their reviewed stars, the other 72 banks show "not yet reviewed".
- **Fourth review (23 December 2026), largest banks outside the G-SIB list, ranks 10 to 42 (16 banks):** BBVA proposal; Postal Savings Bank of China, Industrial Bank, Intesa Sanpaolo, Lloyds and Scotiabank discussion; ten no star with `searched` notes. 44 of 100 banks reviewed; the remaining 56 show "not yet reviewed".
- **Fifth review (23 December 2026), ranks 43 to 100 (56 banks):** 15 discussion (ANZ, Westpac, OCBC, ABN AMRO, CaixaBank, Capital One, Bank of Jiangsu, Bank of Nanjing, KB, Shinhan, Hana, Woori, NongHyup, Bradesco, Erste), 41 no star. All 100 banks are now reviewed: 4 proposal (JPMorgan Chase, Santander, RBC, BBVA), 31 discussion, 65 no star. Korean and Brazilian entries rest on national press and are worth rechecking when the banks publish themselves.
- **What the probe does, for the terms-of-use question.** Per host and run: one TLS handshake that offers only the hybrid group and one ordinary handshake, the same a browser makes before it requests a page; no page, login form or API endpoint is requested, nothing is submitted, and each sector runs once a month on a schedule plus occasional manual runs. Bank website terms usually restrict automated access to site content (scraping, crawling) rather than connection set-up, and PostQuantumSecurity.org publishes the same kind of measurement for the same hosts. This is a description of what we do, not legal advice. The full review of sources, probing and publishing is in [`legal-review.md`](legal-review.md) (24 December 2026).

## Milestones

- **V2-M1 (offline):** TLS probe (M33); bank registry built from the tracker CSV and a manual `banks` workflow that probes every host and compares the result with the tracker host by host (M34); then every disagreement explained (different host, date, group offered or IP), before anything is scored. Nothing published on the site yet.
- **V2-M2:** published-plan review (stages) for all 100, starting with the 29 G-SIBs; score lock; institution pages; "Banks" table on the site with G-SIB, country and region filters.
- **V2-M3:** disclosure questionnaire and correction channel; payment networks. Correction channel done (M65, 23 December 2026): every bank and insurer page links a prefilled issue form (`.github/ISSUE_TEMPLATE/institution-correction.yml`); reports are checked against a public source. State Street (the one G-SIB outside the top 100) was added by hand in M71 (`pqcouncil/rules/bank_extras.yaml`, hosts from its own homepage; evidence reviewed: discussion); it is shown as not probed yet until the next `banks` run probes its two hosts. Insurers have their own milestones (V2.1-M1 to M4, above).
- **V2-M4 (done, M72):** "Your chain next to your bank" (`compare.html`, under Learn): a picker for one crypto asset and one institution, a plain explanation of why the two scores measure different things (source code and plans for chains, public TLS and published plans for institutions), and a summary table by group (crypto networks counted once; tokens are left out because they share their chain's score).

## Decisions

1. Same repository as v1 (decided 15 December 2026); split later only if v2 outgrows it.
2. Population: the 100 largest banks by assets, with G-SIB status as a filter (decided 15 December 2026).
3. Score counts only what is live; published plans are a star, not points (decided 15 December 2026; see Scoring).
4. PostQuantumSecurity.org: cite, and contact them about cooperation (decided 15 December 2026). Their answer, if any, is recorded here.
