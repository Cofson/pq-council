"""Render an Inventory as a Markdown report."""

from __future__ import annotations

from collections import Counter, defaultdict

from pqcouncil.catalog import STATUS_ORDER, Primitive, Profile
from pqcouncil.models import Finding, Inventory
from pqcouncil.scoring import Score, readiness

NON_PRODUCTION = {"test", "bench", "example"}

# Migration priority: what an attacker gains decides the order call sites are listed in.
LAYER_PRIORITY = ["consensus", "wallet", "p2p-transport", "node-integrity", "rpc-api", "core-crypto", "other",
                  "vendored-crypto-library"]
MAX_LINES_SHOWN = 12

STATUS_LABEL = {
    "shor-broken": "🔴 Shor-broken",
    "review": "🟠 Needs review",
    "grover-weakened": "🟡 Grover-weakened",
    "quantum-safe": "🟢 Quantum-safe",
    "pq": "🔵 Post-quantum",
    "non-security": "⚪ Non-security",
}


def _prod(findings: list[Finding]) -> list[Finding]:
    return [f for f in findings if f.layer not in NON_PRODUCTION]


def _md(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def render(
    inv: Inventory,
    primitives: list[Primitive],
    profile: Profile | None,
    *,
    detail_limit: int = 40,
    score: Score | None = None,
) -> str:
    by_id = {p.id: p for p in primitives}
    prod = _prod(inv.findings)
    out: list[str] = []
    w = out.append

    title = profile.project if profile else inv.target
    w(f"# Post-quantum crypto inventory: {title}\n")
    if inv.revisions:
        w("- **Revisions:** " + ", ".join(f"{name} `{rev}`" for name, rev in inv.revisions.items()))
    else:
        w(f"- **Revision:** `{inv.revision or 'unknown'}`")
    w(f"- **Profile:** {inv.profile or 'none (generic heuristics only)'}")
    w(f"- **Source files scanned:** {inv.files_scanned}")
    w(f"- **Findings:** {len(inv.findings)} total, {len(prod)} outside tests/benchmarks\n")

    # ---------------------------------------------------------------- summary
    w("## Summary\n")
    w("Counts exclude tests, benchmarks and examples. *Code hits* ignore matches inside comments.\n")
    w("| Status | Primitives | Files | Code hits |")
    w("|---|---|---|---|")
    for status in STATUS_ORDER:
        fs = [f for f in prod if f.status == status]
        if not fs:
            continue
        prims = sorted({f.primitive for f in fs})
        w(
            f"| {STATUS_LABEL[status]} | {len(prims)} | {len({f.path for f in fs})} | "
            f"{sum(f.code_hits for f in fs)} |"
        )
    w("")

    # ---------------------------------------------------------------- readiness
    score = score or readiness(inv, profile)
    w(f"## PQ readiness: {score.value}/100 (grade {score.grade})\n")
    w("Heuristic, explained line by line; see `pqcouncil/scoring.py` for the weights.\n")
    w("| Factor | Points |")
    w("|---|---|")
    for label, pts in score.breakdown:
        w(f"| {_md(label)} | {pts:+d} |" if label != "baseline" else f"| {label} | {pts} |")
    if profile and profile.migration_plan_url:
        w(f"\nMigration plan reference: {profile.migration_plan_url}")
    w("")

    # ---------------------------------------------------------------- components
    if profile:
        comp_findings: dict[str, list[Finding]] = defaultdict(list)
        for f in prod:
            if f.component:
                comp_findings[f.component].append(f)
        w("## Exposure by protocol component\n")
        w("| Component | Layer | Quantum-vulnerable primitives | Files | Impact | Migration path |")
        w("|---|---|---|---|---|---|")
        for c in profile.components:
            fs = comp_findings.get(c.id, [])
            vuln = sorted({by_id[f.primitive].name for f in fs if f.status in ("shor-broken", "review")})
            files = len({f.path for f in fs})
            w(
                f"| **{_md(c.name)}** | {c.layer} | {_md(', '.join(vuln) or '—')} | {files} | "
                f"{_md(c.impact)} | {_md(c.migration)} |"
            )
        w("")

        actions = []
        for c in profile.components:
            if any(f.status == "shor-broken" for f in comp_findings.get(c.id, [])):
                actions.extend(c.user_actions)
        if actions:
            w("## What users can do now\n")
            for a in dict.fromkeys(actions):
                w(f"- {a}")
            w("")

    # ---------------------------------------------------------------- primitives
    w("## Primitives found\n")
    w("| Primitive | Status | Use | Files | Code hits | Post-quantum replacement |")
    w("|---|---|---|---|---|---|")
    counts: dict[str, list[Finding]] = defaultdict(list)
    for f in prod:
        counts[f.primitive].append(f)
    for pid in sorted(counts, key=lambda p: (STATUS_ORDER.index(by_id[p].status), -sum(f.code_hits for f in counts[p]))):
        p = by_id[pid]
        fs = counts[pid]
        w(
            f"| {_md(p.name)} | {STATUS_LABEL[p.status]} | {p.use} | {len({f.path for f in fs})} | "
            f"{sum(f.code_hits for f in fs)} | {_md(', '.join(p.replacement) or '—')} |"
        )
    w("")
    notes = [(by_id[pid].name, by_id[pid].note) for pid in counts if by_id[pid].note]
    if notes:
        w("**Notes**\n")
        for name, note in notes:
            w(f"- *{name}:* {note}")
        w("")

    # ---------------------------------------------------------------- layers
    w("## Quantum-vulnerable code by layer\n")
    layer_counter: Counter[str] = Counter()
    for f in inv.findings:
        if f.status == "shor-broken":
            layer_counter[f.layer] += f.code_hits
    w("| Layer | Code hits |")
    w("|---|---|")
    for layer, n in layer_counter.most_common():
        w(f"| {layer} | {n} |")
    w("")

    # ---------------------------------------------------------------- details
    vuln = sorted(
        (f for f in prod if f.status in ("shor-broken", "review") and f.code_hits),
        key=lambda f: (
            LAYER_PRIORITY.index(f.layer) if f.layer in LAYER_PRIORITY else len(LAYER_PRIORITY),
            -f.code_hits,
            f.path,
        ),
    )
    w(f"## Call sites to migrate (top {min(detail_limit, len(vuln))} of {len(vuln)}, by layer priority)\n")
    for f in vuln[:detail_limit]:
        code_lines = [str(h.line) for h in f.hits if not h.comment]
        lines = ", ".join(code_lines[:MAX_LINES_SHOWN]) + (" …" if len(code_lines) > MAX_LINES_SHOWN else "")
        extra = ""
        if f.purpose:
            extra = f" — *{f.purpose}*: {f.classifier_note}"
        w(f"- `{f.path}` · {by_id[f.primitive].name} · {f.layer} · lines {lines}{extra}")
    w("")

    w("## Method and limits\n")
    w(
        "Deterministic pattern scan over source files (C/C++, Rust, Go, Solidity, TS/JS, Python, "
        "Haskell, Java/Kotlin, Swift) against a curated primitive catalogue. It reports where a "
        "primitive is *referenced*, not proof that a path is reachable in production. Components and "
        "impact statements come from the project profile. Matches in comments are counted separately "
        "as low confidence. Purposes, when present, come from the optional LLM classifier and should "
        "be reviewed by a human."
    )
    return "\n".join(out) + "\n"
