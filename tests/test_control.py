from pqcouncil.control import power_of, summarise, weakest


def eoa(a="0x1"):
    return {"address": a, "kind": "eoa"}


def safe(t, owners, weights=None):
    return {"address": "0xs", "kind": "safe", "threshold": t, "owners": owners, "weights": weights or []}


def test_role_names_map_to_powers():
    assert power_of("proxy admin (EIP-1967)") == "upgrade"
    assert power_of("UPGRADER") == "upgrade"
    assert power_of("MINTER_ROLE (2/4)") == "mint" and power_of("masterMinter") == "mint"
    assert power_of("blacklister") == "freeze" and power_of("ASSET_PROTECTION_ROLE") == "freeze"
    assert power_of("freeze authority") == "freeze"
    assert power_of("PAUSE_ROLE") == "pause" and power_of("pauser") == "pause"
    assert power_of("owner") == "control" and power_of("ward (1/2)") == "control"
    assert power_of("DEFAULT_ADMIN_ROLE") == "control"
    assert power_of("CLAIM_OPERATOR_ROLE") == "other"


def test_multisig_needs_threshold_keys_and_weighted_needs_fewest_heaviest():
    assert weakest(safe(3, [eoa(str(i)) for i in range(6)])).signatures == 3
    assert weakest(safe(5, [eoa("a"), eoa("b"), eoa("c")], weights=[4, 1, 1])).signatures == 2
    assert weakest(safe(4, [eoa("a")])).signatures is None


def test_timelock_adds_delay_and_a_separate_executor():
    same = {"kind": "timelock", "delay_seconds": 86400, "proposers": [eoa("p")], "executors": [eoa("p")]}
    other = {"kind": "timelock", "delay_seconds": 86400, "proposers": [eoa("p")], "executors": [eoa("e")]}
    anyone = {"kind": "timelock", "delay_seconds": 3600, "proposers": [safe(2, [eoa("a"), eoa("b")])],
              "executors": [{"address": "0x0", "kind": "anyone"}]}
    assert (weakest(same).signatures, weakest(same).delay_seconds) == (1, 86400)
    assert weakest(other).signatures == 2
    assert (weakest(anyone).signatures, weakest(anyone).delay_seconds) == (2, 3600)


def test_contract_holders_are_not_counted_but_their_owner_is_shown():
    token = {"roles": {"minter": {"kind": "contract", "controller": safe(2, [eoa("a"), eoa("b")])},
                       "pauser": eoa()}}
    s = summarise(token, "ethereum")
    rows = {r["power"]: r for r in s["rows"]}
    assert rows["mint"]["signatures_text"] == "contract; its owner needs 2 keys"
    assert rows["pause"]["signatures_text"] == "1 key" and rows["pause"]["delay"] == "none"
    assert "1 role holder is a contract" in s["verdict"]


def test_verdict_names_the_chain_scheme_and_empty_tokens_have_no_summary():
    s = summarise({"roles": {"mint authority": {"kind": "solana-key"}}}, "solana")
    assert s["scheme"] == "Ed25519" and "None is post-quantum" in s["verdict"]
    assert summarise({"roles": {}}, "ethereum") is None
    assert summarise({"roles": {"owner": eoa()}, "error": "x"}, "ethereum") is None


def test_token_with_no_followable_path_says_so():
    s = summarise({"roles": {"ward": {"kind": "contract"}}}, "ethereum")
    assert s["verdict"].startswith("No path could be followed") and s["rows"][0]["scheme"] == "–"


def test_bridges_page_labels_analyst_figures_and_unstated_fields():
    from pqcouncil.site.build import _load_rule, render_bridges

    data = _load_rule("bridges.yaml")
    for b in data["bridges"]:
        assert b["sources"] and all(s["url"].startswith("https://") and s["read"] for s in b["sources"])
        assert b["classical"] in (True, False, None)
        for c in b.get("carries") or []:
            assert c["symbol"] and c["source"].startswith("https://")
    # Every mapped token is one of the tracked top-100 assets, so its asset page can link the bridge.
    import re
    from pathlib import Path
    reg = (Path(__file__).parents[1] / "registry" / "coingecko-top100.yaml").read_text()
    tracked = set(re.findall(r"symbol: ([A-Z0-9.]+)", reg))
    mapped = {c["symbol"] for b in data["bridges"] for c in b.get("carries") or []}
    assert mapped <= tracked, mapped - tracked
