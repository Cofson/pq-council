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


def test_go_ethereum_patterns():
    prims = {p.id: p for p in load_primitives()}
    cases = {
        "secp256k1-ecdsa": "from, err := types.Sender(signer, tx)",
        "ecies-secp256k1": "key, err := ecies.ImportECDSA(prv)",
        "node-identity-secp256k1": "enode.SignV4(&r, key)",
        "bls-signatures": "return bls.FastAggregateVerify(keys, root[:], &sig)",
        "bn254": "common.BytesToAddress([]byte{0x8}): &bn256PairingIstanbul{},",
        "kzg": "proof, err := kzg4844.ComputeBlobProof(&blob, commit)",
        "nist-ecc": "common.BytesToAddress([]byte{0x1, 0x00}): &p256Verify{},",
        "password-kdf": "derivedKey, err := scrypt.Key(auth, salt, n, r, p, dkLen)",
    }
    for pid, line in cases.items():
        assert prims[pid].match(line), pid
    # crypto/ecdsa is used for secp256k1 keys in Go clients; must not be tagged as a NIST curve
    assert not prims["nist-ecc"].match('import "crypto/ecdsa"')
    assert any(p.id == "go-ethereum" for p in load_profiles())


# ---------------------------------------------------------------- M1: inheritance, scoring, batch
import pytest  # noqa: E402

from pqcouncil import batch as batch_mod  # noqa: E402
from pqcouncil.catalog import _resolve  # noqa: E402
from pqcouncil.scoring import readiness  # noqa: E402


def _profiles():
    return {p.id: p for p in load_profiles()}


def test_inheritance_merges_and_removes_components():
    ps = _profiles()
    bsc = {c.id for c in ps["bsc"].components}
    assert {"parlia", "fast-finality-votes", "tx-signatures", "p2p-devp2p"} <= bsc
    doge = {c.id for c in ps["dogecoin"].components}
    assert "script-signature-verification" in doge and "p2p-encryption" not in doge
    # overridden fields win, untouched fields are inherited
    sig = next(c for c in ps["dogecoin"].components if c.id == "script-signature-verification")
    assert "ECDSA only" in sig.name and sig.layer == "consensus" and sig.globs


def test_forks_do_not_inherit_parent_governance():
    ps = _profiles()
    assert ps["bitcoin-core"].migration_plan_status == "proposal"
    assert ps["litecoin"].migration_plan_status == "none"
    assert ps["dogecoin"].migration_plan_status == "none"


def test_specific_profiles_are_detected_before_parents():
    order = [p.id for p in load_profiles()]
    assert order.index("bsc") < order.index("go-ethereum")
    assert order.index("litecoin") < order.index("bitcoin-core")


def test_inheritance_cycle_is_rejected():
    raw = {"a": {"project": "A", "extends": "b"}, "b": {"project": "B", "extends": "a"}}
    with pytest.raises(ValueError, match="cycle"):
        _resolve("a", raw)


def test_readiness_breakdown_adds_up():
    inv = run_inventory(ROOT, profile=PROFILE)
    score = readiness(inv, PROFILE)
    labels = dict(score.breakdown)
    assert labels["Shor-broken crypto authorises spends or consensus"] == -60
    assert labels["post-quantum primitives present in production code"] == 10
    assert "Shor-broken crypto in p2p-transport" not in labels  # transport is reported, not scored
    assert score.value == max(0, min(100, sum(labels.values())))


def test_batch_runner_scans_clients_and_hosted_assets(tmp_path, monkeypatch):
    work = tmp_path / "work"
    work.mkdir()
    (work / "minichain").symlink_to(ROOT.resolve(), target_is_directory=True)
    monkeypatch.setitem(batch_mod.HOST_PROFILES, "minichain", ("minichain",))
    runner = batch_mod.Runner(work, tmp_path / "out", clone=False, log=lambda m: None)
    runner.profiles["minichain"] = PROFILE
    registry = {
        "snapshot": "test",
        "coins": [
            {"rank": 1, "symbol": "MINI", "name": "MiniChain", "kind": "client", "profile": "minichain"},
            {"rank": 2, "symbol": "TOK", "name": "Token", "kind": "token", "hosts": ["minichain"]},
            {"rank": 3, "symbol": "NEW", "name": "Unknown", "kind": "client", "verify": True},
        ],
    }
    rows = runner.run(registry)
    assert [r.coverage for r in rows] == ["client", "host", "none"]
    assert rows[0].score == rows[1].score
    batch_mod.write_index(rows, tmp_path / "out", "test")
    index = (tmp_path / "out" / "index.md").read_text()
    assert "MINI (MiniChain)" in index and "classification to verify" in index
    assert (tmp_path / "out" / "chains" / f"{PROFILE.id}.md").exists()


