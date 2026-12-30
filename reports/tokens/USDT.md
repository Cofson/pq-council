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

## Who holds the keys on Ethereum

Read from Ethereum at block 26,735,989 (2026-12-29), token `0xdAC17F958D2ee523a2206206994597C13D831ec7`.

| Role | Holder | What controls it |
|---|---|---|
| owner | `0xc6cde7c39eb2f0f0095f41570af89efc2c1ea828` | multisig wallet, 3 of 6 (6 owners are single keys) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Full control (owner or admin; can usually reassign the other roles) | owner | 3 keys | none | secp256k1 ECDSA |

Every path ends in secp256k1 ECDSA keys, which a large quantum computer can break. None is post-quantum.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.


## Who holds the keys on BNB Chain

Read from BNB Chain at block 142,177,351 (2026-12-29), token `0x55d398326f99059fF775485246999027B3197955`.

| Role | Holder | What controls it |
|---|---|---|
| owner | `0xf68a4b64162906eff0ff6ae34e2bb1cd42fef62d` | single key (EOA, key revealed on-chain) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Full control (owner or admin; can usually reassign the other roles) | owner | 1 key | none | secp256k1 ECDSA |

Every path ends in secp256k1 ECDSA keys, which a large quantum computer can break. None is post-quantum.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.


## Who holds the keys on Solana

Read from Solana at slot 487,398,114 (2026-12-29), mint `Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB`.

| Role | Holder | What controls it |
|---|---|---|
| mint authority | `Q6XprfkF8RQQKoQVG33xT88H7wi8Uk1B1CC7YAs69Gi` | single key (Ed25519; on Solana the address is the public key) |
| freeze authority | `Q6XprfkF8RQQKoQVG33xT88H7wi8Uk1B1CC7YAs69Gi` | single key (Ed25519; on Solana the address is the public key) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Mint new tokens | mint authority | 1 key | none | Ed25519 |
| Freeze, block or seize balances | freeze authority | 1 key | none | Ed25519 |

Every path ends in Ed25519 keys, which a large quantum computer can break. None is post-quantum.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.


## Who holds the keys on TRON

Read from TRON at block 89,290,954 (2026-12-29), token `TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t`.

| Role | Holder | What controls it |
|---|---|---|
| owner | `TBPxhVAsuzoFnKyXtc1o2UySEydPHgATto` | multisig wallet, 2 of 3 (3 owners are single keys) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Full control (owner or admin; can usually reassign the other roles) | owner | 2 keys | none | secp256k1 ECDSA |

Every path ends in secp256k1 ECDSA keys, which a large quantum computer can break. None is post-quantum.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.

