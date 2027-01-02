### Added
- **Freshness (plan 2027, P3).**
  - A weekly `freshness` workflow checks every cited evidence and plan-source link (`pqcouncil links-check`).
  - It watches releases of the 36 scanned node repositories and post-quantum pull requests in 7 specification repositories: BIPs, EIPs, ERCs, CIPs, SIMDs, BEPs and NEPs (`pqcouncil watch`). Anything new opens a `re-review` issue, and broken links open a `broken-link` issue.
  - It publishes the median time from a re-review issue being opened to being closed (`pqcouncil freshness-metric`, at least three closed issues).
  - The data is committed to `data/` and published on its own.
  - Every asset page now says when its score, evidence, links and rank were last verified. Evidence artifacts show their link-check result. The Method page gains a "How we keep the data fresh" section.
- **Score history and news tied to scores (plan 2027, P4).**
  - Scanned chains show "How has the score changed?": every reviewed change, with date, old and new score, the score lines that changed, and the pull request as the reason. It is built from the git history of `data/score-lock.json`.
  - `score_history` is added to `data.json`, `/api/assets.json` and the markdown twins.
  - RSS: `feed.xml` covers every score change and curated news item, and `feeds/<asset>.xml` covers each scanned chain, announced in `<head>` and the footer.
  - News items are tagged with the assets they are about and say whether a score changed within 14 days.

### Changed
- `publish` and `batch` check out the full history (`fetch-depth: 0`) so the score history can be built.
