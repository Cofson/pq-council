"""Issuer Contract agent.

Token holders inherit their host chain's exposure, but most large tokens add a
second layer: privileged keys that can mint, upgrade, pause or freeze, and
signature paths (permit, EIP-3009) that accept an EOA's ECDSA signature. This
agent scans a token's Solidity sources for those features and for the levers
an issuer could use during a migration.

It reads source from a public repository, which may differ from the deployed
bytecode. Which keys actually hold each role is on-chain state and is not
checked here.
"""

from __future__ import annotations

import fnmatch
import re
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path

import yaml

CATEGORIES = ("admin", "signature", "pq-ready", "lever")
DEFAULT_EXCLUDES = ("*/test/*", "test/*", "*/tests/*", "*/mocks/*", "*/mock/*", "*/node_modules/*", "node_modules/*",
                    "lib/*", "*/lib/*", "script/*", "scripts/*", "*.t.sol", "*/flattened/*", "*/archive/*")


@dataclass(frozen=True)
class Feature:
    id: str
    category: str
    name: str
    patterns: tuple[re.Pattern, ...]


@dataclass
class FeatureHit:
    feature: str
    path: str
    lines: list[int] = field(default_factory=list)


@dataclass
class ContractScan:
    repo: str
    revision: str | None
    files: list[str]
    hits: list[FeatureHit]
    explorer: str = ""  # "<chain> <address>" when the source is an explorer-verified copy

    def has(self, feature_id: str) -> bool:
        return any(h.feature == feature_id for h in self.hits)

    def by_category(self, features: list[Feature], category: str) -> list[Feature]:
        return [f for f in features if f.category == category and self.has(f.id)]


def load_features() -> list[Feature]:
    data = yaml.safe_load(resources.files("pqcouncil.rules").joinpath("contract_features.yaml").read_text())
    out = []
    for f in data["features"]:
        if f["category"] not in CATEGORIES:
            raise ValueError(f"unknown category {f['category']!r} for feature {f['id']}")
        out.append(Feature(f["id"], f["category"], f["name"], tuple(re.compile(p) for p in f["patterns"])))
    return out


def glob_match(path: str, pattern: str) -> bool:
    """Path-aware glob: `*` stays within one directory, `**` crosses directories."""
    rx = ""
    i = 0
    while i < len(pattern):
        if pattern.startswith("**", i):
            rx += ".*"
            i += 2
        elif pattern[i] == "*":
            rx += "[^/]*"
            i += 1
        elif pattern[i] == "?":
            rx += "[^/]"
            i += 1
        else:
            rx += re.escape(pattern[i])
            i += 1
    return re.fullmatch(rx, path) is not None


def _strip_comment(line: str) -> str | None:
    s = line.strip()
    if s.startswith(("//", "/*", "*")):
        return None
    return line.split("//", 1)[0]


def scan_contracts(root: Path, include: list[str] | None = None, revision: str | None = None,
                   repo: str = "") -> ContractScan:
    features = load_features()
    files, hits = [], {}
    for path in sorted(root.rglob("*.sol")):
        rel = path.relative_to(root).as_posix()
        if include:
            if not any(glob_match(rel, g) for g in include):
                continue
        elif any(fnmatch.fnmatchcase(rel, g) for g in DEFAULT_EXCLUDES):
            continue
        files.append(rel)
        for n, raw in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
            line = _strip_comment(raw)
            if not line:
                continue
            for f in features:
                if any(p.search(line) for p in f.patterns):
                    hits.setdefault((f.id, rel), FeatureHit(f.id, rel)).lines.append(n)
    return ContractScan(repo=repo, revision=revision, files=files, hits=list(hits.values()))


def assess(scan: ContractScan) -> dict:
    """Plain-language verdicts derived from the features found."""
    features = load_features()
    admin = scan.by_category(features, "admin")
    sig = scan.by_category(features, "signature")
    pq = scan.by_category(features, "pq-ready")
    levers = scan.by_category(features, "lever")
    out = {
        "admin_keys": [f.name for f in admin],
        "signature_paths": [f.name for f in sig],
        "erc1271": bool(pq),
        "levers": [f.name for f in levers],
        "verdicts": [],
    }
    v = out["verdicts"]
    if admin:
        v.append(
            "Privileged roles exist (" + ", ".join(f.name.lower() for f in admin) + "). Where a role is held by an "
            "EOA or a multisig of EOAs (secp256k1), a quantum attacker who knows the holder's public key could use "
            "it to mint, upgrade, pause or freeze, depending on the role. Roles held by governance contracts move "
            "the exposure to whoever controls governance. Who holds each role is on-chain state, not checked here."
        )
    if sig and not pq:
        v.append(
            "Value can move on an off-chain ECDSA signature (permit / authorization / delegation), and only EOA "
            "signatures are accepted. These paths stay quantum-exposed even for holders who move to a PQ smart "
            "account, unless the contract adds ERC-1271 support or the paths are disabled."
        )
    elif sig and pq:
        v.append(
            "Signature-based paths also accept ERC-1271 smart-contract signatures, so holders using PQ-verifying "
            "smart accounts can keep using them; EOA signatures remain exposed."
        )
    if scan.has("upgradeable"):
        v.append("The implementation is upgradeable: the issuer can add PQ verification or disable ECDSA paths "
                 "without migrating balances, but the upgrade key itself must be protected first.")
    if scan.has("wipe-reissue") or (scan.has("freeze-blacklist") and scan.has("minter-roles")):
        v.append("Freeze plus wipe/reissue (or mint) powers give the issuer an emergency path: freeze addresses "
                 "whose keys are compromised and reissue balances to new owners.")
    if not admin and not scan.has("upgradeable"):
        v.append("No admin or upgrade path found: the contract is immutable, so its exposure is fixed and holders "
                 "can only protect themselves at the account level.")
    return out


def render(symbol: str, name: str, scan: ContractScan, include: list[str] | None) -> str:
    features = {f.id: f for f in load_features()}
    a = assess(scan)
    w = []
    w.append(f"# Issuer contract review: {name} ({symbol})\n")
    w.append(f"- **Source:** {scan.repo} at `{scan.revision or 'unknown'}`")
    w.append(f"- **Files reviewed:** {len(scan.files)}" + (f" (include: {', '.join(include)})" if include else ""))
    if scan.explorer:
        w.append(f"- **Caveat:** source verified on a block explorer for {scan.explorer} and copied into "
                 "`explorer-sources/` (see its `source.yaml`); the current role holders (on-chain state) are not "
                 "verified here.\n")
    else:
        w.append("- **Caveat:** source from a public repository; the deployed bytecode and the current role holders "
                 "(on-chain state) are not verified here.\n")
    w.append("## Assessment\n")
    for verdict in a["verdicts"]:
        w.append(f"- {verdict}")
    w.append("")
    w.append("## Features found\n")
    w.append("| Category | Feature | Locations |")
    w.append("|---|---|---|")
    for cat in CATEGORIES:
        for h in sorted((h for h in scan.hits if features[h.feature].category == cat),
                        key=lambda h: (h.feature, h.path)):
            lines = ", ".join(map(str, h.lines[:8])) + (" …" if len(h.lines) > 8 else "")
            w.append(f"| {cat} | {features[h.feature].name} | `{h.path}`: {lines} |")
    missing = [f.name for f in features.values() if not scan.has(f.id)]
    if missing:
        w.append("\n**Not found:** " + "; ".join(missing))
    return "\n".join(w) + "\n"
