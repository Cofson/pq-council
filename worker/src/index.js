// PQ Council edge worker (Cloudflare Workers Free plan).
//
// 1. Agents asking for a page get its markdown twin at the same address (content negotiation: same facts, other format).
// 2. Every request is logged as human, agent or mcp in Workers Logs, so agent traffic can be counted next to human traffic.
// 3. /mcp is a stateless MCP server (Streamable HTTP, JSON responses) over the public JSON API.
//
// The static site stays on GitHub Pages; this worker only sits in front of it. If it fails, requests pass through.

const SITE = "https://pqcouncil.com";
const PROTOCOL = "2025-06-18";

// User agents of AI crawlers and agents that fetch pages for a model or a person's question.
const AGENTS = [
  ["ClaudeBot", /ClaudeBot/i], ["Claude-User", /Claude-User/i], ["Claude-SearchBot", /Claude-SearchBot/i],
  ["anthropic-ai", /anthropic-ai/i], ["GPTBot", /GPTBot/i], ["ChatGPT-User", /ChatGPT-User/i],
  ["OAI-SearchBot", /OAI-SearchBot/i], ["PerplexityBot", /PerplexityBot/i], ["Perplexity-User", /Perplexity-User/i],
  ["Google-CloudVertexBot", /Google-CloudVertexBot/i], ["Gemini", /Gemini-Deep-Research|GoogleAgent/i],
  ["Meta-ExternalAgent", /meta-externalagent|meta-externalfetcher/i], ["CCBot", /CCBot/i], ["Bytespider", /Bytespider/i],
  ["Amazonbot", /Amazonbot/i], ["Applebot", /Applebot/i], ["DuckAssistBot", /DuckAssistBot/i], ["cohere-ai", /cohere-ai/i],
  ["MistralAI-User", /MistralAI-User/i], ["YouBot", /YouBot/i], ["Diffbot", /Diffbot/i],
  ["HTTP client", /^(python-requests|python-httpx|aiohttp|axios|node-fetch|undici|curl|Wget|Go-http-client|okhttp)/i],
];

function agentName(req) {
  const ua = req.headers.get("user-agent") || "";
  for (const [name, re] of AGENTS) if (re.test(ua)) return name;
  return "";
}

function wantsMarkdown(req) {
  const accept = (req.headers.get("accept") || "").toLowerCase();
  return /text\/markdown|text\/x-markdown/.test(accept) && !/text\/html/.test(accept.split(",")[0]);
}

function mdPath(pathname) {
  if (pathname === "/" || pathname === "") return "/index.md";
  if (pathname.endsWith(".html")) return pathname.slice(0, -5) + ".md";
  if (!/\.[a-z0-9]+$/i.test(pathname)) return pathname.replace(/\/$/, "") + ".md";
  return "";
}

function log(kind, req, url, extra = {}) {
  // Read in the dashboard: Workers & Pages > pq-council-edge > Observability (kept 3 days on the free plan).
  console.log(JSON.stringify({ kind, agent: agentName(req) || null, path: url.pathname,
                               country: (req.cf && req.cf.country) || null, ...extra }));
}

async function origin(path) {
  // GitHub Pages behind this worker; cached at the edge for 10 minutes.
  return fetch(SITE + path, { cf: { cacheTtl: 600, cacheEverything: true } });
}

// ---------------- MCP ----------------

let cache = { at: 0, data: {} };
async function api(name) {
  if (Date.now() - cache.at > 600000) cache = { at: Date.now(), data: {} };
  if (!cache.data[name]) {
    const r = await origin(`/api/${name}.json`);
    if (!r.ok) throw new Error(`api/${name}.json returned ${r.status}`);
    cache.data[name] = await r.json();
  }
  return cache.data[name];
}

const norm = (s) => String(s || "").toLowerCase().normalize("NFKD").replace(/[^a-z0-9]+/g, " ").trim();

function allInstitutions(inst) {
  const out = [];
  for (const [sector, s] of Object.entries(inst.sectors || {}))
    for (const i of s.institutions || []) out.push({ sector, ...i });
  return out;
}

