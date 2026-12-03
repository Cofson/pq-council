# Issuer contract review: Aave (AAVE)

- **Source:** https://github.com/bgd-labs/aave-token-v3 at `994f1d39640c55ff0ddb59889f90ce78e854892c`
- **Files reviewed:** 5 (include: src/*.sol)
- **Caveat:** source from a public repository; the deployed bytecode and the current role holders (on-chain state) are not verified here.

## Assessment

- Value can move on an off-chain ECDSA signature (permit / authorization / delegation), and only EOA signatures are accepted. These paths stay quantum-exposed even for holders who move to a PQ smart account, unless the contract adds ERC-1271 support or the paths are disabled.
- No admin or upgrade path found: the contract is immutable, so its exposure is fixed and holders can only protect themselves at the account level.

## Features found

| Category | Feature | Locations |
|---|---|---|
| signature | Raw ecrecover / ECDSA.recover | `src/BaseAaveTokenV2.sol`: 66 |
| signature | Raw ecrecover / ECDSA.recover | `src/BaseDelegation.sol`: 168, 191 |
| signature | EIP-2612 permit (approval by signature) | `src/BaseAaveTokenV2.sol`: 27, 49, 63 |

**Not found:** Single owner / admin role; Role-based access control; Ward-based auth (Maker rely/deny); Minting authority (master minter, minters, supply controller); Asset-protection roles (pauser, blacklister, rescuer); Proxy upgrade authority; EIP-3009 transfer/receive with authorization; Governance delegation or votes by signature; Issuer-specific signed transfers; ERC-1271 smart-contract signatures accepted; Upgradeable implementation (logic can change); Pausable; Freeze / blacklist accounts; Wipe frozen balances / issuer reissue
