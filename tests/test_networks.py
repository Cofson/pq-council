"""Payment networks (V2-M3): registry sanity and the shared institution machinery with key "networks"."""
import json
from pathlib import Path

import yaml
from click.testing import CliRunner

from pqcouncil import bank_score, institutions
from pqcouncil.cli import main

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / "registry" / "payment-networks-2026.yaml"


def _reg():
    return yaml.safe_load(REG.read_text())


def test_registry_has_one_homepage_per_network_with_a_source():
    nets = _reg()["networks"]
    assert len(nets) == 20 and [n["number"] for n in nets] == list(range(1, 21))
    assert len({n["name"] for n in nets}) == 20
    for n in nets:
        assert n["hosts"]["homepage"] and n["sites"] and all(s.startswith("https://") for s in n["sites"]), n["name"]
        assert n["host_sources"]["homepage"].startswith("https://" + n["hosts"]["homepage"]), n["name"]
        assert n["kind"] and n["operator"] and n["jurisdiction"], n["name"]


def test_hosts_summary_and_lock_work_for_networks(tmp_path):
    reg = _reg()
    hosts = institutions.registry_hosts(reg, key="networks")
    assert "www.swift.com" in hosts and len(hosts) == len(set(hosts))
    probe = [{"host": h, "probed_at": "2026-12-23T12:00:00Z", "hybrid": i % 2 == 0, "cert_public_key": "RSA-2048"}
             for i, h in enumerate(hosts)]
    pf = tmp_path / "probe.json"
    pf.write_text(json.dumps(probe))
    out = tmp_path / "lock.json"
    r = CliRunner().invoke(main, ["institutions", "lock", str(REG), "--key", "networks", "--probe", str(pf),
                                  "--out", str(out), "--reviewed", "2026-12-23"])
    assert r.exit_code == 0, r.output
    lock = json.loads(out.read_text())
    assert lock["published"] is False and len(lock["banks"]) == 20
    swift = next(b for b in lock["banks"] if b["name"] == "SWIFT")
    assert swift["country"] == "Belgium" and swift["region"] == "messaging" and swift["score"] is not None
    assert swift["reviewed"] == "" and swift["star"] is None  # no evidence reviewed yet
    r = CliRunner().invoke(main, ["institutions", "compare", str(REG), "--key", "networks",
                                  "--old", str(pf), "--new", str(pf)])
    assert r.exit_code == 0 and "20 of 20 hosts agree" in r.output


def test_network_evidence_file_loads_empty():
    ev = bank_score.load_evidence(bank_score.EVIDENCE_FILES["networks"])
    assert ev == {"networks": []} and bank_score.evidence_for("SWIFT", ev) is None
