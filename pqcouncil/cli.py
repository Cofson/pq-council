"""Command-line entry point: `pqcouncil inventory <path>`."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import click

from pqcouncil import __version__
from pqcouncil.agents.inventory import run_inventory
from pqcouncil.catalog import load_primitives, load_profile_file, load_profiles
from pqcouncil.report.markdown import render
from pqcouncil.scoring import readiness


@click.group()
@click.version_option(__version__)
def main() -> None:
    """PQ Council: post-quantum migration analysis for blockchain protocols."""


@main.command()
@click.argument("path", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--profile", "profile_name", help="Profile id (e.g. bitcoin-core) or path to a profile YAML. Auto-detected by default.")
@click.option("--exclude", multiple=True, help="Extra glob (repo-relative) to skip. Repeatable.")
@click.option("--skip-vendored", is_flag=True, help="Ignore vendored crypto libraries (e.g. src/secp256k1).")
@click.option("--markdown", "md_out", type=click.Path(dir_okay=False, path_type=Path), help="Write Markdown report here.")
@click.option("--json", "json_out", type=click.Path(dir_okay=False, path_type=Path), help="Write JSON inventory here.")
@click.option("--llm", is_flag=True, help="Classify call-site purpose with Claude (needs ANTHROPIC_API_KEY).")
@click.option("--llm-max-files", default=25, show_default=True, help="Cap on files sent to the classifier.")
@click.option("--fail-on-shor", is_flag=True, help="Exit 1 if production code uses Shor-broken primitives (for CI gates).")
def inventory(path, profile_name, exclude, skip_vendored, md_out, json_out, llm, llm_max_files, fail_on_shor):
    """Inventory the cryptography used in the source tree at PATH."""
    profile = None
    if profile_name:
        candidate = Path(profile_name)
        if candidate.suffix in (".yaml", ".yml") and candidate.exists():
            profile = load_profile_file(candidate)
        else:
            matches = [p for p in load_profiles() if p.id == profile_name]
            if not matches:
                raise click.BadParameter(f"unknown profile {profile_name!r}", param_hint="--profile")
            profile = matches[0]

    primitives = load_primitives()
    inv = run_inventory(path, profile=profile, excludes=exclude, primitives=primitives)
    if skip_vendored:
        inv.findings = [f for f in inv.findings if f.layer != "vendored-crypto-library"]
    if profile is None and inv.profile:
        profile = next(p for p in load_profiles() if p.id == inv.profile)

    if llm:
        from pqcouncil.agents.classifier import anthropic_model, classify

        n = classify(inv, anthropic_model(), max_files=llm_max_files)
        click.echo(f"classifier annotated {n} findings", err=True)

    score = readiness(inv, profile)
    report = render(inv, primitives, profile, score=score)
    if md_out:
        md_out.write_text(report, encoding="utf-8")
    if json_out:
        payload = inv.to_dict()
        payload["readiness"] = {"score": score.value, "grade": score.grade, "breakdown": score.breakdown}
        json_out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    if not md_out and not json_out:
        click.echo(report)

    shor = [f for f in inv.findings if f.status == "shor-broken" and f.layer not in ("test", "bench", "example") and f.code_hits]
    click.echo(
        f"scanned {inv.files_scanned} files · {len(inv.findings)} findings · "
        f"{len({f.path for f in shor})} production files use Shor-broken crypto · readiness {score.value}/100",
        err=True,
    )
    if fail_on_shor and shor:
        sys.exit(1)


@main.command()
@click.argument("registry", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--workdir", type=click.Path(file_okay=False, path_type=Path), default=Path(".pqc-cache"),
              show_default=True, help="Where repositories are cloned.")
@click.option("--out", type=click.Path(file_okay=False, path_type=Path), default=Path("reports"), show_default=True)
@click.option("--only", help="Comma-separated symbols to run (e.g. BTC,ETH).")
@click.option("--no-clone", is_flag=True, help="Only scan checkouts already present in --workdir.")
@click.option("--jobs", "-j", type=int, default=0,
              help="Parallel clones/scans (default: number of CPUs; 1 = sequential).")
@click.option("--cache-dir", type=click.Path(file_okay=False, path_type=Path), default=None,
              help="Reuse scan results for repositories whose commit, profile and scanner are unchanged.")
def batch(registry, workdir, out, only, no_clone, jobs, cache_dir):
    """Scan every asset in a REGISTRY file that a built-in profile covers."""
    from datetime import datetime, timezone

    from pqcouncil.batch import Runner, load_registry, write_index, write_run

    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    reg = load_registry(registry)
    runner = Runner(workdir, out, clone=not no_clone, log=lambda m: click.echo(m, err=True),
                    jobs=jobs or os.cpu_count() or 1, cache_dir=cache_dir)
    rows = runner.run(reg, only=set(only.split(",")) if only else None)
    if runner.scan_cache is not None:
        click.echo(f"scan cache: reused {len(runner.scan_cache.hits)} unchanged repositories", err=True)
    write_index(rows, out, str(reg.get("snapshot", "unknown")))
    write_run(out, started, datetime.now(timezone.utc).isoformat(timespec="seconds"), runner.skipped)
    covered = sum(1 for r in rows if r.coverage != "none")
    click.echo(f"{covered}/{len(rows)} assets covered · index written to {out / 'index.md'}", err=True)


@main.group(name="score-lock")
def score_lock():
    """Compare scores with the reviewed lock (data/score-lock.json), or update it."""


@score_lock.command("check")
@click.option("--reports", type=click.Path(exists=True, file_okay=False, path_type=Path), default=Path("reports"), show_default=True)
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), help="Write the differences as JSON (the site reads reports/score-diff.json).")
def score_lock_check(reports, out):
    import json

    from pqcouncil.scorelock import diff, load_lock

    changes = diff(load_lock(), reports)
    for c in changes:
        click.echo(f"{c['profile']}: {c['was']} -> {c['now']} ({c['change']})")
        if os.environ.get("GITHUB_ACTIONS"):
            click.echo(f"::warning title=Score changed: {c['profile']}::{c['was']} -> {c['now']}: {c['change']}")
    if not changes:
        click.echo("all scores match the lock")
    if out:
        out.write_text(json.dumps(changes, indent=2), encoding="utf-8")


@score_lock.command("update")
@click.option("--reports", type=click.Path(exists=True, file_okay=False, path_type=Path), default=Path("reports"), show_default=True)
def score_lock_update(reports):
    """Rewrite data/score-lock.json from a batch run, keeping review notes. Commit it in a reviewed PR."""
    import json

    from pqcouncil.scorelock import LOCK_PATH, build_lock, load_lock

    notes = {k: v.get("note", "") for k, v in load_lock()["chains"].items()} if LOCK_PATH.exists() else {}
    LOCK_PATH.write_text(json.dumps(build_lock(reports, notes=notes), indent=2) + "\n", encoding="utf-8")
    click.echo(f"wrote {LOCK_PATH}")
    root = LOCK_PATH.resolve().parents[1]
    if (root / "README.md").exists():
        from pqcouncil.leaderboard import update_readme

        if update_readme(root):
            click.echo("updated the README leaderboard")


@main.command()
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), help="Also write the results as JSON (the site reads reports/pins.json).")
def pins(out):
    """Check pinned repositories (rules/pins.yaml) against their source of truth."""
    import json

    from pqcouncil.pins import check_all, to_json

    statuses = check_all()
    for st in statuses:
        click.echo(f"{st.state:7} {st.where}/{st.name} @ {st.commit[:12]} (reviewed {st.reviewed}) {st.detail}")
        if st.state != "ok" and os.environ.get("GITHUB_ACTIONS"):
            click.echo(f"::warning title=Pin {st.where}/{st.name}::{st.state}: {st.detail}")
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(to_json(statuses), indent=2), encoding="utf-8")


@main.command()
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), default=Path("reports/news.json"),
              show_default=True)
@click.option("--days", default=60, show_default=True, help="Keep feed items newer than this many days.")
def news(out, days):
    """Fetch titles and links from researchers' feeds (rules/research_news.yaml) for the news page."""
    from pqcouncil import news as news_mod

    data = news_mod.collect(news_mod.load_rules(), days=days)
    news_mod.write(out, data)
    bad = [f["feed"] for f in data["feeds"] if not f["ok"]]
    click.echo(f"{len(data['items'])} feed items from {len(data['feeds']) - len(bad)} feeds"
               + (f"; failed: {', '.join(bad)}" if bad else ""), err=True)


