"""Assessments of closed-source chains from their own documentation (no code scan possible)."""
from __future__ import annotations

from dataclasses import dataclass, field
from importlib import resources

import yaml

from pqcouncil.scoring import PLAN_POINTS

BASELINE = 100
SHOR_PENALTY = 60


@dataclass
class Documented:
    symbol: str
    project: str
    signatures: str
    shor_broken: bool
    plan: str
    plan_note: str
    searched: str = ""
    sources: list[dict] = field(default_factory=list)

    @property
    def breakdown(self) -> list[tuple[str, int]]:
        lines = [("baseline", BASELINE)]
        if self.shor_broken:
            lines.append(("Shor-broken crypto authorises spends or consensus (from documentation)", -SHOR_PENALTY))
        if PLAN_POINTS[self.plan]:
            lines.append((f"migration plan: {self.plan}", PLAN_POINTS[self.plan]))
        return lines

    @property
    def score(self) -> int:
        return sum(p for _, p in self.breakdown)


def load_documented() -> dict[str, Documented]:
    raw = yaml.safe_load(resources.files("pqcouncil.rules").joinpath("documented_chains.yaml").read_text(encoding="utf-8"))
    out = {}
    for c in raw["chains"]:
        if c["plan"] not in PLAN_POINTS:
            raise ValueError(f"{c['symbol']}: unknown plan stage {c['plan']}")
        out[c["symbol"]] = Documented(**{k: c[k] for k in Documented.__dataclass_fields__ if k in c})
    return out


def reviewed() -> str:
    raw = yaml.safe_load(resources.files("pqcouncil.rules").joinpath("documented_chains.yaml").read_text(encoding="utf-8"))
    return str(raw.get("reviewed", ""))
