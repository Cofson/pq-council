from pqcouncil import bank_score


def bank(name, **hosts):
    return {"rank": 1, "name": name, "gsib_bucket": None, "hosts": hosts}


EV = {"banks": [
    {"name": "Live", "match": ["live bank"], "star": "scheduled", "live_beyond_tls": True},
    {"name": "Plan", "match": ["plan bank"], "star": "proposal", "live_beyond_tls": False},
    {"name": "QKD", "match": ["qkd bank"], "star": "none", "live_beyond_tls": False},
]}
RSA = {"cert_public_key": "RSA-2048"}


def probe(*items):
    return {h: {"host": h, "hybrid": hy, **RSA, **({"error": "x"} if err else {})} for h, hy, err in items}


def test_all_hybrid_some_none_and_no_answer():
    p = probe(("a", True, False), ("b", True, False), ("c", False, False), ("d", False, True))
    r = bank_score.score_bank(bank("X", homepage="a", login="b"), p, None)
    assert r["score"] == 50 and r["grade"] == "C" and not r["reviewed"]
    r = bank_score.score_bank(bank("X", homepage="a", login="c"), p, None)
    assert r["score"] == 45
    r = bank_score.score_bank(bank("X", homepage="c", login="d"), p, None)  # unreachable host left out
    assert r["score"] == 40 and r["hosts"] == {"homepage": "classical"}
    r = bank_score.score_bank(bank("X", homepage="d"), p, None)
    assert r["score"] is None


def test_live_counts_plans_are_a_star_and_qkd_is_nothing():
    p = probe(("a", True, False))
    live = bank_score.score_bank(bank("Live Bank", homepage="a"), p, bank_score.evidence_for("Live Bank", EV))
    assert live["score"] == 75 and live["grade"] == "B" and live["star"] == "scheduled"
    plan = bank_score.score_bank(bank("Plan Bank", homepage="a"), p, bank_score.evidence_for("Plan Bank", EV))
    assert plan["score"] == 50 and plan["star"] == "proposal" and plan["reviewed"]
    qkd = bank_score.score_bank(bank("QKD Bank", homepage="a"), p, bank_score.evidence_for("QKD Bank", EV))
    assert qkd["score"] == 50 and qkd["star"] is None and qkd["reviewed"]


def test_pq_certificates_remove_the_deduction():
    p = {"a": {"host": "a", "hybrid": True, "cert_public_key": "ML-DSA-65"}}
    assert bank_score.score_bank(bank("X", homepage="a"), p, None)["score"] == 110


def test_evidence_file_rules():
    ev = bank_score.load_evidence()
    for e in ev["banks"]:
        assert e["star"] in ("none", "discussion", "proposal", "scheduled"), e["name"]
        assert isinstance(e["live_beyond_tls"], bool) and e["reviewed"]
        assert e["evidence"] or (e["star"] == "none" and e.get("searched")), e["name"]
        assert all(x["url"].startswith("https://") and x["what"] for x in e["evidence"])
    names = [e["name"] for e in ev["banks"]]
    assert {"JPMorgan Chase", "HSBC", "Industrial and Commercial Bank of China"} <= set(names)
    assert len(names) == len(set(names))


def test_evidence_matches_registry_names_uniquely():
    import yaml
    from pathlib import Path
    reg = yaml.safe_load((Path(__file__).parents[1] / "registry" / "largest-banks-2026.yaml").read_text())
    ev = bank_score.load_evidence()
    for e in ev["banks"]:
        hits = [b["name"] for b in reg["banks"] if bank_score._match(b["name"], e["match"])]
        assert len(hits) == 1, (e["name"], hits)


def test_markdown():
    p = probe(("a", True, False))
    rows = [bank_score.score_bank(bank("Plan Bank", homepage="a"), p, bank_score.evidence_for("Plan Bank", EV))]
    md = bank_score.scores_markdown(rows)
    assert "1 of 1 banks scored; 1 reviewed" in md and "★ proposal" in md
