# Issuer contract review: Sky (SKY)

- **Source:** https://github.com/sky-ecosystem/sky at `db6687a5e8dca8de1f3e86887d6ab5b66921b9af`
- **Files reviewed:** 1 (include: src/Sky.sol)
- **Caveat:** source from a public repository; the deployed bytecode and the current role holders (on-chain state) are not verified here.

## Assessment

- Privileged roles exist (ward-based auth (maker rely/deny)). Where a role is held by an EOA or a multisig of EOAs (secp256k1), a quantum attacker who knows the holder's public key could use it to mint, upgrade, pause or freeze, depending on the role. Roles held by governance contracts move the exposure to whoever controls governance. Who holds each role is on-chain state, not checked here.
- Signature-based paths also accept ERC-1271 smart-contract signatures, so holders using PQ-verifying smart accounts can keep using them; EOA signatures remain exposed.

## Features found

| Category | Feature | Locations |
|---|---|---|
| admin | Ward-based auth (Maker rely/deny) | `src/Sky.sol`: 31, 55, 56, 61, 85, 86, 90, 91 … |
| signature | Raw ecrecover / ECDSA.recover | `src/Sky.sol`: 194 |
| signature | EIP-2612 permit (approval by signature) | `src/Sky.sol`: 53, 209, 227, 242 |
| pq-ready | ERC-1271 smart-contract signatures accepted | `src/Sky.sol`: 23, 24, 201, 205 |

**Not found:** Single owner / admin role; Role-based access control; Minting authority (master minter, minters, supply controller); Asset-protection roles (pauser, blacklister, rescuer); Proxy upgrade authority; EIP-3009 transfer/receive with authorization; Governance delegation or votes by signature; Issuer-specific signed transfers; Upgradeable implementation (logic can change); Pausable; Freeze / blacklist accounts; Wipe frozen balances / issuer reissue

## Who holds the keys on Ethereum

Read from Ethereum at block 26,735,989 (2026-12-29), token `0x56072C95FAA701256059aa122697B133aDEd9279`.

| Role | Holder | What controls it |
|---|---|---|
| ward (1/2) | `0xb313eab3fde99b2bb4ba9750c2ddfbe2729d1ce9` | contract |
| ward (2/2) | `0xbe8e3e3618f7474f8cb1d074a26affef007e98fb` | contract; its owner is timelock (delay 2 d) |

### What it takes to use each power

| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |
|---|---|---|---|---|
| Full control (owner or admin; can usually reassign the other roles) | ward (1/2), ward (2/2) | contract, not followed | – | – |

No path could be followed to a key: every role holder is a contract whose own signers or voters are not enumerated here.

A single key, or a multisig of single keys, is broken by a quantum attacker once its public key is known: secp256k1 on Ethereum and TRON after the key signs, Ed25519 on Solana from the start because the address is the public key. A key may sit in an HSM or with MPC custody, but on-chain it is still one key. A timelock gives holders time to react; it does not remove the exposure of whoever controls it. A program-derived address has no key of its own; its exposure is that of whoever controls the program.

