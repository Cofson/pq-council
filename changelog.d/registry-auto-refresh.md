### Changed
- **Fresh data, kept fresh.** The CoinGecko top 100 is refreshed to 2 January 2027 (the site showed the 21 December snapshot because the 28 December refresh branch was never merged). The `registry` workflow now runs daily instead of weekly: a ranks-only refresh is tested, committed to `main` and published automatically, so the data date in the footer and on the Blockchain page stays current. A refresh in which an asset entered or left still goes to a branch for human review. `scripts/registry_change_kind.py` decides which case applies, with tests.

### Added
- MAGMA (Magma Finance, a DEX coin on Sui) and STRK (Starknet, an ERC-20 on Ethereum bridged to Starknet) entered the top 100 and are classified as tokens. BTW and ZRO left.
