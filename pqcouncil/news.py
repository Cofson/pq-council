"""Researcher news: curated summaries plus titles from the researchers' own feeds.

Only titles, dates and links are taken from feeds; summaries are written by hand in
rules/research_news.yaml. A feed that fails is recorded and skipped, never fatal.
"""

from __future__ import annotations

import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from importlib import resources
from pathlib import Path

import yaml

KEYWORDS = re.compile(
    r"quantum|\bpqc?\b|\bpqai\b|shrincs|sphincs|xmss|leansig|leanxmss|leansphincs|lean ethereum|falcon|fn-dsa|"
    r"ml-?dsa|ml-?kem|dilithium|kyber|lattice|hash-based|winternitz|lamport|p2mr|bip-?36[01]|bn254|"
    r"shor|grover|qubit",
    re.I,
)
UA = "pq-council-news/1.0 (+https://github.com/Cofson/pq-council)"


@dataclass
class FeedItem:
    feed: str
    topic: str
    title: str
    url: str
    date: str  # ISO date, may be empty


def load_rules(path: Path | None = None) -> dict:
    text = (path.read_text(encoding="utf-8") if path else
            resources.files("pqcouncil.rules").joinpath("research_news.yaml").read_text(encoding="utf-8"))
    data = yaml.safe_load(text) or {}
    for c in data.get("curated", []):
        c["date"] = str(c["date"])
    return data


def _text(el, *names) -> str:
    for n in names:
        found = el.find(n)
        if found is not None:
            if found.text and found.text.strip():
                return found.text.strip()
            if found.get("href"):
                return found.get("href").strip()
    return ""


def _iso(raw: str) -> str:
    if not raw:
        return ""
    try:
        return parsedate_to_datetime(raw).astimezone(timezone.utc).date().isoformat()
    except (TypeError, ValueError):
        pass
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00")).date().isoformat()
    except ValueError:
        return raw[:10] if re.match(r"\d{4}-\d{2}-\d{2}", raw) else ""


def parse_feed(xml_text: str, name: str, topic: str) -> list[FeedItem]:
    """RSS 2.0 or Atom; titles, links and dates only."""
    root = ET.fromstring(xml_text)
    atom = "{http://www.w3.org/2005/Atom}"
    items: list[FeedItem] = []
    for it in root.iter("item"):
        items.append(FeedItem(name, topic, _text(it, "title"), _text(it, "link"),
                              _iso(_text(it, "pubDate", "{http://purl.org/dc/elements/1.1/}date"))))
    for it in root.iter(f"{atom}entry"):
        link = ""
        for ln in it.findall(f"{atom}link"):
            if ln.get("rel", "alternate") == "alternate":
                link = ln.get("href", "")
                break
        items.append(FeedItem(name, topic, _text(it, f"{atom}title"), link,
                              _iso(_text(it, f"{atom}published", f"{atom}updated"))))
    return [i for i in items if i.title and i.url.startswith("http")]


def fetch(url: str, timeout: float = 20) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/atom+xml, */*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - fixed https feed URLs from our rules
        return r.read().decode("utf-8", errors="replace")


def collect(rules: dict, *, fetcher=fetch, now: datetime | None = None, days: int = 60,
            per_feed: int = 8) -> dict:
    now = now or datetime.now(timezone.utc)
    cutoff = (now - timedelta(days=days)).date().isoformat()
    items: list[FeedItem] = []
    status = []
    for f in rules.get("feeds", []):
        try:
            got = parse_feed(fetcher(f["url"]), f["name"], f.get("topic", ""))
        except Exception as e:  # network, HTTP or XML error: record and move on
            status.append({"feed": f["name"], "ok": False, "error": type(e).__name__})
            continue
        if f.get("filter"):
            got = [i for i in got if KEYWORDS.search(i.title)]
        got = [i for i in got if not i.date or i.date >= cutoff]
        got.sort(key=lambda i: i.date, reverse=True)
        items += got[:per_feed]
        status.append({"feed": f["name"], "ok": True, "items": len(got[:per_feed])})
    seen, unique = set(), []
    for i in sorted(items, key=lambda i: i.date, reverse=True):
        if i.url not in seen:
            seen.add(i.url)
            unique.append(i)
    return {"fetched": now.isoformat(timespec="seconds"), "items": [asdict(i) for i in unique], "feeds": status}


def write(out: Path, data: dict) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
