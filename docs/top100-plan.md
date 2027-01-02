# Plan: covering the CoinGecko top 100

Goal: a public, reproducible post-quantum readiness report for every asset in the CoinGecko top 100, refreshed automatically, with a migration plan per protocol and concrete steps for users.

The classification lives in [`registry/coingecko-top100.yaml`](../registry/coingecko-top100.yaml) (snapshot of 21 Dec 2026, 100 entries). Every entry has been checked against primary sources; none is marked `verify: true` any more. The first snapshot (3 Dec 2026) had 99 entries and 38 to verify.

## Registry fields

| Field | Meaning |
|---|---|
| `rank`, `symbol`, `id`, `name` | From CoinGecko (`id` is filled in by the first automatic refresh) |
| `kind` | `client` (own L1 node software), `fork` (reuses a parent profile), `l2`, `token`, `rwa` (tokenized fund or commodity), `custodial` (exchange token), `closed` (node not fully open source), `unknown` (new, not classified yet) |
| `profile` | Built-in profile that scans it, or the name of a planned one |
| `fork_of` | Parent client for forks |
| `hosts` | Host chains for tokens, RWAs and exchange tokens |
| `verify: true` | Classification not yet checked against primary sources |

`pqcouncil registry-refresh` runs daily in the `registry` GitHub Action. Every refresh is tested, committed to `main` and published by the Action on its own, so the ranks and the footer's data date stay current. When an asset entered the top 100 it is published as "Not yet classified" (`kind: unknown`) and the Action opens an issue listing what needs a classification; publishing does not wait for it. If the tests fail, nothing is published and the refresh goes to a branch instead.

## Key insight: 100 assets, about 25 things to analyse

| Kind | Assets (21 Dec 2026) | What decides their PQ risk | How we cover it |
|---|---|---|---|
| Own L1 client | 23 | Node code: signatures, consensus, p2p | One profile per client |
| Fork of a covered client | 10 | Same as parent, plus local changes | `extends:` profile inheritance |
| Token on a host chain | 44 | Host chain + issuer/admin keys + bridges | Host-chain profile + one generic contract scanner |
| Tokenized fund / commodity | 10 | Issuer custody + host chain | Contract scanner + disclosure checklist |
| Exchange token | 8 | The exchange's own key management | Disclosure checklist only |
| L2 | 2 | Proof system (BN254 SNARK vs. STARK), sequencer and bridge keys | L2 profile type |
| Closed node software | 3 | Not auditable from source | Disclosure checklist, flagged "not auditable" |

Hosts are filled in for all 44 tokens. Most live on a handful of chains: Ethereum (32), Solana (12), BNB Chain (9), TRON (6) and XRPL (2); six more chains carry one token each. Some tokens are on several chains. Getting those five host chains right covers most of the list by market cap.

## Phases

### Phase 0: done
- Crypto Inventory agent, `bitcoin-core` and `go-ethereum` profiles.

### Status after M1 (v0.2)
- Done: profile inheritance, batch runner, readiness score, and profiles for Agave, rippled, java-tron, BSC, Dogecoin and Litecoin. 42 of 99 assets are covered: 8 directly and 34 through their host chain.
- Done in the same milestone: weekly registry refresh from the CoinGecko API, opened as a PR for review.
- Not done: Bitcoin Cash (Bitcoin Cash Node is hosted on GitLab).

### Status after M14 (v0.15)
- Done: BNB Chain key holders. USD1 has the same setup as on Ethereum (owner and proxy admin under 3-of-6 and 3-of-5 Safes). Binance-Peg USDT's owner and Binance-Peg USDC's proxy admin are single keys (Binance-Peg tokens are issued by Binance; who holds those keys is not shown on-chain).
- Playbook: entries built on ML-DSA (NEAR, Cosmos, Canton, Cardano) now note Anthropic's module-lattice algorithm of 2026-11-30 and the review group's assessment (no practical threat to the standard parameters; lower long-term confidence in structured lattices). Pearl's XMSS uses SHAKE256, so the 2026 SHA-256 attack on LMS/XMSS (ePrint 2026/2635) does not apply to it.
- INJ stays closed: `InjectiveFoundation/injective-core` now holds only a notice that the source is private from 2026-09-09.

