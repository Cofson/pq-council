# Issuer contract review: Ethena USDe (USDE)

- **Source:** https://github.com/ethena-labs/bbp-public-assets at `f3e56d5f06bfef82367d5d5b561398e91d5bebc1`
- **Files reviewed:** 3 (include: contracts/contracts/USDe.sol, contracts/contracts/EthenaMinting.sol, contracts/contracts/SingleAdminAccessControl.sol)
- **Caveat:** source from a public repository; the deployed bytecode and the current role holders (on-chain state) are not verified here.

## Assessment

- Privileged roles exist (single owner / admin role, role-based access control, minting authority (master minter, minters, supply controller)). Where a role is held by an EOA or a multisig of EOAs (secp256k1), a quantum attacker who knows the holder's public key could use it to mint, upgrade, pause or freeze, depending on the role. Roles held by governance contracts move the exposure to whoever controls governance. Who holds each role is on-chain state, not checked here.
- Value can move on an off-chain ECDSA signature (permit / authorization / delegation), and only EOA signatures are accepted. These paths stay quantum-exposed even for holders who move to a PQ smart account, unless the contract adds ERC-1271 support or the paths are disabled.

## Features found

| Category | Feature | Locations |
|---|---|---|
| admin | Role-based access control | `contracts/contracts/EthenaMinting.sol`: 135, 156, 268, 273, 321, 332, 358, 366 |
| admin | Role-based access control | `contracts/contracts/SingleAdminAccessControl.sol`: 4, 13, 18, 25, 33, 41, 50, 73 … |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/contracts/EthenaMinting.sol`: 40, 183, 214, 340 |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/contracts/USDe.sol`: 22 |
| admin | Single owner / admin role | `contracts/contracts/USDe.sol`: 7, 14, 22, 32 |
| signature | Raw ecrecover / ECDSA.recover | `contracts/contracts/EthenaMinting.sol`: 410 |
| signature | EIP-2612 permit (approval by signature) | `contracts/contracts/USDe.sol`: 6, 14, 17 |

**Not found:** Ward-based auth (Maker rely/deny); Asset-protection roles (pauser, blacklister, rescuer); Proxy upgrade authority; EIP-3009 transfer/receive with authorization; Governance delegation or votes by signature; Issuer-specific signed transfers; ERC-1271 smart-contract signatures accepted; Upgradeable implementation (logic can change); Pausable; Freeze / blacklist accounts; Wipe frozen balances / issuer reissue

## Who holds the keys on Ethereum

Read from Ethereum at block 26,735,989 (2026-12-29), token `0x4c9EDD5852cd905f086C759E8383e09bff1E68B3`.

| Role | Holder | What controls it |
|---|---|---|
| owner | `0xe8dc0fab349ea169283c48ccfd09d797e6db7c94` | timelock (delay 1 d); proposers: Safe multisig, 5 of 10 (10 owners are single keys); executors: single key (EOA, key revealed on-chain), Safe multisig, 5 of 10 (10 owners are single keys), Safe multisig, 3 of 6 (6 owners are single keys); cancellers: Safe multisig, 5 of 10 (10 owners are single keys) |
| minter | `0xe3490297a08d6fc8da46edb7b6142e4f461b62d3` | contract; its owner is timelock (delay 1 d); proposers: Safe multisig, 5 of 10 (10 owners are single keys); executors: single key (EOA, key revealed on-chain), Safe multisig, 5 of 10 (10 owners are single keys), Safe multisig, 3 of 6 (6 owners are single keys); cancellers: Safe multisig, 5 of 10 (10 owners are single keys) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Mint new tokens | minter | contract; its owner needs 5 keys and 1 d delay | – | – |
| Full control (owner or admin; can usually reassign the other roles) | owner | 5 keys | 1 d | secp256k1 ECDSA |

Every path that could be followed ends in secp256k1 ECDSA keys, which a large quantum computer can break; 1 role holder is a contract whose own signers are not enumerated here.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.

