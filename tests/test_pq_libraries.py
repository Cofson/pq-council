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


def test_chain_page_section_lists_its_libraries_and_says_versions_are_not_checked():
    cosmos = SimpleNamespace(profiles=[SimpleNamespace(id="cosmos-hub")])
    html = _libraries_html(cosmos, {})
    assert "CIRCL" in html and "GHSA-9763-4f94-gfch" in html and "1.3.7" in html
    assert "Whether the chain runs an affected version is not checked here" in html
    assert _libraries_html(SimpleNamespace(profiles=[SimpleNamespace(id="bitcoin-core")]), {}) == ""
    sub = _libraries_html(SimpleNamespace(profiles=[SimpleNamespace(id="subtensor")]), {})
    assert "No advisory found" in sub and "not proof that none exists" in sub
