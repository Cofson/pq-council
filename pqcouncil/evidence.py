"""Evidence levels (docs/plan-2027.md, P1).

A stage says where a project says it is; an evidence level says how strong the proof behind it is, from an
announcement up to post-quantum signatures used by default on mainnet, with the artifacts (specification, commit,
release, on-chain record) that prove it. Levels never change a score.

Chains with their own plan carry a reviewed entry in rules/evidence.yaml. Tokens take the weakest level among their
host chains. Anything without an entry gets a level derived from its stage, marked as derived, so a reader can tell
a reviewed level from a fallback.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache
from importlib import resources

import yaml

LEVELS = ["none", "announced", "specified", "in-code", "testnet", "mainnet-opt-in", "default"]
LABELS = {
    "none": "No public evidence",
    "announced": "Announced",
    "specified": "Specified",
    "in-code": "In code",
    "testnet": "On a test network",
    "mainnet-opt-in": "Mainnet, opt-in",
    "default": "Mainnet, default",
}
MEANING = {
    "none": "Nothing public points to a post-quantum migration.",
    "announced": "The project, or press about it, says it will migrate. Nothing is written down as a specification yet.",
    "specified": "A written specification exists (BIP, EIP, CIP, SIMD, BEP, NEP, CHIP or similar). No node code ships it.",
    "in-code": "Post-quantum code is merged or released in the node software, but no network uses it yet.",
    "testnet": "It runs on a public test network or devnet.",
    "mainnet-opt-in": "Users can choose it on mainnet today; the classical path stays the default.",
    "default": "Mainnet uses it by default for new accounts or transactions.",
}
SPEC_KINDS = {"bip", "eip", "cip", "simd", "bep", "nep", "chip", "spec"}
CODE_KINDS = {"commit", "pr", "release", "code"}
CHAIN_KINDS = {"tx", "contract"}
PROJECT_KINDS = {"docs", "announcement"}
KINDS = SPEC_KINDS | CODE_KINDS | CHAIN_KINDS | PROJECT_KINDS | {"press"}
KIND_LABELS = {**{k: k.upper() for k in SPEC_KINDS}, "spec": "Specification", "commit": "Commit", "pr": "Pull request",
               "release": "Release", "code": "Source code", "tx": "Transaction", "contract": "Contract",
               "docs": "Documentation", "announcement": "Announcement", "press": "Press"}
# A stage says less than a reviewed level; this is the most a stage alone can support.
FROM_STAGE = {"live": "mainnet-opt-in", "released": "in-code", "plan": "announced", "discussion": "announced",
              "none": "none"}


@dataclass
class Artifact:
    kind: str
    ref: str
    url: str

    def to_dict(self) -> dict:
        return {"kind": self.kind, "kind_label": KIND_LABELS.get(self.kind, self.kind), "ref": self.ref, "url": self.url}


@dataclass
class Evidence:
    level: str
    artifacts: list[Artifact] = field(default_factory=list)
    note: str = ""
    reviewed: str = ""
    derived: bool = False  # True when taken from the stage or from host chains, not from a reviewed entry
    via: str = ""  # for tokens: the host chain whose level this is

    @property
    def rank(self) -> int:
        return LEVELS.index(self.level)

    @property
    def label(self) -> str:
        return LABELS[self.level]

    def to_dict(self) -> dict:
        return {"level": self.level, "level_label": self.label, "level_rank": self.rank, "levels": LEVELS,
                "meaning": MEANING[self.level], "artifacts": [a.to_dict() for a in self.artifacts],
                "note": self.note or None, "reviewed": self.reviewed or None, "derived": self.derived,
                "via": self.via or None}


def problems(entry: dict) -> list[str]:
    """What is wrong with one entry of rules/evidence.yaml; empty when it follows the rules."""
    level, arts = entry.get("level"), entry.get("artifacts") or []
    if level not in LEVELS:
        return [f"unknown level {level!r}"]
    out = [f"unknown artifact kind {a.get('kind')!r}" for a in arts if a.get("kind") not in KINDS]
    out += [f"artifact without https url: {a.get('ref')!r}" for a in arts if not str(a.get("url", "")).startswith("https://")]
    out += [f"artifact without ref: {a.get('url')!r}" for a in arts if not a.get("ref")]
    kinds = {a.get("kind") for a in arts}
    rank = LEVELS.index(level)
    if rank >= 1 and not arts:
        out.append(f"{level} needs at least one artifact")
    if rank > 1 and kinds and kinds <= {"press"}:
        out.append("press reports alone support announced at most")
    if rank >= LEVELS.index("specified") and not kinds & (SPEC_KINDS | CODE_KINDS | CHAIN_KINDS | {"docs"}):
        out.append(f"{level} needs a specification, code, an on-chain record or the project's documentation")
    strong = CODE_KINDS | CHAIN_KINDS | ({"docs"} if entry.get("closed") else set())
    if rank >= LEVELS.index("in-code") and not kinds & strong:
        out.append(f"{level} needs code or an on-chain record" + ("" if entry.get("closed") else
                                                                    " (documentation is enough only for closed chains)"))
    return out


@lru_cache(maxsize=1)
def load_rules() -> dict:
    return yaml.safe_load(resources.files("pqcouncil.rules").joinpath("evidence.yaml").read_text(encoding="utf-8"))


def reviewed_entry(symbol: str, rules: dict | None = None) -> Evidence | None:
    rules = rules if rules is not None else load_rules()
    e = (rules.get("chains") or {}).get(symbol)
    if not e:
        return None
    return Evidence(level=e["level"], note=" ".join(str(e.get("note") or "").split()),
                    reviewed=str(e.get("reviewed") or rules.get("reviewed") or ""),
                    artifacts=[Artifact(a["kind"], a["ref"], a["url"]) for a in e.get("artifacts") or []])


def from_stage(stage: str, source: str = "") -> Evidence | None:
    if stage not in FROM_STAGE:
        return None  # not covered: no level
    level = FROM_STAGE[stage]
    arts = [Artifact("announcement", "Plan source", source)] if source and level != "none" else []
    return Evidence(level=level, artifacts=arts, derived=True,
                    note="Derived from the stage; this asset has no reviewed evidence entry yet.")


def weakest(candidates: list[tuple[str, Evidence]]) -> Evidence | None:
    """For tokens: the weakest level among the host chains, named by that host."""
    if not candidates:
        return None
    name, ev = min(candidates, key=lambda c: c[1].rank)
    return Evidence(level=ev.level, artifacts=list(ev.artifacts), reviewed=ev.reviewed, derived=True, via=name,
                    note=f"Follows {name}, its host chain with the weakest evidence.")
