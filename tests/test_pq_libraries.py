from types import SimpleNamespace

from pqcouncil.catalog import load_profiles
from pqcouncil.site.build import _libraries_html, _load_rule


def test_every_library_entry_is_sourced_and_points_at_real_profiles_and_playbook_entries():
    libs = _load_rule("pq_libraries.yaml")["libraries"]
    profiles = {p.id for p in load_profiles()}
    playbook = {e["id"] for e in _load_rule("playbook.yaml")["entries"]}
    for lib in libs:
        assert lib["read"] and lib["language"] and lib["package"]
        assert {u["profile"] for u in lib["used_by"]} <= profiles, lib["id"]
        assert set(lib["playbook"]) <= playbook, lib["id"]
        assert lib["used_by"] or lib["playbook"] or lib["advisories"]
        if not lib["advisories"]:
            assert lib.get("searched"), lib["id"]
        for v in lib["advisories"]:
            assert v["url"].startswith("https://") and v["component"] and v["summary"]


def test_chain_page_section_lists_its_libraries_and_their_version():
    cosmos = SimpleNamespace(profiles=[SimpleNamespace(id="cosmos-hub")])
    html = _libraries_html(cosmos, {})
    assert "CIRCL" in html and "GHSA-9763-4f94-gfch" in html and "1.3.7" in html
    assert "nodes in the field may run other versions" in html and "Version in the scanned code" not in html
    assert _libraries_html(SimpleNamespace(profiles=[SimpleNamespace(id="bitcoin-core")]), {}) == ""
    sub = _libraries_html(SimpleNamespace(profiles=[SimpleNamespace(id="subtensor")]), {})
    assert "No advisory found" in sub and "not proof that none exists" in sub


def test_version_line_says_whether_each_fix_is_included():
    from pqcouncil.site.build import _version_line

    lib = {"id": "circl"}
    ctx = {"library_versions": {"read_at": "2026-12-27", "libraries": {"circl": {
        "cosmos-hub": {"file": "go.mod", "repo": "https://github.com/cometbft/cometbft", "commit": "5c01e19cd8",
                       "version": "v1.3.6", "advisories": {"GHSA-a": True, "GHSA-b": False, "GHSA-c": None}},
        "other": {"file": "go.mod", "error": "could not resolve"}}}}}
    line = _version_line(lib, "cosmos-hub", ctx)
    assert "v1.3.6" in line and "older than the fix for GHSA-b" in line and "no fixed release to compare for GHSA-c" in line
    assert "cometbft/commit/5c01e19cd8" in line
    assert "Version not read (could not resolve)" in _version_line(lib, "other", ctx)
    assert _version_line(lib, "missing", ctx) == ""
    ok = {"library_versions": {"libraries": {"circl": {"x": {"file": "go.mod", "version": "v1.6.3", "advisories": {"A": True}}}}}}
    assert "includes the fix for every listed advisory" in _version_line(lib, "x", ok)


def test_read_versions_parses_go_mod_and_cargo_and_compares():
    from types import SimpleNamespace

    from pqcouncil.libversions import at_least, cargo_package_version, read_versions

    assert at_least("v1.6.3", "1.3.7") is True and at_least("v1.3.6", "1.3.7") is False and at_least("x", "1.0.0") is None
    assert cargo_package_version('[package]\nname = "fips204"\nversion = "0.4.6"\n[dependencies]\nversion = "9"\n') == "0.4.6"
    files = {"go.mod": "module x\nrequire github.com/cloudflare/circl v1.3.6\n",
             "vendor/fips204/Cargo.toml": '[package]\nversion = "0.4.6"\n'}
    profiles = {"cosmos-hub": SimpleNamespace(id="cosmos-hub", repo="", repos=(("cometbft", "https://g/c@abc1234"),)),
                "subtensor": SimpleNamespace(id="subtensor", repo="https://g/s", repos=())}
    libs = [{"id": "circl", "advisories": [{"id": "A", "fixed": "1.3.7"}, {"id": "B", "fixed": ""}],
             "used_by": [{"profile": "cosmos-hub", "version_from": {"repo": "cometbft", "file": "go.mod",
                                                                    "module": "github.com/cloudflare/circl"}}]},
            {"id": "fips204", "advisories": [],
             "used_by": [{"profile": "subtensor", "version_from": {"file": "vendor/fips204/Cargo.toml"}},
                         {"profile": "gone", "version_from": {"file": "x"}}]}]
    out = read_versions(libs, profiles, fetch=lambda repo, commit, path: files[path],
                        resolver=lambda ref: ref.split("@")[1] if "@" in ref else "head123")
    c = out["libraries"]["circl"]["cosmos-hub"]
    assert c["version"] == "v1.3.6" and c["commit"] == "abc1234" and c["advisories"] == {"A": False, "B": None}
    assert out["libraries"]["fips204"]["subtensor"]["version"] == "0.4.6"
    assert "gone" not in out["libraries"]["fips204"]
