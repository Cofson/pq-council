from pathlib import Path

import pytest

from pqcouncil.catalog import load_primitives
from pqcouncil.exposure import load_exposure, render_markdown_section
from pqcouncil.site.build import render_exposure


def test_builtin_exposure_is_sourced():
    data = load_exposure()
    assert {"bitcoin", "ethereum", "solana"} <= set(data)
    for chain in data.values():
        assert chain.summary
        for e in chain.estimates:
            assert e.source_url.startswith("https://") and e.figure and e.scope and e.data


def test_exposure_rejects_unsourced_figures(tmp_path: Path):
    p = tmp_path / "x.yaml"
    p.write_text("chains:\n  - chain: foo\n    summary: s\n    estimates:\n"
                 "      - {figure: '1', scope: s, data: d, source: {kind: blog, title: t, url: 'https://x'}}\n")
    with pytest.raises(ValueError):
        load_exposure(p)
    p.write_text("chains:\n  - chain: foo\n    summary: s\n    estimates:\n"
                 "      - {figure: '1', scope: s, data: d, source: {kind: paper, title: t, url: 'http://x'}}\n")
    with pytest.raises(ValueError):
        load_exposure(p)


def test_exposure_renders_in_reports_and_pages():
    eth = load_exposure()["ethereum"]
    md = render_markdown_section(eth)
    assert "## Value behind already-revealed keys" in md and "arxiv.org/abs/2611.25663" in md
    assert render_markdown_section(None) == ""
    html = render_exposure(["ethereum", "ethereum", "nochain"], {"exposure": load_exposure()})
    assert html.count("<table>") == 1 and "54.6%" in html
    assert render_exposure(["nochain"], {"exposure": load_exposure()}) == ""


def test_jca_style_curve_names_are_found():
    nist = next(p for p in load_primitives() if p.id == "nist-ecc")
    hit = lambda s: any(rx.search(s) for rx in nist.patterns)  # noqa: E731
    for code in ["case object EcP256 extends SigningKeySpec", "EcDsaSha384", "EciesHkdfHmacSha256Aes128Gcm"]:
        assert hit(code), code
    assert not hit("val ecPoint = 3")


def test_scala_files_are_scanned(tmp_path: Path):
    from pqcouncil.agents.inventory import run_inventory

    src = tmp_path / "src" / "Signing.scala"
    src.parent.mkdir()
    src.write_text("object Signing {\n  val spec = SigningKeySpec.MlDsa65\n  // Ed25519 legacy\n"
                   "  def sign() = Ed25519Signer()\n}\n")
    inv = run_inventory(tmp_path)
    prims = {f.primitive for f in inv.findings}
    assert {"ml-dsa", "ed25519"} <= prims


def test_profile_exclude_and_selector_database_are_skipped(tmp_path: Path):
    from dataclasses import replace

    from pqcouncil.agents.inventory import run_inventory
    from pqcouncil.catalog import load_profiles

    (tmp_path / "signer" / "fourbyte").mkdir(parents=True)
    (tmp_path / "signer" / "fourbyte" / "4byte.go").write_text('var x = map[string]string{"8991dede": "Falcon()"}\n')
    (tmp_path / "vendored").mkdir()
    (tmp_path / "vendored" / "Sig.scala").write_text("val k = Ed25519Signer()\n")
    (tmp_path / "Own.scala").write_text('val s = Signature.getInstance("SHA256withECDSA")\n')
    canton = {p.id: p for p in load_profiles()}["canton"]
    inv = run_inventory(tmp_path, profile=replace(canton, exclude=("vendored/*",)))
    paths = {f.path for f in inv.findings}
    assert paths == {"Own.scala"}
    assert {f.primitive for f in inv.findings} == {"nist-ecc"}


def test_explorer_source_is_hash_checked(tmp_path: Path):
    import shutil

    from pqcouncil.batch import _explorer_scan

    src = Path(__file__).resolve().parent.parent / "explorer-sources/ethereum/0xdac17f958d2ee523a2206206994597c13d831ec7"
    scan = _explorer_scan(src, None)
    assert scan is not None and scan.explorer.startswith("ethereum 0xdAC17F")
    assert {h.feature for h in scan.hits} >= {"owner", "freeze-blacklist", "wipe-reissue", "upgradeable", "pausable"}
    assert not scan.has("permit") and not scan.has("ecrecover")
    bad = tmp_path / "copy"
    shutil.copytree(src, bad)
    with open(bad / "TetherToken.sol", "a") as f:
        f.write("// tampered\n")
    assert _explorer_scan(bad, None) is None


def test_usd1_explorer_source_finds_signature_paths_and_frozen_fund_powers():
    from pqcouncil.batch import _explorer_scan

    src = Path(__file__).resolve().parent.parent / "explorer-sources/ethereum/0x694aa534bdef8ed63244eb902e7914e527891f08"
    scan = _explorer_scan(src, ["contracts/**"])
    assert scan is not None
    found = {h.feature for h in scan.hits}
    assert {"owner", "permit", "eip3009", "ecrecover", "freeze-blacklist", "wipe-reissue", "upgradeable"} <= found
    assert "erc1271" not in found
