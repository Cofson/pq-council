### Added
- **Evidence levels (plan 2027, P1).** Every chain in the top 100 with its own plan (38) carries a reviewed evidence level: announced, specified, in code, testnet, mainnet opt-in or default. Each level lists the artifacts behind it (BIP/EIP/SIMD/BEP/NEP/CHIP, commit, pull request, release, contract, documentation). Tokens follow their host chain with the weakest evidence. Assets without a reviewed entry get a level derived from their stage, marked as derived.
- The evidence block ("How strong is the proof?") on every chain, token and documented-chain page, an Evidence levels section on the Method page, `evidence` in `data.json` and `/api/assets.json`, an evidence section in the asset markdown twins, and the level in the MCP server's `get_asset` and `list_assets`.
- Rules in `tests/test_evidence.py`: press reports alone support announced at most; specified and above need a specification, code, an on-chain record or project documentation; in code and above need code or an on-chain record, except for closed-source chains. Every chain with its own plan must have an entry.

### Notes
- Levels never change a score; the score lock is untouched.
