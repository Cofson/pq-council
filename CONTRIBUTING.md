# Contributing

PQ Council is useful only if its scores and claims are right, so the most valuable contribution is a correction. Thank you for taking the time.

## Report a wrong score or claim

Open an issue with the matching template:

- **Score correction**: a chain's score, stage or "what is at risk" looks wrong. Say which line of the breakdown you dispute and link the evidence (code, specification, governance decision).
- **Data correction**: a key holder, exposure figure, link, rank or other fact is wrong or out of date.
- **Methodology review**: a finding about how primitives are classified, how the score is weighted, or how the explainer puts things. See [docs/review.md](docs/review.md).

If a finding concerns a project's code and should not be public yet, follow the [disclosure checklist](docs/disclosure-checklist.md) and send it privately instead (see [SECURITY.md](SECURITY.md)).

Every report gets a reply within a week and a decision: fixed, disputed with reasons, or deferred to a named milestone.

## Change the code or a profile

```bash
pip install -e ".[dev]"
pytest -q
pqcouncil batch registry/coingecko-top100.yaml --only ATOM   # scan one chain
pqcouncil site registry/coingecko-top100.yaml                 # build the dashboard into site/
```

- One topic per pull request. Describe what changed and why, with sources.
- A change that moves a score must update the lock in the same PR: run the batch for the affected chains, then `pqcouncil score-lock update --reports reports`, and explain each changed line in the PR description and in the PR's changelog fragment. CI fails if a profile's plan or mitigations change without the lock.
- Pin a dependency (`url@commit`) only to the version the chain actually runs, and add it to `pqcouncil/rules/pins.yaml` with its source of truth.
- Every migration-plan stage, exposure figure and playbook entry needs a primary source link.
- Keep text plain: the dashboard is read by people who are not cryptographers.

## Adding a chain

See [Adding a chain](README.md#adding-a-chain) in the README.

## Conduct

Be precise and kind. Disagreements about scores are expected; argue from evidence.

## Changelog

Do not edit `CHANGELOG.md` in a feature pull request. Add the entry as its own file, `changelog.d/<branch-name>.md` (see `changelog.d/README.md`); the release pull request moves all fragments into `CHANGELOG.md`. This keeps open pull requests from conflicting with each other.
