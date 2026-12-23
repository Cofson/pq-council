from pathlib import Path

import pytest
import yaml

from pqcouncil import banks

FIX = Path(__file__).parent / "fixtures" / "pqs_bank_adoption.csv"


def reg():
    return banks.build_registry(FIX.read_text(), retrieved="2026-12-15")


def test_build_registry_fields_and_order():
    r = reg()
    assert [b["rank"] for b in r["banks"]] == [1, 2, 5, 40, None]
    icbc, abc, jpm, ex, extra = r["banks"]
    assert icbc["assets_usd_bn"] == 7645.80 and icbc["region"] == "Asia-Pacific"
    assert icbc["hosts"] == {"homepage": "www.icbc.com.cn", "login": "mybank.icbc.com.cn"}
    assert icbc["pqs"] == {"homepage": "classical", "login": "classical"}
    assert abc["pqs"]["login"] == "undetermined"
    assert jpm["hosts"]["homepage"] == "www.jpmorganchase.com"  # scheme and path stripped
    assert jpm["pqs"] == {"homepage": "hybrid", "login": "hybrid", "api": "hybrid"}
    assert ex["pqs"] == {"homepage": "hybrid"}  # empty result falls back to groups
    assert r["source"]["license"] == "CC BY 4.0"
    # G-SIBs outside the ranking come from rules/bank_extras.yaml, after the ranked banks.
    assert extra["name"] == "State Street Corporation" and extra["gsib_bucket"] == 1 and extra["added_by_hand"]
    assert extra["pqs"] == {} and extra["hosts"]["homepage"] == "www.statestreet.com"
    assert extra["host_sources"]["login"].startswith("https://www.statestreet.com/")
    assert "State Street" not in r["gsibs_outside_list"]


def test_gsib_tagging():
    r = reg()
    b = {x["name"]: x["gsib_bucket"] for x in r["banks"]}
    assert b["JPMorgan Chase & Co."] == 4
    assert b["Industrial and Commercial Bank of China Ltd."] == 3
    assert b["Agricultural Bank of China Ltd."] == 2
    assert b["Example Regional Bank"] is None
    assert "Wells Fargo" in r["gsibs_outside_list"]
    assert "JP Morgan Chase" not in r["gsibs_outside_list"]


def test_gsib_list_is_complete():
    g = banks.load_gsibs()
    assert len(g["banks"]) == 29
    counts = {}
    for x in g["banks"]:
        counts[x["bucket"]] = counts.get(x["bucket"], 0) + 1
    assert counts == {4: 1, 3: 5, 2: 7, 1: 16}


def test_bank_of_china_does_not_match_other_china_banks():
    g = banks.load_gsibs()
    assert banks.gsib_bucket("Bank of China Ltd.", g)[1] == "Bank of China"
    assert banks.gsib_bucket("China Construction Bank Corp.", g)[1] == "China Construction Bank"
    assert banks.gsib_bucket("Bank of Communications Co. Ltd.", g)[1] == "Bank of Communications"


@pytest.mark.parametrize("result,groups,want", [
    ("classical-only", "x25519", "classical"),
    ("Classical (TLS 1.2 only)", "", "classical"),
    ("PQC", "", "hybrid"),
    ("hybrid ML-KEM", "", "hybrid"),
    ("", "X25519MLKEM768", "hybrid"),
    ("", "secp256r1", "classical"),
    ("undetermined", "", "undetermined"),
    ("", "", ""),
])
def test_classify(result, groups, want):
    assert banks.classify(result, groups) == want


def test_header_change_fails_loudly():
    with pytest.raises(ValueError, match="header changed"):
        banks.build_registry("name,url\nA,b\n", retrieved="x")


def test_hosts_and_crosscheck():
    r = reg()
    hs = banks.hosts(r)
    assert hs[0] == "www.icbc.com.cn" and "api.chase.com" in hs and len(hs) == len(set(hs))
    probe = [
        {"host": "www.icbc.com.cn", "hybrid": False},
        {"host": "mybank.icbc.com.cn", "hybrid": True},  # disagrees
        {"host": "perbank.abchina.com", "hybrid": False},  # tracker undetermined
        {"host": "www.jpmorganchase.com", "hybrid": True},
        {"host": "secure.chase.com", "hybrid": True},
        {"host": "api.chase.com", "hybrid": False, "error": "timeout"},
    ]
    cc = banks.crosscheck(r, probe)
    assert cc["counts"] == {"agree": 3, "disagree": 1, "not_comparable": 4}
    assert cc["reasons"] == {"tracker_undetermined": 1, "client_cert_required": 0, "probe_error": 1, "not_probed": 2,
                             "not_tested_by_tracker": 0}
    md = banks.crosscheck_markdown(cc, r)
    assert "## Disagreements" in md and "mybank.icbc.com.cn" in md and "CC BY 4.0" in md
    assert "## Tracker undetermined" in md and "perbank.abchina.com" in md
    assert "## Probe errors" in md and "timeout" in md
    assert "1 the tracker could not decide, 1 our probe got no answer, 2 not probed" in md


def test_dump_roundtrip():
    r = reg()
    text = banks.dump_registry(r)
    assert text.startswith("# v2 bank registry")
    assert yaml.safe_load(text)["banks"][0]["name"].startswith("Industrial")


def test_insurer_registry_matches_iais_register():
    import yaml
    from pathlib import Path
    reg = yaml.safe_load((Path(__file__).parents[1] / "registry" / "insurers-iaig-2026.yaml").read_text())
    ins = [i for i in reg["insurers"] if i["iaig"]]
    assert len(ins) == 61 and [i["number"] for i in ins] == list(range(1, 62))
    assert len({i["jurisdiction"] for i in ins}) == 19
    extra = [i for i in reg["insurers"] if not i["iaig"]]
    assert [i["name"].split()[0] for i in extra] == ["China", "Ping", "Life"] and all(i["added_because"] for i in extra)
    assert all(i["sites"] and all(s.startswith("https://") for s in i["sites"]) for i in reg["insurers"])
    assert {i["name"] for i in ins} >= {"Allianz SE", "AXA", "Zurich Insurance Group", "MetLife, Inc."}
    assert reg["source"]["url"] == "https://www.iais.org/register-of-iaigs/"