@main.command()
@click.argument("registry", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--reports", type=click.Path(exists=True, file_okay=False, path_type=Path), default=Path("reports"),
              show_default=True, help="Batch output directory (needs index.json and chains/*.json).")
@click.option("--out", type=click.Path(file_okay=False, path_type=Path), default=Path("site"), show_default=True)
@click.option("--repo-url", default="https://github.com/Cofson/pq-council", show_default=True,
              help="Repository the pages link to for full reports.")
@click.option("--commit", envvar="GITHUB_SHA", default="", help="Tool commit to show in the footer.")
def site(registry, reports, out, repo_url, commit):
    """Build the static dashboard for business readers from batch output."""
    from pqcouncil.site import build_site

    if not (reports / "index.json").exists():
        raise click.ClickException(f"{reports / 'index.json'} not found; run `pqcouncil batch` first.")
    pages = build_site(reports, registry, out, repo_url=repo_url, commit=commit)
    click.echo(f"{len(pages)} files written to {out}", err=True)


@main.command()
@click.option("--chain", type=click.Choice(["ethereum", "bnb", "solana", "tron", "all"]), default="all", show_default=True)
@click.option("--rpc", envvar="PQC_ETH_RPC",
              default="https://ethereum-rpc.publicnode.com,https://eth.drpc.org,https://1rpc.io/eth",
              show_default=True, help="Ethereum JSON-RPC endpoints, comma-separated (read-only calls only).")
