import json
import re
from dataclasses import replace
from pathlib import Path

import pytest
import yaml

import pqcouncil.batch as batch_mod
from pqcouncil.catalog import load_profile_file, load_profiles
from pqcouncil.site import build_site
from pqcouncil.site.schema import SCHEMA_VERSION, SCHEMAS

FIX = Path(__file__).parent / "fixtures"
ROOT = FIX / "minichain"
PROFILE = replace(load_profile_file(FIX / "minichain-profile.yaml"), id="minichain",
                  headline="Minichain keys are exposed.", plan_note="Soft fork drafted.",
                  migration_plan_status="proposal", migration_plan_url="https://example.invalid/plan")


def _build(tmp_path, monkeypatch, bank_lock=None, insurer_lock=None, bank_registry=None, bank_probe=None,
           network_lock=None, network_registry=None, fmi_lock=None, fmi_registry=None,
           neobank_lock=None, neobank_registry=None, custodian_lock=None, custodian_registry=None,
           extra_coins=None):
    work = tmp_path / "work"
    work.mkdir()
    (work / "minichain").symlink_to(ROOT.resolve(), target_is_directory=True)
    monkeypatch.setitem(batch_mod.HOST_PROFILES, "minichain", ("minichain",))
    runner = batch_mod.Runner(work, tmp_path / "reports", clone=False, log=lambda m: None)
    runner.profiles["minichain"] = PROFILE
    registry = {
        "snapshot": "2026-12-03",
        "coins": [
            {"rank": 1, "symbol": "MINI", "name": "MiniChain", "kind": "client", "profile": "minichain"},
            {"rank": 2, "symbol": "TOK", "name": "Token <script>", "kind": "token", "hosts": ["minichain"]},
            {"rank": 3, "symbol": "SHUT", "name": "Closed", "kind": "closed"},
        ],
    }
    registry["coins"] += extra_coins or []
    rows = runner.run(registry)
    batch_mod.write_index(rows, tmp_path / "reports", "2026-12-03")
    (tmp_path / "registry").mkdir()
    reg = tmp_path / "registry" / "registry.yaml"
    reg.write_text(yaml.safe_dump(registry))
    if bank_registry is not None:
        (tmp_path / "registry" / "largest-banks-2026.yaml").write_text(yaml.safe_dump(bank_registry))
    if network_registry is not None:
        (tmp_path / "registry" / "payment-networks-2026.yaml").write_text(yaml.safe_dump(network_registry))
    if custodian_registry is not None:
        (tmp_path / "registry" / "custodians-2026.yaml").write_text(yaml.safe_dump(custodian_registry))
    if neobank_registry is not None:
        (tmp_path / "registry" / "neobanks-2026.yaml").write_text(yaml.safe_dump(neobank_registry))
    if fmi_registry is not None:
        (tmp_path / "registry" / "market-infrastructure-2026.yaml").write_text(yaml.safe_dump(fmi_registry))
    if bank_lock is not None or insurer_lock is not None or bank_probe is not None or network_lock is not None or fmi_lock is not None or neobank_lock is not None or custodian_lock is not None:
        (tmp_path / "data").mkdir()
    if custodian_lock is not None:
        (tmp_path / "data" / "custodian-score-lock.json").write_text(json.dumps(custodian_lock))
    if neobank_lock is not None:
        (tmp_path / "data" / "neobank-score-lock.json").write_text(json.dumps(neobank_lock))
    if fmi_lock is not None:
        (tmp_path / "data" / "fmi-score-lock.json").write_text(json.dumps(fmi_lock))
    if network_lock is not None:
        (tmp_path / "data" / "network-score-lock.json").write_text(json.dumps(network_lock))
    if bank_probe is not None:
        (tmp_path / "data" / "banks-probe.json").write_text(json.dumps(bank_probe))
    if bank_lock is not None:
        (tmp_path / "data" / "bank-score-lock.json").write_text(json.dumps(bank_lock))
    if insurer_lock is not None:
        (tmp_path / "data" / "insurer-score-lock.json").write_text(json.dumps(insurer_lock))
    out = tmp_path / "site"
    build_site(tmp_path / "reports", reg, out, commit="abc1234def", profiles=[PROFILE])
    return out


def test_site_builds_every_page(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch)
    for name in ["index.html", "crypto.html", "institutions.html", "learn.html", "portfolio.html", "method.html",
                 "playbook.html", "disclosure.html", "style.css", "data.json",
                 "asset-mini.html", "asset-tok.html", "asset-shut.html"]:
        assert (out / name).exists(), name
    chain = (out / "asset-mini.html").read_text()
    assert "Minichain keys are exposed." in chain and "Plan announced" in chain
    assert "Signature checks" in chain  # risk card from a component with production hits
    assert "Avoid address reuse." in chain  # profile user action
    assert "https://example.invalid/plan" in chain
    assert "Not covered yet" in (out / "asset-shut.html").read_text()
    data = json.loads((out / "data.json").read_text())
    assert [a["coverage"] for a in data["assets"]] == ["client", "host", "none"]


def test_site_escapes_registry_text(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch)
    for name in ["crypto.html", "asset-tok.html", "portfolio.html"]:
        html = (out / name).read_text()
        assert "Token <script>" not in html, name
    assert "Token &lt;script&gt;" in (out / "asset-tok.html").read_text()


def test_every_builtin_profile_has_a_briefing():
    for p in load_profiles():
        assert p.headline and p.plan_note, p.id


def test_hosts_without_a_coin_link_to_the_chain_report(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch)
    html = (out / "asset-tok.html").read_text()
    assert "reports/chains/minichain.md" in html and "Plan announced" in html


def test_hosts_with_a_coin_link_to_its_page(tmp_path, monkeypatch):
    monkeypatch.setitem(batch_mod.HOST_COINS, "minichain", "MINI")
    out = _build(tmp_path, monkeypatch)
    assert 'href="asset-mini.html"' in (out / "asset-tok.html").read_text()


def test_uncovered_and_hosted_pages_carry_the_disclosure_checklist(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch)
    assert "Questions to ask the project" in (out / "asset-shut.html").read_text()
    assert "Questions to ask the issuer" in (out / "asset-tok.html").read_text()
    assert "Hash-based validator signatures" in (out / "playbook.html").read_text()



