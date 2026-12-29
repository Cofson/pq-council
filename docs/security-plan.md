# Security track plan (V3)

Status: in force; principles decided 29 December 2026. V3.0 is built (token control summaries and a first bridges page); V3.1, V3.2 and V3.3 have their first sets of entries; V3.4 is built.

PQ Council answers one question today: how ready is each crypto network and financial institution for post-quantum cryptography. The security track adds the questions a reader asks next: who can move or freeze the money today, what has already gone wrong, and whether the tools people hold their keys in are ready. Each part attaches to pages that already exist instead of creating a second site.

## Principles

- **Same evidence rules as the rest of PQ Council.** A project's own publications, code and on-chain state count; press counts as discussion at most; work by partners or sister companies is noted but not counted. Every fact links its source and the date it was read.
- **Facts, not a score.** Every part is sourced facts on the existing pages. Decided on 29 December 2026, after the facts had been public for two releases (1.3.0 and 1.4.0): the security track gets no score of its own and feeds no readiness score. The facts differ too much in kind (signer thresholds, incidents, library versions, wallet support, TLS set-up) to add up to one number without hiding what each means.
- **No new private data.** Only public code, chain state, documentation and incident reports. Nothing about individuals beyond the public role of a key holder (for example "Circle multisig signer"), as the key-holder pages already do.
- **Separate from the post-quantum score.** Nothing in this track changes the readiness score. Reopening that decision needs a method update and an independent review first.
- **Independent.** As with readiness scores, no project can pay to change what is shown.

## Order

| Milestone | Part | Attaches to | First scope |
|---|---|---|---|
| V3.0 | Admin keys and bridges | Token pages, key-holder sections, chain pages | Multisig thresholds, timelocks and upgrade authorities for the ~18 tokens with key-holder data; signature schemes of the bridges that carry top-100 tokens |
| V3.1 | Past incidents | Token, chain and institution pages | Dated incidents with amount, root cause class (key compromise, bridge, contract bug, operational) and source; top-100 assets and the bridges above first |
| V3.2 | Post-quantum library vulnerabilities | Playbook entries and chain pages | Known flaws in the post-quantum libraries chains depend on (for example the missing checksum in solana-winternitz 0.1) with status: open, fixed, version |
| V3.3 | Wallets and hardware wallets | New "Wallets" section linked from asset pages | Post-quantum signing support in the major software wallets, hardware wallets and custody HSMs, by chain, with status from their own releases |
| V3.4 | Deeper TLS for institutions | Institution pages and the probe | Certificate signature algorithm and key size, certificate lifetime, HSTS, protocol versions; "harvest now, decrypt later" exposure explained per host |

## V3.0 Admin keys and bridges

What a reader learns: who can mint, freeze, pause or upgrade a token or bridge today, how many signatures that takes, and whether a delay protects users.

- **Data:** existing `data/key-holders.json` and the key-holder readers; on-chain multisig owner counts and thresholds (Safe and similar), timelock minimum delays, proxy admin addresses; bridge documentation for guardian or validator sets and their signature schemes.
- **Output:** per token a short table (role, holder type, threshold, delay, scheme) and one line on whether every path is classical; per bridge a page with the same fields.
- **Built (token part):** `pqcouncil/control.py` groups each token's roles into five powers (upgrade, mint, freeze or seize, pause, full control) and walks every holder tree for the path that needs the fewest distinct keys, with the timelock delay on that path. Multisig thresholds, weighted quorums, timelock proposers and separate executors are counted. A contract holder is never counted as the weakest path, because it may have its own signers; its owner's requirement is shown instead. Shown on token pages and in token reports, from the existing key-holder snapshots, with no new data source.
- **Built (bridge part):** `bridges.html` from `pqcouncil/rules/bridges.yaml`: Wormhole, Circle CCTP, Chainlink CCIP and LayerZero V2, each with who attests, signatures needed, scheme, who can change the signers and the tokens its own docs say it carries. Analysts' figures are labelled; unstated fields say so. Since then: the key-holder job reads CCTP's attester threshold, enabled attesters and attester manager from the MessageTransmitterV2 contract on Ethereum (`onchain` in `bridges.yaml`, `read_bridges` in `onchain.py`), and bridges list the top-100 tokens they carry with a source each (USDC and EURC over CCTP; USDe and PYUSD over LayerZero). Asset pages link their bridge. The Wormhole guardian set and its quorum are read the same way from the Wormhole core contract on Ethereum. Chainlink CCIP's v2.0 committee verifier on Ethereum is read through `getAllSignatureConfigs` (threshold and signers per source chain), and its code names the scheme: ECDSA secp256k1.
- **Open question:** the Etherscan Free plan decision (`docs/legal-review.md`) decides where event logs come from before this grows.

## V3.1 Past incidents

What a reader learns: whether the risk is theoretical, and which class of failure has already happened to this asset or its bridges.

