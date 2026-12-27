"""Reuse a repository's scan result when nothing that affects it has changed.

A cached result is reused only when all of these match the previous run:
- the commit of every checkout (a pinned commit, or the remote HEAD from `git ls-remote`);
- the profile definition;
- a fingerprint of the scanner itself: the source of every pqcouncil module the scan step
  imports (starting from pqcouncil.agents.inventory, followed through all imports, relative
  ones included), every data file those modules name (for example rules/primitives.yaml),
  and the profile files.
Any change, or any commit that cannot be resolved, means a normal clone and scan.

Code that only reads scan results (scoring, the site, key holders, bridges, news) is not part
of the fingerprint, so changing it does not force a full rescan: the batch recomputes scores
and pages from the cached inventories on every run.
"""
from __future__ import annotations

import ast
import hashlib
import pickle
import re
import subprocess
from dataclasses import asdict
from pathlib import Path

from pqcouncil.catalog import Profile, split_ref

PACKAGE = Path(__file__).resolve().parent
SCAN_ENTRY = "pqcouncil.agents.inventory"


def _module_file(name: str) -> Path | None:
    rel = Path(*name.split(".")[1:]) if name != "pqcouncil" else Path()
    for p in (PACKAGE / rel.with_suffix(".py"), PACKAGE / rel / "__init__.py"):
        if p.is_file():
            return p
    return None


def scanner_files(entry: str = SCAN_ENTRY) -> list[Path]:
    """Source files of every pqcouncil module the scan step imports, plus the data files they name."""
    seen: dict[str, Path] = {}
    todo = [entry]
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        path = _module_file(name)
        if path is None:
            continue
        seen[name] = path
        package = name if path.name == "__init__.py" else name.rpartition(".")[0]
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom):
                if node.level:
                    base = package.split(".")
                    base = base[:len(base) - (node.level - 1)] if node.level > 1 else base
                    mod = ".".join(base + ([node.module] if node.module else []))
                else:
                    mod = node.module or ""
                if mod.startswith("pqcouncil"):
                    todo.append(mod)
                    todo.extend(f"{mod}.{a.name}" for a in node.names)
            elif isinstance(node, ast.Import):
                todo.extend(a.name for a in node.names if a.name.startswith("pqcouncil"))
    files = set(seen.values())
    for path in list(files):
        for data in re.findall(r"[\"']([\w./-]+\.(?:ya?ml|json))[\"']", path.read_text(encoding="utf-8")):
            for cand in (PACKAGE / "rules" / data, PACKAGE / data):
                if cand.is_file():
                    files.add(cand)
    files.update(p for p in (PACKAGE / "profiles").glob("*.yaml"))
    return sorted(files)


def code_fingerprint() -> str:
    h = hashlib.sha256()
    for p in scanner_files():
        h.update(str(p.relative_to(PACKAGE)).encode())
        h.update(p.read_bytes())
    return h.hexdigest()


def resolve(ref: str, timeout: int = 30) -> str | None:
    url, commit = split_ref(ref)
    if commit:
        return commit
    try:
        out = subprocess.run(["git", "ls-remote", url, "HEAD"], check=True, capture_output=True,
                             text=True, timeout=timeout).stdout.split()
    except (subprocess.SubprocessError, OSError):
        return None
    return out[0] if out else None


def refs(profile: Profile) -> list[str]:
    return [u for _, u in profile.repos] if profile.repos else ([profile.repo] if profile.repo else [])


def key(profile: Profile, fingerprint: str, resolver=resolve) -> str | None:
    commits = [resolver(r) for r in refs(profile)]
    if not commits or any(c is None for c in commits):
        return None
    payload = repr((fingerprint, sorted(asdict(profile).items(), key=lambda kv: kv[0]), commits))
    return hashlib.sha256(payload.encode()).hexdigest()


class ScanCache:
    def __init__(self, directory: Path):
        self.dir = directory
        self.dir.mkdir(parents=True, exist_ok=True)
        self.fingerprint = code_fingerprint()
        self.hits: list[str] = []

    def _path(self, profile_id: str) -> Path:
        return self.dir / f"{profile_id}.pkl"

    def get(self, profile_id: str, k: str | None):
        if not k or not self._path(profile_id).exists():
            return None
        try:
            stored = pickle.loads(self._path(profile_id).read_bytes())
        except Exception:
            return None
        if stored.get("key") != k:
            return None
        self.hits.append(profile_id)
        return stored["inventory"]

    def put(self, profile_id: str, k: str | None, inventory) -> None:
        if k and inventory is not None:
            self._path(profile_id).write_bytes(pickle.dumps({"key": k, "inventory": inventory}))
