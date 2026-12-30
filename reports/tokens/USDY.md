# Issuer contract review: Ondo US Dollar Yield (USDY)

- **Source:** https://github.com/ondoprotocol/usdy at `3912ca0698c2992e4db997d0855e62588c44e2c0`
- **Files reviewed:** 13 (include: contracts/usdy/**, contracts/RWAHub*.sol)
- **Caveat:** source from a public repository; the deployed bytecode and the current role holders (on-chain state) are not verified here.

## Assessment

- Privileged roles exist (single owner / admin role, role-based access control, minting authority (master minter, minters, supply controller), asset-protection roles (pauser, blacklister, rescuer), proxy upgrade authority). Where a role is held by an EOA or a multisig of EOAs (secp256k1), a quantum attacker who knows the holder's public key could use it to mint, upgrade, pause or freeze, depending on the role. Roles held by governance contracts move the exposure to whoever controls governance. Who holds each role is on-chain state, not checked here.
- Value can move on an off-chain ECDSA signature (permit / authorization / delegation), and only EOA signatures are accepted. These paths stay quantum-exposed even for holders who move to a PQ smart account, unless the contract adds ERC-1271 support or the paths are disabled.
- The implementation is upgradeable: the issuer can add PQ verification or disable ECDSA paths without migrating balances, but the upgrade key itself must be protected first.
- Freeze plus wipe/reissue (or mint) powers give the issuer an emergency path: freeze addresses whose keys are compromised and reissue balances to new owners.

## Features found

| Category | Feature | Locations |
|---|---|---|
| admin | Role-based access control | `contracts/RWAHub.sol`: 26, 29, 112 |
| admin | Role-based access control | `contracts/usdy/USDYFactory.sol`: 52, 102, 103, 107 |
| admin | Role-based access control | `contracts/usdy/allowlist/AllowlistFactory.sol`: 39 |
| admin | Role-based access control | `contracts/usdy/allowlist/AllowlistUpgradeable.sol`: 21, 30, 50 |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/usdy/USDYFactory.sol`: 50, 105 |
| admin | Single owner / admin role | `contracts/usdy/USDYFactory.sol`: 109 |
| admin | Single owner / admin role | `contracts/usdy/allowlist/AllowlistFactory.sol`: 79 |
| admin | Single owner / admin role | `contracts/usdy/blocklist/Blocklist.sol`: 17, 25, 43, 55 |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/RWAHub.sol`: 93, 114 |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/RWAHubOffChainRedemptions.sol`: 36, 46 |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/usdy/USDYFactory.sol`: 51, 103, 106 |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/usdy/USDYManager.sol`: 39, 51 |
| admin | Proxy upgrade authority | `contracts/usdy/USDYFactory.sol`: 19, 56, 87 |
| admin | Proxy upgrade authority | `contracts/usdy/allowlist/AllowlistFactory.sol`: 19, 43, 67 |
| signature | Raw ecrecover / ECDSA.recover | `contracts/usdy/allowlist/AllowlistUpgradeable.sol`: 222 |
| lever | Freeze / blacklist accounts | `contracts/usdy/USDY.sol`: 19, 25, 41, 46, 57, 59 |
| lever | Freeze / blacklist accounts | `contracts/usdy/USDYFactory.sol`: 45, 97 |
| lever | Freeze / blacklist accounts | `contracts/usdy/USDYManager.sol`: 20, 26, 44, 57, 106, 108 |
| lever | Freeze / blacklist accounts | `contracts/usdy/blocklist/Blocklist.sol`: 25, 35 |
| lever | Freeze / blacklist accounts | `contracts/usdy/blocklist/BlocklistClient.sol`: 26, 28, 46, 48, 49, 50, 59 |
| lever | Freeze / blacklist accounts | `contracts/usdy/blocklist/BlocklistClientUpgradeable.sol`: 28, 33, 66, 68, 69, 70, 79 |
| lever | Upgradeable implementation (logic can change) | `contracts/usdy/USDY.sol`: 35 |
| lever | Upgradeable implementation (logic can change) | `contracts/usdy/allowlist/AllowlistClientUpgradeable.sol`: 20, 29 |
| lever | Upgradeable implementation (logic can change) | `contracts/usdy/allowlist/AllowlistProxy.sol`: 18, 20, 25 |
| lever | Upgradeable implementation (logic can change) | `contracts/usdy/allowlist/AllowlistUpgradeable.sol`: 19, 29, 46 |
| lever | Upgradeable implementation (logic can change) | `contracts/usdy/blocklist/BlocklistClientUpgradeable.sol`: 20, 29 |

**Not found:** Ward-based auth (Maker rely/deny); EIP-2612 permit (approval by signature); EIP-3009 transfer/receive with authorization; Governance delegation or votes by signature; Issuer-specific signed transfers; ERC-1271 smart-contract signatures accepted; Pausable; Wipe frozen balances / issuer reissue

## Who holds the keys on Ethereum

Read from Ethereum at block 26,735,989 (2026-12-29), token `0x96F6eF951840721AdBF46Ac996b59E0235CB985C`.

| Role | Holder | What controls it |
|---|---|---|
| proxy admin (EIP-1967) | `0x3ed61633057da0bc58f84b2b9002845e56f94c19` | contract; its owner is Safe multisig, 4 of 7 (7 owners are single keys) |
| DEFAULT_ADMIN_ROLE | `0x1a694a09494e214a3be3652e4b343b7b81a73ad7` | Safe multisig, 4 of 7 (7 owners are single keys) |
| MINTER_ROLE (1/4) | `0x25a103a1d6aec5967c1a4fe2039cdc514886b97e` | contract |
| MINTER_ROLE (2/4) | `0xa6275720b3fb1efe3e6ef2b5bf2293148852307d` | contract; its owner is Safe multisig, 4 of 7 (7 owners are single keys) |
| MINTER_ROLE (3/4) | `0x1a694a09494e214a3be3652e4b343b7b81a73ad7` | Safe multisig, 4 of 7 (7 owners are single keys) |
| MINTER_ROLE (4/4) | `0xa42613c243b67bf6194ac327795b926b4b491f15` | contract |
| PAUSER_ROLE (1/2) | `0x1a694a09494e214a3be3652e4b343b7b81a73ad7` | Safe multisig, 4 of 7 (7 owners are single keys) |
| PAUSER_ROLE (2/2) | `0x2e55b738f5969eea10fb67e326bee5e2fa15a2cc` | Safe multisig, 1 of 9 (9 owners are single keys) |
| LIST_CONFIGURER_ROLE | `0x1a694a09494e214a3be3652e4b343b7b81a73ad7` | Safe multisig, 4 of 7 (7 owners are single keys) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Upgrade the contract | proxy admin (EIP-1967) | contract; its owner needs 4 keys | – | – |
| Mint new tokens | MINTER_ROLE (1/4), MINTER_ROLE (2/4), MINTER_ROLE (3/4), MINTER_ROLE (4/4) | 4 keys | none | secp256k1 ECDSA |
| Pause all transfers | PAUSER_ROLE (1/2), PAUSER_ROLE (2/2) | 1 key | none | secp256k1 ECDSA |
| Full control (owner or admin; can usually reassign the other roles) | DEFAULT_ADMIN_ROLE | 4 keys | none | secp256k1 ECDSA |
| Other roles | LIST_CONFIGURER_ROLE | 4 keys | none | secp256k1 ECDSA |

Every path that could be followed ends in secp256k1 ECDSA keys, which a large quantum computer can break; 4 role holders are contracts whose own signers are not enumerated here.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.

