"""PQ readiness score.

A transparent heuristic, not a security rating. Each line of the breakdown
says where its points come from, so a reader can disagree with a weight and
recompute. Scores are only comparable between projects scanned with the same
catalogue version.

  start 100
  - exposure: -60 if Shor-broken crypto authorises spends or consensus
    (consensus or wallet layer), -5 if it protects node integrity (state
    commitments); transport and plumbing layers are reported, not scored
  + PQ primitives already present in production code
  + mitigations declared in the profile (key rotation, hash-hidden keys, ...)
  + migration plan maturity (discussion < proposal < scheduled < activated)
  clamp to 0..100
"""

from __future__ import annotations

from dataclasses import dataclass, field

from pqcouncil.catalog import Profile
from pqcouncil.models import Inventory

# Only layers where a break gives an attacker authority (spending, consensus,
# state integrity, release integrity) are scored. Transport encryption is
# reported but not scored: a chain without P2P encryption would otherwise
# score better than one with classical encryption. Plumbing layers (rpc-api,
# core-crypto, other) mirror the scored ones and would double-count.
# Exposure is scored by what an attacker gains, not by how a profile happens
# to name its layers: any Shor-broken crypto that authorises spends or
# consensus (consensus or wallet layer) costs the same fixed amount, so a
# profile that maps fewer wallet paths cannot score better. Transport,
# release signing and plumbing layers are reported, not scored.
AUTHORITY_LAYERS = {"consensus", "wallet"}
AUTHORITY_WEIGHT = 60
LAYER_WEIGHTS = {"node-integrity": 5}
IGNORED_LAYERS = {"test", "bench", "example", "vendored-crypto-library"}
PQ_PRESENT_POINTS = 10
MITIGATION_CAP = 20
PLAN_POINTS = {"none": 0, "discussion": 3, "proposal": 8, "scheduled": 15, "activated": 25}


@dataclass
class Score:
    value: int
    breakdown: list[tuple[str, int]] = field(default_factory=list)

    @property
    def grade(self) -> str:
        v = self.value
        return "A" if v >= 80 else "B" if v >= 60 else "C" if v >= 40 else "D" if v >= 20 else "E"


def readiness(inv: Inventory, profile: Profile | None) -> Score:
    lines: list[tuple[str, int]] = [("baseline", 100)]
    shor = [f for f in inv.findings if f.status == "shor-broken" and f.code_hits and f.layer not in IGNORED_LAYERS]
    if any(f.layer in AUTHORITY_LAYERS for f in shor):
        lines.append(("Shor-broken crypto authorises spends or consensus", -AUTHORITY_WEIGHT))
    for layer in sorted({f.layer for f in shor if f.layer in LAYER_WEIGHTS}):
        lines.append((f"Shor-broken crypto in {layer}", -LAYER_WEIGHTS[layer]))

    if any(f.status == "pq" and f.code_hits and f.layer not in IGNORED_LAYERS for f in inv.findings):
        lines.append(("post-quantum primitives present in production code", PQ_PRESENT_POINTS))

    if profile:
        mit_total = 0
        for m in profile.mitigations:
            pts = min(m.points, MITIGATION_CAP - mit_total)
            if pts <= 0:
                break
            lines.append((f"mitigation: {m.description}", pts))
            mit_total += pts
        plan_pts = PLAN_POINTS[profile.migration_plan_status]
        if plan_pts:
            lines.append((f"migration plan: {profile.migration_plan_status}", plan_pts))

    value = max(0, min(100, sum(p for _, p in lines)))
    return Score(value=value, breakdown=lines)
