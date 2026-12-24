"""Neobanks (V2.2): registry sanity and the shared institution machinery with key "neobanks"."""
import json
from pathlib import Path

import yaml
from click.testing import CliRunner

from pqcouncil import bank_score, institutions
from pqcouncil.cli import main

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / "registry" / "neobanks-2026.yaml"


def _reg():
    return yaml.safe_load(REG.read_text())


def test_registry_has_one_sourced_homepage_and_customer_figure_per_bank():
    banks = _reg()["neobanks"]
    assert len(banks) == 15 and [b["number"] for b in banks] == list(range(1, 16))
    assert len({b["name"] for b in banks}) == len(banks)
    assert len({b["hosts"]["homepage"] for b in banks}) == len(banks)
    for b in banks:
        assert b["kind"] and b["jurisdiction"], b["name"]
        c = b["customers"]
        assert c["reported"] and c["as_of"] and c["what"] and c["source"].startswith("https://"), b["name"]
        assert b["sites"] and all(s.startswith("https://") for s in b["sites"]), b["name"]
        assert b["host_sources"]["homepage"].startswith("https://" + b["hosts"]["homepage"]), b["name"]


def test_exclusions_are_sourced():
    for e in _reg()["excluded"]:
        assert e["name"] and e["why"] and e["source"].startswith("https://"), e


def test_lock_and_compare_work_for_neobanks(tmp_path):
    hosts = institutions.registry_hosts(_reg(), key="neobanks")
    assert len(hosts) == 24
    probe = [{"host": h, "hybrid": i % 2 == 0, "cert_public_key": "RSA-2048", "probed_at": "2026-12-24T00:00:00Z"}
             for i, h in enumerate(hosts)]
    pf = tmp_path / "probe.json"
    pf.write_text(json.dumps(probe))
    out = tmp_path / "lock.json"
    r = CliRunner().invoke(main, ["institutions", "lock", str(REG), "--key", "neobanks", "--probe", str(pf),
                                  "--out", str(out), "--reviewed", "2026-12-24"])
    assert r.exit_code == 0, r.output
    assert "15 of 15 banks scored" in r.output
    lock = json.loads(out.read_text())
    assert lock["published"] is False and len(lock["banks"]) == 15
    first = lock["banks"][0]
    assert first["name"] == "WeBank" and first["country"] == "China" and first["region"] == "digital bank"
    assert first["star"] is None and first["reviewed"] == "2026-12-24"
    r = CliRunner().invoke(main, ["institutions", "compare", str(REG), "--key", "neobanks", "--old", str(pf), "--new", str(pf)])
    assert r.exit_code == 0 and "24 of 24 hosts agree" in r.output


def test_summary_is_labelled_for_neobanks():
    reg = _reg()
    probe = [{"host": h, "hybrid": True} for h in institutions.registry_hosts(reg, key="neobanks")]
    md = institutions.probe_summary_markdown(institutions.probe_summary(reg, probe, key="neobanks"), key="neobanks")
    assert md.startswith("# Neobank TLS probe") and "| Bank |" in md


def test_workflow_uses_the_neobank_registry_and_files():
    wf = (ROOT / ".github" / "workflows" / "neobanks.yml").read_text()
    assert "registry/neobanks-2026.yaml --key neobanks" in wf and "data/neobank-score-lock.json" in wf
    assert "fmi" not in wf and "market" not in wf.lower()


def test_every_bank_has_a_login_or_a_login_search_and_sourced_hosts():
    banks = _reg()["neobanks"]
    assert sum("login" in b["hosts"] for b in banks) == 8 and sum("api" in b["hosts"] for b in banks) == 1
    for b in banks:
        hosts, src = b["hosts"], b["host_sources"]
        assert set(hosts) <= {"homepage", "login", "api"} and set(src) == set(hosts), b["name"]
        assert all(src[k].startswith("https://") for k in hosts), b["name"]
        if "login" in hosts:
            assert "login_search" not in b, b["name"]
        else:
            s = b["login_search"]
            assert s["pages"] and s["result"] and s["how"] and str(s["date"]) == "2026-12-24", b["name"]


def test_every_bank_is_reviewed_and_stars_are_sourced():
    ev = bank_score.load_evidence(bank_score.EVIDENCE_FILES["neobanks"])
    assert len(ev["neobanks"]) == 15
    for b in _reg()["neobanks"]:
        e = bank_score.evidence_for(b["name"], ev)
        assert e and e["name"] == b["name"] and str(e["reviewed"]) == "2026-12-24", b["name"]
        assert e["live_beyond_tls"] is False, b["name"]
        if e["star"] == "none":
            assert e["searched"] and not e["evidence"], b["name"]
        else:
            assert e["star"] in ("discussion", "proposal", "scheduled") and e["evidence"], b["name"]
            assert all(x["url"].startswith("https://") and x["what"] for x in e["evidence"]), b["name"]


def test_neobank_lock_matches_probe_and_evidence_and_is_published():
    lock = json.loads((ROOT / "data" / "neobank-score-lock.json").read_text(encoding="utf-8"))
    probe = json.loads((ROOT / "data" / "neobanks-probe.json").read_text(encoding="utf-8"))
    rebuilt = bank_score.build_lock(_reg(), probe, key="neobanks",
                                    evidence=bank_score.load_evidence(bank_score.EVIDENCE_FILES["neobanks"]),
                                    reviewed=lock["reviewed"], probe_date=lock["probe_date"])
    for old, new in zip(lock["banks"], rebuilt["banks"], strict=True):
        assert old == new, f"{new['name']}: neobank lock is out of date (run pqcouncil institutions lock --key neobanks)"
    assert lock["published"] is True


def test_neobank_table_and_pages_render():
    from pqcouncil.site.build import render_institution_table
    lock = json.loads((ROOT / "data" / "neobank-score-lock.json").read_text(encoding="utf-8"))
    ctx = {"neobank_lock": lock, "neobanks": _reg(), "repo_url": "https://github.com/Cofson/pq-council",
           "neobank_probe": json.loads((ROOT / "data" / "neobanks-probe.json").read_text(encoding="utf-8"))}
    html, _ = render_institution_table(lock, ctx, "neobanks")
    assert 'id="neobanks"' in html and ">Bank</button>" in html and "neobank-monzo.html" in html
