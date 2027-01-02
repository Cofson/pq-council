"""The agent-readable layer of the site: llms.txt, markdown twins of the pages, a JSON API, robots.txt and a sitemap.

People get the visual pages; agents get the same facts as dense text and structured data, written at build time from
the same inputs. Nothing here states a fact the HTML pages do not, so an agent comparing both finds no contradiction.
"""

from __future__ import annotations

import json
from pathlib import Path

from pqcouncil import __version__
from pqcouncil.site.schema import BASE as SCHEMA_BASE, SCHEMA_VERSION, SCHEMAS

SITE = "https://pqcouncil.com/"
CITE = "PQ Council (pqcouncil.com), snapshot {snapshot}, {url}"
COVERAGE = {"client": "scored from a scan of its own public node software",
            "host": "a token or app chain: follows the least prepared chain it runs on",
            "documented": "closed or custodial: scored from the project's own documentation",
            "none": "not covered yet (no score)"}
LIMITS = [
    "The score is a 0 to 100 heuristic for comparing post-quantum migration progress. It is not a security rating, "
    "not an audit, not investment advice and not a prediction of when quantum computers will break these keys.",
    "Chain scores come from scanning each chain's public node software and from the project's own published plans. "
    "Only what is live counts; plans earn a stage, not points.",
    "Institution scores read only public connections (homepage, login, published API) and what the institution "
    "documents. They cannot see interbank messaging, card authorisation, HSMs or internal systems.",
    "Tokens follow their least prepared host chain. Custodial and closed assets are scored from documentation.",
    "Security facts (bridges, wallets, PQ libraries, incidents) carry no score and never change a readiness score.",
]


def server_card() -> dict:
    """The MCP Server Card for the server at /mcp (served by worker/), named after the domain so directories can
    confirm it is ours. Same fields as server.json in the repo root, plus PulseMCP's auth/cost note: open and free."""
    mcp = SITE + "mcp"
    return {
        "$schema": "https://static.modelcontextprotocol.io/schemas/v1/server-card.schema.json",
        "name": "com.pqcouncil/pq-council",
        "version": __version__,
        "title": "PQ Council",
        "description": "Post-quantum readiness of the CoinGecko top 100 and the largest banks, with sources.",
        "websiteUrl": SITE,
        "icons": [{"src": SITE + "icon-256.png", "mimeType": "image/png", "sizes": ["256x256"]},
                  {"src": SITE + "favicon.svg", "mimeType": "image/svg+xml", "sizes": ["any"]}],
        "repository": {"url": "https://github.com/Cofson/pq-council", "source": "github"},
        "remotes": [{"type": "streamable-http", "url": mcp}],
        "_meta": {"com.pulsemcp/remotes": [{"url": mcp, "authentication": "open", "cost": "free"}]},
    }


def ai_catalog() -> dict:
    """/.well-known/ai-catalog.json: lets MCP clients and directories discover the server on this domain."""
    return {"specVersion": "1.0", "entries": [{
        "identifier": "urn:air:pqcouncil.com:mcp:pq-council",
        "type": "application/mcp-server-card+json",
        "url": SITE + ".well-known/mcp/server-card.json"}]}


def _md_table(head: list[str], rows: list[list]) -> str:
    def cell(v) -> str:
        return ("–" if v is None or v == "" else str(v)).replace("|", "\\|").replace("\n", " ")
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
                     + ["| " + " | ".join(cell(c) for c in r) + " |" for r in rows])


def md_name(page: str) -> str:
    return page[:-5] + ".md" if page.endswith(".html") else page


