"""Build the static dashboard. Pure standard library: every value is escaped."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from html import escape
from importlib import resources
from pathlib import Path

import yaml

from pqcouncil.catalog import Profile, load_profiles, split_ref
from pqcouncil.documented import load_documented, reviewed as documented_reviewed
from pqcouncil.exposure import load_exposure
from pqcouncil.playbook import STATUS_LABELS, advice, chain_problems, load_playbook

REPO_URL = "https://github.com/Cofson/pq-council"
X_URL = "https://x.com/pqcouncil"

# Migration stage shown to readers, from the profile's migration_plan.status.
STAGES = {
    "activated": ("live", "Live on mainnet"),
    "scheduled": ("released", "Released, adoption pending"),
    "proposal": ("plan", "Plan announced"),
    "discussion": ("discussion", "Discussion only"),
    "none": ("none", "Nothing public"),
}
STAGE_ORDER = ["live", "released", "plan", "discussion", "none"]
STAGE_HELP = {
    "live": "Post-quantum signatures can be used on mainnet today. Other parts of the protocol may still be classical.",
    "released": "Post-quantum code has shipped in the software, but the network or its users have not switched over yet.",
    "plan": "The project has published a concrete migration plan or proposal. Nothing post-quantum is live yet.",
    "discussion": "The topic is being discussed or researched in public, without a concrete plan.",
    "none": "No public post-quantum plan was found.",
}

from pqcouncil.batch import HOST_COINS, HOST_NAMES, HOST_PROFILES  # noqa: E402
from pqcouncil.evidence import LABELS as EV_LABELS, LEVELS as EV_LEVELS, MEANING as EV_MEANING, Evidence  # noqa: E402
from pqcouncil import freshness as fresh_data, history as score_history  # noqa: E402
from pqcouncil.evidence import from_stage as ev_from_stage, reviewed_entry as ev_reviewed, weakest as ev_weakest  # noqa: E402

DOCUMENTED = load_documented()

KIND_LABELS = {
    "client": "Layer 1", "fork": "Layer 1", "l2": "Layer 2", "token": "Token", "rwa": "Tokenized real-world asset",
    "custodial": "Exchange token", "closed": "Chain with closed-source node", "unknown": "Not yet classified",
}

# Which protocol layers put funds or consensus at risk, and how to say so.
LEVELS = {"consensus": "High", "wallet": "High", "node-integrity": "Medium", "p2p-transport": "Low", "rpc-api": "Low"}
LEVEL_RANK = {"High": 0, "Medium": 1, "Low": 2}
PRODUCTION_SKIP = {"test", "bench", "example", "vendored-crypto-library"}

DISCLAIMER = ("A heuristic for comparing post-quantum migration progress. It is not a security rating, not an audit, "
              "not investment advice, and not a prediction of when quantum computers will break these keys.")
COINGECKO_ATTRIBUTION = 'Crypto ranking <a href="https://www.coingecko.com/">powered by CoinGecko</a>.'
ETHERSCAN_ATTRIBUTION = 'Role registries on Ethereum: <a href="https://etherscan.io/">Powered by Etherscan.io APIs</a>.'
FOOTER_NOTICE = ("Not affiliated with, sponsored or endorsed by any company or project listed; "
                 "names and marks belong to their owners.")


@dataclass
class Risk:
    title: str
    level: str
    text: str
    derived: bool = False


@dataclass
class HostInfo:
    key: str
    name: str
    stage: str
    score: int | None
    plan: str
    plan_url: str = ""
    page: str = ""       # asset page on this site, when the host has a top-100 coin
    report: str = ""     # profile id of the chain report otherwise


@dataclass
class Asset:
    rank: int
    symbol: str
    name: str
    kind: str
    coverage: str
    stage: str  # key into STAGE_ORDER, or "na" when not covered
    score: int | None
    headline: str
    plan: str
    plan_url: str = ""
    hosts: list[str] = field(default_factory=list)
    note: str = ""
    profiles: list[Profile] = field(default_factory=list)
    chain_reports: list[dict] = field(default_factory=list)
    issuer: dict | None = None
    actions: list[str] = field(default_factory=list)
    risks: list[Risk] = field(default_factory=list)
    planned_profile: str = ""
    host_infos: list[HostInfo] = field(default_factory=list)
    cg_id: str = ""  # CoinGecko id, used for the page name when the symbol has no ASCII letters
    evidence: Evidence | None = None  # P1: how strong the proof behind the migration plan is
    history: list = field(default_factory=list)  # P4: [(profile id, project, [history.Change])] for scanned chains

    @property
    def slug(self) -> str:
        base = re.sub(r"[^a-z0-9]+", "-", self.symbol.lower()).strip("-")
        if not base:  # e.g. 币安人生: fall back to the CoinGecko id, then to the rank
            base = re.sub(r"[^a-z0-9]+", "-", self.cg_id.lower()).strip("-") or f"rank-{self.rank}"
        return "asset-" + base + ".html"

    @property
    def stage_label(self) -> str:
        return dict((k, v) for k, v in STAGES.values()).get(self.stage, "Not covered yet")


# ---------------------------------------------------------------- data model

def _stage(plan_status: str | None) -> str:
    return STAGES.get(plan_status or "none", STAGES["none"])[0]


def _risks(profile: Profile, report: dict | None) -> list[Risk]:
    """Components with quantum-vulnerable code in production, as reader-facing risk cards."""
    if not report:
        return []
    hit = set()
    for f in report.get("findings", []):
        if f.get("status") != "shor-broken" or f.get("layer") in PRODUCTION_SKIP:
            continue
        if any(not h.get("comment") for h in f.get("hits", [])):
            hit.add(f.get("component"))
    out = []
    for c in profile.components:
        level = LEVELS.get(c.layer)
        if c.id in hit and level and c.impact:
            out.append(Risk(c.name, level, c.impact, derived=c.migration.startswith(("Follows", "No change"))))
    # Components that only follow other migrations (pipelines, forks of a VM) go after the primary ones.
    return sorted(out, key=lambda r: (LEVEL_RANK[r.level], r.derived))


def _load_reports(reports: Path, pid: str) -> dict | None:
    p = reports / "chains" / f"{pid}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def load_assets(reports: Path, registry: dict, profiles: list[Profile] | None = None) -> list[Asset]:
    rows = {r["symbol"]: r for r in json.loads((reports / "index.json").read_text(encoding="utf-8"))}
    by_id = {p.id: p for p in (profiles or load_profiles())}
    assets: list[Asset] = []
    for coin in registry["coins"]:
        sym = coin["symbol"]
        row = rows.get(sym, {})
        kind = coin.get("kind", "unknown")
        a = Asset(rank=coin["rank"], symbol=sym, name=coin["name"], kind=kind, coverage=row.get("coverage", "none"),
                  stage="na", score=row.get("score"), headline="", plan="", note=coin.get("note", ""),
                  hosts=list(coin.get("hosts") or []), issuer=row.get("issuer"), cg_id=coin.get("id", ""))
        pids = coin.get("profiles") or ([coin["profile"]] if coin.get("profile") else [])
        if a.coverage == "client":
            a.profiles = [by_id[p] for p in pids if p in by_id]
            a.chain_reports = [_load_reports(reports, p.id) or {} for p in a.profiles]
            a.stage = _stage(row.get("plan"))
            weakest = next((p for p in a.profiles if p.migration_plan_status == row.get("plan")), a.profiles[0])
            a.headline = " ".join(dict.fromkeys(p.headline for p in a.profiles if p.headline))
            a.plan, a.plan_url = weakest.plan_note, weakest.migration_plan_url
            for p, rep in zip(a.profiles, a.chain_reports):
                a.risks += _risks(p, rep)
                for c in p.components:
                    a.actions += [x for x in c.user_actions if x not in a.actions]
        elif a.coverage == "host":
            a.stage = _stage(row.get("plan"))
        else:
            a.planned_profile = next((p for p in pids if p not in by_id), "")
            doc = DOCUMENTED.get(sym)
            if doc:
                a.coverage, a.score, a.stage = "documented", doc.score, _stage(doc.plan)
                a.headline = f"Assessed from {doc.project}'s documentation: its node source code is not published."
                a.plan = doc.plan_note
        assets.append(a)
    # Token pages describe their hosts through the host chain's asset, or
    # through the host's chain report when it has no top-100 coin (e.g. Base).
    by_sym = {a.symbol: a for a in assets}
    infos: dict[str, HostInfo | None] = {}

    def host_info(h: str) -> HostInfo | None:
        if h in infos:
            return infos[h]
        info = None
        c = by_sym.get(HOST_COINS.get(h, ""))
        name = HOST_NAMES.get(h, h)
        if c and c.coverage == "client":
            info = HostInfo(h, c.name, c.stage, c.score, c.plan, c.plan_url, page=c.slug)
        else:
            cands = []
            for pid in HOST_PROFILES.get(h, ()):
                rep, prof = _load_reports(reports, pid), by_id.get(pid)
                if rep and prof:
                    cands.append((rep.get("readiness", {}).get("score"), prof))
            if cands:
                score, prof = min(cands, key=lambda sp: sp[0] if sp[0] is not None else 999)
                info = HostInfo(h, name, _stage(prof.migration_plan_status), score, prof.plan_note,
                                prof.migration_plan_url, report=prof.id)
        infos[h] = info
        return info

    for a in assets:
        if a.coverage == "host":
            names = [HOST_NAMES.get(h, h) for h in a.hosts]
            a.headline = (f"{a.name} lives on {_join(names)}. Its quantum exposure has two parts: the host "
                          f"{'chain' if len(names) == 1 else 'chains'} it runs on, and the keys its issuer uses "
                          "to mint, freeze or upgrade it.")
            a.host_infos = [host_info(h) or HostInfo(h, HOST_NAMES.get(h, h), "na", None, "") for h in a.hosts]
            scored = [i for i in a.host_infos if i.score is not None]
            if scored:
                weakest = min(scored, key=lambda i: i.score)
                a.plan = f"Follows {weakest.name}, its least prepared host: {weakest.plan}"
                a.plan_url = weakest.plan_url
    for a in assets:
        a.evidence = _asset_evidence(a)
    return assets


def _asset_evidence(a: Asset) -> Evidence | None:
    """Reviewed entry for chains, weakest host for tokens, a stage-derived fallback otherwise (docs/plan-2027.md, P1)."""
    if a.coverage in ("client", "documented"):
        return ev_reviewed(a.symbol) or ev_from_stage(a.stage, a.plan_url)
    if a.coverage == "host":
        cands = []
        for i in a.host_infos:
            sym = HOST_COINS.get(i.key, "")
            ev = (ev_reviewed(sym) if sym else None) or (ev_from_stage(i.stage, i.plan_url) if i.stage != "na" else None)
            if ev:
                cands.append((i.name, ev))
        return ev_weakest(cands)
    return None


def _join(xs: list[str]) -> str:
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


# ---------------------------------------------------------------- HTML pieces

def _e(x) -> str:
    return escape(str(x), quote=True)


def chip(stage: str, label: str | None = None) -> str:
    if label is None:
        label = dict(STAGES.values()).get(stage, "Not covered yet")
    return f'<span class="chip s-{_e(stage)}">{_e(label)}</span>'


# Logo: a magnifying glass whose lens is a lattice (the maths behind ML-KEM and ML-DSA) and which also reads as
# a Q, for "PQ" and for looking closely. Full version in static/logo.svg; the header uses a lighter one.
LOGO = ('<svg width="28" height="28" viewBox="0 0 96 96" aria-hidden="true" class="logo">'
        '<circle cx="44" cy="44" r="34" fill="none" stroke="#93C5FD" stroke-width="7"/>'
        '<path d="M68 68 L88 88" stroke="#93C5FD" stroke-width="10" stroke-linecap="round"/>'
        '<path d="M44 22 V66 M22 44 H66" stroke="#93C5FD" stroke-width="3" opacity=".55"/>'
        '<g fill="#93C5FD"><circle cx="30" cy="30" r="5"/><circle cx="58" cy="30" r="5"/><circle cx="44" cy="44" r="7"/>'
        '<circle cx="30" cy="58" r="5"/><circle cx="58" cy="58" r="5"/></g></svg>')


# The header tabs, in order. Each part's first page is where its tab leads; the rest form its sub-navigation.
# The method page sits under Learn and is also linked from the footer and the home page.
SECTIONS = [
    ("crypto", "Blockchain", [("crypto.html", "Overview"), ("portfolio.html", "Portfolio report"), ("playbook.html", "Playbook")]),
    ("institutions", "Traditional finance", [("institutions.html", "Overview")]),
    ("security", "Security", [("bridges.html", "Bridges"), ("wallets.html", "Wallets"), ("libraries.html", "PQ libraries")]),
    ("news", "News", [("news.html", "News")]),
    ("learn", "Learn", [("explainer.html", "Explainer"), ("learn.html", "Learning path"), ("compare.html", "Chain vs bank"), ("trackers.html", "Tracker audit"), ("method.html", "Method")]),
]
META_DESCRIPTION = ("Post-quantum readiness of crypto networks and financial institutions, in plain language: "
                    "learn the basics, track the CoinGecko top 100, and follow the largest banks, neobanks, insurers, payment networks, exchanges and token issuers.")


def _section_of(current: str) -> str | None:
    if current == "index.html":
        return None
    if current.startswith(("bank-", "insurer-", "network-", "fmi-", "neobank-", "custodian-")):
        return "institutions"
    for key, _, pages in SECTIONS:
        if any(h == current for h, _ in pages):
            return key
    return "crypto"  # asset pages and the disclosure checklist


_EXTERNAL_A = re.compile(r'<a (?![^>]*\btarget=)([^>]*\bhref="https?://)')


def external_links_new_tab(html: str) -> str:
    """Every link to another site opens in a new tab (rel="noopener noreferrer"); links between our pages do not."""
    return _EXTERNAL_A.sub(r'<a target="_blank" rel="noopener noreferrer" \1', html)


def page(title: str, current: str, body: str, ctx: dict, *, scripts: str = "", md: str = "") -> str:
    return external_links_new_tab(_page_html(title, current, body, ctx, scripts=scripts, md=md))


def _page_html(title: str, current: str, body: str, ctx: dict, *, scripts: str = "", md: str = "") -> str:
    md = md or (current[:-5] + ".md" if current in ctx.get("md_pages", ()) else "")
    cur = ' aria-current="page"'
    sec = _section_of(current)
    present = ctx.get("pages", set())
    links = "".join(f'<a href="{pages[0][0]}"{cur if key == sec else ""}>{label}</a>' for key, label, pages in SECTIONS)
    sub = ""
    if sec:
        items = [(h, t) for h, t in dict((k, p) for k, _, p in SECTIONS)[sec] if not present or h in present]
        if len(items) > 1:
            sub = ('<div class="subnav no-print"><div class="wrap"><nav aria-label="' + _e(dict((k, l) for k, l, _ in SECTIONS)[sec])
                   + '">' + "".join(f'<a href="{h}"{cur if h == current else ""}>{t}</a>' for h, t in items)
                   + "</nav></div></div>")
    commit = ctx.get("commit") or ""
    commit_html = (f' · tool commit <a href="{_e(ctx["repo_url"])}/commit/{_e(commit)}">{_e(commit[:7])}</a>'
                   if commit else "")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_e(title)} · PQ Council</title>
<meta name="description" content="{_e(META_DESCRIPTION)}">
<meta name="color-scheme" content="dark light">
<meta name="theme-color" content="#060B16">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="style.css">
{f'<link rel="alternate" type="text/markdown" href="{md}" title="This page for agents (markdown)">' if md else ""}
<link rel="alternate" type="text/plain" href="llms.txt" title="llms.txt">
<link rel="alternate" type="application/rss+xml" href="feed.xml" title="PQ Council: score changes and news">
<link rel="alternate" type="application/json" href="api/index.json" title="PQ Council data API">
<script>try{{if(localStorage.getItem("pq-theme")==="light")document.documentElement.dataset.theme="light"}}catch(e){{}}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
<a class="brand" href="index.html">{LOGO}<span>PQ Council</span></a>
<button type="button" class="menu-toggle no-print" id="menu-toggle" aria-expanded="false" aria-controls="top-menu" aria-label="Menu"><span></span><span></span><span></span></button>
<div class="right" id="top-menu"><nav aria-label="Main">{links}</nav>
<button type="button" class="theme-toggle no-print" id="theme-toggle" aria-pressed="false">Light mode</button></div>
</div>{sub}</header>
<main id="main" class="wrap">
{body}
</main>
<footer><div class="wrap foot">
<nav class="foot-links" aria-label="Footer"><a href="method.html">Method</a><a href="{_e(ctx["repo_url"])}">GitHub</a><a href="{X_URL}">X @pqcouncil</a><a href="disputes.html">Disputes</a><a href="funding.html">Funding</a><a href="review.html">Contact</a><a href="llms.txt">llms.txt</a><a href="api.html">API</a><a href="method.html#sources">Sources and terms</a><a href="method.html#privacy">Privacy</a><a href="feed.xml">RSS</a></nav>
<p class="foot-meta">Data {_e(ctx["snapshot_h"])} · built {_e(ctx["built_h"])}{commit_html} · open source, Apache-2.0 · {COINGECKO_ATTRIBUTION}</p>
<details class="foot-legal"><summary>Not a security rating, audit or investment advice</summary><p>{_e(DISCLAIMER)} {FOOTER_NOTICE}</p></details>
</div></footer>
<script>(function(){{var b=document.getElementById("theme-toggle"),r=document.documentElement;
function sync(){{var l=r.dataset.theme==="light";b.textContent=l?"Dark mode":"Light mode";b.setAttribute("aria-pressed",String(l));}}
b.addEventListener("click",function(){{var l=r.dataset.theme!=="light";if(l)r.dataset.theme="light";else delete r.dataset.theme;
try{{localStorage.setItem("pq-theme",l?"light":"dark")}}catch(e){{}}sync();}});sync();
var m=document.getElementById("menu-toggle"),t=document.querySelector("header.top");
m.addEventListener("click",function(){{var o=!t.classList.contains("open");t.classList.toggle("open",o);m.setAttribute("aria-expanded",String(o));}});}})();</script>
{scripts}
</body>
</html>
"""


def _fmt_date(d: str) -> str:
    try:
        return datetime.strptime(d, "%Y-%m-%d").strftime("%-d %b %Y")
    except (ValueError, TypeError):
        return str(d)


SCORE_BANDS = [("80", "80 and above"), ("60", "60 to 79"), ("40", "40 to 59"), ("0", "Below 40"), ("none", "No score")]


def _band(score: int | None) -> str:
    if score is None:
        return "none"
    return "80" if score >= 80 else "60" if score >= 60 else "40" if score >= 40 else "0"


def _scorebar(score: int | None) -> str:
    """A 0 to 100 bar with the number beside it; a dash when there is no score."""
    if score is None:
        return '<span class="muted">–</span>'
    return f'<span class="scorebar"><span class="track"><i style="width:{max(0, min(100, score))}%"></i></span><b>{_e(score)}</b></span>'


def render_crypto(assets: list[Asset], ctx: dict) -> str:
    chains = [a for a in assets if a.coverage == "client"]
    covered = [a for a in assets if a.coverage != "none"]
    count = {s: sum(1 for a in chains if a.stage == s) for s in STAGE_ORDER}
    with_plan = count["live"] + count["released"] + count["plan"]
    live_names = _join([a.name for a in chains if a.stage == "live"]) if count["live"] else "none yet"
    stage_rank = {s: i for i, s in enumerate(STAGE_ORDER + ["na"])}
    rows = []
    for a in sorted(assets, key=lambda a: a.rank):
        kind = KIND_LABELS.get(a.kind, a.kind)
        stage = a.stage if a.coverage != "none" else "na"
        if a.coverage == "client":
            exposure, plan = a.headline, a.plan
        elif a.coverage == "host":
            exposure = f"Runs on {_join([HOST_NAMES.get(h, h) for h in a.hosts])}; issuer keys reviewed separately."
            scored = [i for i in a.host_infos if i.score is not None]
            plan = (f"Follows {min(scored, key=lambda i: i.score).name}, its least prepared host chain."
                    if scored else a.plan)
        elif a.coverage == "documented":
            exposure, plan = a.headline, a.plan
        else:
            exposure, plan = "Not scanned yet.", a.note
        score = a.score if a.coverage != "none" else None
        rows.append(f"""<tr data-rank="{a.rank}" data-asset="{_e((a.symbol + ' ' + a.name).lower())}" data-type="{_e(kind)}" \
data-stage="{_e(stage)}" data-stage-order="{stage_rank[stage]}" data-score="{score if score is not None else -1}" data-band="{_band(score)}" \
data-exposure="{_e(exposure.lower())}" data-plan="{_e(plan.lower())}">
<td class="num rank">{a.rank}</td>
<td class="name"><a href="{_e(a.slug)}">{_e(a.name)}</a><div class="sub">{_e(a.symbol)}</div></td>
<td class="type">{_e(kind)}</td>
<td class="stage">{chip(stage) if stage != "na" else chip("na", "Not covered yet")}</td>
<td class="score">{_scorebar(score)}</td>
<td class="go" aria-hidden="true">→</td>
</tr>""")

    corr = f"{(ctx.get('repo_url') or REPO_URL).rstrip('/')}/issues/new?template=score-correction.yml"
    chips = "".join(f'<button type="button" data-stage="{s}" aria-pressed="{"true" if s == "" else "false"}">{_e(t)}</button>'
                    for s, t in [("", "All"), ("live", "Live"), ("plan", "Plan"), ("discussion", "Discussion"), ("none", "Nothing public")])
    cols = [("rank", "#", "num"), ("asset", "Asset", ""), ("type", "Type", ""), ("stage", "Stage", ""), ("score", "Score", "")]
    heads = "".join(
        f'<th scope="col" class="{c}" aria-sort="{"ascending" if k == "rank" else "none"}">'
        f'<button type="button" class="sort" data-sort="{k}">{_e(h)}</button></th>' for k, h, c in cols) + '<th scope="col"><span class="sr">Open</span></th>'
    body = f"""
<section class="page-head">
<div class="stack" style="gap:8px"><p class="eyebrow">Blockchain · CoinGecko top 100 · snapshot {_e(ctx["snapshot_h"])}</p>
<h1>Who has started?</h1></div>
<div class="row no-print"><a class="btn primary" href="portfolio.html">Check my portfolio</a><a class="btn" href="method.html">How we score</a></div>
</section>{render_freshness(ctx)}
<section class="tiles" aria-label="Key figures">
<div class="card tile"><b>{len(covered)}<small> / {len(assets)}</small></b><span>covered</span></div>
<div class="card tile" title="{_e(live_names)}"><b>{count["live"]}</b><span>PQ signatures live</span></div>
<div class="card tile"><b>{with_plan}</b><span>published plans</span></div>
</section>
<section class="stack" aria-labelledby="all-h">
<h2 id="all-h" class="sr">CoinGecko top 100 by market cap</h2>
<div class="toolbar no-print">
<label class="search"><span class="sr">Find a coin</span><input type="search" data-filter="asset" placeholder="Find a coin: Bitcoin, SOL…" autocomplete="off"></label>
<div class="filters chips" role="group" aria-label="Filter by stage">{chips}</div>
</div>
<div class="card flush"><table class="list" id="all">
<thead><tr>{heads}</tr></thead>
<tbody>{"".join(rows)}</tbody></table>
<div class="list-foot no-print"><button type="button" class="btn" id="more">Show all {len(assets)}</button><span class="muted small" id="shown" aria-live="polite"></span></div></div>
<p class="muted small">Score: a 0 to 100 heuristic for comparing migration progress. {_e(DISCLAIMER.split(". ")[1].rstrip("."))}. Tokens follow their least prepared host chain.</p>
</section>
<section class="grid cta-cards" aria-label="Next steps">
<div class="card stack"><h3>Portfolio report</h3><p class="muted small">Pick your coins, get a PDF.</p><a class="btn" href="portfolio.html">Build report</a></div>
<div class="card stack"><h3>Playbook</h3><p class="muted small">How chains are migrating.</p><a class="btn" href="playbook.html">Read</a></div>
<div class="card stack"><h3>Listed wrong?</h3><p class="muted small">Send a source, we fix it.</p><a class="btn" href="{_e(corr)}">Submit correction</a></div>
</section>
"""
    script = """<script>
(function(){
  var table=document.getElementById('all'), tbody=table.tBodies[0], rows=[].slice.call(tbody.rows);
  var q=document.querySelector('[data-filter="asset"]'), chips=[].slice.call(document.querySelectorAll('.chips button'));
  var shown=document.getElementById('shown'), more=document.getElementById('more');
  var sortKey='rank', dir=1, stage='', all=false, LIMIT=20;
  function key(r,k){
    if(k==='rank') return +r.dataset.rank;
    if(k==='score') return +r.dataset.score;
    if(k==='stage') return +r.dataset.stageOrder;
    if(k==='asset') return r.dataset.asset.split(' ').slice(1).join(' ');
    return (r.dataset[k]||'').toLowerCase();
  }
  function apply(){
    var f=q.value.trim().toLowerCase(), n=0, filtered=!!(f||stage);
    rows.slice().sort(function(a,b){
      var x=key(a,sortKey), y=key(b,sortKey);
      if(x<y) return -dir; if(x>y) return dir; return (+a.dataset.rank)-(+b.dataset.rank);
    }).forEach(function(r){
      var st=r.dataset.stage==='released'?'plan':r.dataset.stage;
      var ok=(!f||r.dataset.asset.indexOf(f)>=0)&&(!stage||st===stage);
      if(ok) n++;
      r.hidden=!ok||(!filtered&&!all&&n>LIMIT);
      tbody.appendChild(r);
    });
    more.hidden=filtered||all||n<=LIMIT;
    shown.textContent=filtered?n+' of '+rows.length:'';
  }
  table.querySelectorAll('button.sort').forEach(function(b){b.addEventListener('click',function(){
    var k=b.dataset.sort;
    if(k===sortKey){dir=-dir;} else {sortKey=k; dir=(k==='score')?-1:1;}
    table.querySelectorAll('th').forEach(function(th){th.setAttribute('aria-sort','none');});
    b.parentNode.setAttribute('aria-sort',dir>0?'ascending':'descending');
    apply();
  });});
  chips.forEach(function(c){c.addEventListener('click',function(){stage=c.dataset.stage;
    chips.forEach(function(x){x.setAttribute('aria-pressed',String(x===c));}); apply();});});
  q.addEventListener('input',apply);
  more.addEventListener('click',function(){all=true; apply();});
  apply();
})();
</script>"""
    return page("Crypto overview", "crypto.html", body, ctx, scripts=script)


def home_news(ctx: dict, n: int = 4) -> list[dict]:
    """Newest items for the home page: curated summaries and feed titles together, newest first, one per link."""
    items = [{"date": str(c["date"]), "title": c["title"], "url": c["url"], "who": c["who"],
              "topic": c.get("topic", ""), "curated": True}
             for c in (ctx.get("news_rules") or {}).get("curated", [])]
    items += [{"date": str(i.get("date") or ""), "title": i["title"], "url": i["url"], "who": i["feed"],
               "topic": i.get("topic", ""), "curated": False}
              for i in (ctx.get("news") or {}).get("items", []) if i.get("date")]
    seen, out = set(), []
    for i in sorted(items, key=lambda i: (i["date"], i["curated"]), reverse=True):
        if i["url"] not in seen:
            seen.add(i["url"])
            out.append(i)
    return out[:n]


