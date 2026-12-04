# Issuer contract review: Tether (USDT)

- **Source:** https://etherscan.io/address/0xdac17f958d2ee523a2206206994597c13d831ec7#code at `0xdAC17F958D2ee523a2206206994597C13D831ec7 (retrieved 2026-12-04)`
- **Files reviewed:** 1
- **Caveat:** source verified on a block explorer for ethereum 0xdAC17F958D2ee523a2206206994597C13D831ec7 and copied into `explorer-sources/` (see its `source.yaml`); the current role holders (on-chain state) are not verified here.

## Assessment

- Privileged roles exist (single owner / admin role). Where a role is held by an EOA or a multisig of EOAs (secp256k1), a quantum attacker who knows the holder's public key could use it to mint, upgrade, pause or freeze, depending on the role. Roles held by governance contracts move the exposure to whoever controls governance. Who holds each role is on-chain state, not checked here.
- The implementation is upgradeable: the issuer can add PQ verification or disable ECDSA paths without migrating balances, but the upgrade key itself must be protected first.
- Freeze plus wipe/reissue (or mint) powers give the issuer an emergency path: freeze addresses whose keys are compromised and reissue balances to new owners.

## Features found

| Category | Feature | Locations |
|---|---|---|
| admin | Single owner / admin role | `TetherToken.sol`: 41, 48, 55, 64, 100, 224, 250, 258 … |
| lever | Freeze / blacklist accounts | `TetherToken.sol`: 264, 267, 268, 275, 277, 278, 282, 283 … |
| lever | Pausable | `TetherToken.sol`: 224, 234, 250, 311, 336, 346 |
| lever | Upgradeable implementation (logic can change) | `TetherToken.sol`: 316, 339, 349, 358, 367, 376, 383, 385 … |
| lever | Wipe frozen balances / issuer reissue | `TetherToken.sol`: 287 |

**Not found:** Role-based access control; Ward-based auth (Maker rely/deny); Minting authority (master minter, minters, supply controller); Asset-protection roles (pauser, blacklister, rescuer); Proxy upgrade authority; EIP-2612 permit (approval by signature); EIP-3009 transfer/receive with authorization; Governance delegation or votes by signature; Issuer-specific signed transfers; Raw ecrecover / ECDSA.recover; ERC-1271 smart-contract signatures accepted

## Who holds the keys (on-chain)

Read from Ethereum at block 26,558,280 (2026-12-04), token `0xdAC17F958D2ee523a2206206994597C13D831ec7`.

| Role | Holder | What controls it |
|---|---|---|
| owner | `0xc6cde7c39eb2f0f0095f41570af89efc2c1ea828` | multisig wallet, 3 of 6 (6 owners are single keys) |

A single key (EOA) or a multisig of single keys is secp256k1: once its public key is on-chain, a quantum attacker could act in that role. An EOA may be held in an HSM or by MPC custody, but on-chain it is still one secp256k1 key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it.

