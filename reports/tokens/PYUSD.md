# Issuer contract review: PayPal USD (PYUSD)

- **Source:** https://github.com/paxosglobal/paxos-token-contracts at `a9728cbbb6d8151593f7ee9e6e032f7249977196`
- **Files reviewed:** 30 (include: contracts/*.sol, contracts/zeppelin/*, contracts/lib/*, contracts/delegates/*, contracts/stablecoins/PYUSD.sol)
- **Caveat:** source from a public repository; the deployed bytecode and the current role holders (on-chain state) are not verified here.

## Assessment

- Privileged roles exist (role-based access control, minting authority (master minter, minters, supply controller), asset-protection roles (pauser, blacklister, rescuer), proxy upgrade authority). Where a role is held by an EOA or a multisig of EOAs (secp256k1), a quantum attacker who knows the holder's public key could use it to mint, upgrade, pause or freeze, depending on the role. Roles held by governance contracts move the exposure to whoever controls governance. Who holds each role is on-chain state, not checked here.
- Signature-based paths also accept ERC-1271 smart-contract signatures, so holders using PQ-verifying smart accounts can keep using them; EOA signatures remain exposed.
- The implementation is upgradeable: the issuer can add PQ verification or disable ECDSA paths without migrating balances, but the upgrade key itself must be protected first.
- Freeze plus wipe/reissue (or mint) powers give the issuer an emergency path: freeze addresses whose keys are compromised and reissue balances to new owners.

## Features found

| Category | Feature | Locations |
|---|---|---|
| admin | Role-based access control | `contracts/ClaimableRewardsBase.sol`: 6, 60, 134, 144 |
| admin | Role-based access control | `contracts/PaxosTokenClaimableRewards.sol`: 577, 587 |
| admin | Role-based access control | `contracts/PaxosTokenV2.sol`: 10, 23, 77, 91 |
| admin | Role-based access control | `contracts/SupplyControl.sol`: 4, 20, 147, 158, 425 |
| admin | Role-based access control | `contracts/lib/PaxosBaseAbstract.sol`: 19 |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/PaxosTokenClaimableRewards.sol`: 287 |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/PaxosTokenV2.sol`: 364 |
| admin | Minting authority (master minter, minters, supply controller) | `contracts/SupplyControl.sol`: 100, 113, 124, 132, 136, 137, 146, 147 … |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/PaxosTokenClaimableRewards.sol`: 110, 120, 419, 428, 455, 457, 459 |
| admin | Asset-protection roles (pauser, blacklister, rescuer) | `contracts/PaxosTokenV2.sol`: 119, 122, 483, 487, 512, 514, 516 |
| admin | Proxy upgrade authority | `contracts/SupplyControl.sol`: 5, 20, 425 |
| admin | Proxy upgrade authority | `contracts/zeppelin/AdminUpgradeabilityProxy.sol`: 34, 53, 61, 70, 81, 95 |
| signature | Raw ecrecover / ECDSA.recover | `contracts/delegates/BitmapNonceDelegate.sol`: 361 |
| signature | Raw ecrecover / ECDSA.recover | `contracts/lib/ECRecover.sol`: 37 |
| signature | EIP-3009 transfer/receive with authorization | `contracts/PaxosTokenV2.sol`: 7, 23 |
| signature | EIP-3009 transfer/receive with authorization | `contracts/delegates/BitmapNonceDelegate.sol`: 175 |
| signature | EIP-3009 transfer/receive with authorization | `contracts/lib/EIP3009.sol`: 18, 51, 85, 218, 257, 288, 305 |
| signature | EIP-2612 permit (approval by signature) | `contracts/PaxosTokenV2.sol`: 6, 23 |
| signature | EIP-2612 permit (approval by signature) | `contracts/lib/EIP2612.sol`: 14, 38, 59, 90 |
| signature | EIP-2612 permit (approval by signature) | `contracts/lib/EIP2612Definitions.sol`: 12 |
| pq-ready | ERC-1271 smart-contract signatures accepted | `contracts/delegates/BitmapNonceDelegate.sol`: 396 |
| pq-ready | ERC-1271 smart-contract signatures accepted | `contracts/lib/EIP2612.sol`: 7, 93 |
| pq-ready | ERC-1271 smart-contract signatures accepted | `contracts/lib/EIP3009.sol`: 7, 336, 378 |
| lever | Freeze / blacklist accounts | `contracts/BaseStorage.sol`: 32 |
| lever | Freeze / blacklist accounts | `contracts/BaseStorageV3.sol`: 87, 189, 197, 198 |
| lever | Freeze / blacklist accounts | `contracts/PaxosTokenV2.sol`: 102, 303, 311, 349, 385, 428, 527, 538 |
| lever | Pausable | `contracts/PaxosTokenClaimableRewards.sol`: 142, 164, 181, 202, 217, 234 |
| lever | Pausable | `contracts/PaxosTokenV2.sol`: 150, 171, 188, 209, 224, 241, 267 |
| lever | Pausable | `contracts/lib/EIP2612.sol`: 46, 65, 114 |
| lever | Pausable | `contracts/lib/EIP3009.sol`: 61, 93, 128, 176, 228, 265, 294, 309 |
| lever | Pausable | `contracts/lib/PaxosBaseAbstract.sol`: 26 |
| lever | Upgradeable implementation (logic can change) | `contracts/PaxosTokenClaimableRewards.sol`: 81, 426, 482 |
| lever | Upgradeable implementation (logic can change) | `contracts/PaxosTokenV2.sol`: 65, 485 |
| lever | Upgradeable implementation (logic can change) | `contracts/SupplyControl.sol`: 5, 20, 176 |
| lever | Upgradeable implementation (logic can change) | `contracts/zeppelin/AdminUpgradeabilityProxy.sol`: 4, 15, 44, 81 |
| lever | Upgradeable implementation (logic can change) | `contracts/zeppelin/UpgradeabilityProxy.sol`: 14 |
| lever | Wipe frozen balances / issuer reissue | `contracts/PaxosTokenV2.sol`: 289 |

**Not found:** Single owner / admin role; Ward-based auth (Maker rely/deny); Governance delegation or votes by signature; Issuer-specific signed transfers

## Who holds the keys on Ethereum

Read from Ethereum at block 26,735,989 (2026-12-29), token `0x6c3ea9036406852006290770BEdFcAbA0e23A0e8`.

| Role | Holder | What controls it |
|---|---|---|
| owner | `0x3af3e85f4f97de7ad0f000b724fb77fe5ffc024b` | single key (EOA, key revealed on-chain) |
| defaultAdmin | `0x3af3e85f4f97de7ad0f000b724fb77fe5ffc024b` | single key (EOA, key revealed on-chain) |
| proxy admin (ZeppelinOS) | `0xc94bcf6e1d8b3558e3b62e743630d50497e3851c` | single key (EOA, key revealed on-chain) |
| DEFAULT_ADMIN_ROLE | `0x3af3e85f4f97de7ad0f000b724fb77fe5ffc024b` | single key (EOA, key revealed on-chain) |
| PAUSE_ROLE | `0x3af3e85f4f97de7ad0f000b724fb77fe5ffc024b` | single key (EOA, key revealed on-chain) |
| ASSET_PROTECTION_ROLE | `0x3af3e85f4f97de7ad0f000b724fb77fe5ffc024b` | single key (EOA, key revealed on-chain) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Upgrade the contract | proxy admin (ZeppelinOS) | 1 key | none | secp256k1 ECDSA |
| Freeze, block or seize balances | ASSET_PROTECTION_ROLE | 1 key | none | secp256k1 ECDSA |
| Pause all transfers | PAUSE_ROLE | 1 key | none | secp256k1 ECDSA |
| Full control (owner or admin; can usually reassign the other roles) | owner, defaultAdmin, DEFAULT_ADMIN_ROLE | 1 key | none | secp256k1 ECDSA |

Every path ends in secp256k1 ECDSA keys, which a large quantum computer can break. None is post-quantum.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.


## Who holds the keys on Solana

Read from Solana at slot 487,398,114 (2026-12-29), mint `2b1kV6DkPAnxd5ixfnxCpjxmKwqjjaYmCZfHsFu24GXo`.

Note: Token-2022 mint.

| Role | Holder | What controls it |
|---|---|---|
| mint authority | `DRXA1H9SjZPyPCEeuAWpfwk8GqVW6dZsKFAtdfpFwApX` | single key (Ed25519; on Solana the address is the public key) |
| freeze authority | `2apBGMsS6ti9RyF5TwQTDswXBWskiJP2LD4cUEDqYJjk` | single key (Ed25519; on Solana the address is the public key) |
| permanentDelegate delegate | `2apBGMsS6ti9RyF5TwQTDswXBWskiJP2LD4cUEDqYJjk` | single key (Ed25519; on Solana the address is the public key) |
| transferHook authority | `2apBGMsS6ti9RyF5TwQTDswXBWskiJP2LD4cUEDqYJjk` | single key (Ed25519; on Solana the address is the public key) |
| confidentialTransferMint authority | `2apBGMsS6ti9RyF5TwQTDswXBWskiJP2LD4cUEDqYJjk` | single key (Ed25519; on Solana the address is the public key) |
| metadataPointer authority | `2apBGMsS6ti9RyF5TwQTDswXBWskiJP2LD4cUEDqYJjk` | single key (Ed25519; on Solana the address is the public key) |
| tokenMetadata updateAuthority | `2apBGMsS6ti9RyF5TwQTDswXBWskiJP2LD4cUEDqYJjk` | single key (Ed25519; on Solana the address is the public key) |
| transferFeeConfig transferFeeConfigAuthority | `2apBGMsS6ti9RyF5TwQTDswXBWskiJP2LD4cUEDqYJjk` | single key (Ed25519; on Solana the address is the public key) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Mint new tokens | mint authority, confidentialTransferMint authority | 1 key | none | Ed25519 |
| Freeze, block or seize balances | freeze authority, permanentDelegate delegate | 1 key | none | Ed25519 |
| Other roles | transferHook authority, metadataPointer authority, tokenMetadata updateAuthority, transferFeeConfig transferFeeConfigAuthority | 1 key | none | Ed25519 |

Every path ends in Ed25519 keys, which a large quantum computer can break. None is post-quantum.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.