HOME_SECTORS = [("bank_lock", "Banks"), ("insurer_lock", "Insurers"), ("fmi_lock", "Exchanges and clearing"),
                ("custodian_lock", "Token issuers"), ("network_lock", "Payment networks"), ("neobank_lock", "Neobanks")]
HOME_BANDS = [("80", "b3", "80–100"), ("60", "b2", "60–79"), ("40", "b1", "40–59"), ("0", "b0", "0–39")]


def _home_lattice() -> str:
    """Decorative hero picture: a 6 by 6 lattice with one highlighted path, drawn in theme colours."""
    xs = [60 + 64 * i for i in range(6)]
    lines = "".join(f'<line x1="{x}" y1="60" x2="{x}" y2="380"/><line x1="60" y1="{x}" x2="380" y2="{x}"/>' for x in xs)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="5"/>' for x in xs for y in xs)
    path = [(60, 380), (124, 316), (188, 316), (188, 252), (252, 188), (316, 124), (380, 60)]
    d = "M" + " L".join(f"{x} {y}" for x, y in path)
    on = "".join(f'<circle cx="{x}" cy="{y}" r="{10 if i == len(path) - 1 else 7}"/>' for i, (x, y) in enumerate(path))
    return (f'<svg class="lattice" viewBox="0 0 440 440" aria-hidden="true">'
            f'<g class="grid-l">{lines}</g><g class="grid-d">{dots}</g>'
            f'<path class="hot" d="{d}"/><g class="hot-d">{on}</g>'
            f'<circle class="ring" cx="380" cy="60" r="22"/></svg>')


def _home_bridges(ctx: dict) -> list[dict]:
    """Latest on-chain signer readings (data/key-holders.json "bridges"), one card per bridge."""
    data = ctx.get("bridges") if ctx.get("bridges") is not None else _load_rule("bridges.yaml")
    rules = data.get("bridges") or [] if isinstance(data, dict) else data
    names = {b["id"]: b["name"] for b in rules}
    out, seen = [], set()
    for snap in ctx.get("key_holders") or []:
        for bid, r in (snap.get("bridges") or {}).items():
            if bid in seen or not r:
                continue
            if "source_chains" in r:
                tr, sr = r.get("threshold_range") or [None, None], r.get("signers_range") or [None, None]
                if not r.get("source_chains") or None in tr + sr:
                    continue
                need, total = tr[1], sr[1]
                label = (f"{tr[0]}" if tr[0] == tr[1] else f"{tr[0]}–{tr[1]}") + " of " + (
                    f"{sr[0]}" if sr[0] == sr[1] else f"{sr[0]}–{sr[1]}")
            elif "guardians" in r:
                need, total = r.get("signature_threshold"), r.get("guardians")
                label = f"{need} of {total}"
            else:
                need, total = r.get("signature_threshold"), r.get("enabled_attesters")
                label = f"{need} of {total}"
            if not need or not total:
                continue
            seen.add(bid)
            out.append({"id": bid, "name": names.get(bid, bid), "need": need, "total": total, "label": label,
                        "block": snap.get("block", ""), "chain": snap.get("chain", "")})
    order = {b["id"]: i for i, b in enumerate(rules)}
    return sorted(out, key=lambda b: order.get(b["id"], 99))


def _home_finance(ctx: dict) -> dict | None:
    """Counts for the Traditional finance block, over the institution groups whose scores are published; None when none is."""
    rows, plan, hyb, neither, pq = [], 0, 0, 0, 0
    for key, label in HOME_SECTORS:
        lock = ctx.get(key) or {}
        if not lock.get("published"):
            continue
        insts = lock.get("banks") or []
        p = sum(1 for b in insts if b.get("star") not in (None, "", "none"))
        h = sum(1 for b in insts if b.get("star") in (None, "", "none") and "hybrid" in (b.get("hosts") or {}).values())
        pq += sum(1 for b in insts if "hybrid" in (b.get("hosts") or {}).values())
        rows.append({"label": label, "n": len(insts), "plan": p, "hybrid": h})
        plan, hyb, neither = plan + p, hyb + h, neither + len(insts) - p - h
    total = plan + hyb + neither
    return {"rows": rows, "plan": plan, "hybrid": hyb, "neither": neither, "total": total,
            "pq": pq} if total else None


def render_home(assets: list[Asset], ctx: dict) -> str:
    chains = [a for a in assets if a.coverage == "client"]
    scored = sorted((a for a in chains if a.score is not None), key=lambda a: -a.score)
    band_n = {k: sum(1 for a in scored if _band(a.score) == k) for k, _, _ in HOME_BANDS}
    cls = {k: c for k, c, _ in HOME_BANDS}
    waffle = "".join(f'<i class="{cls[_band(a.score)]}" title="{_e(a.name)}: {_e(a.score)} / 100"></i>' for a in scored)
    legend = "".join(f'<span><i class="{c}"></i>{_e(l)} · {band_n[k]}</span>' for k, c, l in HOME_BANDS if band_n[k])
    early = sum(band_n[k] for k in ("40", "0")) * 2 > len(scored)
    fin = _home_finance(ctx)

    def btn(href, text, kind=""):
        return f'<a class="btn{" " + kind if kind else ""}" href="{_e(href)}">{_e(text)}</a>'

    web3 = f"""<section class="split" aria-label="Blockchain"><div class="stack-l"><h2>{"Barely started." if early else "On the move."}</h2>
<div class="row">{btn("portfolio.html", "Check my portfolio")}{btn("bridges.html", "Bridges")}</div></div>
<div class="stack"><div class="waffle" style="grid-template-columns:repeat({min(14, max(len(scored), 1))},minmax(0,1fr))">{waffle}</div>
<div class="legend">{legend}</div></div></section>"""
    if fin:
        sq = ['<i class="b3"></i>'] * fin["plan"] + ['<i class="b2"></i>'] * fin["hybrid"] + ['<i class="b1"></i>'] * fin["neither"]
        sectors = "".join(
            f'<div class="sector"><p>{_e(r["label"])} <span class="muted">· {r["n"]}</span></p>'
            f'<span class="bar" role="img" aria-label="{r["plan"]} with a plan, {r["hybrid"]} with PQ key exchange only, of {r["n"]}">'
            f'<i class="b3" style="width:{r["plan"] / r["n"] * 100:.1f}%"></i><i class="b2" style="width:{r["hybrid"] / r["n"] * 100:.1f}%"></i></span>'
            f'<span class="n">{r["plan"]}</span></div>' for r in fin["rows"] if r["n"])
        fin_body = f"""<section class="split" aria-label="Traditional finance"><div class="stack-l"><h2>{"Websites moved. Plans lag." if fin["hybrid"] > fin["plan"] else "Plans are in."}</h2>
<div class="row">{btn("institutions.html#find", "Find my bank")}</div></div>
<div class="stack"><div class="waffle fine">{"".join(sq)}</div>
<div class="legend"><span><i class="b3"></i>Plan · {fin["plan"]}</span><span><i class="b2"></i>PQ key exchange only · {fin["hybrid"]}</span><span><i class="b1"></i>Neither · {fin["neither"]}</span></div></div></section>
<section class="stack-l"><h2>Who has a plan?</h2><div class="stack">{sectors}</div>
<div class="legend"><span><i class="b3"></i>Plan</span><span><i class="b2"></i>PQ key exchange only</span></div></section>"""
    else:
        fin_body = ('<div class="card stack"><h2>The largest institutions</h2><p class="muted">In preparation; no scores yet.</p>'
                    f'<div class="row">{btn("institutions.html", "See the plan")}</div></div>')
    finance = fin_body
    latest = "".join(
        f'<a class="news-row" href="{_e(i["url"])}"><span class="d">{_e(_news_date(i["date"]))}</span>'
        f'<span class="t"><span class="topic">{_e(NEWS_TOPICS.get(i["topic"], i["topic"]))}</span>'
        f'<strong>{_e(i["title"])}</strong><span class="who">{_e(i["who"])}</span></span>'
        f'<span class="arr" aria-hidden="true">→</span></a>' for i in home_news(ctx))
    news_html = (f"""<section class="stack-l" aria-labelledby="home-news-h">
<div class="row between"><h2 id="home-news-h">Check the news</h2>{btn("news.html", "All news")}</div>
<div class="card news-list">{latest}</div></section>""" if latest else "")
    body = f"""<div class="home stack-xl">
<section class="home-hero"><div class="stack-l">
<h1>Who is ready for quantum computers?</h1>
<div class="row">{btn("crypto.html", "Blockchain", "primary")}{btn("institutions.html", "Traditional finance", "light")}</div>
</div>{_home_lattice()}</section>
{web3}
{finance}
<section class="card row between cta"><h2>Every claim links to its source.</h2>
<div class="row">{btn("method.html", "Method", "primary")}{btn(ctx.get("repo_url") or "https://github.com/Cofson/pq-council", "GitHub")}</div></section>
{news_html}
</div>"""
    script = """<script>if(location.hash&&location.hash.length>1)location.replace("crypto.html"+location.search+location.hash);</script>"""
    return page("Post-quantum readiness", "index.html", body, ctx, scripts=script)


TABLE_KINDS = {
    "banks": {"id": "banks", "title": "The 100 largest banks and every G-SIB", "noun": "banks", "region": "All regions",
              "flag_label": "G-SIB", "flag_all": "All banks", "flag_only": "G-SIBs only"},
    "insurers": {"id": "insurers", "title": "Internationally active insurance groups", "noun": "groups",
                 "region": "All lines", "flag_label": "Jurisdiction", "flag_all": "", "flag_only": ""},
    "networks": {"id": "networks", "title": "Payment networks", "noun": "networks",
                 "region": "All kinds", "flag_label": "Jurisdiction", "flag_all": "", "flag_only": ""},
    "fmis": {"id": "fmis", "title": "Market infrastructure: exchange groups, CSDs and CCPs", "noun": "groups",
             "region": "All kinds", "flag_label": "Jurisdiction", "flag_all": "", "flag_only": ""},
    "neobanks": {"id": "neobanks", "title": "Neobanks: digital-only banks with 10 million customers or more", "noun": "banks",
                 "region": "All kinds", "flag_label": "Jurisdiction", "flag_all": "", "flag_only": ""},
    "custodians": {"id": "custodians", "title": "Custodians and issuers behind top-100 tokens", "noun": "companies",
                   "region": "All kinds", "flag_label": "Tokens", "flag_all": "", "flag_only": ""},
}

# Where each institution kind lives in the build context: lock, registry (and its list key), probe,
# page-name prefix and the noun used in the text.
INSTITUTION_KINDS = {
    "banks": {"lock": "bank_lock", "reg": "banks", "list": "banks", "probe": "bank_probe", "prefix": "bank-", "noun": "bank",
              "col": "Bank"},
    "insurers": {"lock": "insurer_lock", "reg": "insurers", "list": "insurers", "probe": "insurer_probe", "prefix": "insurer-",
                 "noun": "group", "col": "Group"},
    "networks": {"lock": "network_lock", "reg": "networks", "list": "networks", "probe": "network_probe", "prefix": "network-",
                 "noun": "network", "col": "Network"},
    "fmis": {"lock": "fmi_lock", "reg": "fmis", "list": "fmis", "probe": "fmi_probe", "prefix": "fmi-",
             "noun": "group", "col": "Group"},
    "neobanks": {"lock": "neobank_lock", "reg": "neobanks", "list": "neobanks", "probe": "neobank_probe",
                 "prefix": "neobank-", "noun": "bank", "col": "Bank"},
    "custodians": {"lock": "custodian_lock", "reg": "custodians", "list": "custodians", "probe": "custodian_probe",
                   "prefix": "custodian-", "noun": "company", "col": "Company"},
}



def institution_slug(name: str, kind: str = "banks") -> str:
    """Page name of one bank, insurer or payment network, e.g. bank-jpmorgan-chase-co.html."""
    return INSTITUTION_KINDS[kind]["prefix"] + (_slug(name) or "unnamed") + ".html"


HOST_ROLES = {"homepage": "Homepage", "login": "Login or customer portal", "api": "API"}


def correction_url(name: str, page: str, repo_url: str) -> str:
    """Prefilled GitHub issue form for a correction to one bank's or insurer's page."""
    from urllib.parse import urlencode
    q = urlencode({"template": "institution-correction.yml", "title": f"[institution] {name}",
                   "institution": name, "page": page})
    return f"{repo_url.rstrip('/')}/issues/new?{q}"


def render_institution_page(row: dict, entry: dict, probe_by_host: dict, ev: dict | None, lock: dict, ctx: dict,
                            kind: str = "banks") -> str:
    """One bank's (or insurer's) page: per-host probe results, score breakdown and the evidence behind the star."""
    bank = kind == "banks"
    fmi = kind == "fmis"
    neo = kind == "neobanks"
    cus = kind == "custodians"
    net = kind in ("networks", "fmis")
    noun = INSTITUTION_KINDS[kind]["noun"]
    back = '<a href="institutions.html" class="no-print small">← Traditional finance</a>'
    if bank:
        meta = [row.get("country", ""), f'G-SIB bucket {row["gsib_bucket"]}' if row.get("gsib_bucket") else "not a G-SIB",
                f'rank {row["rank"]} by assets' if row.get("rank") else "outside the 100 largest by assets"]
    elif net:
        meta = [entry.get("operator", ""), row.get("country", ""), row.get("region", "")]
    elif cus:
        meta = [entry.get("operator", ""), row.get("region", "")]
    elif neo:
        cust = entry.get("customers") or {}
        meta = [row.get("country", ""), row.get("region", ""),
                f'{cust["reported"]} ({cust["as_of"]})' if cust.get("reported") else ""]
    else:
        meta = [row.get("country", ""), row.get("region", ""), f'number {row["rank"]} on the list']
    meta_html = " · ".join(_e(m) for m in meta if m)
    score = row.get("score")
    kpi = f'{score if score is not None else "–"} <small>/ 100</small>'
    grade = f' <span class="muted small">grade {_e(row["grade"])}</span>' if row.get("grade") else ""

    host_rows = []
    for role, host in (entry.get("hosts") or {}).items():
        if not host:
            continue
        pr = probe_by_host.get(host) or {}
        if not pr:
            cells = '<td colspan="5" class="muted">not probed</td>'
        elif pr.get("error"):
            cells = f'<td colspan="5" class="muted">no answer ({_e(pr["error"])[:120]})</td>'
        else:
            kex = ('<strong>hybrid X25519MLKEM768</strong>' if pr.get("hybrid") else "classical only")
            cells = (f'<td>{_e(pr.get("tls_version", ""))}</td><td>{kex}</td><td>{_e(pr.get("cert_public_key", ""))}</td>'
                     f'<td class="small">{_e(pr.get("cert_issuer", ""))}</td><td class="small">{_e(pr.get("cert_not_after", ""))}</td>')
        host_rows.append(f'<tr><td>{_e(HOST_ROLES.get(role, role))}<br><span class="muted small mono">{_e(host)}</span></td>{cells}</tr>')
    ls = entry.get("login_search")
    alone = "public sites" if net and "api" in (entry.get("hosts") or {}) else "homepage"
    no_login = (f'<p class="small">No {"participant" if net else "customer"} login found, so this {noun} is scored on its {alone} alone: {_e(ls.get("result", ""))} '
                f'<span class="muted">Checked {_e(_fmt_date(str(ls.get("date", ""))))}: '
                + ", ".join(f'<a href="{_e(u)}">{_e(_host_of(u))}</a>' for u in ls.get("pages", [])) + ".</span></p>") if ls else ""
    probed = sorted({(probe_by_host.get(h) or {}).get("probed_at", "")[:10] for h in (entry.get("hosts") or {}).values() if h} - {""})
    hosts_html = f"""<section class="card stack" aria-labelledby="hosts-h"><h2 id="hosts-h">Public connections (our probe)</h2>
<p class="muted small">We opened a TLS connection to each host and offered the hybrid post-quantum key exchange X25519MLKEM768.
Hybrid key exchange protects traffic recorded today against later decryption; the certificate key is what a future
quantum computer could forge. Probed {_e(", ".join(_fmt_date(d) for d in probed) or "–")}.</p>
<div class="table"><table class="min-1000"><thead><tr><th scope="col">Host</th><th scope="col">TLS</th><th scope="col">Key exchange</th>
<th scope="col">Certificate key</th><th scope="col">Issuer</th><th scope="col">Valid until</th></tr></thead>
<tbody>{"".join(host_rows) or '<tr><td colspan="6" class="muted">No hosts on file.</td></tr>'}</tbody></table></div>{no_login}{_tls_detail_html(entry, probe_by_host)}</section>"""

    bd = "".join(f'<tr><td>{_e(label)}</td><td class="num">{"+" if pts > 0 and label != "baseline" else ""}{pts}</td></tr>'
                 for label, pts in row.get("breakdown", []))
    score_html = f"""<section class="card stack" aria-labelledby="score-h"><h2 id="score-h">How the score adds up</h2>
<div class="table"><table><tbody>{bd}<tr><th scope="row">Score</th><th class="num">{_e(score if score is not None else "–")}</th></tr></tbody></table></div>
<p class="muted small">Baseline 100; −60 when a public host still uses a classical certificate; +10 when every observed host
negotiates hybrid key exchange (+5 for some); +25 for a production post-quantum deployment beyond public TLS that the
{noun} documents itself. Quantum key distribution earns no points. <a href="method.html">Method</a></p></section>"""

    if ev:
        star = ev.get("star") if ev.get("star") not in (None, "none") else None
        items = "".join(f'<li><a href="{_e(x["url"])}">{_e(_host_of(x["url"]))}</a>: {_e(x.get("what", ""))}</li>'
                        for x in ev.get("evidence") or [])
        searched = (f'<p class="small muted">{"" if str(ev["searched"]).lower().startswith("searched") else "Searched: "}'
                    f'{_e(ev["searched"])}</p>') if ev.get("searched") else ""
        notes = f'<p class="small">{_e(ev["notes"])}</p>' if ev.get("notes") else ""
        plans_html = f"""<section class="card stack" aria-labelledby="plans-h"><h2 id="plans-h">Published plans</h2>
<p>{f"<strong>★ {_e(star)}</strong>" if star else "No published plan found."}
<span class="muted small">Reviewed {_e(_fmt_date(str(ev.get("reviewed", ""))))}. The star adds no points.</span></p>
{f'<ul class="plain small">{items}</ul>' if items else ""}{notes}{searched}
<p class="muted small">Stages: discussion (the {noun} names post-quantum migration as its own task), proposal (a published
programme with scope), scheduled (a dated plan with milestones). Press interviews and conference talks count as discussion at most.</p></section>"""
    else:
        plans_html = f"""<section class="card stack" aria-labelledby="plans-h"><h2 id="plans-h">Published plans</h2>
<p class="muted">Not yet reviewed.</p></section>"""

    if cus:
        source = ("Company list: the off-chain companies behind custodial, fiat-backed and real-world-asset tokens in the CoinGecko top 100 "
                  f'(<a href="{_e(lock.get("source_url", ""))}">the rule</a>). '
                  "Hosts were taken from links on the company's own homepage and reviewed by hand.")
    elif neo:
        cust = entry.get("customers") or {}
        source = ("Bank list: digital-only banks with their own banking licence, no branch network and at least 10 million "
                  f'customers in their own latest report (<a href="{_e(lock.get("source_url", ""))}">the rule</a>). '
                  + (f'Customer figure: <a href="{_e(cust["source"])}">{_e(cust.get("what", ""))}</a>. ' if cust.get("source") else "")
                  + "Hosts were taken from links on the bank's own homepage and reviewed by hand.")
    elif fmi:
        source = ("Group list: our own selection of the largest exchange groups, central securities depositories and central "
                  f'counterparties (<a href="{_e(lock.get("source_url", ""))}">how it was chosen</a>). '
                  "Hosts were taken from links on the group's own pages and reviewed by hand.")
    elif net:
        source = ("Network list: our own selection of the largest card schemes, financial messaging and payment systems "
                  f'(<a href="{_e(lock.get("source_url", ""))}">how it was chosen</a>). '
                  "Hosts were taken from links on the network's own pages and reviewed by hand.")
    elif bank:
        source = (f'{_e(lock.get("attribution", ""))} '
                  f'(<a href="{_e(lock.get("tracker", ""))}">tracker</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, host list adapted); our own probe re-checks every host.')
    else:
        source = (f'Group list: the IAIS register of internationally active insurance groups (<a href="{_e(lock.get("source_url", ""))}">source</a>). '
                  "Hosts were found on the group's own site and reviewed by hand.")
    body = f"""
{back}
<section class="row between" style="gap:24px">
<div class="stack" style="max-width:820px">
<h1>{_e(row["name"])}</h1>
<p class="muted">{meta_html}</p>
<p class="lede">What anyone can observe about this {noun}'s move to post-quantum cryptography: its public connections, and what it documents itself.</p>
</div>
<div class="card kpi" style="min-width:220px"><span class="muted small">Readiness score</span>
<span class="v">{kpi}</span>{grade}</div>
</section>
{hosts_html}
<section class="grid wide">{score_html}{plans_html}</section>
{_custodian_tokens_html(entry, ctx) if cus else ""}
<section class="card stack"><h2>What this cannot see</h2>
<p class="small">The score covers public endpoints and what the {noun} documents. It cannot see {"interbank messaging, card authorisation, hardware security modules" if bank else ("the keys that mint, freeze or move the tokens, custody of the reserves, and internal systems" if cus else ("the mobile app, where most customers bank, card authorisation and internal systems" if neo else ("trading and clearing links to members over private networks, matching engines, settlement messaging" if fmi else ("the settlement network itself, member links over private networks, card authorisation keys" if net else "policy administration systems, the data insurers keep"))))} or other internal systems, so a low score does not mean nothing is happening inside.</p>
<p class="muted small">{source}</p>
<p class="small no-print"><a href="{_e(correction_url(row["name"], institution_slug(row["name"], kind), ctx.get("repo_url") or REPO_URL))}">Report a correction</a>: a host, a plan or a deployment we missed or got wrong. We check every report against a public source.</p></section>
"""
    return page(f"{row['name']} post-quantum readiness", institution_slug(row["name"], kind), body, ctx)


def _asset_page_for(symbol: str) -> str:
    """Page name of a top-100 asset from its symbol, the same rule as Asset.slug (symbols with no ASCII letters are not linked)."""
    base = re.sub(r"[^a-z0-9]+", "-", symbol.lower()).strip("-")
    return f"asset-{base}.html" if base else ""


def _custodian_tokens(name: str, ctx: dict) -> list[str]:
    for c in (ctx.get("custodians") or {}).get("custodians", []):
        if c["name"] == name:
            return list(c.get("tokens", []))
    return []


def _custodian_tokens_html(entry: dict, ctx: dict) -> str:
    """Company page: the top-100 tokens this company stands behind, linked to their Crypto pages."""
    toks = entry.get("tokens") or []
    if not toks:
        return ""
    items = "".join(f'<li><a href="{_e(_asset_page_for(t))}">{_e(t)}</a></li>' if _asset_page_for(t) else f"<li>{_e(t)}</li>"
                    for t in toks)
    note = f'<p class="small muted">{_e(entry["note"])}</p>' if entry.get("note") else ""
    return (f'<section class="card stack"><h2>Tokens in the CoinGecko top 100</h2><ul class="plain small">{items}</ul>{note}'
            '<p class="small muted">Each token keeps its own score in the Crypto section: the chains it lives on and, where reviewed, its '
            "contract's admin keys. This page scores the company's own public services.</p></section>")


def custodian_for_symbol(symbol: str, ctx: dict) -> dict | None:
    """The published custodian or issuer behind a token, with its page and score, or None."""
    lock = ctx.get("custodian_lock") or {}
    if not lock.get("published"):
        return None
    for c in (ctx.get("custodians") or {}).get("custodians", []):
        if symbol in c.get("tokens", []):
            row = next((b for b in lock.get("banks", []) if b["name"] == c["name"]), None)
            if row:
                return {"name": c["name"], "page": institution_slug(c["name"], "custodians"), "score": row.get("score"),
                        "star": row.get("star")}
    return None


def _custodian_note_html(symbol: str, ctx: dict) -> str:
    c = custodian_for_symbol(symbol, ctx)
    if not c:
        return ""
    star = f", published plans: {_e(c['star'])}" if c.get("star") else ""
    return (f'<p class="small">Issuer or custodian: <a href="{_e(c["page"])}">{_e(c["name"])}</a> '
            f'(readiness {_e(c["score"] if c["score"] is not None else "–")} / 100{star}), scored in the Traditional finance section.</p>')


def _host_of(url: str) -> str:
    m = re.match(r"https?://(?:www\.)?([^/]+)", url)
    return m.group(1) if m else url


def institution_pages(ctx: dict, kind: str = "banks") -> dict[str, str]:
    """All pages for a published lock: {file name: html}. Empty while the lock is not published."""
    from pqcouncil.bank_score import EVIDENCE_FILES, evidence_for, load_evidence

    k = INSTITUTION_KINDS[kind]
    lock = ctx.get(k["lock"]) or {}
    if not lock.get("published"):
        return {}
    reg = ctx.get(k["reg"]) or {}
    entries = {e["name"]: e for e in reg.get(k["list"], [])}
    probe = {p["host"]: p for p in ctx.get(k["probe"]) or []}
    evidence = load_evidence() if kind == "banks" else load_evidence(EVIDENCE_FILES[kind])
    out = {}
    for row in lock.get("banks", []):
        out[institution_slug(row["name"], kind)] = render_institution_page(
            row, entries.get(row["name"], {}), probe, evidence_for(row["name"], evidence), lock, ctx, kind)
    return out


