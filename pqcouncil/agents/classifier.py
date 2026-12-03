"""Optional LLM classifier.

The deterministic scan knows *what* primitive is used and *where*. This agent
asks a model what the call site is *for*, which decides urgency: forging a
spend is not the same as decrypting recorded P2P traffic.

Only Shor-broken and review findings in non-test code are sent, grouped per
file, with a few lines of context around each hit. Nothing runs unless an
API key is configured.
"""

from __future__ import annotations

import json
import os
import urllib.request
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path

from pqcouncil.models import Finding, Inventory

PURPOSES = (
    "spending-authority",      # who may move funds / sign transactions
    "consensus-validation",    # block or vote validity, validator duties
    "key-management",          # generation, derivation, storage of keys
    "transport-encryption",    # p2p / rpc channel confidentiality
    "privacy",                 # stealth addresses, unlinkability
    "integrity-commitment",    # set hashes, commitments, proofs
    "test-or-tooling",         # not on a production path
    "other",
)

SYSTEM_PROMPT = f"""You classify cryptographic call sites in blockchain source code for a
post-quantum migration audit. For each finding you get the file path, the
primitive and code excerpts. Return ONLY a JSON array, one object per finding,
in the same order, with keys:
  "purpose": one of {list(PURPOSES)}
  "note": one sentence on what breaks if a quantum attacker can break this primitive here.
Be literal: judge only from the code shown. If unsure, use "other"."""

ModelFn = Callable[[str, str], str]


def anthropic_model(model: str | None = None, api_key: str | None = None) -> ModelFn:
    key = api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("ANTHROPIC_API_KEY is not set; the classifier is optional, run without --llm")
    model = model or os.environ.get("PQC_MODEL", "claude-sonnet-5-5")

    def call(system: str, user: str) -> str:
        body = json.dumps(
            {
                "model": model,
                "max_tokens": 2048,
                "system": system,
                "messages": [{"role": "user", "content": user}],
            }
        ).encode()
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=body,
            headers={
                "x-api-key": key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.load(resp)
        return "".join(block.get("text", "") for block in data.get("content", []))

    return call


def _excerpt(root: Path, finding: Finding, context: int = 3, max_hits: int = 4) -> str:
    lines = (root / finding.path).read_text(encoding="utf-8", errors="replace").splitlines()
    chunks = []
    for hit in [h for h in finding.hits if not h.comment][:max_hits]:
        lo, hi = max(0, hit.line - 1 - context), min(len(lines), hit.line + context)
        chunks.append("\n".join(f"{i + 1}: {lines[i]}" for i in range(lo, hi)))
    return "\n...\n".join(chunks)


def _parse(reply: str, n: int) -> list[dict]:
    start, end = reply.find("["), reply.rfind("]")
    if start < 0 or end < 0:
        raise ValueError("model reply contained no JSON array")
    items = json.loads(reply[start : end + 1])
    if not isinstance(items, list) or len(items) != n:
        raise ValueError(f"expected {n} items, got {len(items) if isinstance(items, list) else 'non-list'}")
    return items


def classify(inventory: Inventory, model: ModelFn, *, max_files: int = 25) -> int:
    """Annotate eligible findings in place. Returns the number classified."""
    root = Path(inventory.target)
    per_file: dict[str, list[Finding]] = defaultdict(list)
    for f in inventory.findings:
        if f.status in ("shor-broken", "review") and f.layer not in ("test", "bench", "example") and f.code_hits:
            per_file[f.path].append(f)

    done = 0
    for path in sorted(per_file, key=lambda p: -sum(f.code_hits for f in per_file[p]))[:max_files]:
        group = per_file[path]
        user = "\n\n".join(
            f"### Finding {i + 1}\nfile: {f.path}\nprimitive: {f.primitive}\nlayer: {f.layer}\n```\n{_excerpt(root, f)}\n```"
            for i, f in enumerate(group)
        )
        try:
            items = _parse(model(SYSTEM_PROMPT, user), len(group))
        except Exception as exc:  # one bad reply should not sink the run
            for f in group:
                f.classifier_note = f"classifier error: {exc}"
            continue
        for f, item in zip(group, items):
            purpose = item.get("purpose")
            f.purpose = purpose if purpose in PURPOSES else "other"
            f.classifier_note = str(item.get("note", ""))[:300]
            done += 1
    return done