### Status after M13 (v0.14)
- Done: Solana. Mint and freeze authorities of USDC, USDT, PYUSD, USD1 and EURC are single Ed25519 keys (snapshot at slot 477,503,697). PYUSD is a Token-2022 mint whose extension authorities (permanent delegate, transfer hook, confidential transfers, metadata, transfer fees) are single keys too.
- Done: TRON. USDT's owner is a 2-of-3 multisig wallet of single keys (block 88,580,236), against 3 of 6 on Ethereum.
- The symbol check only catches typos: one Solana address written from memory failed it and nothing was recorded; the mint was corrected from Tether's own listing.
- Public TronGrid rate-limits keyless clients; the reader falls back to a second node and backs off.

### Status after M12 (v0.13)
- Done: AccessControlEnumerable members are read directly. USDY now shows its roles: DEFAULT_ADMIN_ROLE and LIST_CONFIGURER_ROLE held by a 4-of-7 Safe, four minters, and two pausers (a 4-of-7 Safe and a 1-of-9 Safe).
- Done: AccessControl members, Maker-style wards (Rely and DAI's LogNote) and timelock proposers from event logs, confirmed with hasRole()/wards(). Public RPC nodes refuse whole-history eth_getLogs (one allowed 50 blocks), so logs come from Etherscan's API when `ETHERSCAN_API_KEY` is set as a repository secret.
- With the key set (snapshot at block 26,558,862): RLUSD's roles are held by contracts (Ripple's own multisig contracts); GHO's by Aave governance contracts; DAI, USDS and SKY wards are contracts, with USDS and SKY behind a 2-day timelock. The USDG and PAXG timelocks have a single-key proposer; the USDe and ENA timelocks a 5-of-10 Safe. Paxos tokens (PYUSD, USDG, PAXG) hold their pause and asset-protection roles in single keys. The six Paxos role ids first shown by hash are USDG's rewards roles (MULT_ADMIN, MULT_RATE, PAYOUT_GROUP_ADMIN, PAYOUT_GROUP_REGISTRAR, CLAIM_ADMIN, CLAIM_OPERATOR), from Paxos' public contracts. Since M17 timelocks also list executors and cancellers, RLUSD's MultiSign contracts show quorum and signers, and TRON keys show whether they have signed. The first such snapshot (Ethereum block 26,560,897, 5 Dec 2026): RLUSD's admin and upgrader are a MultiSign with quorum 7 of total weight 26 across 11 single-key signers, its pauser and clawbacker a quorum of 2 across 22 signers, and one minter a quorum of 2 across 31 signers; the USDG and PAXG timelocks are proposed, executed and cancelled by the same single key; the USDe/ENA timelock is executed by a single key or either of two Safes (5 of 10, 3 of 6); all three owners of TRON USDT's 2-of-3 multisig have signed transactions, so their public keys are on-chain.
- `--rpc` takes several endpoints and falls back between them.

### Status after M11 (v0.12)
- Done: `pqcouncil keyholders` and `data/key-holders.json` (Ethereum, block 26,557,996, 2026-12-04). Token reports and token pages show who holds each role.
- Holders found for 12 of 18 tokens. Examples: USDT's owner is a 3-of-6 multisig wallet; USDC and EURC roles are single keys, some never used; PYUSD's roles are single keys; USDG, PAXG, USDe and ENA sit behind 1-day timelocks; USD1 and USDY are controlled through Safes (3 of 6 and 3 of 5; 4 of 7).
- Not found by getters: RLUSD, USDS, DAI, SKY, GHO, LINK (role registries, wards, or no admin). Next: event logs.
- No Keccak dependency: `pqcouncil/keccak.py` is checked against standard test vectors.

### Status after M10 (v0.11)
- Done: `explorer-sources/` holds explorer-verified source with per-file SHA-256 and retrieval metadata; registry entries point at it with `contracts: {explorer: ...}`.
- USDT (Ethereum, TetherToken 2017): one owner key can issue, redeem, pause, blacklist, destroy blacklisted funds and deprecate the contract in favour of a new address. No signature-based transfer path.
- USD1 (Ethereum, StablecoinV2 implementation behind a TransparentUpgradeableProxy): one owner (two-step transfer) can mint, burn, pause, freeze, `drain` a frozen account to the owner and `reallocate` frozen balances to another account. Holders can move value with EIP-2612 permit and EIP-3009 authorizations, both ECDSA-only (no ERC-1271).
- Pattern fixes: Tether's `BlackList` spelling, the legacy `deprecate`/`upgradedAddress` upgrade, `ERC20PermitUpgradeable`, `ECDSAUpgradeable.tryRecover`, reinitializers.