def test_plain_words():
    from types import SimpleNamespace as NS

    from pqcouncil.exposure import load_exposure
    from pqcouncil.playbook import load_playbook
    from pqcouncil.site.build import Asset, HostInfo, plain_chain, plain_token

    ctx = {"exposure": load_exposure(), "playbook": load_playbook(), "key_holders": []}

    def chain(sym, name, chain_id, model, pid):
        return Asset(rank=1, symbol=sym, name=name, kind="chain", coverage="direct", stage="none", score=50,
                     headline="", plan="", profiles=[NS(id=pid, chain=chain_id, model=model)])

    btc = " ".join(plain_chain(chain("BTC", "Bitcoin", "bitcoin", "utxo", "bitcoin-core"), ctx))
    assert "Using each address once" in btc and "6.04M BTC" in btc
    sol = " ".join(plain_chain(chain("SOL", "Solana", "solana", "account", "agave"), ctx))
    assert "On Solana, an address is its public key" in sol
    near = " ".join(plain_chain(chain("NEAR", "NEAR Protocol", "near", "account", "nearcore"), ctx))
    assert "already works on NEAR Protocol's mainnet" in near

    snap = {"chain": "ethereum", "block": 1, "read_at": "2026-12-04", "tokens": {"USDX": {"error": "", "roles": {
        "owner": {"address": "0x1", "kind": "eoa", "revealed": True}}}}}
    tok = Asset(rank=2, symbol="USDX", name="USDX", kind="token", coverage="hosted", stage="none", score=None,
                headline="", plan="", host_infos=[HostInfo(key="ethereum", name="Ethereum", stage="none", score=50, plan="",
                                                           page="asset-eth.html")])
    text = " ".join(plain_token(tok, dict(ctx, key_holders=[snap])))
    assert "as exposed as that account" in text and "on Ethereum some of the issuer's powers sit with single keys" in text


def test_explainer_markdown():
    from pqcouncil.site.build import markdown_to_html
    title, html = markdown_to_html(
        "# T\n\nA **b** and *c* with [link](https://pqcouncil.com/method.html) at 2^256.\n\n"
        "## Head one\n\n| A | B |\n| --- | --- |\n| x | [y](https://example.org/a_b) |\n\n- one\n- two\n\n1. first\n")
    assert title == "T"
    assert '<b>b</b>' in html and '<em>c</em>' in html and '<sup>256</sup>' in html
    assert '<a href="method.html">link</a>' in html
    assert '<h2 id="head-one">Head one</h2>' in html
    assert '<td><a href="https://example.org/a_b">y</a></td>' in html
    assert '<ul><li>one</li><li>two</li></ul>' in html and '<ol><li>first</li></ol>' in html


def test_freshness_warnings():
    from datetime import datetime, timezone

    from pqcouncil.site.build import freshness, render_freshness

    now = datetime(2026, 12, 30, tzinfo=timezone.utc)
    ctx = {"snapshot": "2026-12-03", "snapshot_h": "3 Dec 2026",
           "key_holders": [{"chain": "tron", "read_at": "2026-12-04"}, {"chain": "ethereum", "read_at": "2026-12-29"}],
           "run": {"skipped": [{"what": "monero", "reason": "clone failed"}]},
           "pins": [{"where": "cronos", "name": "cosmos-sdk", "state": "drift", "detail": "go.mod now names v2"},
                    {"where": "canton", "name": "splice", "state": "ok", "detail": "moved"}]}
    items = freshness(ctx, now)
    scopes = [f["scope"] for f in items]
    assert scopes == ["site", "keys:tron", "scan:monero", "scan:cronos"]
    ctx["fresh"] = items
    assert "TRON" in render_freshness(ctx, ("keys:tron",)) and render_freshness(ctx, ("keys:ethereum",)) == ""
    assert render_freshness({"fresh": []}) == ""


def test_pins_match_profiles_and_gomod():
    import yaml

    from pqcouncil.pins import check_pin, gomod_version, load_pins, pinned_refs

    reg = yaml.safe_load(open("registry/coingecko-top100.yaml", encoding="utf-8"))
    listed = {(p["where"], p["repo"], p["commit"]) for p in load_pins()["pins"]}
    assert pinned_refs(reg) == listed  # every pinned ref has a policy entry, and nothing extra

    gomod = ("module x\nrequire github.com/a/b v1.2.3\n"
             "replace github.com/cosmos/cosmos-sdk => github.com/f/cosmos-sdk v0.54.4-0.20260924083050-23eef471a53c\n")
    assert gomod_version(gomod, "github.com/cosmos/cosmos-sdk").endswith("23eef471a53c")
    assert gomod_version(gomod, "github.com/a/b") == "v1.2.3"
    from datetime import date
    pin = {"where": "cronos", "name": "cosmos-sdk", "repo": "r", "commit": "23eef471a53c239c", "reviewed": "2026-12-04",
           "check": "gomod", "parent": "p", "file": "go.mod", "module": "github.com/cosmos/cosmos-sdk"}
    ok = check_pin(pin, date(2026, 12, 5), 120, fetch=lambda r, f: gomod, remote=lambda r, ref: None)
    assert ok.state == "ok"
    moved = gomod.replace("23eef471a53c", "aaaaaaaaaaaa")
    assert check_pin(pin, date(2026, 12, 5), 120, fetch=lambda r, f: moved, remote=lambda r, ref: None).state == "drift"
    assert check_pin(pin, date(2027, 6, 1), 120, fetch=lambda r, f: gomod, remote=lambda r, ref: None).state == "review"
    tagged = "require github.com/cosmos/cosmos-sdk v0.3.12\n"
    assert check_pin(pin, date(2026, 12, 5), 120, fetch=lambda r, f: tagged,
                     remote=lambda r, ref: "23eef471a53c239c" if ref == "refs/tags/v0.3.12" else None).state == "ok"


def test_overview_is_one_table_by_market_cap(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch)
    html = (out / "crypto.html").read_text()
    assert html.count("<table") == 1 and 'id="all"' in html
    ranks = [int(r) for r in __import__("re").findall(r'<tr data-rank="(\d+)"', html)]
    assert ranks == sorted(ranks) and len(ranks) == 3  # chain, token and uncovered asset, by market cap
    # Search by name, stage chips, sortable columns, three tiles and the next-step buttons.
    assert 'data-filter="asset"' in html and html.count('<button type="button" data-stage=') == 5
    for k in ["rank", "asset", "type", "stage", "score"]:
        assert f'data-sort="{k}"' in html, k
    assert "<h1>Who has started?</h1>" in html and html.count('class="card tile"') == 3
    for label in ["Check my portfolio", "How we score", "Build report", "Submit correction", "Show all 3"]:
        assert f">{label}</" in html, label
    assert "template=score-correction.yml" in html and 'class="scorebar"' in html


