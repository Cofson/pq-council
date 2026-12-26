from pqcouncil.documented import load_documented
from pqcouncil.scoring import PLAN_POINTS


def test_documented_chains_follow_the_formula_and_are_sourced():
    docs = load_documented()
    assert set(docs) == {"HYPE", "INJ", "PI"}
    for d in docs.values():
        assert d.score == 100 - (60 if d.shor_broken else 0) + PLAN_POINTS[d.plan]
        assert d.sources and all(s["kind"] in {"docs", "announcement", "press"} and s["url"].startswith("https://") for s in d.sources)
        if d.plan == "none":
            assert d.searched
    assert (docs["HYPE"].score, docs["INJ"].score, docs["PI"].score) == (48, 43, 40)


def test_press_only_evidence_stays_at_discussion():
    for d in load_documented().values():
        if d.plan not in ("none", "discussion"):
            assert any(s["kind"] in ("docs", "announcement") for s in d.sources), d.symbol


def test_site_builds_documented_pages(tmp_path):
    import subprocess
    import sys
    subprocess.run([sys.executable, "-m", "pqcouncil.cli", "site", "registry/coingecko-top100.yaml", "--out", str(tmp_path)],
                   check=True, capture_output=True)
    html = (tmp_path / "asset-hype.html").read_text()
    assert "Readiness 48 / 100" in html and "Nothing here is verified in code" in html
    assert "Readiness 40 / 100" in (tmp_path / "asset-pi.html").read_text()
