### Fixed
- `server.json` is now committed. `.gitignore` ignored every `*.json`, so the file never reached `main` and the first `mcp-registry` run failed at Publish ("server.json not found"). `.gitignore` now keeps `/server.json`.