def test_news_page_lists_digest_and_feed(tmp_path, monkeypatch):
    import json
    out = _build(tmp_path, monkeypatch)
    html = (out / "news.html").read_text()
    assert "Researcher news" in html and "Design for a Bitcoin Cryptography Upgrade" in html
    assert re.search(r'<a [^>]*class="btn"[^>]*>Read the original</a>', html) and 'href="news.html"' in (out / "explainer.html").read_text()


def test_three_parts_home_nav_and_institutions(tmp_path, monkeypatch):
    import re
    out = _build(tmp_path, monkeypatch)
    home = (out / "index.html").read_text()
    # Landing page: one hero with two buttons, then a Blockchain block and a Traditional finance block.
    assert "Who is ready for quantum computers?" in home and 'class="seg' not in home and "→</a>" not in home
    assert '<a class="btn primary" href="crypto.html">Blockchain</a>' in home
    assert '<a class="btn light" href="institutions.html">Traditional finance</a>' in home
    assert 'aria-label="Blockchain"' in home and 'href="portfolio.html">Check my portfolio</a>' in home
    for href in ["crypto.html", "institutions.html", "method.html", "portfolio.html"]:
        assert f'href="{href}"' in home, href
    assert "<table" not in home and 'location.replace("crypto.html"' in home
    main_nav = re.search(r'<nav aria-label="Main">(.*?)</nav>', home).group(1)
    assert [t for t in re.findall(r">([^<]+)</a>", main_nav)] == ["Blockchain", "Traditional finance", "Security", "News", "Learn"]
    assert 'id="menu-toggle" aria-expanded="false" aria-controls="top-menu"' in home
    assert '<a href="method.html">Method</a>' in home  # footer
    # News: its own tab, the latest curated items on the home page.
    assert 'id="home-news-h">Check the news<' in home and '<a class="btn" href="news.html">All news</a>' in home
    assert len(re.findall(r'class="news-row"', home)) == 4
    news = (out / "news.html").read_text()
    assert '<a href="news.html" aria-current="page">News</a>' in news and '<nav aria-label="Learn">' not in news
    # Blockchain pages: Blockchain tab current, section sub-navigation with the overview first.
    crypto = (out / "crypto.html").read_text()
    assert re.search(r'<a href="crypto.html" aria-current="page">Blockchain</a>', crypto)
    assert '<nav aria-label="Blockchain"><a href="crypto.html" aria-current="page">Overview</a>' in crypto
    assert 'href="bridges.html"' not in re.search(r'<nav aria-label="Blockchain">(.*?)</nav>', crypto).group(1)
    asset = (out / "asset-mini.html").read_text()
    assert '<a href="crypto.html" aria-current="page">Blockchain</a>' in asset and "← Blockchain</a>" in asset
    # Learn: explainer and learning path (rendered from docs/learn.md); news is its own tab.
    learn = (out / "learn.html").read_text()
    assert '<nav aria-label="Learn">' in learn and "Learning path" in learn and "Hash-based signatures" in learn
    assert "news.html" not in re.search(r'<nav aria-label="Learn">(.*?)</nav>', learn).group(1)
    assert "github.com/Cofson/pq-council/blob/main/docs/research.md" in learn  # relative .md links point to GitHub
    # Institutions: in preparation, no results, links the plan and the tracker it cross-checks with.
    inst = (out / "institutions.html").read_text()
    assert "in preparation" in inst and "no results or scores are published yet" in inst
    assert "docs/institutions-plan.md" in inst and "postquantumsecurity.org/trackers/bank-adoption.html" in inst
    assert '<nav aria-label="Banks' not in inst  # one page, no sub-navigation


def test_asset_page_name_for_non_ascii_symbol():
    from pqcouncil.site.build import Asset
    a = Asset(rank=95, symbol="币安人生", name="币安人生 (BinanceLife)", kind="token", coverage="token",
              stage="na", score=None, headline="", plan="", cg_id="bianrensheng")
    assert a.slug == "asset-bianrensheng.html"
    b = Asset(rank=7, symbol="币", name="x", kind="token", coverage="none", stage="na", score=None, headline="", plan="")
    assert b.slug == "asset-rank-7.html"
    c = Asset(rank=1, symbol="BTC", name="Bitcoin", kind="chain", coverage="client", stage="na", score=None, headline="", plan="")
    assert c.slug == "asset-btc.html"


def _lock(published):
    return {"reviewed": "2026-12-23", "probe_date": "2026-12-23", "published": published,
            "attribution": "Bank list, hosts and per-host results: PostQuantumSecurity.org bank adoption tracker",
            "tracker": "https://www.postquantumsecurity.org/trackers/bank-adoption.html",
            "banks": [{"rank": 1, "name": "Example Bank <b>", "country": "X", "region": "Europe", "gsib_bucket": 2,
                       "hosts": {"homepage": "hybrid", "login": "classical"}, "score": 45, "grade": "C",
                       "star": "proposal", "star_url": "https://example.com/plan", "reviewed": "2026-12-23",
                       "live_beyond_tls": False, "breakdown": []},
                      {"rank": 2, "name": "Quiet Bank", "country": "Y", "region": "Asia", "gsib_bucket": None,
                       "hosts": {}, "score": None, "grade": None, "star": None, "star_url": "", "reviewed": "",
                       "live_beyond_tls": False, "breakdown": []}]}


def test_bank_table_hidden_until_published(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch, bank_lock=_lock(False))
    inst = (out / "institutions.html").read_text()
    assert "in preparation" in inst and 'id="banks"' not in inst
    assert "In preparation; no scores yet." in (out / "index.html").read_text()


def test_bank_table_when_published(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch, bank_lock=_lock(True))
    inst = (out / "institutions.html").read_text()
    assert 'id="banks"' in inst and '<p class="eyebrow">Banks</p>' in inst
    assert "Example Bank &lt;b&gt;" in inst and "Example Bank <b>" not in inst
    assert "<h1>Is your bank ready?</h1>" in inst and 'id="find"' in inst and 'data-tab="banks"' in inst
    assert 'class="hostdots"' in inst and "1 of 2" in inst and 'class="scorebar"' in inst and "Show all 2 banks" in inst
    assert '<a target="_blank" rel="noopener noreferrer" href="https://example.com/plan">★ proposal</a>' in inst and "bucket 2" in inst
    assert "not yet reviewed" in inst and "CC BY 4.0" in inst
    home = (out / "index.html").read_text()
    assert "Who has a plan?" in home and "Banks <span class=\"muted\">· 2</span>" in home


