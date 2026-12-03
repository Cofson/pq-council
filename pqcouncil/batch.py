"""Batch runner: scan every registry entry that a built-in profile covers.

For each coin the runner either
  * scans the client named by its profile (kind client/fork), or
  * reuses the scan of its host chains (tokens, RWAs, exchange tokens), which
    is chain-level coverage only: issuer and admin keys are not analysed yet.

Each repository is cloned once (shallow) into a work directory and scanned
once, even if several coins share it. Reports record the exact commit.
"""

from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from pqcouncil.agents.inventory import run_inventory
from pqcouncil.catalog import Profile, load_primitives, load_profiles
from pqcouncil.models import Inventory
from pqcouncil.report.markdown import render
from pqcouncil.scoring import Score, readiness

# Host chain name used in the registry -> profile that covers that chain.
HOST_PROFILES = {
    "bitcoin": "bitcoin-core",
    "ethereum": "go-ethereum",
    "solana": "agave",
    "tron": "java-tron",
    "bnb": "bsc",
    "xrpl": "rippled",
}
CHAIN_KINDS = {"client", "fork"}
HOSTED_KINDS = {"token", "rwa", "custodial"}


@dataclass
class ScanResult:
    profile: Profile
    inventory: Inventory
    score: Score


@dataclass
class CoinRow:
    rank: int
    symbol: str
    name: str
    kind: str
    coverage: str  # "client", "host", "none"
    profile: str | None = None
    hosts: list[str] = field(default_factory=list)
    score: int | None = None
    grade: str | None = None
    revision: str | None = None
    shor_files: int | None = None
    plan: str | None = None
    verify: bool = False


def _clone(repo: str, dest: Path) -> None:
    if (dest / ".git").exists():
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "clone", "--quiet", "--depth", "1", repo, str(dest)], check=True)


def _shor_files(inv: Inventory) -> int:
    return len(
        {
            f.path
            for f in inv.findings
            if f.status == "shor-broken" and f.code_hits and f.layer not in ("test", "bench", "example")
        }
    )


class Runner:
    def __init__(self, workdir: Path, out: Path, *, clone: bool = True, log=print):
        self.workdir = workdir
        self.out = out
        self.clone = clone
        self.log = log
        self.profiles = {p.id: p for p in load_profiles()}
        self.primitives = load_primitives()
        self._cache: dict[str, ScanResult | None] = {}

    def scan(self, profile_id: str) -> ScanResult | None:
        if profile_id in self._cache:
            return self._cache[profile_id]
        profile = self.profiles.get(profile_id)
        result = None
        if profile and profile.repo:
            dest = self.workdir / profile_id
            try:
                if self.clone:
                    _clone(profile.repo, dest)
                if dest.exists():
                    self.log(f"scanning {profile_id} ...")
                    inv = run_inventory(dest, profile=profile, primitives=self.primitives)
                    result = ScanResult(profile, inv, readiness(inv, profile))
                    self._write_chain_report(result)
                else:
                    self.log(f"skip {profile_id}: no checkout at {dest}")
            except subprocess.CalledProcessError as exc:
                self.log(f"skip {profile_id}: clone failed ({exc})")
        self._cache[profile_id] = result
        return result

    def _write_chain_report(self, r: ScanResult) -> None:
        chains = self.out / "chains"
        chains.mkdir(parents=True, exist_ok=True)
        (chains / f"{r.profile.id}.md").write_text(
            render(r.inventory, self.primitives, r.profile, score=r.score), encoding="utf-8"
        )
        payload = r.inventory.to_dict()
        payload["target"] = r.profile.repo  # do not leak local paths
        payload["readiness"] = {"score": r.score.value, "grade": r.score.grade, "breakdown": r.score.breakdown}
        (chains / f"{r.profile.id}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def run(self, registry: dict, only: set[str] | None = None) -> list[CoinRow]:
        rows = []
        for coin in registry["coins"]:
            sym = coin["symbol"]
            if only and sym not in only:
                continue
            row = CoinRow(
                rank=coin["rank"], symbol=sym, name=coin["name"], kind=coin["kind"], coverage="none",
                verify=bool(coin.get("verify")),
            )
            pid = coin.get("profile")
            if coin["kind"] in CHAIN_KINDS and pid in self.profiles:
                r = self.scan(pid)
                if r:
                    row.coverage, row.profile = "client", pid
                    row.score, row.grade = r.score.value, r.score.grade
                    row.revision, row.shor_files = r.inventory.revision, _shor_files(r.inventory)
                    row.plan = r.profile.migration_plan_status
            elif coin["kind"] in HOSTED_KINDS and coin.get("hosts"):
                scores = []
                for host in coin["hosts"]:
                    hp = HOST_PROFILES.get(host)
                    r = self.scan(hp) if hp in self.profiles else None
                    if r:
                        scores.append((host, r))
                if scores:
                    worst_host, worst = min(scores, key=lambda hr: hr[1].score.value)
                    row.coverage, row.hosts = "host", [h for h, _ in scores]
                    row.profile = worst.profile.id
                    row.score, row.grade = worst.score.value, worst.score.grade
                    row.plan = worst.profile.migration_plan_status
            rows.append(row)
        return rows


def write_index(rows: list[CoinRow], out: Path, snapshot: str) -> None:
    direct = [r for r in rows if r.coverage == "client"]
    hosted = [r for r in rows if r.coverage == "host"]
    lines = [
        "# PQ readiness: CoinGecko top 100",
        "",
        f"Registry snapshot: {snapshot}. Generated by `pqcouncil batch`.",
        "",
        f"- **Scanned directly (own client):** {len(direct)}",
        f"- **Covered through host chain only:** {len(hosted)} (issuer/admin keys not analysed yet)",
        f"- **Not covered yet:** {len(rows) - len(direct) - len(hosted)}",
        "",
        "Scores are a transparent heuristic (see `pqcouncil/scoring.py` and each chain report), "
        "not a security rating or investment advice. For hosted assets the score is the "
        "lowest of their covered host chains.",
        "",
        "## Chains scanned",
        "",
        "| Rank | Asset | Client | Score | Grade | Prod. files with Shor-broken crypto | Migration plan | Commit |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(direct, key=lambda r: r.rank):
        lines.append(
            f"| {r.rank} | {r.symbol} ({r.name}) | [{r.profile}](chains/{r.profile}.md) | {r.score} | {r.grade} | "
            f"{r.shor_files} | {r.plan} | `{(r.revision or '')[:10]}` |"
        )
    lines += [
        "",
        "## Assets covered through their host chain",
        "",
        "| Rank | Asset | Kind | Host chains | Weakest host | Score | Grade |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in sorted(hosted, key=lambda r: r.rank):
        lines.append(
            f"| {r.rank} | {r.symbol} ({r.name}) | {r.kind} | {', '.join(r.hosts)} | "
            f"[{r.profile}](chains/{r.profile}.md) | {r.score} | {r.grade} |"
        )
    lines += ["", "## Not covered yet", "", "| Rank | Asset | Kind | Note |", "|---|---|---|---|"]
    for r in sorted((r for r in rows if r.coverage == "none"), key=lambda r: r.rank):
        lines.append(f"| {r.rank} | {r.symbol} ({r.name}) | {r.kind} | {'classification to verify' if r.verify else ''} |")
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "index.json").write_text(json.dumps([r.__dict__ for r in rows], indent=2), encoding="utf-8")


def load_registry(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))
