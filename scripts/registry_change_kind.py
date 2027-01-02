"""Classify a CoinGecko registry refresh for the registry workflow.

Prints one word:
  unchanged  the file is identical
  ranks      only ranks, names or the snapshot date changed
  review     an asset entered or left the top 100, or any entry still needs classification

Both "ranks" and "review" are committed and published automatically; "review" also opens an issue listing the
entries that need a classification (`--unclassified FILE` prints them as a Markdown list).
"""

import sys
from pathlib import Path

import yaml


def kind(before_text: str, after_text: str) -> str:
    if before_text == after_text:
        return "unchanged"
    before, after = yaml.safe_load(before_text) or {}, yaml.safe_load(after_text) or {}
    coins_b, coins_a = before.get("coins") or [], after.get("coins") or []
    ids_b = {c.get("id") or c.get("symbol") for c in coins_b}
    ids_a = {c.get("id") or c.get("symbol") for c in coins_a}
    if ids_b != ids_a:
        return "review"
    if any(c.get("kind") == "unknown" or c.get("verify") for c in coins_a):
        return "review"
    # Nothing but rank, name and the snapshot date may differ.
    strip = lambda c: {k: v for k, v in c.items() if k not in ("rank", "name")}  # noqa: E731
    by_id_b = {c.get("id") or c.get("symbol"): strip(c) for c in coins_b}
    if any(by_id_b[c.get("id") or c.get("symbol")] != strip(c) for c in coins_a):
        return "review"
    return "ranks"


def unclassified(text: str) -> list[str]:
    """Markdown list items for entries that still need a human classification."""
    coins = (yaml.safe_load(text) or {}).get("coins") or []
    return [f"- [ ] rank {c.get('rank')}: {c.get('name')} ({c.get('symbol')}), https://www.coingecko.com/en/coins/{c.get('id')}"
            for c in coins if c.get("kind") == "unknown" or c.get("verify")]


if __name__ == "__main__":
    if sys.argv[1] == "--unclassified":
        print("\n".join(unclassified(Path(sys.argv[2]).read_text())))
    else:
        print(kind(Path(sys.argv[1]).read_text(), Path(sys.argv[2]).read_text()))
