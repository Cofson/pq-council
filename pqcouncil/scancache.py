"""Reuse a repository's scan result when nothing that affects it has changed.

A cached result is reused only when all of these match the previous run:
- the commit of every checkout (a pinned commit, or the remote HEAD from `git ls-remote`);
- the profile definition;
- a fingerprint of the scanner itself: every file in the pqcouncil package (code, rules,
  profiles, primitives).
Any change, or any commit that cannot be resolved, means a normal clone and scan.
"""
from __future__ import annotations

import hashlib
import pickle
import subprocess
from dataclasses import asdict
from pathlib import Path

from pqcouncil.catalog import Profile, split_ref

PACKAGE = Path(__file__).resolve().parent


def code_fingerprint() -> str:
    h = hashlib.sha256()
    for p in sorted(PACKAGE.rglob("*")):
        if p.is_file() and p.suffix in {".py", ".yaml", ".yml", ".json"} and "__pycache__" not in p.parts:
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