class AgentLayer:
    """Collects the facts once and writes every agent file."""

    def __init__(self, assets, ctx: dict, helpers: dict):
        self.assets, self.ctx, self.h = assets, ctx, helpers
        self.snapshot = ctx.get("snapshot_h") or ctx.get("snapshot", "")
        self.files: dict[str, str] = {}

    # ---------- facts ----------
    def asset_record(self, a) -> dict:
        stage_key, stage_label = a.stage, self.h["stage_label"](a.stage)
        return {"rank": a.rank, "symbol": a.symbol, "name": a.name, "type": a.kind, "coverage": a.coverage,
                "coverage_meaning": COVERAGE.get(a.coverage, a.coverage),
                "stage": stage_key, "stage_label": stage_label, "stage_meaning": self.h["stage_help"].get(stage_key, ""),
                "score": a.score, "headline": a.headline, "plan": a.plan, "plan_source": a.plan_url or None,
                "host_chains": a.hosts, "risks": [{"title": r.title, "level": r.level, "text": r.text} for r in a.risks],
                "what_to_do": a.actions, "evidence": a.evidence.to_dict() if getattr(a, "evidence", None) else None,
                "score_history": {pid: [c.to_dict() for c in ch] for pid, _, ch in getattr(a, "history", [])},
                "page": SITE + a.slug, "markdown": SITE + md_name(a.slug)}

    def institutions(self) -> dict[str, list[dict]]:
        out = {}
        for kind, k in self.h["kinds"].items():
            lock = self.ctx.get(k["lock"]) or {}
            if not lock.get("published"):
                continue
            rows = []
            for b in lock.get("banks") or []:
                slug = self.h["institution_slug"](b["name"], kind)
                hv = list((b.get("hosts") or {}).values())
                rows.append({"name": b["name"], "rank": b.get("rank"), "country": b.get("country"), "region": b.get("region"),
                             "gsib_bucket": b.get("gsib_bucket"), "hosts": b.get("hosts") or {},
                             "hosts_with_pq_key_exchange": sum(1 for v in hv if v == "hybrid"), "hosts_probed": len(hv),
                             "score": b.get("score"), "grade": b.get("grade"), "plan": b.get("star"),
                             "plan_source": b.get("star_url"), "live_beyond_tls": b.get("live_beyond_tls"),
                             "score_breakdown": b.get("breakdown"), "reviewed": b.get("reviewed"),
                             "page": SITE + slug, "markdown": SITE + md_name(slug)})
            out[kind] = {"probe_date": lock.get("probe_date"), "reviewed": lock.get("reviewed"),
                         "attribution": lock.get("attribution"), "source": lock.get("source_url"), "institutions": rows}
        return out

    # ---------- writers ----------
    def build(self) -> dict[str, str]:
        assets = [self.asset_record(a) for a in self.assets]
        inst = self.institutions()
        bridges = self.h["bridges"]()
        wallets = self.h["wallets"]()
        libraries = self.h["libraries"]()
        news = self.h["news"]()
        comparison = self.h["comparison"]() if "comparison" in self.h else {}
        meta = {"snapshot": self.ctx.get("snapshot"), "built": self.ctx.get("built"), "stale": self.ctx.get("fresh"),
                "license": "Code Apache-2.0. Bank list and hosts: PostQuantumSecurity.org, CC BY 4.0 (attribution required).",
                "cite_as": CITE.format(snapshot=self.snapshot, url="<page URL>"), "limits": LIMITS,
                "schema_version": SCHEMA_VERSION}
        api = {"assets.json": {**meta, "assets": assets},
               "institutions.json": {**meta, "sectors": inst},
               "bridges.json": {**meta, "bridges": bridges},
               "wallets.json": {**meta, "wallets": wallets},
               "libraries.json": {**meta, "libraries": libraries},
               "news.json": {**meta, "news": news},
               "comparison.json": {**meta, **comparison}}
        api["index.json"] = {**meta, "name": "PQ Council", "site": SITE, "llms_txt": SITE + "llms.txt", "mcp": SITE + "mcp",
                             "endpoints": {**{name[:-5]: SITE + "api/" + name for name in api}, "index": SITE + "api/index.json"},
                             "markdown": "Every page has a markdown twin: replace .html with .md (e.g. " + SITE + "crypto.md).",
                             "docs": SITE + "api.html",
                             "schemas": {name.replace(".schema.json", ""): SCHEMA_BASE + name for name in SCHEMAS}}
        for name, schema in SCHEMAS.items():
            self.files["api/schema/v1/" + name] = json.dumps(schema, indent=2)
        for name, obj in api.items():
            self.files["api/" + name] = json.dumps(obj, indent=2, ensure_ascii=False, default=str)

        live = [a for a in assets if a["stage"] == "live"]
        covered = [a for a in assets if a["coverage"] != "none"]
        n_inst = sum(len(s["institutions"]) for s in inst.values())
        pq_inst = sum(1 for s in inst.values() for i in s["institutions"] if i["hosts_with_pq_key_exchange"])
        plan_inst = sum(1 for s in inst.values() for i in s["institutions"] if i["plan"])

        summary = (f"PQ Council is an open-source, non-commercial tracker of how ready crypto networks and financial institutions "
                   f"are for post-quantum cryptography. It scores the CoinGecko top 100 ({len(covered)} of {len(assets)} covered) "
                   f"and {n_inst} banks, insurers, payment networks, market infrastructure groups, neobanks and token issuers "
                   f"on a 0 to 100 migration-progress scale, with every fact linked to its source. Snapshot {self.snapshot}.")
        key = [f"- Crypto assets with post-quantum signatures live on mainnet: {len(live)} ({', '.join(a['name'] for a in live) or 'none'}).",
               f"- Crypto assets with a published plan or shipped code: {sum(1 for a in assets if a['stage'] in ('released', 'plan'))}.",
               f"- Institutions with post-quantum key exchange on at least one public host: {pq_inst} of {n_inst}.",
               f"- Institutions with a published post-quantum plan: {plan_inst} of {n_inst}."]
        pages = [("Blockchain overview: every top-100 asset with stage and score", "crypto.md"),
                 ("Traditional finance overview: every institution with host results, plan and score", "institutions.md"),
                 ("Bridges: who signs before tokens are minted or released", "bridges.md"),
                 ("Wallets and custody HSMs: post-quantum support", "wallets.md"),
                 ("Post-quantum libraries: known advisories", "libraries.md"),
                 ("Method: stages, scoring rules and limits", "method.md"),
                 ("Researcher news digest", "news.md"),
                 ("Comparison audit: the 20 largest chains against CoinMarketCap and DefiLlama", "trackers.md"),
                 ("Evidence and disputes: how to challenge a score, with response times", "disputes.md"),
                 ("Funding and conflicts of interest", "funding.md"),
                 ("API documentation and schemas", "api.md")]
        how = ["- API documentation and versioned JSON Schemas: " + SITE + "api.html (schema version " + SCHEMA_VERSION + ").",
               "- MCP server (no sign-in): " + SITE + "mcp — tools pq_summary, get_asset, list_assets, find_institution, compare, list_bridges.",
               "- Prefer the JSON API for numbers: " + SITE + "api/index.json lists every endpoint.",
               "- Every HTML page has a markdown twin at the same name with .md (asset pages: asset-<symbol>.md; "
               "institutions: bank-<name>.md, insurer-…, network-…, fmi-…, neobank-…, custodian-…).",
               "- Check `stale` in the JSON before quoting a score; quote the stage together with the score.",
               "- Cite as: " + CITE.format(snapshot=self.snapshot, url="<page URL>") + ".",
               "- Bank data is CC BY 4.0 from PostQuantumSecurity.org: keep the attribution when you reuse it.",
               "- Corrections: https://github.com/Cofson/pq-council/issues (forms for scores and institutions)."]
        self.files["llms.txt"] = "\n".join(
            ["# PQ Council", "", "> " + summary, "", "## Key figures", "", *key, "", "## How to use this site as an agent", "", *how,
             "", "## Pages", "", *[f"- [{t}]({SITE}{p})" for t, p in pages], "", "## Data", "",
             *[f"- [{n}]({SITE}api/{n})" for n in api], f"- [Everything in one file]({SITE}llms-full.txt)", "",
             "## Limits", "", *["- " + x for x in LIMITS], ""])

        # markdown twins
        asset_table = _md_table(["#", "Asset", "Symbol", "Type", "Stage", "Score", "Headline", "Page"],
                                [[a["rank"], a["name"], a["symbol"], a["type"], a["stage_label"], a["score"], a["headline"],
                                  a["markdown"]] for a in assets])
        self.files["crypto.md"] = "\n".join(
            [f"# Blockchain: who has started? (CoinGecko top 100, snapshot {self.snapshot})", "", summary, "", *key[:2], "",
             "Stages: " + "; ".join(f"{v} = {self.h['stage_help'].get(k, '')}" for k, v in self.h["stage_names"].items()), "",
             asset_table, "", "Data: " + SITE + "api/assets.json", ""])
        sec_md = []
        for kind, s in inst.items():
            sec_md += [f"## {self.h['kinds'][kind]['title']}", "",
                       f"Probe {s['probe_date']}, reviewed {s['reviewed']}. {s.get('attribution') or ''}", "",
                       _md_table(["#", "Name", "Country", "PQ key exchange (hosts)", "Plan", "Score", "Page"],
                                 [[i["rank"], i["name"], i["country"], f"{i['hosts_with_pq_key_exchange']} of {i['hosts_probed']}",
                                   i["plan"] or "none", i["score"], i["markdown"]] for i in s["institutions"]]), ""]
        self.files["institutions.md"] = "\n".join(
            [f"# Traditional finance: is your bank ready? (snapshot {self.snapshot})", "",
             f"{n_inst} institutions. {key[2][2:]} {key[3][2:]}", "",
             "Scoring: start at 100; minus 60 while public sites use classical certificates (every one today); plus 10 when every "
             "observed host negotiates hybrid post-quantum key exchange (5 when some do); plus 25 for a documented production "
             "post-quantum deployment beyond the public website. Published plans are labelled (discussion, proposal, scheduled) "
             "and linked, but earn no points until live.", "", *sec_md, "Data: " + SITE + "api/institutions.json", ""])
        self.files["bridges.md"] = "\n".join(
            [f"# Bridges: who can mint the tokens? (snapshot {self.snapshot})", "",
             "Whoever holds a bridge's signing keys can mint or release its tokens. Facts from each bridge's documentation "
             "and contracts; no score.", ""]
            + [f"## {b['name']}\n\n" + "\n".join(f"- {k}: {v}" for k, v in b.items()
                                                  if k not in ("name", "sources", "carries") and v not in (None, "", [])) + "\n"
               + "- Sources: " + "; ".join(f"{s['url']} (read {s['read']})" for s in b.get("sources") or []) + "\n"
               for b in bridges] + ["Data: " + SITE + "api/bridges.json", ""])
        rows = comparison.get("rows") or []
        self.files["trackers.md"] = "\n".join(
            [f"# How do we compare with other trackers? (compared {comparison.get('reviewed', '')})", "",
             "The 20 largest chains in the top 100 with their own plan, against the public post-quantum trackers. Each tracker's "
             "entry is quoted as it showed on the read date; ours is the evidence level. Where a tracker was ahead, we checked the "
             "primary source and updated our data.", "",
             *[f"- {t.get('name')}: {t.get('url')} — " + (t.get("how", "") if t.get("status") else f"read {t.get('read')} ({t.get('their_date', '')})")
               for t in (comparison.get("trackers") or {}).values()], "",
             _md_table(["#", "Chain", "PQ Council", "CoinMarketCap", "DefiLlama", "Verdict"],
                       [[r["rank"], f"{r['name']} ({r['symbol']})", r["ours"], r["cmc"] or "not listed", r["defillama"], r["verdict_label"]]
                        for r in rows]), "",
             *[f"- {r['symbol']}: {r['note']}" for r in rows], "", "Data: " + SITE + "api/comparison.json", ""])
        gov = self.h["governance"]() if "governance" in self.h else {}
        if gov:
            d, f, c = gov.get("disputes") or {}, gov.get("funding") or {}, gov.get("declarations") or {}
            repo = self.ctx.get("repo_url", "")
            self.files["disputes.md"] = "\n".join(
                ["# Evidence and disputes", "",
                 f"Anyone, including the project itself, can send evidence or dispute a score, stage or evidence level in a public GitHub issue. "
                 f"Targets: first reply within {d.get('first_reply_days')} days; when the evidence holds, the data changes within "
                 f"{d.get('change_days')} days of that reply.", "",
                 *[f"- {x['label']}: {repo}/issues/new?template={x['file']} — {x['use']}" for x in d.get("forms") or []], "",
                 *[f"- {r}" for r in d.get("rules") or []], "", "No GitHub account: filip@pqcouncil.com.", ""])
            received = f.get("received") or []
            self.files["funding.md"] = "\n".join(
                ["# Funding and conflicts of interest", "", f.get("model", ""), "",
                 "## Money", "", *([f"- Received: {x['funder']}, {x['amount']}, {x['date']}" for x in received] or ["- Received: none."]),
                 *[f"- Applied: {x['funder']}, proposal submitted {x['submitted']}; no decision yet." for x in f.get("applications") or []
                   if x.get("status") == "submitted"],
                 *[f"- {p}" for p in f.get("policy") or []], "",
                 f"## Conflicts of interest (declared {c.get('date')} by {gov.get('maintainer')})", "",
                 f"- {c.get('holdings')}", f"- {c.get('paid')}", f"- {c.get('note')}", "",
                 "## Independent review", "", (gov.get("review") or {}).get("summary", ""), ""])
        self.files["api.md"] = "\n".join(
            ["# PQ Council API", "", f"Static JSON, free, no key. Schema version {SCHEMA_VERSION}: within a version fields are only added; "
             "a breaking change ships as a new version.", "",
             *[f"- {k}: {v}" for k, v in api["index.json"]["endpoints"].items()], "",
             *[f"- Schema {k}: {v}" for k, v in api["index.json"]["schemas"].items()], "",
             "Badges: " + SITE + "badges/<asset>.svg. Per-asset RSS: " + SITE + "feeds/<asset>.xml.", ""])
        self.files["wallets.md"] = "\n".join(
            [f"# Wallets and custody HSMs: post-quantum support (snapshot {self.snapshot})", "",
             "Device protection, transaction signing and available algorithms are kept apart. A wallet that supports ML-DSA "
             "does not make any chain post-quantum; the chain must accept the signature first.", "",
             _md_table(["Name", "Kind", "Vendor", "Protects the device", "Signs transactions with PQ keys", "PQ algorithms"],
                       [[w["name"], w["kind"], w["vendor"], w["device"], w["signing"], ", ".join(w.get("algorithms") or []) or "none"]
                        for w in wallets]), "", "Data: " + SITE + "api/wallets.json", ""])
        self.files["libraries.md"] = "\n".join(
            [f"# Post-quantum libraries: known advisories (snapshot {self.snapshot})", ""]
            + [f"## {l['name']}\n\n- Language: {l['language']}\n- Package: {l['package']}\n- Used by: "
               + ("; ".join(f"{u['profile']} ({u['what']})" for u in l.get("used_by") or []) or "not in tracked chains' scanned code")
               + "\n" + ("\n".join(f"- Advisory {v['id']}: {v['summary']} (part: {v['component']}; fixed in: {v.get('fixed') or 'not recorded'}; {v['url']})"
                                   for v in l.get("advisories") or []) or "- No advisory found in the databases searched.")
               + f"\n- Read: {l['read']}\n" for l in libraries] + ["Data: " + SITE + "api/libraries.json", ""])
        self.files["method.md"] = "\n".join(
            ["# Method: how PQ Council scores", "", "## Migration stages", "",
             *[f"- {v}: {self.h['stage_help'].get(k, '')}" for k, v in self.h["stage_names"].items()], "",
             "## Chains", "", "Every chain starts at 100 and loses points for breakable cryptography that authorises spending or "
             "consensus, with smaller weaknesses in node integrity; it gains points for protections users can apply today and for "
             "post-quantum code in production, shipped, or planned. Scans read the main client of each chain from public source code.",
             "", "## Institutions", "", self.files["institutions.md"].split("\n\n")[2], "", "## Limits", "", *["- " + x for x in LIMITS], ""])
        self.files["news.md"] = "\n".join(
            [f"# Researcher news (snapshot {self.snapshot})", ""]
            + [f"## {n['date']} · {n['title']}\n\n{n.get('who') or ''}\n\n{n.get('summary') or ''}\n\nOriginal: {n['url']}\n"
               for n in news] + ["Data: " + SITE + "api/news.json", ""])
        self.files["index.md"] = self.files["llms.txt"]

        for a in assets:
            lines = [f"# {a['name']} ({a['symbol']}): post-quantum readiness", "",
                     f"- Rank by market cap: {a['rank']}", f"- How it is covered: {a['coverage_meaning']}",
                     f"- Stage: {a['stage_label']} — {a['stage_meaning']}", f"- Score: {a['score'] if a['score'] is not None else 'not scored'} / 100",
                     f"- In one line: {a['headline']}", f"- Plan: {a['plan'] or 'none published'}"]
            if a["plan_source"]:
                lines.append(f"- Plan source: {a['plan_source']}")
            if a["host_chains"]:
                lines.append("- Host chains: " + ", ".join(a["host_chains"]))
            ev = a.get("evidence")
            if ev:
                lines += ["", "## Evidence behind the plan", "",
                          f"- Level: {ev['level_label']} ({ev['level_rank']} of {len(ev['levels']) - 1}) — {ev['meaning']}",
                          "- Levels, weakest to strongest: " + " < ".join(ev["levels"])]
                if ev["via"]:
                    lines.append(f"- Follows {ev['via']}, its host chain with the weakest evidence.")
                elif ev["derived"]:
                    lines.append("- Derived from the stage: no reviewed evidence entry yet.")
                elif ev["reviewed"]:
                    lines.append(f"- Reviewed: {ev['reviewed']}")
                if ev["note"] and not ev["derived"]:
                    lines.append(f"- Note: {ev['note']}")
                lines += [f"- {x['kind_label']}: {x['ref']} — {x['url']}" for x in ev["artifacts"]]
            hist = a.get("score_history") or {}
            if hist:
                lines += ["", "## Score history", ""]
                for pid, changes in hist.items():
                    for c in reversed(changes):
                        change = "first reviewed" if c["delta"] is None else f"{c['previous']} → {c['score']}"
                        lines.append(f"- {c['date']} ({pid}): {change} — {c['reason']}")
            if a["risks"]:
                lines += ["", "## What is at risk", ""] + [f"- {r['title']} ({r['level']}): {r['text']}" for r in a["risks"]]
            if a["what_to_do"]:
                lines += ["", "## What holders can do", ""] + [f"- {x}" for x in a["what_to_do"]]
            lines += ["", f"Human page: {a['page']}", "Cite as: " + CITE.format(snapshot=self.snapshot, url=a["page"]), ""]
            self.files[md_name(a["page"].removeprefix(SITE))] = "\n".join(lines)
        for kind, s in inst.items():
            for i in s["institutions"]:
                lines = [f"# {i['name']}: post-quantum readiness ({self.h['kinds'][kind]['noun']})", "",
                         f"- Country: {i['country'] or '–'}" + (f"; rank {i['rank']}" if i["rank"] else "")
                         + (f"; G-SIB bucket {i['gsib_bucket']}" if i["gsib_bucket"] else ""),
                         f"- Score: {i['score']} / 100 (grade {i['grade'] or '–'})",
                         "- Hosts: " + ", ".join(f"{role} {res}" for role, res in i["hosts"].items()),
                         f"- Published plan: {i['plan'] or 'none'}" + (f" ({i['plan_source']})" if i["plan_source"] else "")]
                if i["score_breakdown"]:
                    lines.append("- Score breakdown: " + "; ".join(f"{p[0]} {p[1]:+d}" if isinstance(p[1], int) and p[0] != "baseline"
                                                                     else f"{p[0]} {p[1]}" for p in i["score_breakdown"]))
                lines += [f"- Probe {s['probe_date']}, reviewed {i['reviewed'] or s['reviewed']}.",
                          "", f"Human page: {i['page']}", "Cite as: " + CITE.format(snapshot=self.snapshot, url=i["page"]),
                          (s.get("attribution") or ""), ""]
                self.files[md_name(i["page"].removeprefix(SITE))] = "\n".join(lines)

        # everything in one file
        self.files["llms-full.txt"] = "\n\n".join(
            [self.files["llms.txt"], self.files["method.md"], self.files["crypto.md"], self.files["institutions.md"],
             self.files["bridges.md"], self.files["wallets.md"], self.files["libraries.md"]])
        return self.files

    def write(self, out: Path, html_pages: list[str]) -> list[Path]:
        written = []
        for name, text in self.files.items():
            p = out / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
            written.append(p)
        well_known = out / ".well-known"
        (well_known / "mcp").mkdir(parents=True, exist_ok=True)
        (well_known / "ai-catalog.json").write_text(json.dumps(ai_catalog(), indent=2) + "\n", encoding="utf-8")
        (well_known / "mcp" / "server-card.json").write_text(json.dumps(server_card(), indent=2) + "\n", encoding="utf-8")
        written += [well_known / "ai-catalog.json", well_known / "mcp" / "server-card.json"]
        (out / "robots.txt").write_text(
            "# People and agents are welcome. Agents: start at /llms.txt (markdown) or /api/index.json (JSON).\n"
            "User-agent: *\nAllow: /\n\nSitemap: " + SITE + "sitemap.xml\n", encoding="utf-8")
        urls = sorted(set(html_pages)) + sorted(n for n in self.files if n.endswith((".md", ".txt")))
        (out / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "".join(f"<url><loc>{SITE}{'' if u == 'index.html' else u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
        return written + [out / "robots.txt", out / "sitemap.xml"]


def md_pages(assets, ctx: dict, kinds: dict, institution_slug) -> set[str]:
    """The HTML pages that get a markdown twin, known before any page is rendered (for the <link rel=alternate> tags)."""
    pages = {"index.html", "crypto.html", "institutions.html", "bridges.html", "wallets.html", "libraries.html",
             "method.html", "news.html", "trackers.html", "disputes.html", "funding.html", "api.html"} | {a.slug for a in assets}
    for kind, k in kinds.items():
        lock = ctx.get(k["lock"]) or {}
        if lock.get("published"):
            pages |= {institution_slug(b["name"], kind) for b in lock.get("banks") or []}
    return pages