@click.option("--bnb-rpc", envvar="PQC_BNB_RPC",
              default="https://bsc-rpc.publicnode.com,https://bsc-dataseed.bnbchain.org", show_default=True)
@click.option("--solana-rpc", envvar="PQC_SOLANA_RPC",
              default="https://api.mainnet-beta.solana.com,https://solana-rpc.publicnode.com", show_default=True)
@click.option("--tron-rpc", envvar="PQC_TRON_RPC", default="https://api.trongrid.io,https://tron-rpc.publicnode.com",
              show_default=True, help="TRON full nodes, comma-separated; /jsonrpc for calls, /wallet for account permissions.")
@click.option("--out-dir", type=click.Path(file_okay=False, path_type=Path), default=Path("data"), show_default=True)
def keyholders(chain, rpc, bnb_rpc, solana_rpc, tron_rpc, out_dir):
    """Read who holds issuer admin keys (rules/key_holders*.yaml) into dated JSON snapshots."""
    import json

    from pqcouncil.onchain import _holder_from_dict

    jobs = []
    if chain in ("ethereum", "all"):
        from pqcouncil.onchain import snapshot as eth
        jobs.append(("key-holders.json", lambda: eth(rpc)))
    if chain in ("bnb", "all"):
        from pqcouncil.onchain import snapshot as evm
        jobs.append(("key-holders-bnb.json", lambda: evm(bnb_rpc, chain="bnb")))
    if chain in ("solana", "all"):
        from pqcouncil.onchain_solana import snapshot as sol
        jobs.append(("key-holders-solana.json", lambda: sol(solana_rpc)))
    if chain in ("tron", "all"):
        from pqcouncil.onchain_tron import snapshot as trx
        jobs.append(("key-holders-tron.json", lambda: trx(",".join(u.strip().rstrip("/") + "/jsonrpc" for u in tron_rpc.split(",")), tron_rpc)))
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, fn in jobs:
        try:
            snap = fn()
        except Exception as e:  # noqa: BLE001 - one chain's outage must not lose the others
            click.echo(f"{name}: failed ({e}); keeping the previous snapshot", err=True)
            continue
        (out_dir / name).write_text(json.dumps(snap, indent=2) + "\n", encoding="utf-8")
        for sym, t in snap["tokens"].items():
            if t["error"]:
                click.echo(f"[{snap['chain']}] {sym}: {t['error']}", err=True)
                continue
            roles = "; ".join(f"{r}: {_holder_from_dict(h).summary()}" for r, h in t["roles"].items()) \
                or "no getter returned an address"
            click.echo(f"[{snap['chain']}] {sym}: {roles}", err=True)
        click.echo(f"-> {out_dir / name}", err=True)


