"""Freshness (docs/plan-2027.md, P3): notice when the world moves, check our links, and publish how fast we update.

Three jobs, run weekly by .github/workflows/freshness.yml (the network is not reachable from the site build):

- links: fetch every evidence artifact and plan source once (HEAD, then GET when HEAD is refused) and record the
  status in data/link-check.json. Broken links are listed in an issue.
- watch: for every scanned node repository, the latest GitHub release; for the specification repositories (BIPs,
  EIPs, CIPs, SIMDs, BEPs, NEPs), pull requests that mention post-quantum signature schemes. Anything new since the
  last run opens a re-review issue labelled re-review. The first run only records a baseline.
- metric: the median time from a re-review issue being opened to being closed, over the last 180 days, written to
  data/freshness.json. Fewer than three closed issues means "not enough data yet", never a made-up number.

All state lives in data/*.json so the site can show when each claim was last checked.
"""

from __future__ import annotations

import json
import os
import statistics
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

UA = "PQCouncil-freshness/1.0 (+https://pqcouncil.com/method.html#freshness)"
LINKS_PATH = "data/link-check.json"
WATCH_PATH = "data/watch-state.json"
METRIC_PATH = "data/freshness.json"
SPEC_REPOS = {
    "bitcoin/bips": "Bitcoin BIPs",
    "ethereum/EIPs": "Ethereum EIPs",
    "ethereum/ERCs": "Ethereum ERCs",
    "cardano-foundation/CIPs": "Cardano CIPs",
    "solana-foundation/solana-improvement-documents": "Solana SIMDs",
    "bnb-chain/BEPs": "BNB Chain BEPs",
    "near/NEPs": "NEAR NEPs",
}
PQ_TERMS = '"post-quantum" OR quantum OR ML-DSA OR SLH-DSA OR Falcon OR SPHINCS OR XMSS OR Dilithium'
MIN_SAMPLES = 3


def today() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


# ---------------------------------------------------------------- links

def collect_links(root: Path) -> list[str]:
    """Every evidence artifact and every plan source we cite, once each."""
    urls: list[str] = []
    ev = yaml.safe_load((root / "pqcouncil" / "rules" / "evidence.yaml").read_text(encoding="utf-8")) or {}
    for entry in (ev.get("chains") or {}).values():
        urls += [a["url"] for a in entry.get("artifacts") or [] if a.get("url")]
    for f in sorted((root / "pqcouncil" / "profiles").glob("*.yaml")):
        plan = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("migration_plan") or {}
        if isinstance(plan, dict) and str(plan.get("url", "")).startswith("https://"):
            urls.append(plan["url"])
    doc = yaml.safe_load((root / "pqcouncil" / "rules" / "documented_chains.yaml").read_text(encoding="utf-8")) or {}
    for entry in doc.get("chains") or []:
        for src in entry.get("sources") or []:
            url = src.get("url") if isinstance(src, dict) else src
            if str(url or "").startswith("https://"):
                urls.append(url)
    return list(dict.fromkeys(urls))


