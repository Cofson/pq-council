"""Evidence levels (docs/plan-2027.md, P1): the reviewed data follows its own rules and covers every chain."""

from pathlib import Path

import yaml

from pqcouncil import evidence as ev

ROOT = Path(__file__).parents[1]
CHAIN_KINDS = {"client", "fork", "l2", "closed"}


def test_reviewed_entries_follow_the_rules():
    rules = ev.load_rules()
    assert rules["levels"] == ev.LEVELS
    bad = {sym: ev.problems(e) for sym, e in rules["chains"].items() if ev.problems(e)}
    assert not bad, bad


def test_every_chain_with_its_own_plan_has_a_reviewed_entry():
    reg = yaml.safe_load((ROOT / "registry" / "coingecko-top100.yaml").read_text())
    chains = {c["symbol"] for c in reg["coins"] if c.get("kind") in CHAIN_KINDS}
    missing = chains - set(ev.load_rules()["chains"])
    assert not missing, f"add these to pqcouncil/rules/evidence.yaml: {sorted(missing)}"


def test_rules_reject_weak_evidence():
    assert ev.problems({"level": "announced"}) == ["announced needs at least one artifact"]
    press = {"kind": "press", "ref": "x", "url": "https://example.com"}
    assert any("press reports alone" in p for p in ev.problems({"level": "specified", "artifacts": [press]}))
    docs = {"kind": "docs", "ref": "x", "url": "https://example.com"}
    assert any("needs code" in p for p in ev.problems({"level": "testnet", "artifacts": [docs]}))
    assert ev.problems({"level": "testnet", "closed": True, "artifacts": [docs]}) == []
    assert ev.problems({"level": "mainnet-opt-in", "artifacts": [{"kind": "release", "ref": "v1", "url": "https://e.x"}]}) == []
    assert ev.problems({"level": "sure"}) == ["unknown level 'sure'"]


def test_tokens_follow_the_weakest_host_and_fallbacks_are_marked():
    strong = ev.Evidence("mainnet-opt-in")
    weak = ev.Evidence("announced")
    w = ev.weakest([("Strong", strong), ("Weak", weak)])
    assert w.level == "announced" and w.via == "Weak" and w.derived
    assert ev.weakest([]) is None
    d = ev.from_stage("plan", "https://example.com/plan")
    assert d.level == "announced" and d.derived and d.artifacts[0].url == "https://example.com/plan"
    assert ev.from_stage("na") is None and ev.from_stage("none").artifacts == []
    rec = ev.reviewed_entry("BTC").to_dict()
    assert rec["level"] == "specified" and not rec["derived"] and rec["artifacts"][0]["kind_label"] == "BIP"