@main.command()
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), default=Path("reports/library-versions.json"),
              show_default=True)
def libversions(out):
    """Read which version of each listed post-quantum library the chains use (rules/pq_libraries.yaml)."""
    import json

    from pqcouncil.libversions import run

    data = run()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    for lib, uses in data["libraries"].items():
        for prof, rec in uses.items():
            click.echo(f"{lib} in {prof}: {rec.get('version') or 'error: ' + rec.get('error', '')}", err=True)


@main.command()
@click.option("--markdown", "markdown_out", type=click.Path(dir_okay=False, path_type=Path),
              default=Path("docs/playbook.md"), show_default=True)
def playbook(markdown_out):
    """Validate rules/playbook.yaml and rules/disclosure.yaml and write both documents."""
    from importlib import resources

    import yaml

    from pqcouncil.playbook import load_playbook, render_disclosure_markdown, render_markdown

    pb = load_playbook()
    markdown_out.parent.mkdir(parents=True, exist_ok=True)
    markdown_out.write_text(render_markdown(pb), encoding="utf-8")
    disclosure = yaml.safe_load(resources.files("pqcouncil.rules").joinpath("disclosure.yaml").read_text(encoding="utf-8"))
    checklist = markdown_out.with_name("disclosure-checklist.md")
    checklist.write_text(render_disclosure_markdown(disclosure), encoding="utf-8")
    click.echo(f"{len(pb.entries)} playbook entries -> {markdown_out}; checklist -> {checklist}", err=True)


@main.command("registry-refresh")
@click.argument("registry", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--from-json", type=click.Path(exists=True, dir_okay=False, path_type=Path),
              help="Use a saved CoinGecko /coins/markets response instead of calling the API.")
def registry_refresh(registry, from_json):
    """Update REGISTRY ranks from CoinGecko, keeping existing classifications."""
    from pqcouncil.registry import refresh

    markets = json.loads(from_json.read_text()) if from_json else None
    changes = refresh(registry, markets)
    click.echo(f"added: {', '.join(changes['added']) or '-'}")
    click.echo(f"removed: {', '.join(changes['removed']) or '-'}")


@main.command("profiles")
def list_profiles() -> None:
    """List built-in project profiles."""
    for p in load_profiles():
        click.echo(f"{p.id:20} {p.project}  ({p.repo})")



@main.group(name="banks")
def banks_group():
    """v2: the 100 largest banks (registry, hosts, cross-check with PostQuantumSecurity.org)."""


@banks_group.command("import")
@click.option("--csv", "csv_path", type=click.Path(exists=True, dir_okay=False, path_type=Path),
              help="Tracker CSV on disk. Default: download it from PostQuantumSecurity.org.")
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path),
              default=Path("registry/largest-banks-2026.yaml"), show_default=True)
@click.option("--retrieved", help="Retrieval date to record (default: today, UTC).")
def banks_import(csv_path, out, retrieved):
    """Build the bank registry from PostQuantumSecurity.org's bank adoption CSV (CC BY 4.0)."""
    import datetime as dt
    import urllib.request

    from pqcouncil import banks

    if csv_path:
        text = csv_path.read_text(encoding="utf-8-sig")
    else:
        req = urllib.request.Request(banks.PQS_CSV_URL, headers={"User-Agent": "pq-council (+https://github.com/Cofson/pq-council)"})
        with urllib.request.urlopen(req, timeout=30) as r:
            text = r.read().decode("utf-8-sig")
    retrieved = retrieved or dt.datetime.now(dt.timezone.utc).date().isoformat()
    try:
        reg = banks.build_registry(text, retrieved=retrieved)
    except ValueError as e:
        raise click.ClickException(str(e))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(banks.dump_registry(reg), encoding="utf-8")
    n = reg["banks"]
    g = sum(1 for b in n if b["gsib_bucket"])
    click.echo(f"{len(n)} banks ({g} G-SIBs), {len(banks.hosts(reg))} hosts -> {out}", err=True)
    for k in banks.KINDS:
        res = [b["pqs"][k] for b in n if k in b["pqs"]]
        if res:
            click.echo(f"tracker {k}: {res.count('hybrid')} of {len(res)} hybrid, {res.count('classical')} classical, "
                       f"{res.count('undetermined')} undetermined", err=True)
    if reg["gsibs_outside_list"]:
        click.echo("G-SIBs not in the list: " + ", ".join(reg["gsibs_outside_list"]), err=True)


