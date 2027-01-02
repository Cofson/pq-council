import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("rck", Path(__file__).parents[1] / "scripts" / "registry_change_kind.py")
rck = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rck)

BASE = """snapshot: '2027-01-01'
coins:
  - {rank: 1, symbol: BTC, id: bitcoin, name: Bitcoin, kind: client, profile: bitcoin-core}
  - {rank: 2, symbol: ETH, id: ethereum, name: Ethereum, kind: client}
"""


def test_unchanged_and_ranks_only():
    assert rck.kind(BASE, BASE) == "unchanged"
    swapped = BASE.replace("2027-01-01", "2027-01-02").replace("rank: 1", "rank: X").replace("rank: 2", "rank: 1").replace("rank: X", "rank: 2")
    assert rck.kind(BASE, swapped) == "ranks"


def test_new_removed_or_reclassified_assets_need_review():
    added = BASE + "  - {rank: 3, symbol: NEW, id: new-coin, name: New, kind: unknown, verify: true}\n"
    assert rck.kind(BASE, added) == "review"
    removed = BASE.split("  - {rank: 2")[0]
    assert rck.kind(BASE, removed) == "review"
    changed = BASE.replace("profile: bitcoin-core", "profile: other")
    assert rck.kind(BASE, changed) == "review"



def test_unclassified_lists_entries_that_need_a_kind():
    added = BASE + "  - {rank: 3, symbol: NEW, id: new-coin, name: New, kind: unknown, verify: true}\n"
    assert rck.unclassified(BASE) == []
    assert rck.unclassified(added) == ["- [ ] rank 3: New (NEW), https://www.coingecko.com/en/coins/new-coin"]

