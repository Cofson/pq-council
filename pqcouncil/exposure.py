"""Published estimates of value behind already-revealed public keys.

PQ Council does not measure on-chain exposure itself. rules/exposure.yaml
copies figures from published research, each with its scope, data date and
source, so readers can see why estimates differ.
"""

from __future__ import annotations

from dataclasses import dataclass
from importlib import resources
from pathlib import Path

import yaml

SOURCE_KINDS = {"paper", "report", "docs"}


@dataclass(frozen=True)
class Estimate:
    figure: str
    scope: str
    data: str
    source_title: str
    source_url: str
    source_kind: str


@dataclass(frozen=True)
class ChainExposure:
    chain: str
    summary: str
    estimates: tuple[Estimate, ...]


def load_exposure(path: Path | None = None) -> dict[str, ChainExposure]:
    text = (path.read_text(encoding="utf-8") if path else
            resources.files("pqcouncil.rules").joinpath("exposure.yaml").read_text(encoding="utf-8"))
    raw = yaml.safe_load(text) or {}
    out: dict[str, ChainExposure] = {}
    for c in raw.get("chains", []):
        chain = c["chain"]
        if chain in out:
            raise ValueError(f"exposure.yaml: duplicate chain {chain}")
        ests = []
        for e in c.get("estimates", []):
            src = e.get("source") or {}
            if not src.get("url", "").startswith("https://"):
                raise ValueError(f"exposure.yaml: {chain}: every estimate needs an https source url")
            if src.get("kind") not in SOURCE_KINDS:
                raise ValueError(f"exposure.yaml: {chain}: source kind must be one of {sorted(SOURCE_KINDS)}")
            for f in ("figure", "scope", "data"):
                if not str(e.get(f, "")).strip():
                    raise ValueError(f"exposure.yaml: {chain}: estimate is missing {f}")
            ests.append(Estimate(str(e["figure"]), " ".join(str(e["scope"]).split()), str(e["data"]),
                                 src["title"], src["url"], src["kind"]))
        if not ests:
            raise ValueError(f"exposure.yaml: {chain}: at least one estimate is required")
        out[chain] = ChainExposure(chain, " ".join(str(c["summary"]).split()), tuple(ests))
    return out


def render_markdown_section(exp: ChainExposure | None) -> str:
    """Section for a chain report, inserted before 'Method and limits'."""
    if exp is None:
        return ""
    lines = ["", "## Value behind already-revealed keys", "",
             exp.summary, "",
             "Published estimates (PQ Council does not measure this; scopes differ, so the numbers do too):", "",
             "| Estimate | What is counted | Data | Source |", "|---|---|---|---|"]
    for e in exp.estimates:
        lines.append(f"| {e.figure} | {e.scope} | {e.data} | [{e.source_title}]({e.source_url}) |")
    return "\n".join(lines) + "\n"
