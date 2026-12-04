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
def batch(registry, workdir, out, only, no_clone, jobs):
    """Scan every asset in a REGISTRY file that a built-in profile covers."""
    from pqcouncil.batch import Runner, load_registry, write_index

    reg = load_registry(registry)
    runner = Runner(workdir, out, clone=not no_clone, log=lambda m: click.echo(m, err=True),
                    jobs=jobs or os.cpu_count() or 1)
    rows = runner.run(reg, only=set(only.split(",")) if only else None)
    write_index(rows, out, str(reg.get("snapshot", "unknown")))
    covered = sum(1 for r in rows if r.coverage != "none")
    click.echo(f"{covered}/{len(rows)} assets covered · index written to {out / 'index.md'}", err=True)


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
@click.option("--rpc", envvar="PQC_ETH_RPC",
              default="https://ethereum-rpc.publicnode.com,https://eth.drpc.org,https://1rpc.io/eth",
              show_default=True, help="Ethereum JSON-RPC endpoints, comma-separated (read-only calls only).")
@click.option("--out", type=click.Path(dir_okay=False, path_type=Path), default=Path("data/key-holders.json"),
              show_default=True)
def keyholders(rpc, out):
    """Read who holds issuer admin keys on Ethereum (rules/key_holders.yaml) into a dated JSON snapshot."""
    import json

    from pqcouncil.onchain import _holder_from_dict, snapshot

    snap = snapshot(rpc)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(snap, indent=2) + "\n", encoding="utf-8")
    for sym, t in snap["tokens"].items():
        if t["error"]:
            click.echo(f"{sym}: {t['error']}", err=True)
            continue
        roles = "; ".join(f"{r}: {_holder_from_dict(h).summary()}" for r, h in t["roles"].items()) or "no getter returned an address"
        click.echo(f"{sym}: {roles}", err=True)
    click.echo(f"block {snap['block']} -> {out}", err=True)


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


if __name__ == "__main__":
    main()