### Status after M9 (v0.10)
- Done: Canton now includes Splice, the apps that run Canton Coin, without Splice's vendored Canton copy (new profile field `exclude`). Super Validator onboarding tokens are signed with ECDSA on P-256 (JWT ES256); wallets use Canton's party keys.
- Done: exchange-token host chains. OKB is hosted on X Layer (OP Stack since 2025, scanned as the OP Stack), BGB on Morph (new profile: go-ethereum and Tendermint forks pinned to node/go.mod, SP1 proofs wrapped in PLONK over BN254), KCS on KCC (new profile, go-ethereum fork with PoSA). Whitechain is now an OP Stack L2 in custom gas token mode (its PoA L1 is legacy), so WBT is hosted on the OP Stack. GateChain and Gate Layer publish node binaries only.
- Fix: go-ethereum's generated 4-byte selector database is skipped; method names like `Falcon()` had counted as post-quantum code in Morph's fork.
- Exposure: Glassnode's Bitcoin measurement added. Playbook: EdDSA seed proofs (ePrint 2025/1368).
- Not done: USDT and USD1. The sandbox cannot reach Etherscan or Sourcify, and the verified-source mirror on GitHub stops in 2023 and has no USDT. Next step is to check the explorer source into the repository.

### Status after M8 (v0.9)
- Done: Canton (CC) is scanned. The scanner now reads Scala, C# and Move; Canton's code has Ed25519/ECDSA signing, ECIES/RSA view encryption and an experimental, opt-in ML-DSA-65 key spec (release 3.6.1). Canton Coin's own Daml code (Splice) is not scanned yet.
- Done: on-chain exposure as published estimates (`pqcouncil/rules/exposure.yaml`), each with scope, data date and source; shown on chain pages and in reports, without changing the score.
- Done: RLUSD issuer review from Ripple's own repository at a pinned commit. Account pausing now counts as a freeze lever.
- Not done: USDT and USD1. Their deployed source is only on block explorers, which the scanner cannot fetch, and USD1's published code has been reported to differ from the deployed contract.
- Registry: no `verify: true` entries left. HYPE and PI stay closed (no published node source); LIT, OKB, BGB, WBT, WLFI, HTX, KCS and GT hosts confirmed from issuer documents.

### Status after M7 (v0.8)
- Done: second clients. Solana is scanned as Agave + Firedancer (C), Ethereum as go-ethereum + reth (execution) and Lighthouse + Prysm (consensus). A chain scores as its weakest client; reth's signature and EVM code largely lives in the alloy/revm dependencies, which the scan does not include.
- Fix: the FN-DSA/Falcon pattern no longer matches a bare lower-case "falcon" (a word list in Prysm scored as post-quantum code); a regression test covers code-like forms.
- Registry: host chains verified for BUIDL, USDY, WLD, VVV and USD1; World Chain added as an OP Stack host.

### Status after M6 (v0.7)
- Done: migration playbook (`pqcouncil/rules/playbook.yaml`, `docs/playbook.md`) with 17 entries, each sourced from specifications, papers, code or the project's own announcement. Problems are derived from each scan and matched to other chains' prior art on the dashboard and in every chain report.
- Done: disclosure checklist (`pqcouncil/rules/disclosure.yaml`, `docs/disclosure-checklist.md`) for closed, custodial and RWA assets, shown on their dashboard pages.
- Done: MemeCore profile (go-ethereum fork with PoSA). Issuer reviews for USDe and ENA (Ethena's public bug-bounty sources), USDS, SKY, GHO, AAVE (BGD Labs' aave-token-v3) and USDY (Ondo). Freeze detection now recognises blocklists.
- Checked and left out: Mina lists quantum resistance on its roadmap without a design; no entry until a primary source exists.
- Still not covered: HYPE, CC, INJ, PI, LIT (closed or no assessable public node) and BFUSD (off-chain). Their pages carry the disclosure checklist.

### Status after M5 (v0.6)
- Done: profiles for Bitcoin Cash (bitcoin-cash-node, extends bitcoin-core; Quantumroot vaults and CHIP-2026-06), Cronos (cronos + Ethermint, Cosmos SDK and CometBFT forks pinned to the commits Cronos runs), Mantle (OP Stack fork), Beldex (extends monero), Midnight and Pearl (XMSS opcode, activated), plus the OP Stack as the host profile for Base and OP Mainnet.
- Done: host chains researched for 22 tokens, RWAs and exchange tokens (RAIN, U, USDGO, OUSD, BTW, PIEVERSE, ASTER, USDF, WLD, VVV, USDY, USYC, EURSAFO, BUIDL, USTB, JAAA, WBT, OKB, HTX, BGB, KCS, GT). Host mapping now covers Arbitrum, Polygon, Avalanche, Stellar, NEAR, Sui, XDC, Mantle, OP Mainnet and Base.
- Engine: `pqcouncil batch --jobs N` clones in threads and scans in processes; profiles can pin a repository to a commit (`url@<sha>`) so forks are scanned at the version a chain actually runs. New primitive: elliptic-curve multiset hash (ECMH).
- Coverage: 92 of 99 assets (35 directly, 57 through host chains).
- Not covered, with reasons: HYPE and CC (node not fully open), INJ (injective-core not public), BFUSD (Binance-internal balance, not on-chain), M, PI and LIT (no assessable public node yet). These move to the disclosure checklist in M6.

