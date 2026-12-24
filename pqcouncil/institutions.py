"""Institutions (v2): find login and portal hosts on an institution's own web pages.

`discover` fetches each page listed under `sites` in an institution registry (an ordinary
GET, as a browser would), collects every link, and keeps those whose text or address looks
like a customer, policyholder, client or broker login or portal. The result is a list of
candidate hosts, each with the page that links to it, for a person to review before any
host goes into the registry. Pages that build their links with JavaScript show no
candidates; those are found by hand.
"""

from __future__ import annotations

import re
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

UA = "pq-council (+https://github.com/Cofson/pq-council; passive host discovery)"

# Words that mark a login or portal link, in the languages of the registry's markets.
LOGIN_WORDS = [
    "login", "log in", "log-in", "logon", "sign in", "sign-in", "signin", "my account", "myaccount",
    "online services", "customer portal", "client portal", "policyholder", "broker portal", "agent portal",
    "portal", "e-service", "eservice", "self-service", "selfservice", "my policy", "mypolicy", "manage your policy",
    "anmelden", "meine ", "mein konto", "kundenportal", "login", "connexion", "se connecter", "espace client",
    "mon espace", "accedi", "area clienti", "area riservata", "inloggen", "mijn ", "iniciar sesión", "área cliente",
    "acceso clientes", "mi cuenta", "logga in", "mina sidor", "ログイン", "マイページ", "登录", "登入", "网上服务",
    "lagin", "customer login", "e-services", "online account",
]
HREF_HINTS = re.compile(r"(login|logon|signin|sign-in|auth|sso|account|portal|myaccount|mypage|my\.|meine|mon-?espace|"
                        r"espace-?client|area-?clienti|mijn|online|secure|eservice|customer|client)", re.I)


class _Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links: list[tuple[str, str]] = []
        self._href: str | None = None
        self._text: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            a = dict(attrs)
            self._href = a.get("href")
            self._text = [a.get("aria-label") or "", a.get("title") or ""]

    def handle_data(self, data):
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._href is not None:
            self.links.append((self._href, " ".join(t.strip() for t in self._text if t and t.strip())))
            self._href = None


@dataclass
class PageResult:
    url: str
    final_url: str = ""
    status: int | None = None
    error: str = ""
    candidates: list[dict] = field(default_factory=list)


def candidates_from_html(html: str, page_url: str) -> list[dict]:
    p = _Links()
    try:
        p.feed(html)
    except Exception:  # malformed markup: keep what was parsed
        pass
    page_host = urlsplit(page_url).hostname or ""
    seen, out = set(), []
    for href, text in p.links:
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue
        url = urljoin(page_url, href)
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.hostname:
            continue
        low_text = text.lower()
        word = next((w for w in LOGIN_WORDS if w in low_text), None)
        hint = bool(HREF_HINTS.search(parts.hostname + parts.path))
        if not word and not (hint and re.search(r"(login|logon|signin|sign-in|sso|auth)", url, re.I)):
            continue
        key = (parts.hostname, parts.path)
        if key in seen:
            continue
        seen.add(key)
        out.append({"host": parts.hostname.lower(), "url": url, "text": text[:80], "matched": word or "address",
                    "same_host_as_page": parts.hostname.lower() == page_host.lower()})
    return out


