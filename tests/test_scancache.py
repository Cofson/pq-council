import json
from pathlib import Path

from pqcouncil import batch as batch_mod
from pqcouncil import scancache

ROOT = Path(__file__).resolve().parents[1]


def _runner(tmp_path, monkeypatch, cache_dir, resolver):
    from tests.test_site import PROFILE
    work = tmp_path / "work"
    work.mkdir(exist_ok=True)
    if not (work / "minichain").exists():
        (work / "minichain").symlink_to(ROOT.resolve(), target_is_directory=True)
    monkeypatch.setattr(batch_mod, "cache_key", lambda p, fp: scancache.key(p, fp, resolver=resolver))
    r = batch_mod.Runner(work, tmp_path / "reports", clone=False, log=lambda m: None, cache_dir=cache_dir)
    r.profiles["minichain"] = PROFILE
    return r


def test_cached_result_equals_a_full_scan(tmp_path, monkeypatch):
    cache = tmp_path / "cache"
    full = _runner(tmp_path, monkeypatch, cache, resolver=lambda ref: "a" * 40).scan("minichain")
    again = _runner(tmp_path, monkeypatch, cache, resolver=lambda ref: "a" * 40)
    reused = again.scan("minichain")
    assert again.scan_cache.hits == ["minichain"]
    assert json.dumps(reused.inventory.to_dict(), sort_keys=True) == json.dumps(full.inventory.to_dict(), sort_keys=True)
    assert reused.score == full.score


def test_new_commit_or_unresolved_commit_means_a_fresh_scan(tmp_path, monkeypatch):
    cache = tmp_path / "cache"
    _runner(tmp_path, monkeypatch, cache, resolver=lambda ref: "a" * 40).scan("minichain")
    moved = _runner(tmp_path, monkeypatch, cache, resolver=lambda ref: "b" * 40)
    moved.scan("minichain")
    assert moved.scan_cache.hits == []
    unknown = _runner(tmp_path, monkeypatch, cache, resolver=lambda ref: None)
    unknown.scan("minichain")
    assert unknown.scan_cache.hits == []


def test_key_changes_with_scanner_fingerprint():
    from tests.test_site import PROFILE
    assert scancache.key(PROFILE, "x", resolver=lambda r: "c" * 40) != scancache.key(PROFILE, "y", resolver=lambda r: "c" * 40)
    assert scancache.key(PROFILE, "x", resolver=lambda r: "c" * 40) == scancache.key(PROFILE, "x", resolver=lambda r: "c" * 40)
