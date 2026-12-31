# Edge worker

A Cloudflare Worker in front of pqcouncil.com (the static site stays on GitHub Pages). Runs on the **Workers Free plan**:
100,000 requests a day, 10 ms CPU per request, Workers Logs kept 3 days. No paid feature is used.

## What it does

1. **Markdown for agents at the normal address.** A request from a known AI agent (ClaudeBot, Claude-User, GPTBot,
   ChatGPT-User, OAI-SearchBot, PerplexityBot, …) or with `Accept: text/markdown` gets the page's markdown twin
   (`/crypto.html` → `/crypto.md`, `/` → `/index.md`) with `Vary: Accept, User-Agent` and a canonical link to the HTML
   page. Same facts, other format: the twins are generated from the same data as the pages. Plain HTTP clients
   (curl, python-requests, …) are counted as agents but get HTML. Everyone else, search engines included, gets HTML.
2. **Counting agents next to people.** Every request is logged as one JSON line (`kind`: human, agent or mcp; `agent`;
   `path`; `country`) in Workers Logs: Cloudflare dashboard → Workers & Pages → `pq-council-edge` → Observability.
3. **MCP server at `https://pqcouncil.com/mcp`.** Stateless Streamable HTTP with JSON responses, no sign-in. Tools:

   | Tool | What it returns |
   |---|---|
   | `pq_summary` | What PQ Council measures, snapshot, headline figures, limits, how to cite |
   | `get_asset` | One CoinGecko top-100 asset: stage, score, plan and source, risks, what holders can do |
   | `list_assets` | Assets with stage and score, optionally by stage |
   | `find_institution` | Banks, insurers, networks, market infrastructure, neobanks, token issuers by name or country |
   | `compare` | One asset and one institution side by side |
   | `list_bridges` | Bridge signers, thresholds and schemes |

   Every result carries `snapshot`, `stale` and `cite_as` in `_meta`. The data comes from `/api/*.json`, cached for
   10 minutes. Add it to a client as a remote MCP server with the URL `https://pqcouncil.com/mcp`.

If anything in the worker throws, the request passes through to GitHub Pages unchanged.

## Deploy

`.github/workflows/edge-worker.yml` deploys on every push to `main` that changes `worker/`, and on demand. It needs:

- the `pqcouncil.com` DNS records **proxied** through Cloudflare (orange cloud), with SSL/TLS mode **Full**;
- repository secrets `CLOUDFLARE_API_TOKEN` (token template "Edit Cloudflare Workers", limited to the pqcouncil.com
  zone and the account) and `CLOUDFLARE_ACCOUNT_ID`.

Without the secrets the job skips the deploy with a notice. After the first deploy, set the route's fail mode to
**Fail open** (Workers & Pages → `pq-council-edge` → Settings → Domains & Routes): if the free limit of 100,000
requests a day is ever reached, requests then bypass the worker and reach the site, instead of a Cloudflare 1027 error.

## Test locally

```
cd worker && npx wrangler dev
curl -A ClaudeBot http://localhost:8787/crypto.html
curl -X POST http://localhost:8787/mcp -H 'content-type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```