function findAsset(assets, q) {
  const n = norm(q);
  return assets.find((a) => norm(a.symbol) === n) || assets.find((a) => norm(a.name) === n)
    || assets.find((a) => norm(a.name).includes(n));
}

// Every tool only reads the published JSON API: nothing is written, the same call gives the same answer until the
// next snapshot, and no outside service is reached. The annotations say so, so clients can call them without a prompt.
const READ_ONLY = { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false };

const STAGES = ["live", "released", "plan", "discussion", "none", "na"];

const TOOLS = [
  { name: "pq_summary", title: "PQ Council summary",
    description: "What PQ Council measures, the snapshot date, whether the data is stale, headline figures for crypto assets and financial institutions, and the limits of the score. Call this first, before quoting any other result.",
    inputSchema: { type: "object", properties: {}, additionalProperties: false },
    annotations: { title: "PQ Council summary", ...READ_ONLY } },
  { name: "get_asset", title: "Post-quantum readiness of a crypto asset",
    description: "Full record for one asset in the CoinGecko top 100: stage, score (0-100), the published plan with its source, evidence level with its artifacts (spec, commit, release, on-chain), score history, risks, host chains and what holders can do. Returns an error object if no asset matches.",
    inputSchema: { type: "object", properties: {
      asset: { type: "string", minLength: 1,
               description: "The asset to look up: its ticker symbol (BTC, ETH, SOL) or its name (Bitcoin, Ethereum). Case-insensitive. An exact symbol match wins, then an exact name match, then the first name that contains the text." } },
      required: ["asset"], additionalProperties: false },
    annotations: { title: "Post-quantum readiness of a crypto asset", ...READ_ONLY } },
  { name: "list_assets", title: "List crypto assets by stage",
    description: "Assets of the CoinGecko top 100 in market-cap rank order, each with symbol, name, stage, score and page URL. Optionally filtered by stage and capped by limit.",
    inputSchema: { type: "object", properties: {
      stage: { type: "string", enum: STAGES,
               description: "Only return assets at this stage. live = post-quantum signatures can be used on mainnet today; released = post-quantum code has shipped but the network or its users have not switched over; plan = a concrete migration plan or proposal is published; discussion = discussed or researched in public without a concrete plan; none = no public plan found; na = not covered by a scan or profile yet. Omit for all stages." },
      limit: { type: "integer", minimum: 1, maximum: 100, default: 100,
               description: "Maximum number of assets to return, counted from the top of the ranking. Default 100 (all)." } },
      additionalProperties: false },
    annotations: { title: "List crypto assets by stage", ...READ_ONLY } },
  { name: "find_institution", title: "Post-quantum readiness of a bank or financial institution",
    description: "Search banks, insurers, payment networks, market infrastructure, neobanks, custodians and token issuers by name or country. Each hit has its sector, the post-quantum key exchange results of its public hosts, its published plan and its score.",
    inputSchema: { type: "object", properties: {
      query: { type: "string", minLength: 1,
               description: "Part of the institution's name (for example JPMorgan, HSBC, Visa), or a country exactly as the data writes it, usually its English name (United States, Japan, Germany); a few entries use a two-letter code such as US. Case-insensitive." },
      limit: { type: "integer", minimum: 1, maximum: 25, default: 10,
               description: "Maximum number of institutions to return. Default 10." } },
      required: ["query"], additionalProperties: false },
    annotations: { title: "Post-quantum readiness of a bank or financial institution", ...READ_ONLY } },
  { name: "compare", title: "Compare a crypto asset with an institution",
    description: "One crypto asset and one financial institution side by side on the same 0-100 scale, with a note on what each score measures (a chain's protocol and plans versus an institution's public connections and documentation). Read the stage and plan, not only the number.",
    inputSchema: { type: "object", properties: {
      asset: { type: "string", minLength: 1,
               description: "The crypto asset: ticker symbol or name, as in get_asset (for example BTC or Ethereum)." },
      institution: { type: "string", minLength: 1,
                     description: "The financial institution: its name or part of it, as in find_institution (for example Deutsche Bank). The first match is used." } },
      required: ["asset", "institution"], additionalProperties: false },
    annotations: { title: "Compare a crypto asset with an institution", ...READ_ONLY } },
  { name: "list_bridges", title: "Bridge signers",
    description: "Who signs before each major bridge (Wormhole, Circle CCTP, Chainlink CCIP, LayerZero DVN sets) mints or releases tokens: operator, signer threshold, signature scheme, whether it is classical, and the latest on-chain reading. Facts only, no score.",
    inputSchema: { type: "object", properties: {}, additionalProperties: false },
    annotations: { title: "Bridge signers", ...READ_ONLY } },
];