@banks_group.command("hosts")
@click.argument("registry", type=click.Path(exists=True, dir_okay=False, path_type=Path))
def banks_hosts(registry):
    """Print every host in the bank registry, one per line (input for tools/tlsprobe -f)."""
    import yaml

    from pqcouncil import banks

    for h in banks.hosts(yaml.safe_load(registry.read_text(encoding="utf-8"))):
        click.echo(h)


@banks_group.command("score")
@click.argument("registry", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--probe", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True,
              help="JSON output of tools/tlsprobe.")
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), required=True, help="Markdown work file.")
@click.option("--json", "json_out", type=click.Path(dir_okay=False, path_type=Path), help="Also write JSON.")
def banks_score(registry, probe, out, json_out):
    """Score banks from the probe and rules/bank_evidence.yaml (work file, not published)."""
    import yaml

    from pqcouncil import bank_score

    rows = bank_score.score_all(yaml.safe_load(registry.read_text(encoding="utf-8")),
                                json.loads(probe.read_text(encoding="utf-8")))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(bank_score.scores_markdown(rows), encoding="utf-8")
    if json_out:
        json_out.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    scored = [r for r in rows if r["score"] is not None]
    click.echo(f"{len(scored)} of {len(rows)} banks scored, {sum(r['reviewed'] for r in rows)} reviewed", err=True)


@banks_group.command("lock")
@click.argument("registry", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--probe", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True,
              help="JSON output of tools/tlsprobe (the committed snapshot is data/banks-probe.json).")
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), default=Path("data/bank-score-lock.json"),
              show_default=True, help="Where to write the lock.")
@click.option("--reviewed", default=None, help="Review date (YYYY-MM-DD); default today (UTC).")
def banks_lock(registry, probe, out, reviewed):
    """Write the bank score lock the site reads. Keeps the existing `published` switch."""
    import datetime as dt

    import yaml

    from pqcouncil import bank_score

    rows = json.loads(probe.read_text(encoding="utf-8"))
    dates = sorted(r.get("probed_at", "")[:10] for r in rows if r.get("probed_at"))
    old = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    lock = bank_score.build_lock(yaml.safe_load(registry.read_text(encoding="utf-8")), rows,
                                 reviewed=reviewed or dt.datetime.now(dt.timezone.utc).date().isoformat(),
                                 probe_date=dates[0] if dates else "", published=bool(old.get("published")))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    scored = sum(1 for b in lock["banks"] if b["score"] is not None)
    click.echo(f"{out}: {scored} of {len(lock['banks'])} banks scored, published={lock['published']}", err=True)


@banks_group.command("crosscheck")
@click.argument("registry", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--probe", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True,
              help="JSON output of tools/tlsprobe.")
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), help="Write the Markdown report here.")
@click.option("--json", "json_out", type=click.Path(dir_okay=False, path_type=Path), help="Also write JSON.")
def banks_crosscheck(registry, probe, out, json_out):
    """Compare our TLS probe with PostQuantumSecurity.org's results, host by host."""
    import yaml

    from pqcouncil import banks

    reg = yaml.safe_load(registry.read_text(encoding="utf-8"))
    cc = banks.crosscheck(reg, json.loads(probe.read_text(encoding="utf-8")))
    md = banks.crosscheck_markdown(cc, reg)
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(md, encoding="utf-8")
    else:
        click.echo(md)
    if json_out:
        json_out.write_text(json.dumps(cc, indent=2), encoding="utf-8")
    c = cc["counts"]
    click.echo(f"{c['agree']} agree, {c['disagree']} disagree, {c['not_comparable']} not comparable "
               f"({', '.join(f'{k}: {v}' for k, v in cc['reasons'].items() if v) or 'none'})", err=True)
    for r in cc["rows"]:
        if r["status"] != "agree":  # also in the job log, which is easier to read than the artifact
            click.echo(f"  {r['status']:<14} {r['reason'] or '-':<22} #{r['rank']} {r['kind']:<8} {r['host']:<40} "
                       f"ours={r['ours']} tracker={r['theirs']} {r['note'][:100]}", err=True)


