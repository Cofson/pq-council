# PQ Council

[![ci](https://github.com/Cofson/pq-council/actions/workflows/ci.yml/badge.svg)](https://github.com/Cofson/pq-council/actions/workflows/ci.yml)
[![license](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

**Which parts of a blockchain break when elliptic curves do, how far each chain is from fixing it, and what holders can do today.**

PQ Council scans the source code of blockchain clients and produces, for each chain:

- an **inventory** of every quantum-vulnerable primitive, located down to file and line, grouped by protocol layer;
- a **component map** covering spending authority, consensus, block propagation, P2P, privacy features and precompiles, with what an attacker gains in each and how it can migrate;
- a **PQ readiness score** (0–100) with a breakdown that shows where every point came from;
- **user actions**: concrete steps holders can take before the protocol migrates;
- for tokens, an **issuer contract review**: admin keys, ECDSA signature paths, ERC-1271 support and the levers an issuer has for a migration.

It runs across the **CoinGecko top 100** from a reviewed registry and publishes a leaderboard.

> **Status: v0.3, early.** 9 chains are scanned directly (10 clients, since Ethereum counts execution and consensus). 44 of the top-100 assets are covered: 9 directly and 35 through their host chain, 8 of which also have an issuer contract review. See the [roadmap](#roadmap).

---

## Why now

In December 2026 the NSA told operators of national security systems to accelerate their move to post-quantum cryptography, and Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI and Oracle publicly backed NIST's PQC standards. Cryptocurrencies are exposed in a particular way: their public keys are published on-chain, signatures authorise irreversible transfers, and migration needs coordinated forks plus action from every holder.

For a blockchain, "migrating to PQC" is not a single library swap. Signatures, validator votes, block propagation, P2P handshakes, stealth addresses, confidential amounts, ZK proof systems and the precompiles that smart contracts call can each rest on elliptic curves or pairings. Each chain combines these differently, and PQ Council shows that combination chain by chain.

## Leaderboard (snapshot, 3 Dec 2026)

Full table with per-asset coverage: [`reports/index.md`](reports/index.md).

| Asset | Client scanned | Score | Shor-broken crypto in production files | Migration plan (public) |
|---|---|---|---|---|
| BTC | [Bitcoin Core](reports/chains/bitcoin-core.md) | 53 | 68 | BIP-360 (P2MR) and BIP-361, both drafts |
| ETH | [go-ethereum](reports/chains/go-ethereum.md) + [Lighthouse](reports/chains/lighthouse.md) | 48 | 385 | EF post-quantum roadmap ([pq.ethereum.org](https://pq.ethereum.org/)) |
| BNB | [bsc](reports/chains/bsc.md) | 50 | 169 | none found |
| XRP | [rippled](reports/chains/rippled.md) | 58 | 25 | Ripple roadmap to 2028, draft ML-DSA amendment |
| SOL | [Agave](reports/chains/agave.md) | 51 | 233 | Falcon chosen by Anza and Firedancer |
| TRX | [java-tron](reports/chains/java-tron.md) | 58 | 70 | announced; PQ signatures on testnet only |
| DOGE | [Dogecoin Core](reports/chains/dogecoin.md) | 45 | 27 | none found |
| ADA | [Cardano](reports/chains/cardano.md) (node, ledger, consensus, base) | 51 | 228 | problem statements CPS-0027 / CPS-0030; IOR research funded |
| LTC | [Litecoin Core](reports/chains/litecoin.md) | 45 | 76 | none found |

**How to read it.** A chain with several clients takes its weakest client's score: for Ethereum that is the consensus client, where validator BLS keys live (geth alone scores 58, Lighthouse 48). Every client loses the same 60 points, because transaction signatures and consensus keys are elliptic-curve based everywhere. The spread comes from mitigations that already exist (hash-hidden keys, key rotation, account abstraction) and from how far each migration plan has got. **None of the scanned main branches contains post-quantum signature code yet.** Tokens score as their weakest host chain until the issuer-contract scanner lands.

### Selected findings

- **Solana:** an address *is* its Ed25519 public key, so every account is exposed from creation. The QUIC transport is explicitly restricted to X25519 (`tls-utils`), which rules out hybrid ML-KEM.
- **Ethereum:** beyond EOAs, the EVM precompiles (ecrecover, BN254, BLS12-381, KZG, P256VERIFY) pass their weakness on to every rollup verifier, bridge and smart wallet that uses them.
- **XRP Ledger:** the `ConfidentialTransfer` amendment hides token balances with ElGamal and Pedersen proofs. A quantum attacker could decrypt recorded balances and forge hidden supply.
- **Litecoin:** MWEB's Pedersen commitments and Bulletproofs could be forged, allowing undetectable inflation *inside* MWEB.
- **Bitcoin:** BIP324 P2P encryption is exposed to harvest-now-decrypt-later, a privacy risk rather than a risk to funds. MuHash UTXO-set commitments rest on discrete log.
- **Ethereum consensus:** every attestation, sync-committee signature and builder bid is BLS. Validators with legacy 0x00 withdrawal credentials are controlled by a BLS key, so moving them to an execution address is an action stakers can take today.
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

Circle and Paxos accept ERC-1271 in permit and EIP-3009, so holders who move to post-quantum smart accounts keep those features, and both can upgrade, freeze and reissue. Their quantum risk is concentrated in the keys that hold those roles. DAI and UNI only accept EOA signatures and cannot be upgraded, so their signature paths stay exposed for as long as the contracts exist. LINK has no admin and no signature paths, so its exposure equals Ethereum's.

## How it works

```mermaid
flowchart LR
    R[registry/coingecko-top100.yaml] --> B[pqcouncil batch]
    B -->|shallow clone, pinned commit| S[source tree]
    S --> I[Crypto Inventory agent<br/>deterministic scan]
    C[rules/primitives.yaml<br/>37 primitives] --> I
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
| Shor-broken crypto in consensus / wallet / node integrity | −45 / −15 / −5 |
| Post-quantum primitives present in production code | +10 |
| Declared mitigations (hash-hidden keys, key rotation, account abstraction, ...) | up to +20 |
| Migration plan: discussion / proposal / scheduled / activated | +3 / +8 / +15 / +25 |

Transport encryption is reported but **not scored**, so that a chain without P2P encryption cannot score better than one with classical encryption. Release signing is reported but not scored, because most projects sign releases outside their source tree. Plumbing layers (RPC, crypto helpers) are not scored either, to avoid double counting. The weights live in [`pqcouncil/scoring.py`](pqcouncil/scoring.py). The score compares migration progress; it is not a security rating.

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
pqcouncil batch registry/coingecko-top100.yaml --workdir .pqc-cache --out reports
pqcouncil batch registry/coingecko-top100.yaml --only SOL,XRP

# keep the registry current
pqcouncil registry-refresh registry/coingecko-top100.yaml
pqcouncil profiles
```

### Automation

| Workflow | When | What |
|---|---|---|
| `ci.yml` | every push and PR | tests on Python 3.10/3.12/3.13, plus a real Bitcoin Core scan through `batch` |
| `batch.yml` | weekly and on demand | full top-100 run; reports uploaded as an artifact |
| `registry.yml` | weekly and on demand | refreshes ranks from CoinGecko and opens a PR; new assets arrive as `kind: unknown` for human review |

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
  profiles/*.yaml          per-chain protocol knowledge (supports extends:)
  scoring.py               readiness score
  batch.py                 registry runner and leaderboard
  registry.py              CoinGecko refresh
  report/markdown.py       report renderer
registry/coingecko-top100.yaml   classified top-100 snapshot
reports/                         generated reports (index.md + chains/)
docs/top100-plan.md              coverage plan and milestones
tests/                           fixtures and tests
```

## Roadmap

Coverage milestones are listed in [`docs/top100-plan.md`](docs/top100-plan.md):

| Milestone | Scope | Status |
|---|---|---|
| M1 | Engine (inheritance, batch, score, registry refresh) + Solana, XRP, TRON, BSC, DOGE, LTC | ✅ |
| M2 | Ethereum consensus client (Lighthouse), Cardano (multi-repository), Issuer Contract agent with 8 token reviews | ✅ |
| M3 | Remaining L1s (Zcash, Monero, Stellar, NEAR, Avalanche, TON, Sui, Hedera, Polkadot SDK, Cosmos SDK, ICP, Kaspa, Algorand, Filecoin, Stacks), an L2 profile type, more issuer reviews (USDT, USDe, AAVE, ...) | next |
| M4 | Disclosure checklist for exchange tokens, RWAs and closed-source chains; static site | planned |

Agents beyond the inventory:

| Agent | Role |
|---|---|
| Protocol Analyst | Map findings to attack outcomes such as theft, forged blocks and deanonymisation |
| Migration Planner | Replacement per component, fork type, links to live BIPs/EIPs/CIPs |
| Adversary | Challenge the plan: signature sizes vs. throughput and fees, lattice-break fallback, coordination risk |
| On-chain exposure | Value held behind already-revealed public keys (P2PK, reused addresses, Taproot, EOAs, Solana accounts) |

## Limits

- The scan is pattern-based. It shows where a primitive is **referenced**, not that a code path is reachable in production.
- Issuer reviews read source from public repositories. Deployed bytecode can differ, and who currently holds each role is on-chain state that is not checked yet.
- Profiles encode human judgement about impact and migration. Treat them as a reviewed starting point, not an audit.
- Migration-plan statuses come from public announcements linked in each profile, and announcements can run ahead of code.
- Structured-lattice schemes (ML-KEM, ML-DSA, Falcon) are the leading replacements, but November 2026 research lowered long-term confidence in them. Hybrid or hash-based fallbacks are noted where relevant.
- **Not investment advice.** The project makes no claim about when a cryptographically relevant quantum computer will exist.

## License

[Apache-2.0](LICENSE). Built by [Filip Dimitrijević](https://github.com/Cofson).