def render_institution_table(lock: dict, ctx: dict, kind: str = "banks") -> tuple[str, str]:
    """A published institution table (banks: V2-M2; insurers: V2.1-M4), only when its lock says published: true.

    Banks: second column is the G-SIB bucket and the filters are region and G-SIB. Insurers: the lock's
    `country` holds the jurisdiction and `region` the line of business (life, P&C, ...)."""
    k = TABLE_KINDS[kind]
    tid = k["id"]
    rows_in = lock.get("banks", [])
    regions = sorted({b["region"] for b in rows_in if b.get("region")})
    rows = []
    for b in rows_in:
        hosts = ", ".join(f"{h} {v}" for h, v in b["hosts"].items()) or (
            "not probed yet" if (b.get("breakdown") or [[""]])[0][0] == "not probed yet" else "no answer")
        score = f'{b["score"]} <span class="muted small">({_e(b["grade"])})</span>' if b["score"] is not None else '<span class="muted">-</span>'
        star = (f'<a href="{_e(b["star_url"])}">★ {_e(b["star"])}</a>' if b["star"] and b["star_url"]
                else (f"★ {_e(b['star'])}" if b["star"] else ("" if b["reviewed"] else '<span class="muted small">not yet reviewed</span>')))
        if kind == "banks":
            second = f'bucket {b["gsib_bucket"]}' if b.get("gsib_bucket") else ""
            name_sub = b.get("country", "")
        elif kind == "custodians":
            second = ", ".join(_custodian_tokens(b["name"], ctx))
            name_sub = b.get("region", "")
        else:
            second = b.get("country", "")
            name_sub = b.get("region", "")
        rank_cell = b["rank"] if b.get("rank") is not None else "–"
        hv = list(b["hosts"].values())
        hyb = sum(1 for v in hv if v == "hybrid")
        pq = (f'<span class="hostdots" role="img" aria-label="{hyb} of {len(hv)} hosts with post-quantum key exchange">'
              + "".join(f'<i class="{"on" if v == "hybrid" else ""}"></i>' for v in hv) + f'</span><span class="muted small">{hyb} of {len(hv)}</span>'
              if hv else f'<span class="muted small">{_e(hosts)}</span>')
        rows.append(f'<tr data-rank="{b["rank"] if b.get("rank") is not None else 999}" data-name="{_e(b["name"].lower())}" data-region="{_e(b.get("region", ""))}" '
                    f'data-gsib="{"y" if b.get("gsib_bucket") else "n"}" data-star="{_e(b["star"] or "")}" '
                    f'data-score="{b["score"] if b["score"] is not None else -1}">'
                    f'<td class="num rank">{rank_cell}</td><td class="name"><a href="{institution_slug(b["name"], kind)}">{_e(b["name"])}</a><div class="sub">{_e(name_sub)}</div></td>'
                    f'<td class="type">{_e(second)}</td><td class="pq" title="{_e(hosts)}">{pq}</td><td class="plan">{star}</td>'
                    f'<td class="score">{_scorebar(b["score"])}</td><td class="go" aria-hidden="true">→</td></tr>')
    reg_opts = f'<option value="">{k["region"]}</option>' + "".join(f'<option value="{_e(r)}">{_e(r)}</option>' for r in regions)
    flag_sel = (f'<select id="{tid}-gsib" aria-label="Filter by {k["flag_label"]} status"><option value="">{k["flag_all"]}</option>'
                f'<option value="y">{k["flag_only"]}</option></select>') if k["flag_only"] else ""
    if kind == "banks":
        footer = (f'Bank list and hosts: {_e(lock.get("attribution", ""))} (<a href="{_e(lock.get("tracker", ""))}">tracker</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, host list adapted). '
                  "Scores cover public endpoints and what banks document; they cannot see interbank messaging, card authorisation, "
                  "hardware security modules or internal systems.")
    elif kind == "custodians":
        footer = ("Companies: the off-chain issuers and custodians behind custodial, fiat-backed and real-world-asset tokens in the CoinGecko top 100 "
                  f'(<a href="{_e(lock.get("source_url", ""))}">the rule</a>). The score covers the company\'s public sites and what it documents; '
                  "the tokens keep their chain scores in the Crypto section, and each company page links them.")
    elif kind == "neobanks":
        footer = ("Banks: digital-only banks with their own banking licence, no branch network and at least 10 million customers in their own "
                  f'latest report (<a href="{_e(lock.get("source_url", ""))}">the rule</a>); each counts customers its own way, so the list is '
                  "not a size ranking. Most customers bank in the app, which a TLS probe of public sites cannot see; several banks have no web login at all.")
    elif kind == "fmis":
        footer = ("Groups: our own selection of the largest exchange groups, CSDs and CCPs "
                  f'(<a href="{_e(lock.get("source_url", ""))}">how it was chosen</a>). Hosts come from links on each group\'s own pages. '
                  "Members trade, clear and settle over private networks and dedicated lines, so the score covers only the group's "
                  "public sites, member portals and developer APIs, and what it documents.")
    elif kind == "networks":
        footer = ("Networks: our own selection of card schemes, financial messaging and payment systems "
                  f'(<a href="{_e(lock.get("source_url", ""))}">how it was chosen</a>). Hosts come from links on each network\'s own pages. '
                  "Where a central bank runs the system, the settlement network is not on the public internet, so the score covers only "
                  "the operator's public sites and portals and what it documents.")
    else:
        footer = (f'Groups: the IAIS register of internationally active insurance groups (<a href="{_e(lock.get("source_url", ""))}">source</a>), '
                  "plus three of AM Best's ten largest insurers that are not on it. Hosts were found on each group's own site and reviewed by hand. "
                  "Scores cover public endpoints and what groups document; they cannot see internal systems or the data insurers keep.")
    filters = f'<select id="{tid}-region" aria-label="Filter {k["noun"]}">{reg_opts}</select>{flag_sel}'
    html = f"""
<section class="stack sector-table" data-sector="{tid}" aria-labelledby="{tid}-h">
<div class="row between"><h2 id="{tid}-h" class="small-h">{k["title"]}</h2><div class="row no-print">{filters}</div></div>
<div class="card flush"><table class="list" id="{tid}">
<thead><tr><th scope="col" class="num"><button type="button" class="sort" data-sort="rank">#</button></th>
<th scope="col"><button type="button" class="sort" data-sort="name">{INSTITUTION_KINDS[kind]["col"]}</button></th><th scope="col">{k["flag_label"]}</th>
<th scope="col">PQ key exchange</th><th scope="col"><button type="button" class="sort" data-sort="star">Plan</button></th>
<th scope="col"><button type="button" class="sort" data-sort="score">Score</button></th><th scope="col"><span class="sr">Open</span></th></tr></thead>
<tbody>{"".join(rows)}</tbody></table>
<div class="list-foot no-print"><button type="button" class="btn more">Show all {len(rows)} {k["noun"]}</button><span class="muted small shown" aria-live="polite"></span></div></div>
<p class="muted small">Probe of {_e(_fmt_date(lock.get("probe_date", "")))}, reviewed {_e(_fmt_date(lock.get("reviewed", "")))}. {footer}</p>
</section>"""
    script = ""
    return html, script


def render_bank_table(lock: dict, ctx: dict) -> tuple[str, str]:
    return render_institution_table(lock, ctx, "banks")


def render_institutions(ctx: dict) -> str:
    banks = ctx.get("banks") or {}
    blist = banks.get("banks", [])
    n_gsib = sum(1 for b in blist if b.get("gsib_bucket"))
    outside = banks.get("gsibs_outside_list") or []
    by_hand = [b["name"] for b in blist if b.get("added_by_hand")]
    plan = f'{_e(ctx["repo_url"])}/blob/main/docs/institutions-plan.md'
    pop = (f"{len(blist)} banks are in the list, {n_gsib} of them on the FSB's 2026 list of global systemically important banks"
           + (f" ({_e(_join(outside))} is the only one outside the top 100 and will be added)" if outside else "")
           + (f"; {_e(_join(by_hand))}, a G-SIB outside the top 100, is added so the G-SIB filter is complete" if by_hand else "") + "."
           if blist else "The list is being assembled.")
    lock = ctx.get("bank_lock") or {}
    published = bool(lock.get("published"))
    table_html, table_script = render_bank_table(lock, ctx) if published else ("", "")
    ilock = ctx.get("insurer_lock") or {}
    if ilock.get("published"):
        ih, iscript = render_institution_table(ilock, ctx, "insurers")
        table_html += ih
        table_script += iscript
    nlock = ctx.get("network_lock") or {}
    net_pub = bool(nlock.get("published"))
    if net_pub:
        nh, nscript = render_institution_table(nlock, ctx, "networks")
        table_html += nh
        table_script += nscript
    flock = ctx.get("fmi_lock") or {}
    fmi_pub = bool(flock.get("published"))
    if fmi_pub:
        fh, fscript = render_institution_table(flock, ctx, "fmis")
        table_html += fh
        table_script += fscript
    nblock = ctx.get("neobank_lock") or {}
    neo_pub = bool(nblock.get("published"))
    if neo_pub:
        bh, bscript = render_institution_table(nblock, ctx, "neobanks")
        table_html += bh
        table_script += bscript
    clock = ctx.get("custodian_lock") or {}
    cus_pub = bool(clock.get("published"))
    if cus_pub:
        ch, cscript = render_institution_table(clock, ctx, "custodians")
        table_html += ch
        table_script += cscript
    sectors = [(tid, label, len(lk.get("banks", []))) for tid, label, lk, on in [
        ("banks", "Banks", lock, published), ("insurers", "Insurers", ilock, ilock.get("published")),
        ("fmis", "Exchanges and clearing", flock, fmi_pub), ("custodians", "Token issuers", clock, cus_pub),
        ("networks", "Payment networks", nlock, net_pub), ("neobanks", "Neobanks", nblock, neo_pub)] if on]
    fin = _home_finance(ctx)
    repo = (ctx.get("repo_url") or REPO_URL).rstrip("/")
    scope = ("Banks, insurers, payment networks, market infrastructure, neobanks and the custodians and issuers behind top-100 tokens are scored here." if cus_pub else (
        "Banks, insurers, payment networks, market infrastructure and neobanks are scored here." if neo_pub else (
            "Banks, insurers, payment networks and market infrastructure are scored here." if fmi_pub else (
                "Banks, insurers and payment networks are scored here." if net_pub else (
                    "Banks and insurers are scored here; payment networks follow." if ilock.get("published") else
                    "Banks are scored here; insurers and payment networks follow."))))) if published else "It is being built; no results or scores are published yet."
    chips = "".join(f'<button type="button" data-tab="{tid}" aria-pressed="{"true" if i == 0 else "false"}">{_e(label)} <span>{n}</span></button>'
                    for i, (tid, label, n) in enumerate(sectors))
    head = (f"""<section class="page-head">
<div class="stack" style="gap:8px"><p class="eyebrow">{f"Traditional finance · {fin['total'] if fin else sum(n for _, _, n in sectors)} institutions" if ilock.get("published") else "Banks"}</p>
<h1>Is your bank ready?</h1></div>
<div class="row no-print"><a class="btn primary" href="#find">Find my bank</a><a class="btn" href="#how">How we score</a></div>
</section>""" if published else f"""<section class="page-head">
<div class="stack" style="gap:8px"><p class="eyebrow">Traditional finance · in preparation</p>
<h1>Banks, insurers and payment networks</h1></div>
<div class="row no-print"><a class="btn primary" href="{_e(plan)}">See the plan</a><a class="btn" href="#how">How we will score</a></div>
</section>""")
    tiles = (f"""<section class="tiles" aria-label="Key figures">
<div class="card tile"><b>{fin["total"]}</b><span>institutions</span></div>
<div class="card tile"><b>{fin["pq"]}</b><span>PQ key exchange</span></div>
<div class="card tile"><b>{fin["plan"]}</b><span>published plans</span></div></section>""" if published and fin else "")
    finder = (f"""<section class="stack" aria-label="Find an institution">
<div class="toolbar no-print">
<label class="search"><span class="sr">Find an institution</span><input type="search" id="find" placeholder="Find a bank, insurer, network…" autocomplete="off"></label>
<div class="filters chips" role="group" aria-label="Sector">{chips}</div>
</div>
{table_html}
<div class="legend"><span><i class="hd on"></i>Host with PQ key exchange</span><span><i class="hd"></i>Classical only</span><span>★ Published plan (no points)</span></div>
</section>""" if published else "")
    how = f"""<details class="card how" id="how"{"" if published else " open"}>
<summary><h2>{"How we score" if published else "How we will score"}</h2></summary>
<div class="stack">
<p class="small">{scope} Only what is live counts. An institution starts at 100 and loses 60 while its public sites authenticate with classical certificates (today every one, because no public certificate authority issues post-quantum certificates yet). It gains 10 when every observed host negotiates hybrid post-quantum key exchange (5 when some do), and 25 when it documents a production post-quantum deployment beyond its public website. Published plans earn a star, labelled discussion, proposal or scheduled and linked to the source, but no points until they are live.</p>
<p class="small">Who: the 100 largest banks in the world by total assets (S&amp;P Global Market Intelligence, April 2026). {pop} {"Insurers: the internationally active insurance groups on the IAIS register, plus three of AM Best's ten largest insurers that are not on it." if ilock.get("published") else ""} {f"Payment networks: {len(nlock.get('banks', []))} card schemes, messaging networks and payment systems, chosen by us." if net_pub else ""} {f"Market infrastructure: {len(flock.get('banks', []))} exchange groups, central securities depositories and central counterparties, chosen by us." if fmi_pub else ""} {f"Neobanks: the {len(nblock.get('banks', []))} digital-only banks with their own licence and at least 10 million customers." if neo_pub else ""} {f"Custodians and issuers: the {len(clock.get('banks', []))} companies behind custodial, fiat-backed and real-world-asset tokens in the CoinGecko top 100." if cus_pub else ""}</p>
<p class="small">What we look at: each public homepage, online login and published customer-data API (does it negotiate hybrid post-quantum key exchange, X25519MLKEM768, and what certificate does it present), and what the institution itself documents. Only ordinary connections, the same a browser makes; nothing is tested inside anyone's systems. The score cannot see interbank messaging, card authorisation, hardware security modules or internal systems.</p>
<p class="small">Cross-check: <a href="https://www.postquantumsecurity.org/trackers/bank-adoption.html">PostQuantumSecurity.org's bank adoption tracker</a> scans the public TLS of the same 100 banks; our bank list and hosts come from its data (CC BY 4.0), and our probe is checked against its results host by host{"." if published else " before anything is published."}</p>
<p class="small">Why now: the G7 Cyber Expert Group's roadmap for the financial sector (January 2026), the EU's coordinated roadmap (national plans by the end of 2026, high-risk uses migrated by the end of 2030), and US and UK guidance targeting 2030 to 2035. Full plan and milestones: <a href="{plan}">docs/institutions-plan.md</a>.</p>
</div></details>"""
    cards = f"""<section class="grid cta-cards" aria-label="Next steps">
<div class="card stack"><h3>Chain vs bank</h3><p class="muted small">Put a chain next to a bank.</p><a class="btn" href="compare.html">Compare</a></div>
<div class="card stack"><h3>Raw data</h3><p class="muted small">Every probe and score, on GitHub.</p><a class="btn" href="{_e(repo)}/tree/main/data">Open data</a></div>
<div class="card stack"><h3>Your institution?</h3><p class="muted small">Send a source, we fix it.</p><a class="btn" href="{_e(repo)}/issues/new?template=institution-correction.yml">Submit correction</a></div>
</section>"""
    body = f"""
{head}
{tiles}
{finder}
{how}
{cards}
"""
    table_script = """<script>
(function(){
  var q=document.getElementById('find'); if(!q) return;
  var tabs=[].slice.call(document.querySelectorAll('[data-tab]')), secs=[].slice.call(document.querySelectorAll('.sector-table'));
  var active=tabs.length?tabs[0].dataset.tab:'', LIMIT=20, order={'scheduled':3,'proposal':2,'discussion':1,'':0};
  var st=secs.map(function(s){var t=s.querySelector('table');return {s:s,t:t,rows:[].slice.call(t.tBodies[0].rows),k:'rank',d:1,all:false,
    reg:s.querySelector('select[id$="-region"]'),gs:s.querySelector('select[id$="-gsib"]'),more:s.querySelector('.more'),shown:s.querySelector('.shown')};});
  function v(x,r){ if(x.k==='rank'||x.k==='score') return +r.dataset[x.k]; if(x.k==='star') return order[r.dataset.star]; return r.dataset.name; }
  function apply(){
    var f=q.value.trim().toLowerCase();
    st.forEach(function(x){
      var n=0, narrowed=!!(f||(x.reg&&x.reg.value)||(x.gs&&x.gs.value));
      x.rows.slice().sort(function(a,b){var p=v(x,a),o=v(x,b);return p<o?-x.d:p>o?x.d:(+a.dataset.rank)-(+b.dataset.rank);}).forEach(function(r){
        var ok=(!f||r.dataset.name.indexOf(f)>=0)&&(!x.reg||!x.reg.value||r.dataset.region===x.reg.value)&&(!x.gs||!x.gs.value||r.dataset.gsib===x.gs.value);
        if(ok) n++; r.hidden=!ok||(!narrowed&&!x.all&&n>LIMIT); x.t.tBodies[0].appendChild(r);});
      x.more.hidden=narrowed||x.all||n<=LIMIT;
      x.shown.textContent=narrowed?n+' of '+x.rows.length:'';
      x.s.hidden=f?n===0:x.s.dataset.sector!==active;
    });
  }
  st.forEach(function(x){
    x.t.querySelectorAll('button.sort').forEach(function(b){b.addEventListener('click',function(){
      if(b.dataset.sort===x.k){x.d=-x.d;}else{x.k=b.dataset.sort;x.d=(x.k==='score'||x.k==='star')?-1:1;} apply();});});
    if(x.reg) x.reg.addEventListener('change',apply); if(x.gs) x.gs.addEventListener('change',apply);
    x.more.addEventListener('click',function(){x.all=true;apply();});
  });
  tabs.forEach(function(b){b.addEventListener('click',function(){active=b.dataset.tab;q.value='';
    tabs.forEach(function(c){c.setAttribute('aria-pressed',String(c===b));}); apply();});});
  q.addEventListener('input',apply);
  apply();
})();
</script>""" if published else ""
    return page("Traditional finance", "institutions.html", body, ctx, scripts=table_script)


def render_learn(md: str, ctx: dict) -> str:
    docs = f'{ctx["repo_url"]}/blob/main/docs/'
    md = re.sub(r"\]\((?!https?://|#)([\w.-]+\.md)", lambda m: f"]({docs}{m.group(1)}", md)
    title, body = markdown_to_html(md)
    intro, _, rest = body.partition("\n")
    toc = "".join(f'<li><a href="#{_e(_slug(h))}">{_e(h)}</a></li>' for h in re.findall(r"^## (.+)$", md, re.M))
    html = f"""<article class="explainer stack">
<p class="eyebrow">Learn</p>
<h1>{_md_inline(title)}</h1>
{intro}
<nav class="card toc no-print" aria-label="Contents"><p class="small muted">Contents</p><ol class="small">{toc}</ol></nav>
{rest}
</article>"""
    return page("Learning path", "learn.html", html, ctx)


def _breakdown(report: dict | None) -> str:
    items = (report or {}).get("readiness", {}).get("breakdown") or []
    cards = []
    for label, pts in items:
        if label == "baseline":
            label = "Starting point"
        elif label.startswith("migration plan: "):
            label = "Public plan: " + STAGES.get(label.split(": ", 1)[1], ("", label))[1].lower()
        elif label.startswith("mitigation: "):
            label = label.split(": ", 1)[1]
        sign = "+" if pts > 0 and cards else ("−" if pts < 0 else "")
        cards.append(f"<div><b>{sign}{abs(pts)}</b><span class=\"small\">{_e(label)}</span></div>")
    return "".join(cards)


def _revision_links(profile: Profile, report: dict) -> str:
    if report.get("revisions"):
        repos = {n: split_ref(u)[0] for n, u in profile.repos}
        return ", ".join(
            f'<a href="{_e(repos.get(n, ""))}/commit/{_e(r)}">{_e(n)} {_e(r[:7])}</a>'
            for n, r in report["revisions"].items())
    rev = report.get("revision")
    return f'<a href="{_e(split_ref(profile.repo)[0])}/commit/{_e(rev)}">{_e(rev[:7])}</a>' if rev else "not recorded"


PB_STATUS_CLASS = {"mainnet": "live", "released": "released", "testnet": "released", "spec": "plan", "research": "discussion"}


def pb_chip(status: str) -> str:
    return f'<span class="chip s-{PB_STATUS_CLASS.get(status, "none")}">{_e(STATUS_LABELS.get(status, status))}</span>'


def render_advice(groups, problems: dict[str, set[str]], ctx: dict) -> str:
    if not groups:
        return ""
    pb = ctx["playbook"]
    parts = []
    for tag, entries in groups:
        comps = sorted(problems.get(tag, ()))
        why = f'<p class="small muted">Found in: {_e(", ".join(comps[:3]))}{" and more" if len(comps) > 3 else ""}.</p>' if comps else ""
        items = "".join(
            f'<li><div class="row" style="gap:8px">{pb_chip(e.status)}<a href="playbook.html#{_e(e.id)}"><b>{_e(e.project)}</b>: {_e(e.title)}</a></div>'
            f'<p class="small" style="color:var(--ink-3);margin-top:4px">{_e(e.lesson)}</p></li>' for e in entries)
        parts.append(f'<div class="stack" style="gap:8px"><h3>{_e(pb.problems[tag])}</h3>{why}<ul class="plain bare">{items}</ul></div>')
    return (f'<section class="card stack" aria-labelledby="pb-h"><h2 id="pb-h">What other chains have done for the same problems</h2>'
            f'<p class="small muted">Prior art matched to this chain by what the scan found. A pointer, not a recommendation: '
            f'read the trade-offs and sources in the <a href="playbook.html">playbook</a>.</p>'
            f'<div class="grid wide">{"".join(parts)}</div></section>')


def disclosure_groups(kind: str, ctx: dict) -> list[dict]:
    k = kind if kind in ("custodial", "rwa", "closed", "token") else "closed"
    return [g for g in ctx["disclosure"]["groups"] if k in g["kinds"]]


def render_disclosure(kind: str, ctx: dict, title: str = "Questions to ask the issuer") -> str:
    groups = disclosure_groups(kind, ctx)
    k = kind if kind in ("custodial", "rwa", "closed", "token") else "closed"
    body = "".join(
        f'<div class="stack" style="gap:8px"><h3>{_e(g["title"])}</h3><ol class="plain small">' +
        "".join(f'<li><b>{_e(q["q"])}</b><br><span class="muted">{_e(q["why"])}</span></li>'
                for q in g["questions"] if k in q.get("kinds", g["kinds"])) +
        "</ol></div>" for g in groups)
    return (f'<section class="card stack" aria-labelledby="dc-h"><h2 id="dc-h">{_e(title)}</h2>'
            f'<p class="small muted">Its exposure cannot be read from public code alone. These questions come from the '
            f'<a href="disclosure.html">disclosure checklist</a>; each says why the answer matters.</p>'
            f'<div class="grid wide">{body}</div></section>')


STALE_DAYS = 14  # weekly jobs: two missed runs before a source counts as stale


def _days(iso: str, now: datetime) -> int | None:
    try:
        d = datetime.fromisoformat(str(iso)[:10]).replace(tzinfo=timezone.utc)
    except ValueError:
        return None
    return (now - d).days


def freshness(ctx: dict, now: datetime) -> list[dict]:
    """What on the site is older than it should be, or missing from this run.

    Each item: {"scope": "site" | "keys:<chain>" | "scan:<profile>", "text": plain sentence}.
    """
    from pqcouncil.onchain import CHAIN_NAMES

    out = []
    age = _days(ctx.get("snapshot", ""), now)
    if age is not None and age > STALE_DAYS:
        out.append({"scope": "site", "text": f"Ranks and the asset list are from {ctx['snapshot_h']}, {age} days ago; "
                    "the weekly registry refresh has not been merged since."})
    for snap in ctx.get("key_holders") or []:
        age = _days(snap.get("read_at", ""), now)
        if age is not None and age > STALE_DAYS:
            name = CHAIN_NAMES.get(snap.get("chain", "ethereum"), snap.get("chain", ""))
            out.append({"scope": f"keys:{snap.get('chain', 'ethereum')}",
                        "text": f"Key holders on {name} were last read on {snap['read_at']} ({age} days ago); "
                        "later reads failed, so the previous snapshot is shown."})
    for sk in (ctx.get("run") or {}).get("skipped", []):
        out.append({"scope": f"scan:{sk['what']}",
                    "text": f"{sk['what']} could not be scanned in this run ({sk['reason']}); its results are missing."})
    for c in ctx.get("score_diff") or []:
        if c.get("was") is not None and c.get("now") is not None:
            out.append({"scope": f"scan:{c['profile']}",
                        "text": f"The {c['profile']} score changed from {c['was']} to {c['now']} since its last review "
                        f"({c['change']}); the change is not reviewed yet."})
    for p in ctx.get("pins") or []:
        if p.get("state") in ("drift", "review", "error"):
            label = {"drift": "no longer matches what the chain runs", "review": "is due for review",
                     "error": "could not be checked"}[p["state"]]
            out.append({"scope": f"scan:{p['where']}",
                        "text": f"The pinned {p['name']} source for {p['where']} {label}: {p.get('detail', '')}."})
    return out


def render_freshness(ctx: dict, scopes: tuple[str, ...] | None = None) -> str:
    """Warning card: everything (scopes=None) on the overview, matching scopes elsewhere."""
    items = [f for f in ctx.get("fresh") or [] if scopes is None or f["scope"] in scopes]
    if not items:
        return ""
    lis = "".join(f"<li>{_e(f['text'])}</li>" for f in items)
    return (f'<div class="card stale stack" role="status" style="gap:6px"><p class="small"><b>Some data is out of date</b></p>'
            f'<ul class="plain small">{lis}</ul></div>')


def _load_key_holders() -> list[dict]:
    from pqcouncil.batch import load_key_holder_snapshots

    return load_key_holder_snapshots()


def render_exposure(chains: list[str], ctx: dict) -> str:
    """Published estimates of value behind already-revealed keys (rules/exposure.yaml)."""
    exps = [ctx["exposure"][c] for c in dict.fromkeys(chains) if c in ctx["exposure"]]
    if not exps:
        return ""
    parts = []
    for x in exps:
        rows = "".join(
            f'<tr><td class="name">{_e(e.figure)}</td><td class="small">{_e(e.scope)}</td>'
            f'<td class="small">{_e(e.data)}</td><td class="small"><a href="{_e(e.source_url)}">{_e(e.source_title)}</a></td></tr>'
            for e in x.estimates)
        parts.append(f'<p>{_e(x.summary)}</p><div class="table"><table><thead><tr><th scope="col">Estimate</th>'
                     f'<th scope="col">What is counted</th><th scope="col">Data</th><th scope="col">Source</th></tr></thead>'
                     f'<tbody>{rows}</tbody></table></div>')
    return ('<section class="card stack" aria-labelledby="exp-h"><h2 id="exp-h">Value behind keys that are already public</h2>'
            + "".join(parts) +
            '<p class="small muted">Figures are copied from published research; PQ Council does not measure them. '
            'Each source counts something different, which is why the numbers differ.</p></section>')


# ---------- "In plain words": a short answer for holders ----------

_UTXO_SHIELDED = {"zcash", "monero"}
# Chains whose address is the Ed25519 public key itself (plus a checksum).
_ADDRESS_IS_KEY = {"solana": "SOL", "algorand": "ALGO", "stellar": "XLM"}


