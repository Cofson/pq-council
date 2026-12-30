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

## Who holds the keys on Ethereum

Read from Ethereum at block 26,735,989 (2026-12-29), token `0x8292Bb45bf1Ee4d140127049757C2E0fF06317eD`.

| Role | Holder | What controls it |
|---|---|---|
| DEFAULT_ADMIN_ROLE | `0x66fc2d9e4897cf3886a340a4cabc23cca2ac6a0e` | Ripple MultiSign (weighted), quorum 7 of total weight 26 across 11 signers (11 are single keys) |
| MINTER (1/2) | `0x2a71afb11f4633a2681eaa19a01c47990f67e938` | contract; its owner is contract; its owner is Ripple MultiSign (weighted), quorum 7 of total weight 26 across 11 signers (not classified this deep) |
| MINTER (2/2) | `0x97e9d0b0bcbe86e1e230b0ffd3a5f1f9b8428591` | Ripple MultiSign (weighted), quorum 2 of total weight 31 across 31 signers (31 are single keys) |
| UPGRADER | `0x863c8754c298d3efec3863f2a46f1c71a355ce6c` | Ripple MultiSign (weighted), quorum 7 of total weight 26 across 11 signers (11 are single keys) |
| PAUSER | `0x83f7f1c6a1547afe2841943f428cf6ff28541fa9` | Ripple MultiSign (weighted), quorum 2 of total weight 22 across 22 signers (22 are single keys) |
| CLAWBACKER | `0x83f7f1c6a1547afe2841943f428cf6ff28541fa9` | Ripple MultiSign (weighted), quorum 2 of total weight 22 across 22 signers (22 are single keys) |
| BURNER (1/14) | `0x1073d55dfb892ed86151015402db8b1cdb6ede78` | Ripple MultiSign (weighted), quorum 2 of total weight 31 across 31 signers (31 are single keys) |
| BURNER (2/14) | `0x2a71afb11f4633a2681eaa19a01c47990f67e938` | contract; its owner is contract; its owner is Ripple MultiSign (weighted), quorum 7 of total weight 26 across 11 signers (not classified this deep) |
| BURNER (3/14) | `0x7272b2a0d2e9ae6f381677887760e953bc9f2cec` | Ripple MultiSign (weighted), quorum 2 of total weight 31 across 31 signers (31 are single keys) |
| BURNER (4/14) | `0x7463f8deb5767df59dbec2a20c9fa5bb92f9cc86` | Ripple MultiSign (weighted), quorum 2 of total weight 31 across 31 signers (31 are single keys) |
| BURNER (5/14) | `0x860a80bd349dc4e46dc7345600eb627552ff898e` | Ripple MultiSign (weighted), quorum 2 of total weight 31 across 31 signers (31 are single keys) |
| BURNER (6/14) | `0x9b8a83e875023c3fefd8354044e011d8bc847a34` | Ripple MultiSign (weighted), quorum 2 of total weight 14 across 14 signers (14 are single keys) |
| BURNER (7/14) | `0xa2eea193444b16fe2d18cfe977aceeea6dd9c367` | Ripple MultiSign (weighted), quorum 2 of total weight 31 across 31 signers (31 are single keys) |
| BURNER (8/14) | `0xb723d5ef303711d774fed6435ed6f5e82ed155ea` | Ripple MultiSign (weighted), quorum 2 of total weight 31 across 31 signers (31 are single keys) |
| BURNER (9/14) | `0xc2a26188e4d7521960c2ddd31947afa9b2fdd8ac` | Ripple MultiSign (weighted), quorum 2 of total weight 31 across 31 signers (31 are single keys) |
| BURNER (10/14) | `0xd4707b518a03d3a05dd2a33df5d1fb33690385d1` | Ripple MultiSign (weighted), quorum 2 of total weight 31 across 31 signers (31 are single keys) |
| BURNER (11/14) | `0xd48ede10152fcad67621fc5a6ae30b5b79fedd68` | Ripple MultiSign (weighted), quorum 2 of total weight 31 across 31 signers (31 are single keys) |
| BURNER (12/14) | `0xd65556e97fea8e392be86a79b1c885d3737202fc` | Ripple MultiSign (weighted), quorum 2 of total weight 31 across 31 signers (31 are single keys) |
| BURNER (13/14) | `0xf8a1c5c010c4028123fcbe75391f588b74e69b83` | Ripple MultiSign (weighted), quorum 2 of total weight 31 across 31 signers (31 are single keys) |
| BURNER (14/14) | `0xfbca8b5f5794456b59ad4177e5b212d0db600bb6` | Ripple MultiSign (weighted), quorum 2 of total weight 31 across 31 signers (31 are single keys) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Upgrade the contract | UPGRADER | 3 keys | none | secp256k1 ECDSA |
| Mint new tokens | MINTER (1/2), MINTER (2/2) | 2 keys | none | secp256k1 ECDSA |
| Freeze, block or seize balances | CLAWBACKER | 2 keys | none | secp256k1 ECDSA |
| Pause all transfers | PAUSER | 2 keys | none | secp256k1 ECDSA |
| Full control (owner or admin; can usually reassign the other roles) | DEFAULT_ADMIN_ROLE | 3 keys | none | secp256k1 ECDSA |
| Other roles | BURNER (1/14), BURNER (2/14), BURNER (3/14), BURNER (4/14), BURNER (5/14), BURNER (6/14), BURNER (7/14), BURNER (8/14), BURNER (9/14), BURNER (10/14), BURNER (11/14), BURNER (12/14), BURNER (13/14), BURNER (14/14) | 2 keys | none | secp256k1 ECDSA |

Every path that could be followed ends in secp256k1 ECDSA keys, which a large quantum computer can break; 2 role holders are contracts whose own signers are not enumerated here.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.

