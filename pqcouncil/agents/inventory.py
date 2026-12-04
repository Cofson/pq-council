"""Crypto Inventory agent.

Walks a source tree and records every place a known cryptographic primitive is
used, tagged with its quantum status, protocol layer and (when a project
profile applies) the protocol component that owns the file.

This stage is deterministic on purpose: the same commit always yields the same
inventory, which makes it diffable in CI. Judgement calls (what a call site is
*for*) are left to the optional LLM classifier.
"""

from __future__ import annotations

import fnmatch
import os
import subprocess
from collections.abc import Iterable
from pathlib import Path

from pqcouncil.catalog import (
    Primitive,
    Profile,
    generic_layer,
    load_layers,
    load_primitives,
    load_profiles,
)
from pqcouncil.models import Finding, Hit, Inventory

# extension -> line-comment prefixes for that language
LANGUAGES: dict[str, tuple[str, ...]] = {
    ".c": ("//", "/*", "*"),
    ".h": ("//", "/*", "*"),
    ".cc": ("//", "/*", "*"),
    ".cpp": ("//", "/*", "*"),
    ".hpp": ("//", "/*", "*"),
    ".rs": ("//", "/*", "*"),
    ".go": ("//", "/*", "*"),
    ".sol": ("//", "/*", "*"),
    ".ts": ("//", "/*", "*"),
    ".js": ("//", "/*", "*"),
    ".java": ("//", "/*", "*"),
    ".kt": ("//", "/*", "*"),
    ".swift": ("//", "/*", "*"),
    ".scala": ("//", "/*", "*"),
    ".cs": ("//", "/*", "*"),
    ".move": ("//", "/*", "*"),
    ".hs": ("--", "{-"),
    ".py": ("#",),
}

DEFAULT_EXCLUDES = (
    ".git/*", "*/.git/*", ".github/*", "node_modules/*", "*/node_modules/*", "build/*", "target/*",
    "dist/*", "*/build/*", "*/target/*", "*.min.js",
    # Generated database of 4-byte function selectors (old go-ethereum forks); names such as
    # "Falcon()" are contract method names, not cryptography.
    "signer/fourbyte/4byte.go", "*/signer/fourbyte/4byte.go",
)

MAX_HITS_PER_FINDING = 50
NON_PRODUCTION_LAYERS = ("test", "bench", "example")
MAX_LINE_CHARS = 200


def _is_comment(line: str, prefixes: tuple[str, ...]) -> bool:
    s = line.lstrip()
    return any(s.startswith(p) for p in prefixes)


def iter_source_files(root: Path, excludes: Iterable[str] = ()) -> Iterable[tuple[Path, str]]:
    patterns = tuple(DEFAULT_EXCLUDES) + tuple(excludes)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d != ".git")
        for name in sorted(filenames):
            full = Path(dirpath) / name
            if full.suffix not in LANGUAGES:
                continue
            rel = full.relative_to(root).as_posix()
            if any(fnmatch.fnmatchcase(rel, p) for p in patterns):
                continue
            yield full, rel


def scan_file(
    full: Path, rel: str, primitives: list[Primitive]
) -> dict[str, list[Hit]]:
    prefixes = LANGUAGES[full.suffix]
    hits: dict[str, list[Hit]] = {}
    try:
        text = full.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return hits
    for lineno, line in enumerate(text.splitlines(), start=1):
        for prim in primitives:
            if prim.match(line):
                hits.setdefault(prim.id, []).append(
                    Hit(line=lineno, text=line.strip()[:MAX_LINE_CHARS], comment=_is_comment(line, prefixes))
                )
    return hits


def detect_profile(root: Path, profiles: list[Profile]) -> Profile | None:
    for p in profiles:
        if p.applies_to(root):
            return p
    return None


def git_revision(root: Path) -> str | None:
    """HEAD commit of `root`, but only when `root` is itself the top of a git checkout."""
    try:
        top = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True
        ).stdout.strip()
        if Path(top).resolve() != root.resolve():
            return None
        out = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
        )
        return out.stdout.strip() or None
    except (OSError, subprocess.CalledProcessError):
        return None


def run_inventory(
    root: Path,
    *,
    profile: Profile | None = None,
    auto_profile: bool = True,
    excludes: Iterable[str] = (),
    include_layers: set[str] | None = None,
    primitives: list[Primitive] | None = None,
) -> Inventory:
    root = root.resolve()
    primitives = primitives or load_primitives()
    by_id = {p.id: p for p in primitives}
    layers = load_layers()
    if profile is None and auto_profile:
        profile = detect_profile(root, load_profiles())

    if profile is not None:
        excludes = tuple(excludes) + profile.exclude
    findings: list[Finding] = []
    files = 0
    for full, rel in iter_source_files(root, excludes):
        files += 1
        file_hits = scan_file(full, rel, primitives)
        if not file_hits:
            continue
        component = profile.component_for(rel) if profile else None
        # Generic heuristics decide test/bench first, so a test under a profiled
        # directory is still reported as a test.
        layer = generic_layer(rel, layers)
        if component and layer not in NON_PRODUCTION_LAYERS:
            layer = component.layer
        if include_layers is not None and layer not in include_layers:
            continue
        for pid, hits in file_hits.items():
            findings.append(
                Finding(
                    path=rel,
                    primitive=pid,
                    status=by_id[pid].status,
                    layer=layer,
                    component=component.id if component else None,
                    hits=hits[:MAX_HITS_PER_FINDING],
                )
            )

    revision = git_revision(root)
    revisions = None
    if revision is None:
        subs = {d.name: git_revision(d) for d in sorted(root.iterdir()) if d.is_dir() and (d / ".git").exists()}
        revisions = {k: v for k, v in subs.items() if v} or None
    return Inventory(
        target=str(root),
        revision=revision,
        revisions=revisions,
        profile=profile.id if profile else None,
        files_scanned=files,
        findings=findings,
    )