### Status after M4 (v0.5)
- Done: the dashboard (`pqcouncil site`), deployed by the weekly batch workflow to GitHub Pages. Every profile now has a plain-language `briefing:` (headline and plan with timing).
- Fix: tokens on Ethereum now take the weaker of geth and Lighthouse, as ETH itself does.
- Moved on: disclosure checklist for custodial, RWA and closed-source assets and more issuer reviews (now M6).

### Status after M3 (v0.4)
- Done: 18 new chain profiles, covering Zcash (Zebra), Monero, Stellar, NEAR, Avalanche, TON, Sui, Hedera, the Polkadot SDK, the Cosmos Hub (gaia + Cosmos SDK + CometBFT), the Internet Computer, Kaspa, Algorand, Filecoin (Lotus), Stacks, Ethereum Classic (core-geth), XDC, Polygon PoS (Bor + Heimdall) and Bittensor (Subtensor), plus Arbitrum Nitro as the first L2 profile.
- Every migration-plan status is sourced from a public announcement or from code. Algorand (native Falcon from consensus v42) and NEAR (ML-DSA keys since protocol 2.13) are "activated". The Cosmos stack shipped ML-DSA in SDK v0.55 / CometBFT v0.40, which counts as "scheduled" for the Hub.
- Scoring change: exposure is now a fixed -60 whenever Shor-broken crypto authorises spends or consensus, so a profile that maps fewer wallet paths cannot score better.
- Coverage: 64 of 99 assets (29 directly, 35 through their host chain).
- Still open: Bitcoin Cash (GitLab), Cronos and Injective (Cosmos-based app chains), Pi, Beldex, MemeCore, Mantle and Lighter, plus closed-source, custodial and RWA assets (M4).

### Status after M2 (v0.3)
- Done: Lighthouse (Ethereum consensus client: validator BLS, sync committees, PeerDAS KZG, withdrawal credentials) and Cardano as a multi-repository profile (node, ledger, consensus, base). Ethereum now takes the weaker of its two clients.
- Done: the Issuer Contract agent, with reviews of USDC, EURC, PYUSD, PAXG, USDG, DAI, UNI and LINK. USDT's contract is not published on GitHub, so it needs a verified-source fetch, which is planned.
- Coverage: 44 of 99 assets (9 directly, 35 through their host chain, 8 with an issuer review).

### Phase 1: engine changes (needed before scaling)
1. **Profile inheritance** (`extends: bitcoin-core`) for DOGE, LTC and BCH; geth forks (BNB, ETC, XDC); Cosmos SDK chains (ATOM, INJ, CRO); Substrate (DOT, TAO); Stellar (PI); and Monero (BDX).
2. **Batch runner:** `pqcouncil batch registry/coingecko-top100.yaml` clones each repo at a pinned commit, scans it and writes one report per project plus an index.
3. **Readiness score (0–100)** per asset, with every input visible:
   - exposure: Shor-broken crypto in spending authority, consensus or bridges;
   - mitigations found in code: PQ primitives present, key rotation, hash-hidden addresses, account abstraction;
   - a published migration plan (a link to a BIP/EIP/CIP or a roadmap);
   - auditability: open source, or disclosure only.
4. **Registry refresh:** a daily GitHub Action pulls the top 100 from the CoinGecko API. Every refresh that passes the tests goes straight to `main`; new assets are published as not yet classified and listed in an issue.

### Phase 2: L1 clients by market-cap weight
In order:
1. **Agave** (SOL): the address *is* the Ed25519 public key, so every account is exposed from day one.
2. **rippled** (XRP): Ed25519/secp256k1, with built-in regular-key rotation as a mitigation.
3. **java-tron** (TRX): secp256k1; host of most USDT.
4. **BSC** (BNB): extends go-ethereum; BLS fast-finality votes.
5. A **consensus client** (Lighthouse or Prysm): validator BLS, the missing half of Ethereum.
6. **cardano-node** (ADA): Ed25519, VRF and KES for stake pools.
7. **Dogecoin, Litecoin, Bitcoin Cash** through inheritance. Litecoin adds MWEB.