def test_registry_refresh_keeps_classification_and_flags_new(tmp_path):
    from pqcouncil.registry import refresh

    reg = tmp_path / "reg.yaml"
    reg.write_text(
        "snapshot: old\ncoins:\n"
        "  - {rank: 1, symbol: BTC, name: Bitcoin, kind: client, profile: bitcoin-core}\n"
        "  - {rank: 2, symbol: OLD, name: Gone, kind: token, hosts: [ethereum]}\n"
    )
    markets = [
        {"id": "bitcoin", "symbol": "btc", "name": "Bitcoin", "market_cap_rank": 1},
        {"id": "newcoin", "symbol": "new", "name": "New Coin", "market_cap_rank": 2},
    ]
    changes = refresh(reg, markets, today="2026-12-10")
    assert changes == {"added": ["NEW"], "removed": ["OLD"]}
    import yaml as _y

    data = _y.safe_load(reg.read_text())
    btc, new = data["coins"]
    assert btc["profile"] == "bitcoin-core" and btc["id"] == "bitcoin"
    assert new["kind"] == "unknown" and new["verify"] is True
    assert data["snapshot"] == "2026-12-10"
    # second run is stable and now matches by id
    assert refresh(reg, markets, today="2026-12-10") == {"added": [], "removed": []}


# ---------------------------------------------------------------- M2: issuer contracts, multi-repo, multi-profile
from pqcouncil.agents import contracts as ca  # noqa: E402

TOKENS = FIX / "tokens"


def test_contract_scan_finds_admin_signature_and_levers():
    scan = ca.scan_contracts(TOKENS / "stable", include=["contracts/**"])
    assert "contracts/test/Ignored.t.sol" in scan.files  # an explicit include list wins over default excludes
    scan = ca.scan_contracts(TOKENS / "stable", include=["contracts/*.sol"])
    assert scan.files == ["contracts/Stable.sol"]
    for fid in ("owner", "minter-roles", "permit", "eip3009", "erc1271", "upgradeable", "pausable", "freeze-blacklist"):
        assert scan.has(fid), fid
    permit = next(h for h in scan.hits if h.feature == "permit")
    assert permit.lines == [10]  # the comment mention on line 4 is ignored
    a = ca.assess(scan)
    assert a["erc1271"] and any("ERC-1271" in v for v in a["verdicts"])


def test_contract_default_excludes_tests_and_immutable_verdict():
    scan = ca.scan_contracts(TOKENS / "stable")
    assert not any("test/" in f for f in scan.files)
    plain = ca.scan_contracts(TOKENS / "immutable")
    assert not plain.hits
    assert any("immutable" in v for v in ca.assess(plain)["verdicts"])


def test_glob_match_is_path_aware():
    assert ca.glob_match("contracts/a.sol", "contracts/*.sol")
    assert not ca.glob_match("contracts/x/a.sol", "contracts/*.sol")
    assert ca.glob_match("contracts/x/a.sol", "contracts/**")


def test_multi_repo_profile_and_revisions(tmp_path):
    import shutil
    import subprocess

    root = tmp_path / "multi"
    shutil.copytree(FIX / "multi", root)
    for name in ("repo-a", "repo-b"):
        subprocess.run(["git", "init", "-q", str(root / name)], check=True)
        subprocess.run(["git", "-C", str(root / name), "add", "."], check=True)
        subprocess.run(["git", "-C", str(root / name), "-c", "user.name=t", "-c", "user.email=t@t",
                        "commit", "-qm", "x"], check=True)
    prof = tmp_path / "multi.yaml"
    prof.write_text(
        "project: Multi\nchain: multi\nrepos:\n  repo-a: https://example.invalid/a\n  repo-b: https://example.invalid/b\n"
        "detect: [repo-a/src]\ncomponents:\n  - {id: sigs, name: Sigs, layer: consensus, globs: ['repo-a/*']}\n"
    )
    p = load_profile_file(prof)
    assert dict(p.repos) == {"repo-a": "https://example.invalid/a", "repo-b": "https://example.invalid/b"}
    assert p.repo == "https://example.invalid/a"
    inv = run_inventory(root, profile=p)
    assert inv.revision is None and set(inv.revisions) == {"repo-a", "repo-b"}
    f = next(f for f in inv.findings if f.primitive == "ed25519")
    assert f.component == "sigs" and f.layer == "consensus"


def test_batch_issuer_scan_and_index(tmp_path, monkeypatch):
    work = tmp_path / "work"
    (work / "contracts").mkdir(parents=True)
    (work / "minichain").symlink_to(ROOT.resolve(), target_is_directory=True)
    (work / "contracts" / "org_stable").symlink_to((TOKENS / "stable").resolve(), target_is_directory=True)
    monkeypatch.setitem(batch_mod.HOST_PROFILES, "minichain", ("minichain",))
    runner = batch_mod.Runner(work, tmp_path / "out", clone=False, log=lambda m: None)
    runner.profiles["minichain"] = PROFILE
    registry = {"coins": [
        {"rank": 1, "symbol": "TOK", "name": "Token", "kind": "token", "hosts": ["minichain"],
         "contracts": {"repo": "https://github.com/org/stable", "include": ["contracts/*.sol"]}},
        {"rank": 2, "symbol": "DUO", "name": "Duo", "kind": "client", "profiles": ["minichain", "missing"]},
    ]}
    rows = runner.run(registry)
    assert rows[0].issuer["erc1271"] and rows[0].issuer["upgradeable"] and rows[0].issuer["signature_paths"] == 2
    assert rows[1].coverage == "client" and rows[1].profile == "minichain"
    assert (tmp_path / "out" / "tokens" / "TOK.md").exists()
    batch_mod.write_index(rows, tmp_path / "out", "t")
    assert "## Issuer contract reviews" in (tmp_path / "out" / "index.md").read_text()