def test_insurer_table_only_when_published(tmp_path, monkeypatch):
    ins = {"reviewed": "2026-12-23", "probe_date": "2026-12-23", "published": False,
           "source_url": "https://www.iais.org/register-of-iaigs/",
           "banks": [{"rank": 1, "name": "Example Re", "country": "Bermuda", "region": "reinsurance", "gsib_bucket": None,
                      "hosts": {"homepage": "hybrid"}, "score": 50, "grade": "C", "star": None, "star_url": "",
                      "reviewed": "", "live_beyond_tls": False, "breakdown": []}]}
    (tmp_path / "a").mkdir(); (tmp_path / "b").mkdir()
    out = _build(tmp_path / "a", monkeypatch, bank_lock=_lock(True), insurer_lock=ins)
    assert 'id="insurers"' not in (out / "institutions.html").read_text()
    ins["published"] = True
    out = _build(tmp_path / "b", monkeypatch, bank_lock=_lock(True), insurer_lock=ins)
    inst = (out / "institutions.html").read_text()
    assert 'id="insurers"' in inst and 'id="banks"' in inst and "Banks and insurers are scored here" in inst
    assert "Example Re" in inst and "Bermuda" in inst and "iais.org/register-of-iaigs" in inst


def test_compare_page_counts_networks_once_and_lists_both_sides():
    from pqcouncil.site.build import Asset, HostInfo, compare_rows, render_compare
    btc = Asset(rank=1, symbol="BTC", name="Bitcoin", kind="client", coverage="client", stage="plan", score=53,
                headline="", plan="")
    usdt = Asset(rank=3, symbol="USDT", name="Tether", kind="token", coverage="host", stage="none", score=None,
                 headline="", plan="", host_infos=[HostInfo(key="ethereum", name="Ethereum", stage="plan", score=48, plan="")])
    lock = {"published": True, "banks": [
        {"name": "Example Bank", "country": "US", "score": 50, "star": "proposal", "live_beyond_tls": False},
        {"name": "Silent Bank", "country": "DE", "score": None, "star": None, "live_beyond_tls": False}]}
    ctx = {"bank_lock": lock, "repo_url": "https://github.com/Cofson/pq-council", "pages": set(), "fresh": [],
           "built_h": "", "snapshot_h": "", "scanned_h": "", "commit": ""}
    chains, inst = compare_rows([btc, usdt], ctx)
    assert [c["symbol"] for c in chains] == ["BTC", "USDT"] and chains[1]["via"] == "Ethereum" and chains[1]["score"] == 48
    assert [i["name"] for i in inst] == ["Example Bank"] and inst[0]["stage_label"] == "Plan announced"
    html = render_compare([btc, usdt], ctx)
    # The summary row counts Bitcoin only (Tether shares Ethereum's score); both appear in the picker.
    assert 'Crypto networks (scanned directly)</th><td class="num">1</td>' in html
    assert ">Tether (USDT)</option>" in html and ">Example Bank · Bank</option>" in html
    assert "not the same measure" in html


def test_network_table_and_pages_when_published(tmp_path, monkeypatch):
    ins = {"reviewed": "2026-12-23", "probe_date": "2026-12-23", "published": True, "source_url": "https://example.invalid/iais",
           "banks": [{"rank": 1, "name": "Example Re", "country": "Bermuda", "region": "reinsurance", "gsib_bucket": None,
                      "hosts": {"homepage": "hybrid"}, "score": 50, "grade": "C", "star": None, "star_url": "",
                      "reviewed": "", "live_beyond_tls": False, "breakdown": []}]}
    net = {"reviewed": "2026-12-23", "probe_date": "2026-12-23", "published": True, "source_url": "https://example.invalid/plan",
           "banks": [{"rank": 8, "name": "SWIFT", "country": "Belgium", "region": "messaging", "gsib_bucket": None,
                      "hosts": {"homepage": "hybrid"}, "score": 50, "grade": "C", "star": "proposal",
                      "star_url": "https://www.swift.com/x", "reviewed": "2026-12-23", "live_beyond_tls": False,
                      "breakdown": [["baseline", 100]]}]}
    nreg = {"networks": [{"number": 8, "name": "SWIFT", "operator": "S.W.I.F.T. SC", "jurisdiction": "Belgium",
                          "kind": "messaging", "hosts": {"homepage": "www.swift.com"}}]}
    out = _build(tmp_path, monkeypatch, bank_lock=_lock(True), insurer_lock=ins, network_lock=net, network_registry=nreg)
    inst = (out / "institutions.html").read_text()
    assert 'id="networks"' in inst and "Banks, insurers and payment networks are scored here." in inst
    assert '<button type="button" data-tab="networks" aria-pressed="false">Payment networks <span>1</span></button>' in inst and "network-swift.html" in inst
    page = (out / "network-swift.html").read_text()
    assert "S.W.I.F.T. SC" in page and "★ proposal" in page and "settlement network itself" in page
    assert "payment networks" in (out / "index.html").read_text()


def test_fmi_table_and_pages_when_published(tmp_path, monkeypatch):
    ins = {"reviewed": "2026-12-23", "probe_date": "2026-12-23", "published": True, "source_url": "https://example.invalid/iais",
           "banks": [{"rank": 1, "name": "Example Re", "country": "Bermuda", "region": "reinsurance", "gsib_bucket": None,
                      "hosts": {"homepage": "hybrid"}, "score": 50, "grade": "C", "star": None, "star_url": "",
                      "reviewed": "", "live_beyond_tls": False, "breakdown": []}]}
    net = dict(ins, banks=[dict(ins["banks"][0], name="SWIFT", region="messaging")])
    fmi = {"reviewed": "2026-12-24", "probe_date": "2026-12-24", "published": True, "source_url": "https://example.invalid/plan",
           "banks": [{"rank": 8, "name": "Euroclear", "country": "Belgium", "region": "CSD", "gsib_bucket": None,
                      "hosts": {"homepage": "hybrid", "login": "classical"}, "score": 45, "grade": "C", "star": "discussion",
                      "star_url": "https://example.invalid/qsff", "reviewed": "2026-12-24", "live_beyond_tls": False,
                      "breakdown": [["baseline", 100]]}]}
    freg = {"fmis": [{"number": 8, "name": "Euroclear", "operator": "Euroclear SA/NV", "jurisdiction": "Belgium",
                      "kind": "CSD", "hosts": {"homepage": "www.euroclear.com"}}]}
    out = _build(tmp_path, monkeypatch, bank_lock=_lock(True), insurer_lock=ins, network_lock=net, fmi_lock=fmi, fmi_registry=freg)
    inst = (out / "institutions.html").read_text()
    assert 'id="fmis"' in inst and "payment networks and market infrastructure are scored here." in inst
    assert "fmi-euroclear.html" in inst
    page = (out / "fmi-euroclear.html").read_text()
    assert "Euroclear SA/NV" in page and "★ discussion" in page and "matching engines" in page
    assert "Exchanges and clearing" in (out / "index.html").read_text()
    assert "Market infrastructure" in (out / "compare.html").read_text()


