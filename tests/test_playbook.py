from pathlib import Path

import pytest

from pqcouncil.catalog import load_profiles
from pqcouncil.playbook import advice, chain_problems, load_playbook, render_markdown

PB = load_playbook()
PROFILES = {p.id: p for p in load_profiles()}


def test_every_entry_has_primary_sources_and_known_tags():
    for e in PB.entries:
        assert e.sources and all(s["url"].startswith("https://") for s in e.sources), e.id
        assert all(s["kind"] in {"spec", "paper", "code", "announcement", "report"} for s in e.sources), e.id
        assert set(e.applies_to) <= set(PB.problems), e.id
        assert set(e.own) <= set(PROFILES), e.id


def test_bad_tag_is_rejected(tmp_path):
    bad = tmp_path / "pb.yaml"
    bad.write_text(
        "problems: {a: A}\nentries:\n  - {id: x, project: P, title: T, status: mainnet, applies_to: [b],"
        " approach: x, lesson: y, sources: [{kind: spec, title: t, url: 'https://x'}]}\n")
    with pytest.raises(ValueError, match="unknown problem tags"):
        load_playbook(bad)


def _finding(prim, comp, layer="consensus"):
    return {"primitive": prim, "component": comp, "layer": layer, "status": "shor-broken",
            "hits": [{"line": 1, "text": "x", "comment": False}]}


def test_problems_follow_ledger_model_and_component():
    btc = PROFILES["bitcoin-core"]
    report = {"findings": [_finding("secp256k1-schnorr", "script-signature-verification"),
                           _finding("bls-signatures", "x", layer="wallet"),  # wallet-only BLS is not consensus
                           _finding("ed25519", "y", layer="test")]}
    assert set(chain_problems(btc, report)) == {"utxo-signatures"}
    near = PROFILES["nearcore"]
    report = {"findings": [_finding("ed25519", "transaction-signatures"), _finding("ed25519", "consensus-votes"),
                           _finding("vrf-ecc", "consensus-votes")]}
    assert set(chain_problems(near, report)) == {"account-signatures", "validator-signatures", "leader-election"}


def test_advice_skips_the_chains_own_work():
    groups = dict(advice(PB, {"account-signatures"}, {"nearcore"}))
    ids = [e.id for e in groups["account-signatures"]]
    assert "near-ml-dsa-access-keys" not in ids and ids


def test_generated_document_is_current():
    doc = Path(__file__).parents[1] / "docs" / "playbook.md"
    assert doc.read_text(encoding="utf-8") == render_markdown(PB), "run `pqcouncil playbook`"