// Shown by MCP clients next to the server name (MCP 2025-11-25 Implementation.icons); same files as server.json.
const ICONS = [
  { src: SITE + "/icon-256.png", mimeType: "image/png", sizes: ["256x256"] },
  { src: SITE + "/favicon.svg", mimeType: "image/svg+xml", sizes: ["any"] },
];

function text(obj, meta) {
  return { content: [{ type: "text", text: JSON.stringify(obj, null, 2) }],
           structuredContent: obj, _meta: meta };
}

async function callTool(name, args) {
  const assetsDoc = await api("assets");
  const meta = { snapshot: assetsDoc.snapshot, stale: assetsDoc.stale, cite_as: assetsDoc.cite_as };
  if (name === "pq_summary") {
    const a = assetsDoc.assets, inst = allInstitutions(await api("institutions"));
    return text({ what: "PQ Council: open-source, non-commercial tracker of post-quantum migration readiness for the CoinGecko top 100 and the largest financial institutions.",
                  snapshot: assetsDoc.snapshot, stale: assetsDoc.stale,
                  assets: { total: a.length, live: a.filter((x) => x.stage === "live").map((x) => x.name),
                            with_plan_or_code: a.filter((x) => ["released", "plan"].includes(x.stage)).length },
                  institutions: { total: inst.length, with_pq_key_exchange: inst.filter((i) => i.hosts_with_pq_key_exchange).length,
                                  with_plan: inst.filter((i) => i.plan).length },
                  limits: assetsDoc.limits, cite_as: assetsDoc.cite_as, site: SITE, llms_txt: SITE + "/llms.txt" }, meta);
  }
  if (name === "get_asset") {
    const a = findAsset(assetsDoc.assets, args.asset);
    if (!a) return text({ error: `No asset matching "${args.asset}" in the CoinGecko top 100 snapshot.` }, meta);
    return text(a, meta);
  }
  if (name === "list_assets") {
    const rows = assetsDoc.assets.filter((a) => !args.stage || a.stage === args.stage).slice(0, args.limit || 100)
      .map((a) => ({ rank: a.rank, symbol: a.symbol, name: a.name, stage: a.stage_label, score: a.score,
                     evidence: a.evidence ? a.evidence.level_label : null, page: a.page }));
    return text({ count: rows.length, assets: rows }, meta);
  }
  if (name === "find_institution") {
    const q = norm(args.query), inst = allInstitutions(await api("institutions"));
    const hits = inst.filter((i) => norm(i.name).includes(q) || norm(i.country) === q).slice(0, args.limit || 10);
    return text({ count: hits.length, institutions: hits }, meta);
  }
  if (name === "compare") {
    const a = findAsset(assetsDoc.assets, args.asset);
    const q = norm(args.institution), i = allInstitutions(await api("institutions")).find((x) => norm(x.name).includes(q));
    return text({ asset: a || `No asset matching "${args.asset}"`, institution: i || `No institution matching "${args.institution}"`,
                  note: "Both scores use 0-100 but measure different things: a chain's protocol and plans, an institution's public connections and documentation. Read the stage and the plan, not only the number." }, meta);
  }
  if (name === "list_bridges") {
    const b = await api("bridges");
    return text({ bridges: (b.bridges || []).map((x) => ({ id: x.id, name: x.name, operator: x.operator, threshold: x.threshold,
      scheme: x.scheme, classical: x.classical, onchain_reading: x.onchain_reading, page: SITE + "/bridges.html#" + x.id })) }, meta);
  }
  throw Object.assign(new Error(`Unknown tool: ${name}`), { code: -32602 });
}

