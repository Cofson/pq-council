"""Institutions (v2): score banks from our TLS probe and what they document (rules/bank_evidence.yaml).

Only what is live counts (decided 15 December 2026):
- baseline 100;
- -60 while any observed host authenticates with a classical certificate (RSA, ECDSA, Ed25519);
- +10 when every observed host negotiates hybrid post-quantum key exchange, +5 when some do;
- +25 when the bank documents a production post-quantum deployment beyond public TLS.
Published plans are a star with a stage, worth no points. Hosts our probe could not reach are
left out; a bank with no reachable host has no score.
"""

from __future__ import annotations

from importlib import resources

import yaml

CLASSICAL_KEYS = ("RSA", "ECDSA", "Ed25519")
KINDS = ("homepage", "login", "api")


def grade(score: int) -> str:
    return "A" if score >= 80 else "B" if score >= 60 else "C" if score >= 40 else "D"


def load_evidence() -> dict:
    return yaml.safe_load(resources.files("pqcouncil.rules").joinpath("bank_evidence.yaml").read_text())


def _match(name: str, patterns: list[str]) -> bool:
    low = name.lower()
    return any(low.startswith(p[1:]) if p.startswith("^") else p in low for p in patterns)


def evidence_for(name: str, evidence: dict) -> dict | None:
    return next((e for e in evidence["banks"] if _match(name, e["match"])), None)


def score_bank(bank: dict, probe_by_host: dict, ev: dict | None) -> dict:
    observed = {}
    for k in KINDS:
        h = bank["hosts"].get(k)
        p = probe_by_host.get(h) if h else None
        if p and not p.get("error"):
            observed[k] = p
    out = {"rank": bank["rank"], "name": bank["name"], "gsib_bucket": bank.get("gsib_bucket"),
           "hosts": {k: ("hybrid" if p.get("hybrid") else "classical") for k, p in observed.items()},
           "reviewed": bool(ev), "star": (ev or {}).get("star") if ev and ev.get("star") != "none" else None,
           "live_beyond_tls": bool(ev and ev.get("live_beyond_tls"))}
    if not observed:
        out.update(score=None, grade=None, breakdown=[["no observed host answered", 0]])
        return out
    breakdown = [["baseline", 100]]
    keys = [p.get("cert_public_key", "") for p in observed.values()]
    if any(k.startswith(CLASSICAL_KEYS) or not k for k in keys):
        breakdown.append(["classical certificates on public hosts", -60])
    hyb = [p.get("hybrid") for p in observed.values()]
    if all(hyb):
        breakdown.append(["hybrid post-quantum key exchange on every observed host", 10])
    elif any(hyb):
        breakdown.append(["hybrid post-quantum key exchange on some observed hosts", 5])
    if out["live_beyond_tls"]:
        breakdown.append(["documented post-quantum deployment beyond public TLS", 25])
    score = sum(p for _, p in breakdown)
    out.update(score=score, grade=grade(score), breakdown=breakdown)
    return out


def score_all(registry: dict, probe: list[dict], evidence: dict | None = None) -> list[dict]:
    evidence = evidence or load_evidence()
    by = {p["host"]: p for p in probe}
    return [score_bank(b, by, evidence_for(b["name"], evidence)) for b in registry["banks"]]


def scores_markdown(rows: list[dict]) -> str:
    scored = [r for r in rows if r["score"] is not None]
    reviewed = sum(1 for r in rows if r["reviewed"])
    by_grade = {g: sum(1 for r in scored if r["grade"] == g) for g in "ABCD"}
    lines = ["# Bank scores (work file, not published)", "",
             f"{len(scored)} of {len(rows)} banks scored; {reviewed} reviewed for published plans and deployments. "
             f"Grades: {by_grade['A']} A, {by_grade['B']} B, {by_grade['C']} C, {by_grade['D']} D.", "",
             "| # | Bank | G-SIB | Hosts | Score | Star | Reviewed |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        hosts = ", ".join(f"{k} {v}" for k, v in r["hosts"].items()) or "no answer"
        score = f"{r['score']} ({r['grade']})" if r["score"] is not None else "-"
        lines.append(f"| {r['rank']} | {r['name']} | {r['gsib_bucket'] or ''} | {hosts} | {score} | "
                     f"{'★ ' + r['star'] if r['star'] else ''} | {'yes' if r['reviewed'] else 'not yet'} |")
    return "\n".join(lines) + "\n"
