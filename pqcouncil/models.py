"""Result types produced by the agents."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class Hit:
    line: int
    text: str
    comment: bool  # True when the hit sits in a comment line (lower confidence)


@dataclass
class Finding:
    """All hits of one primitive in one file."""

    path: str
    primitive: str
    status: str
    layer: str
    component: str | None
    hits: list[Hit] = field(default_factory=list)
    # Filled in by the optional LLM classifier.
    purpose: str | None = None
    classifier_note: str | None = None

    @property
    def code_hits(self) -> int:
        return sum(1 for h in self.hits if not h.comment)

    @property
    def confidence(self) -> str:
        return "high" if self.code_hits else "low"


@dataclass
class Inventory:
    target: str
    revision: str | None
    profile: str | None
    files_scanned: int
    findings: list[Finding]
    revisions: dict[str, str] | None = None  # per checkout, for multi-repository projects

    def to_dict(self) -> dict:
        d = asdict(self)
        for f, fd in zip(self.findings, d["findings"]):
            fd["confidence"] = f.confidence
            fd["code_hits"] = f.code_hits
        return d