# ---------------------------------------------------------------- M3: new chains, forks, L2
def test_m3_patterns():
    prims = {p.id: p for p in load_primitives()}
    hit = {
        "sr25519": "let pair = sr25519::Pair::from_seed(&seed);",
        "ring-membership": "rct::clsag sig = proveRctCLSAGSimple(msg, pubs, inSk, a, Cout);",
        "halo2-pasta": "use halo2_proofs::plonk::verify_proof; // Pallas/Vesta",
        "ml-dsa": "let key = MlDsa65PublicKey::from_bytes(&bytes);",
        "ml-kem": "groups: [X25519MLKEM768]",
        "kes-ed25519": "verifySignedKES () period vk signed",
        "pedersen-bulletproofs": "secp256k1_pedersen_commitment commit;",
        "muhash": "let mut muhash = MuHash::new();",
        "rsa": 'Signature.getInstance("SHA384withRSA")',
        "pairing-snark": "ok, err := ffi.VerifySeal(info)",
    }
    for pid, line in hit.items():
        assert prims[pid].match(line), pid
    # geth-family consensus engines have a VerifySeal method that is not a Filecoin proof
    assert not prims["pairing-snark"].match("func (c *Clique) VerifySeal(chain ChainHeaderReader, header *types.Header) error")
    # dedis/kyber is a pairing library used by drand, not the Kyber KEM
    assert not prims["ml-kem"].match('import "github.com/drand/kyber/sign/bls"')


def test_all_builtin_profiles_load_and_registry_profiles_exist():
    import yaml as _y

    ids = {p.id for p in load_profiles()}
    assert len(ids) >= 30
    coins = _y.safe_load((Path(__file__).parents[1] / "registry" / "coingecko-top100.yaml").read_text())["coins"]
    planned = {"bitcoin-cash-node", "cronos", "injective"}
    for c in coins:
        for pid in c.get("profiles") or ([c["profile"]] if c.get("profile") else []):
            assert pid in ids or pid in planned, (c["symbol"], pid)


def test_l2_kind_is_scanned_like_a_chain(tmp_path, monkeypatch):
    work = tmp_path / "work"
    work.mkdir()
    (work / "minichain").symlink_to(ROOT.resolve(), target_is_directory=True)
    runner = batch_mod.Runner(work, tmp_path / "out", clone=False, log=lambda m: None)
    runner.profiles["minichain"] = PROFILE
    rows = runner.run({"coins": [{"rank": 1, "symbol": "L2X", "name": "L2", "kind": "l2", "profile": "minichain"}]})
    assert rows[0].coverage == "client"


def test_split_ref_pins_commits():
    from pqcouncil.catalog import split_ref

    assert split_ref("https://github.com/a/b") == ("https://github.com/a/b", "")
    sha = "14b7b93046e302364e62ab0f9031a1b8bc27acff"
    assert split_ref(f"https://github.com/a/b@{sha}") == ("https://github.com/a/b", sha)
    assert split_ref("git@github.com:a/b") == ("git@github.com:a/b", "")  # ssh user, not a ref


def test_parallel_batch_matches_sequential(tmp_path, monkeypatch):
    from dataclasses import replace

    work = tmp_path / "work"
    work.mkdir()
    for pid in ("mini-a", "mini-b"):
        (work / pid).symlink_to(ROOT.resolve(), target_is_directory=True)
    registry = {
        "snapshot": "test",
        "coins": [
            {"rank": 1, "symbol": "A", "name": "A", "kind": "client", "profile": "mini-a"},
            {"rank": 2, "symbol": "B", "name": "B", "kind": "client", "profile": "mini-b"},
        ],
    }
    results = []
    for jobs in (1, 2):
        runner = batch_mod.Runner(work, tmp_path / f"out{jobs}", clone=False, log=lambda m: None, jobs=jobs)
        for pid in ("mini-a", "mini-b"):
            runner.profiles[pid] = replace(PROFILE, id=pid)
        results.append([(r.symbol, r.score, r.shor_files) for r in runner.run(registry)])
    assert results[0] == results[1] and results[0][0][1] is not None


def test_falcon_pattern_needs_a_code_like_form(tmp_path):
    from pqcouncil.catalog import load_primitives

    fn = next(p for p in load_primitives() if p.id == "fn-dsa")
    hit = lambda s: any(rx.search(s) for rx in fn.patterns)  # noqa: E731
    assert not hit('names = []string{"ox", "falcon", "hawk"}')
    for code in ["falcon_verify(a, b, c)", "Falcon512", "FALCON_SIG_LEN", "fn-dsa-512",
                 'import "github.com/algorand/falcon"', "falcon::verify"]:
        assert hit(code), code
