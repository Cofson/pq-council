"""Check pinned repositories against what the chains actually run (rules/pins.yaml).

A profile or registry entry can scan a repository at a fixed commit (`url@commit`), for example
the Cosmos SDK fork a chain's go.mod replaces the upstream module with. Pins go stale silently,
so each one names how to check it:

- gomod: read the parent repository's go.mod and compare the commit (or tag) it names for the module;
- head: compare with the repository's default branch, as a prompt to re-review.

Every pin also has a `reviewed` date; one older than `review_days` is reported too.
"""

from __future__ import annotations

import re
import subprocess
import tempfile
from dataclasses import asdict, dataclass
from datetime import date
from importlib import resources
from pathlib import Path
from typing import Callable

import yaml

from pqcouncil.catalog import load_profiles, split_ref

PSEUDO = re.compile(r"[-.](\d{14})-([0-9a-f]{12})$")


@dataclass
class PinStatus:
    where: str
    name: str
    repo: str
    commit: str
    reviewed: str
    check: str
    state: str  # ok | drift (source names another commit) | review (past review age) | error
    detail: str = ""


def load_pins(path: Path | None = None) -> dict:
    text = (path.read_text(encoding="utf-8") if path else
            resources.files("pqcouncil.rules").joinpath("pins.yaml").read_text(encoding="utf-8"))
    return yaml.safe_load(text) or {}


def pinned_refs(registry: dict | None = None) -> set[tuple[str, str, str]]:
    """(where, repo, commit) for every pinned ref in the profiles and, if given, the registry."""
    out = set()
    for p in load_profiles():
        for _, url in list(p.repos or ()) + ([("", p.repo)] if p.repo else []):
            repo, commit = split_ref(url)
            if commit:
                out.add((p.id, repo, commit))
    for coin in (registry or {}).get("coins", []):
        repo, commit = split_ref(((coin.get("contracts") or {}).get("repo")) or "")
        if commit:
            out.add((coin["symbol"], repo, commit))
    return out


def gomod_version(text: str, module: str) -> str | None:
    """The version go.mod resolves `module` to: a replace target wins over a require line."""
    req = None
    for raw in text.splitlines():
        line = raw.split("//")[0].strip().removeprefix("replace ").removeprefix("require ").strip()
        if "=>" in line:
            left, right = (x.split() for x in line.split("=>", 1))
            if left and left[0] == module and len(right) >= 2:
                return right[1]
        else:
            parts = line.split()
            if len(parts) >= 2 and parts[0] == module:
                req = parts[1]
    return req


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True, timeout=300).stdout


def ls_remote(repo: str, ref: str) -> str | None:
    """Commit a ref points to (annotated tags dereferenced)."""
    lines = [ln.split("\t") for ln in _git("ls-remote", repo, ref, ref + "^{}").splitlines() if "\t" in ln]
    deref = [c for c, r in lines if r.endswith("^{}")]
    return (deref or [c for c, _ in lines] or [None])[0]


def fetch_file(repo: str, path: str, ref: str | None = None) -> str:
    """One file from a repository's default branch (or a tag/branch `ref`), through git (no API token needed)."""
    with tempfile.TemporaryDirectory() as d:
        branch = ("--branch", ref) if ref else ()
        _git("clone", "--quiet", "--depth", "1", "--filter=blob:none", "--no-checkout", *branch, repo, d)
        _git("-C", d, "checkout", "--quiet", "HEAD", "--", path)
        return (Path(d) / path).read_text(encoding="utf-8")


def check_pin(pin: dict, today: date, review_days: int, *, fetch: Callable[[str, str], str] = fetch_file,
              remote: Callable[[str, str], str | None] = ls_remote) -> PinStatus:
    st = PinStatus(pin["where"], pin["name"], pin["repo"], pin["commit"], str(pin["reviewed"]), pin["check"], "ok")
    try:
        if pin["check"] == "gomod":
            # parent_ref: compare against the parent's released tag (what the chain runs), not its default branch.
            ref = pin.get("parent_ref")
            text = fetch(pin["parent"], pin["file"], ref) if ref else fetch(pin["parent"], pin["file"])
            ver = gomod_version(text, pin["module"])
            if not ver:
                st.state, st.detail = "error", f"{pin['module']} not found in {pin['file']}"
            else:
                m = PSEUDO.search(ver)
                want = m.group(2) if m else remote(pin["repo"], f"refs/tags/{ver}")
                if not want:
                    st.state, st.detail = "error", f"tag {ver} not found in {pin['repo']}"
                elif not pin["commit"].startswith(want) and not want.startswith(pin["commit"]):
                    at = f"{pin['file']} at {ref}" if ref else pin["file"]
                    st.state, st.detail = "drift", f"{at} now names {ver} ({want[:12]}), pin is {pin['commit'][:12]}"
        elif pin["check"] == "head":
            head = remote(pin["repo"], "HEAD")
            if head and head != pin["commit"]:  # expected to move; informational until the review age
                st.detail = f"default branch has moved on to {head[:12]}"
    except (subprocess.SubprocessError, OSError, KeyError) as e:
        st.state, st.detail = "error", f"check failed: {e}"
    age = (today - date.fromisoformat(str(pin["reviewed"]))).days
    if age > review_days and st.state == "ok":
        st.state = "review"
        st.detail = "; ".join(x for x in (f"last reviewed {age} days ago (policy: every {review_days})", st.detail) if x)
    return st


def check_all(pins: dict | None = None, today: date | None = None, **kw) -> list[PinStatus]:
    pins = pins or load_pins()
    return [check_pin(p, today or date.today(), int(pins.get("review_days", 120)), **kw) for p in pins.get("pins", [])]


def to_json(statuses: list[PinStatus]) -> list[dict]:
    return [asdict(s) for s in statuses]
