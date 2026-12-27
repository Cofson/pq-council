import re

import yaml

from pqcouncil.site.build import CLASS_LABELS, _load_rule

REGISTRY = "registry/coingecko-top100.yaml"


def test_every_incident_is_dated_classified_sourced_and_attached():
    data = _load_rule("incidents.yaml")["incidents"]
    reg = yaml.safe_load(open(REGISTRY))
    coins = reg if isinstance(reg, list) else reg.get("coins") or []
    symbols = {(c.get("symbol") or "").upper() for c in coins}
    bridges = {b["id"] for b in _load_rule("bridges.yaml")["bridges"]}
    ids = set()
    for i in data:
        assert i["id"] not in ids
        ids.add(i["id"])
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", i["date"])
        assert i["class"] in CLASS_LABELS and i["exploited"] in (True, False, None)
        assert i["assets"] or i["bridges"]
        assert set(i["assets"]) <= symbols, i["id"]
        assert set(i["bridges"]) <= bridges, i["id"]
        assert i["sources"] and all(s["url"].startswith("https://") and s["kind"] and s["read"] for s in i["sources"])


def test_state_label_covers_unknown_losses():
    from pqcouncil.site.build import _incident_list

    base = {"date": "2025-04-21", "title": "t", "class": "supply chain", "what": "w", "amount": "a",
            "sources": [{"url": "https://x", "kind": "k"}]}
    assert "losses not stated" in _incident_list([dict(base, exploited=None)])
    assert "no funds taken" in _incident_list([dict(base, exploited=False)])
    assert "Supply chain" in _incident_list([dict(base, exploited=True)])