Then: Zcash (Zebra), Monero, Stellar, NEAR, Avalanche, TON, Sui, Hedera, Polkadot SDK, Cosmos SDK, ICP, Kaspa, Algorand, Filecoin (Lotus), Stacks.

### Phase 3: tokens, RWAs and L2s
- **Contract scanner** (Solidity, plus Solana and TRON programs later) for issuer contracts. It looks for admin/owner roles and multisig thresholds, `ecrecover`/EIP-2612 permit paths, upgradeability (proxy admin), and freeze/blacklist/reissue functions. Freeze-and-reissue is a *mitigation*, because the issuer can migrate balances.
- **Bridge and oracle sections** for LINK (OCR report signatures), ZRO (DVN keys) and wrapped assets.
- **L2 profile type** for Arbitrum Nitro, Mantle and Lighter: fraud proofs vs. validity proofs, SNARK on BN254 vs. STARK, sequencer/batcher keys and bridge contracts.

### Phase 4: disclosure-only assets
Exchange tokens, RWA funds and closed-source chains get a standard questionnaire based on public statements: HSM/PQ roadmap, key custody model and incident disclosure. They are scored with an explicit "not auditable from code" label instead of a guess.

## Classes that need special handling
- **Privacy coins (XMR, ZEC, BDX):** besides forged spends, a quantum attacker could *retroactively deanonymise* past transactions. Zcash also relies on discrete-log proof systems, so soundness, and therefore counterfeiting, is in scope. The report must cover history, not only future spends.
- **ZK-heavy systems (Sui zkLogin, World ID, Filecoin, Midnight, ZK rollups):** pairing-based SNARKs (Groth16/PLONK-KZG) fall to Shor; STARK/FRI systems do not.
- **Already partly PQ (Algorand):** state proofs use Falcon. The tool must reward this, not only penalise exposure.
- **Lattice caveat:** projects that migrate to ML-DSA or Falcon get a note about the Nov 2026 structured-lattice research. Hybrid or hash-based fallbacks score higher.

## Outputs
- `reports/<symbol>.md` and `.json` per asset, at a pinned commit.
- `reports/index.md`: a leaderboard by readiness score, with exposure by layer.
- Done in M4: a static site with a per-asset page and a "what should I do as a holder" section.

## Milestones
| Milestone | Scope | Coverage of top 100 |
|---|---|---|
| M1 | Phase 1 engine + Agave, rippled, java-tron, BSC | ~8 L1 assets, ~40 tokens via host chains (chain level only) |
| M2 | Consensus client, Cardano, BTC forks, contract scanner v1 | Issuer-level analysis for Ethereum tokens |
| M3 | Remaining L1 profiles, L2 type | All `client`/`fork`/`l2` entries |
| M4 | Weekly refresh, dashboard site | Same coverage, readable by non-engineers |
| M5 | Remaining app chains and L2s, host chains for tokens and RWAs, parallel batch | 92 of 99 |
| M6 | Migration playbook, disclosure checklist, more issuer reviews, MemeCore | 93 of 99, with sourced prior art |
| M7 | Second clients (Firedancer, reth, Prysm), stricter detection, verified hosts | Depth rather than breadth |
| M8 | Canton, sourced on-chain exposure, RLUSD issuer review, all verification resolved | 95 of 99 |
| M9 | Canton Coin (Splice), exchange-token host chains (X Layer, Whitechain, Morph, KCC), more sourced exposure | 95 of 99, deeper hosts |
| M10 | USDT/USD1 from explorer-verified source in the repository | Issuer reviews 16 → 18 |
| M11 | Admin-key holders from on-chain state (Ethereum) | 12 of 18 tokens with holders |
| M12 | Role registries (enumerable getters; event logs via Etherscan) | USDY roles listed; rest waits on the API key |
| M13 | Key holders on Solana and TRON | 5 Solana mints, USDT on TRON |
| M14 | BNB Chain holders; INJ re-checked | 3 BNB tokens |
| M15 | Plain-language explainer and per-asset answers; GateChain via disclosure; more exposure | Reach |

## Principles
- Every claim links to code (path:line) or to a public source; uncertain items carry `verify: true` until checked.
- No price talk and no buy/sell advice. The tool measures migration readiness, not investment risk.
- Deterministic scans stay separate from LLM judgement. LLM output is labelled and reviewable.