@main.group(name="institutions")
def institutions_group():
    """v2: institutions other than banks (insurers first): host discovery."""


@institutions_group.command("hosts")
@click.argument("registry", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--key", default="insurers", show_default=True)
def institutions_hosts(registry, key):
    """Print every reviewed host in an institution registry (input for tools/tlsprobe -f)."""
    import yaml

    from pqcouncil import institutions

    for h in institutions.registry_hosts(yaml.safe_load(registry.read_text(encoding="utf-8")), key=key):
        click.echo(h)


@institutions_group.command("lock")
@click.argument("registry", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--probe", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True,
              help="JSON output of tools/tlsprobe (the committed snapshot is data/insurers-probe.json).")
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), default=Path("data/insurer-score-lock.json"),
              show_default=True, help="Where to write the lock.")
@click.option("--reviewed", default=None, help="Review date (YYYY-MM-DD); default today (UTC).")
@click.option("--key", default="insurers", show_default=True, help="List in the registry (insurers, networks, fmis, neobanks or custodians).")
def institutions_lock(registry, probe, out, reviewed, key):
    """Write an institution score lock the site reads (same rules as banks). Keeps the `published` switch."""
    import datetime as dt

    import yaml

    from pqcouncil import bank_score

    rows = json.loads(probe.read_text(encoding="utf-8"))
    dates = sorted(r.get("probed_at", "")[:10] for r in rows if r.get("probed_at"))
    old = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    lock = bank_score.build_lock(yaml.safe_load(registry.read_text(encoding="utf-8")), rows, key=key,
                                 evidence=bank_score.load_evidence(bank_score.EVIDENCE_FILES[key]),
                                 reviewed=reviewed or dt.datetime.now(dt.timezone.utc).date().isoformat(),
                                 probe_date=dates[0] if dates else "", published=bool(old.get("published")))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    scored = sum(1 for b in lock["banks"] if b["score"] is not None)
    noun = {"insurers": "groups", "networks": "networks", "fmis": "groups", "neobanks": "banks", "custodians": "companies"}.get(key, "institutions")
    click.echo(f"{out}: {scored} of {len(lock['banks'])} {noun} scored, published={lock['published']}", err=True)


@institutions_group.command("compare")
@click.argument("registry", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--old", "old_probe", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True)
@click.option("--new", "new_probe", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True)
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), help="Write the Markdown report here.")
@click.option("--key", default="insurers", show_default=True, help="List in the registry (insurers, networks, fmis, neobanks or custodians).")
def institutions_compare(registry, old_probe, new_probe, out, key):
    """Compare two probe runs host by host (two runs must agree before publishing)."""
    import yaml

    from pqcouncil.institutions import compare_markdown, compare_probes, registry_hosts

    reg = yaml.safe_load(registry.read_text(encoding="utf-8"))
    c = compare_probes(json.loads(old_probe.read_text(encoding="utf-8")),
                       json.loads(new_probe.read_text(encoding="utf-8")), registry_hosts(reg, key=key))
    md = compare_markdown(c, key=key)
    if out:
        out.write_text(md, encoding="utf-8")
    click.echo(md)


