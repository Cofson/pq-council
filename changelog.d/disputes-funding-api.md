### Added
- **Evidence and disputes (plan 2027, P5).** `disputes.html` explains how anyone, including a project, sends evidence or disputes a score, stage or evidence level through the existing GitHub issue forms. Published targets: a first reply within 3 days, and the data changed within 7 days of that reply when the evidence holds. The facts live in `pqcouncil/rules/governance.yaml`.
- **Embeddable badge (P5).** `/badges/<asset>.svg` for all 100 assets, showing stage, score and evidence level, coloured by score band and rebuilt with the site. Every asset page has an "Embed this badge" section with Markdown and HTML snippets.
- **Funding and conflicts of interest (P7).** `funding.html` and `funding.md`: non-commercial, no paid placements; nothing received so far; NLnet proposal submitted on 2 January 2027, with no decision yet; the maintainer's declaration (no holdings of listed tokens, no paid relationship with listed projects, as of 2 January 2027); how grants are disclosed; how external reviewers review the method.
- **API documentation and versioned schemas (P8).** `api.html` and `api.md` list every endpoint with examples. JSON Schema 2020-12 for `assets`, `comparison` and `index` under `/api/schema/v1/`, linked from `/api/index.json`. Every API file carries `"schema_version": "1"`; a new test validates the built API against the schemas, so a breaking change needs a new version.

### Changed
- Footer: "Disputes" and "Funding" links; "API" now opens the documentation page instead of the raw JSON.
- The "Something wrong?" link on the comparison audit page opens the dispute process.
- `llms.txt` lists the new pages and the API documentation.
- `jsonschema` added to the `dev` extra for the schema test.
