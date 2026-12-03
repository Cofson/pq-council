"""Refresh the top-100 registry from CoinGecko.

Existing classifications are kept: entries are matched by CoinGecko id when
known, otherwise by symbol. New assets enter as `kind: unknown` with
`verify: true` so a human classifies them in review; assets that left the
top 100 are dropped (they remain in git history).
"""

from __future__ import annotations

import json
import os
import urllib.request
from datetime import date
from pathlib import Path

import yaml

API = "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page={n}&page=1"
FIELD_ORDER = ("rank", "symbol", "id", "name", "kind", "profile", "profiles", "fork_of", "hosts", "note", "contracts", "verify")


def fetch_markets(n: int = 100) -> list[dict]:
    req = urllib.request.Request(API.format(n=n), headers={"accept": "application/json"})
    key = os.environ.get("COINGECKO_API_KEY")
    if key:
        req.add_header("x-cg-demo-api-key", key)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def merge(registry: dict, markets: list[dict], today: str | None = None) -> tuple[dict, dict]:
    old = registry.get("coins", [])
    by_id = {c["id"]: c for c in old if c.get("id")}
    by_sym = {}
    for c in old:
        by_sym.setdefault(c["symbol"].upper(), c)

    coins, added, kept = [], [], set()
    for i, m in enumerate(markets, start=1):
        prev = by_id.get(m["id"]) or by_sym.get(m["symbol"].upper())
        if prev is not None and id(prev) in kept:
            prev = None  # symbol collision: second asset with the same ticker is new
        if prev is None:
            entry = {"kind": "unknown", "verify": True}
            added.append(m["symbol"].upper())
        else:
            entry = {k: v for k, v in prev.items() if k not in ("rank", "symbol", "id", "name")}
            kept.add(id(prev))
        entry.update(rank=m.get("market_cap_rank") or i, symbol=m["symbol"].upper(), id=m["id"], name=m["name"])
        coins.append({k: entry[k] for k in FIELD_ORDER if k in entry} | {k: v for k, v in entry.items() if k not in FIELD_ORDER})
    removed = [c["symbol"] for c in old if id(c) not in kept]
    new = {**registry, "snapshot": today or date.today().isoformat(), "source": "https://api.coingecko.com/", "coins": coins}
    return new, {"added": added, "removed": removed}


def _dump(registry: dict) -> str:
    """Header keys in block style, one flow mapping per coin (diff-friendly)."""
    head = {k: v for k, v in registry.items() if k != "coins"}
    out = yaml.safe_dump(head, sort_keys=False, allow_unicode=True)
    out += "\ncoins:\n"
    for c in registry["coins"]:
        line = yaml.safe_dump(c, default_flow_style=True, sort_keys=False, allow_unicode=True, width=10_000).strip()
        out += f"  - {line}\n"
    return out


HEADER = """# CoinGecko top 100 by market cap. Refreshed by `pqcouncil registry-refresh`.
# Classifications are human-reviewed: new assets arrive as kind: unknown,
# verify: true. See docs/top100-plan.md for the meaning of each field.
"""


def refresh(path: Path, markets: list[dict] | None = None, today: str | None = None) -> dict:
    registry = yaml.safe_load(path.read_text(encoding="utf-8"))
    new, changes = merge(registry, markets if markets is not None else fetch_markets(), today)
    path.write_text(HEADER + "\n" + _dump(new), encoding="utf-8")
    return changes
