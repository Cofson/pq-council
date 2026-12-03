# Issuer contract review: Ethena (ENA)

- **Source:** https://github.com/ethena-labs/bbp-public-assets at `f3e56d5f06bfef82367d5d5b561398e91d5bebc1`
- **Files reviewed:** 1 (include: contracts/contracts/ENA.sol)
- **Caveat:** source from a public repository; the deployed bytecode and the current role holders (on-chain state) are not verified here.

## Assessment

- Privileged roles exist (single owner / admin role). Where a role is held by an EOA or a multisig of EOAs (secp256k1), a quantum attacker who knows the holder's public key could use it to mint, upgrade, pause or freeze, depending on the role. Roles held by governance contracts move the exposure to whoever controls governance. Who holds each role is on-chain state, not checked here.
- Value can move on an off-chain ECDSA signature (permit / authorization / delegation), and only EOA signatures are accepted. These paths stay quantum-exposed even for holders who move to a PQ smart account, unless the contract adds ERC-1271 support or the paths are disabled.

## Features found

| Category | Feature | Locations |
|---|---|---|
| admin | Single owner / admin role | `contracts/contracts/ENA.sol`: 7, 14, 42, 52 |
| signature | EIP-2612 permit (approval by signature) | `contracts/contracts/ENA.sol`: 6, 14, 24 |

**Not found:** Role-based access control; Ward-based auth (Maker rely/deny); Minting authority (master minter, minters, supply controller); Asset-protection roles (pauser, blacklister, rescuer); Proxy upgrade authority; EIP-3009 transfer/receive with authorization; Governance delegation or votes by signature; Issuer-specific signed transfers; Raw ecrecover / ECDSA.recover; ERC-1271 smart-contract signatures accepted; Upgradeable implementation (logic can change); Pausable; Freeze / blacklist accounts; Wipe frozen balances / issuer reissue
