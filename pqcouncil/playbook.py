"""Migration playbook: what other projects shipped, matched to a chain's problems.

The catalogue lives in rules/playbook.yaml. A chain's problems are derived from
its scan, not written by hand: which Shor-broken primitives sit in which
protocol components. Matching is deliberately simple and explainable; every
match carries the reason it was made.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path

import yaml

from pqcouncil.catalog import Profile

STATUS_ORDER = {"mainnet": 0, "released": 1, "testnet": 2, "spec": 3, "research": 4}
STATUS_LABELS = {"mainnet": "Live on mainnet", "released": "Released in software", "testnet": "On testnet",
                 "spec": "Specified", "research": "Research"}

SIGNATURES = {"secp256k1-ecdsa", "secp256k1-schnorr", "secp256k1-musig", "secp256k1-keys", "ed25519", "sr25519",
              "nist-ecc", "sm2", "rsa"}
PROOFS = {"pairing-snark", "kzg", "bn254", "halo2-pasta", "sapling-zk"}
PRIVACY = {"pedersen-bulletproofs", "ring-membership", "elgamal-ristretto", "sapling-zk"}
SKIP_LAYERS = {"test", "bench", "example", "vendored-crypto-library"}
# Component ids that hold validator / block-producer keys rather than user keys.
VALIDATOR_RE = re.compile(
    r"consensus|vote|validator|block-prod|praos|producer|master-node|quorum|finality|committee|sealing|parlia|"
    r"posa|sequencer|scp|bft|leader|kes|staking|beefy|grandpa|babe|aura|tower|alpenglow|notar", re.I)


@dataclass
class Entry:
    id: str
    project: str
    title: str
    status: str
    since: str
    applies_to: list[str]
    approach: str
    tradeoffs: list[str]
    lesson: str
    sources: list[dict]
    own: list[str] = field(default_factory=list)

    @property
    def status_label(self) -> str:
        return STATUS_LABELS.get(self.status, self.status)


@dataclass
class Playbook:
    problems: dict[str, str]
    entries: list[Entry]


@dataclass
class Match:
    entry: Entry
    problems: list[str]  # the chain's problems this entry addresses


def load_playbook(path: Path | None = None) -> Playbook:
    text = (path.read_text(encoding="utf-8") if path else
            resources.files("pqcouncil.rules").joinpath("playbook.yaml").read_text(encoding="utf-8"))
    data = yaml.safe_load(text)
    problems = data["problems"]
    entries = []
    for e in data["entries"]:
        unknown = set(e["applies_to"]) - set(problems)
        if unknown:
            raise ValueError(f"playbook entry {e['id']}: unknown problem tags {sorted(unknown)}")
        if e["status"] not in STATUS_ORDER:
            raise ValueError(f"playbook entry {e['id']}: unknown status {e['status']}")
        if not e.get("sources"):
            raise ValueError(f"playbook entry {e['id']}: needs at least one source")
        entries.append(Entry(
            id=e["id"], project=e["project"], title=e["title"], status=e["status"], since=str(e.get("since", "")),
            applies_to=list(e["applies_to"]), approach=" ".join(e["approach"].split()),
            tradeoffs=list(e.get("tradeoffs") or []), lesson=" ".join(e["lesson"].split()),
            sources=list(e["sources"]), own=list(e.get("own") or [])))
    return Playbook(problems, entries)


def chain_problems(profile: Profile, report: dict | None) -> dict[str, set[str]]:
    """Problem tag -> component names that raise it, from a chain's scan report."""
    out: dict[str, set[str]] = {}
    if not report:
        return out
    names = {c.id: c.name for c in profile.components}

    def add(tag: str, comp: str) -> None:
        out.setdefault(tag, set()).add(names.get(comp, comp))

    for f in report.get("findings", []):
        if f.get("status") != "shor-broken" or f.get("layer") in SKIP_LAYERS:
            continue
        if not any(not h.get("comment") for h in f.get("hits", [])):
            continue
        prim, comp, layer = f.get("primitive", ""), f.get("component") or "", f.get("layer")
        if layer not in ("consensus", "wallet"):
            continue
        if prim in SIGNATURES:
            if layer == "consensus" and VALIDATOR_RE.search(comp):
                add("validator-signatures", comp)
            else:
                add("utxo-signatures" if profile.model == "utxo" else "account-signatures", comp)
        if layer != "consensus":
            continue  # wallets use these primitives too; the problem lives where consensus checks them
        if prim == "bls-signatures":
            add("validator-aggregation", comp)
        if prim == "vrf-ecc":
            add("leader-election", comp)
        if prim in PROOFS:
            add("zk-proofs", comp)
        if prim in PRIVACY:
            add("shielded-privacy", comp)
        if comp in ("l1-contracts", "sequencer-signing", "sequencer-batch-posting", "batcher-proposer"):
            add("l2-bridge", comp)
    return out