def test_neobank_table_and_pages_when_published(tmp_path, monkeypatch):
    ins = {"reviewed": "2026-12-23", "probe_date": "2026-12-23", "published": True, "source_url": "https://example.invalid/iais",
           "banks": [{"rank": 1, "name": "Example Re", "country": "Bermuda", "region": "reinsurance", "gsib_bucket": None,
                      "hosts": {"homepage": "hybrid"}, "score": 50, "grade": "C", "star": None, "star_url": "",
                      "reviewed": "", "live_beyond_tls": False, "breakdown": []}]}
    net = dict(ins, banks=[dict(ins["banks"][0], name="SWIFT", region="messaging")])
    fmi = dict(ins, banks=[dict(ins["banks"][0], name="Euroclear", region="CSD")])
    neo = {"reviewed": "2026-12-24", "probe_date": "2026-12-24", "published": True, "source_url": "https://example.invalid/rule",
           "banks": [{"rank": 14, "name": "Monzo", "country": "United Kingdom", "region": "digital bank", "gsib_bucket": None,
                      "hosts": {"homepage": "hybrid", "login": "hybrid"}, "score": 50, "grade": "C", "star": None,
                      "star_url": "", "reviewed": "2026-12-24", "live_beyond_tls": False, "breakdown": [["baseline", 100]]}]}
    nreg = {"neobanks": [{"number": 14, "name": "Monzo", "jurisdiction": "United Kingdom", "kind": "digital bank",
                          "customers": {"reported": "15.2 million customers", "as_of": "31 March 2026",
                                        "source": "https://example.invalid/monzo", "what": "Monzo FY2026 annual report"},
                          "hosts": {"homepage": "monzo.com", "login": "web.monzo.com"}}]}
    out = _build(tmp_path, monkeypatch, bank_lock=_lock(True), insurer_lock=ins, network_lock=net, fmi_lock=fmi,
                 neobank_lock=neo, neobank_registry=nreg)
    inst = (out / "institutions.html").read_text()
    assert 'id="neobanks"' in inst and "market infrastructure and neobanks are scored here." in inst
    assert "neobank-monzo.html" in inst
    page = (out / "neobank-monzo.html").read_text()
    assert "15.2 million customers (31 March 2026)" in page and "the mobile app" in page and "Monzo FY2026 annual report" in page
    assert "neobanks" in (out / "index.html").read_text()
    assert "Neobanks" in (out / "compare.html").read_text()


def test_external_links_open_in_new_tab_and_explanation_comes_first(tmp_path, monkeypatch):
    import re
    from pqcouncil.site.build import external_links_new_tab
    html = '<a href="crypto.html">x</a> <a class="c" href="https://e.org/a">y</a> <a target="_self" href="https://e.org/b">z</a>'
    out = external_links_new_tab(html)
    assert '<a href="crypto.html">' in out
    assert '<a target="_blank" rel="noopener noreferrer" class="c" href="https://e.org/a">' in out
    assert out.count('target=') == 2  # an existing target is left alone
    site = _build(tmp_path, monkeypatch, bank_lock=_lock(True))
    for f in site.glob("*.html"):
        for tag in re.findall(r'<a [^>]*href="https?://[^"]*"[^>]*>', f.read_text()):
            assert 'target="_blank"' in tag and "noopener" in tag, (f.name, tag)
        for tag in re.findall(r'<a [^>]*href="(?!https?://)[^"]*"[^>]*>', f.read_text()):
            assert 'target="_blank"' not in tag, (f.name, tag)
    inst = (site / "institutions.html").read_text()
    assert inst.index('id="find"') < inst.index('id="banks"') < inst.index('id="how"')  # find, then the tables, then the method


def test_every_published_bank_has_its_own_page(tmp_path, monkeypatch):
    lock = _lock(True)
    lock["banks"][0]["breakdown"] = [["baseline", 100], ["classical certificates on public hosts", -60],
                                     ["hybrid post-quantum key exchange on some observed hosts", 5]]
    reg = {"banks": [{"rank": 1, "name": "Example Bank <b>", "hosts": {"homepage": "www.example.com", "login": "login.example.com"}},
                     {"rank": 2, "name": "Quiet Bank", "hosts": {"homepage": "quiet.example"}}]}
    probe = [{"host": "www.example.com", "probed_at": "2026-12-23T03:00:00Z", "hybrid": True, "tls_version": "TLS 1.3",
              "cert_public_key": "ECDSA-P256", "cert_issuer": "Example CA", "cert_not_after": "2027-03-01"},
             {"host": "login.example.com", "probed_at": "2026-12-23T03:00:01Z", "hybrid": False, "tls_version": "TLS 1.2",
              "cert_public_key": "RSA-2048", "cert_issuer": "Other CA", "cert_not_after": "2027-04-01"},
             {"host": "quiet.example", "probed_at": "2026-12-23T03:00:02Z", "error": "timeout"}]
    out = _build(tmp_path, monkeypatch, bank_lock=lock, bank_registry=reg, bank_probe=probe)
    inst = (out / "institutions.html").read_text()
    assert 'href="bank-example-bank-b.html"' in inst and 'href="bank-quiet-bank.html"' in inst
    page = (out / "bank-example-bank-b.html").read_text()
    assert "Example Bank &lt;b&gt;" in page and "<b>" not in page.split("<main")[-1].split("</h1>")[0][-30:]
    assert "www.example.com" in page and "hybrid X25519MLKEM768" in page and "RSA-2048" in page and "Other CA" in page
    assert "G-SIB bucket 2" in page and "+5" in page and "−60" not in page.split("How the score adds up")[1].split("<p")[0]
    assert 'aria-current="page">Institutions' in page or '<a href="institutions.html" aria-current="page"' in page
    quiet = (out / "bank-quiet-bank.html").read_text()
    assert "no answer (timeout)" in quiet and "Not yet reviewed" in quiet


