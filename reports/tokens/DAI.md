# Issuer contract review: Dai (DAI)

- **Source:** https://github.com/makerdao/dss at `fa4f6630afb0624d04a003e920b0d71a00331d98`
- **Files reviewed:** 1 (include: src/dai.sol)
- **Caveat:** source from a public repository; the deployed bytecode and the current role holders (on-chain state) are not verified here.

## Assessment

- Privileged roles exist (ward-based auth (maker rely/deny)). Where a role is held by an EOA or a multisig of EOAs (secp256k1), a quantum attacker who knows the holder's public key could use it to mint, upgrade, pause or freeze, depending on the role. Roles held by governance contracts move the exposure to whoever controls governance. Who holds each role is on-chain state, not checked here.
- Value can move on an off-chain ECDSA signature (permit / authorization / delegation), and only EOA signatures are accepted. These paths stay quantum-exposed even for holders who move to a PQ smart account, unless the contract adds ERC-1271 support or the paths are disabled.

## Features found

| Category | Feature | Locations |
|---|---|---|
| admin | Ward-based auth (Maker rely/deny) | `src/dai.sol`: 28, 29, 30, 31, 32, 64, 91 |
| signature | Raw ecrecover / ECDSA.recover | `src/dai.sol`: 140 |
| signature | EIP-2612 permit (approval by signature) | `src/dai.sol`: 61, 124, 131 |

**Not found:** Single owner / admin role; Role-based access control; Minting authority (master minter, minters, supply controller); Asset-protection roles (pauser, blacklister, rescuer); Proxy upgrade authority; EIP-3009 transfer/receive with authorization; Governance delegation or votes by signature; Issuer-specific signed transfers; ERC-1271 smart-contract signatures accepted; Upgradeable implementation (logic can change); Pausable; Freeze / blacklist accounts; Wipe frozen balances / issuer reissue

## Who holds the keys on Ethereum

Read from Ethereum at block 26,735,989 (2026-12-29), token `0x6B175474E89094C44Da98b954EedeAC495271d0F`.

| Role | Holder | What controls it |
|---|---|---|
| ward | `0x9759a6ac90977b93b58547b4a71c78317f391a28` | contract |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Full control (owner or admin; can usually reassign the other roles) | ward | contract, not followed | – | – |

No path could be followed to a key: every role holder is a contract whose own signers or voters are not enumerated here.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.

