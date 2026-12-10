# v2 plan: beyond blockchains (later)

Status: idea, parked. Nothing here is built; v1 work comes first.

## Why

Blockchains are not the only systems whose security rests on RSA and elliptic curves. Banks, insurers, card and payment networks, stock exchanges and clearing houses authenticate customers and each other, sign transactions and encrypt traffic with the same Shor-broken cryptography. Their data has a long shelf life, so "harvest now, decrypt later" matters even before a quantum computer exists, and regulators (NSA CNSA 2.0, the EU's PQC roadmap, the Bank for International Settlements) are already setting dates.

## Scope (first cut)

Financial-system institutions first:

- Banks and neobanks: online banking sign-in, transaction signing, card issuing.
- Insurers: customer portals and data held for decades.
- Payment networks and processors (card schemes, SWIFT, instant-payment systems), exchanges and custodians.
- Later, anything else with authentication and encryption at scale: identity providers, governments, healthcare.

## What can be measured from outside

Unlike blockchains, most of these systems have no public source code, so the method changes from reading code to reading public evidence:

- TLS of public endpoints: whether the handshake offers a hybrid post-quantum key exchange (X25519MLKEM768), certificate algorithms and key sizes.
- Authentication: passkeys and WebAuthn algorithms, mobile-app signing, published HSM and PKI choices.
- Published plans: migration roadmaps, regulatory filings, disclosures to supervisors, statements of crypto-agility.
- Vendors: which core-banking, HSM and PKI vendors they use, and those vendors' PQC status.

A disclosure request, like the one for Gate in v1, fills what cannot be observed.

## Open questions

- Which institutions: by size (the largest by assets), by country, or by systemic importance (the FSB list of global systemically important banks and insurers)?
- How to score without code: what earns points, and how to avoid rewarding press releases over deployments.
- Legal and ethical limits: passive observation of public endpoints only, nothing that looks like testing someone else's systems.
- Whether this belongs in PQ Council or in a sibling project.