def test_bank_page_shows_tls_details_when_the_probe_recorded_them(tmp_path, monkeypatch):
    reg = {"banks": [{"rank": 1, "name": "Example Bank <b>", "hosts": {"homepage": "www.example.com", "login": "login.example.com"}}]}
    probe = [{"host": "www.example.com", "probed_at": "2026-12-23T03:00:00Z", "hybrid": True, "tls_version": "TLS 1.3",
              "cert_signature_algorithm": "ECDSA-SHA256", "cert_public_key": "ECDSA-P256", "cert_issuer": "Example CA",
              "cert_not_after": "2027-03-01", "cert_not_before": "2026-12-01", "cert_validity_days": 90,
              "legacy_tls": True, "legacy_tls_version": "TLS 1.0", "hsts_checked": True,
              "hsts": "max-age=63072000; includeSubDomains; preload", "hsts_max_age": 63072000},
             {"host": "login.example.com", "probed_at": "2026-12-23T03:00:01Z", "hybrid": False, "tls_version": "TLS 1.2",
              "cert_public_key": "RSA-2048", "cert_issuer": "Other CA", "cert_not_after": "2027-04-01"}]
    out = _build(tmp_path, monkeypatch, bank_lock=_lock(True), bank_registry=reg, bank_probe=probe)
    page = (out / "bank-example-bank-b.html").read_text()
    detail = page.split("TLS set-up details")[1].split("</table>")[0]
    assert "ECDSA-SHA256" in detail and ">90<" in detail and "accepts TLS 1.0" in detail and "730 days + preload" in detail
    assert "not recorded yet; the next monthly probe adds it" in detail
    assert "do not change the score" in page


def test_no_bank_pages_until_published(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch, bank_lock=_lock(False))
    assert not list(out.glob("bank-*.html"))


def test_real_lock_gives_one_page_per_bank_with_evidence(tmp_path):
    from pqcouncil.site.build import institution_pages
    root = Path(__file__).resolve().parents[1]
    ctx = {"bank_lock": json.loads((root / "data" / "bank-score-lock.json").read_text()),
           "banks": yaml.safe_load((root / "registry" / "largest-banks-2026.yaml").read_text()),
           "bank_probe": json.loads((root / "data" / "banks-probe.json").read_text()), "pages": set(),
           "snapshot_h": "", "built_h": "", "commit": "", "repo_url": "", "scanned_h": ""}
    pages = institution_pages(ctx, "banks")
    assert len(pages) == len(ctx["bank_lock"]["banks"]) == 101
    jpm = next(v for k, v in pages.items() if "jpmorgan" in k)
    assert "★ proposal" in jpm and "jpmorganchase.com" in jpm and "TLS 1.3" in jpm
    ss = pages["bank-state-street-corporation.html"]
    assert "outside the 100 largest by assets" in ss and "G-SIB bucket 1" in ss and "★ discussion" in ss


def test_insurer_page_explains_a_missing_login():
    from pqcouncil.site.build import render_institution_page
    row = {"rank": 7, "name": "Example Re", "country": "Bermuda", "region": "reinsurance", "hosts": {"homepage": "classical"},
           "score": 40, "grade": "C", "star": None, "breakdown": [["baseline", 100]]}
    entry = {"hosts": {"homepage": "www.example.re"},
             "login_search": {"date": "2026-12-23", "pages": ["https://www.example.re"], "result": "Reinsurer; no client portal."}}
    ctx = {"pages": set(), "snapshot_h": "", "built_h": "", "commit": "", "repo_url": "", "scanned_h": ""}
    html = render_institution_page(row, entry, {}, None, {}, ctx, "insurers")
    assert "scored on its homepage alone" in html and "Reinsurer; no client portal." in html and "number 7 on the list" in html


def test_logo_and_favicon(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch)
    home = (out / "index.html").read_text()
    assert '<link rel="icon" href="favicon.svg" type="image/svg+xml">' in home
    assert 'class="logo"' in home.split('class="brand"')[1][:400]
    assert (out / "favicon.svg").read_text().startswith("<svg") and "PQ Council" in (out / "logo.svg").read_text()


def test_home_news_mixes_curated_and_feed_items_newest_first():
    from pqcouncil.site.build import home_news
    ctx = {"news_rules": {"curated": [{"date": "2026-12-20", "title": "A", "url": "u1", "who": "X", "topic": "bitcoin"},
                                      {"date": "2026-12-01", "title": "Old", "url": "u0", "who": "X"}]},
           "news": {"items": [{"date": "2026-12-22", "title": "B", "url": "u2", "feed": "Feed", "topic": "ethereum"},
                              {"date": "2026-12-20", "title": "A again", "url": "u1", "feed": "Feed"},
                              {"date": "", "title": "undated", "url": "u3", "feed": "Feed"}]}}
    got = home_news(ctx, 3)
    assert [i["title"] for i in got] == ["B", "A", "Old"]
    assert got[0]["curated"] is False and got[1]["curated"] is True


def test_correction_link_is_prefilled_and_form_exists():
    from pathlib import Path
    from urllib.parse import parse_qs, urlparse

    import yaml

    from pqcouncil.site.build import correction_url
    url = correction_url("AXA", "insurer-axa.html", "https://github.com/Cofson/pq-council")
    q = parse_qs(urlparse(url).query)
    assert url.startswith("https://github.com/Cofson/pq-council/issues/new?")
    assert q["template"] == ["institution-correction.yml"] and q["institution"] == ["AXA"]
    assert q["page"] == ["insurer-axa.html"] and q["title"] == ["[institution] AXA"]
    form = yaml.safe_load((Path(__file__).resolve().parents[1] / ".github/ISSUE_TEMPLATE/institution-correction.yml").read_text())
    ids = {b.get("id") for b in form["body"]}
    assert {"institution", "page", "kind", "wrong", "source"} <= ids


def test_every_page_attributes_coingecko_and_links_terms_and_privacy(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch)
    for f in out.glob("*.html"):
        html = f.read_text()
        assert 'powered by CoinGecko</a>' in html and "Not affiliated with" in html, f.name
        assert 'href="method.html#sources"' in html and 'href="method.html#privacy"' in html, f.name
    method = (out / "method.html").read_text()
    assert 'id="sources"' in method and 'id="privacy"' in method
    assert "Powered by Etherscan.io APIs" in method and "creativecommons.org/licenses/by/4.0/" in method
    assert "sets no cookies" in method


