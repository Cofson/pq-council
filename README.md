# PQ Council

**Know exactly which parts of a blockchain protocol break when its public-key cryptography does, and what it takes to migrate.**

In December 2026 the NSA told operators of national security systems to accelerate their move to post-quantum cryptography, and Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI and Oracle publicly backed that guidance. For blockchains, migrating means more than a library swap. Spending authority, validator duties, P2P encryption, stealth addresses and ZK proofs can all rest on elliptic curves or pairings, and every chain has to plan its migration differently.

PQ Council is an open-source, multi-agent toolkit that turns a protocol's source code into a post-quantum migration plan. It works per project and per layer, and it covers the steps users can take today.

> Status: **v0.1, early.** The Crypto Inventory agent works end to end and ships with Bitcoin Core and go-ethereum profiles. Other agents are on the roadmap below.

## What it does today

`pqcouncil inventory` walks a source tree and records every use of a known cryptographic primitive:

- **Quantum status** for each primitive: Shor-broken, Grover-weakened, quantum-safe, already post-quantum, or needs review.
- **Protocol layer**: consensus, wallet, P2P transport, node integrity, vendored library, test, and so on.
- **Protocol component** and its impact, migration path and user actions, taken from a project profile.
- **Confidence**: code hits and comment-only mentions are counted separately.
- **Optional LLM pass** (`--llm`): Claude classifies what each vulnerable call site is *for*, such as spending authority, transport encryption or privacy.

The scan itself is deterministic, so the same commit always gives the same inventory. That keeps the output diffable and safe to use as a CI gate.

### Example: Bitcoin Core

See [`examples/bitcoin-core.md`](examples/bitcoin-core.md), generated from `bitcoin/bitcoin` at a December 2026 commit. Highlights:

- Shor-broken crypto (ECDSA, Schnorr, MuSig2, BIP32, ECDH/ElligatorSwift, silent payments) appears in about 70 production files, and every spend path depends on it.
- The BIP324 P2P encryption is exposed to *harvest-now-decrypt-later*, which is a privacy risk rather than a risk to funds.
- MuHash UTXO-set commitments rest on discrete log. Breaking them could forge snapshots but could not steal coins.
- Wallet encryption (AES-256) and all of the hashing (SHA-256, SipHash, ChaCha20-Poly1305) are fine.

### Example: go-ethereum

See [`examples/go-ethereum.md`](examples/go-ethereum.md). Ethereum has more quantum-exposed layers than Bitcoin:

- **Transactions:** every EOA that has sent a transaction has its secp256k1 key on-chain. EIP-7702 authorizations are also secp256k1.
- **EVM precompiles:** ecrecover, BN254 pairings (Groth16 verifiers in rollups and bridges), BLS12-381, KZG point evaluation and P256VERIFY. Applications inherit these weaknesses even after Ethereum's own keys migrate.
- **Blobs:** EIP-4844 KZG commitments rely on pairings and a trusted setup.
- **Beacon light client:** sync committees sign with BLS. Validators themselves live in the consensus clients, which are not scanned yet.
- **devp2p:** node identity and the RLPx/discv5 handshakes use secp256k1 ECDH and ECIES.
- Keystore v3 uses AES-128-CTR. Grover weakens it to about 64 bits, which is not a Shor-style break.

## Quick start

```bash
pip install -e .                       # Python 3.10+
git clone --depth 1 https://github.com/bitcoin/bitcoin /tmp/bitcoin

pqcouncil inventory /tmp/bitcoin --markdown report.md --json inventory.json
pqcouncil inventory /tmp/bitcoin --skip-vendored            # ignore src/secp256k1
ANTHROPIC_API_KEY=... pqcouncil inventory /tmp/bitcoin --llm  # add call-site purposes
pqcouncil profiles                                           # list built-in profiles
```

In CI, `--fail-on-shor` exits with status 1 when production code still uses Shor-broken primitives.

## How it is organised

```
pqcouncil/
  rules/primitives.yaml    # catalogue: primitive -> patterns, status, PQ replacement
  rules/layers.yaml        # generic path -> layer heuristics
  profiles/<project>.yaml  # protocol knowledge: components, impact, migration, user actions
  agents/inventory.py      # Crypto Inventory agent (deterministic)
  agents/classifier.py     # optional LLM call-site classifier
  report/markdown.py       # report renderer
```

To support a new chain, add a profile and, where needed, new primitive patterns. No Python changes are required. Contributions of profiles are the most valuable kind.

## Roadmap

| Agent | Role | Status |
|---|---|---|
| Crypto Inventory | Where is quantum-vulnerable crypto used, and in which layer? | ✅ v0.1 |
| Protocol Analyst | Map findings to attack outcomes (theft, forged blocks, deanonymisation) | planned |
| Migration Planner | Replacement per component (ML-DSA, SLH-DSA, FN-DSA, ML-KEM, hybrids), fork type, links to live proposals (BIPs/EIPs/CIPs) | planned |
| Adversary | Challenge the plan: signature sizes vs. throughput and fees, lattice-break fallback, coordination risk | planned |
| User Action | Plain-language steps per wallet and output type | planned |
| On-chain exposure | Value held behind already-revealed public keys (P2PK, reused addresses, Taproot; EOAs; Solana accounts) | planned |

Built-in profiles: `bitcoin-core`, `go-ethereum`.

Planned profiles: a consensus client (Lighthouse or Prysm), Agave (Solana), cardano-node, rippled, TRON, Dogecoin, BSC, and stablecoin issuer contracts.

## Limits

- The scan is pattern-based. It shows where a primitive is *referenced*, not that the code path is reachable in production.
- Profiles encode human judgement about impact and migration. Treat them as a reviewed starting point, not an audit.
- This is not investment advice and makes no claim about when a cryptographically relevant quantum computer will exist.

## License

Apache-2.0
