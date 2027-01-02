### Added
- **Comparison audit (plan 2027, P2).** `trackers.html` (Learn → Tracker audit), `/api/comparison.json` and `trackers.md` compare the 20 largest chains with their own plan against the CoinMarketCap Quantum Readiness Tracker and DefiLlama Quantum Readiness, read on 2 January 2027. Each tracker's entry is quoted as shown that day; ours is the evidence level; each chain gets a verdict with a note and sources:
  - 8 agree;
  - 5 "we updated": the trackers were ahead, and we checked the source;
  - 4 "we are stricter": press or developer-network claims only;
  - 3 "to check": no primary source found yet.

  AltLayer's PQ Tracker is listed as not read: the connection was reset and the maintainer's antivirus flagged the domain.
- **Full-stack view per chain (plan 2027, P6).** "The full stack" on every chain page joins what the site already has:
  - classical and post-quantum code by layer (user keys, consensus, node network, one line per layer across clients);
  - the plan's evidence level;
  - bridges with contracts on the chain;
  - post-quantum libraries in the scanned code;
  - tokens issued on the chain;
  - the other trackers' entries;
  - wallets.

### Changed
- **Sui, Stellar, Zcash and Canton: migration plan proposal → activated** (+17 each), after the P2 audit. Sources are in `comparison.yaml` and the profile comments:
  - Sui: ML-DSA-65 on mainnet since 9 December 2026 (63 → 80);
  - Stellar: Protocol 30 / CAP-87 for contract accounts since November 2026 (63 → 80);
  - Zcash: NU8 with Bonsai since 17 December 2026 (48 → 65);
  - Canton: ML-DSA-65 on MainNet since 19 December 2026 (58 → 75).

  `data/score-lock.json` is updated (reviewed 2027-01-02) with a note per entry, and profile briefings and the README leaderboard follow.
- Evidence levels:
  - Zcash, Canton, Stellar and Sui move to mainnet opt-in, and Cardano to specified (CIP-0206, status Proposed).
  - XRP and Avalanche stay at announced, with updated notes.
  - The 20 audited chains carry their own `reviewed: 2027-01-02`.