def check_url(url: str, timeout: int = 20) -> int:
    """HTTP status for URL (0 when unreachable). HEAD first, GET when HEAD is refused or not allowed."""
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": UA, "Accept": "*/*"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (401, 403, 405, 429, 501):
                continue
            return e.code
        except (urllib.error.URLError, TimeoutError, OSError):
            if method == "HEAD":
                continue
            return 0
    return 0


def is_ok(status: int) -> bool:
    # 401/403/429: the page exists but refuses robots or rate-limits; not evidence that the link is gone.
    return 200 <= status < 400 or status in (401, 403, 429)


def run_links(root: Path, check=check_url) -> dict:
    day = today()
    out = {"checked": day, "links": {}}
    for url in collect_links(root):
        status = check(url)
        out["links"][url] = {"status": status, "ok": is_ok(status), "checked": day}
    return out


# ---------------------------------------------------------------- watch

def _gh(path: str, token: str | None) -> dict | list | None:
    req = urllib.request.Request("https://api.github.com/" + path.lstrip("/"),
                                 headers={"User-Agent": UA, "Accept": "application/vnd.github+json",
                                          **({"Authorization": f"Bearer {token}"} if token else {})})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return None


def profile_repos(root: Path) -> dict[str, list[str]]:
    """owner/repo -> profile ids, for every profile whose source is on GitHub."""
    out: dict[str, list[str]] = {}
    for f in sorted((root / "pqcouncil" / "profiles").glob("*.yaml")):
        repo = str((yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("repo", ""))
        if repo.startswith("https://github.com/"):
            slug = "/".join(repo.removeprefix("https://github.com/").split("@")[0].split("/")[:2])
            out.setdefault(slug, []).append(f.stem)
    return out


@dataclass
class Trigger:
    kind: str  # release | spec
    repo: str
    title: str
    url: str
    profiles: list[str]

    def issue_title(self) -> str:
        who = ", ".join(self.profiles) if self.profiles else SPEC_REPOS.get(self.repo, self.repo)
        return f"Re-review {who}: {self.title}"


def run_watch(root: Path, state: dict, token: str | None = None, gh=_gh) -> tuple[dict, list[Trigger]]:
    """Compare the world with STATE; return the new state and what changed. An empty state is a baseline."""
    baseline = not state.get("releases") and not state.get("specs")
    new = {"checked": today(), "releases": dict(state.get("releases") or {}), "specs": dict(state.get("specs") or {})}
    triggers: list[Trigger] = []
    for repo, profiles in profile_repos(root).items():
        rel = gh(f"repos/{repo}/releases/latest", token)
        if not isinstance(rel, dict) or not rel.get("tag_name"):
            continue
        seen = new["releases"].get(repo, {})
        if seen.get("tag") != rel["tag_name"]:
            if seen and not baseline:
                triggers.append(Trigger("release", repo, f"{repo} released {rel['tag_name']}",
                                        rel.get("html_url", f"https://github.com/{repo}/releases"), profiles))
            new["releases"][repo] = {"tag": rel["tag_name"], "published": str(rel.get("published_at", ""))[:10]}
    since_default = (datetime.now(timezone.utc) - timedelta(days=7)).strftime("%Y-%m-%d")
    for repo in SPEC_REPOS:
        since = new["specs"].get(repo, since_default)
        q = urllib.parse.quote(f"repo:{repo} is:pr updated:>={since} ({PQ_TERMS})")
        res = gh(f"search/issues?q={q}&per_page=30", token)
        if isinstance(res, dict) and not baseline:
            for it in res.get("items", []):
                triggers.append(Trigger("spec", repo, f"{SPEC_REPOS[repo]} #{it['number']}: {it['title']}",
                                        it["html_url"], []))
        new["specs"][repo] = today()
    return new, triggers


# ---------------------------------------------------------------- metric

def median_days(issues: list[dict], now: datetime | None = None, window: int = 180) -> dict:
    """Median days from opened to closed for closed re-review issues in the window."""
    now = now or datetime.now(timezone.utc)
    spans = []
    for i in issues:
        if not i.get("closed_at"):
            continue
        opened = datetime.fromisoformat(i["created_at"].replace("Z", "+00:00"))
        closed = datetime.fromisoformat(i["closed_at"].replace("Z", "+00:00"))
        if (now - closed).days <= window:
            spans.append((closed - opened).total_seconds() / 86400)
    out = {"computed": now.strftime("%Y-%m-%d"), "window_days": window, "closed": len(spans),
           "open": sum(1 for i in issues if not i.get("closed_at")), "median_days": None}
    if len(spans) >= MIN_SAMPLES:
        out["median_days"] = round(statistics.median(spans), 1)
    return out


def load(root: Path, rel: str) -> dict:
    try:
        return json.loads((root / rel).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def token() -> str | None:
    return os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