def plain_chain(a: Asset, ctx: dict) -> list[str]:
    """Two or three sentences a holder can act on, from facts the tool already has."""
    if not a.profiles:
        return []
    p = a.profiles[0]
    chain = p.chain
    exp = ctx.get("exposure", {}).get(chain)
    out: list[str] = []
    if chain in _ADDRESS_IS_KEY:
        out.append(f"On {a.name}, an address is its public key, so every account that holds {a.symbol} is already visible "
                   "to a future quantum attacker. Safety has to come from the protocol, not from habits.")
    elif p.model == "utxo" and chain not in _UTXO_SHIELDED:
        out.append(f"Your {a.symbol} is only exposed once its public key is on-chain: after you spend from an "
                   "address, when an address is reused, or in output types that show the key. Using each address "
                   "once and leaving nothing behind on spent addresses keeps it hidden until you spend.")
    elif p.model == "utxo":
        out.append(f"{a.name} hides amounts and addresses, but its transparent and signing keys use classical "
                   "cryptography that a quantum computer breaks; recorded transactions could be analysed later.")
    else:
        out.append(f"Once an account on {a.name} has signed a transaction, its public key is on-chain, so any "
                   "account that has ever been used is exposed to a future quantum attacker.")
    if exp:
        out.append("Published estimates: " + exp.estimates[0].figure + ".")
    live = [e for e in ctx["playbook"].entries if e.status == "mainnet" and set(e.own) & {x.id for x in a.profiles}]
    if live:
        out.append(f"A post-quantum option already works on {a.name}'s mainnet ({live[0].title.rstrip('.')}); "
                   "moving to it is the safest step today.")
    else:
        out.append(f"{a.name} has no post-quantum accounts on mainnet yet. {STAGE_HELP.get(a.stage, '')}".strip())
    return out


def plain_token(a: Asset, ctx: dict) -> list[str]:
    from pqcouncil.onchain import CHAIN_NAMES, _holder_from_dict

    hosts = _join([i.name for i in a.host_infos]) if a.host_infos else ""
    out = []
    if hosts:
        out.append(f"Your {a.symbol} sits in an account on {hosts}, and it is exactly as exposed as that account: "
                   "the token adds no protection of its own.")
    kinds = []
    for snap in ctx.get("key_holders") or []:
        t = (snap.get("tokens") or {}).get(a.symbol)
        if not t or t.get("error") or not t.get("roles"):
            continue
        summ = [_holder_from_dict(h).summary() for h in t["roles"].values()]
        name = CHAIN_NAMES.get(snap.get("chain", ""), "")
        other = _other_issuer(snap.get("chain", ""), a.symbol)
        if other:
            kinds.append(f"on {name} this token is issued by {other}, whose keys are listed on this page")
            continue
        if any(x.startswith("single key") for x in summ):
            kinds.append(f"on {name} some of the issuer's powers sit with single keys")
        elif any("multisig" in x for x in summ):
            kinds.append(f"on {name} the issuer's powers sit with multisigs of ordinary keys")
        elif any(x.startswith("timelock") for x in summ):
            kinds.append(f"on {name} the issuer's changes go through a timelock")
    if kinds:
        out.append("Separately, the issuer can mint, freeze or upgrade with keys a quantum computer could also "
                   "recover: " + "; ".join(kinds) + ".")
    elif a.kind in ("token", "rwa"):
        out.append("Separately, the issuer's admin keys (mint, freeze, upgrade) are ordinary keys too; who holds "
                   "them has not been read for this token yet.")
    return out


def _other_issuer(chain: str, symbol: str) -> str:
    """Issuer named in rules/key_holders_<chain>.yaml when it is not the token's own (e.g. Binance-Peg)."""
    from pqcouncil.onchain import load_targets

    try:
        return next((t.get("issuer", "") for t in load_targets(chain=chain) if t["symbol"] == symbol), "") \
            if chain not in ("solana", "tron") else ""
    except FileNotFoundError:
        return ""


def render_evidence(a: Asset, ctx: dict | None = None) -> str:
    """The evidence ladder for one asset (docs/plan-2027.md, P1): the level, what each step means, and the artifacts."""
    ev = a.evidence
    if ev is None:
        return ""
    steps = ""
    for i, lv in enumerate(EV_LEVELS):
        if lv == "none":
            continue
        cls = ("on" if i <= ev.rank else "") + (" cur" if i == ev.rank else "")
        cur = ' aria-current="step"' if i == ev.rank else ""
        steps += f'<li class="{cls.strip()}"{cur} title="{_e(EV_MEANING[lv])}">{_e(EV_LABELS[lv])}</li>'
    links = (ctx or {}).get("links") or {}
    arts = "".join(f'<li><span class="chip kind">{_e(x.to_dict()["kind_label"])}</span> <a href="{_e(x.url)}">{_e(x.ref)}</a>'
                   f'{_link_status(links.get(x.url))}</li>' for x in ev.artifacts)
    arts_html = f'<ul class="plain small artifacts">{arts}</ul>' if arts else '<p class="small muted">No artifact found.</p>'
    origin = ("Follows " + _e(ev.via) + ", its host chain with the weakest evidence." if ev.via else
              "Derived from the stage: no reviewed evidence entry yet." if ev.derived else
              f"Reviewed {_e(_fmt_date(ev.reviewed))}." if ev.reviewed else "")
    return f"""<section class="card stack evidence" aria-labelledby="ev-h"><h2 id="ev-h">How strong is the proof?</h2>
<p><strong>{_e(ev.label)}</strong> <span class="muted small">{_e(EV_MEANING[ev.level])}</span></p>
<ol class="ladder" aria-label="Evidence levels, weakest to strongest">{steps}</ol>
{f'<p class="small">{_e(ev.note)}</p>' if ev.note and not ev.derived else ""}{arts_html}
<p class="small muted">{origin} The level shows what we can point to, not what a project promises, and never changes the score.
<a href="method.html#evidence">How levels are set</a></p>
{_last_verified(a, ctx or {})}</section>"""


def _link_status(entry: dict | None) -> str:
    """P3: what the weekly link check found for one cited URL."""
    if not entry:
        return ""
    when = _e(_fmt_date(entry.get("checked", "")))
    if entry.get("ok"):
        return f' <span class="muted">· link checked {when}</span>'
    code = entry.get("status") or "unreachable"
    return f' <span class="chip warn">link broken ({_e(code)}) on {when}</span>'


def _last_verified(a: Asset, ctx: dict) -> str:
    """P3: when each kind of claim on this page was last checked."""
    parts = []
    if a.profiles and ctx.get("lock_reviewed"):
        parts.append(f"score reviewed {_e(_fmt_date(ctx['lock_reviewed']))}")
    if a.evidence and a.evidence.reviewed and not a.evidence.derived:
        parts.append(f"evidence reviewed {_e(_fmt_date(a.evidence.reviewed))}")
    if ctx.get("links_checked"):
        parts.append(f"links checked {_e(_fmt_date(ctx['links_checked']))}")
    if ctx.get("snapshot_h"):
        parts.append(f"rank from {_e(ctx['snapshot_h'])}")
    return (f'<p class="small muted"><strong>Last verified:</strong> {" · ".join(parts)}. '
            f'<a href="method.html#freshness">How we keep data fresh</a></p>') if parts else ""


def render_history(a: Asset, ctx: dict) -> str:
    """P4: every change to this chain's reviewed score, with the reason, from the history of data/score-lock.json."""
    if not a.history:
        return ""
    repo = ctx.get("repo_url", "")
    blocks = []
    for pid, project, changes in a.history:
        items = []
        for c in reversed(changes):
            delta = ("first reviewed" if c.delta is None else f"{'+' if c.delta > 0 else ''}{c.delta}")
            what = "".join(f"<li>{_e(x)}</li>" for x in c.added[:4]) + "".join(f"<li><s>{_e(x)}</s></li>" for x in c.removed[:4])
            items.append(f'<li><p><strong>{_e(_fmt_date(c.date))}</strong> · score <strong>{_e(c.score)}</strong> '
                         f'<span class="muted">({_e(delta)})</span></p>'
                         f'<p class="small"><a href="{_e(repo)}/commit/{_e(c.commit)}">{_e(c.reason)}</a></p>'
                         f'{f"<ul class=small>{what}</ul>" if what else ""}</li>')
        title = f'<h3 class="small" style="margin:0">{_e(project)}</h3>' if len(a.history) > 1 else ""
        blocks.append(f'{title}<ol class="history">{"".join(items)}</ol>')
    return f"""<section class="card stack" aria-labelledby="hist-h"><h2 id="hist-h">How has the score changed?</h2>
{"".join(blocks)}
<p class="small muted">Every change is a reviewed pull request to <code>data/score-lock.json</code>; the reason links to it.
Follow changes by RSS: <a href="feeds/{_e(a.slug[:-5])}.xml">this asset</a> · <a href="feed.xml">all assets</a>.</p></section>"""


VERDICTS = {
    "agree": ("live", "Agree"),
    "we_updated": ("plan", "We updated"),
    "we_are_stricter": ("discussion", "We are stricter"),
    "we_found_more": ("released", "We found more"),
    "unverified": ("none", "To check"),
}


def load_comparison() -> dict:
    from importlib import resources
    return yaml.safe_load(resources.files("pqcouncil.rules").joinpath("comparison.yaml").read_text(encoding="utf-8")) or {}


def comparison_rows(assets: list["Asset"], ctx: dict) -> list[dict]:
    """P2: one row per audited chain, joining the trackers' entries with our evidence level."""
    comp = ctx.get("comparison") or {}
    by_sym = {a.symbol: a for a in assets}
    rows = []
    for sym, c in (comp.get("chains") or {}).items():
        a = by_sym.get(sym)
        rows.append({"symbol": sym, "name": a.name if a else sym, "rank": a.rank if a else None,
                     "page": a.slug if a else None,
                     "ours": a.evidence.label if a and a.evidence else "Not covered",
                     "ours_level": a.evidence.level if a and a.evidence else None,
                     "cmc": c.get("cmc") or "", "defillama": c.get("defillama") or "", "verdict": c["verdict"],
                     "verdict_label": VERDICTS[c["verdict"]][1], "note": " ".join(str(c.get("note", "")).split()),
                     "sources": c.get("sources") or []})
    return sorted(rows, key=lambda r: r["rank"] or 999)


def render_trackers(assets: list["Asset"], ctx: dict) -> str:
    """P2 comparison audit: the 20 largest chains against the public post-quantum trackers."""
    comp = ctx.get("comparison") or {}
    tr = comp.get("trackers") or {}
    rows = comparison_rows(assets, ctx)
    count = lambda v: sum(1 for r in rows if r["verdict"] == v)  # noqa: E731
    tiles = [(count("agree"), "agree"), (count("we_updated"), "we updated after checking"), (count("we_are_stricter") + count("unverified"), "we hold back or still check")]
    summary, details = [], []
    for r in rows:
        anchor = f"cmp-{r['symbol'].lower()}"
        line = (f'<p class="small"><strong>PQ Council:</strong> {_e(r["ours"])}<br><strong>CoinMarketCap:</strong> {_e(r["cmc"] or "not in its first rows")}'
                f'<br><strong>DefiLlama:</strong> {_e(r["defillama"])}</p>')
        summary.append(_summary_card(f'{r["name"]} ({r["symbol"]})', f'#{r["rank"]} in the top 100', VERDICTS[r["verdict"]], line, anchor))
        srcs = "".join(f'<li><a href="{_e(s["url"])}">{_e(s["url"].split("/")[2])}</a> <span class="muted">read {_e(_fmt_date(str(s.get("read", ""))))}</span></li>'
                       for s in r["sources"])
        link = f'<a class="btn" href="{_e(r["page"])}">Open {_e(r["name"])}</a>' if r["page"] else ""
        details.append(f'<details class="card" id="{_e(anchor)}"><summary><strong>{_e(r["name"])}</strong> · {_e(r["verdict_label"])}</summary>'
                       f'<div class="stack"><p>{_e(r["note"])}</p>{f"<ul class=small>{srcs}</ul>" if srcs else ""}{link}</div></details>')
    def tracker_line(k: str) -> str:
        x = tr.get(k) or {}
        status = f' {_e(x["how"])}' if x.get("status") else f' Read {_e(_fmt_date(str(x.get("read", ""))))} ({_e(x.get("their_date", ""))}). {_e(x.get("how", ""))}.'
        return f'<li><a href="{_e(x.get("url", ""))}">{_e(x.get("name", k))}</a>.{status}</li>'
    note = (f'Compared on {_e(_fmt_date(str(comp.get("reviewed", ""))))}: the 20 largest chains in our top 100 that have their own plan. '
            "Each tracker's entry is quoted as it showed that day, in its own terms; ours is the evidence level. Where a tracker was ahead, we checked the primary source and updated our data. "
            '<ul class="plain small">' + "".join(tracker_line(k) for k in ("cmc", "defillama", "altlayer")) + "</ul>")
    ctas = [("Evidence levels", "What each level needs, and the rules behind them.", "Method", "method.html#evidence"),
            ("All chains", "Every chain in the top 100 with its level and score.", "Blockchain", "crypto.html"),
            ("Something wrong?", "Send a correction with a public source.", "Dispute", "disputes.html")]
    body = _security_page("Comparison audit", "How do we compare with other trackers?", "comparison.yaml", tiles, summary, details, note, ctas, ctx)
    return page("How do we compare with other trackers?", "trackers.html", body, ctx, scripts=OPEN_DETAILS_SCRIPT)


STACK_LAYERS = [("User keys and wallets", {"wallet", "core-crypto"}), ("Consensus and validator keys", {"consensus"}),
                ("Node network", {"p2p-transport"})]


def stack_layers(report: dict) -> list[tuple[str, int, int]]:
    """P6: per stack layer, production files with quantum-breakable signatures and with post-quantum code."""
    out = []
    for label, layers in STACK_LAYERS:
        broken = pq = 0
        for f in report.get("findings", []):
            if f.get("layer") not in layers or not any(not h.get("comment") for h in f.get("hits", [])):
                continue
            broken += f.get("status") == "shor-broken"
            pq += f.get("status") == "pq"
        out.append((label, broken, pq))
    return out


def _layer_text(broken: int, pq: int) -> str:
    if broken and pq:
        return f"Classical signatures in {broken} files; post-quantum code present in {pq}"
    if broken:
        return f"Classical signatures in {broken} files; no post-quantum code"
    if pq:
        return f"Post-quantum code in {pq} files; no classical signatures found"
    return "No matches in the files we classify as this layer (see the inventory)"


def render_fullstack(a: "Asset", ctx: dict) -> str:
    """P6: one view per chain joining every layer the site covers."""
    if a.coverage not in ("client", "documented"):
        return ""
    repo = ctx.get("repo_url", "")
    rows = []
    scanned = [(p, stack_layers(rep)) for p, rep in zip(a.profiles, a.chain_reports or []) if rep]
    for i, (label, _) in enumerate(STACK_LAYERS):
        if not scanned:
            break
        if len(scanned) == 1:
            p, layers = scanned[0]
            rows.append((label, _e(_layer_text(layers[i][1], layers[i][2])), f'{_e(repo)}/blob/main/reports/chains/{_e(p.id)}.md'))
            continue
        broken = [(p, l[i][1]) for p, l in scanned if l[i][1]]
        pq = [(p, l[i][2]) for p, l in scanned if l[i][2]]
        part = lambda xs: ", ".join(f"{_e(p.id)} {n}" for p, n in xs)  # noqa: E731
        text = (f"Classical signatures in {len(broken)} of {len(scanned)} clients ({part(broken)} files)" if broken
                else f"No classical signatures found in the {len(scanned)} clients")
        text += f"; post-quantum code in {part(pq)} files" if pq else "; no post-quantum code"
        rows.append((label, text, ""))
    if a.evidence:
        rows.append(("Migration plan", f"{_e(a.evidence.label)}", "#ev-h"))
    chain_ids = {h for h, pids in HOST_PROFILES.items() if any(p.id in pids for p in a.profiles)}
    assets = list((ctx.get("assets_by_sym") or {}).values())
    bdata = ctx.get("bridges") if ctx.get("bridges") is not None else _load_rule("bridges.yaml")
    bridges = [b for b in ((bdata or {}).get("bridges") or []) if (b.get("onchain") or {}).get("chain") in chain_ids]
    if bridges:
        rows.append(("Bridges with contracts here", "; ".join(f'{_e(b["name"])}: {_e(b.get("threshold", ""))}, {"classical signatures" if b.get("classical") else "signers vary"}'
                                                           for b in bridges), "bridges.html"))
    libs = [l for l in _libraries(ctx) if any(u.get("profile") in {p.id for p in a.profiles} for u in l.get("used_by") or [])]
    if libs:
        rows.append(("Post-quantum libraries in the code", ", ".join(_e(l["name"]) for l in libs), "libraries.html"))
    tokens = [t for t in assets if chain_ids & set(t.hosts)] if chain_ids else []
    if tokens:
        names = ", ".join(f'<a href="{_e(t.slug)}">{_e(t.symbol)}</a>' for t in tokens[:8]) + (f" and {len(tokens) - 8} more" if len(tokens) > 8 else "")
        rows.append((f"Tokens issued here ({len(tokens)})", f"{names}: each follows this chain's keys and its own issuer's keys", ""))
    comp = ((ctx.get("comparison") or {}).get("chains") or {}).get(a.symbol)
    if comp:
        rows.append(("Other trackers", f'CoinMarketCap: {_e(comp.get("cmc") or "not listed")} · DefiLlama: {_e(comp.get("defillama") or "not listed")}',
                     f"trackers.html#cmp-{a.symbol.lower()}"))
    rows.append(("Wallets and HSMs", "Hardware wallets and key stores are reviewed across chains", "wallets.html"))
    if len(rows) <= 1:
        return ""
    items = "".join(f'<li><span class="stack-label">{_e(l)}</span><span>{v}{f" <a href={chr(34)}{_e(h)}{chr(34)}>Details</a>" if h else ""}</span></li>'
                    for l, v, h in rows)
    return f"""<section class="card stack" aria-labelledby="stack-h"><h2 id="stack-h">The full stack</h2>
<p class="small muted">Every layer we cover for {_e(a.name)}, in one place: keys in the node code, the plan, bridges, libraries and the tokens that depend on it.</p>
<ul class="fullstack">{items}</ul></section>"""


def render_plain(lines: list[str]) -> str:
    if not lines:
        return ""
    return ('<div class="card stack plain-words" style="gap:6px"><h2 class="small" style="margin:0">In plain words</h2>'
            + "".join(f"<p>{_e(x)}</p>" for x in lines) + "</div>")


def render_chain(a: Asset, ctx: dict) -> str:
    risk_cards = "".join(
        f'<div class="card risk"><div class="row"><h3>{_e(r.title)}</h3><span class="chip l-{r.level}">{r.level}</span></div>'
        f'<p class="small" style="color:var(--ink-3)">{_e(r.text)}</p></div>' for r in a.risks[:6])
    if len(a.risks) > 6:
        risk_cards += (f'<p class="small muted" style="align-self:center">{len(a.risks) - 6} more areas are listed in the '
                       'technical report below.</p>')
    if not risk_cards:
        risk_cards = '<p class="muted">The scan found no quantum-vulnerable code on paths that move funds or reach consensus.</p>'
    mits = [m.description for p in a.profiles for m in p.mitigations]
    mit_html = ("<h3>Protections available today</h3><ul class=\"plain small\">" +
                "".join(f"<li>{_e(m)}</li>" for m in dict.fromkeys(mits)) + "</ul>") if mits else ""
    src = (f'<p class="small muted">Source: <a href="{_e(a.plan_url)}">{_e(_host(a.plan_url))}</a></p>'
           if a.plan_url else '<p class="small muted">No public source found.</p>')
    acts = "".join(f"<li>{_e(x)}</li>" for x in a.actions[:6])
    tech = []
    for p, rep in zip(a.profiles, a.chain_reports):
        tech.append(f"""<div class="stack" style="gap:8px"><h3>{_e(p.project)}</h3><dl class="facts">
<dt>Source code</dt><dd>{_revision_links(p, rep) if rep else "not scanned"}</dd>
<dt>Files scanned</dt><dd>{_e(rep.get("files_scanned", "–"))}</dd>
<dt>Progress</dt><dd>{_e(rep.get("readiness", {}).get("score", "–"))} / 100</dd>
<dt>Full report</dt><dd><a href="{_e(ctx["repo_url"])}/blob/main/reports/chains/{_e(p.id)}.md">code locations to migrate</a></dd>
</dl><div class="breakdown">{_breakdown(rep)}</div></div>""")
    note = f'<p class="small muted">Note: {_e(a.note)}.</p>' if a.note else ""
    problems: dict[str, set[str]] = {}
    for p, rep in zip(a.profiles, a.chain_reports):
        for tag, comps in chain_problems(p, rep).items():
            problems.setdefault(tag, set()).update(comps)
    advice_html = render_advice(advice(ctx["playbook"], set(problems), {p.id for p in a.profiles}), problems, ctx)
    clients = ""
    if len(a.profiles) > 1:
        names = _join([p.project for p in a.profiles])
        clients = (f'<p class="small muted">Clients scanned: {_e(names)}. The chain is only as ready as its least '
                   'prepared major client, so progress shows the lowest client score.</p>')
    body = f"""
<a href="crypto.html" class="no-print small">← Blockchain</a>
<section class="row between" style="gap:24px">
<div class="stack" style="max-width:820px">
<div class="row"><h1>{_e(a.name)}</h1><span class="muted">{_e(a.symbol)} · rank {a.rank} · {_e(KIND_LABELS.get(a.kind, a.kind))}</span>{chip(a.stage)}</div>
<p class="lede">{_e(a.headline)}</p>{render_plain(plain_chain(a, ctx))}{note}{clients}
</div>
<div class="card kpi" style="min-width:220px"><span class="muted small">Migration progress</span>
<span class="v">{_e(a.score if a.score is not None else "–")} <small>/ 100</small></span>
<span class="muted small">Scanned {_e(ctx["scanned_h"])}</span></div>
</section>{render_freshness(ctx, tuple(f"scan:{p.id}" for p in a.profiles) + (f"scan:{a.symbol}",))}
<section class="stack" aria-labelledby="risk-h"><h2 id="risk-h">What is at risk</h2>
<p class="muted small">High: an attacker could move funds or rewrite consensus. Medium: node integrity. Low: privacy of network traffic.</p>
<div class="grid risks">{risk_cards}</div></section>
{render_exposure([p.chain for p in a.profiles], ctx)}
<section class="grid wide">
<div class="card stack"><h2>Where the migration stands</h2>
<div class="row">{chip(a.stage)}</div>
<p>{_e(a.plan)}</p>
<p class="small muted">{_e(STAGE_HELP.get(a.stage, ""))}</p>
{src}{mit_html}</div>
<div class="card stack actions"><h2>What you can do now</h2>
<div><span class="who">Holders</span><ul class="plain small">{acts or "<li>No project-specific action is available yet; keep keys on addresses that have not exposed them where the chain allows it.</li>"}</ul></div>
<div><span class="who">Treasuries and custodians</span><ul class="plain small">
<li>Ask your custodian and wallet vendors when they will support {_e(a.name)}'s post-quantum keys, and how they will move existing balances.</li>
<li>List which of your addresses have already exposed their public key, and track the plan source above for dates.</li></ul></div>
<div><span class="who">Builders</span><ul class="plain small">
<li>Keep admin and upgrade keys in multisigs or smart accounts that can switch to new signature schemes.</li>
<li>Avoid designs that make a key permanent, such as fixed signer sets in contracts and bridges.</li></ul></div>
</div></section>
{render_evidence(a, ctx)}
{render_fullstack(a, ctx)}
{render_history(a, ctx)}
{advice_html}
<section class="card stack" aria-labelledby="tech-h"><h2 id="tech-h">Technical details</h2>
{"".join(tech)}
<p class="muted small">{_e(DISCLAIMER)}</p></section>
"""
    return page(f"{a.name} post-quantum readiness", "", body + _security_extra(a, ctx), ctx, md=a.slug[:-5] + ".md")


def _host(url: str) -> str:
    m = re.match(r"https?://([^/]+)", url or "")
    return m.group(1).removeprefix("www.") if m else url


def _host_exposure_note(a: Asset, ctx: dict) -> str:
    hosts = [i for i in a.host_infos if i.key in ctx["exposure"]]
    if not hosts:
        return ""
    names = _join([f'<a href="{_e(i.page)}">{_e(i.name)}</a>' if i.page else _e(i.name) for i in hosts])
    return (f'<p class="small muted">Tokens sit in the same accounts as the host chain\'s native coin, so a holder whose '
            f'account has already revealed its key on {names} is exposed for this token too. Published estimates of how '
            'much value sits behind revealed keys are on the host chain\'s page.</p>')


def _control_html(token: dict, chain: str, name: str) -> str:
    """Security track V3.0: what it takes to mint, freeze, pause or upgrade, from the same snapshot."""
    from pqcouncil.control import summarise

    s = summarise(token, chain)
    if not s:
        return ""
    rows = "".join(f'<tr><td class="name">{_e(r["label"])}<div class="sub">{_e(", ".join(r["roles"]))}</div></td>'
                   f'<td>{_e(r["signatures_text"])}</td><td>{_e(r["delay"])}</td><td>{_e(r["scheme"])}</td></tr>'
                   for r in s["rows"])
    return (f'<h3>What it takes to control the token on {name}</h3><div class="table"><table><thead><tr>'
            f'<th scope="col">Power</th><th scope="col">Fewest keys that can use it</th>'
            f'<th scope="col">Delay on that path</th><th scope="col">Signature scheme</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div><p class="small">{_e(s["verdict"])}</p>'
            '<p class="small muted">Powers are grouped by role name; the weakest path is the one that needs the fewest '
            'distinct keys. A contract holder may have its own signers that are not enumerated here. '
            '<a href="https://github.com/Cofson/pq-council/blob/main/docs/security-plan.md">Security track</a>.</p>')


def _key_holders_html(symbol: str, ctx: dict) -> str:
    """Who holds the issuer's keys, per chain, from data/key-holders*.json (if present)."""
    from pqcouncil.onchain import NOTE, _holder_from_dict

    snaps = ctx.get("key_holders") or []
    if isinstance(snaps, dict):
        snaps = [snaps]
    parts = []
    for snap in snaps:
        t = (snap.get("tokens") or {}).get(symbol)
        if not t or t.get("error") or not t.get("roles"):
            continue
        from pqcouncil.onchain import CHAIN_NAMES

        name = CHAIN_NAMES.get(snap.get("chain", "ethereum"), "")
        where = f"slot {snap['slot']:,}" if "slot" in snap else f"block {snap['block']:,}"
        rows = "".join(f'<tr><td class="name">{_e(r)}</td><td class="small">{_e(_holder_from_dict(h).summary())}</td></tr>'
                       for r, h in t["roles"].items())
        parts.append(render_freshness(ctx, (f"keys:{snap.get('chain', 'ethereum')}",)))
        parts.append(_control_html(t, snap.get("chain", "ethereum"), name))
        parts.append(f'<h3>Who holds the keys on {name}</h3><div class="table"><table><thead><tr><th scope="col">Role</th>'
                     f'<th scope="col">Held by</th></tr></thead><tbody>{rows}</tbody></table></div>'
                     f'<p class="small muted">Read from chain state at {where} ({_e(snap["read_at"])}).'
                     + (f' {ETHERSCAN_ATTRIBUTION}' if snap.get("chain", "ethereum") == "ethereum" else "") + '</p>')
    return "".join(parts) + (f'<p class="small muted">{_e(NOTE)}</p>' if parts else "")