def test_custodian_table_and_pages_when_published(tmp_path, monkeypatch):
    ins = {"reviewed": "2026-12-23", "probe_date": "2026-12-23", "published": True, "source_url": "https://example.invalid/iais",
           "banks": [{"rank": 1, "name": "Example Re", "country": "Bermuda", "region": "reinsurance", "gsib_bucket": None,
                      "hosts": {"homepage": "hybrid"}, "score": 50, "grade": "C", "star": None, "star_url": "",
                      "reviewed": "", "live_beyond_tls": False, "breakdown": []}]}
    net = dict(ins, banks=[dict(ins["banks"][0], name="SWIFT", region="messaging")])
    fmi = dict(ins, banks=[dict(ins["banks"][0], name="Euroclear", region="CSD")])
    neo = dict(ins, banks=[dict(ins["banks"][0], name="Monzo", region="digital bank")])
    cus = {"reviewed": "2026-12-24", "probe_date": "2026-12-24", "published": True, "source_url": "https://example.invalid/rule",
           "banks": [{"rank": 1, "name": "Mini Issuer", "country": "", "region": "stablecoin issuer", "gsib_bucket": None,
                      "hosts": {"homepage": "hybrid"}, "score": 50, "grade": "C", "star": "scheduled",
                      "star_url": "https://example.invalid/plan", "reviewed": "2026-12-24", "live_beyond_tls": False,
                      "breakdown": [["baseline", 100]]}]}
    creg = {"custodians": [{"number": 1, "name": "Mini Issuer", "kind": "stablecoin issuer", "operator": "Mini Issuer Ltd",
                            "tokens": ["TOK"], "hosts": {"homepage": "mini.example"}}]}
    out = _build(tmp_path, monkeypatch, bank_lock=_lock(True), insurer_lock=ins, network_lock=net, fmi_lock=fmi,
                 neobank_lock=neo, custodian_lock=cus, custodian_registry=creg)
    inst = (out / "institutions.html").read_text()
    assert 'id="custodians"' in inst and "custodian-mini-issuer.html" in inst and ">TOK<" in inst
    page = (out / "custodian-mini-issuer.html").read_text()
    assert "Mini Issuer Ltd" in page and 'href="asset-tok.html"' in page and "mint, freeze or move the tokens" in page
    assert 'href="custodian-mini-issuer.html"' in (out / "asset-tok.html").read_text()
    assert "token issuers" in (out / "index.html").read_text()
    assert "Custodians and issuers" in (out / "compare.html").read_text()


def test_review_page_states_independence_from_scores(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch)
    html = (out / "review.html").read_text()
    assert "Independence from the scores" in html
    assert "never changes a project&#x27;s score" in html or "never changes a project's score" in html


def test_review_sample_page_is_built_labelled_and_linked(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch)
    sample = (out / "review-sample-solana.html").read_text()
    assert "unsolicited sample" in sample and "never changes a score" in sample
    assert 'href="review-sample-solana.html"' in (out / "review.html").read_text()


def test_bridges_page_is_built_linked_and_labels_analyst_figures(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch)
    html = (out / "bridges.html").read_text()
    assert "13 of 19" in html and "per L2BEAT, not confirmed by the project" in html
    assert "not stated in the cited sources" in html and "Classical" in html
    assert 'href="bridges.html"' in (out / "crypto.html").read_text()
    assert "Wormhole bridge exploit on Solana" in html
    # New layout: heading, tiles, one card per bridge with signer dots, details collapsed below.
    assert "<h1>Who can mint the tokens?</h1>" in html and html.count('class="card tile"') == 3
    assert html.count('class="card stack bridge-card"') == html.count('<details class="card how" id=') >= 4
    assert '<span class="dots" role="img" aria-label="13 of 19 signatures needed">' in html and 'href="#wormhole">Details</a>' in html


def test_wallets_page_keeps_device_signing_and_algorithms_apart(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch, extra_coins=[{"rank": 4, "symbol": "ZEC", "name": "Zcash", "kind": "closed"}])
    html = (out / "wallets.html").read_text()
    assert "<h1>Can your wallet sign post-quantum?</h1>" in html and html.count('class="card tile"') == 3
    assert html.count('class="card stack bridge-card"') == html.count('<details class="card how" id=')
    assert "Protects the device itself" in html and "Signs blockchain transactions with post-quantum keys" in html
    assert "Trezor Safe 7" in html and "Entrust nShield HSM" in html and "does not make any chain post-quantum" in html
    bridges = (out / "bridges.html").read_text()
    assert '<nav aria-label="Security">' in bridges and 'href="wallets.html"' in bridges  # Security sub-navigation
    zec = next(f for f in out.glob("asset-*.html") if "Zcash" in f.read_text()).read_text()
    assert 'href="wallets.html"' in zec


def test_libraries_page_is_built_and_linked(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch)
    html = (out / "libraries.html").read_text()
    assert "<h1>Is the new code safe?</h1>" in html and html.count('class="card stack bridge-card"') == html.count('<details class="card how" id=')
    assert "solana-winternitz" in html and "no fixed release recorded" in html and "RUSTSEC-2026-0077" in html
    assert 'href="libraries.html"' in (out / "bridges.html").read_text()  # Security sub-navigation


def test_asset_page_lists_its_past_incidents_with_sources(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch, extra_coins=[{"rank": 4, "symbol": "ZEC", "name": "Zcash", "kind": "closed"}])
    pages = {f: f.read_text() for f in out.glob("asset-*.html")}
    zec = next(h for h in pages.values() if "Zcash" in h)
    assert "Past incidents" in zec and "Counterfeiting vulnerability" in zec
    assert "no funds taken" in zec and "report quoting the project" in zec
    assert not any("Past incidents" in h for h in pages.values() if "Zcash" not in h)


def test_closed_chain_with_documentation_gets_a_scored_page(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch, extra_coins=[{"rank": 4, "symbol": "HYPE", "name": "Hyperliquid", "kind": "closed"}])
    html = next(f for f in out.glob("asset-*.html") if "Hyperliquid" in f.read_text()).read_text()
    assert "Readiness 48 / 100" in html and "Nothing here is verified in code" in html


