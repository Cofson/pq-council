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

from pqcouncil.agents import contracts as contract_agent
from pqcouncil.agents.inventory import git_revision, run_inventory
from pqcouncil.catalog import Profile, load_primitives, load_profiles, split_ref
from pqcouncil.documented import load_documented
from pqcouncil.scancache import ScanCache, key as cache_key
from pqcouncil.models import Inventory
from pqcouncil.report.markdown import render
from pqcouncil.scoring import Score, readiness

DOCUMENTED = load_documented()

# Host chain name used in the registry -> profiles that cover that chain. A
# chain with several clients (execution + consensus) is as ready as its weakest.
HOST_PROFILES = {
    "bitcoin": ("bitcoin-core",),
    "ethereum": ("go-ethereum", "reth", "lighthouse", "prysm"),
    "solana": ("agave", "firedancer"),
    "tron": ("java-tron",),
    "bnb": ("bsc",),
    "xrpl": ("rippled",),
    "arbitrum": ("nitro",),
    "polygon": ("polygon-pos",),
    "avalanche": ("avalanchego",),
    "stellar": ("stellar-core",),
    "near": ("nearcore",),
    "sui": ("sui",),
    "xdc": ("xdposchain",),
    "mantle": ("mantle",),
    # OP Stack chains run the same software; each has its own keys and admins.
    "optimism": ("op-stack",),
    "base": ("op-stack",),
    "worldchain": ("op-stack",),
    "xlayer": ("op-stack",),  # OP Stack since the 2025 migration; execution client is okx/xlayer-reth
    "whitechain": ("op-stack",),  # OP Stack L2 in custom gas token mode; the PoA L1 is legacy
    # Exchange-token chains.
    "morph": ("morph",),
    "kcc": ("kcc",),
    # Gate Layer: OP Stack per Gate's documentation, but its node software (gatelayer-node) is
    # published as binaries only, so the upstream OP Stack scan is a best case (M18).
    "gatelayer": ("op-stack",),
    # Provenance Blockchain (Cosmos SDK), host of Figure's tokenised loans (M66).
    "provenance": ("provenance",),
}
# Display names, and the top-100 coin whose page describes the host (if any).
HOST_NAMES = {
    "bitcoin": "Bitcoin", "ethereum": "Ethereum", "solana": "Solana", "tron": "TRON", "bnb": "BNB Chain",
    "xrpl": "XRP Ledger", "arbitrum": "Arbitrum", "polygon": "Polygon PoS", "avalanche": "Avalanche",
    "stellar": "Stellar", "near": "NEAR", "sui": "Sui", "xdc": "XDC Network", "mantle": "Mantle",
    "optimism": "OP Mainnet", "base": "Base", "worldchain": "World Chain", "xlayer": "X Layer", "whitechain": "Whitechain",
    "morph": "Morph", "kcc": "KCC", "gatelayer": "Gate Layer", "provenance": "Provenance",
}
HOST_COINS = {
    "bitcoin": "BTC", "ethereum": "ETH", "solana": "SOL", "tron": "TRX", "bnb": "BNB", "xrpl": "XRP",
    "arbitrum": "ARB", "polygon": "POL", "avalanche": "AVAX", "stellar": "XLM", "near": "NEAR", "sui": "SUI",
    "xdc": "XDC", "mantle": "MNT",
}
CHAIN_KINDS = {"client", "fork", "l2"}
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
    coverage: str  # "client", "host", "documented", "none"
    profile: str | None = None
    hosts: list[str] = field(default_factory=list)
    score: int | None = None
    grade: str | None = None
    revision: str | None = None
    shor_files: int | None = None
    plan: str | None = None
    verify: bool = False
    issuer: dict | None = None  # summary of the issuer contract review, when one ran


def _clone(repo: str, dest: Path) -> None:
    if (dest / ".git").exists():
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    url, commit = split_ref(repo)
    if not commit:
        subprocess.run(["git", "clone", "--quiet", "--depth", "1", url, str(dest)], check=True)
        return
    # A pinned commit: fetch just that commit (needs the full hash on GitHub).
    for args in (["init", "--quiet", str(dest)], ["-C", str(dest), "remote", "add", "origin", url],
                 ["-C", str(dest), "fetch", "--quiet", "--depth", "1", "origin", commit],
                 ["-C", str(dest), "checkout", "--quiet", "FETCH_HEAD"]):
        subprocess.run(["git", *args], check=True)


