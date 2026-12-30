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

## Who holds the keys on Ethereum

Read from Ethereum at block 26,735,989 (2026-12-29), token `0x40D16FC0246aD3160Ccc09B8D0D3A2cD28aE6C2f`.

| Role | Holder | What controls it |
|---|---|---|
| DEFAULT_ADMIN_ROLE | `0x5300a1a15135ea4dc7ad5a167152c01efc9b192a` | contract; its owner is contract; its owner is contract |
| FACILITATOR_MANAGER_ROLE | `0x5300a1a15135ea4dc7ad5a167152c01efc9b192a` | contract; its owner is contract; its owner is contract |
| BUCKET_MANAGER_ROLE (1/2) | `0x46aa1063e5265b43663e81329333b47c517a5409` | contract; its owner is contract; its owner is contract |
| BUCKET_MANAGER_ROLE (2/2) | `0x5300a1a15135ea4dc7ad5a167152c01efc9b192a` | contract; its owner is contract; its owner is contract |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Full control (owner or admin; can usually reassign the other roles) | DEFAULT_ADMIN_ROLE | contract, not followed | – | – |
| Other roles | FACILITATOR_MANAGER_ROLE, BUCKET_MANAGER_ROLE (1/2), BUCKET_MANAGER_ROLE (2/2) | contract, not followed | – | – |

No path could be followed to a key: every role holder is a contract whose own signers or voters are not enumerated here.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.

