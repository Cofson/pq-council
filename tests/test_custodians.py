"""Custodians and issuers (V2.2): registry sanity, coverage of the top-100 tokens, and the shared machinery."""
import json
from pathlib import Path

import yaml
from click.testing import CliRunner

from pqcouncil import bank_score, institutions
from pqcouncil.cli import main

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / "registry" / "custodians-2026.yaml"
TOP100 = ROOT / "registry" / "coingecko-top100.yaml"
FIAT_BACKED = {"USDT", "USDC", "RLUSD", "USDG", "PYUSD", "USD1", "USDGO", "EURCV", "EURC", "TUSD", "SOFID", "U", "OUSD"}


def _reg():
    return yaml.safe_load(REG.read_text())


def _coins():
    return {c["symbol"]: c for c in yaml.safe_load(TOP100.read_text())["coins"]}


def test_registry_has_one_sourced_homepage_per_company():
    cos = _reg()["custodians"]
    assert len(cos) == 22 and [c["number"] for c in cos] == list(range(1, 23))
    assert len({c["name"] for c in cos}) == len(cos)
    assert len({c["hosts"]["homepage"] for c in cos}) == len(cos)
    for c in cos:
        assert c["kind"] and c["operator"] and c["tokens"], c["name"]
        assert c["sites"] and all(s.startswith("https://") for s in c["sites"]), c["name"]
        assert c["host_sources"]["homepage"].startswith("https://" + c["hosts"]["homepage"]), c["name"]


def test_every_custodial_rwa_and_fiat_backed_token_maps_once():
    coins = _coins()
    reg = _reg()
    mapped = [t for c in reg["custodians"] for t in c["tokens"]]
    excluded = [t for e in reg["excluded"] for t in e["tokens"]]
    assert len(mapped) == len(set(mapped)) and not set(mapped) & set(excluded)
    for t in mapped + excluded:
        assert t in coins, t
        assert coins[t]["kind"] in ("custodial", "rwa", "token"), t
    must = {s for s, c in coins.items() if c["kind"] in ("custodial", "rwa")} | (FIAT_BACKED & set(coins))
    assert must == set(mapped) | set(excluded)
    for e in reg["excluded"]:
        assert e["why"], e


def test_lock_and_compare_work_for_custodians(tmp_path):
    hosts = institutions.registry_hosts(_reg(), key="custodians")
    assert len(hosts) == 34
    probe = [{"host": h, "hybrid": True, "cert_public_key": "ECDSA-P256", "probed_at": "2026-12-24T00:00:00Z"} for h in hosts]
    pf = tmp_path / "probe.json"
    pf.write_text(json.dumps(probe))
    out = tmp_path / "lock.json"
    r = CliRunner().invoke(main, ["institutions", "lock", str(REG), "--key", "custodians", "--probe", str(pf),
                                  "--out", str(out), "--reviewed", "2026-12-24"])
    assert r.exit_code == 0, r.output
    assert "22 of 22 companies scored" in r.output
    lock = json.loads(out.read_text())
    assert lock["published"] is False and len(lock["banks"]) == 22
    assert lock["banks"][0]["name"] == "Tether" and lock["banks"][0]["region"] == "stablecoin issuer"
    r = CliRunner().invoke(main, ["institutions", "compare", str(REG), "--key", "custodians", "--old", str(pf), "--new", str(pf)])
    assert r.exit_code == 0 and "34 of 34 hosts agree" in r.output


def test_summary_is_labelled_for_custodians():
    reg = _reg()
    probe = [{"host": h, "hybrid": True} for h in institutions.registry_hosts(reg, key="custodians")]
    md = institutions.probe_summary_markdown(institutions.probe_summary(reg, probe, key="custodians"), key="custodians")
    assert md.startswith("# Custodian and issuer TLS probe") and "| Company |" in md


def test_every_company_is_reviewed_and_stars_are_sourced():
    ev = bank_score.load_evidence(bank_score.EVIDENCE_FILES["custodians"])
    assert len(ev["custodians"]) == 22
    for c in _reg()["custodians"]:
        e = bank_score.evidence_for(c["name"], ev)
        assert e and e["name"] == c["name"] and str(e["reviewed"]) == "2026-12-24", c["name"]
        if e["star"] == "none":
            assert e["searched"] and not e["evidence"] and e["live_beyond_tls"] is False, c["name"]
        else:
            assert e["star"] in ("discussion", "proposal", "scheduled") and e["evidence"], c["name"]
            assert all(x["url"].startswith("https://") and x["what"] for x in e["evidence"]), c["name"]
    live = [e["name"] for e in ev["custodians"] if e["live_beyond_tls"]]
    assert live == ["Anchorage Digital"]


def test_token_pages_link_their_published_custodian():
    from pqcouncil.site.build import _custodian_note_html, custodian_for_symbol
    ctx = {"custodians": _reg(), "custodian_lock": {"published": True, "banks": [
        {"name": "Circle", "score": 50, "star": "scheduled"}]}}
    c = custodian_for_symbol("EURC", ctx)
    assert c == {"name": "Circle", "page": "custodian-circle.html", "score": 50, "star": "scheduled"}
    assert 'href="custodian-circle.html"' in _custodian_note_html("USDC", ctx)
    assert custodian_for_symbol("DAI", ctx) is None
    ctx["custodian_lock"]["published"] = False
    assert _custodian_note_html("USDC", ctx) == ""


def test_workflow_uses_the_custodian_registry_and_files():
    wf = (ROOT / ".github" / "workflows" / "custodians.yml").read_text()
    assert "registry/custodians-2026.yaml --key custodians" in wf and "data/custodian-score-lock.json" in wf
    assert "neobank" not in wf


def test_every_company_has_a_login_or_a_login_search_and_sourced_hosts():
    cos = _reg()["custodians"]
    assert sum("login" in c["hosts"] for c in cos) == 12
    for c in cos:
        hosts, src = c["hosts"], c["host_sources"]
        assert set(hosts) <= {"homepage", "login", "api"} and set(src) == set(hosts), c["name"]
        assert all(src[k].startswith("https://") for k in hosts), c["name"]
        if "login" in hosts:
            assert "login_search" not in c, c["name"]
        else:
            s = c["login_search"]
            assert s["pages"] and s["result"] and s["how"] and str(s["date"]) == "2026-12-24", c["name"]


def test_custodian_lock_matches_probe_and_evidence_and_is_published():
    lock = json.loads((ROOT / "data" / "custodian-score-lock.json").read_text(encoding="utf-8"))
    probe = json.loads((ROOT / "data" / "custodians-probe.json").read_text(encoding="utf-8"))
    rebuilt = bank_score.build_lock(_reg(), probe, key="custodians",
                                    evidence=bank_score.load_evidence(bank_score.EVIDENCE_FILES["custodians"]),
                                    reviewed=lock["reviewed"], probe_date=lock["probe_date"])
    for old, new in zip(lock["banks"], rebuilt["banks"], strict=True):
        assert old == new, f"{new['name']}: custodian lock is out of date (run pqcouncil institutions lock --key custodians)"
    assert lock["published"] is True and len(lock["banks"]) == 22