def _shor_files(inv: Inventory) -> int:
    return len(
        {
            f.path
            for f in inv.findings
            if f.status == "shor-broken" and f.code_hits and f.layer not in ("test", "bench", "example")
        }
    )


def _insert_before(doc: str, section: str, marker: str) -> str:
    if not section:
        return doc
    i = doc.find(marker)
    return doc + section if i < 0 else doc[:i] + section + doc[i:]


def _exposure_section(profile: Profile) -> str:
    """Published estimates of value behind already-revealed keys (rules/exposure.yaml)."""
    from pqcouncil.exposure import load_exposure, render_markdown_section

    return render_markdown_section(load_exposure().get(profile.chain))


def _playbook_section(profile: Profile, payload: dict) -> str:
    """Prior art from other chains for the problems this scan found (see docs/playbook.md)."""
    from pqcouncil.playbook import advice, chain_problems, load_playbook

    pb = load_playbook()
    problems = chain_problems(profile, payload)
    groups = advice(pb, set(problems), {profile.id})
    if not groups:
        return ""
    lines = ["", "## What other chains have done for the same problems", "",
             "Prior art matched by what this scan found; a pointer, not a recommendation. "
             "Trade-offs and primary sources are in the [playbook](../../docs/playbook.md).", ""]
    for tag, entries in groups:
        lines.append(f"- **{pb.problems[tag]}** (found in: {', '.join(sorted(problems[tag])[:3])})")
        for e in entries:
            lines.append(f"  - [{e.project}: {e.title}](../../docs/playbook.md#{e.id}) ({e.status_label.lower()})")
    return "\n".join(lines) + "\n"


KEY_HOLDERS = Path(__file__).resolve().parent.parent / "data" / "key-holders.json"
KEY_HOLDER_FILES = [KEY_HOLDERS.parent / n for n in ("key-holders.json", "key-holders-bnb.json", "key-holders-solana.json", "key-holders-tron.json")]


def load_key_holder_snapshots() -> list[dict]:
    import json

    return [json.loads(f.read_text(encoding="utf-8")) for f in KEY_HOLDER_FILES if f.exists()]


def _key_holders_section(symbol: str) -> str:
    """On-chain key-holder snapshots (data/key-holders*.json, written by `pqcouncil keyholders`)."""
    from pqcouncil.onchain import render_markdown_section

    return "".join(render_markdown_section(snap, symbol) for snap in load_key_holder_snapshots())


def _explorer_scan(rel: Path, include):
    """Scan an explorer-verified copy under explorer-sources/, after checking its recorded hashes."""
    import hashlib

    root = rel if rel.is_absolute() else Path(__file__).resolve().parent.parent / rel
    meta_path = root / "source.yaml"
    if not meta_path.exists():
        return None
    meta = yaml.safe_load(meta_path.read_text(encoding="utf-8"))
    for name, digest in (meta.get("files") or {}).items():
        f = root / name
        if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            return None
    scan = contract_agent.scan_contracts(root, include, f"{meta['address']} (retrieved {meta['retrieved']})",
                                         meta["explorer_url"])
    scan.explorer = f"{meta['chain']} {meta['address']}"
    return scan


def _inventory_job(dest: str, profile, primitives) -> Inventory:
    # Top-level so a process pool can pickle it.
    return run_inventory(Path(dest), profile=profile, primitives=primitives)


