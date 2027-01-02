"""P2 comparison audit and P6 full-stack view (docs/plan-2027.md)."""

from pathlib import Path

import yaml

from pqcouncil import evidence as ev
from pqcouncil.site.build import VERDICTS, _layer_text, load_comparison, stack_layers

ROOT = Path(__file__).parents[1]
CHAIN_KINDS = {"client", "fork", "l2", "closed"}


def test_comparison_covers_the_twenty_largest_chains_with_valid_verdicts():
    comp = load_comparison()
    reg = yaml.safe_load((ROOT / "registry" / "coingecko-top100.yaml").read_text())
    top20 = [c["symbol"] for c in sorted(reg["coins"], key=lambda c: c["rank"]) if c.get("kind") in CHAIN_KINDS][:20]
    # The list is fixed on its review date; ranks move daily, so allow a few to drift out between reviews.
    assert len(set(top20) & set(comp["chains"])) >= 16
    for sym, c in comp["chains"].items():
        assert c["verdict"] in VERDICTS, sym
        assert c.get("note"), sym
        assert c.get("defillama") or c.get("cmc"), sym
        if c["verdict"] == "we_updated":
            assert c.get("sources"), f"{sym}: an update must cite where we checked it"
    for key, t in comp["trackers"].items():
        assert t["url"].startswith("https://") and t.get("how"), key


def test_we_updated_entries_are_reflected_in_the_evidence_data():
    comp, rules = load_comparison(), ev.load_rules()
    for sym, c in comp["chains"].items():
        if c["verdict"] == "we_updated":
            assert str(rules["chains"][sym].get("reviewed")) == str(comp["reviewed"]), sym


def test_stack_layers_count_production_files_by_layer():
    report = {"findings": [
        {"layer": "wallet", "status": "shor-broken", "hits": [{"comment": False}]},
        {"layer": "consensus", "status": "pq", "hits": [{"comment": False}]},
        {"layer": "consensus", "status": "shor-broken", "hits": [{"comment": True}]},  # comment only: not counted
        {"layer": "test", "status": "shor-broken", "hits": [{"comment": False}]},
    ]}
    rows = {label: (b, p) for label, b, p in stack_layers(report)}
    assert rows["User keys and wallets"] == (1, 0)
    assert rows["Consensus and validator keys"] == (0, 1)
    assert rows["Node network"] == (0, 0)
    assert _layer_text(0, 0).startswith("No matches")
    assert "post-quantum code present in 2" in _layer_text(3, 2)
