"""Market infrastructure (V2.2): registry sanity and the shared institution machinery with key "fmis"."""
import json
from pathlib import Path

import yaml
from click.testing import CliRunner

from pqcouncil import bank_score, institutions
from pqcouncil.cli import main

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / "registry" / "market-infrastructure-2026.yaml"


def _reg():
    return yaml.safe_load(REG.read_text())


def test_registry_has_one_sourced_homepage_per_group():
    groups = _reg()["fmis"]
    assert len(groups) == 24 and [g["number"] for g in groups] == list(range(1, 25))
    assert len({g["name"] for g in groups}) == len(groups)
    assert len({g["hosts"]["homepage"] for g in groups}) == len(groups)
    for g in groups:
        assert g["kind"] and g["operator"] and g["jurisdiction"], g["name"]
        assert g["sites"] and all(s.startswith("https://") for s in g["sites"]), g["name"]
        assert g["host_sources"]["homepage"].startswith("https://" + g["hosts"]["homepage"]), g["name"]


def test_lock_and_compare_work_for_fmis(tmp_path):
    reg = _reg()
    hosts = institutions.registry_hosts(reg, key="fmis")
    assert "www.dtcc.com" in hosts and "portal.dtcc.com" in hosts and len(hosts) == len(set(hosts))
    probe = [{"host": h, "probed_at": "2026-12-24T12:00:00Z", "hybrid": i % 3 != 0, "cert_public_key": "RSA-2048"}
             for i, h in enumerate(hosts)]
    pf = tmp_path / "probe.json"
    pf.write_text(json.dumps(probe))
    out = tmp_path / "lock.json"
    r = CliRunner().invoke(main, ["institutions", "lock", str(REG), "--key", "fmis", "--probe", str(pf),
                                  "--out", str(out), "--reviewed", "2026-12-24"])
    assert r.exit_code == 0, r.output
    assert "24 of 24 groups scored" in r.output
    lock = json.loads(out.read_text())
    assert lock["published"] is False and len(lock["banks"]) == 24
    dtcc = lock["banks"][0]
    assert dtcc["name"].startswith("DTCC") and dtcc["country"] == "United States" and dtcc["region"] == "CSD and CCP"
    assert dtcc["star"] == "discussion" and dtcc["reviewed"] == "2026-12-24"
    r = CliRunner().invoke(main, ["institutions", "compare", str(REG), "--key", "fmis", "--old", str(pf), "--new", str(pf)])
    assert r.exit_code == 0 and f"{len(hosts)} of {len(hosts)} hosts agree" in r.output


def test_summary_is_labelled_for_fmis():
    reg = _reg()
    probe = [{"host": h, "hybrid": True} for h in institutions.registry_hosts(reg, key="fmis")]
    md = institutions.probe_summary_markdown(institutions.probe_summary(reg, probe, key="fmis"), key="fmis")
    assert md.startswith("# Market-infrastructure TLS probe") and "| Group |" in md


def test_every_group_has_a_login_or_a_login_search_and_sourced_hosts():
    for g in _reg()["fmis"]:
        hosts, src = g["hosts"], g["host_sources"]
        assert set(hosts) <= {"homepage", "login", "api"} and set(src) == set(hosts), g["name"]
        assert all(src[k].startswith("https://") for k in hosts), g["name"]
        if "login" in hosts:
            assert "login_search" not in g, g["name"]
        else:
            s = g["login_search"]
            assert s["pages"] and s["result"] and s["how"] and str(s["date"]) == "2026-12-24", g["name"]


def test_every_group_is_reviewed_and_stars_are_sourced():
    ev = bank_score.load_evidence(bank_score.EVIDENCE_FILES["fmis"])
    assert len(ev["fmis"]) == 24
    for g in _reg()["fmis"]:
        e = bank_score.evidence_for(g["name"], ev)
        assert e and e["name"] == g["name"] and str(e["reviewed"]) == "2026-12-24", g["name"]
        assert e["live_beyond_tls"] is False, g["name"]
        if e["star"] == "none":
            assert e["searched"] and not e["evidence"], g["name"]
        else:
            assert e["star"] in ("discussion", "proposal", "scheduled") and e["evidence"], g["name"]
            assert all(x["url"].startswith("https://") and x["what"] for x in e["evidence"]), g["name"]


def test_fmi_lock_matches_probe_and_evidence_and_is_published():
    lock = json.loads((ROOT / "data" / "fmi-score-lock.json").read_text(encoding="utf-8"))
    probe = json.loads((ROOT / "data" / "fmis-probe.json").read_text(encoding="utf-8"))
    rebuilt = bank_score.build_lock(_reg(), probe, key="fmis",
                                    evidence=bank_score.load_evidence(bank_score.EVIDENCE_FILES["fmis"]),
                                    reviewed=lock["reviewed"], probe_date=lock["probe_date"])
    for old, new in zip(lock["banks"], rebuilt["banks"], strict=True):
        assert old == new, f"{new['name']}: market-infrastructure lock is out of date (run pqcouncil institutions lock --key fmis)"
    assert lock["published"] is True


def test_fmi_table_and_pages_render():
    from pqcouncil.site.build import institution_pages, render_institution_table
    lock = json.loads((ROOT / "data" / "fmi-score-lock.json").read_text(encoding="utf-8"))
    ctx = {"fmi_lock": lock, "fmis": _reg(), "repo_url": "https://github.com/Cofson/pq-council",
           "fmi_probe": json.loads((ROOT / "data" / "fmis-probe.json").read_text(encoding="utf-8"))}
    html, _ = render_institution_table(lock, ctx, "fmis")
    assert 'id="fmis"' in html and ">Group</button>" in html and "fmi-euroclear.html" in html
