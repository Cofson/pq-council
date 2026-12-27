from pqcouncil.site.build import _load_rule


def test_every_wallet_entry_answers_the_three_questions_from_vendor_sources():
    wallets = _load_rule("wallets.yaml")["wallets"]
    assert len({w["id"] for w in wallets}) == len(wallets)
    for w in wallets:
        assert w["device"] and w["signing"] and isinstance(w["algorithms"], list)
        assert w["kind"] in ("hardware wallet", "software wallet", "custody HSM")
        assert w["sources"] and all(s["url"].startswith("https://") and s["kind"].startswith("vendor") and s["read"]
                                    for s in w["sources"])
