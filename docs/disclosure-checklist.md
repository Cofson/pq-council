# Disclosure checklist

Questions for assets whose quantum exposure cannot be read from public code: exchange tokens,
tokenized real-world assets, chains with closed node software and tokens whose contracts have not
been reviewed. Each question says why the answer matters. Generated from
`pqcouncil/rules/disclosure.yaml` by `pqcouncil playbook`.

## Keys that control the asset

For exchange tokens, tokenized real-world assets, chains with closed node software, tokens without a reviewed contract.

1. **Which signature schemes protect the keys that can mint, burn, freeze, upgrade or move reserves?**  
   These keys are the asset's real point of failure; a forged admin signature can create or seize supply.
2. **Are those keys held in HSMs, MPC or multisig, and can each scheme be replaced without moving the asset?**  
   Threshold (MPC) signing has no standard post-quantum replacement yet; a hardware or multisig setup may be easier to migrate.
3. **Is there an inventory of every system that holds such a key, including bridges, oracles and custodians?**  
   Migration plans fail on the keys nobody listed.

## Migration plan

For exchange tokens, tokenized real-world assets, chains with closed node software, tokens without a reviewed contract.

1. **Is there a written post-quantum migration plan with dates and an owner?**  
   Institutional clients and supervisors increasingly ask for one; for US national security systems the NSA's CNSA 2.0 already sets dates.
2. **Which standards does it target (ML-DSA, SLH-DSA, FN-DSA for signatures; ML-KEM for key exchange), and is hybrid (classical plus PQ) signing planned during the transition?**  
   Naming NIST standards and a hybrid phase shows the plan is concrete; a single unnamed "quantum-resistant" scheme does not.
3. **What happens on an early "Q-Day" — is there an emergency procedure to freeze, migrate or reissue?**  
   Several chains now publish contingency plans; an issuer without one may have to improvise with holders' funds at stake.

## Holders' balances and records

For exchange tokens, tokenized real-world assets, chains with closed node software.

1. **Is the record of who owns what kept on a public chain, a private ledger, or both, and which one is legally authoritative?**  
   For tokenized funds the transfer agent's book often prevails; a forged on-chain transfer may be reversible.
2. **Can holders' balances be restored or reissued after a key compromise, and under what process?**  
   Freeze-and-reissue powers protect holders after an attack but concentrate trust in the issuer.
3. **Are customer withdrawals and deposit addresses on chains whose migration the exchange tracks?** *(only exchange tokens)*  
   An exchange is exposed through every chain it holds reserves on, not only its own token.

## Chain and node software

For chains with closed node software.

1. **Will the node software, or at least its consensus and signature-verification code, be published for review?**  
   Without code, outsiders cannot check which primitives authorise spending or consensus.
2. **Which schemes do validators use for block and vote signatures, and can validator keys be rotated in place?**  
   In-place rotation (as in the Cosmos stack) lets a network move to PQ keys without re-registering validators.
3. **Does the chain verify zero-knowledge proofs or bridge messages with pairing-based cryptography?**  
   Pairing-based proofs are broken by Shor; bridges and rollups that accept them could release funds on a forged proof.
