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
    assert first["star"] is None and first["reviewed"] == ""
    r = CliRunner().invoke(main, ["institutions", "compare", str(REG), "--key", "neobanks", "--old", str(pf), "--new", str(pf)])
    assert r.exit_code == 0 and "24 of 24 hosts agree" in r.output


def test_neobank_evidence_file_loads_empty_and_summary_is_labelled():
    assert bank_score.load_evidence(bank_score.EVIDENCE_FILES["neobanks"]) == {"neobanks": []}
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
