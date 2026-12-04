# Issuer contract review: GHO (GHO)

- **Source:** https://github.com/aave/gho-core at `c6335a0bb9cba099960c5378b1ff0db190b8da8f`
- **Files reviewed:** 4 (include: src/contracts/gho/*.sol)
- **Caveat:** source from a public repository; the deployed bytecode and the current role holders (on-chain state) are not verified here.

## Assessment

- Privileged roles exist (role-based access control). Where a role is held by an EOA or a multisig of EOAs (secp256k1), a quantum attacker who knows the holder's public key could use it to mint, upgrade, pause or freeze, depending on the role. Roles held by governance contracts move the exposure to whoever controls governance. Who holds each role is on-chain state, not checked here.
- Value can move on an off-chain ECDSA signature (permit / authorization / delegation), and only EOA signatures are accepted. These paths stay quantum-exposed even for holders who move to a PQ smart account, unless the contract adds ERC-1271 support or the paths are disabled.
- The implementation is upgradeable: the issuer can add PQ verification or disable ECDSA paths without migrating balances, but the upgrade key itself must be protected first.

## Features found

| Category | Feature | Locations |
|---|---|---|
| admin | Role-based access control | `src/contracts/gho/GhoToken.sol`: 5, 13, 30 |
| admin | Role-based access control | `src/contracts/gho/UpgradeableGhoToken.sol`: 5, 14, 40 |
| signature | Raw ecrecover / ECDSA.recover | `src/contracts/gho/ERC20.sol`: 129 |
| signature | Raw ecrecover / ECDSA.recover | `src/contracts/gho/UpgradeableERC20.sol`: 131 |
| signature | EIP-2612 permit (approval by signature) | `src/contracts/gho/ERC20.sol`: 37, 107, 125 |
| signature | EIP-2612 permit (approval by signature) | `src/contracts/gho/UpgradeableERC20.sol`: 39, 109, 127 |
| lever | Upgradeable implementation (logic can change) | `src/contracts/gho/UpgradeableGhoToken.sol`: 6, 14 |

**Not found:** Single owner / admin role; Ward-based auth (Maker rely/deny); Minting authority (master minter, minters, supply controller); Asset-protection roles (pauser, blacklister, rescuer); Proxy upgrade authority; EIP-3009 transfer/receive with authorization; Governance delegation or votes by signature; Issuer-specific signed transfers; ERC-1271 smart-contract signatures accepted; Pausable; Freeze / blacklist accounts; Wipe frozen balances / issuer reissue

## Who holds the keys (on-chain)

Read from Ethereum at block 26,558,280 (2026-12-04), token `0x40D16FC0246aD3160Ccc09B8D0D3A2cD28aE6C2f`.

Note: role registry not listed: members are listed from event logs, and no log source (ETHERSCAN_API_KEY) was set for this snapshot.

No role getter or proxy-admin slot returned an address (roles may be held through a role registry this reader does not enumerate).

