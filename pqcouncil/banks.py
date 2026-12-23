"""v2 (banks): bank registry, G-SIB tagging and the cross-check against PostQuantumSecurity.org.

The registry is built from PostQuantumSecurity.org's bank adoption tracker CSV (CC BY 4.0):
the S&P Global ranking of the 100 largest banks by total assets, with the homepage, retail
login and (for some banks) customer-data API host they test and their result for each host.
Using the same hosts makes our own TLS probe directly comparable with theirs.
"""

from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass
from importlib import resources
from typing import Iterable

import yaml

PQS_CSV_URL = "https://www.postquantumsecurity.org/trackers/data/bank-adoption.csv"
PQS_TRACKER_URL = "https://www.postquantumsecurity.org/trackers/bank-adoption.html"
PQS_LICENSE = "CC BY 4.0"
KINDS = ("homepage", "login", "api")


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.strip().lower()).strip("_")


@dataclass
class Columns:
    rank: str
    bank: str
    country: str | None
    region: str | None
    assets: str | None
    host: dict[str, str | None]
    result: dict[str, str | None]
    groups: dict[str, str | None]


def _find(header: list[str], *need: str, avoid: tuple[str, ...] = ()) -> str | None:
    for h in header:
        n = _norm(h)
        if all(w in n for w in need) and not any(a in n for a in avoid):
            return h
    return None


def detect_columns(header: list[str]) -> Columns:
    """Map the tracker's CSV header to the fields we use. Fails loudly if it changed."""
    rank = _find(header, "rank")
    bank = _find(header, "bank", avoid=("host", "result", "group", "entity"))
    host, result, groups = {}, {}, {}
    for k in KINDS:
        host[k] = _find(header, k, "host")
        result[k] = _find(header, k, "result") or _find(header, k, "status")
        groups[k] = _find(header, k, "group")
    missing = [n for n, v in (("rank", rank), ("bank", bank), ("homepage host", host["homepage"]),
                              ("login host", host["login"])) if not v]
    if missing:
        raise ValueError(f"tracker CSV header changed; cannot find {', '.join(missing)}. Header: {header}")
    return Columns(rank=rank, bank=bank, country=_find(header, "country"), region=_find(header, "region"),
                   assets=_find(header, "asset"), host=host, result=result, groups=groups)


def _says_hybrid(t: str) -> bool:
    t2 = t.replace("-", "").replace("_", "")
    return "mlkem" in t2 or "pqc" in t or "post-quantum" in t or "postquantum" in t2 or "hybrid" in t


def classify(result: str | None, groups: str | None = None) -> str:
    """Normalise a tracker result to hybrid / classical / undetermined / '' (not tested).

    The result column decides; the negotiated-groups column is used only when the result is empty.
    """
    r, g = (result or "").strip().lower(), (groups or "").strip().lower()
    if r:
        if "classical" in r or "tls 1.2" in r:
            return "classical"
        if _says_hybrid(r):
            return "hybrid"
        return "undetermined"
    if g:
        return "hybrid" if _says_hybrid(g) else "classical"
    return ""


def _host(v: str | None) -> str | None:
    if not v:
        return None
    v = v.strip()
    v = re.sub(r"^https?://", "", v).split("/")[0].strip().lower()
    return v or None


def _text(row: dict, col: str | None) -> str | None:
    return ((row.get(col) or "").strip() or None) if col else None


def _num(v: str | None) -> float | None:
    if not v:
        return None
    try:
        return float(re.sub(r"[^0-9.]", "", v))
    except ValueError:
        return None


def load_gsibs() -> dict:
    return yaml.safe_load(resources.files("pqcouncil.rules").joinpath("gsib_2026.yaml").read_text())


def load_extras() -> list[dict]:
    return yaml.safe_load(resources.files("pqcouncil.rules").joinpath("bank_extras.yaml").read_text()).get("banks") or []


def gsib_bucket(name: str, gsibs: dict) -> tuple[int | None, str | None]:
    low = name.lower()
    for g in gsibs["banks"]:
        for m in g["match"]:
            if (m.startswith("^") and low.startswith(m[1:])) or (not m.startswith("^") and m in low):
                return g["bucket"], g["name"]
    return None, None