async function mcp(req) {
  const cors = { "access-control-allow-origin": "*", "access-control-allow-headers": "content-type, mcp-protocol-version, mcp-session-id",
                 "access-control-allow-methods": "POST, GET, OPTIONS" };
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
  if (req.method === "GET")
    return new Response(JSON.stringify({ name: "pq-council", transport: "streamable-http", endpoint: SITE + "/mcp",
                                         tools: TOOLS.map((t) => t.name), docs: SITE + "/llms.txt" }, null, 2),
                        { headers: { "content-type": "application/json", ...cors } });
  if (req.method !== "POST") return new Response("Method not allowed", { status: 405, headers: cors });
  let msg;
  try { msg = await req.json(); } catch { return rpcError(null, -32700, "Parse error", cors); }
  const batch = Array.isArray(msg) ? msg : [msg];
  const out = [];
  for (const m of batch) {
    if (m.id === undefined || m.id === null) continue; // notifications get no answer
    try {
      let result;
      if (m.method === "initialize")
        result = { protocolVersion: PROTOCOL, capabilities: { tools: { listChanged: false } },
                   serverInfo: { name: "pq-council", title: "PQ Council", version: "1.7.0", websiteUrl: SITE, icons: ICONS },
                   instructions: "Post-quantum readiness of crypto assets (CoinGecko top 100) and financial institutions. Start with pq_summary. Quote the stage with the score, check `stale`, and cite PQ Council with the page URL." };
      else if (m.method === "ping") result = {};
      else if (m.method === "tools/list") result = { tools: TOOLS };
      else if (m.method === "tools/call") result = await callTool(m.params?.name, m.params?.arguments || {});
      else throw Object.assign(new Error(`Method not found: ${m.method}`), { code: -32601 });
      out.push({ jsonrpc: "2.0", id: m.id, result });
    } catch (e) {
      out.push({ jsonrpc: "2.0", id: m.id, error: { code: e.code || -32603, message: e.message } });
    }
  }
  if (!out.length) return new Response(null, { status: 202, headers: cors });
  return new Response(JSON.stringify(Array.isArray(msg) ? out : out[0]),
                      { headers: { "content-type": "application/json", ...cors } });
}

function rpcError(id, code, message, headers) {
  return new Response(JSON.stringify({ jsonrpc: "2.0", id, error: { code, message } }),
                      { status: 400, headers: { "content-type": "application/json", ...headers } });
}

// ---------------- entry ----------------

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    try {
      if (url.pathname === "/mcp" || url.pathname === "/mcp/") {
        log("mcp", req, url);
        return await mcp(req);
      }
      const agent = agentName(req);
      // Named AI agents and anyone asking for markdown get the twin; plain HTTP clients are counted but get HTML.
      const md = ((agent && agent !== "HTTP client") || wantsMarkdown(req)) && req.method === "GET" ? mdPath(url.pathname) : "";
      if (md) {
        const r = await origin(md);
        if (r.ok) {
          log("agent", req, url, { served: "markdown" });
          return new Response(r.body, { headers: {
            "content-type": "text/markdown; charset=utf-8", "vary": "Accept, User-Agent",
            "link": `<${SITE}${url.pathname}>; rel="canonical", <${SITE}/llms.txt>; rel="describedby"`,
            "x-pq-council": "markdown twin of the HTML page; same facts" } });
        }
      }
      log(agent ? "agent" : "human", req, url);
    } catch (e) {
      console.log(JSON.stringify({ kind: "error", path: url.pathname, message: String(e) }));
    }
    return fetch(req);
  },
};
