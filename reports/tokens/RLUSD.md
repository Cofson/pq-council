# Issuer contract review: Ripple USD (RLUSD)

- **Source:** https://github.com/ripple/RLUSD-Implementation at `3632128f690aa8aaf1d23628adb54f4be60303f1`
- **Files reviewed:** 5 (include: contracts/**)
- **Caveat:** source from a public repository; the deployed bytecode and the current role holders (on-chain state) are not verified here.

## Assessment

- Privileged roles exist (role-based access control, minting authority (master minter, minters, supply controller), asset-protection roles (pauser, blacklister, rescuer), proxy upgrade authority). Where a role is held by an EOA or a multisig of EOAs (secp256k1), a quantum attacker who knows the holder's public key could use it to mint, upgrade, pause or freeze, depending on the role. Roles held by governance contracts move the exposure to whoever controls governance. Who holds each role is on-chain state, not checked here.
- Value can move on an off-chain ECDSA signature (permit / authorization / delegation), and only EOA signatures are accepted. These paths stay quantum-exposed even for holders who move to a PQ smart account, unless the contract adds ERC-1271 support or the paths are disabled.
- The implementation is upgradeable: the issuer can add PQ verification or disable ECDSA paths without migrating balances, but the upgrade key itself must be protected first.
- Freeze plus wipe/reissue (or mint) powers give the issuer an emergency path: freeze addresses whose keys are compromised and reissue balances to new owners.

## Features found

| Category | Feature | Locations |
|---|---|---|
| admin | Role-based access control | `contracts/StablecoinUpgradeable.sol`: 7, 19, 59 |
| admin | Role-based access control | `contracts/StablecoinUpgradeableV2.sol`: 68 |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/StablecoinUpgradeable.sol`: 23, 60, 78 |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/StablecoinUpgradeableV2.sol`: 60 |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/StablecoinUpgradeable.sol`: 27, 64, 113, 123, 135, 153 |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/StablecoinUpgradeableV2.sol`: 72, 94 |
| admin | Proxy upgrade authority | `contracts/StablecoinUpgradeable.sol`: 6, 19, 161 |
| signature | Raw ecrecover / ECDSA.recover | `contracts/MultiSign.sol`: 204 |
| signature | EIP-2612 permit (approval by signature) | `contracts/StablecoinUpgradeableV2.sol`: 6, 17, 131, 139 |
| lever | Freeze / blacklist accounts | `contracts/AccountPausableUpgradeable.sol`: 16, 18, 23, 25, 27, 76, 87, 96 … |
| lever | Freeze / blacklist accounts | `contracts/StablecoinUpgradeable.sol`: 9, 20, 135 |
| lever | Freeze / blacklist accounts | `contracts/StablecoinUpgradeableV2.sol`: 92 |
| lever | Pausable | `contracts/StablecoinUpgradeable.sol`: 113, 190 |
| lever | Pausable | `contracts/StablecoinUpgradeableV2.sol`: 143 |
| lever | Upgradeable implementation (logic can change) | `contracts/AccountPausableUpgradeable.sol`: 4, 16 |
| lever | Upgradeable implementation (logic can change) | `contracts/StablecoinProxy.sol`: 4, 11, 13 |
| lever | Upgradeable implementation (logic can change) | `contracts/StablecoinUpgradeable.sol`: 5, 6, 19, 35 |
| lever | Upgradeable implementation (logic can change) | `contracts/StablecoinUpgradeableV2.sol`: 4, 21, 26, 37, 57 |
| lever | Wipe frozen balances / issuer reissue | `contracts/StablecoinUpgradeable.sol`: 53, 65, 103 |
| lever | Wipe frozen balances / issuer reissue | `contracts/StablecoinUpgradeableV2.sol`: 56, 59, 64, 73 |

**Not found:** Single owner / admin role; Ward-based auth (Maker rely/deny); EIP-3009 transfer/receive with authorization; Governance delegation or votes by signature; Issuer-specific signed transfers; ERC-1271 smart-contract signatures accepted

## Who holds the keys (on-chain)

Read from Ethereum at block 26,558,280 (2026-12-04), token `0x8292Bb45bf1Ee4d140127049757C2E0fF06317eD`.

Note: role registry not listed: members are listed from event logs, and no log source (ETHERSCAN_API_KEY) was set for this snapshot.

No role getter or proxy-admin slot returned an address (roles may be held through a role registry this reader does not enumerate).