def build_registry(csv_text: str, retrieved: str) -> dict:
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    if not rows:
        raise ValueError("tracker CSV has no rows")
    cols = detect_columns(list(rows[0].keys()))
    gsibs = load_gsibs()
    banks, matched = [], set()
    for row in rows:
        name = (row.get(cols.bank) or "").strip()
        if not name:
            continue
        bucket, gname = gsib_bucket(name, gsibs)
        if gname:
            matched.add(gname)
        hosts, pqs = {}, {}
        for k in KINDS:
            h = _host(row.get(cols.host[k])) if cols.host[k] else None
            if h:
                hosts[k] = h
                pqs[k] = classify(row.get(cols.result[k]) if cols.result[k] else None,
                                  row.get(cols.groups[k]) if cols.groups[k] else None)
        rank = _num(row.get(cols.rank))
        banks.append({
            "rank": int(rank) if rank is not None else None,
            "name": name,
            "country": _text(row, cols.country),
            "region": _text(row, cols.region),
            "assets_usd_bn": _num(row.get(cols.assets)) if cols.assets else None,
            "gsib_bucket": bucket,
            "hosts": hosts,
            "pqs": pqs,
        })
    banks.sort(key=lambda b: (b["rank"] is None, b["rank"] or 0))
    buckets = {g["name"]: g["bucket"] for g in gsibs["banks"]}
    for x in load_extras():
        if x.get("gsib") in matched:
            continue  # the ranking now includes it
        if x.get("gsib"):
            matched.add(x["gsib"])
        banks.append({"rank": None, "name": x["name"], "country": x.get("country", ""), "region": x.get("region", ""),
                      "assets_usd_bn": None, "gsib_bucket": buckets.get(x.get("gsib")), "hosts": dict(x["hosts"]),
                      "pqs": {}, "added_by_hand": True, "host_sources": dict(x.get("host_sources") or {})})
    return {
        "edition": "S&P Global Market Intelligence, the world's 100 largest banks by assets (April 2026)",
        "source": {"url": PQS_CSV_URL, "tracker": PQS_TRACKER_URL, "license": PQS_LICENSE,
                   "attribution": "Bank list, hosts and per-host results: PostQuantumSecurity.org bank adoption tracker",
                   "retrieved": retrieved},
        "gsib_source": gsibs["source"],
        "gsibs_outside_list": sorted(g["name"] for g in gsibs["banks"] if g["name"] not in matched),
        "banks": banks,
    }


def dump_registry(reg: dict) -> str:
    head = ("# v2 bank registry. Generated by `pqcouncil banks import`; do not edit by hand.\n"
            "# Bank list, hosts and `pqs` results: PostQuantumSecurity.org bank adoption tracker (CC BY 4.0).\n"
            "# `gsib_bucket`: FSB 2026 G-SIB list (pqcouncil/rules/gsib_2026.yaml).\n"
            "# Banks with `added_by_hand`: pqcouncil/rules/bank_extras.yaml (G-SIBs outside the ranking).\n")
    return head + yaml.safe_dump(reg, sort_keys=False, allow_unicode=True, width=120)


def hosts(reg: dict) -> list[str]:
    seen, out = set(), []
    for b in reg["banks"]:
        for k in KINDS:
            h = b["hosts"].get(k)
            if h and h not in seen:
                seen.add(h)
                out.append(h)
    return out


