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


def load_evidence(name: str = "bank_evidence.yaml") -> dict:
    return yaml.safe_load(resources.files("pqcouncil.rules").joinpath(name).read_text())


def _match(name: str, patterns: list[str]) -> bool:
    low = name.lower()
    return any(low.startswith(p[1:]) if p.startswith("^") else p in low for p in patterns)


def evidence_for(name: str, evidence: dict) -> dict | None:
    entries = evidence.get("banks") or evidence.get("insurers") or evidence.get("networks") or evidence.get("fmis") or evidence.get("neobanks") or evidence.get("custodians") or []
    return next((e for e in entries if _match(name, e["match"])), None)


def score_bank(bank: dict, probe_by_host: dict, ev: dict | None) -> dict:
    observed = {}
    for k in KINDS:
        h = bank["hosts"].get(k)
        p = probe_by_host.get(h) if h else None
        if p and not p.get("error"):
            observed[k] = p
    out = {"rank": bank.get("rank", bank.get("number")), "name": bank["name"], "gsib_bucket": bank.get("gsib_bucket"),
           "hosts": {k: ("hybrid" if p.get("hybrid") else "classical") for k, p in observed.items()},
           "reviewed": bool(ev), "star": (ev or {}).get("star") if ev and ev.get("star") != "none" else None,
           "live_beyond_tls": bool(ev and ev.get("live_beyond_tls"))}
    if not observed:
        probed = any(bank["hosts"].get(k) in probe_by_host for k in KINDS)
        out.update(score=None, grade=None,
                   breakdown=[["no observed host answered" if probed else "not probed yet", 0]])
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


# --- Score lock (V2-M2) ------------------------------------------------------------------------
# data/bank-score-lock.json is the reviewed state the site reads, like data/score-lock.json for
# chains. It is built from a committed probe snapshot (data/banks-probe.json) and the evidence file,
# so a change to either needs a lock update in the same PR (tests/test_bank_lock.py). The site
# shows the Banks table only when the lock says `published: true`, which is the maintainer's call.

BANK_LOCK_PATH = "data/bank-score-lock.json"
BANK_PROBE_PATH = "data/banks-probe.json"
# Insurers (V2.1) use the same scoring and lock format with their own evidence file.
INSURER_LOCK_PATH = "data/insurer-score-lock.json"
INSURER_PROBE_PATH = "data/insurers-probe.json"
INSURER_EVIDENCE = "insurer_evidence.yaml"
NETWORK_LOCK_PATH = "data/network-score-lock.json"
NETWORK_PROBE_PATH = "data/networks-probe.json"
NETWORK_EVIDENCE = "network_evidence.yaml"
# Registry list -> evidence file for institutions other than banks.
FMI_LOCK_PATH = "data/fmi-score-lock.json"
FMI_PROBE_PATH = "data/fmis-probe.json"
FMI_EVIDENCE = "fmi_evidence.yaml"
NEOBANK_LOCK_PATH = "data/neobank-score-lock.json"
NEOBANK_PROBE_PATH = "data/neobanks-probe.json"
NEOBANK_EVIDENCE = "neobank_evidence.yaml"
CUSTODIAN_LOCK_PATH = "data/custodian-score-lock.json"
CUSTODIAN_PROBE_PATH = "data/custodians-probe.json"
CUSTODIAN_EVIDENCE = "custodian_evidence.yaml"
EVIDENCE_FILES = {"insurers": INSURER_EVIDENCE, "networks": NETWORK_EVIDENCE, "fmis": FMI_EVIDENCE,
                  "neobanks": NEOBANK_EVIDENCE, "custodians": CUSTODIAN_EVIDENCE}


def _lock_row(bank: dict, row: dict, ev: dict | None) -> dict:
    star_url = (ev or {}).get("evidence", [{}])[0].get("url", "") if ev and ev.get("evidence") else ""
    return {"rank": bank.get("rank", bank.get("number")), "name": bank["name"],
            "country": bank.get("country", bank.get("jurisdiction", "")),
            "region": bank.get("region", bank.get("line", bank.get("kind", ""))), "gsib_bucket": bank.get("gsib_bucket"),
            "hosts": row["hosts"], "score": row["score"], "grade": row["grade"], "star": row["star"],
            "star_url": star_url if row["star"] else "", "reviewed": (ev or {}).get("reviewed", "") and str(ev["reviewed"]),
            "live_beyond_tls": row["live_beyond_tls"], "breakdown": row["breakdown"]}


def build_lock(registry: dict, probe: list[dict], *, reviewed: str, probe_date: str,
               published: bool = False, evidence: dict | None = None, key: str = "banks") -> dict:
    """Lock for banks (key "banks") or insurers (key "insurers"); rows keep the "banks" field name."""
    evidence = evidence or load_evidence()
    by = {p["host"]: p for p in probe}
    banks = []
    for b in registry[key]:
        ev = evidence_for(b["name"], evidence)
        banks.append(_lock_row(b, score_bank(b, by, ev), ev))
    return {"reviewed": reviewed, "probe_date": probe_date, "published": published,
            "attribution": (registry.get("source") or {}).get("attribution", ""),
            "tracker": (registry.get("source") or {}).get("tracker", ""),
            "source_url": (registry.get("source") or {}).get("url", ""), "banks": banks}


def lock_view(lock: dict) -> list[dict]:
    """The parts of a lock that must match a rebuild (dates and the publish switch excluded)."""
    return lock["banks"]
