"""P5 disputes and badges, P7 funding and conflicts of interest, P8 API schemas (docs/plan-2027.md)."""

from pathlib import Path

from pqcouncil.site.badges import badge_name, badge_svg, colour, snippets
from pqcouncil.site.build import load_governance

ROOT = Path(__file__).parents[1]


def test_governance_publishes_the_response_times_and_the_declaration():
    g = load_governance()
    assert g["disputes"]["first_reply_days"] == 3 and g["disputes"]["change_days"] == 7
    forms = {f["file"] for f in g["disputes"]["forms"]}
    assert forms <= {p.name for p in (ROOT / ".github" / "ISSUE_TEMPLATE").glob("*.yml")}, "every form links an existing issue template"
    assert str(g["declarations"]["date"]) == "2027-01-02"
    # An application is never shown as an outcome.
    assert all(a["status"] == "submitted" for a in g["funding"]["applications"])
    assert g["funding"]["received"] == []


def test_badge_shows_stage_score_and_evidence_and_escapes():
    svg = badge_svg("SOL", "Plan announced", 51, "Specified")
    assert "Plan announced · 51/100 · Specified" in svg and svg.startswith("<svg")
    assert colour(85) != colour(45) and colour(None) == "#6b7280"
    assert "&lt;script&gt;" in badge_svg("X", "<script>", None, None)
    assert badge_name("asset-sol.html") == "badges/asset-sol.svg"
    s = snippets("Solana", "asset-sol.html")
    assert s["markdown"].startswith("[![") and "https://pqcouncil.com/asset-sol.html" in s["html"]
