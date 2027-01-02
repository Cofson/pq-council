"""Score history (docs/plan-2027.md, P4).

Every reviewed score lives in data/score-lock.json, and every change to that file is a reviewed pull request. The
history of a score is therefore the git history of that file: for each commit that changed a chain's score, record
the date, the old and new score, the score lines that changed and the commit subject as the reason.

Built at site build time from git. A shallow clone has no history; the builder then shows the current score as
the only entry instead of inventing one (publish.yml and batch.yml check out with fetch-depth: 0).
"""

from __future__ import annotations

import json
import subprocess
from dataclasses import asdict, dataclass, field
from pathlib import Path

LOCK = "data/score-lock.json"


@dataclass
class Change:
    date: str  # YYYY-MM-DD, commit date
    score: int
    previous: int | None  # None for the first reviewed score
    commit: str
    reason: str  # commit subject
    added: list[str] = field(default_factory=list)  # score lines that appeared, "label (+n)"
    removed: list[str] = field(default_factory=list)  # score lines that went away

    @property
    def delta(self) -> int | None:
        return None if self.previous is None else self.score - self.previous

    def to_dict(self) -> dict:
        return {**asdict(self), "delta": self.delta}


def _git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout


def _lines(entry: dict) -> set[str]:
    return {f"{label} ({'+' if pts >= 0 else ''}{pts})" for label, pts in entry.get("breakdown", []) if label != "baseline"}


def build(root: Path, path: str = LOCK) -> dict[str, list[Change]]:
    """Per lock key (profile or chain id), the list of score changes, oldest first. Empty when git has no history."""
    try:
        log = _git(root, "log", "--reverse", "--format=%H%x09%ad%x09%s", "--date=short", "--", path)
    except (OSError, subprocess.CalledProcessError):
        return {}
    history: dict[str, list[Change]] = {}
    last: dict[str, dict] = {}
    for line in log.splitlines():
        sha, date, subject = (line.split("\t", 2) + ["", ""])[:3]
        try:
            chains = json.loads(_git(root, "show", f"{sha}:{path}")).get("chains", {})
        except (subprocess.CalledProcessError, json.JSONDecodeError):
            continue
        for key, entry in chains.items():
            score = entry.get("score")
            if score is None:
                continue
            prev = last.get(key)
            if prev is not None and prev.get("score") == score:
                last[key] = entry
                continue
            before, after = (_lines(prev) if prev else set()), _lines(entry)
            history.setdefault(key, []).append(Change(
                date=date, score=score, previous=prev.get("score") if prev else None, commit=sha, reason=subject,
                added=sorted(after - before) if prev else [], removed=sorted(before - after) if prev else []))
            last[key] = entry
    return history


def is_shallow(root: Path) -> bool:
    try:
        return _git(root, "rev-parse", "--is-shallow-repository").strip() == "true"
    except (OSError, subprocess.CalledProcessError):
        return True