def crosscheck(reg: dict, probe: Iterable[dict]) -> dict:
    """Compare our probe with the tracker, host by host."""
    by_host = {p["host"]: p for p in probe}
    rows, counts = [], {"agree": 0, "disagree": 0, "not_comparable": 0}
    reasons = {"tracker_undetermined": 0, "client_cert_required": 0, "probe_error": 0, "not_probed": 0,
               "not_tested_by_tracker": 0}
    for b in reg["banks"]:
        if b.get("added_by_hand"):
            continue  # not in the tracker, nothing to compare with
        for k in KINDS:
            h = b["hosts"].get(k)
            if not h:
                continue
            p = by_host.get(h)
            theirs = b["pqs"].get(k, "")
            if p is None or p.get("error"):
                ours = "error" if p else "not probed"
            else:
                ours = "hybrid" if p.get("hybrid") else "classical"
            if ours in ("hybrid", "classical") and theirs in ("hybrid", "classical"):
                status = "agree" if ours == theirs else "disagree"
            else:
                status = "not_comparable"
            reason = ""
            if status == "not_comparable":
                reason = ("client_cert_required" if ours == "error" and (p or {}).get("client_cert_requested")
                          else "probe_error" if ours == "error" else "not_probed" if ours == "not probed"
                          else "tracker_undetermined" if theirs == "undetermined" else "not_tested_by_tracker")
                reasons[reason] += 1
            counts[status] += 1
            rows.append({"rank": b["rank"], "bank": b["name"], "kind": k, "host": h, "ours": ours,
                         "theirs": theirs or "-", "status": status, "reason": reason,
                         "note": (p or {}).get("error") or (p or {}).get("hybrid_error") or ""})
    return {"counts": counts, "reasons": reasons, "rows": rows}


def crosscheck_markdown(cc: dict, reg: dict) -> str:
    c = cc["counts"]
    lines = [
        "# v2 cross-check: PQ Council TLS probe vs PostQuantumSecurity.org",
        "",
        f"Tracker data: [{PQS_TRACKER_URL}]({PQS_TRACKER_URL}) ({PQS_LICENSE}), retrieved {reg['source']['retrieved']}.",
        "Our probe offers only X25519MLKEM768 in the hybrid handshake; the tracker also offers SecP256r1MLKEM768 and SecP384r1MLKEM1024, scans on its own dates, and may use more IP addresses per host.",
        "",
        f"Hosts: {c['agree']} agree, {c['disagree']} disagree, {c['not_comparable']} not comparable.",
        "",
    ]
    rs = cc.get("reasons", {})
    if c["not_comparable"]:
        parts = [f"{n} {label}" for key, label in (("tracker_undetermined", "the tracker could not decide"),
                                                    ("client_cert_required", "the server requires a client certificate"),
                                                    ("probe_error", "our probe got no answer"),
                                                    ("not_probed", "not probed"),
                                                    ("not_tested_by_tracker", "no tracker result"))
                 if (n := rs.get(key))]
        lines += ["Not comparable: " + ", ".join(parts) + ".", ""]
    dis = [r for r in cc["rows"] if r["status"] == "disagree"]
    if dis:
        lines += ["## Disagreements", "", "| # | Bank | Host | Ours | Tracker |", "|---|---|---|---|---|"]
        lines += [f"| {r['rank']} | {r['bank']} | {r['kind']}: `{r['host']}` | {r['ours']} | {r['theirs']} |" for r in dis]
        lines.append("")
    und = [r for r in cc["rows"] if r.get("reason") == "tracker_undetermined"]
    if und:
        lines += ["## Tracker undetermined", "",
                  "Hosts where the tracker could not decide. Our probe's answer is shown; it is not counted as agreement.", "",
                  "| # | Bank | Host | Ours |", "|---|---|---|---|"]
        lines += [f"| {r['rank']} | {r['bank']} | {r['kind']}: `{r['host']}` | {r['ours']} |" for r in und]
        lines.append("")
    err = [r for r in cc["rows"] if r.get("reason") in ("client_cert_required", "probe_error", "not_probed")]
    if err:
        lines += ["## Probe errors", "", "| # | Bank | Host | Tracker | Error |", "|---|---|---|---|---|"]
        lines += [f"| {r['rank']} | {r['bank']} | {r['kind']}: `{r['host']}` | {r['theirs']} | {r['note'][:120].replace('|', '/')} |"
                  for r in err]
        lines.append("")
    lines += ["## All hosts", "", "| # | Bank | Host | Ours | Tracker | Status |", "|---|---|---|---|---|---|"]
    lines += [f"| {r['rank']} | {r['bank']} | {r['kind']}: `{r['host']}` | {r['ours']} | {r['theirs']} | {r['status'].replace('_', ' ')} |"
              for r in cc["rows"]]
    if reg.get("gsibs_outside_list"):
        lines += ["", "G-SIBs not in this list (hosts to be added): " + ", ".join(reg["gsibs_outside_list"]) + "."]
    return "\n".join(lines) + "\n"