class Runner:
    def __init__(self, workdir: Path, out: Path, *, clone: bool = True, log=print, jobs: int = 1,
                 cache_dir: Path | None = None):
        self.workdir = workdir
        self.out = out
        self.clone = clone
        self.log = log
        self.jobs = max(1, jobs)
        self.profiles = {p.id: p for p in load_profiles()}
        self.primitives = load_primitives()
        self._cache: dict[str, ScanResult | None] = {}
        self.skipped: list[dict] = []  # what could not be fetched this run, for the freshness banner
        self.scan_cache = ScanCache(cache_dir) if cache_dir else None
        self._keys: dict[str, str | None] = {}

    def _key(self, profile_id: str) -> str | None:
        if self.scan_cache is None:
            return None
        if profile_id not in self._keys:
            self._keys[profile_id] = cache_key(self.profiles[profile_id], self.scan_cache.fingerprint)
        return self._keys[profile_id]

    def _from_cache(self, profile_id: str) -> bool:
        """Fill the result from the scan cache when nothing changed; True on a hit."""
        if self.scan_cache is None:
            return False
        inv = self.scan_cache.get(profile_id, self._key(profile_id))
        if inv is None:
            return False
        self.log(f"reused {profile_id} (unchanged)")
        self._finish(profile_id, inv)
        return True

    # -- fetching and scanning ------------------------------------------------

    def _checkouts(self, profile_id: str) -> list[tuple[str, Path]]:
        profile = self.profiles[profile_id]
        dest = self.workdir / profile_id
        if profile.repos:
            return [(url, dest / name) for name, url in profile.repos]
        return [(profile.repo, dest)] if profile.repo else []

    def _fetch(self, profile_id: str) -> bool:
        try:
            if self.clone:
                for url, dest in self._checkouts(profile_id):
                    _clone(url, dest)
            return True
        except subprocess.CalledProcessError as exc:
            self.log(f"skip {profile_id}: clone failed ({exc})")
            self.skipped.append({"what": profile_id, "reason": "clone failed"})
            return False

    def _finish(self, profile_id: str, inv: Inventory | None) -> ScanResult | None:
        result = None
        if inv is not None:
            profile = self.profiles[profile_id]
            result = ScanResult(profile, inv, readiness(inv, profile))
            self._write_chain_report(result)
            if self.scan_cache is not None:
                self.scan_cache.put(profile_id, self._key(profile_id), inv)
        self._cache[profile_id] = result
        return result

    def scan(self, profile_id: str) -> ScanResult | None:
        if profile_id in self._cache:
            return self._cache[profile_id]
        profile = self.profiles.get(profile_id)
        inv = None
        if profile and (profile.repo or profile.repos) and self._from_cache(profile_id):
            return self._cache[profile_id]
        if profile and (profile.repo or profile.repos) and self._fetch(profile_id):
            dest = self.workdir / profile_id
            if dest.exists():
                self.log(f"scanning {profile_id} ...")
                inv = run_inventory(dest, profile=profile, primitives=self.primitives)
            else:
                self.log(f"skip {profile_id}: no checkout at {dest}")
        return self._finish(profile_id, inv) if profile else self._cache.setdefault(profile_id, None)

    def needed_profiles(self, registry: dict, only: set[str] | None = None) -> list[str]:
        ids: list[str] = []
        for coin in registry["coins"]:
            if only and coin["symbol"] not in only:
                continue
            if coin["kind"] in CHAIN_KINDS:
                ids += coin.get("profiles") or ([coin["profile"]] if coin.get("profile") else [])
            elif coin["kind"] in HOSTED_KINDS:
                for host in coin.get("hosts") or []:
                    ids += HOST_PROFILES.get(host, ())
        return [p for p in dict.fromkeys(ids) if p in self.profiles]

    def prefetch(self, profile_ids: list[str]) -> None:
        """Clone in parallel threads, then scan in parallel processes. Fills the cache."""
        todo = [p for p in profile_ids if p not in self._cache and self._checkouts(p)]
        from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed

        if self.scan_cache is not None and todo:
            with ThreadPoolExecutor(self.jobs * 2) as pool:
                list(pool.map(self._key, todo))
            todo = [p for p in todo if not self._from_cache(p)]
        if self.jobs == 1 or len(todo) < 2:
            return

        with ThreadPoolExecutor(self.jobs * 2) as pool:
            ok = dict(zip(todo, pool.map(self._fetch, todo)))
        ready = [p for p in todo if ok[p] and (self.workdir / p).exists()]
        for p in todo:
            if p not in ready:
                self.log(f"skip {p}: no checkout")
                self._cache[p] = None
        with ProcessPoolExecutor(self.jobs) as pool:
            futs = {pool.submit(_inventory_job, str(self.workdir / p), self.profiles[p], self.primitives): p
                    for p in ready}
            for fut in as_completed(futs):
                p = futs[fut]
                self.log(f"scanned {p}")
                self._finish(p, fut.result())

    def scan_issuer(self, coin: dict) -> dict | None:
        spec = coin.get("contracts")
        if not spec:
            return None
        sources = spec if isinstance(spec, list) else [spec]
        merged = None
        for src in sources:
            if "explorer" in src:
                scan = _explorer_scan(Path(src["explorer"]), src.get("include"))
                if scan is None:
                    self.log(f"skip contracts {src['explorer']}: missing files or hash mismatch")
                    self.skipped.append({"what": coin["symbol"], "reason": "explorer source missing or hash mismatch"})
                    return None
                if merged is None:
                    merged = scan
                else:
                    merged.files += scan.files
                    merged.hits += scan.hits
                continue
            url = src["repo"]
            base, _ = split_ref(url)
            dest = self.workdir / "contracts" / base.rstrip("/").split("github.com/")[-1].replace("/", "_")
            try:
                if self.clone:
                    _clone(url, dest)
            except subprocess.CalledProcessError as exc:
                self.log(f"skip contracts {url}: clone failed ({exc})")
                self.skipped.append({"what": coin["symbol"], "reason": f"issuer contracts clone failed ({base})"})
                return None
            if not dest.exists():
                self.log(f"skip contracts {url}: no checkout at {dest}")
                return None
            scan = contract_agent.scan_contracts(dest, src.get("include"), git_revision(dest), base)
            if merged is None:
                merged = scan
            else:
                merged.files += scan.files
                merged.hits += scan.hits
                merged.repo += f", {url}"
                merged.revision = f"{merged.revision}, {scan.revision}"
        if merged is None:
            return None
        includes = [g for src in sources for g in src.get("include", [])]
        tokens = self.out / "tokens"
        tokens.mkdir(parents=True, exist_ok=True)
        (tokens / f"{coin['symbol']}.md").write_text(
            contract_agent.render(coin["symbol"], coin["name"], merged, includes or None)
            + _key_holders_section(coin["symbol"]),
            encoding="utf-8",
        )
        a = contract_agent.assess(merged)
        return {
            "admin_roles": len(a["admin_keys"]),
            "signature_paths": len(a["signature_paths"]),
            "erc1271": a["erc1271"],
            "upgradeable": merged.has("upgradeable"),
            "freeze": merged.has("freeze-blacklist"),
        }

    def _write_chain_report(self, r: ScanResult) -> None:
        chains = self.out / "chains"
        chains.mkdir(parents=True, exist_ok=True)
        payload = r.inventory.to_dict()
        md = _insert_before(render(r.inventory, self.primitives, r.profile, score=r.score),
                            _exposure_section(r.profile) + _playbook_section(r.profile, payload), "\n## Method and limits")
        (chains / f"{r.profile.id}.md").write_text(md, encoding="utf-8")
        payload["target"] = split_ref(r.profile.repo)[0]  # do not leak local paths
        payload["readiness"] = {"score": r.score.value, "grade": r.score.grade, "breakdown": r.score.breakdown}
        (chains / f"{r.profile.id}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def run(self, registry: dict, only: set[str] | None = None) -> list[CoinRow]:
        self.prefetch(self.needed_profiles(registry, only))
        rows = []
        for coin in registry["coins"]:
            sym = coin["symbol"]
            if only and sym not in only:
                continue
            row = CoinRow(
                rank=coin["rank"], symbol=sym, name=coin["name"], kind=coin["kind"], coverage="none",
                verify=bool(coin.get("verify")),
            )
            pids = coin.get("profiles") or ([coin["profile"]] if coin.get("profile") else [])
            covered = [pid for pid in pids if pid in self.profiles]
            if coin["kind"] in CHAIN_KINDS and covered:
                results = [(pid, self.scan(pid)) for pid in covered]
                results = [(pid, r) for pid, r in results if r]
                if results:
                    # Several clients (e.g. execution + consensus) form one chain:
                    # the chain is only as ready as its weakest client.
                    weakest = min(results, key=lambda pr: pr[1].score.value)[1]
                    row.coverage, row.profile = "client", "+".join(pid for pid, _ in results)
                    row.score, row.grade = weakest.score.value, weakest.score.grade
                    revs = []
                    for _, r in results:
                        inv = r.inventory
                        revs.append(inv.revision[:10] if inv.revision else
                                    "+".join(v[:7] for v in (inv.revisions or {}).values()))
                    row.revision = "+".join(revs) if len(revs) > 1 or "+" in revs[0] else revs[0]
                    row.shor_files = sum(_shor_files(r.inventory) for _, r in results)
                    row.plan = weakest.profile.migration_plan_status
            elif coin["kind"] in HOSTED_KINDS and coin.get("hosts"):
                scores = []
                for host in coin["hosts"]:
                    rs = [self.scan(hp) for hp in HOST_PROFILES.get(host, ()) if hp in self.profiles]
                    rs = [r for r in rs if r]
                    if rs:
                        scores.append((host, min(rs, key=lambda r: r.score.value)))
                if scores:
                    worst_host, worst = min(scores, key=lambda hr: hr[1].score.value)
                    row.coverage, row.hosts = "host", [h for h, _ in scores]
                    row.profile = worst.profile.id
                    row.score, row.grade = worst.score.value, worst.score.grade
                    row.plan = worst.profile.migration_plan_status
            if row.coverage == "none" and sym in DOCUMENTED:
                doc = DOCUMENTED[sym]
                row.coverage, row.score, row.plan = "documented", doc.score, doc.plan
                row.grade = Score(doc.score).grade
            if coin["kind"] in HOSTED_KINDS:
                row.issuer = self.scan_issuer(coin)
            rows.append(row)
        return rows


def write_index(rows: list[CoinRow], out: Path, snapshot: str) -> None:
    direct = [r for r in rows if r.coverage == "client"]
    hosted = [r for r in rows if r.coverage == "host"]
    documented = [r for r in rows if r.coverage == "documented"]
    lines = [
        "# PQ readiness: CoinGecko top 100",
        "",
        f"Registry snapshot: {snapshot}. Generated by `pqcouncil batch`.",
        "",
        f"- **Scanned directly (own client):** {len(direct)}",
        f"- **Covered through host chain:** {len(hosted)} "
        f"({sum(1 for r in hosted if r.issuer)} of them also have an issuer contract review)",
        f"- **Assessed from documentation (closed source):** {len(documented)}",
        f"- **Not covered yet:** {len(rows) - len(direct) - len(hosted) - len(documented)}",
        "",
        "Scores are a transparent heuristic (see `pqcouncil/scoring.py` and each chain report), "
        "not a security rating or investment advice. For hosted assets the score is the "
        "lowest of their covered host chains; issuer contract reviews are listed separately. "
        "Chains with several clients (e.g. Ethereum execution + consensus) take their weakest client's score.",
        "",
        "## Chains scanned",
        "",
        "| Rank | Asset | Client | Score | Grade | Prod. files with Shor-broken crypto | Migration plan | Commit |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(direct, key=lambda r: r.rank):
        lines.append(
            f"| {r.rank} | {r.symbol} ({r.name}) | {' + '.join(f'[{p}](chains/{p}.md)' for p in r.profile.split('+'))} | {r.score} | {r.grade} | "
            f"{r.shor_files} | {r.plan} | `{r.revision or ''}` |"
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
    issuers = [r for r in rows if r.issuer]
    if issuers:
        lines += [
            "",
            "## Issuer contract reviews",
            "",
            "Source-level review of the token contract (see each report for file:line evidence). "
            "Admin roles and ECDSA signature paths are additional quantum exposure on top of the host chain; "
            "ERC-1271 support, upgradeability and freeze powers are migration levers.",
            "",
            "| Rank | Asset | Admin roles | ECDSA signature paths | ERC-1271 | Upgradeable | Freeze | Report |",
            "|---|---|---|---|---|---|---|---|",
        ]
        yn = {True: "yes", False: "no"}
        for r in sorted(issuers, key=lambda r: r.rank):
            i = r.issuer
            lines.append(
                f"| {r.rank} | {r.symbol} ({r.name}) | {i['admin_roles']} | {i['signature_paths']} | {yn[i['erc1271']]} | "
                f"{yn[i['upgradeable']]} | {yn[i['freeze']]} | [tokens/{r.symbol}.md](tokens/{r.symbol}.md) |"
            )
    lines += ["", "## Assessed from documentation", "",
              "Node source code is not published, so these chains are scored from their own documentation with the "
              "same formula and no mitigation points (`pqcouncil/rules/documented_chains.yaml`).", "",
              "| Rank | Asset | Score | Grade | Migration plan |", "|---|---|---|---|---|"]
    for r in sorted(documented, key=lambda r: r.rank):
        lines.append(f"| {r.rank} | {r.symbol} ({r.name}) | {r.score} | {r.grade} | {r.plan} |")
    lines += ["", "## Not covered yet", "", "| Rank | Asset | Kind | Note |", "|---|---|---|---|"]
    for r in sorted((r for r in rows if r.coverage == "none"), key=lambda r: r.rank):
        lines.append(f"| {r.rank} | {r.symbol} ({r.name}) | {r.kind} | {'classification to verify' if r.verify else ''} |")
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "index.json").write_text(json.dumps([r.__dict__ for r in rows], indent=2), encoding="utf-8")


def load_registry(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def write_run(out: Path, started: str, finished: str, skipped: list[dict]) -> None:
    """reports/run.json: when this batch ran and what it could not fetch (read by the site)."""
    (out / "run.json").write_text(json.dumps({"started": started, "finished": finished, "skipped": skipped},
                                             indent=2), encoding="utf-8")
