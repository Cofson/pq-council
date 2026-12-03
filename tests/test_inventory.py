from pathlib import Path

from click.testing import CliRunner

from pqcouncil.agents.classifier import classify
from pqcouncil.agents.inventory import run_inventory
from pqcouncil.catalog import load_primitives, load_profile_file, load_profiles
from pqcouncil.cli import main
from pqcouncil.report.markdown import render

FIX = Path(__file__).parent / "fixtures"
ROOT = FIX / "minichain"
PROFILE = load_profile_file(FIX / "minichain-profile.yaml")


def by(inv, path, prim):
    return [f for f in inv.findings if f.path == path and f.primitive == prim]


def test_catalogue_loads_and_patterns_compile():
    prims = load_primitives()
    ids = {p.id for p in prims}
    assert {"secp256k1-ecdsa", "secp256k1-schnorr", "ml-kem", "sha256"} <= ids
    assert len(ids) == len(prims), "primitive ids must be unique"


def test_builtin_profiles_load():
    assert any(p.id == "bitcoin-core" for p in load_profiles())


def test_consensus_signatures_found_with_component():
    inv = run_inventory(ROOT, profile=PROFILE)
    ecdsa = by(inv, "src/script/interpreter.cpp", "secp256k1-ecdsa")
    assert ecdsa and ecdsa[0].status == "shor-broken"
    assert ecdsa[0].layer == "consensus" and ecdsa[0].component == "sigs"
    # the comment mention is recorded but flagged
    assert any(h.comment for h in ecdsa[0].hits)
    assert by(inv, "src/script/interpreter.cpp", "secp256k1-schnorr")


def test_test_files_stay_tests_and_safe_crypto_is_classified():
    inv = run_inventory(ROOT, profile=PROFILE)
    assert all(f.layer == "test" for f in inv.findings if f.path.startswith("src/test/"))
    assert by(inv, "src/wallet/crypter.cpp", "aes")[0].status == "quantum-safe"
    assert by(inv, "src/crypto/hash.cpp", "siphash")[0].status == "non-security"
    assert by(inv, "src/bip324.cpp", "secp256k1-ecdh")[0].layer == "p2p-transport"


def test_comment_only_hit_is_low_confidence_and_pq_is_detected():
    inv = run_inventory(ROOT, profile=PROFILE)
    ed = by(inv, "node.py", "ed25519")
    assert ed and ed[0].confidence == "low"
    assert by(inv, "node.py", "ml-kem")[0].status == "pq"


def test_profile_autodetect_does_not_misfire():
    inv = run_inventory(ROOT)  # no built-in profile matches the fixture
    assert inv.profile is None


def test_report_contains_sections_and_user_actions():
    prims = load_primitives()
    inv = run_inventory(ROOT, profile=PROFILE, primitives=prims)
    md = render(inv, prims, PROFILE)
    for heading in ("## Summary", "## Exposure by protocol component", "## What users can do now", "## Call sites to migrate"):
        assert heading in md
    assert "Avoid address reuse." in md
    assert "src/test/key_tests.cpp" not in md.split("## Call sites to migrate")[1]


def test_classifier_annotates_with_fake_model():
    inv = run_inventory(ROOT, profile=PROFILE)

    def fake(system, user):
        n = user.count("### Finding")
        return "[" + ",".join('{"purpose": "spending-authority", "note": "forged spends"}' for _ in range(n)) + "]"

    n = classify(inv, fake)
    assert n > 0
    annotated = [f for f in inv.findings if f.purpose]
    assert all(f.layer != "test" for f in annotated)
    assert all(f.purpose == "spending-authority" for f in annotated)


def test_classifier_survives_bad_reply():
    inv = run_inventory(ROOT, profile=PROFILE)
    assert classify(inv, lambda s, u: "not json") == 0
    assert any(f.classifier_note and "classifier error" in f.classifier_note for f in inv.findings)


def test_cli_fail_on_shor(tmp_path):
    runner = CliRunner()
    md = tmp_path / "r.md"
    res = runner.invoke(main, ["inventory", str(ROOT), "--profile", str(FIX / "minichain-profile.yaml"),
                               "--markdown", str(md), "--fail-on-shor"])
    assert res.exit_code == 1
    assert md.read_text().startswith("# Post-quantum crypto inventory: MiniChain")
