# Issuer contract review: Uniswap (UNI)

- **Source:** https://github.com/Uniswap/governance at `eabd8c71ad01f61fb54ed6945162021ee419998e`
- **Files reviewed:** 1 (include: contracts/Uni.sol)
- **Caveat:** source from a public repository; the deployed bytecode and the current role holders (on-chain state) are not verified here.

## Assessment

- Privileged roles exist (minting authority (master minter, minters, supply controller)). Where a role is held by an EOA or a multisig of EOAs (secp256k1), a quantum attacker who knows the holder's public key could use it to mint, upgrade, pause or freeze, depending on the role. Roles held by governance contracts move the exposure to whoever controls governance. Who holds each role is on-chain state, not checked here.
- Value can move on an off-chain ECDSA signature (permit / authorization / delegation), and only EOA signatures are accepted. These paths stay quantum-exposed even for holders who move to a PQ smart account, unless the contract adds ERC-1271 support or the paths are disabled.

## Features found

| Category | Feature | Locations |
|---|---|---|
| admin | Minting authority (master minter, minters, supply controller) | `contracts/Uni.sol`: 99, 100, 111 |
| signature | Governance delegation or votes by signature | `contracts/Uni.sol`: 56, 255, 257, 260, 261, 262 |
| signature | Raw ecrecover / ECDSA.recover | `contracts/Uni.sol`: 184, 259 |
| signature | EIP-2612 permit (approval by signature) | `contracts/Uni.sol`: 59, 173, 182 |

**Not found:** Single owner / admin role; Role-based access control; Ward-based auth (Maker rely/deny); Asset-protection roles (pauser, blacklister, rescuer); Proxy upgrade authority; EIP-3009 transfer/receive with authorization; Issuer-specific signed transfers; ERC-1271 smart-contract signatures accepted; Upgradeable implementation (logic can change); Pausable; Freeze / blacklist accounts; Wipe frozen balances / issuer reissue

## Who holds the keys on Ethereum

Read from Ethereum at block 26,735,989 (2026-12-29), token `0x1f9840a85d5aF5bf1D1762F925BDADdC4201F984`.

| Role | Holder | What controls it |
|---|---|---|
| minter | `0x1a9c8182c09f50c8318d769245bea52c32be35bc` | contract |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Mint new tokens | minter | contract, not followed | – | – |

No path could be followed to a key: every role holder is a contract whose own signers or voters are not enumerated here.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.