def fetch(url: str, timeout: float = 20.0) -> tuple[int | None, str, str, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,*/*;q=0.5",
                                               "Accept-Language": "en,de;q=0.8,fr;q=0.7,*;q=0.5"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(3_000_000).decode(r.headers.get_content_charset() or "utf-8", "replace")
            return r.status, r.geturl(), body, ""
    except urllib.error.HTTPError as e:
        return e.code, url, "", f"HTTP {e.code}"
    except Exception as e:  # network, TLS, timeout: recorded, not fatal
        return None, url, "", f"{type(e).__name__}: {e}"[:200]


def discover(registry: dict, key: str = "insurers", fetcher=fetch) -> list[dict]:
    out = []
    for inst in registry[key]:
        pages = []
        for site in inst.get("sites", []):
            status, final, body, err = fetcher(site)
            pr = PageResult(url=site, final_url=final, status=status, error=err)
            if body:
                pr.candidates = candidates_from_html(body, final or site)
            pages.append(pr.__dict__)
        out.append({"number": inst.get("number"), "name": inst["name"], "pages": pages})
    return out


def registry_hosts(registry: dict, key: str = "insurers") -> list[str]:
    """Every reviewed host in an institution registry, de-duplicated, in registry order."""
    seen, out = set(), []
    for inst in registry[key]:
        for h in (inst.get("hosts") or {}).values():
            if h and h not in seen:
                seen.add(h)
                out.append(h)
    return out


def probe_summary(registry: dict, probe: list[dict], key: str = "insurers") -> dict:
    """Per-institution view of a probe run: which observed hosts negotiate hybrid key exchange."""
    by = {p["host"]: p for p in probe}
    rows, counts = [], {"all_hybrid": 0, "some_hybrid": 0, "none_hybrid": 0, "no_answer": 0}
    for inst in registry[key]:
        hosts = inst.get("hosts") or {}
        res = {}
        for kind, h in hosts.items():
            p = by.get(h)
            res[kind] = ("error" if not p or p.get("error") else "hybrid" if p.get("hybrid") else "classical")
        answered = [v for v in res.values() if v != "error"]
        if not answered:
            state = "no_answer"
        elif all(v == "hybrid" for v in answered):
            state = "all_hybrid"
        elif any(v == "hybrid" for v in answered):
            state = "some_hybrid"
        else:
            state = "none_hybrid"
        counts[state] += 1
        rows.append({"number": inst.get("number"), "name": inst["name"], "hosts": hosts, "result": res, "state": state})
    return {"counts": counts, "rows": rows}


SUMMARY_LABELS = {"insurers": ("Insurer", "groups", "Group"), "networks": ("Payment-network", "networks", "Network"),
                  "fmis": ("Market-infrastructure", "groups", "Group"), "neobanks": ("Neobank", "banks", "Bank"),
                  "custodians": ("Custodian and issuer", "companies", "Company")}


def probe_summary_markdown(s: dict, key: str = "insurers") -> str:
    c = s["counts"]
    title, plural, col = SUMMARY_LABELS.get(key, ("Institution", "institutions", "Institution"))
    api = any("api" in r["hosts"] for r in s["rows"])
    lines = [f"# {title} TLS probe (work file, not published)", "",
             f"{c['all_hybrid']} {plural} hybrid on every observed host, {c['some_hybrid']} on some, "
             f"{c['none_hybrid']} on none, {c['no_answer']} with no answer.", "",
             f"| # | {col} | Homepage | Login or portal |" + (" API |" if api else ""),
             "|---|---|---|---|" + ("---|" if api else "")]
    for r in s["rows"]:
        h, res = r["hosts"], r["result"]
        cell = lambda k: f"`{h[k]}` {res[k]}" if k in h else "-"
        lines.append(f"| {r['number']} | {r['name']} | {cell('homepage')} | {cell('login')} |"
                     + (f" {cell('api')} |" if api else ""))
    return "\n".join(lines) + "\n"


def discover_markdown(found: list[dict]) -> str:
    n_pages = sum(len(f["pages"]) for f in found)
    n_err = sum(1 for f in found for p in f["pages"] if p["error"])
    n_none = sum(1 for f in found if not any(p["candidates"] for p in f["pages"]))
    lines = ["# Host discovery: login and portal links on institutions' own pages", "",
             f"{len(found)} institutions, {n_pages} pages fetched, {n_err} pages failed, "
             f"{n_none} institutions with no candidate (JavaScript-built pages or no login link).", "",
             "Candidates are leads for review, not hosts: a person checks each before it goes into the registry.", ""]
    for f in found:
        lines.append(f"## {f['number']}. {f['name']}")
        for p in f["pages"]:
            state = p["error"] or f"HTTP {p['status']}"
            lines.append(f"- `{p['url']}` -> {p['final_url'] or '-'} ({state})")
            for c in p["candidates"]:
                lines.append(f"  - `{c['host']}` from \"{c['text'] or c['matched']}\" ({c['url'][:120]})")
        lines.append("")
    return "\n".join(lines)


def compare_probes(old: list[dict], new: list[dict], hosts: list[str]) -> dict:
    """Host-by-host comparison of two probe runs (V2.1: two runs must agree before publishing)."""
    def state(p):
        return "no answer" if not p or p.get("error") else ("hybrid" if p.get("hybrid") else "classical")
    a, b = {p["host"]: p for p in old}, {p["host"]: p for p in new}
    rows = [{"host": h, "old": state(a.get(h)), "new": state(b.get(h))} for h in hosts]
    differ = [r for r in rows if r["old"] != r["new"]]
    return {"hosts": len(rows), "agree": len(rows) - len(differ), "differ": differ}


def compare_markdown(c: dict, key: str = "insurers") -> str:
    title = SUMMARY_LABELS.get(key, ("Institution",))[0]
    lines = [f"# {title} probe: comparison with the committed snapshot", "",
             f"{c['agree']} of {c['hosts']} hosts agree; {len(c['differ'])} differ.", ""]
    if c["differ"]:
        lines += ["| Host | Snapshot | This run |", "|---|---|---|"]
        lines += [f"| {r['host']} | {r['old']} | {r['new']} |" for r in c["differ"]]
    return "\n".join(lines) + "\n"
