"""Reviewed scores, locked so that no score changes without someone noticing.

`data/score-lock.json` holds, for every scanned chain, the score and the breakdown lines that
were last reviewed by hand. Two checks keep it honest:

- static (unit tests, every PR): the lines that come from a profile (mitigations, migration plan)
  must match the lock, so editing a profile's plan or mitigations without updating the lock fails CI;
- full (weekly batch): every chain's computed breakdown is compared with the lock, and any change
  (new post-quantum code found, a Shor-broken path appearing in a scored layer, ...) is reported
  as a workflow warning and on the site until the lock is updated in a reviewed PR.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from pqcouncil.catalog import Profile
from pqcouncil.scoring import MITIGATION_CAP, PLAN_POINTS

LOCK_PATH = Path("data/score-lock.json")


def profile_lines(profile: Profile) -> list[list]:
    """Breakdown lines a profile contributes, independent of any scan (same rules as scoring.readiness)."""
    lines, total = [], 0
    for m in profile.mitigations:
        pts = min(m.points, MITIGATION_CAP - total)
        if pts <= 0:
            break
        lines.append([f"mitigation: {m.description}", pts])
        total += pts
    if PLAN_POINTS[profile.migration_plan_status]:
        lines.append([f"migration plan: {profile.migration_plan_status}", PLAN_POINTS[profile.migration_plan_status]])
    return lines


def build_lock(reports: Path, reviewed: str | None = None, notes: dict[str, str] | None = None) -> dict:
    """A lock from a batch's reports/chains/*.json."""
    chains = {}
    for f in sorted((reports / "chains").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        r = d["readiness"]
        chains[d["profile"]] = {"score": r["score"], "grade": r["grade"],
                                "breakdown": [list(x) for x in r["breakdown"]],
                                "note": (notes or {}).get(d["profile"], "")}
    return {"reviewed": reviewed or date.today().isoformat(), "chains": chains}


def load_lock(path: Path = LOCK_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def diff(lock: dict, reports: Path) -> list[dict]:
    """Chains whose computed score or breakdown differs from the lock, or that are new or missing."""
    out = []
    seen = set()
    for f in sorted((reports / "chains").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        pid, r = d["profile"], d["readiness"]
        seen.add(pid)
        locked = lock["chains"].get(pid)
        now = [list(x) for x in r["breakdown"]]
        if not locked:
            out.append({"profile": pid, "was": None, "now": r["score"], "change": "not in the lock"})
            continue
        if locked["breakdown"] != now:
            gone = [x[0] for x in locked["breakdown"] if x not in now]
            new = [x[0] for x in now if x not in locked["breakdown"]]
            parts = ([f"no longer: {', '.join(gone)}"] if gone else []) + ([f"now: {', '.join(new)}"] if new else [])
            out.append({"profile": pid, "was": locked["score"], "now": r["score"], "change": "; ".join(parts)})
    for pid in sorted(set(lock["chains"]) - seen):
        out.append({"profile": pid, "was": lock["chains"][pid]["score"], "now": None, "change": "not scanned in this run"})
    return out
