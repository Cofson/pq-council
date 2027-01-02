"""P5 disputes and badges, P7 funding and conflicts of interest, P8 API schemas (docs/plan-2027.md)."""

import json
from pathlib import Path

import pytest

from pqcouncil.site.badges import badge_name, badge_svg, colour, snippets
from pqcouncil.site.build import load_governance
from pqcouncil.site.schema import SCHEMA_VERSION, SCHEMAS
from tests.test_site import _build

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


def test_site_writes_badges_governance_pages_and_schemas(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch)
    assert (out / "badges" / "asset-mini.svg").exists()
    page = (out / "asset-mini.html").read_text()
    assert "Embed this badge" in page and "badges/asset-mini.svg" in page
    disputes = (out / "disputes.html").read_text()
    assert "3 <small>days</small>" in disputes and "7 <small>days</small>" in disputes
    assert "issues/new?template=score-correction.yml" in disputes
    funding = (out / "funding.html").read_text()
    assert "No decision yet" in funding and "NLnet" in funding and "No holdings" in funding
    for md in ("disputes.md", "funding.md", "api.md"):
        assert (out / md).exists()
    index = json.loads((out / "api" / "index.json").read_text())
    assert index["schema_version"] == SCHEMA_VERSION and set(index["schemas"]) == {n[:-12] for n in SCHEMAS}
    assert "disputes.html" in (out / "index.html").read_text(), "the footer links the dispute process"


def test_built_api_matches_its_versioned_schemas(tmp_path, monkeypatch):
    jsonschema = pytest.importorskip("jsonschema")
    out = _build(tmp_path, monkeypatch)
    for name in SCHEMAS:
        schema = json.loads((out / "api" / "schema" / f"v{SCHEMA_VERSION}" / name).read_text())
        data = json.loads((out / "api" / name.replace(".schema.json", ".json")).read_text())
        errors = [e.message for e in jsonschema.Draft202012Validator(schema).iter_errors(data)]
        assert not errors, f"{name}: {errors[:3]} (a breaking change needs a new schema version)"
    for f in (out / "api").glob("*.json"):
        assert json.loads(f.read_text())["schema_version"] == SCHEMA_VERSION, f.name
