# Issuer contract review: Chainlink (LINK)

- **Source:** https://github.com/smartcontractkit/LinkToken at `8fd6d624d981e39e6e3f55a72732deb9f2f832d9`
- **Files reviewed:** 15 (include: contracts/v0.4/**)
- **Caveat:** source from a public repository; the deployed bytecode and the current role holders (on-chain state) are not verified here.

## Assessment

- No admin or upgrade path found: the contract is immutable, so its exposure is fixed and holders can only protect themselves at the account level.

## Features found

| Category | Feature | Locations |
|---|---|---|

**Not found:** Single owner / admin role; Role-based access control; Ward-based auth (Maker rely/deny); Minting authority (master minter, minters, supply controller); Asset-protection roles (pauser, blacklister, rescuer); Proxy upgrade authority; EIP-2612 permit (approval by signature); EIP-3009 transfer/receive with authorization; Governance delegation or votes by signature; Issuer-specific signed transfers; Raw ecrecover / ECDSA.recover; ERC-1271 smart-contract signatures accepted; Upgradeable implementation (logic can change); Pausable; Freeze / blacklist accounts; Wipe frozen balances / issuer reissue

## Who holds the keys on Ethereum

Read from Ethereum at block 26,559,091 (2026-12-04), token `0x514910771AF9Ca656af840dff83E8264EcF986CA`.

No role getter or proxy-admin slot returned an address (roles may be held through a role registry this reader does not enumerate).

