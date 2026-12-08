"""The reviewed score lock (data/score-lock.json) must agree with the profiles."""

import json
from pathlib import Path

from pqcouncil.catalog import load_profiles
from pqcouncil.scorelock import LOCK_PATH, build_lock, diff, load_lock, profile_lines
from pqcouncil.scoring import PLAN_POINTS


def _scanned_profiles():
    """Profiles the batch scans: chains in the registry and the hosts their tokens sit on."""
    import yaml

    from pqcouncil.batch import HOST_PROFILES

    reg = yaml.safe_load(open("registry/coingecko-top100.yaml", encoding="utf-8"))
    used = set()
    for c in reg["coins"]:
        used.update([c["profile"]] if c.get("profile") else c.get("profiles") or [])
        for h in c.get("hosts") or []:
            used.update(HOST_PROFILES.get(h, ()))
    return {p.id: p for p in load_profiles() if p.id in used}


def test_lock_covers_every_scanned_chain():
    lock = load_lock()
    assert lock["reviewed"]
    locked = set(lock["chains"])
    missing = {pid for pid in _scanned_profiles() if pid not in locked}
    # Profiles only used as a base for others (no chain of their own in the registry) may be absent.
    assert not missing - {"ethereum-base"}, f"not in data/score-lock.json: {sorted(missing)}"


def test_profile_lines_match_the_lock():
    """Changing a profile's mitigations or plan needs a reviewed lock update in the same PR."""
    lock = load_lock()["chains"]
    profiles = _scanned_profiles()
    assert set(lock) <= set(profiles), f"locked but no longer scanned: {sorted(set(lock) - set(profiles))}"
    for pid, entry in lock.items():
        expected = profile_lines(profiles[pid])
        locked = [x for x in entry["breakdown"] if x[0].startswith(("mitigation: ", "migration plan: "))]
        assert locked == expected, f"{pid}: profile says {expected}, lock says {locked} (run pqcouncil score-lock update)"
        assert entry["score"] == max(0, min(100, sum(x[1] for x in entry["breakdown"])))


def test_every_plan_stage_has_a_source():
    for p in load_profiles():
        if PLAN_POINTS.get(p.migration_plan_status):
            assert p.migration_plan_url.startswith("https://"), f"{p.id}: plan '{p.migration_plan_status}' has no source"


def test_diff_reports_changes(tmp_path: Path):
    chains = tmp_path / "chains"
    chains.mkdir()
    bd = [["baseline", 100], ["Shor-broken crypto authorises spends or consensus", -60]]
    (chains / "x.json").write_text(json.dumps({"profile": "x", "readiness": {"score": 40, "grade": "C", "breakdown": bd}}))
    lock = build_lock(tmp_path, reviewed="2026-12-05")
    assert diff(lock, tmp_path) == []
    bd2 = bd + [["post-quantum primitives present in production code", 10]]
    (chains / "x.json").write_text(json.dumps({"profile": "x", "readiness": {"score": 50, "grade": "C", "breakdown": bd2}}))
    (chains / "y.json").write_text(json.dumps({"profile": "y", "readiness": {"score": 40, "grade": "C", "breakdown": bd}}))
    changes = {c["profile"]: c for c in diff(lock, tmp_path)}
    assert changes["x"]["was"] == 40 and changes["x"]["now"] == 50 and "now: post-quantum" in changes["x"]["change"]
    assert changes["y"]["change"] == "not in the lock"
    assert LOCK_PATH.name == "score-lock.json"