@institutions_group.command("summary")
@click.argument("registry", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--probe", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True)
@click.option("--key", default="insurers", show_default=True)
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), required=True)
def institutions_summary(registry, probe, key, out):
    """Per-institution view of a tlsprobe run (work file, not published)."""
    import yaml

    from pqcouncil import institutions

    s = institutions.probe_summary(yaml.safe_load(registry.read_text(encoding="utf-8")),
                                   json.loads(probe.read_text(encoding="utf-8")), key=key)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(institutions.probe_summary_markdown(s, key=key), encoding="utf-8")
    c = s["counts"]
    click.echo(f"{c['all_hybrid']} all hybrid, {c['some_hybrid']} some, {c['none_hybrid']} none, {c['no_answer']} no answer", err=True)


@institutions_group.command("discover")
@click.argument("registry", type=click.Path(exists=True, dir_okay=False, path_type=Path))
@click.option("--key", default="insurers", show_default=True, help="List in the registry to read.")
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), required=True, help="Markdown report.")
@click.option("--json", "json_out", type=click.Path(dir_okay=False, path_type=Path), help="Also write JSON.")
def institutions_discover(registry, key, out, json_out):
    """Collect login and portal links from each institution's own pages, for review."""
    import yaml

    from pqcouncil import institutions

    found = institutions.discover(yaml.safe_load(registry.read_text(encoding="utf-8")), key=key)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(institutions.discover_markdown(found), encoding="utf-8")
    if json_out:
        json_out.write_text(json.dumps(found, indent=2, ensure_ascii=False), encoding="utf-8")
    n = sum(1 for f in found if any(p["candidates"] for p in f["pages"]))
    click.echo(f"{len(found)} institutions, {n} with candidates -> {out}", err=True)
    for f in found:
        for p in f["pages"]:
            hosts = sorted({c["host"] for c in p["candidates"]})
            click.echo(f"  #{f['number']:<3} {p['url']:<45} {p['error'] or p['status']}  {' '.join(hosts)[:150]}", err=True)

if __name__ == "__main__":
    main()


@main.command("links-check")
@click.option("--root", type=click.Path(exists=True, file_okay=False, path_type=Path), default=Path("."), show_default=True)
def links_check(root):
    """Check every evidence artifact and plan source link; write data/link-check.json and list broken links."""
    from pqcouncil import freshness as fr

    res = fr.run_links(root)
    (root / fr.LINKS_PATH).write_text(json.dumps(res, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    broken = [(u, v["status"]) for u, v in res["links"].items() if not v["ok"]]
    click.echo(f"checked {len(res['links'])} links, {len(broken)} broken")
    for url, status in broken:
        click.echo(f"- [ ] {status or 'unreachable'} {url}")


@main.command("watch")
@click.option("--root", type=click.Path(exists=True, file_okay=False, path_type=Path), default=Path("."), show_default=True)
@click.option("--triggers", "triggers_out", type=click.Path(dir_okay=False, path_type=Path),
              help="Write the re-review triggers found in this run as JSON here.")
def watch(root, triggers_out):
    """Look for new node releases and post-quantum specification pull requests since the last run."""
    from pqcouncil import freshness as fr

    state, triggers = fr.run_watch(root, fr.load(root, fr.WATCH_PATH), fr.token())
    (root / fr.WATCH_PATH).write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if triggers_out:
        triggers_out.write_text(json.dumps([{"title": t.issue_title(), "url": t.url, "kind": t.kind, "repo": t.repo}
                                            for t in triggers], indent=2) + "\n", encoding="utf-8")
    click.echo(f"{len(state['releases'])} repositories watched, {len(triggers)} new triggers")
    for t in triggers:
        click.echo(f"- {t.issue_title()} {t.url}")


@main.command("freshness-metric")
@click.option("--root", type=click.Path(exists=True, file_okay=False, path_type=Path), default=Path("."), show_default=True)
@click.option("--issues", "issues_json", type=click.Path(exists=True, dir_okay=False, path_type=Path), required=True,
              help="JSON list of re-review issues (created_at, closed_at), e.g. from `gh issue list --json`.")
def freshness_metric(root, issues_json):
    """Median days from a re-review issue being opened to being closed; writes data/freshness.json."""
    from pqcouncil import freshness as fr

    res = fr.median_days(json.loads(issues_json.read_text()))
    (root / fr.METRIC_PATH).write_text(json.dumps(res, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    click.echo(json.dumps(res))
