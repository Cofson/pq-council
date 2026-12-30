# Issuer contract review: USDC (USDC)

- **Source:** https://github.com/circlefin/stablecoin-evm at `fc85788bc7c23cefe3df1a757133048bfddadeaa`
- **Files reviewed:** 63 (include: contracts/**)
- **Caveat:** source from a public repository; the deployed bytecode and the current role holders (on-chain state) are not verified here.

## Assessment

- Privileged roles exist (single owner / admin role, minting authority (master minter, minters, supply controller), asset-protection roles (pauser, blacklister, rescuer), proxy upgrade authority). Where a role is held by an EOA or a multisig of EOAs (secp256k1), a quantum attacker who knows the holder's public key could use it to mint, upgrade, pause or freeze, depending on the role. Roles held by governance contracts move the exposure to whoever controls governance. Who holds each role is on-chain state, not checked here.
- Signature-based paths also accept ERC-1271 smart-contract signatures, so holders using PQ-verifying smart accounts can keep using them; EOA signatures remain exposed.
- The implementation is upgradeable: the issuer can add PQ verification or disable ECDSA paths without migrating balances, but the upgrade key itself must be protected first.
- Freeze plus wipe/reissue (or mint) powers give the issuer an emergency path: freeze addresses whose keys are compromised and reissue balances to new owners.

## Features found

| Category | Feature | Locations |
|---|---|---|
| admin | Minting authority (master minter, minters, supply controller) | `contracts/minting/MintController.sol`: 116, 211 |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/minting/MinterManagementInterface.sol`: 31 |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/v1/FiatTokenV1.sol`: 38, 80, 99, 109, 125, 152, 153, 329 … |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/v2/NativeFiatTokenV2_2.sol`: 176, 219 |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/v2/upgrader/V2Upgrader.sol`: 86, 108 |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/v2/upgrader/V2_1Upgrader.sol`: 88, 111 |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/v2/upgrader/V2_2Upgrader.sol`: 44, 108, 135, 200 |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/v2/upgrader/helpers/V2UpgraderHelper.sol`: 76, 77 |
| admin | Single owner / admin role | `contracts/minting/Controller.sol`: 21, 29, 72, 87 |
| admin | Single owner / admin role | `contracts/minting/MintController.sol`: 96 |
| admin | Single owner / admin role | `contracts/v1.1/Rescuable.sol`: 21, 25, 66 |
| admin | Single owner / admin role | `contracts/v1/Blacklistable.sol`: 21, 27, 89 |
| admin | Single owner / admin role | `contracts/v1/FiatTokenV1.sol`: 23, 31, 384 |
| admin | Single owner / admin role | `contracts/v1/Ownable.sol`: 37, 73, 74, 82, 85 |
| admin | Single owner / admin role | `contracts/v1/Pausable.sol`: 28, 43, 87 |
| admin | Single owner / admin role | `contracts/v2/celo/FiatTokenCeloV2_2.sol`: 67 |
| admin | Single owner / admin role | `contracts/v2/upgrader/AbstractV2Upgrader.sol`: 23, 31, 49, 91, 105 |
| admin | Single owner / admin role | `contracts/v2/upgrader/V2Upgrader.sol`: 70 |
| admin | Single owner / admin role | `contracts/v2/upgrader/V2_1Upgrader.sol`: 71 |
| admin | Single owner / admin role | `contracts/v2/upgrader/V2_2Upgrader.sol`: 89 |
| admin | Single owner / admin role | `contracts/v2/upgrader/helpers/AbstractUpgraderHelper.sol`: 20, 27, 34, 49 |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/v1.1/Rescuable.sol`: 36, 43, 44, 58, 69 |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/v1/Blacklistable.sol`: 28, 38, 40, 41, 71, 80, 92, 94 … |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/v1/FiatTokenV1.sol`: 84, 88, 100, 101 |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/v1/Pausable.sol`: 48, 62, 63, 70, 78, 90, 92, 93 |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/v2/upgrader/V2Upgrader.sol`: 88, 89, 110, 111 |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/v2/upgrader/V2_1Upgrader.sol`: 90, 91, 113, 114 |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/v2/upgrader/V2_2Upgrader.sol`: 46, 47, 48, 110, 111, 112, 137, 138 … |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/v2/upgrader/helpers/V2UpgraderHelper.sol`: 93, 94, 101, 102 |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/v2/upgrader/helpers/V2_2UpgraderHelper.sol`: 61, 62 |
| admin | Proxy upgrade authority | `contracts/upgradeability/AdminUpgradeabilityProxy.sol`: 52, 93, 107, 121, 124 |
| admin | Proxy upgrade authority | `contracts/v2/upgrader/AbstractV2Upgrader.sol`: 107 |
| admin | Proxy upgrade authority | `contracts/v2/upgrader/V2Upgrader.sol`: 92, 95 |
| admin | Proxy upgrade authority | `contracts/v2/upgrader/V2_1Upgrader.sol`: 94, 97 |
| admin | Proxy upgrade authority | `contracts/v2/upgrader/V2_2Upgrader.sol`: 118, 121 |
| signature | Raw ecrecover / ECDSA.recover | `contracts/test/ECRecoverTest.sol`: 29 |
| signature | Raw ecrecover / ECDSA.recover | `contracts/test/MockERC1271Wallet.sol`: 40 |
| signature | Raw ecrecover / ECDSA.recover | `contracts/util/ECRecover.sol`: 63 |
| signature | Raw ecrecover / ECDSA.recover | `contracts/util/SignatureChecker.sol`: 44 |
| signature | EIP-3009 transfer/receive with authorization | `contracts/v2/EIP3009.sol`: 32 |
| signature | EIP-3009 transfer/receive with authorization | `contracts/v2/FiatTokenV2.sol`: 23, 30, 96, 134, 167 |
| signature | EIP-3009 transfer/receive with authorization | `contracts/v2/FiatTokenV2_2.sol`: 116, 149, 177 |
| signature | EIP-3009 transfer/receive with authorization | `contracts/v2/NativeFiatTokenV2_2.sol`: 303, 336, 368, 406 |
| signature | EIP-2612 permit (approval by signature) | `contracts/v2/EIP2612.sol`: 30, 33, 93, 108 |
| signature | EIP-2612 permit (approval by signature) | `contracts/v2/FiatTokenV2.sol`: 24, 30, 187 |
| signature | EIP-2612 permit (approval by signature) | `contracts/v2/FiatTokenV2_2.sol`: 95, 275 |
| pq-ready | ERC-1271 smart-contract signatures accepted | `contracts/interface/IERC1271.sol`: 25, 32 |
| pq-ready | ERC-1271 smart-contract signatures accepted | `contracts/test/MockERC1271Wallet.sol`: 21, 27, 34, 43, 53, 54, 74, 86 … |
| pq-ready | ERC-1271 smart-contract signatures accepted | `contracts/util/SignatureChecker.sol`: 22, 30, 66, 74 |
| pq-ready | ERC-1271 smart-contract signatures accepted | `contracts/v2/EIP2612.sol`: 24, 103 |
| pq-ready | ERC-1271 smart-contract signatures accepted | `contracts/v2/EIP3009.sol`: 23, 282 |
| lever | Freeze / blacklist accounts | `contracts/interface/NativeFiatToken/INativeCoinControl.sol`: 32 |
| lever | Freeze / blacklist accounts | `contracts/test/NativeFiatToken/MockNativeCoinAuthority.sol`: 73, 74, 134, 181, 230, 239 |
| lever | Freeze / blacklist accounts | `contracts/test/NativeFiatToken/MockNativeCoinControl.sol`: 45, 71, 77, 84 |
| lever | Freeze / blacklist accounts | `contracts/v1/Blacklistable.sol`: 27, 28, 31, 33, 40, 41, 53, 63 … |
| lever | Freeze / blacklist accounts | `contracts/v1/FiatTokenV1.sol`: 25, 31, 88, 101 |
| lever | Freeze / blacklist accounts | `contracts/v2/FiatTokenV2_2.sol`: 22, 56, 222 |
| lever | Freeze / blacklist accounts | `contracts/v2/NativeFiatTokenV2_2.sol`: 284, 286 |
| lever | Freeze / blacklist accounts | `contracts/v2/upgrader/V2Upgrader.sol`: 89, 111 |
| lever | Freeze / blacklist accounts | `contracts/v2/upgrader/V2_1Upgrader.sol`: 91, 114 |
| lever | Freeze / blacklist accounts | `contracts/v2/upgrader/V2_2Upgrader.sol`: 47, 111, 138, 203 |
| lever | Freeze / blacklist accounts | `contracts/v2/upgrader/helpers/V2UpgraderHelper.sol`: 101, 102 |
| lever | Pausable | `contracts/v1/FiatTokenV1.sol`: 24, 31, 124, 224, 266, 291, 331, 366 |
| lever | Pausable | `contracts/v1/Pausable.sol`: 43, 54, 55, 63, 70, 90 |
| lever | Pausable | `contracts/v2/FiatTokenV2.sol`: 57, 75, 106, 144, 173, 198 |
| lever | Pausable | `contracts/v2/FiatTokenV2_2.sol`: 101, 124, 157, 181, 265, 283, 293, 306 |
| lever | Pausable | `contracts/v2/NativeFiatTokenV2_2.sol`: 76, 99, 178, 220, 311, 344, 378, 416 |
| lever | Pausable | `contracts/v2/celo/FiatTokenCeloV2_2.sol`: 107, 137 |
| lever | Upgradeable implementation (logic can change) | `contracts/upgradeability/AdminUpgradeabilityProxy.sol`: 21, 31, 67, 107 |
| lever | Upgradeable implementation (logic can change) | `contracts/upgradeability/UpgradeabilityProxy.sol`: 33 |
| lever | Upgradeable implementation (logic can change) | `contracts/v1/FiatTokenProxy.sol`: 22, 23, 29, 32 |
| lever | Upgradeable implementation (logic can change) | `contracts/v2/celo/FiatTokenFeeAdapterProxy.sol`: 22, 23, 29, 32 |
| lever | Upgradeable implementation (logic can change) | `contracts/v2/upgrader/V2Upgrader.sol`: 92 |
| lever | Upgradeable implementation (logic can change) | `contracts/v2/upgrader/V2_1Upgrader.sol`: 94 |
| lever | Upgradeable implementation (logic can change) | `contracts/v2/upgrader/V2_2Upgrader.sol`: 118 |

**Not found:** Role-based access control; Ward-based auth (Maker rely/deny); Governance delegation or votes by signature; Issuer-specific signed transfers; Wipe frozen balances / issuer reissue

## Who holds the keys on Ethereum

Read from Ethereum at block 26,735,989 (2026-12-29), token `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48`.

| Role | Holder | What controls it |
|---|---|---|
| owner | `0xfcb19e6a322b27c06842a71e8c725399f049ae3a` | single key (EOA, key revealed on-chain) |
| masterMinter | `0xe982615d461dd5cd06575bbea87624fda4e3de17` | contract; its owner is single key (EOA, key revealed on-chain) |
| pauser | `0x4914f61d25e5c567143774b76edbf4d5109a8566` | single key (EOA, no transaction sent yet) |
| blacklister | `0x0a06be16275b95a7d2567fbdae118b36c7da78f9` | single key (EOA, key revealed on-chain) |
| proxy admin (ZeppelinOS) | `0x807a96288a1a408dbc13de2b1d087d10356395d2` | single key (EOA, key revealed on-chain) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Upgrade the contract | proxy admin (ZeppelinOS) | 1 key | none | secp256k1 ECDSA |
| Mint new tokens | masterMinter | contract; its owner needs 1 key | – | – |
| Freeze, block or seize balances | blacklister | 1 key | none | secp256k1 ECDSA |
| Pause all transfers | pauser | 1 key | none | secp256k1 ECDSA |
| Full control (owner or admin; can usually reassign the other roles) | owner | 1 key | none | secp256k1 ECDSA |

Every path that could be followed ends in secp256k1 ECDSA keys, which a large quantum computer can break; 1 role holder is a contract whose own signers are not enumerated here.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.


## Who holds the keys on BNB Chain

Read from BNB Chain at block 142,177,351 (2026-12-29), token `0x8AC76a51cc950d9822D68b83fE1Ad97B32Cd580d`.

| Role | Holder | What controls it |
|---|---|---|
| proxy admin (EIP-1967) | `0xd2f93484f2d319194cba95c5171b18c1d8cfd6c4` | single key (EOA, key revealed on-chain) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Upgrade the contract | proxy admin (EIP-1967) | 1 key | none | secp256k1 ECDSA |

Every path ends in secp256k1 ECDSA keys, which a large quantum computer can break. None is post-quantum.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.


## Who holds the keys on Solana

Read from Solana at slot 487,398,114 (2026-12-29), mint `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v`.

| Role | Holder | What controls it |
|---|---|---|
| mint authority | `BJE5MMbqXjVwjAF7oxwPYXnTXDyspzZyt4vwenNw5ruG` | single key (Ed25519; on Solana the address is the public key) |
| freeze authority | `7dGbd2QZcCKcTndnHcTL8q7SMVXAkp688NTQYwrRCrar` | single key (Ed25519; on Solana the address is the public key) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Mint new tokens | mint authority | 1 key | none | Ed25519 |
| Freeze, block or seize balances | freeze authority | 1 key | none | Ed25519 |

Every path ends in Ed25519 keys, which a large quantum computer can break. None is post-quantum.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.

