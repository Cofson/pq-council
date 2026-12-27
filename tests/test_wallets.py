from pqcouncil.site.build import _load_rule


def test_every_wallet_entry_answers_the_three_questions_from_vendor_sources():
    wallets = _load_rule("wallets.yaml")["wallets"]
    assert len({w["id"] for w in wallets}) == len(wallets)
    for w in wallets:
        assert w["device"] and w["signing"] and isinstance(w["algorithms"], list)
        assert w["kind"] in ("hardware wallet", "software wallet", "custody HSM")
        assert w["sources"] and all(s["url"].startswith("https://") and s["kind"].startswith("vendor") and s["read"]
                                    for s in w["sources"])


def test_software_wallets_are_listed_and_a_yes_names_where_it_works():
    wallets = {w["id"]: w for w in _load_rule("wallets.yaml")["wallets"]}
    soft = [w for w in wallets.values() if w["kind"] == "software wallet"]
    assert len(soft) >= 3
    for w in soft:
        if w["signing"].startswith("Yes"):
            assert "on the" in w["signing"] or "on EVM" in w["signing"], w["id"]
    assert wallets["qrl-zond-wallet"]["signing"].startswith("Testnet only")
