"""Which version of a listed post-quantum library each chain's code uses (security track V3.2).

For every `used_by` entry in rules/pq_libraries.yaml that has `version_from`, read one file from the
repository at the commit the scanner uses (the pinned commit, or the current default branch) and
take the version from it:

- `go.mod` with `module`: the version go.mod resolves the module to (a replace wins);
- a `Cargo.toml`: the `version` in its `[package]` table (for vendored crates).

Then compare it with each advisory's fixed version. Only the file is fetched, through git with a
blob filter, so no API token is needed. A failed read is recorded, never guessed.
"""

from __future__ import annotations

import re
import subprocess
import tempfile
from datetime import date
from pathlib import Path
from typing import Callable

from pqcouncil.catalog import Profile, load_profiles
from pqcouncil.pins import gomod_version
from pqcouncil.scancache import resolve


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True, timeout=300).stdout


def fetch_at(repo: str, commit: str, path: str) -> str:
    """One file of `repo` at `commit`, without checking out anything else."""
    with tempfile.TemporaryDirectory() as d:
        _git("init", "--quiet", d)
        _git("-C", d, "fetch", "--quiet", "--depth", "1", "--filter=blob:none", repo, commit)
        _git("-C", d, "checkout", "--quiet", "FETCH_HEAD", "--", path)
        return (Path(d) / path).read_text(encoding="utf-8")


def cargo_package_version(text: str) -> str | None:
    """`version` from the [package] table of a Cargo.toml."""
    section = ""
    for raw in text.splitlines():
        line = raw.split("#")[0].strip()
        if line.startswith("["):
            section = line.strip("[] ")
        elif section == "package":
            m = re.fullmatch(r'version\s*=\s*"([^"]+)"', line)
            if m:
                return m.group(1)
    return None


def _parts(v: str) -> tuple[int, ...] | None:
    m = re.match(r"v?(\d+)\.(\d+)\.(\d+)", v or "")
    return tuple(int(x) for x in m.groups()) if m else None


def at_least(version: str, fixed: str) -> bool | None:
    """True if `version` >= `fixed` (semantic version), None if either cannot be compared."""
    a, b = _parts(version), _parts(fixed)
    return None if a is None or b is None else a >= b


def _repo_url(profile: Profile, name: str | None) -> str | None:
    repos = dict(profile.repos) if profile.repos else {}
    if name:
        return repos.get(name)
    return profile.repo or (next(iter(repos.values())) if repos else None)


def read_versions(libraries: list[dict], profiles: dict[str, Profile], *, today: date | None = None,
                  fetch: Callable[[str, str, str], str] = fetch_at,
                  resolver: Callable[[str], str | None] = resolve) -> dict:
    out: dict = {"read_at": str(today or date.today()), "libraries": {}}
    for lib in libraries:
        for use in lib.get("used_by") or []:
            vf = use.get("version_from")
            prof = profiles.get(use["profile"])
            if not vf or not prof:
                continue
            rec: dict = {"file": vf["file"]}
            ref = _repo_url(prof, vf.get("repo"))
            try:
                if not ref:
                    raise ValueError(f"no repository {vf.get('repo')!r} in profile {prof.id}")
                commit = resolver(ref)
                if not commit:
                    raise ValueError(f"could not resolve {ref}")
                url = ref.split("@")[0]
                rec.update(repo=url, commit=commit)
                text = fetch(url, commit, vf["file"])
                ver = gomod_version(text, vf["module"]) if vf.get("module") else cargo_package_version(text)
                if not ver:
                    raise ValueError(f"no version found in {vf['file']}")
                rec["version"] = ver
                rec["advisories"] = {a["id"]: at_least(ver, a["fixed"]) if a.get("fixed") else None
                                     for a in lib.get("advisories") or []}
            except (subprocess.SubprocessError, OSError, ValueError) as e:
                rec["error"] = str(e)[:300]
            out["libraries"].setdefault(lib["id"], {})[prof.id] = rec
    return out


def run() -> dict:
    from importlib import resources

    import yaml

    libs = yaml.safe_load(resources.files("pqcouncil.rules").joinpath("pq_libraries.yaml").read_text())["libraries"]
    return read_versions(libs, {p.id: p for p in load_profiles()})
