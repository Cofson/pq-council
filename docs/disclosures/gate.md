# Disclosure request: Gate (GT, GateChain, Gate Layer)

Status: **prepared, not yet sent** (December 2026). Replies will be summarised here and on the GT page, with Gate's permission to quote.

GT is the gas token of GateChain, Gate's own layer 1, and of Gate Layer, an OP Stack layer 2 that settles on GateChain. It also exists as an ERC-20 on Ethereum. PQ Council can read the Ethereum token and the upstream OP Stack, but not Gate's own chains: GateChain and Gate Layer's node software (`gatelayer-node`) are published as binaries only. The questions below are the [disclosure checklist](../disclosure-checklist.md) applied to what is public about Gate.

## What is public

| Part | What we know | Source |
|---|---|---|
| Gate Layer | OP Stack layer 2, EVM execution, sequencer, batcher writing to GateChain blobs (EIP-4844), proposer posting output roots to GateChain, challengers submitting fault proofs | [Gate Layer technical architecture](https://gatechain.io/docs/GateLayer/Introduction/TechnicalArchitecture) |
| GateChain | Settlement and data availability for Gate Layer, upgraded to v1.20 with blob transactions; security "backed by GT staking and validators" | [Gate Layer and GateChain](https://gatechain.io/docs/GateLayer/Introduction/RelationshipWithGateChain) |
| Source code | No source repository linked for either chain | same pages |
| Post-quantum | Not mentioned | same pages |

How PQ Council scores GT today: on the weakest of its readable hosts, the upstream OP Stack and Ethereum. That is a best case, because Gate's own sequencer, proposer and GateChain validators may use keys and code nobody outside Gate can inspect.

## Questions for Gate

**Keys that control the asset**

1. Which signature schemes protect GateChain validator keys, the Gate Layer sequencer, batcher and proposer keys, and the admin keys of the Gate Layer rollup and bridge contracts on GateChain?
2. Are those keys held in HSMs, MPC or multisig, and can each scheme be replaced without a hard fork or moving funds?
3. Who can mint GT or upgrade its contracts on GateChain, Gate Layer and Ethereum, and how is that key held?
4. Is there an inventory of every system holding such a key, including the GateChain to Gate Layer bridge, any Ethereum bridge and custody wallets?

**Migration plan**

5. Is there a written post-quantum migration plan for GateChain and Gate Layer, with dates and an owner?
6. Which standards does it target (ML-DSA, SLH-DSA, FN-DSA for signatures; ML-KEM for key exchange), and will signing be hybrid (classical plus post-quantum) during the transition?
7. As an OP Stack chain, will Gate Layer follow the OP Stack's own post-quantum roadmap (smart accounts first, then retiring ECDSA), and on what schedule?
8. What happens on an early "Q-Day": is there an emergency procedure to pause the chains, freeze bridges or reissue balances?

**Holders' balances and records**

9. Are customer deposits and withdrawals on Gate's exchange held on chains whose migration Gate tracks, and how will Gate move reserves on chains that stay classical?
10. Can balances on GateChain or Gate Layer be restored after a key compromise, and under what process?
11. Will Gate publish the node source of GateChain and Gate Layer, so their cryptography can be reviewed independently?

## How to send

Through Gate's official developer or security contact (see gatechain.io), with a link to this page and to the [method](https://cofson.github.io/pq-council/method.html). Record the date sent and any reply in the status line above.