def render_hosted(a: Asset, ctx: dict) -> str:
    host_rows = []
    for i in a.host_infos:
        if i.page:
            name = f'<a href="{_e(i.page)}">{_e(i.name)}</a>'
        elif i.report:
            name = (f'<a href="{_e(ctx["repo_url"])}/blob/main/reports/chains/{_e(i.report)}.md">{_e(i.name)}</a>'
                    f'<div class="sub">chain report</div>')
        else:
            name = _e(i.name)
        stage = chip(i.stage) if i.stage != "na" else chip("na", "Not covered yet")
        host_rows.append(f'<tr><td class="name">{name}</td><td>{stage}</td><td>{_e(i.plan)}</td>'
                         f'<td class="num">{_e(i.score if i.score is not None else "–")}</td></tr>')
    iss = a.issuer
    if iss:
        lines = [f"{iss.get('admin_roles', 0)} kinds of admin role (such as minting, pausing or upgrading) exist. If they are held by ordinary keys or multisigs, a quantum attacker could take them over unless they move to post-quantum keys first. Who holds them on-chain is not checked here."]
        if iss.get("signature_paths"):
            lines.append(f"{iss['signature_paths']} ways to authorise transfers with an off-chain signature (such as permit), which rely on breakable ECDSA.")
        if iss.get("erc1271"):
            lines.append("Smart-account signatures (ERC-1271) are accepted, so holders using a post-quantum smart account can keep using these features.")
        if iss.get("upgradeable"):
            lines.append("The contract is upgradeable, so the issuer can add post-quantum checks without a new token.")
        if iss.get("freeze"):
            lines.append("The issuer can freeze balances, which could stop stolen funds after an attack, and also means users depend on the issuer's own keys.")
        issuer_html = ('<ul class="plain small">' + "".join(f"<li>{_e(x)}</li>" for x in lines) + "</ul>" +
                       _key_holders_html(a.symbol, ctx) +
                       f'<p class="small"><a href="{_e(ctx["repo_url"])}/blob/main/reports/tokens/{_e(a.symbol)}.md">Contract review with code locations</a></p>')
    else:
        issuer_html = ('<p class="small muted">The issuer\'s contracts have not been reviewed yet. Mint, freeze and upgrade keys '
                       "are usually ordinary keys and carry the same risk as the host chain's accounts.</p>")
    kind_note = {
        "rwa": "The token represents an asset held by the issuer. The custody of that asset, and the issuer's keys, matter as much as the chain.",
        "custodial": "An exchange token's security rests mostly on the exchange's own key management, which is not public.",
    }.get(a.kind, "")
    body = f"""
<a href="crypto.html" class="no-print small">← Crypto overview</a>
<section class="row between" style="gap:24px">
<div class="stack" style="max-width:820px">
<div class="row"><h1>{_e(a.name)}</h1><span class="muted">{_e(a.symbol)} · rank {a.rank} · {_e(KIND_LABELS.get(a.kind, a.kind))}</span>{chip(a.stage)}</div>
<p class="lede">{_e(a.headline)}</p>{render_plain(plain_token(a, ctx))}
{f'<p class="small muted">{_e(kind_note)}</p>' if kind_note else ""}
{f'<p class="small muted">Note: {_e(a.note)}.</p>' if a.note else ""}
{_custodian_note_html(a.symbol, ctx)}
</div>
<div class="card kpi" style="min-width:220px"><span class="muted small">Migration progress (weakest host)</span>
<span class="v">{_e(a.score if a.score is not None else "–")} <small>/ 100</small></span></div>
</section>
<section class="card stack"><h2>Host chains</h2>
<div class="table"><table><thead><tr><th scope="col">Chain</th><th scope="col">Stage</th><th scope="col">Plan and timing</th><th scope="col" class="num">Progress</th></tr></thead>
<tbody>{"".join(host_rows)}</tbody></table></div>{_host_exposure_note(a, ctx)}</section>
{render_evidence(a, ctx)}
<section class="grid wide">
<div class="card stack"><h2>Issuer keys</h2>{issuer_html}</div>
<div class="card stack actions"><h2>What you can do now</h2>
<div><span class="who">Holders</span><ul class="plain small">
<li>Where the token exists on several chains, compare their migration stage before choosing where to hold it.</li>
<li>Prefer wallets that have not exposed their public key, or smart accounts that can switch signature schemes.</li></ul></div>
<div><span class="who">Treasuries and custodians</span><ul class="plain small">
<li>Ask {_e(a.name)}'s issuer how and when its admin keys will move to post-quantum keys, and how balances would be protected or restored after a key compromise.</li></ul></div>
</div></section>
{render_disclosure(a.kind, ctx) if a.kind in ("rwa", "custodial") or not a.issuer else ""}
"""
    return page(f"{a.name} post-quantum readiness", "", body + _security_extra(a, ctx), ctx, md=a.slug[:-5] + ".md")


def render_uncovered(a: Asset, ctx: dict) -> str:
    reason = {
        "closed": "Its node software is not fully open source, so it cannot be scanned. An assessment would have to rely on the project's own disclosures.",
        "custodial": "It is an exchange token without a public host chain to assess; its security rests on the exchange's key management.",
    }.get(a.kind, "No scan profile exists for it yet.")
    if a.planned_profile:
        reason = f"A scan profile ({a.planned_profile}) is planned but not written yet."
    body = f"""
<a href="crypto.html" class="no-print small">← Crypto overview</a>
<section class="stack" style="max-width:820px">
<div class="row"><h1>{_e(a.name)}</h1><span class="muted">{_e(a.symbol)} · rank {a.rank} · {_e(KIND_LABELS.get(a.kind, a.kind))}</span>{chip("na", "Not covered yet")}</div>
<p class="lede">{_e(reason)}</p>
{f'<p class="small muted">Note: {_e(a.note)}.</p>' if a.note else ""}
{_custodian_note_html(a.symbol, ctx)}
<p class="small"><a href="{_e(ctx["repo_url"])}/blob/main/docs/top100-plan.md">Coverage plan</a></p>
</section>
{render_disclosure(a.kind, ctx, "Questions to ask the project")}
"""
    return page(f"{a.name} post-quantum readiness", "", body + _security_extra(a, ctx), ctx, md=a.slug[:-5] + ".md")


def render_documented(a: Asset, doc, ctx: dict) -> str:
    """A closed-source chain, assessed from its own documentation with the same formula as scanned chains."""
    rows = "".join(f'<tr><td>{_e(l)}</td><td class="num">{p:+d}</td></tr>' if i else f'<tr><td>{_e(l)}</td><td class="num">{p}</td></tr>'
                   for i, (l, p) in enumerate(doc.breakdown))
    src = "".join(f'<li><a href="{_e(s["url"])}">{_e(s["title"])}</a> <span class="muted">({_e(s["kind"])})</span></li>' for s in doc.sources)
    body = f"""
<a href="crypto.html" class="no-print small">&larr; Crypto overview</a>
<section class="stack" style="max-width:820px">
<div class="row"><h1>{_e(a.name)}</h1><span class="muted">{_e(a.symbol)} &middot; rank {a.rank} &middot; {_e(KIND_LABELS.get(a.kind, a.kind))}</span>{chip(a.stage)}</div>
<p class="lede">Its node source code is not published, so it cannot be scanned. This assessment uses {_e(doc.project)}'s own documentation and announcements, scored with the same formula as scanned chains. Nothing here is verified in code.</p>
{f'<p class="small muted">Note: {_e(a.note)}.</p>' if a.note else ""}
</section>
<section class="card stack" style="max-width:820px" aria-labelledby="dc-sig"><h2 id="dc-sig">What authorises spends and consensus</h2>
<p>{_e(doc.signatures)}</p>
<p class="small">{"Broken by Shor's algorithm: a large quantum computer could forge these signatures." if doc.shor_broken else "Not broken by Shor's algorithm."}</p></section>
<section class="card stack" style="max-width:820px" aria-labelledby="dc-plan"><h2 id="dc-plan">Migration plan</h2>
<p>{chip(a.stage)} {_e(doc.plan_note)}</p>
{f'<p class="small muted">Searched: {_e(doc.searched)}</p>' if doc.searched else ""}</section>
{render_evidence(a, ctx)}
{render_fullstack(a, ctx)}
<section class="card stack" style="max-width:820px" aria-labelledby="dc-score"><h2 id="dc-score">Readiness {doc.score} / 100</h2>
<div class="table-wrap"><table class="data"><tbody>{rows}</tbody></table></div>
<p class="small muted">No mitigation points: nothing can be checked in code. Press reports count as discussion at most. Reviewed {_e(_fmt_date(documented_reviewed()))}.</p></section>
<section class="card stack" style="max-width:820px" aria-labelledby="dc-src"><h2 id="dc-src">Sources</h2><ul class="plain small">{src}</ul></section>
{render_disclosure(a.kind, ctx, "Questions to ask the project")}
"""
    return page(f"{a.name} post-quantum readiness", "", body + _security_extra(a, ctx), ctx, md=a.slug[:-5] + ".md")


def render_playbook(ctx: dict) -> str:
    pb = ctx["playbook"]
    order = {"mainnet": 0, "released": 1, "testnet": 2, "spec": 3, "research": 4}
    toc = "".join(
        f'<li><a href="#p-{_e(tag)}">{_e(title)}</a> <span class="muted small">({sum(1 for e in pb.entries if tag in e.applies_to)})</span></li>'
        for tag, title in pb.problems.items() if any(tag in e.applies_to for e in pb.entries))
    by_problem = []
    for tag, title in pb.problems.items():
        es = sorted((e for e in pb.entries if tag in e.applies_to), key=lambda e: (order[e.status], e.project))
        if es:
            rows = "".join(f'<tr><td>{pb_chip(e.status)}</td><td><a href="#{_e(e.id)}">{_e(e.project)}: {_e(e.title)}</a></td></tr>' for e in es)
            by_problem.append(f'<div class="card stack" id="p-{_e(tag)}"><h2>{_e(title)}</h2><div class="table"><table><tbody>{rows}</tbody></table></div></div>')
    cards = []
    for e in sorted(pb.entries, key=lambda e: (order[e.status], e.project)):
        trade = "".join(f"<li>{_e(t)}</li>" for t in e.tradeoffs)
        src = "".join(f'<li><a href="{_e(x["url"])}">{_e(x["title"])}</a> <span class="muted">({_e(x["kind"])})</span></li>' for x in e.sources)
        probs = ", ".join(pb.problems[t].lower() for t in e.applies_to)
        cards.append(f"""<article class="card stack" id="{_e(e.id)}">
<div class="row">{pb_chip(e.status)}<span class="muted small">{_e(e.project)}{" · since " + _e(e.since) if e.since else ""}</span></div>
<h2>{_e(e.title)}</h2>
<p class="small muted">Addresses: {_e(probs)}</p>
<p>{_e(e.approach)}</p>
{f'<div><h3>Trade-offs and limits</h3><ul class="plain small">{trade}</ul></div>' if trade else ""}
<p><b>What others can take from it.</b> {_e(e.lesson)}</p>
<div><h3>Sources</h3><ul class="plain small">{src}</ul></div>
</article>""")
    body = f"""
<section class="page-head">
<div class="stack" style="gap:8px"><p class="eyebrow">Blockchain · Migration playbook</p><h1>What have other chains done?</h1>
<p class="muted small">Shipped, specified or published approaches, grouped by problem, each with primary sources. Status is what the source shows, not what was promised. Prior art to study, not advice to copy.</p></div>
<div class="row no-print"><a class="btn primary" href="crypto.html">Blockchain overview</a><a class="btn" href="portfolio.html">Check my portfolio</a></div>
</section>
<section class="card stack"><h2 class="small-h">Problems</h2><ul class="plain small toc-cols">{toc}</ul></section>
<section class="grid wide">{"".join(by_problem)}</section>
{"".join(cards)}
"""
    return page("Playbook", "playbook.html", body, ctx)


def render_disclosure_page(ctx: dict) -> str:
    kinds = {"custodial": "Exchange tokens", "rwa": "Tokenized real-world assets", "closed": "Chains with closed node software",
             "token": "Tokens without a reviewed contract"}
    groups = "".join(
        f'<article class="card stack" id="{_e(g["id"])}"><h2>{_e(g["title"])}</h2>'
        f'<p class="small muted">For: {_e(", ".join(kinds[k].lower() for k in g["kinds"]))}</p><ol class="plain">' +
        "".join(f'<li><b>{_e(q["q"])}</b><br><span class="small muted">{_e(q["why"])}</span></li>' for q in g["questions"]) +
        "</ol></article>" for g in ctx["disclosure"]["groups"])
    body = f"""
<section class="stack" style="max-width:860px">
<p class="eyebrow">Disclosure checklist</p>
<h1>Questions for assets that code alone cannot answer</h1>
<p class="lede">Exchange tokens, tokenized funds and chains with closed node software depend on keys and processes that are not public. These questions let a holder, treasury or analyst ask for what a scan would otherwise show.</p>
</section>
{groups}
"""
    return page("Disclosure checklist", "", body, ctx, md="disclosure.md" if "disclosure.html" in ctx.get("md_pages", ()) else "")


def render_method(ctx: dict) -> str:
    fr = ctx.get("freshness") or {}
    median_line = (f"{fr['median_days']} days from a re-review issue being opened to the data being updated "
                   f"({fr['closed']} issues closed in the last {fr['window_days']} days)." if fr.get("median_days") is not None else
                   "not enough data yet: it is published once at least three re-review issues have been closed"
                   + (f" ({fr.get('closed', 0)} so far)." if fr else "."))
    links = ctx.get("links") or {}
    broken = sum(1 for v in links.values() if not v.get("ok"))
    links_line = (f"last check {_fmt_date(ctx.get('links_checked', ''))}: {len(links)} links, {broken} broken" if links
                  else "the first check runs after this release")
    n_repos = len((ctx.get("watch") or {}).get("releases") or {}) or len(fresh_data.profile_repos(Path(__file__).parents[2]))
    evidence_rows = "".join(f"<tr><td>{_e(EV_LABELS[lv])}</td><td>{_e(EV_MEANING[lv])}</td></tr>" for lv in EV_LEVELS)
    stages = "".join(f"<tr><td>{chip(s)}</td><td>{_e(STAGE_HELP[s])}</td></tr>" for s in STAGE_ORDER)
    body = f"""
<section class="page-head">
<div class="stack" style="gap:8px"><p class="eyebrow">Learn · Method</p><h1>How do we score?</h1>
<p class="muted small">We read each chain's public node code, find the cryptography a quantum computer could break, and take the stage from the project's own linked plans.</p></div>
<div class="row no-print"><a class="btn primary" href="crypto.html">Blockchain overview</a><a class="btn" href="institutions.html">Traditional finance</a></div>
</section>
<section class="card stack"><h2>Migration stages</h2>
<div class="table"><table><thead><tr><th scope="col">Stage</th><th scope="col">Meaning</th></tr></thead><tbody>{stages}</tbody></table></div></section>
<section class="card stack" id="freshness"><h2>How we keep the data fresh</h2>
<ul class="plain small">
<li><strong>Every day:</strong> the CoinGecko top 100 is refreshed and published; new assets appear as "Not yet classified" until they are reviewed.</li>
<li><strong>Every week:</strong> every cited evidence and plan-source link is checked ({links_line}); new releases of the {n_repos} watched node repositories and post-quantum pull requests in the BIP, EIP, ERC, CIP, SIMD, BEP and NEP repositories open a re-review issue.</li>
<li><strong>Every change to a score</strong> is a reviewed pull request, listed on the asset page under "How has the score changed?" and in the <a href="feed.xml">RSS feed</a>.</li>
<li><strong>Median time to update:</strong> {median_line}</li>
</ul>
<p class="small muted">Each asset page says when its score, evidence and links were last verified.</p></section>
<section class="card stack" id="evidence"><h2>Evidence levels</h2>
<p class="small">The stage says where a project says it is. The evidence level says what we can point to: an announcement, a written specification, merged or released code, a test network, or mainnet. Each level lists its artifacts (specification, commit, release, on-chain record), and it never changes the score.</p>
<div class="table"><table><thead><tr><th scope="col">Level</th><th scope="col">Meaning</th></tr></thead><tbody>{evidence_rows}</tbody></table></div>
<p class="small muted">Rules: press reports alone support announced at most; specified and above need a specification, code, an on-chain record or the project's documentation; in code and above need code or an on-chain record (documentation is enough only for chains whose node source is closed). Tokens follow their host chain with the weakest evidence. Reviewed entries live in <a href="{_e(ctx["repo_url"])}/blob/main/pqcouncil/rules/evidence.yaml">rules/evidence.yaml</a>.</p></section>
<section class="grid wide">
<div class="card stack"><h2>Progress score</h2>
<p class="small">Every chain starts at 100. It loses 60 if breakable cryptography authorises spending or consensus, which is true of every chain scanned so far, and 5 for weaknesses in node integrity. It gains up to 20 for protections users can apply today (such as addresses that hide the key, or key rotation), 10 if post-quantum code is in production, and 3, 8, 15 or 25 for a plan that is being discussed, announced, released or live. Network encryption and release signing are reported but not scored.</p>
<p class="small muted">The score is for comparing progress. Two chains with the same score can have very different risks; read the briefing.</p></div>
<div class="card stack"><h2>Limits</h2><ul class="plain small">
<li>Scans find where cryptography is used, not whether every path is reachable.</li>
<li>Only the main client of each chain is scanned; second clients may differ.</li>
<li>Tokens inherit their least prepared host chain. Issuer contracts are reviewed for a subset.</li>
<li>Plans can change after the snapshot date. Each page links its sources.</li>
<li>Nothing here predicts when a quantum computer able to break these keys will exist.</li>
<li>The security facts (bridges, incidents, libraries, wallets, token control, TLS set-up) are shown with sources and never change a score.</li></ul></div>
</section>
<section class="card stack"><h2>Data</h2>
<p class="small">The data behind these pages is in <a href="data.json">data.json</a>. Full technical reports, profiles and the scanner are on <a href="{_e(ctx["repo_url"])}">GitHub</a>. Corrections are welcome as issues or pull requests.</p>
<p class="small">The method is open for independent review before v1.0: <a href="{_e(ctx["repo_url"])}/blob/main/docs/review.md">what reviewers are asked and how findings are handled</a>.</p></section>
"""
    body += f"""
<section class="card stack" id="sources"><h2>Data sources and terms</h2><ul class="plain small">
<li>Crypto ranking (name, ticker and market-cap rank of the top 100): <a href="https://www.coingecko.com/">powered by CoinGecko</a>, under the <a href="https://www.coingecko.com/en/api_terms">CoinGecko API terms</a>. No prices are stored or shown.</li>
<li>Role registries on Ethereum (who was granted an admin role, read from event logs): <a href="https://etherscan.io/">Powered by Etherscan.io APIs</a>. Everything else about key holders is read directly from public chain state.</li>
<li>Bank list and first hosts: <a href="https://www.postquantumsecurity.org/trackers/bank-adoption.html">PostQuantumSecurity.org</a>, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>; we adapted the host list and re-probe every host ourselves.</li>
<li>Institution lists, customer figures and published plans: each entry links the public page it comes from. Short quotations are used only to identify a source.</li>
<li>TLS results: our own probe makes ordinary TLS handshakes to public hosts, the same a browser makes before it asks for a page. It requests no page, signs in nowhere and submits nothing; each host is contacted a few times per run, at most a few runs per month.</li>
<li>PQ Council is an independent open-source project. It is not affiliated with, sponsored or endorsed by any company, project or data provider named here; names and marks belong to their owners. Anyone listed can ask for a correction through the link on their page.</li>
</ul></section>
<section class="card stack" id="privacy"><h2>Privacy</h2>
<p class="small">This site has no accounts, no analytics, no advertising and no third-party scripts, and sets no cookies. Your choice of light or dark mode is kept in your own browser (local storage) and never sent anywhere. The site is a static page served by GitHub Pages; GitHub, as the host, processes the technical data any web server needs to deliver a page (such as your IP address), under the <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub Privacy Statement</a>. Correction reports are GitHub issues and are public.</p></section>
"""
    return page("Method", "method.html", body, ctx)


def render_portfolio(assets: list[Asset], ctx: dict) -> str:
    data = []
    for a in sorted(assets, key=lambda a: a.rank):
        if a.coverage == "none":
            continue
        if a.coverage in ("client", "documented"):
            action = a.actions[0] if a.actions else f"Ask custodians when they will support {a.name}'s post-quantum keys."
        else:
            action = f"Ask {a.name}'s issuer how its admin keys will move to post-quantum keys."
        data.append({"s": a.symbol, "n": a.name, "st": a.stage, "sl": a.stage_label, "sc": a.score,
                     "c": a.headline, "a": action, "u": a.slug})
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    body = f"""
<section class="page-head">
<div class="stack" style="gap:8px"><p class="eyebrow">Blockchain · Portfolio report</p><h1>How exposed is my portfolio?</h1>
<p class="muted small">Add your coins and their share; get a PDF for a risk or treasury review. Nothing leaves your browser.</p></div>
<div class="row no-print"><button type="button" class="btn primary" id="print">Export PDF</button><a class="btn" href="method.html">How we score</a></div>
</section>
<p class="print-only small">Prepared with PQ Council, data snapshot {_e(ctx["snapshot_h"])}.</p>
<section class="card stack no-print" aria-labelledby="h-h"><h2 id="h-h">Holdings</h2>
<div id="holdings" class="stack"></div>
<div class="row"><button type="button" class="btn" id="add">Add asset</button>
<span class="muted small" id="total" aria-live="polite"></span></div>
<p class="muted small">Shares are normalised to 100%. The link in your address bar keeps the portfolio, so it can be bookmarked or shared.</p>
</section>
<section class="grid" aria-label="Summary">
<div class="card kpi"><span class="muted small">On chains with post-quantum signatures live</span><span class="v" id="k-live">–</span></div>
<div class="card kpi"><span class="muted small">With a published plan or shipped code</span><span class="v" id="k-plan">–</span></div>
<div class="card kpi"><span class="muted small">Weighted migration progress</span><span class="v" id="k-score">–</span></div>
</section>
<section class="card stack"><h2>By holding</h2>
<div class="table"><table class="min-760"><thead><tr><th scope="col">Asset</th><th scope="col" class="num">Share</th><th scope="col">Stage</th><th scope="col">Main exposure</th></tr></thead>
<tbody id="rows"></tbody></table></div></section>
<section class="card stack"><h2>Recommended actions</h2><ol class="plain small" id="acts"></ol>
<p class="muted small">{_e(DISCLAIMER)}</p></section>
"""
    script = f"""<script id="pq-data" type="application/json">{payload}</script>
<script>
(function(){{
  var D=JSON.parse(document.getElementById('pq-data').textContent), by={{}};
  D.forEach(function(d){{by[d.s]=d;}});
  var H=[], box=document.getElementById('holdings');
  function parse(){{var h=location.hash.slice(1); if(!h) return [['BTC',40],['ETH',30],['USDC',20],['SOL',10]];
    return h.split(',').map(function(p){{var x=p.split('='); return [decodeURIComponent(x[0]), +x[1]||0];}}).filter(function(x){{return by[x[0]];}});}}
  function el(t,a,txt){{var e=document.createElement(t); for(var k in a) e.setAttribute(k,a[k]); if(txt!=null) e.textContent=txt; return e;}}
  function draw(){{
    box.textContent='';
    H.forEach(function(h,i){{
      var r=el('div',{{'class':'holding'}}), s=el('select',{{'aria-label':'Asset '+(i+1)}});
      D.forEach(function(d){{var o=el('option',{{value:d.s}},d.s+' · '+d.n); if(d.s===h[0]) o.selected=true; s.appendChild(o);}});
      s.onchange=function(){{h[0]=s.value; update();}};
      var n=el('input',{{type:'number',min:'0',step:'any',value:String(h[1]),'aria-label':'Share of '+h[0]+' in percent'}});
      n.oninput=function(){{h[1]=Math.max(0,+n.value||0); update(true);}};
      var x=el('button',{{type:'button','aria-label':'Remove '+h[0]}},'×');
      x.onclick=function(){{H.splice(i,1); draw();}};
      r.appendChild(s); r.appendChild(n); r.appendChild(x); box.appendChild(r);
    }});
    update();
  }}
  function pct(v,t){{return Math.round(100*v/t)+'%';}}
  function update(keepFocus){{
    history.replaceState(null,'','#'+H.map(function(h){{return encodeURIComponent(h[0])+'='+h[1];}}).join(','));
    var t=H.reduce(function(a,h){{return a+h[1];}},0);
    document.getElementById('total').textContent=H.length? 'Total entered: '+(Math.round(t*100)/100)+'%':'';
    var rows=document.getElementById('rows'), acts=document.getElementById('acts'); rows.textContent=''; acts.textContent='';
    if(!t){{['k-live','k-plan','k-score'].forEach(function(k){{document.getElementById(k).textContent='–';}}); return;}}
    var live=0, plan=0, sc=0, seen={{}};
    H.forEach(function(h){{var d=by[h[0]]; if(!d) return;
      if(d.st==='live') live+=h[1]; if(d.st==='live'||d.st==='released'||d.st==='plan') plan+=h[1]; sc+=(d.sc||0)*h[1];
      var tr=el('tr'), a=el('a',{{href:d.u}},d.n), td=el('td',{{'class':'name'}}); td.appendChild(a); td.appendChild(el('div',{{'class':'sub'}},d.s)); tr.appendChild(td);
      tr.appendChild(el('td',{{'class':'num'}},pct(h[1],t)));
      var c=el('td'); c.appendChild(el('span',{{'class':'chip s-'+d.st}},d.sl)); tr.appendChild(c);
      tr.appendChild(el('td',null,d.c)); rows.appendChild(tr);
      if(!seen[d.s]){{seen[d.s]=1; acts.appendChild(el('li',null,d.s+': '+d.a));}}
    }});
    document.getElementById('k-live').textContent=pct(live,t);
    document.getElementById('k-plan').textContent=pct(plan,t);
    document.getElementById('k-score').textContent=Math.round(sc/t)+' / 100';
  }}
  document.getElementById('add').onclick=function(){{var used={{}}; H.forEach(function(h){{used[h[0]]=1;}});
    var d=D.filter(function(d){{return !used[d.s];}})[0]||D[0]; H.push([d.s,10]); draw();
    var s=box.querySelectorAll('select'); if(s.length) s[s.length-1].focus();}};
  document.getElementById('print').onclick=function(){{window.print();}};
  H=parse(); draw();
}})();
</script>"""
    return page("Portfolio report", "portfolio.html", body, ctx, scripts=script)


# ---------------------------------------------------------------- entry point

def _load_rule(name: str) -> dict:
    return yaml.safe_load(resources.files("pqcouncil.rules").joinpath(name).read_text(encoding="utf-8"))


