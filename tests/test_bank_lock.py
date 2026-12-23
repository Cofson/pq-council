"""The bank score lock must agree with the committed probe snapshot and the evidence file."""

import json
from pathlib import Path

import pytest
import yaml

from pqcouncil import bank_score

LOCK = Path(bank_score.BANK_LOCK_PATH)
PROBE = Path(bank_score.BANK_PROBE_PATH)


def _registry():
    return yaml.safe_load(open("registry/largest-banks-2026.yaml", encoding="utf-8"))


@pytest.mark.skipif(not LOCK.exists(), reason="no bank score lock committed yet")
def test_lock_matches_probe_and_evidence():
    """Changing the evidence, the registry or the probe snapshot needs `pqcouncil banks lock` in the same PR."""
    assert PROBE.exists(), "data/bank-score-lock.json needs the probe snapshot data/banks-probe.json"
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    rebuilt = bank_score.build_lock(_registry(), json.loads(PROBE.read_text(encoding="utf-8")),
                                    reviewed=lock["reviewed"], probe_date=lock["probe_date"])
    for old, new in zip(lock["banks"], rebuilt["banks"], strict=True):
        assert old == new, f"{new['name']}: lock is out of date (run pqcouncil banks lock)"


def test_build_lock_shape():
    reg = {"source": {"attribution": "x", "tracker": "https://t"},
           "banks": [{"rank": 1, "name": "JPMorgan Chase & Co.", "country": "US", "region": "North America",
                      "gsib_bucket": 4, "hosts": {"homepage": "a.example", "login": "b.example"}},
                     {"rank": 2, "name": "Nobody Bank", "hosts": {"homepage": "c.example"}}]}
    probe = [{"host": "a.example", "hybrid": True, "cert_public_key": "ECDSA P-256"},
             {"host": "b.example", "hybrid": False, "cert_public_key": "RSA-2048"},
             {"host": "c.example", "error": "timeout"}]
    lock = bank_score.build_lock(reg, probe, reviewed="2026-12-23", probe_date="2026-12-23")
    assert lock["published"] is False
    jpm, nobody = lock["banks"]
    assert (jpm["score"], jpm["grade"], jpm["star"]) == (45, "C", "proposal")
    assert jpm["star_url"].startswith("https://")
    assert jpm["hosts"] == {"homepage": "hybrid", "login": "classical"}
    assert nobody["score"] is None and nobody["star"] is None and nobody["star_url"] == ""


ILOCK = Path(bank_score.INSURER_LOCK_PATH)
IPROBE = Path(bank_score.INSURER_PROBE_PATH)


@pytest.mark.skipif(not ILOCK.exists(), reason="no insurer score lock committed yet")
def test_insurer_lock_matches_probe_and_evidence():
    assert IPROBE.exists(), "data/insurer-score-lock.json needs the probe snapshot data/insurers-probe.json"
    lock = json.loads(ILOCK.read_text(encoding="utf-8"))
    reg = yaml.safe_load(open("registry/insurers-iaig-2026.yaml", encoding="utf-8"))
    rebuilt = bank_score.build_lock(reg, json.loads(IPROBE.read_text(encoding="utf-8")), key="insurers",
                                    evidence=bank_score.load_evidence(bank_score.INSURER_EVIDENCE),
                                    reviewed=lock["reviewed"], probe_date=lock["probe_date"])
    for old, new in zip(lock["banks"], rebuilt["banks"], strict=True):
        assert old == new, f"{new['name']}: insurer lock is out of date (run pqcouncil institutions lock)"


def test_insurer_lock_uses_number_jurisdiction_and_line():
    reg = {"source": {"url": "https://www.iais.org/register-of-iaigs/"},
           "insurers": [{"number": 7, "name": "Example Re", "jurisdiction": "Bermuda", "line": "reinsurance",
                         "hosts": {"homepage": "a.example"}}]}
    lock = bank_score.build_lock(reg, [{"host": "a.example", "hybrid": True, "cert_public_key": "RSA-2048"}],
                                 key="insurers", evidence={"insurers": []}, reviewed="2026-12-23", probe_date="2026-12-23")
    row = lock["banks"][0]
    assert (row["rank"], row["country"], row["region"], row["score"]) == (7, "Bermuda", "reinsurance", 50)
    assert row["reviewed"] == "" and lock["source_url"].startswith("https://www.iais.org")


def test_compare_probes():
    from pqcouncil.institutions import compare_probes
    c = compare_probes([{"host": "a", "hybrid": True}, {"host": "b", "error": "x"}],
                       [{"host": "a", "hybrid": False}, {"host": "b", "hybrid": True}], ["a", "b", "c"])
    assert c["hosts"] == 3 and c["agree"] == 1
    assert [(r["host"], r["old"], r["new"]) for r in c["differ"]] == [("a", "hybrid", "classical"), ("b", "no answer", "hybrid")]
