### Fixed
- `/.well-known/ai-catalog.json` and `/.well-known/mcp/server-card.json` returned 404 on pqcouncil.com: `actions/upload-pages-artifact` (v4+) leaves dot folders out of the Pages artifact by default. Both Pages uploads (`publish`, `batch`) now set `include-hidden-files: true`, and a test keeps it that way.