- **Data:** public post-mortems by the affected project first; then established incident databases used only as pointers to primary reports.
- **Output:** a dated list per page (date, amount at the time, cause class, recovered or not, source). No speculation on attribution.
- **Built (first set):** `pqcouncil/rules/incidents.yaml`, shown as "Past incidents" on asset pages and under each bridge on `bridges.html`. Six entries: Bitcoin value overflow (2010), Zcash counterfeiting flaw (disclosed 2019, no known exploitation), Maker zero-bid auctions (2020), Wormhole on Solana (2022), BSC Token Hub (2022) and the PYUSD mistaken mint (2025). Amounts are given in the source's own units, never converted. Each entry says whether its source is the project, an official record or a report quoting the project. Not a complete history; entries are added one source at a time.
- **Second set:** Solana's 17-hour outage (2021), the Hedera Smart Contract Service exploit (2023), the Cetus exploit and Sui validators freezing and reclaiming the attacker's funds (2025) and the Cardano chain partition (2025), each from the project's own post-mortem, status page or statement. The state label now reads "funds taken or minted" or "no funds taken", which fits outages and chain splits better than "exploited".
- **Third set:** ETH 2016 (spam attacks, EIP-150), ETC 2020 (51% attacks), POL 2021 (MRC20 exploit) and XRP 2025 (xrpl.js supply-chain compromise). New classes "consensus attack" and "supply chain"; `exploited: null` shows "losses not stated" when the sources do not say.

## V3.2 Post-quantum library vulnerabilities

What a reader learns: whether the post-quantum code a chain relies on has known flaws.

- **Data:** security advisories, issue trackers and audit reports of the libraries named in chain profiles and playbook entries.
- **Output:** per library: advisory, affected versions, fixed version, which chains use it.
- **Built (first set):** `pqcouncil/rules/pq_libraries.yaml`, shown on `libraries.html` (Crypto section) and as "Post-quantum libraries in use" on the pages of chains whose scanned code uses a listed library. Five libraries: CIRCL (used by Cosmos Hub for ML-DSA-65; four advisories, none in its ML-DSA package), fips204 (vendored by Subtensor; no advisory found in the databases searched), solana-winternitz (playbook; 0.1 signs without the checksum, no fixed release recorded), libcrux-ml-dsa (two verification advisories, fixed in 0.0.8) and pqcrypto-mldsa (unmaintained). Each advisory names the part of the library it concerns. Since then, `pqcouncil libversions` (a batch step) reads the version each chain's code uses from the repository at the commit the scan uses (`version_from` in the data file: CometBFT's go.mod for CIRCL, Subtensor's vendored Cargo.toml for fips204) and compares it with each advisory's fixed version; chain pages and the libraries page show the result.

## V3.3 Wallets and hardware wallets

What a reader learns: whether they can hold a post-quantum key for a given chain today, and where.

- **Data:** release notes and documentation of each wallet and device maker; testnet-only support is marked as such.
- **Output:** a matrix wallet by chain (supported, testnet, announced, none) with sources and dates.
- **Built (first set):** `pqcouncil/rules/wallets.yaml`, shown on `wallets.html` (Crypto section) and linked from every asset page. Four entries from vendor sources only: Trezor Safe 7, Ledger signers, Thales Luna HSM and Entrust nShield HSM. Each answers three separate questions: does the device protect itself with post-quantum signatures, can it sign transactions with post-quantum keys today, and which algorithms are named. The wallet-by-chain matrix is not built yet: none of these hardware or custody vendors documents post-quantum transaction signing for any chain, so every cell would read "none"; it becomes useful once a vendor ships chain support.
- **Built (software wallets):** QRL Wallet (XMSS on QRL mainnet), the QRL 2.0 Zond web3 wallet (ML-DSA, testnet), Tectonic PQ Wallet (ERC-4337 accounts that also require a post-quantum signature), Phantom (plan; post-quantum transport only) and Trust Wallet (statement of intent). A wallet known only from press reports, such as MetaMask's December 2026 announcement, waits for a vendor page.

## V3.4 Deeper TLS for institutions

What a reader learns: beyond the hybrid key exchange, how strong and current each public host's TLS set-up is.

- **Data:** the existing probe, extended to record certificate signature algorithm and key size, validity period, HSTS header and protocol versions. Same handshake-only approach: no pages requested beyond what the browser-equivalent connection needs.
- **Output:** extra columns on institution pages; the score changes only after a method update.
- **Built:** `tools/tlsprobe` records the certificate's issue date and lifetime, whether a handshake allowing only TLS 1.0/1.1 succeeds, and the HSTS header from one `HEAD /` request (no redirects, no body; `-no-hsts` turns it off). Institution pages show a "TLS set-up details" table per host (certificate signature, lifetime, TLS 1.0/1.1, HSTS). Hosts probed before this change say "not recorded yet" until the next monthly run. No score changes.
- **Cadence (decided 29 December 2026):** monthly. Each institution group's workflow probes all its hosts on its own day early in the month (banks on the 1st, insurers the 2nd, payment networks the 3rd, market infrastructure the 4th, neobanks the 5th, token issuers the 6th) and opens a pull request with the new snapshot; the hand-run `tls-probe` workflow stays for spot checks of single hosts.

## Not in scope

- Scanning private systems, penetration testing or anything beyond public handshakes, code and chain state.
- Rating the security of individual people or wallets.
- Investment advice.
