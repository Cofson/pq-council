# Independent review of the method

PQ Council publishes a readiness score for every chain it scans and an explainer that tells holders what to do. Both are only as good as the judgement behind them, so before v1.0 the method, the playbook and the explainer are put in front of people who work on post-quantum cryptography and on the chains themselves. This page says what to review, what we ask, and how findings are handled.

## Status

| Area | Reviewer | Date | Outcome |
|---|---|---|---|
| Quantum status of primitives (`rules/primitives.yaml`) | open | | |
| Readiness score and weights (`pqcouncil/scoring.py`) | open | | |
| Chain profiles: layer mapping and migration stage | open | | |
| Migration playbook (`docs/playbook.md`) | open | | |
| Key-holder reading and wording (`pqcouncil/onchain*.py`) | open | | |
| Explainer (`pqcouncil/site/static/explainer.md`) | open | | |

A reviewer is listed only with their permission. A review can be anonymous; it is then listed as "independent reviewer" with the area and date.

## What to read

1. The [Method page](https://cofson.github.io/pq-council/method.html) and the README sections *How it works*, *Quantum status* and *Readiness score* (about 15 minutes).
2. One chain you know well: its page on the [dashboard](https://cofson.github.io/pq-council/), its report under `reports/chains/`, and its profile under `pqcouncil/profiles/`.
3. The [explainer](https://cofson.github.io/pq-council/explainer.html), if you review the public-facing claims.

## What we ask

**Classification**

- Is every primitive in `rules/primitives.yaml` in the right status (Shor-broken, Grover-weakened, quantum-safe, post-quantum, needs review)? Pairing-based SNARKs, KZG commitments, VRFs and threshold schemes are the cases we are least sure about.
- After the November 30, 2026 lattice result, is it right to keep ML-DSA, ML-KEM and Falcon as "post-quantum" with a confidence note, rather than a separate status?
- Are the LMS/XMSS and SHA-2 notes (Strenzke, ePrint 2026/2635) stated accurately?

**Scoring**

- The score subtracts 60 points when Shor-broken cryptography authorises spends or consensus, adds 10 for post-quantum code in production, up to 20 for declared mitigations and up to 25 for a migration plan by stage. Does that order chains the way you would? Which pair of chains looks wrong, and why?
- Mitigations are credited from the profile (hash-hidden keys, in-place key rotation, account abstraction, vaults). Is any credit too generous or missing?
- Transport encryption and release signing are reported but not scored. Agree?

**Chain you know**

- Does the page describe what is at risk correctly, layer by layer?
- Is the migration stage right, and does the linked source support it?
- Did the scanner miss post-quantum code, or count code that never runs in production?

**Explainer and holder advice**

- Is any statement wrong, overstated or likely to be misread by a non-specialist?
- Is the "what to do now" advice safe to follow for an ordinary holder?

## How to send findings

- Public: open an issue with the **Methodology review** template, one issue per finding, or a pull request against the file in question.
- Private (for example before a project has been told): email the maintainer at the address on the GitHub profile [github.com/Cofson](https://github.com/Cofson), with "PQ Council review" in the subject.

## How findings are handled

- Every finding gets a reply within a week, and a decision: fixed, disputed (with reasons), or deferred (with a milestone).
- A fix that changes a score names the finding in the commit and in the changelog, and the score lock (`data/score-lock.json`) is updated in the same pull request, so the change is visible.
- Findings about a specific project's code are shared with that project first, following the [disclosure checklist](disclosure-checklist.md).
- This page's status table is updated when an area has been reviewed.
