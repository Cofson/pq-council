#!/usr/bin/env python3
"""Write the body of the pull request that a probe workflow opens for its snapshot branch.

The body tells the reviewer what changed against main and whether it is safe to merge:
score changes per institution, institutions that lost their score (a host stopped
answering), the two-run comparison when there is one, and the probe summary.

Usage: pr_report.py --lock data/x-score-lock.json [--compare report.md] [--summary report.md]
                    [--first-run-note] > body.md
"""
import argparse
import json
import subprocess
import sys

MAX = 60000  # GitHub's PR body limit is 65536 characters


def main_lock(path: str) -> dict:
    try:
        return json.loads(subprocess.check_output(["git", "show", f"origin/main:{path}"], stderr=subprocess.DEVNULL))
    except (subprocess.CalledProcessError, json.JSONDecodeError):
        return {}


def changes(old: dict, new: dict) -> tuple[list[str], list[str]]:
    before = {b["name"]: b for b in old.get("banks", [])}
    lines, lost = [], []
    for b in new.get("banks", []):
        p = before.get(b["name"])
        if p is None:
            lines.append(f"| {b['name']} | new | {b['score']} | {_hosts(b)} |")
            continue
        if p.get("score") is not None and b.get("score") is None:
            lost.append(b["name"])
        if p.get("score") != b.get("score") or p.get("hosts") != b.get("hosts"):
            lines.append(f"| {b['name']} | {p.get('score')} ({_hosts(p)}) | {b.get('score')} | {_hosts(b)} |")
    return lines, lost


def _hosts(b: dict) -> str:
    return ", ".join(f"{k} {v}" for k, v in (b.get("hosts") or {}).items()) or "no answer"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lock", required=True)
    ap.add_argument("--compare")
    ap.add_argument("--summary")
    ap.add_argument("--first-run-note", action="store_true")
    a = ap.parse_args()
    new = json.load(open(a.lock, encoding="utf-8"))
    old = main_lock(a.lock)
    lines, lost = changes(old, new)
    out = []
    if lost:
        out += ["> [!WARNING]", f"> **Do not merge without review:** {len(lost)} lost their score because no host answered "
                f"in this run: {', '.join(lost)}. Usually a host that flaps; run the workflow again instead.", ""]
    if not old:
        out += ["First snapshot for this group: there is nothing on main to compare with.", ""]
    out += ["## Changes against main", ""]
    if lines:
        out += ["| Institution | Before | Score now | Hosts now |", "|---|---|---|---|"] + lines
    elif old:
        out += ["No score or host-result changes. Merging only refreshes the probe dates."]
    out.append("")
    if a.compare:
        out += [open(a.compare, encoding="utf-8").read().strip(), ""]
    out += ["## Before you merge", "",
            "- If this is the first run after hosts were changed in the registry, merge it, then run the workflow again "
            "so the second run is compared with it.",
            "- If the comparison above shows hosts that disagree, or the warning above is shown, ask for a review instead of merging.",
            f"- The lock keeps `published: {str(new.get('published', False)).lower()}`.", ""]
    if a.summary:
        out += ["<details><summary>Probe summary</summary>", "", open(a.summary, encoding="utf-8").read().strip(), "", "</details>"]
    body = "\n".join(out)
    if len(body) > MAX:
        body = body[:MAX] + "\n\n(Truncated; see the reports on the branch.)"
    sys.stdout.write(body + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