PROBLEM_ORDER = ["account-signatures", "utxo-signatures", "validator-signatures", "validator-aggregation",
                 "leader-election", "zk-proofs", "shielded-privacy", "l2-bridge", "custody"]


def advice(playbook: Playbook, problems: set[str], profile_ids: set[str] = frozenset(),
           per_problem: int = 2) -> list[tuple[str, list[Entry]]]:
    """For each of a chain's problems (most severe first), the best prior art from other projects."""
    out = []
    for tag in PROBLEM_ORDER:
        if tag not in problems:
            continue
        es = [e for e in playbook.entries if tag in e.applies_to and not (profile_ids & set(e.own))]
        es.sort(key=lambda e: (STATUS_ORDER[e.status], len(e.applies_to), e.project))
        if es:
            out.append((tag, es[:per_problem]))
    return out


def match(playbook: Playbook, problems: set[str], profile_ids: set[str] = frozenset(),
          limit: int | None = None) -> list[Match]:
    """Entries addressing any of the problems, best evidence first, skipping the chain's own entries."""
    found = []
    for e in playbook.entries:
        if profile_ids & set(e.own):
            continue
        hit = [p for p in e.applies_to if p in problems]
        if hit:
            found.append(Match(e, hit))
    found.sort(key=lambda m: (STATUS_ORDER[m.entry.status], -len(m.problems), m.entry.project))
    return found[:limit] if limit else found


def render_markdown(playbook: Playbook) -> str:
    lines = [
        "# Migration playbook",
        "",
        "What other projects have shipped or specified for the same post-quantum problems, with primary",
        "sources. Generated from `pqcouncil/rules/playbook.yaml` by `pqcouncil playbook`; edit the YAML,",
        "not this file.",
        "",
        "**Rules.** Every entry links a specification, paper, merged code or the project's own",
        "announcement; press coverage is not a source. `Status` is what the source shows, not what was",
        "promised. The dashboard matches entries to each chain's scan by problem type; a match is a",
        "pointer to prior art, not a recommendation, and the trade-offs listed matter as much as the",
        "approach.",
        "",
        "| Status | Meaning |",
        "|---|---|",
        "| Live on mainnet | Enforced on a production network |",
        "| Released in software | Shipped in a release or published program; adoption varies |",
        "| On testnet | Running on a public test network |",
        "| Specified | A written specification or proposal (BIP, EIP, CIP, NEP, ZIP, CHIP) |",
        "| Research | Papers and prototypes |",
        "",
    ]
    for tag, title in playbook.problems.items():
        entries = sorted((e for e in playbook.entries if tag in e.applies_to),
                         key=lambda e: (STATUS_ORDER[e.status], e.project))
        if not entries:
            continue
        lines += [f"## {title}", ""]
        for e in entries:
            lines.append(f"- [{e.project}: {e.title}](#{e.id}) ({e.status_label})")
        lines.append("")
    lines += ["## Entries", ""]
    for e in sorted(playbook.entries, key=lambda e: (STATUS_ORDER[e.status], e.project)):
        lines += [f'<a id="{e.id}"></a>', f"### {e.project}: {e.title}", "",
                  f"**Status:** {e.status_label}" + (f" (since {e.since})" if e.since else "") +
                  " · **Addresses:** " + ", ".join(playbook.problems[p].lower() for p in e.applies_to), "",
                  e.approach, ""]
        if e.tradeoffs:
            lines += ["**Trade-offs and limits**", ""] + [f"- {t}" for t in e.tradeoffs] + [""]
        lines += [f"**What others can take from it:** {e.lesson}", "", "**Sources**", ""]
        lines += [f"- [{s['title']}]({s['url']}) ({s['kind']})" for s in e.sources] + [""]
    return "\n".join(lines)


def render_disclosure_markdown(data: dict) -> str:
    kinds = {"custodial": "exchange tokens", "rwa": "tokenized real-world assets", "closed": "chains with closed node software",
             "token": "tokens without a reviewed contract"}
    lines = ["# Disclosure checklist", "",
             "Questions for assets whose quantum exposure cannot be read from public code: exchange tokens,",
             "tokenized real-world assets, chains with closed node software and tokens whose contracts have not",
             "been reviewed. Each question says why the answer matters. Generated from",
             "`pqcouncil/rules/disclosure.yaml` by `pqcouncil playbook`.", ""]
    for g in data["groups"]:
        lines += [f"## {g['title']}", "", "For " + ", ".join(kinds[k] for k in g["kinds"]) + ".", ""]
        for i, q in enumerate(g["questions"], 1):
            scope = f" *(only {', '.join(kinds[k] for k in q['kinds'])})*" if q.get("kinds") else ""
            lines += [f"{i}. **{q['q']}**{scope}  ", f"   {q['why']}"]
        lines.append("")
    return "\n".join(lines)