def test_home_landing_counts_bridges_and_institutions():
    from pqcouncil.site.build import _home_bridges, _home_finance

    ctx = {"bridges": {"bridges": [{"id": "wormhole", "name": "Wormhole"}, {"id": "cctp", "name": "Circle CCTP"},
                                   {"id": "ccip", "name": "Chainlink CCIP"}]},
           "key_holders": [{"chain": "ethereum", "block": "0x1", "bridges": {
               "ccip": {"source_chains": 70, "threshold_range": [9, 9], "signers_range": [14, 16]},
               "wormhole": {"guardians": 19, "signature_threshold": 13},
               "cctp": {"signature_threshold": 2, "enabled_attesters": 2}}}]}
    got = _home_bridges(ctx)
    assert [(b["name"], b["need"], b["total"], b["label"]) for b in got] == [
        ("Wormhole", 13, 19, "13 of 19"), ("Circle CCTP", 2, 2, "2 of 2"), ("Chainlink CCIP", 9, 16, "9 of 14–16")]
    # A reading with empty fields is left out, not drawn as zero dots.
    ctx["key_holders"][0]["bridges"]["ccip"] = {"source_chains": None, "threshold_range": None, "signers_range": None}
    assert [b["id"] for b in _home_bridges(ctx)] == ["wormhole", "cctp"]

    def inst(star, hosts):
        return {"star": star, "hosts": hosts}
    fin = _home_finance({"bank_lock": {"published": True, "banks": [
        inst("proposal", {"homepage": "classical"}), inst(None, {"homepage": "hybrid"}), inst(None, {"homepage": "classical"})]},
        "insurer_lock": {"published": False, "banks": [inst(None, {"homepage": "hybrid"})]}})
    assert (fin["total"], fin["plan"], fin["hybrid"], fin["neither"], fin["pq"]) == (3, 1, 1, 1, 1)
    assert [r["label"] for r in fin["rows"]] == ["Banks"]
    assert _home_finance({}) is None
    # Without a bridges entry in the context, names come from rules/bridges.yaml.
    del ctx["bridges"]
    assert [b["name"] for b in _home_bridges(ctx)] == ["Wormhole", "Circle CCTP"]


def test_agent_layer_has_the_same_facts_as_the_pages(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch)
    llms = (out / "llms.txt").read_text()
    assert llms.startswith("# PQ Council\n\n> ") and "## How to use this site as an agent" in llms and "## Limits" in llms
    index = json.loads((out / "api" / "index.json").read_text())
    for name in ["assets", "institutions", "bridges", "wallets", "libraries", "news", "index"]:
        assert index["endpoints"][name].endswith(f"api/{name}.json") and (out / "api" / f"{name}.json").exists()
    assets = json.loads((out / "api" / "assets.json").read_text())["assets"]
    page = json.loads((out / "data.json").read_text())["assets"]
    # Same facts as the pages: every asset's stage and score match data.json and the HTML.
    assert [(a["symbol"], a["stage"], a["score"]) for a in assets] == [(a["symbol"], a["stage"], a["score"]) for a in page]
    mini = next(a for a in assets if a["page"].endswith("asset-mini.html"))
    md = (out / "asset-mini.md").read_text()
    assert md.startswith(f"# {mini['name']} ({mini['symbol']})") and "Cite as: PQ Council (pqcouncil.com)" in md
    assert f"| {mini['rank']} | {mini['name']} |" in (out / "crypto.md").read_text()
    html = (out / "asset-mini.html").read_text()
    assert '<link rel="alternate" type="text/markdown" href="asset-mini.md"' in html
    assert '<a href="llms.txt">llms.txt</a>' in html
    assert "Sitemap: https://pqcouncil.com/sitemap.xml" in (out / "robots.txt").read_text()
    assert "<loc>https://pqcouncil.com/crypto.md</loc>" in (out / "sitemap.xml").read_text()
    assert (out / "llms-full.txt").read_text().count("# ") > 5
    # P1: the evidence level is the same in data.json, the API, the markdown twin and the page.
    page_ev = {a["symbol"]: a["evidence"] for a in page}
    assert {a["symbol"]: a["evidence"] for a in assets} == page_ev
    # P4: the site-wide RSS feed exists, parses and is announced in <head>; records carry score_history.
    import xml.dom.minidom
    xml.dom.minidom.parse(str(out / "feed.xml"))
    assert 'type="application/rss+xml" href="feed.xml"' in html
    assert all("score_history" in a for a in assets)
    # P2/P6: the tracker audit page and its twin exist, and chain pages carry the full-stack view.
    assert (out / "trackers.html").exists() and (out / "trackers.md").exists() and (out / "api" / "comparison.json").exists()
    assert "The full stack" in html
    assert page_ev[mini["symbol"]], "the fixture chain should carry an evidence level"
    lvl = page_ev[mini["symbol"]]["level_label"]
    assert f"- Level: {lvl}" in md and "How strong is the proof?" in html and f"<strong>{lvl}</strong>" in html
    catalog = json.loads((out / ".well-known" / "ai-catalog.json").read_text())
    entry = catalog["entries"][0]
    assert entry["type"] == "application/mcp-server-card+json" and entry["url"].endswith(".well-known/mcp/server-card.json")
    card = json.loads((out / ".well-known" / "mcp" / "server-card.json").read_text())
    repo_card = json.loads((Path(__file__).parents[1] / "server.json").read_text())
    assert card["remotes"] == repo_card["remotes"] and card["version"] == repo_card["version"]
    assert card["name"].startswith("com.pqcouncil/") and card["_meta"]["com.pulsemcp/remotes"][0]["cost"] == "free"


def test_site_has_canonical_and_share_tags(tmp_path, monkeypatch):
    out = _build(tmp_path, monkeypatch)
    chain = (out / "asset-mini.html").read_text()
    assert "<title>MiniChain post-quantum readiness · PQ Council</title>" in chain
    assert '<link rel="canonical" href="https://pqcouncil.com/asset-mini.html">' in chain
    assert '<meta property="og:url" content="https://pqcouncil.com/asset-mini.html">' in chain
    assert 'name="description" content="Minichain keys are exposed.' in chain  # page-specific description
    home = (out / "index.html").read_text()
    assert '<link rel="canonical" href="https://pqcouncil.com/">' in home
    assert home.count('name="description"') == 1


def test_pages_upload_keeps_well_known():
    # upload-pages-artifact v4+ excludes dot folders unless told otherwise; /.well-known must reach the site.
    root = Path(__file__).parents[1] / ".github" / "workflows"
    for wf in ["publish.yml", "batch.yml"]:
        text = (root / wf).read_text()
        assert "upload-pages-artifact" in text and "include-hidden-files: true" in text, wf


# P5 badges and governance pages, P7 funding, P8 API schemas (docs/plan-2027.md)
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


def test_site_builds_with_an_unclassified_asset(tmp_path, monkeypatch):
    """The daily refresh publishes new assets before anyone classifies them, so the site must build with them."""
    out = _build(tmp_path, monkeypatch, extra_coins=[
        {"rank": 4, "symbol": "NEWX", "id": "new-x", "name": "New X", "kind": "unknown", "verify": True}])
    page = (out / "asset-newx.html").read_text()
    assert "Not yet classified" in page
    assert any(a["symbol"] == "NEWX" for a in json.loads((out / "data.json").read_text())["assets"])
