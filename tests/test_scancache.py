import json
from dataclasses import replace
from pathlib import Path

from pqcouncil import batch as batch_mod
from pqcouncil import scancache
from pqcouncil.catalog import load_profile_file

FIX = Path(__file__).parent / "fixtures"
ROOT = FIX / "minichain"
PROFILE = replace(load_profile_file(FIX / "minichain-profile.yaml"), id="minichain")


def _runner(tmp_path, monkeypatch, cache_dir, resolver):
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
    assert scancache.key(PROFILE, "x", resolver=lambda r: "c" * 40) != scancache.key(PROFILE, "y", resolver=lambda r: "c" * 40)
    assert scancache.key(PROFILE, "x", resolver=lambda r: "c" * 40) == scancache.key(PROFILE, "x", resolver=lambda r: "c" * 40)


def test_fingerprint_covers_the_scanner_but_not_code_that_only_reads_results():
    files = {str(p.relative_to(scancache.PACKAGE)) for p in scancache.scanner_files()}
    for must in ("agents/inventory.py", "catalog.py", "models.py", "rules/primitives.yaml", "rules/layers.yaml"):
        assert must in files, must
    assert any(f.startswith("profiles/") for f in files)
    for never in ("site/build.py", "onchain.py", "scoring.py", "control.py", "libversions.py",
                  "rules/bridges.yaml", "rules/incidents.yaml", "scancache.py", "batch.py"):
        assert never not in files, never


def test_relative_imports_are_followed(tmp_path, monkeypatch):
    pkg = tmp_path / "pqcouncil"
    (pkg / "agents").mkdir(parents=True)
    (pkg / "rules").mkdir()
    (pkg / "__init__.py").write_text("")
    (pkg / "agents" / "__init__.py").write_text("")
    (pkg / "agents" / "inventory.py").write_text("from .helper import x\nfrom ..models import M\n")
    (pkg / "agents" / "helper.py").write_text("NAME = 'extra.yaml'\nx = 1\n")
    (pkg / "models.py").write_text("M = 1\n")
    (pkg / "unrelated.py").write_text("")
    (pkg / "rules" / "extra.yaml").write_text("a: 1\n")
    monkeypatch.setattr(scancache, "PACKAGE", pkg)
    files = {str(p.relative_to(pkg)) for p in scancache.scanner_files()}
    assert files == {"agents/inventory.py", "agents/helper.py", "models.py", "rules/extra.yaml"}
