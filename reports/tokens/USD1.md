# Issuer contract review: USD1 (USD1)

- **Source:** https://etherscan.io/address/0x694Aa534bdef8eD63244eB902E7914e527891F08#code at `0x694Aa534bdef8eD63244eB902E7914e527891F08 (retrieved 2026-12-04)`
- **Files reviewed:** 3 (include: contracts/**)
- **Caveat:** source verified on a block explorer for ethereum 0x694Aa534bdef8eD63244eB902E7914e527891F08 and copied into `explorer-sources/` (see its `source.yaml`); the current role holders (on-chain state) are not verified here.

## Assessment

- Privileged roles exist (single owner / admin role). Where a role is held by an EOA or a multisig of EOAs (secp256k1), a quantum attacker who knows the holder's public key could use it to mint, upgrade, pause or freeze, depending on the role. Roles held by governance contracts move the exposure to whoever controls governance. Who holds each role is on-chain state, not checked here.
- Value can move on an off-chain ECDSA signature (permit / authorization / delegation), and only EOA signatures are accepted. These paths stay quantum-exposed even for holders who move to a PQ smart account, unless the contract adds ERC-1271 support or the paths are disabled.
- The implementation is upgradeable: the issuer can add PQ verification or disable ECDSA paths without migrating balances, but the upgrade key itself must be protected first.
- Freeze plus wipe/reissue (or mint) powers give the issuer an emergency path: freeze addresses whose keys are compromised and reissue balances to new owners.

## Features found

| Category | Feature | Locations |
|---|---|---|
| admin | Single owner / admin role | `contracts/Stablecoin.sol`: 6, 9, 42, 54, 64, 73, 82, 90 … |
| admin | Single owner / admin role | `contracts/StablecoinV2.sol`: 244, 266, 289 |
| signature | Raw ecrecover / ECDSA.recover | `contracts/StablecoinV2.sol`: 439 |
| signature | EIP-3009 transfer/receive with authorization | `contracts/StablecoinV2.sol`: 62, 63, 64, 65, 66, 67, 119, 147 … |
| signature | EIP-3009 transfer/receive with authorization | `contracts/interfaces/IERC3009.sol`: 21, 47, 67 |
| signature | EIP-2612 permit (approval by signature) | `contracts/Stablecoin.sol`: 5, 9 |
| lever | Freeze / blacklist accounts | `contracts/Stablecoin.sol`: 11, 23, 64, 65, 74 |
| lever | Freeze / blacklist accounts | `contracts/StablecoinV2.sol`: 68, 245, 290 |
| lever | Pausable | `contracts/Stablecoin.sol`: 82, 111, 125 |
| lever | Pausable | `contracts/StablecoinV2.sol`: 378 |
| lever | Upgradeable implementation (logic can change) | `contracts/StablecoinV2.sol`: 85, 110 |
| lever | Wipe frozen balances / issuer reissue | `contracts/StablecoinV2.sol`: 244, 289 |

**Not found:** Role-based access control; Ward-based auth (Maker rely/deny); Minting authority (master minter, minters, supply controller); Asset-protection roles (pauser, blacklister, rescuer); Proxy upgrade authority; Governance delegation or votes by signature; Issuer-specific signed transfers; ERC-1271 smart-contract signatures accepted

## Who holds the keys on Ethereum

Read from Ethereum at block 26,735,989 (2026-12-29), token `0x8d0D000Ee44948FC98c9B98A4FA4921476f08B0d`.

| Role | Holder | What controls it |
|---|---|---|
| owner | `0xee9b1a09aedaced9dcda74964ea447feb93861c2` | contract; its owner is Safe multisig, 3 of 6 (6 owners are single keys) |
| proxy admin (EIP-1967) | `0xa032fe6c496732bdfc0d235066f55f171fa4aece` | contract; its owner is Safe multisig, 3 of 5 (5 owners are single keys) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Upgrade the contract | proxy admin (EIP-1967) | contract; its owner needs 3 keys | – | – |
| Full control (owner or admin; can usually reassign the other roles) | owner | contract; its owner needs 3 keys | – | – |

No path could be followed to a key: every role holder is a contract whose own signers or voters are not enumerated here.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.


## Who holds the keys on BNB Chain

Read from BNB Chain at block 142,177,351 (2026-12-29), token `0x8d0D000Ee44948FC98c9B98A4FA4921476f08B0d`.

| Role | Holder | What controls it |
|---|---|---|
| owner | `0xee9b1a09aedaced9dcda74964ea447feb93861c2` | contract; its owner is Safe multisig, 3 of 6 (6 owners are single keys) |
| proxy admin (EIP-1967) | `0xa032fe6c496732bdfc0d235066f55f171fa4aece` | contract; its owner is Safe multisig, 3 of 5 (5 owners are single keys) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Upgrade the contract | proxy admin (EIP-1967) | contract; its owner needs 3 keys | – | – |
| Full control (owner or admin; can usually reassign the other roles) | owner | contract; its owner needs 3 keys | – | – |

No path could be followed to a key: every role holder is a contract whose own signers or voters are not enumerated here.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.


## Who holds the keys on Solana

Read from Solana at slot 487,398,114 (2026-12-29), mint `USD1ttGY1N17NEEHLmELoaybftRBUSErhqYiQzvEmuB`.

| Role | Holder | What controls it |
|---|---|---|
| mint authority | `BQh68x9D7TDqgJUXiJX1BsD1eR7kkV978owqwBEftpwK` | single key (Ed25519; on Solana the address is the public key) |
| freeze authority | `84ssq8Ud2WRzxVCuEmPa9xLPBUt4odmB8wuE8svZkh71` | single key (Ed25519; on Solana the address is the public key) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Mint new tokens | mint authority | 1 key | none | Ed25519 |
| Freeze, block or seize balances | freeze authority | 1 key | none | Ed25519 |

Every path ends in Ed25519 keys, which a large quantum computer can break. None is post-quantum.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.