_MD_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_MD_BOLD = re.compile(r"\*\*(.+?)\*\*")
_MD_EM = re.compile(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])")
_MD_SUP = re.compile(r"\^(\d+)")
SITE_ROOT = "https://pqcouncil.com/"


def _md_inline(text: str) -> str:
    """Escape, then apply the inline subset the explainer uses: links, bold, emphasis, 2^n."""
    links: list[str] = []

    def keep(m: re.Match) -> str:
        url = m.group(2)
        if url.startswith(SITE_ROOT):
            url = url[len(SITE_ROOT):] or "index.html"
        links.append(f'<a href="{_e(url)}">{_md_inline(m.group(1))}</a>')
        return f"\x00{len(links) - 1}\x00"

    t = _e(_MD_LINK.sub(keep, text))
    t = _MD_BOLD.sub(r"<b>\1</b>", t)
    t = _MD_EM.sub(r"<em>\1</em>", t)
    t = _MD_SUP.sub(r"<sup>\1</sup>", t)
    return re.sub("\x00(\\d+)\x00", lambda m: links[int(m.group(1))], t)


def markdown_to_html(md: str) -> tuple[str, str]:
    """Render the small Markdown subset of the explainer. Returns (title, body html)."""
    title, out, para = "", [], []
    lines = md.splitlines()
    i = 0

    def flush() -> None:
        if para:
            out.append(f"<p>{_md_inline(' '.join(para))}</p>")
            para.clear()

    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            flush(); i += 1; continue
        if line.startswith("# "):
            flush(); title = line[2:].strip(); i += 1; continue
        if line.startswith("## "):
            flush()
            text = line[3:].strip()
            out.append(f'<h2 id="{_e(_slug(text))}">{_md_inline(text)}</h2>'); i += 1; continue
        if line.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            head, body = rows[0], [r for r in rows[1:] if not all(set(c) <= set("-: ") for c in r)]
            th = "".join(f"<th>{_md_inline(c)}</th>" for c in head)
            trs = "".join("<tr>" + "".join(f"<td>{_md_inline(c)}</td>" for c in r) + "</tr>" for r in body)
            out.append(f'<div class="table"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
            continue
        m = re.match(r"(-|\d+\.) ", line)
        if m:
            flush()
            tag = "ul" if m.group(1) == "-" else "ol"
            items = []
            while i < len(lines) and re.match(r"(-|\d+\.) ", lines[i]):
                items.append(re.sub(r"^(-|\d+\.) ", "", lines[i].strip())); i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{_md_inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        para.append(line.strip()); i += 1
    flush()
    return title, "\n".join(out)


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


INST_STAGE = {"live": ("live", "Live beyond TLS"), "scheduled": ("released", "Plan with dates"),
              "proposal": ("plan", "Plan announced"), "discussion": ("discussion", "Discussion only"),
              None: ("none", "Nothing public"), "none": ("none", "Nothing public")}
INST_KIND_LABEL = {"banks": "Bank", "insurers": "Insurer", "networks": "Payment network", "fmis": "Market infrastructure",
                   "neobanks": "Neobank", "custodians": "Custodian or issuer"}


def compare_rows(assets: list[Asset], ctx: dict) -> tuple[list[dict], list[dict]]:
    """The two sides of the comparison page: crypto assets with a score, and published institutions with a score."""
    chains = []
    for a in sorted(assets, key=lambda a: a.rank):
        if a.coverage in ("client", "documented") and a.score is not None:
            chains.append({"name": a.name, "symbol": a.symbol, "score": a.score, "stage": a.stage,
                           "stage_label": a.stage_label, "page": a.slug, "via": ""})
        elif a.coverage == "host":
            scored = [i for i in a.host_infos if i.score is not None]
            if scored:
                h = scored[0]
                chains.append({"name": a.name, "symbol": a.symbol, "score": h.score, "stage": h.stage,
                               "stage_label": dict(STAGES.values()).get(h.stage, ""), "page": a.slug, "via": h.name})
    inst = []
    for kind in ("banks", "insurers", "networks", "fmis", "neobanks", "custodians"):
        lock = ctx.get(INSTITUTION_KINDS[kind]["lock"]) or {}
        if not lock.get("published"):
            continue
        for b in lock.get("banks", []):
            if b.get("score") is None:
                continue
            stage, label = INST_STAGE["live" if b.get("live_beyond_tls") else b.get("star")]
            inst.append({"name": b["name"], "kind": INST_KIND_LABEL[kind], "score": b["score"], "stage": stage,
                         "stage_label": label, "page": institution_slug(b["name"], kind), "country": b.get("country", "")})
    return chains, inst


def _median(xs: list[int]) -> float | None:
    xs = sorted(xs)
    if not xs:
        return None
    m = len(xs) // 2
    return xs[m] if len(xs) % 2 else (xs[m - 1] + xs[m]) / 2


def render_compare(assets: list[Asset], ctx: dict) -> str:
    chains, inst = compare_rows(assets, ctx)
    # Tokens share their host chain's score, so the summary counts each scanned network once.
    groups = [("Crypto networks (scanned directly)", [c for c in chains if not c["via"]])] + [
        ({"networks": "Payment networks", "fmis": "Market infrastructure", "custodians": "Custodians and issuers"}.get(k, f"{INST_KIND_LABEL[k]}s"),
         [r for r in inst if r["kind"] == INST_KIND_LABEL[k]])
        for k in ("banks", "insurers", "networks", "fmis", "neobanks", "custodians")]
    rows = []
    for label, rs in groups:
        if not rs:
            continue
        n = len(rs)
        med = _median([r["score"] for r in rs])
        pct = lambda pred: f"{round(100 * sum(1 for r in rs if pred(r)) / n)}%"
        rows.append(f'<tr><th scope="row">{_e(label)}</th><td class="num">{n}</td>'
                    f'<td class="num">{med:g}</td><td class="num">{pct(lambda r: r["score"] >= 60)}</td>'
                    f'<td class="num">{pct(lambda r: r["stage"] == "live")}</td>'
                    f'<td class="num">{pct(lambda r: r["stage"] in ("released", "plan"))}</td>'
                    f'<td class="num">{pct(lambda r: r["stage"] == "discussion")}</td>'
                    f'<td class="num">{pct(lambda r: r["stage"] == "none")}</td></tr>')
    summary = (f'<div class="table-wrap"><table class="data"><caption class="small muted">Scored entries only; tokens are left out of the crypto row because they share their chain\'s score. '
               "Stages: for crypto, the network's migration plan; for institutions, the star from what they publish.</caption>"
               '<thead><tr><th scope="col">Group</th><th scope="col" class="num">Scored</th><th scope="col" class="num">Median score</th>'
               '<th scope="col" class="num">60 or more</th><th scope="col" class="num">Live</th><th scope="col" class="num">Plan</th>'
               '<th scope="col" class="num">Discussion</th><th scope="col" class="num">Nothing public</th></tr></thead>'
               f'<tbody>{"".join(rows)}</tbody></table></div>')
    data = json.dumps({"chains": chains, "inst": inst}, ensure_ascii=False).replace("</", "<\\/")
    chain_opts = "".join(f'<option value="{i}">{_e(c["name"])} ({_e(c["symbol"])})</option>' for i, c in enumerate(chains))
    inst_opts = "".join(f'<option value="{i}">{_e(r["name"])} · {_e(r["kind"])}</option>' for i, r in enumerate(inst))
    html = f"""<article class="stack">
<p class="eyebrow">Learn · Chain vs bank</p>
<h1>Your chain next to your bank</h1>
<p class="lede">Pick a crypto network and a bank, insurer, payment network or exchange group, and see both side by side. The two scores use the same 0 to 100 scale, but they look at different things, so read the stage as well as the number.</p>
<section class="card stack" aria-labelledby="pick-h">
<h2 id="pick-h">Compare two</h2>
<div class="row" style="gap:16px;flex-wrap:wrap">
<label class="small pick">Crypto asset<br><select id="cmp-chain">{chain_opts}</select></label>
<label class="small pick">Institution<br><select id="cmp-inst">{inst_opts}</select></label>
</div>
<div class="grid" id="cmp-out" aria-live="polite"></div>
<noscript><p class="small muted">The picker needs JavaScript; the table below works without it.</p></noscript>
</section>
<section class="stack" aria-labelledby="diff-h">
<h2 id="diff-h">Why the numbers are not the same measure</h2>
<ul>
<li><strong>Same frame.</strong> Both start at 100, lose 60 when cryptography that Shor's algorithm breaks protects something that matters, and gain points for post-quantum protection that is in use. They differ in what they look at and in how plans count.</li>
<li><strong>A crypto score reads the network's own code.</strong> What matters most is the signatures that authorise spending: a quantum computer that can run Shor's algorithm could forge them for any address whose public key is on chain. Published migration plans add points (a proposal less than a scheduled upgrade), because the network itself has to switch. <a href="method.html">Method</a></li>
<li><strong>An institution score reads its public websites and what it publishes.</strong> It checks the TLS certificates (classical on every host scanned so far) and whether connections use hybrid post-quantum key exchange, which protects today's traffic against being recorded now and decrypted later. Plans earn a star but no points until something is live beyond TLS. <a href="institutions.html">Traditional finance</a></li>
<li><strong>So read the stage.</strong> A chain at 63 and a bank at 50 do not mean the chain is safer. The chain may have a plan but every spend is still signed classically; the bank may already protect today's traffic but have published nothing about its internal systems, which no outside scan can see.</li>
</ul>
</section>
<section class="stack" aria-labelledby="sum-h">
<h2 id="sum-h">The groups at a glance</h2>
{summary}
<p class="small muted">{_e(DISCLAIMER)}</p>
</section>
</article>"""
    script = """<script>
(function(){
var D=""" + data + """;
var cs=document.getElementById('cmp-chain'), is=document.getElementById('cmp-inst'), out=document.getElementById('cmp-out');
function esc(t){var d=document.createElement('span');d.textContent=t;return d.innerHTML;}
function card(r,sub){return '<div class="card stack"><p class="eyebrow">'+esc(sub)+'</p><h3><a href="'+esc(r.page)+'">'+esc(r.name)+'</a></h3>'+
 '<p class="score-big">'+r.score+'<span class="small muted"> / 100</span></p><p><span class="chip s-'+esc(r.stage)+'">'+esc(r.stage_label)+'</span></p>'+
 (r.via?'<p class="small muted">Scored through its chain, '+esc(r.via)+'.</p>':'')+'</div>';}
function draw(){var c=D.chains[cs.value], i=D.inst[is.value]; if(!c||!i){out.innerHTML='';return;}
 out.innerHTML=card(c,'Crypto · '+c.symbol)+card(i,i.kind+(i.country?' · '+i.country:''));}
cs.addEventListener('change',draw); is.addEventListener('change',draw); draw();
})();
</script>"""
    return page("Your chain next to your bank", "compare.html", html, ctx, scripts=script)


def render_explainer(ctx: dict) -> str:
    md = resources.files("pqcouncil.site").joinpath("static/explainer.md").read_text(encoding="utf-8")
    title, body = markdown_to_html(md)
    byline, _, rest = body.partition("\n")
    toc = "".join(f'<li><a href="#{_e(_slug(h))}">{_e(h)}</a></li>'
                  for h in re.findall(r"^## (.+)$", md, re.M))
    html = f"""<article class="explainer stack">
<p class="eyebrow">Explainer</p>
<h1>{_md_inline(title)}</h1>
<div class="muted small byline">{byline.removeprefix("<p>").removesuffix("</p>")}</div>
<nav class="card toc no-print" aria-label="Contents"><p class="small muted">Contents</p><ol class="small">{toc}</ol></nav>
{rest}
</article>"""
    return page("Post-quantum, explained", "explainer.html", html, ctx)


NEWS_TOPICS = {"cryptanalysis": "Cryptanalysis", "lattices": "Lattices", "curves": "Elliptic curves", "implementation": "Implementation flaws", "bitcoin": "Bitcoin", "ethereum": "Ethereum", "solana": "Solana", "polkadot": "Polkadot",
               "schemes": "Schemes", "timelines": "Quantum timelines", "engineering": "Engineering"}


def _news_date(d: str) -> str:
    return _fmt_date(d) if len(d) == 10 else (datetime.strptime(d, "%Y-%m").strftime("%b %Y") if len(d) == 7 else d)


# P4: curated news items are tagged with the assets they are about. An item may list them (assets: [ETH]);
# otherwise the topic decides. Topics about schemes or timelines in general are not tied to one asset.
NEWS_TOPIC_ASSETS = {"ethereum": ["ETH"], "bitcoin": ["BTC"], "solana": ["SOL"], "polkadot": ["DOT"]}
SCORE_EFFECT_DAYS = 14


def _as_date(d) -> datetime:
    """Dates in the data are YYYY-MM-DD, YYYY-MM or YYYY; partial dates count from their first day."""
    s = str(d)
    return datetime.strptime(s + "-01-01"[len(s) - 4:] if len(s) < 10 else s[:10], "%Y-%m-%d")


def news_assets(item: dict) -> list[str]:
    return list(item.get("assets") or NEWS_TOPIC_ASSETS.get(item.get("topic", ""), []))


def news_score_effect(item: dict, ctx: dict) -> list[tuple[str, object]]:
    """For each tagged asset, the first reviewed score change within SCORE_EFFECT_DAYS after the item, if any."""
    out = []
    try:
        start = _as_date(item["date"])
    except (KeyError, ValueError):
        return out
    for sym in news_assets(item):
        a = (ctx.get("assets_by_sym") or {}).get(sym)
        hit = None
        for _, _, changes in (a.history if a else []):
            for c in changes:
                d = datetime.strptime(c.date, "%Y-%m-%d")
                if c.delta and start <= d <= start + timedelta(days=SCORE_EFFECT_DAYS) and (hit is None or c.date < hit.date):
                    hit = c
        out.append((sym, hit))
    return out


def _news_tags(item: dict, ctx: dict) -> str:
    effects = news_score_effect(item, ctx)
    if not effects:
        return ""
    by_sym = ctx.get("assets_by_sym") or {}
    chips = " ".join(f'<a class="chip kind" href="{_e(by_sym[s].slug)}">{_e(s)}</a>' if s in by_sym else f'<span class="chip kind">{_e(s)}</span>'
                     for s, _ in effects)
    moved = [f"{_e(s)} {c.previous} → {c.score} on {_e(_fmt_date(c.date))}" for s, c in effects if c]
    effect = ("Score changed afterwards: " + "; ".join(moved)) if moved else "No score change followed"
    return f'<p class="small muted">{chips} · {effect}.</p>'


def _rss(title: str, link: str, desc: str, items: list[dict], now: datetime) -> str:
    def x(s) -> str:
        return escape(str(s), quote=False)
    body = "".join(f"""<item><title>{x(i["title"])}</title><link>{x(i["url"])}</link><guid isPermaLink="false">{x(i["guid"])}</guid>
<pubDate>{_as_date(i["date"]).strftime("%a, %d %b %Y 00:00:00 +0000")}</pubDate><description>{x(i["desc"])}</description></item>
""" for i in items)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>{x(title)}</title><link>{x(link)}</link><description>{x(desc)}</description>
<lastBuildDate>{now.strftime("%a, %d %b %Y %H:%M:%S +0000")}</lastBuildDate>
{body}</channel></rss>
"""


def _change_items(a: "Asset", ctx: dict) -> list[dict]:
    items = []
    for pid, project, changes in a.history:
        for c in changes:
            if c.delta is None:
                continue
            items.append({"date": c.date, "guid": f"score:{pid}:{c.commit[:12]}",
                          "title": f"{a.name} ({project}): score {c.previous} → {c.score}",
                          "url": SITE_ROOT + a.slug,
                          "desc": f"{c.reason}. " + " ".join([f"Added: {x}." for x in c.added] + [f"Removed: {x}." for x in c.removed])})
    return items


def _news_items(ctx: dict, only: str | None = None) -> list[dict]:
    from pqcouncil.news import load_rules

    out = []
    for c in load_rules().get("curated", []):
        if only and only not in news_assets(c):
            continue
        out.append({"date": str(c["date"]), "guid": f"news:{c['url']}", "title": f"News: {c['title']}", "url": c["url"],
                    "desc": f"{c['who']}: {' '.join(str(c['summary']).split())}"})
    return out


def write_feeds(out: Path, assets: list["Asset"], ctx: dict, now: datetime) -> list[Path]:
    """P4: feed.xml (every score change and every curated news item) and feeds/<asset>.xml per scanned chain."""
    written = []
    everything = [i for a in assets for i in _change_items(a, ctx)] + _news_items(ctx)
    everything.sort(key=lambda i: i["date"], reverse=True)
    (out / "feed.xml").write_text(_rss("PQ Council: score changes and news", SITE_ROOT,
                                       "Every reviewed score change in the CoinGecko top 100, and our news digest.",
                                       everything[:100], now), encoding="utf-8")
    written.append(out / "feed.xml")
    (out / "feeds").mkdir(exist_ok=True)
    for a in assets:
        if not a.history:
            continue
        items = sorted(_change_items(a, ctx) + _news_items(ctx, a.symbol), key=lambda i: i["date"], reverse=True)
        f = out / "feeds" / f"{a.slug[:-5]}.xml"
        f.write_text(_rss(f"PQ Council: {a.name}", SITE_ROOT + a.slug,
                          f"Reviewed score changes and news for {a.name}.", items, now), encoding="utf-8")
        written.append(f)
    return written


def render_news(ctx: dict) -> str:
    from pqcouncil.news import load_rules

    rules = load_rules()
    curated = sorted(rules.get("curated", []), key=lambda c: c["date"], reverse=True)
    feed = ctx.get("news") or {}
    cards = "".join(f"""<article class="card stack" style="gap:6px">
<p class="small muted">{_e(_news_date(c["date"]))} · {_e(NEWS_TOPICS.get(c.get("topic", ""), c.get("topic", "")))}</p>
<h3 style="margin:0">{_e(c["title"])}</h3>
<p class="small"><strong>{_e(c["who"])}</strong></p>
<p>{_e(c["summary"].strip())}</p>
{_news_tags(c, ctx)}
<a class="btn" href="{_e(c["url"])}">Read the original</a>
</article>""" for c in curated)
    rows = "".join(f"""<tr><td class="small muted" style="white-space:nowrap">{_e(_news_date(i["date"]) if i.get("date") else "–")}</td>
<td><a href="{_e(i["url"])}">{_e(i["title"])}</a></td><td class="small">{_e(i["feed"])}</td></tr>""" for i in feed.get("items", []))
    failed = [f["feed"] for f in feed.get("feeds", []) if not f.get("ok")]
    if feed:
        fetched = _fmt_date(feed.get("fetched", "")[:10])
        feed_html = (f'<div class="table"><table><thead><tr><th scope="col">Date</th><th scope="col">Title</th>'
                     f'<th scope="col">Where</th></tr></thead><tbody>{rows}</tbody></table></div>' if rows else
                     '<p class="muted">No post-quantum items in the last 60 days.</p>')
        feed_html += (f'<p class="small muted">Fetched {_e(fetched)}.'
                      + (f' Not reachable this time: {_e(", ".join(failed))}.' if failed else "") + "</p>")
    else:
        feed_html = '<p class="muted">The feed is filled in by the weekly batch run.</p>'
    body = f"""<section class="page-head">
<div class="stack" style="gap:8px"><p class="eyebrow">Researcher news</p><h1>What are the builders publishing?</h1>
<p class="muted small">Short summaries in our own words, each with a link to the original.</p></div>
<div class="row no-print"><a class="btn primary" href="learn.html">Learning path</a><a class="btn" href="{_e(ctx["repo_url"])}/blob/main/docs/research.md#researchers-to-follow">Reading list</a></div>
</section>
<section class="stack" aria-labelledby="digest-h"><h2 id="digest-h">Digest</h2>
<div class="grid">{cards}</div></section>
<section class="card stack" aria-labelledby="feed-h"><h2 id="feed-h">Latest from their feeds</h2>
<p class="small muted">Titles from the researchers' blogs and forums, filtered to post-quantum topics and refreshed every week. Only titles and links are shown.</p>
{feed_html}</section>"""
    return page("Researcher news", "news.html", body, ctx)


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _bridge_onchain(bridge_id: str, ctx: dict) -> str:
    """The latest on-chain reading for a bridge (data/key-holders.json "bridges"), as one line of HTML."""
    from pqcouncil.onchain import _holder_from_dict

    for snap in ctx.get("key_holders") or []:
        r = (snap.get("bridges") or {}).get(bridge_id)
        if not r:
            continue
        if "source_chains" in r:
            if not r.get("source_chains"):
                return ""
            tr, sr = r.get("threshold_range") or [None, None], r.get("signers_range") or [None, None]
            t_s = f"{tr[0]}" if tr[0] == tr[1] else f"{tr[0]}–{tr[1]}"
            n_s = f"{sr[0]}" if sr[0] == sr[1] else f"{sr[0]}–{sr[1]}"
            label = "verifier resolver" if r.get("implementations") else "committee verifier"
            return (f'<strong>{_e(t_s)} of {_e(n_s)}</strong> committee signers must sign, for messages from each of '
                    f'{_e(r["source_chains"])} source chains ({_e(r.get("distinct_signers"))} distinct signer keys) '
                    f'<span class="muted small">({_e(snap.get("chain", ""))}, {label} '
                    f'<span class="mono">{_e(r["contract"][:10])}…</span>, block {_e(snap.get("block", ""))}, read '
                    f'{_e(_fmt_date(snap.get("read_at", "")))})</span>')
        if "apps" in r:
            rows = []
            for a in r["apps"]:
                req = a.get("required_dvns")
                if req is None:
                    continue
                opt = a.get("optional_dvns") or []
                dv = f"{len(req)} required DVN{'s' if len(req) != 1 else ''}" + (
                    f" plus {a.get('optional_threshold')} of {len(opt)} optional" if opt else "")
                rows.append(f'{_e(a.get("route") or a.get("symbol"))}: <strong>{_e(dv)}</strong> must attest, after '
                            f'{_e(a.get("confirmations"))} block confirmations'
                            + (" (LayerZero's default library)" if a.get("default_library") else ""))
            if not rows:
                return ""
            return ("; ".join(rows) + f' <span class="muted small">({_e(snap.get("chain", ""))}, EndpointV2 '
                    f'<span class="mono">{_e(r["endpoint"][:10])}…</span>, block {_e(snap.get("block", ""))}, read '
                    f'{_e(_fmt_date(snap.get("read_at", "")))})</span>')
        thr = r.get("signature_threshold")
        n = r.get("enabled_attesters") if "guardians" not in r else r.get("guardians")
        who = "guardians in set " + str(r.get("guardian_set_index")) if "guardians" in r else "enabled attesters"
        if thr is None and n is None:
            return ""
        what = (f"<strong>{_e(thr)} of {_e(n)}</strong> {_e(who)} must sign" if thr is not None and n is not None
                else f"threshold {_e(thr if thr is not None else '?')}, {_e(who)} {_e(n if n is not None else '?')}")
        mgr = r.get("attester_manager")
        mgr_s = f"; attester manager: {_e(_holder_from_dict(mgr).summary())}" if mgr else ""
        return (f'{what}{mgr_s} <span class="muted small">({_e(snap.get("chain", ""))}, contract '
                f'<span class="mono">{_e(r["contract"][:10])}…</span>, block {_e(snap.get("block", ""))}, read '
                f'{_e(_fmt_date(snap.get("read_at", "")))})</span>')
    return ""


def _bridges_for(symbol: str, ctx: dict) -> list[dict]:
    data = ctx.get("bridges") if ctx.get("bridges") is not None else _load_rule("bridges.yaml")
    return [b for b in data.get("bridges") or [] if symbol in {c["symbol"] for c in b.get("carries") or []}]


def render_bridges(ctx: dict) -> str:
    """Security track V3.0, bridge part: who signs before a bridge releases tokens, from rules/bridges.yaml."""
    data = ctx.get("bridges") if ctx.get("bridges") is not None else _load_rule("bridges.yaml")
    unstated = '<span class="muted">not stated in the cited sources</span>'
    cards, summary = [], []
    live = {x["id"]: x for x in _home_bridges(ctx)}
    for b in data.get("bridges") or []:
        thr = _e(b.get("threshold") or "")
        if thr and b.get("threshold_source") not in (None, "", "project"):
            thr += f' <span class="muted">(per {_e(b["threshold_source"])}, not confirmed by the project)</span>'
        verdict = {True: "Classical: a large quantum computer could forge these signatures.",
                   False: "Post-quantum scheme.",
                   None: "Not determined: the cited sources do not name one scheme."}[b.get("classical")]
        srcs = " · ".join(f'<a href="{_e(s["url"])}">{_e(s["url"].split("/")[2])}</a> (read {_e(_fmt_date(s["read"]))})'
                          for s in b.get("sources") or [])
        rows = [("Run by", _e(b.get("operator", ""))), ("Who attests", _e(b.get("verifiers", ""))),
                ("Signatures needed", thr or unstated), ("Signature scheme", _e(b.get("scheme") or "") or unstated),
                ("Who can change the signers", _e(b.get("who_changes") or "") or unstated),
                ("Carries (per bridge or issuer docs)", "; ".join(
                    f'<a href="{_e(c["source"])}">{_e(c["symbol"])}</a>' + (f' <span class="muted">({_e(c["note"])})</span>' if c.get("note") else "")
                    for c in b.get("carries") or []) or '<span class="muted">not mapped yet</span>')]
        oc = _bridge_onchain(b["id"], ctx)
        if oc:
            rows.insert(3, ("Read from the chain", oc))
        body = "".join(f'<tr><th scope="row">{k}</th><td>{v}</td></tr>' for k, v in rows)
        inc = [i for i in _incidents(ctx) if b["id"] in (i.get("bridges") or [])]
        # Summary card: the signer dots (on-chain reading first, else a plain "m of n" from the docs) and the scheme.
        m = live.get(b["id"]) or (lambda r: r and {"need": int(r[2]), "total": int(r[3]), "label": r[1]})(
            re.match(r"^((\d+) of (\d+))$", (b.get("threshold") or "").strip()))
        dots = (f'<span class="dots" role="img" aria-label="{_e(m["label"])} signatures needed">'
                + "".join(f'<i{" class=on" if i < m["need"] else ""}></i>' for i in range(min(m["total"], 40)))
                + f'</span><p class="tile-n">{_e(m["label"])}</p>') if m and m["total"] else '<p class="muted small">Signers vary, see details</p>'
        tag = {True: ("Classical", "none"), False: ("Post-quantum", "live"), None: ("Not determined", "na")}[b.get("classical")]
        summary.append(f'<div class="card stack bridge-card"><div class="row between"><h3>{_e(b["name"])}</h3>{chip(tag[1], tag[0])}</div>'
                       f'{dots}<a class="btn" href="#{_e(b["id"])}">Details</a></div>')
        cards.append(f'<details class="card how" id="{_e(b["id"])}"><summary><h2>{_e(b["name"])}</h2></summary><div class="stack">'
                     f'<div class="table"><table><tbody>{body}</tbody></table></div>'
                     f'<p class="small"><b>{_e(verdict)}</b></p><p class="small muted">Sources: {srcs}</p>'
                     + (f'<h3>Past incidents</h3>{_incident_list(inc)}' if inc else "") + '</div></details>')
    blist = data.get("bridges") or []
    repo = (ctx.get("repo_url") or REPO_URL).rstrip("/")
    body = f"""
<section class="page-head">
<div class="stack" style="gap:8px"><p class="eyebrow">Security · Bridges</p><h1>Who can mint the tokens?</h1></div>
<div class="row no-print"><a class="btn primary" href="#details">Signer details</a><a class="btn" href="{_e(repo)}/blob/main/pqcouncil/rules/bridges.yaml">Data file</a></div>
</section>
<section class="tiles" aria-label="Key figures">
<div class="card tile"><b>{len(blist)}</b><span>bridges</span></div>
{f'<div class="card tile"><b>{len(live)}</b><span>signers read on-chain</span></div>' if live else f'<div class="card tile"><b>{sum(1 for x in blist if x.get("classical") is False)}</b><span>post-quantum signatures</span></div>'}
<div class="card tile"><b>{sum(1 for x in blist if x.get("classical") is True)}</b><span>classical signatures</span></div>
</section>
<section class="grid bridge-grid" aria-label="Bridges">{"".join(summary)}</section>
<p class="muted small">Whoever holds a bridge's signing keys can mint or release its tokens. Filled dots: signatures needed. Facts from each bridge's own documentation and contracts; no score, and nothing here changes a readiness score. An analyst's figure is labelled as such.</p>
<section class="stack" id="details" aria-label="Signer details">{"".join(cards)}</section>
<section class="grid cta-cards" aria-label="Next steps">
<div class="card stack"><h3>Wallets</h3><p class="muted small">Which wallets sign with what.</p><a class="btn" href="wallets.html">Open</a></div>
<div class="card stack"><h3>PQ libraries</h3><p class="muted small">The code chains rely on.</p><a class="btn" href="libraries.html">Open</a></div>
<div class="card stack"><h3>Listed wrong?</h3><p class="muted small">Send a source, we fix it.</p><a class="btn" href="{_e(repo)}/issues/new?template=score-correction.yml">Submit correction</a></div>
</section>
"""
    script = """<script>(function(){function o(){var d=location.hash&&document.getElementById(location.hash.slice(1));if(d&&d.tagName==='DETAILS'){d.open=true;}}
window.addEventListener('hashchange',o);o();})();</script>"""
    return page("Bridges", "bridges.html", body, ctx, scripts=script)


CLASS_LABELS = {"key compromise": "Key compromise", "bridge": "Bridge", "protocol or contract bug": "Protocol or contract bug",
                "operational": "Operational", "consensus attack": "Consensus attack", "supply chain": "Supply chain"}


def _incidents(ctx: dict) -> list[dict]:
    if ctx.get("incidents") is None:
        ctx["incidents"] = sorted(_load_rule("incidents.yaml").get("incidents") or [], key=lambda i: i["date"], reverse=True)
    return ctx["incidents"]


def _incident_list(items: list[dict]) -> str:
    lis = []
    for i in items:
        srcs = " · ".join(f'<a href="{_e(s["url"])}">{_e(s["kind"])}</a>' for s in i.get("sources") or [])
        state = {True: "funds taken or minted", False: "no funds taken"}.get(i.get("exploited"), "losses not stated")
        lis.append(f'<li><b>{_e(_fmt_date(i["date"]))}: {_e(i["title"])}</b> '
                   f'<span class="muted">({_e(CLASS_LABELS.get(i["class"], i["class"]))}, {state})</span>'
                   f'<div class="small">{_e(i["what"])} Amount: {_e(i["amount"])}.</div>'
                   f'<div class="small muted">Sources: {srcs}</div></li>')
    return f'<ul class="plain stack">{"".join(lis)}</ul>'


def _incidents_html(symbol: str, ctx: dict) -> str:
    """Security track V3.1: dated past incidents for one asset, from rules/incidents.yaml."""
    items = [i for i in _incidents(ctx) if symbol in (i.get("assets") or [])]
    if not items:
        return ""
    return ('<section class="card stack" style="max-width:820px" aria-labelledby="inc-h"><h2 id="inc-h">Past incidents</h2>'
            + _incident_list(items) +
            '<p class="small muted">Facts only, with sources; incidents never change a readiness score. '
            'Not a complete history: entries are added from project post-mortems and official records.</p></section>')


def _libraries(ctx: dict) -> list[dict]:
    if ctx.get("pq_libraries") is None:
        ctx["pq_libraries"] = _load_rule("pq_libraries.yaml").get("libraries") or []
    return ctx["pq_libraries"]


def _advisory_rows(lib: dict) -> str:
    if not lib.get("advisories"):
        return (f'<p class="small">No advisory found in the databases searched ({_e(lib.get("searched", "advisory databases"))}) '
                f'on {_e(_fmt_date(lib["read"]))}. That is not proof that none exists.</p>')
    rows = "".join(
        f'<tr><td class="name"><a href="{_e(v["url"])}">{_e(v["id"])}</a>'
        + (f'<div class="sub">{_e(", ".join(v["aliases"]))}</div>' if v.get("aliases") else "")
        + f'</td><td>{_e(v["component"])}</td><td class="small">{_e(v["summary"])}</td>'
        f'<td>{_e(v["fixed"]) if v.get("fixed") else "<span class=muted>no fixed release recorded</span>"}</td></tr>'
        for v in lib["advisories"])
    return ('<div class="table"><table><thead><tr><th scope="col">Advisory</th><th scope="col">Part of the library</th>'
            f'<th scope="col">What</th><th scope="col">Fixed in</th></tr></thead><tbody>{rows}</tbody></table></div>')


def _version_line(lib: dict, profile_id: str, ctx: dict) -> str:
    """Which version the chain's code uses (reports/library-versions.json) and whether it has each fix."""
    lv = ctx.get("library_versions") or {}
    rec = ((lv.get("libraries") or {}).get(lib["id"]) or {}).get(profile_id)
    if not rec:
        return ""
    where = f'{_e(rec.get("file", ""))}'
    if rec.get("commit"):
        where += (f' at <a href="{_e(rec["repo"])}/commit/{_e(rec["commit"])}" class="mono">{_e(rec["commit"][:10])}</a>')
    read = f'read {_e(_fmt_date(lv.get("read_at", "")))}'
    if rec.get("error"):
        return f'<p class="small muted">Version not read ({_e(rec["error"])}); {read}.</p>'
    adv = rec.get("advisories") or {}
    missing = [k for k, ok in adv.items() if ok is False]
    unknown = [k for k, ok in adv.items() if ok is None]
    if not adv:
        verdict = "no advisories to compare against"
    elif missing:
        verdict = "<strong>older than the fix for " + _e(", ".join(missing)) + "</strong>"
    else:
        verdict = "includes the fix for every listed advisory"
    if unknown:
        verdict += f'; no fixed release to compare for {_e(", ".join(unknown))}'
    return (f'<p class="small">Version in the scanned code: <strong>{_e(rec["version"])}</strong> ({where}, {read}): '
            f'{verdict}.</p>')


def _libraries_html(a: Asset, ctx: dict) -> str:
    """Security track V3.2: post-quantum libraries this chain's scanned code uses, with their advisories."""
    ids = {p.id for p in a.profiles}
    libs = [(l, u) for l in _libraries(ctx) for u in l.get("used_by") or [] if u["profile"] in ids]
    if not libs:
        return ""
    parts = "".join(f'<h3>{_e(l["name"])} <span class="muted small">({_e(l["language"])})</span></h3>'
                    f'<p class="small">Found: {_e(u["what"])}.</p>{_version_line(l, u["profile"], ctx)}{_advisory_rows(l)}' for l, u in libs)
    return ('<section class="card stack" style="max-width:820px" aria-labelledby="lib-h"><h2 id="lib-h">Post-quantum libraries in use</h2>'
            + parts + '<p class="small muted">The version is read from the repository at the commit the scan uses; '
            'nodes in the field may run other versions. '
            '<a href="libraries.html">All libraries</a>.</p></section>')


def _security_extra(a: Asset, ctx: dict) -> str:
    wallets = ('<p class="small muted no-print" style="max-width:820px">Hardware wallets and custody HSMs: '
               '<a href="wallets.html">post-quantum support by vendor</a>.</p>')
    bridges = _bridges_for(a.symbol, ctx)
    moves = ('<p class="small" style="max-width:820px">Moves between chains over '
             + ", ".join(f'<a href="bridges.html#{_e(b["id"])}">{_e(b["name"])}</a>' for b in bridges)
             + ': whoever controls that bridge\'s signers can mint or release it on the other side.</p>') if bridges else ""
    return moves + _libraries_html(a, ctx) + _incidents_html(a.symbol, ctx) + wallets + render_badge_embed(a, ctx)


def render_badge_embed(a: Asset, ctx: dict) -> str:
    """P5: the embeddable badge for this asset, with copy-ready snippets."""
    from pqcouncil.site.badges import badge_name, snippets
    s = snippets(a.name, a.slug)
    return f"""<details class="card no-print badge-embed" style="max-width:820px"><summary><strong>Embed this badge</strong></summary>
<div class="stack"><p><img src="{_e(badge_name(a.slug))}" alt="Post-quantum readiness badge for {_e(a.name)}" height="20"></p>
<p class="small">Rebuilt with the site, so it always shows the current stage, score and evidence level. It links here and is not an endorsement. Wrong? <a href="disputes.html">Dispute it</a>.</p>
<p class="small"><strong>Markdown</strong></p><pre class="snippet"><code>{_e(s["markdown"])}</code></pre>
<p class="small"><strong>HTML</strong></p><pre class="snippet"><code>{_e(s["html"])}</code></pre></div></details>"""


def load_governance() -> dict:
    from importlib import resources
    return yaml.safe_load(resources.files("pqcouncil.rules").joinpath("governance.yaml").read_text(encoding="utf-8")) or {}


def render_disputes(ctx: dict) -> str:
    """P5: how projects and anyone else send evidence or dispute a score, with published response times."""
    g = (ctx.get("governance") or {}).get("disputes") or {}
    repo = ctx["repo_url"]
    reply, change = g.get("first_reply_days", 3), g.get("change_days", 7)
    forms = "".join(f'<li><a class="btn" href="{_e(repo)}/issues/new?template={_e(f["file"])}">{_e(f["label"])}</a> '
                    f'<span class="small muted">{_e(f["use"])}</span></li>' for f in g.get("forms") or [])  # noqa: E501
    rules = "".join(f"<li>{_e(r)}</li>" for r in g.get("rules") or [])
    body = f"""<section class="stack" style="max-width:820px"><p class="eyebrow">Evidence and disputes</p>
<h1>Think a score is wrong? Show us.</h1>
<p>Anyone can send evidence or dispute a score, stage or evidence level, including the project itself. Everything happens in public GitHub issues, by the same rules for everyone.</p>
<div class="tiles two"><div class="card tile"><b>{reply} <small>days</small></b><span>to a first reply</span></div>
<div class="card tile"><b>{change} <small>days</small></b><span>to change the data when the evidence holds</span></div></div>
<p class="small muted">Targets, counted from the day the issue is opened and from the first reply. If we miss one, the issue says so and why.</p></section>
<section class="card stack" style="max-width:820px" aria-labelledby="d-how"><h2 id="d-how">Open an issue</h2>
<ul class="form-list">{forms}</ul>
<p class="small">No GitHub account? Email <a href="mailto:filip@pqcouncil.com?subject=PQ%20Council%20dispute">filip@pqcouncil.com</a>; we open the issue for you, in public, without your address. Security problems go to the <a href="{_e(repo)}/security/advisories/new">private advisory form</a>.</p></section>
<section class="card stack" style="max-width:820px" aria-labelledby="d-rules"><h2 id="d-rules">What happens next</h2>
<ol><li>We reply within {reply} days: accepted, needs more, or declined, with the reason.</li>
<li>When the evidence holds, the change is a reviewed pull request merged within {change} days of that reply, and it shows in the asset's score history and RSS feed.</li>
<li>When it does not, the issue stays public with the reason, so anyone can add a better source.</li></ol>
<ul>{rules}</ul>
<p class="small"><a href="method.html#evidence">Evidence rules</a> · <a href="funding.html">Funding and conflicts of interest</a></p></section>"""
    return page("Evidence and disputes", "disputes.html", body, ctx)


def render_funding(ctx: dict) -> str:
    """P7: how PQ Council is funded, the conflict-of-interest declaration, and the independent review process."""
    gov = ctx.get("governance") or {}
    f, d, r = gov.get("funding") or {}, gov.get("declarations") or {}, gov.get("review") or {}
    received = f.get("received") or []
    rec = ("".join(f'<li>{_e(x["funder"])}: {_e(x["amount"])}, {_e(_fmt_date(str(x["date"])))}. {_e(x.get("purpose", ""))}</li>' for x in received)
           if received else "<li>None. PQ Council has received no grants, donations or payments.</li>")
    apps = "".join(f'<li><a href="{_e(x["url"])}">{_e(x["funder"])}</a>: proposal submitted {_e(_fmt_date(str(x["submitted"])))}. No decision yet.</li>'
                   for x in f.get("applications") or [] if x.get("status") == "submitted")
    policy = "".join(f"<li>{_e(p)}</li>" for p in f.get("policy") or [])
    repo = ctx["repo_url"]
    body = f"""<section class="stack" style="max-width:820px"><p class="eyebrow">Funding and independence</p>
<h1>Who pays for PQ Council?</h1>
<p>{_e(f.get("model", ""))}</p></section>
<section class="card stack" style="max-width:820px" aria-labelledby="f-money"><h2 id="f-money">Money</h2>
<p><strong>Received</strong></p><ul>{rec}</ul>
{f"<p><strong>Applied for</strong></p><ul>{apps}</ul>" if apps else ""}
<ul class="small">{policy}</ul></section>
<section class="card stack" style="max-width:820px" aria-labelledby="f-coi"><h2 id="f-coi">Conflicts of interest</h2>
<p>Declaration by the maintainer, {_e(gov.get("maintainer", ""))}, on {_e(_fmt_date(str(d.get("date", ""))))}:</p>
<ul><li>{_e(d.get("holdings", ""))}</li><li>{_e(d.get("paid", ""))}</li></ul>
<p class="small">{_e(d.get("note", ""))} Paid readiness reviews are offered separately by the maintainer's consulting business, never change a score, and are described on the <a href="review.html">review page</a>.</p></section>
<section class="card stack" style="max-width:820px" aria-labelledby="f-rev"><h2 id="f-rev">Independent review of the method</h2>
<p>{_e(r.get("summary", ""))}</p>
<p><a class="btn" href="{_e(repo)}/blob/main/{_e(r.get("doc", "docs/review.md"))}">How the review works</a> <a href="{_e(repo)}/issues?q=label%3Areview">Review findings</a></p></section>
<p class="small muted" style="max-width:820px">Source: <a href="{_e(repo)}/blob/main/pqcouncil/rules/governance.yaml">governance.yaml</a>, updated {_e(_fmt_date(str(gov.get("updated", ""))))}. <a href="disputes.html">Dispute a score</a>.</p>"""
    return page("Funding and conflicts of interest", "funding.html", body, ctx)


def render_api(assets: list[Asset], ctx: dict) -> str:
    """P8: API documentation with the versioned schemas and examples."""
    from pqcouncil.site.schema import SCHEMA_VERSION
    ex = next((a for a in assets if a.symbol == "SOL"), assets[0] if assets else None)
    ex_asset = json.dumps({"rank": ex.rank, "symbol": ex.symbol, "name": ex.name, "coverage": ex.coverage, "stage": ex.stage,
                           "stage_label": ex.stage_label, "score": ex.score,
                           "evidence": {k: v for k, v in (ex.evidence.to_dict() if ex.evidence else {}).items()
                                        if k in ("level", "level_label", "level_rank")} or None,
                           "page": "https://pqcouncil.com/" + ex.slug, "...": "more fields, see the schema"},
                          indent=2, ensure_ascii=False) if ex else "{}"
    files = [("api/index.json", "Entry point: every endpoint, the MCP server and the schemas.", "index"),
             ("api/assets.json", "CoinGecko top 100: stage, score, evidence level, score history.", "assets"),
             ("api/comparison.json", "Comparison audit against other trackers.", "comparison"),
             ("api/institutions.json", "Banks, insurers, networks and custodians: host results and plans.", ""),
             ("api/bridges.json", "Bridges and their signers.", ""), ("api/wallets.json", "Hardware wallets and HSMs.", ""),
             ("api/libraries.json", "Cryptography libraries by version.", ""), ("api/news.json", "Curated news, newest first.", "")]
    rows = "".join(f'<tr><td><a href="{_e(p)}"><code>/{_e(p)}</code></a></td><td>{_e(d)}</td><td>'
                   + (f'<a href="api/schema/v{SCHEMA_VERSION}/{_e(s)}.schema.json">{_e(s)}</a>' if s else "envelope") + "</td></tr>"
                   for p, d, s in files)
    body = f"""<section class="stack" style="max-width:820px"><p class="eyebrow">For developers and agents</p>
<h1>PQ Council API</h1>
<p>Static JSON, free, no key and no sign-in, rebuilt every few hours. Licensed like the data (see <a href="method.html#sources">sources and terms</a>); cite the page you use.</p>
<p><a class="btn" href="api/index.json">Open api/index.json</a> <a href="llms.txt">llms.txt</a></p></section>
<section class="card stack" style="max-width:820px" aria-labelledby="a-files"><h2 id="a-files">Endpoints</h2>
<div class="table-wrap"><table><thead><tr><th>File</th><th>What</th><th>Schema</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="small">Every page also has a markdown twin: replace <code>.html</code> with <code>.md</code>. Per-asset RSS: <code>/feeds/&lt;asset&gt;.xml</code>. Badges: <code>/badges/&lt;asset&gt;.svg</code>.</p></section>
<section class="card stack" style="max-width:820px" aria-labelledby="a-ver"><h2 id="a-ver">Versioning</h2>
<p>Every file carries <code>"schema_version": "{SCHEMA_VERSION}"</code>. Within a version we only add fields; removing, renaming or retyping a field ships as a new version under <code>/api/schema/v2/</code>, announced in the changelog. Schemas follow JSON Schema 2020-12 and are checked against the built files in every build.</p>
<p class="small">Check <code>stale</code> before quoting a score, and read <code>limits</code>: scores measure the published plan and code, not whether a chain is safe.</p></section>
<section class="card stack" style="max-width:820px" aria-labelledby="a-ex"><h2 id="a-ex">Examples</h2>
<pre class="snippet"><code>curl -s https://pqcouncil.com/api/assets.json | jq '.assets[] | select(.symbol=="SOL")'</code></pre>
<p class="small">One asset, shortened:</p><pre class="snippet"><code>{_e(ex_asset)}</code></pre>
<pre class="snippet"><code>import json, urllib.request
data = json.load(urllib.request.urlopen("https://pqcouncil.com/api/assets.json"))
assert data["schema_version"] == "{SCHEMA_VERSION}"
live = [a["symbol"] for a in data["assets"] if a["evidence"] and a["evidence"]["level_rank"] &gt;= 5]</code></pre>
<p class="small">Agents can also use the <a href="llms.txt">MCP server</a> listed in llms.txt, with the same data.</p></section>"""
    return page("PQ Council API", "api.html", body, ctx)


def _security_page(eyebrow: str, h1: str, data_file: str, tiles: list[tuple], summary: list[str], details: list[str],
                   note: str, ctas: list[tuple], ctx: dict) -> str:
    """One layout for the Security pages: heading and actions, three tiles, a card per item, details collapsed, next steps."""
    repo = (ctx.get("repo_url") or REPO_URL).rstrip("/")
    tiles_html = "".join(f'<div class="card tile"><b>{_e(n)}</b><span>{_e(label)}</span></div>' for n, label in tiles)
    cta_html = "".join(f'<div class="card stack"><h3>{_e(h)}</h3><p class="muted small">{_e(d)}</p><a class="btn" href="{_e(href)}">{_e(b)}</a></div>'
                       for h, d, b, href in ctas)
    return f"""
<section class="page-head">
<div class="stack" style="gap:8px"><p class="eyebrow">{_e(eyebrow)}</p><h1>{_e(h1)}</h1></div>
<div class="row no-print"><a class="btn primary" href="#details">Details</a><a class="btn" href="{_e(repo)}/blob/main/pqcouncil/rules/{_e(data_file)}">Data file</a></div>
</section>
<section class="tiles" aria-label="Key figures">{tiles_html}</section>
<section class="grid bridge-grid" aria-label="Summary">{"".join(summary)}</section>
<p class="muted small">{note}</p>
<section class="stack" id="details" aria-label="Details">{"".join(details)}</section>
<section class="grid cta-cards" aria-label="Next steps">{cta_html}</section>
"""


OPEN_DETAILS_SCRIPT = """<script>(function(){function o(){var d=location.hash&&document.getElementById(location.hash.slice(1));if(d&&d.tagName==='DETAILS'){d.open=true;}}
window.addEventListener('hashchange',o);o();})();</script>"""


def _summary_card(title: str, sub: str, tag: tuple[str, str], line: str, anchor: str) -> str:
    return (f'<div class="card stack bridge-card"><div class="row between"><h3>{_e(title)}</h3>{chip(tag[0], tag[1])}</div>'
            f'<p class="muted small">{sub}</p>{line}<a class="btn" href="#{_e(anchor)}">Details</a></div>')


def render_libraries(ctx: dict) -> str:
    """Security track V3.2: known flaws in post-quantum libraries that tracked chains use or the playbook names."""
    libs = _libraries(ctx)
    cards, summary = [], []
    for l in libs:
        used = "; ".join(f'{_e(u["profile"])}: {_e(u["what"])}' for u in l.get("used_by") or [])
        versions = "".join(_version_line(l, u["profile"], ctx).replace("Version in the scanned code", f'{_e(u["profile"])}: version in the scanned code')
                           for u in l.get("used_by") or [])
        pb = ", ".join(f'<a href="playbook.html#{_e(p)}">{_e(p)}</a>' for p in l.get("playbook") or [])
        where = used or (f"named in the playbook ({pb})" if pb else '<span class="muted">not found in tracked chains\' scanned code</span>')
        n = len(l.get("advisories") or [])
        users = ", ".join(sorted({u["profile"] for u in l.get("used_by") or []}))
        summary.append(_summary_card(l["name"], f'{_e(l["language"])} · <code>{_e(l["package"])}</code>',
                                     ("none", f"{n} advisor{'y' if n == 1 else 'ies'}") if n else ("live", "No advisory found"),
                                     f'<p class="small">{("Used by " + _e(users)) if users else ("In the playbook" if pb else "Not in scanned code")}</p>', l["id"]))
        cards.append(f'<details class="card how" id="{_e(l["id"])}"><summary><h2>{_e(l["name"])}</h2></summary><div class="stack">'
                     f'<p class="small">{_e(l["language"])} · <code>{_e(l["package"])}</code> · Used by: {where}</p>'
                     f'{versions}{_advisory_rows(l)}<p class="small muted">Read {_e(_fmt_date(l["read"]))}.</p></div></details>')
    repo = (ctx.get("repo_url") or REPO_URL).rstrip("/")
    body = _security_page(
        "Security · PQ libraries", "Is the new code safe?", "pq_libraries.yaml",
        [(len(libs), "libraries"), (sum(len(l.get("advisories") or []) for l in libs), "known advisories"),
         (sum(1 for l in libs if l.get("used_by")), "used by tracked chains")],
        summary, cards,
        "Post-quantum code is new, and new code has bugs: known flaws, the part of the library each concerns and the version that fixed it. "
        "The version each chain's code uses is read on every batch run. Facts only; nothing here changes a readiness score.",
        [("Bridges", "Who signs before tokens move.", "Open", "bridges.html"), ("Wallets", "Which wallets sign with what.", "Open", "wallets.html"),
         ("Listed wrong?", "Send a source, we fix it.", "Submit correction", f"{repo}/issues/new?template=score-correction.yml")], ctx)
    return page("Post-quantum libraries", "libraries.html", body, ctx, scripts=OPEN_DETAILS_SCRIPT)


def _wallet_tag(w: dict) -> tuple[str, str]:
    s = (w.get("signing") or "").lower()
    if s.startswith("yes"):
        return ("live", "PQ signing")
    if s.startswith("testnet"):
        return ("plan", "Testnet")
    if s.startswith("classical"):
        return ("none", "Classical signing")
    if w.get("algorithms"):
        return ("discussion", "PQ algorithms")
    return ("na", "Not stated")


def render_wallets(ctx: dict) -> str:
    """Security track V3.3: post-quantum support in hardware wallets and custody HSMs, from rules/wallets.yaml."""
    data = ctx.get("wallets") if ctx.get("wallets") is not None else _load_rule("wallets.yaml").get("wallets") or []
    cards, summary = [], []
    for w in data:
        srcs = " · ".join(f'<a href="{_e(s["url"])}">{_e(s["kind"])}</a> (read {_e(_fmt_date(s["read"]))})' for s in w["sources"])
        rows = [("Protects the device itself", w["device"]), ("Signs blockchain transactions with post-quantum keys", w["signing"]),
                ("Post-quantum algorithms named", ", ".join(w.get("algorithms") or []) or "none")]
        body = "".join(f'<tr><th scope="row">{_e(k)}</th><td>{_e(v)}</td></tr>' for k, v in rows)
        summary.append(_summary_card(w["name"], f'{_e(w["kind"])} · {_e(w["vendor"])}', _wallet_tag(w),
                                     f'<p class="small">{_e(", ".join(w.get("algorithms") or []) or "No post-quantum algorithm named")}</p>', w["id"]))
        cards.append(f'<details class="card how" id="{_e(w["id"])}"><summary><h2>{_e(w["name"])}</h2></summary><div class="stack">'
                     f'<p class="small muted">{_e(w["kind"])} · {_e(w["vendor"])}</p>'
                     f'<div class="table"><table><tbody>{body}</tbody></table></div><p class="small muted">Sources: {srcs}</p></div></details>')
    repo = (ctx.get("repo_url") or REPO_URL).rstrip("/")
    body = _security_page(
        "Security · Wallets and custody", "Can your wallet sign post-quantum?", "wallets.yaml",
        [(len(data), "wallets and HSMs"), (sum(1 for w in data if _wallet_tag(w)[0] == "live"), "sign post-quantum today"),
         (sum(1 for w in data if w.get("algorithms")), "name PQ algorithms")],
        summary, cards,
        "\"Quantum-ready\" can mean three things: the device protects its own boot and updates, it signs transactions with post-quantum keys, "
        "or the algorithms are available to developers. A wallet that supports ML-DSA does not make any chain post-quantum: the chain has to accept "
        "the signature first. Exceptions: chains built on post-quantum signatures (QRL) and smart-contract accounts that check one themselves. "
        "From each vendor's own statements; facts only, no score.",
        [("Bridges", "Who signs before tokens move.", "Open", "bridges.html"), ("PQ libraries", "The code chains rely on.", "Open", "libraries.html"),
         ("Listed wrong?", "Send a source, we fix it.", "Submit correction", f"{repo}/issues/new?template=score-correction.yml")], ctx)
    return page("Wallets and custody", "wallets.html", body, ctx, scripts=OPEN_DETAILS_SCRIPT)


def _hsts_text(pr: dict) -> str:
    if pr.get("hsts_error"):
        return "not read (no HTTP answer)"
    age = pr.get("hsts_max_age") or 0
    if not pr.get("hsts"):
        return "none"
    if age <= 0:
        return "header without max-age"
    days = age // 86400
    return f"{days} days" + (" + preload" if "preload" in pr["hsts"].lower() else "")


def _tls_detail_html(entry: dict, probe_by_host: dict) -> str:
    """Security track V3.4: certificate signature, validity, retired protocol versions and HSTS per host."""
    rows = []
    for role, host in (entry.get("hosts") or {}).items():
        pr = probe_by_host.get(host) or {} if host else {}
        if not pr or pr.get("error"):
            continue
        if "hsts_checked" not in pr:
            cells = '<td colspan="4" class="muted">not recorded yet; the next monthly probe adds it</td>'
        else:
            legacy = (f'<strong>accepts {_e(pr.get("legacy_tls_version", "TLS 1.1 or lower"))}</strong>'
                      if pr.get("legacy_tls") else "refused")
            days = pr.get("cert_validity_days")
            cells = (f'<td>{_e(pr.get("cert_signature_algorithm", ""))}</td>'
                     f'<td class="num">{_e(days) if days else "–"}</td><td>{legacy}</td><td>{_e(_hsts_text(pr) if pr.get("hsts_checked") else "not checked")}</td>')
        rows.append(f'<tr><td class="mono small">{_e(host)}</td>{cells}</tr>')
    if not rows:
        return ""
    return ('<h3>TLS set-up details</h3><div class="table"><table><thead><tr><th scope="col">Host</th>'
            '<th scope="col">Certificate signature</th><th scope="col">Certificate lifetime (days)</th>'
            '<th scope="col">TLS 1.0 / 1.1</th><th scope="col">HSTS</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>'
            '<p class="small muted">Security track V3.4. Recorded from the same ordinary handshakes plus one HEAD request '
            'for "/" (no redirects followed). Shown for context only: these columns do not change the score until a '
            'method update says so.</p>')


def render_review(ctx: dict) -> str:
    """Paid post-quantum readiness review for crypto projects (offered by the maintainer)."""
    body = """<section class="stack" style="max-width:820px">
<h1>Need a readiness review for your project?</h1>
<p>A written review of where your network, wallets and dependencies stand on replacing the cryptography a large quantum computer could break, and a prioritized plan for what to do next. Built on PQ Council's open data, with a source for every claim.</p>
<p>PQ Council is a non-commercial open-source project with no revenue. Reviews for individual projects are not part of it: they are offered separately by its maintainer, Filip Dimitrijevi&#263;, through his own consulting business. If you would like one, get in touch to discuss scope and timing.</p>
<p><a class="btn" href="mailto:filip@pqcouncil.com?subject=Post-quantum%20readiness%20review">Contact filip@pqcouncil.com</a> <a href="review-sample-solana.html">See a sample review (Solana)</a></p>
</section>
<section class="card stack" style="max-width:820px" aria-labelledby="rv-what">
<h2 id="rv-what">What you get</h2>
<ol>
<li><strong>Inventory.</strong> Where the project depends on quantum-vulnerable cryptography: signatures, key exchange, address formats, and dependencies such as wallets, bridges, custody and libraries.</li>
<li><strong>Status.</strong> Where the project and each dependency stand today, from public sources and PQ Council's tracker data, each claim with its source.</li>
<li><strong>Comparison.</strong> How similar networks are approaching migration, from the chains and assets PQ Council tracks.</li>
<li><strong>Roadmap.</strong> A prioritized migration plan and the open questions for your cryptographers.</li>
</ol>
</section>
<section class="card stack" style="max-width:820px" aria-labelledby="rv-not">
<h2 id="rv-not">What it is not</h2>
<p>Not a cryptographic audit, a code audit or a security guarantee. The reviewer is not a cryptographer: this is an inventory, status and planning document that your security team and cryptographers can act on. These are the first reviews, so there are no past client reports to show yet.</p>
</section>
<section class="card stack" style="max-width:820px" aria-labelledby="rv-ind">
<h2 id="rv-ind">Independence from the scores</h2>
<ul>
<li>A review never changes a project's score or star on PQ Council. Scores change only through public evidence, by the same published rules for everyone.</li>
<li>Findings that would change a score are not kept private for a client: the client publishes the evidence (for example a dated migration plan), and it is then scored like anyone else's.</li>
<li>Clients are named only with their permission. Being a client is never shown on a score page.</li>
</ul>
</section>
<section class="card stack" style="max-width:820px" aria-labelledby="rv-who">
<h2 id="rv-who">Who does it</h2>
<p>Filip Dimitrijevi&#263;, maintainer of PQ Council: about ten years as a technical product and program manager on protocol and infrastructure teams (IOG/Cardano, Parity/Polkadot, Matter Labs/zkSync, Institute of Free Technology). The review uses the same <a href="method.html">method</a> and sources as the public tracker.</p>
</section>"""
    return page("Readiness review", "review.html", body, ctx)


def render_review_sample(ctx: dict) -> str:
    """Public sample of the readiness review, built only from public sources (Solana, 25 December 2026)."""
    rows = lambda items: "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in items)
    inventory = rows([
        ("Transaction signatures", "Ed25519", "Spend from any key-controlled account: the address is the public key"),
        ("Consensus votes and certificates", "BLS (Alpenglow), Ed25519", "Forge validator votes and certificates"),
        ("Block propagation (Turbine)", "Ed25519", "Inject fake shreds by forging the leader's signature"),
        ("Signature precompiles and curve syscalls", "Ed25519, secp256k1, secp256r1, BN254, BLS12-381", "Break programs, bridges and ZK verifiers built on them"),
        ("Confidential balances", "Twisted ElGamal / Ristretto", "Reveal amounts recorded today (harvest now, decrypt later)"),
        ("Gossip", "Ed25519 node identities", "Forge cluster state for eclipse attacks"),
        ("QUIC/TLS transport", "Ed25519, X25519", "Impersonate nodes; decrypt recorded traffic"),
        ("Key generation, CLI, hardware wallets", "Ed25519, BLS", "Derive keys from public data"),
        ("Validator pipeline", "follows the above", "Inherits the signature and vote exposure"),
        ("Accounts lattice hash, Proof of History", "none (lattice hash, SHA-256)", "No change needed"),
    ])
    status = rows([
        ("User accounts", "Foundation plan: pre-registered post-quantum recovery keys under several schemes, so the network can drop a scheme that breaks; mainnet target 31 March 2027"),
        ("Signature schemes", "Anza and Firedancer have Falcon implementations; Falcon-512 already verifies inside a program at about 170,000 to 183,000 compute units (libraries not audited)"),
        ("Native syscall", "A Falcon syscall (SIMD-0461) was closed until there is more demand"),
        ("Consensus votes", "Anza's Quantumglow proposal (July 2026) replaces BLS votes with a hash-based XMSS-style signature; needs a change in both clients; no date"),
        ("Stopgap today", "Optional Winternitz vault programs; the solana-winternitz 0.1 library omits the checksum, so use a vault that includes it"),
        ("Confidential balances", "Post-quantum replacement is still research"),
    ])
    peers = rows([
        ("Pearl", "90", "activated", "XMSS signature opcode in P2MR scripts since launch (April 2026)"),
        ("Algorand", "85", "activated", "Falcon accounts, first via logic signatures, then native"),
        ("NEAR", "80", "activated", "ML-DSA access keys since protocol 2.13"),
        ("Bittensor", "75", "activated", "Opt-in ML-DSA-65 and Falcon accounts since runtime 488"),
        ("Sui", "63", "proposal", "Plan published, not live"),
        ("Ethereum", "58 (Geth)", "proposal", "Plan published, not live"),
        ("XRP Ledger", "58", "proposal", "Plan published, not live"),
        ("Bitcoin", "53", "proposal", "Plan published, not live"),
        ("<strong>Solana</strong>", "<strong>51</strong>", "proposal", "Recovery-key plan, mainnet target 31 March 2027"),
    ])
    body = f"""<section class="stack" style="max-width:860px">
<p class="muted small"><a href="review.html">Readiness review</a> &rsaquo; Sample</p>
<h1>Sample readiness review: Solana</h1>
<p class="muted small">As of 25 December 2026. An unsolicited sample built only from public sources; not commissioned or reviewed by the Solana Foundation, Anza or Jump. Current scores are on the <a href="asset-sol.html">Solana page</a>.</p>
</section>
<section class="card stack" style="max-width:860px" aria-labelledby="rs-sum"><h2 id="rs-sum">Summary</h2>
<p>Solana scored <strong>51 of 100 (grade C)</strong>: a dated plan for user accounts, but every value-holding account and every consensus path still rests on elliptic curves.</p>
<ul><li><strong>Highest exposure:</strong> a Solana address is the Ed25519 public key, so every key-controlled account is exposed from the moment it receives funds.</li>
<li><strong>Plan:</strong> users can pre-register post-quantum recovery keys; post-quantum asset security on mainnet is targeted for 31 March 2027.</li>
<li><strong>Gaps:</strong> consensus votes, block propagation, gossip and transport have no dated replacement; bridges, wallets and ZK programs must migrate their own verifiers.</li></ul></section>
<section class="card stack" style="max-width:860px" aria-labelledby="rs-inv"><h2 id="rs-inv">1. Inventory</h2>
<p>Nine of ten protocol components in the Agave validator rest on Shor-broken cryptography (Firedancer has the same exposure).</p>
<div class="table-wrap"><table class="data"><thead><tr><th>Component</th><th>Breakable primitive</th><th>What a quantum attacker could do</th></tr></thead><tbody>{inventory}</tbody></table></div>
<p class="muted small">From the <a href="{_e(ctx["repo_url"])}/blob/main/reports/chains/agave.md">Agave inventory</a>: 1,299 source files scanned, 312 findings outside tests.</p></section>
<section class="card stack" style="max-width:860px" aria-labelledby="rs-st"><h2 id="rs-st">2. Status</h2>
<div class="table-wrap"><table class="data"><thead><tr><th>Area</th><th>Where it stands</th></tr></thead><tbody>{status}</tbody></table></div>
<p class="small">Score: 100 &minus; 60 (Shor-broken crypto authorises spends and consensus) + 3 (vault mitigation) + 8 (plan at proposal stage) = 51.</p></section>
<section class="card stack" style="max-width:860px" aria-labelledby="rs-peer"><h2 id="rs-peer">3. Peers</h2>
<div class="table-wrap"><table class="data"><thead><tr><th>Network</th><th>Score</th><th>Stage</th><th>Live or planned</th></tr></thead><tbody>{peers}</tbody></table></div>
<p class="small">Algorand's path (verify in a program first, go native later) matches where Solana is with in-program Falcon; NEAR shows how access keys let users add a post-quantum key to an existing account.</p></section>
<section class="card stack" style="max-width:860px" aria-labelledby="rs-road"><h2 id="rs-road">4. Roadmap</h2>
<ol><li><strong>Before March 2027:</strong> publish the recovery-key schemes and window; get wallets, exchanges and custodians to register keys for the accounts they control.</li>
<li><strong>Now:</strong> point users to Winternitz vaults that include the checksum; warn holders of 0.1-based vaults to move funds rather than reuse keys.</li>
<li><strong>2027:</strong> audited post-quantum verification for programs (an audited in-program Falcon library, or the syscall), so bridges, smart wallets and multisigs can migrate.</li>
<li><strong>Upgrade authorities:</strong> move them to multisigs with a post-quantum plan, or freeze them.</li>
<li><strong>Consensus:</strong> set a date for Quantumglow or an alternative in both clients; then post-quantum leader signatures on shred Merkle roots.</li>
<li><strong>Gossip and transport:</strong> hybrid X25519MLKEM768 for QUIC/TLS, then post-quantum node identities.</li>
<li><strong>Confidential balances:</strong> tell users amounts are only temporarily private.</li></ol>
<h3>Open questions for cryptographers</h3>
<ul><li>Which schemes should recovery keys allow at launch, and how is one that breaks retired?</li>
<li>How is a recovery key bound to an account so the binding itself cannot be forged later?</li>
<li>What happens to accounts whose owners never register a key?</li>
<li>Can dropping vote aggregation keep finality times, given certificate sizes?</li>
<li>Is Falcon's floating-point signing safe enough in wallets and hardware devices, or should wallets default to ML-DSA?</li></ul></section>
<section class="card stack" style="max-width:860px" aria-labelledby="rs-src"><h2 id="rs-src">Sources</h2>
<ul class="plain small"><li><a href="https://solana.com/news/solana-is-going-post-quantum">Solana Foundation: Solana is going post-quantum</a></li>
<li><a href="https://blog.projecteleven.com/posts/the-quantum-threat-to-blockchains---2026-report">Project Eleven: The Quantum Threat to Blockchains, 2026 report</a></li>
<li><a href="https://github.com/blueshift-gg/winterwallet">winterwallet (Blueshift): Winternitz signatures for Solana</a></li>
<li><a href="https://github.com/deanmlittle/solana-winternitz/issues/1">solana-winternitz issue #1: signatures omit the checksum</a></li>
<li><a href="crypto.html">PQ Council crypto overview and peer scores</a></li></ul>
<p class="small">A full review covers the same four parts for one project, including its own programs, keys, upgrade authorities, bridges and custody. It is an inventory and planning document, not a cryptographic or code audit, and it never changes a score. <a href="review.html">About the review</a>.</p></section>"""
    return page("Sample readiness review: Solana", "review-sample-solana.html", body, ctx)


def _seo_head(html: str, name: str, description: str = "") -> str:
    """Add canonical, Open Graph and Twitter tags for one page; use a page-specific description when given."""
    url = SITE_ROOT + ("" if name == "index.html" else name)
    m = re.search(r"<title>(.*?)</title>", html)
    title = m.group(1) if m else "PQ Council"
    desc = _e(" ".join(description.split())[:300]) if description else _e(META_DESCRIPTION)
    old = f'<meta name="description" content="{_e(META_DESCRIPTION)}">'
    tags = (f'<meta name="description" content="{desc}">\n'
            f'<link rel="canonical" href="{url}">\n'
            f'<meta property="og:type" content="website">\n'
            f'<meta property="og:site_name" content="PQ Council">\n'
            f'<meta property="og:title" content="{title}">\n'
            f'<meta property="og:description" content="{desc}">\n'
            f'<meta property="og:url" content="{url}">\n'
            f'<meta name="twitter:card" content="summary">\n'
            f'<meta name="twitter:site" content="@pqcouncil">')
    return html.replace(old, tags, 1)


def build_site(reports: Path, registry_path: Path, out: Path, *, repo_url: str = REPO_URL,
               commit: str = "", now: datetime | None = None,
               profiles: list[Profile] | None = None) -> list[Path]:
    registry = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
    assets = load_assets(reports, registry, profiles)
    now = now or datetime.now(timezone.utc)
    ctx = {"playbook": load_playbook(), "exposure": load_exposure(), "key_holders": _load_key_holders(), "disclosure": _load_rule("disclosure.yaml"),
           "repo_url": repo_url.rstrip("/"), "commit": commit, "snapshot": str(registry.get("snapshot", "")),
           "snapshot_h": _fmt_date(str(registry.get("snapshot", ""))), "built_h": now.strftime("%-d %b %Y %H:%M UTC")}
    ctx["run"] = _read_json(reports / "run.json") or {}
    root = registry_path.parent.parent
    ctx["history"] = score_history.build(root)
    ctx["lock_reviewed"] = str((_read_json(root / "data" / "score-lock.json") or {}).get("reviewed", ""))
    link_data = fresh_data.load(root, fresh_data.LINKS_PATH)
    ctx["links"], ctx["links_checked"] = link_data.get("links", {}), str(link_data.get("checked", ""))
    ctx["freshness"] = fresh_data.load(root, fresh_data.METRIC_PATH)
    ctx["watch"] = fresh_data.load(root, fresh_data.WATCH_PATH)
    for a in assets:
        a.history = [(p.id, p.project, ctx["history"][p.id]) for p in a.profiles if ctx["history"].get(p.id)]
    ctx["assets_by_sym"] = {a.symbol: a for a in assets}
    ctx["comparison"] = load_comparison()
    ctx["governance"] = load_governance()
    ctx["pins"] = _read_json(reports / "pins.json") or []
    ctx["library_versions"] = _read_json(reports / "library-versions.json") or {}
    ctx["score_diff"] = _read_json(reports / "score-diff.json") or []
    ctx["news"] = _read_json(reports / "news.json") or {}
    bank_reg = registry_path.parent / "largest-banks-2026.yaml"
    ctx["banks"] = yaml.safe_load(bank_reg.read_text(encoding="utf-8")) if bank_reg.exists() else {}
    ctx["bank_lock"] = _read_json(registry_path.parent.parent / "data" / "bank-score-lock.json") or {}
    ctx["insurer_lock"] = _read_json(registry_path.parent.parent / "data" / "insurer-score-lock.json") or {}
    ins_reg = registry_path.parent / "insurers-iaig-2026.yaml"
    ctx["insurers"] = yaml.safe_load(ins_reg.read_text(encoding="utf-8")) if ins_reg.exists() else {}
    ctx["bank_probe"] = _read_json(registry_path.parent.parent / "data" / "banks-probe.json") or []
    ctx["insurer_probe"] = _read_json(registry_path.parent.parent / "data" / "insurers-probe.json") or []
    ctx["network_lock"] = _read_json(registry_path.parent.parent / "data" / "network-score-lock.json") or {}
    net_reg = registry_path.parent / "payment-networks-2026.yaml"
    ctx["networks"] = yaml.safe_load(net_reg.read_text(encoding="utf-8")) if net_reg.exists() else {}
    ctx["network_probe"] = _read_json(registry_path.parent.parent / "data" / "networks-probe.json") or []
    ctx["fmi_lock"] = _read_json(registry_path.parent.parent / "data" / "fmi-score-lock.json") or {}
    fmi_reg = registry_path.parent / "market-infrastructure-2026.yaml"
    ctx["fmis"] = yaml.safe_load(fmi_reg.read_text(encoding="utf-8")) if fmi_reg.exists() else {}
    ctx["fmi_probe"] = _read_json(registry_path.parent.parent / "data" / "fmis-probe.json") or []
    ctx["neobank_lock"] = _read_json(registry_path.parent.parent / "data" / "neobank-score-lock.json") or {}
    neo_reg = registry_path.parent / "neobanks-2026.yaml"
    ctx["neobanks"] = yaml.safe_load(neo_reg.read_text(encoding="utf-8")) if neo_reg.exists() else {}
    ctx["neobank_probe"] = _read_json(registry_path.parent.parent / "data" / "neobanks-probe.json") or []
    ctx["custodian_lock"] = _read_json(registry_path.parent.parent / "data" / "custodian-score-lock.json") or {}
    cus_reg = registry_path.parent / "custodians-2026.yaml"
    ctx["custodians"] = yaml.safe_load(cus_reg.read_text(encoding="utf-8")) if cus_reg.exists() else {}
    ctx["custodian_probe"] = _read_json(registry_path.parent.parent / "data" / "custodians-probe.json") or []
    from pqcouncil.news import load_rules
    ctx["news_rules"] = load_rules()
    learn_md = Path(__file__).resolve().parents[2] / "docs" / "learn.md"
    ctx["pages"] = {h for _, _, ps in SECTIONS for h, _ in ps if h != "learn.html" or learn_md.exists()}
    ran = ctx["run"].get("finished") or now.isoformat()
    ctx["scanned_h"] = _fmt_date(ran[:10])
    ctx["fresh"] = freshness(ctx, now)
    out.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    descriptions = {a.slug: a.headline for a in assets if a.headline}

    def w(name: str, html: str) -> None:
        p = out / name
        p.write_text(_seo_head(html, name, descriptions.get(name, "")), encoding="utf-8")
        written.append(p)

    from pqcouncil.site.agents import AgentLayer, md_pages
    ctx["md_pages"] = md_pages(assets, ctx, INSTITUTION_KINDS, institution_slug)
    docs_dir = Path(__file__).resolve().parents[2] / "docs"
    # Pages whose content already is markdown: the agent twin is the source itself.
    md_sources = {"explainer.md": resources.files("pqcouncil.site").joinpath("static/explainer.md"),
                  "learn.md": docs_dir / "learn.md", "playbook.md": docs_dir / "playbook.md",
                  "disclosure.md": docs_dir / "disclosure-checklist.md"}
    md_sources = {k: v for k, v in md_sources.items() if v.is_file()}
    ctx["md_pages"] |= {k[:-3] + ".html" for k in md_sources} | {"portfolio.html"}
    ctx["built"] = now.isoformat(timespec="seconds")
    w("index.html", render_home(assets, ctx))
    w("crypto.html", render_crypto(assets, ctx))
    w("institutions.html", render_institutions(ctx))
    if learn_md.exists():
        w("learn.html", render_learn(learn_md.read_text(encoding="utf-8"), ctx))
    w("method.html", render_method(ctx))
    w("explainer.html", render_explainer(ctx))
    w("compare.html", render_compare(assets, ctx))
    w("news.html", render_news(ctx))
    w("review.html", render_review(ctx))
    w("review-sample-solana.html", render_review_sample(ctx))
    w("playbook.html", render_playbook(ctx))
    w("bridges.html", render_bridges(ctx))
    w("libraries.html", render_libraries(ctx))
    w("trackers.html", render_trackers(assets, ctx))
    w("disputes.html", render_disputes(ctx))
    w("funding.html", render_funding(ctx))
    w("api.html", render_api(assets, ctx))
    w("wallets.html", render_wallets(ctx))
    w("disclosure.html", render_disclosure_page(ctx))
    w("portfolio.html", render_portfolio(assets, ctx))
    for kind in ("banks", "insurers", "networks", "fmis", "neobanks", "custodians"):
        for name, html in institution_pages(ctx, kind).items():
            w(name, html)
    for a in assets:
        if a.coverage == "client":
            w(a.slug, render_chain(a, ctx))
        elif a.coverage == "host":
            w(a.slug, render_hosted(a, ctx))
        elif a.coverage == "documented":
            w(a.slug, render_documented(a, DOCUMENTED[a.symbol], ctx))
        else:
            w(a.slug, render_uncovered(a, ctx))
    from pqcouncil.site.badges import badge_name, badge_svg
    (out / "badges").mkdir(exist_ok=True)
    for a in assets:
        bp = out / badge_name(a.slug)
        bp.write_text(badge_svg(a.symbol, a.stage_label, a.score, a.evidence.label if a.evidence else None), encoding="utf-8")
        written.append(bp)
    css = resources.files("pqcouncil.site").joinpath("static/style.css").read_text(encoding="utf-8")
    (out / "style.css").write_text(css, encoding="utf-8")
    for asset in ("favicon.svg", "logo.svg", "icon-256.png"):  # icon-256.png: the MCP server icon (server.json)
        (out / asset).write_bytes(resources.files("pqcouncil.site").joinpath(f"static/{asset}").read_bytes())
    (out / ".nojekyll").write_text("", encoding="utf-8")
    data = {"snapshot": ctx["snapshot"], "built": now.isoformat(timespec="seconds"), "commit": commit,
            "scanned": ctx["run"].get("finished", ""), "stale": ctx["fresh"],
            "assets": [{"rank": a.rank, "symbol": a.symbol, "name": a.name, "kind": a.kind, "coverage": a.coverage,
                        "stage": a.stage, "score": a.score, "headline": a.headline, "plan": a.plan,
                        "plan_source": a.plan_url, "hosts": a.hosts, "page": a.slug,
                        "evidence": a.evidence.to_dict() if a.evidence else None,
                        "score_history": {pid: [c.to_dict() for c in ch] for pid, _, ch in a.history}} for a in assets],
            "exposure": {c: {"summary": x.summary,
                             "estimates": [{"figure": e.figure, "scope": e.scope, "data": e.data,
                                            "source": {"title": e.source_title, "url": e.source_url, "kind": e.source_kind}}
                                           for e in x.estimates]}
                         for c, x in ctx["exposure"].items()}}
    (out / "data.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    written += [out / "style.css", out / "favicon.svg", out / "logo.svg", out / "icon-256.png", out / "data.json"]
    written += write_feeds(out, assets, ctx, now)
    stage_names = {k: v for k, v in STAGES.values()}
    titles = {"banks": "Banks", "insurers": "Insurers", "networks": "Payment networks", "fmis": "Exchanges and clearing",
              "neobanks": "Neobanks", "custodians": "Token issuers and custodians"}
    bridges_rule = ctx.get("bridges") if ctx.get("bridges") is not None else _load_rule("bridges.yaml")
    live = {b["id"]: b for b in _home_bridges(ctx)}
    layer = AgentLayer(assets, ctx, {
        "stage_label": lambda s: stage_names.get(s, "Not covered yet"), "stage_help": STAGE_HELP, "stage_names": stage_names,
        "kinds": {k: {**v, "title": titles.get(k, k)} for k, v in INSTITUTION_KINDS.items()}, "institution_slug": institution_slug,
        "bridges": lambda: [{**b, "onchain_reading": live.get(b["id"])} for b in (bridges_rule.get("bridges") or [])],
        "wallets": lambda: ctx.get("wallets") if ctx.get("wallets") is not None else _load_rule("wallets.yaml").get("wallets") or [],
        "libraries": lambda: _libraries(ctx),
        "comparison": lambda: {"reviewed": str((ctx.get("comparison") or {}).get("reviewed", "")),
                               "trackers": (ctx.get("comparison") or {}).get("trackers") or {},
                               "rows": comparison_rows(assets, ctx)},
        "governance": lambda: ctx.get("governance") or {},
        "news": lambda: sorted((ctx.get("news_rules") or {}).get("curated", []), key=lambda c: str(c["date"]), reverse=True)})
    layer.build()
    for name, src in md_sources.items():
        layer.files[name] = src.read_text(encoding="utf-8")
    layer.files["portfolio.md"] = (
        "# Portfolio quantum-exposure report (for agents)\n\nThe page builds a report in the browser from the holdings a person "
        "enters; nothing is sent anywhere. An agent can compute the same figures from https://pqcouncil.com/api/assets.json:\n\n"
        "- Weighted migration progress: sum of (share × score) over holdings with a score, divided by the sum of those shares.\n"
        "- On chains with post-quantum signatures live: the share of holdings whose stage is `live`.\n"
        "- With a published plan or shipped code: the share whose stage is `live`, `released` or `plan`.\n\n"
        "Shares are normalised to 100%. Tokens follow their least prepared host chain, as in the asset records.\n")
    written += layer.write(out, [p.name for p in written if p.suffix == ".html"])
    return written


__all__ = ["build_site", "load_assets", "STAGES", "SECTIONS"]
