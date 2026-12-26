"""Who can mint, freeze, pause or upgrade a token, and what it takes (security track V3.0).

Built only from the key-holder snapshots (data/key-holders*.json). For each power the
roles that grant it are grouped, every holder tree is walked, and the weakest path is
reported: the fewest signatures that can use the power and the delay on that path.

This is a summary of facts already on the page, not a score. Role names are matched by
name, so a role whose name does not say what it does is listed under "other roles".
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# (power, label, pattern on the role name). The first match wins, so the order matters.
POWERS = [
    ("upgrade", "Upgrade the contract", re.compile(r"proxy admin|upgrader|upgrade", re.I)),
    ("mint", "Mint new tokens", re.compile(r"mint|supplycontroller", re.I)),
    ("freeze", "Freeze, block or seize balances",
     re.compile(r"blacklist|asset_?protection|assetprotection|clawback|freeze|permanentdelegate", re.I)),
    ("pause", "Pause all transfers", re.compile(r"pause", re.I)),
    ("control", "Full control (owner or admin; can usually reassign the other roles)",
     re.compile(r"^(owner|admin|defaultadmin|default_admin_role|governance|ward)\b", re.I)),
]

SCHEMES = {"ethereum": "secp256k1 ECDSA", "bnb": "secp256k1 ECDSA", "tron": "secp256k1 ECDSA",
           "solana": "Ed25519"}


@dataclass
class Path:
    """Weakest known way to use a power. signatures is None when a holder could not be followed."""

    signatures: int | None
    delay_seconds: int = 0

    def better_than(self, other: "Path") -> bool:
        if other.signatures is None:
            return self.signatures is not None
        if self.signatures is None:
            return False
        return (self.signatures, self.delay_seconds) < (other.signatures, other.delay_seconds)


UNKNOWN = Path(None)


def weakest(holder: dict, depth: int = 0) -> Path:
    """Fewest distinct keys that must sign to act for this holder, and the delay on that path."""
    kind = holder.get("kind")
    if depth > 6:
        return UNKNOWN
    if kind in ("eoa", "eip7702", "solana-key"):
        return Path(1)
    if kind == "anyone":
        return Path(0)
    if kind == "safe":
        owners = holder.get("owners") or []
        t = holder.get("threshold")
        if not t or not owners:
            return UNKNOWN
        costs = [weakest(o, depth + 1) if o.get("kind") != "unknown" else Path(1) for o in owners]
        weights = holder.get("weights") or []
        if weights and len(weights) == len(owners):
            # Fewest signers whose weights reach the quorum: take the heaviest first.
            order = sorted(range(len(owners)), key=lambda i: -weights[i])
            chosen, total = [], 0
            for i in order:
                if total >= t:
                    break
                chosen.append(i)
                total += weights[i]
            if total < t:
                return UNKNOWN
            picked = [costs[i] for i in chosen]
        else:
            if t > len(owners):
                return UNKNOWN
            picked = sorted((c for c in costs if c.signatures is not None),
                            key=lambda c: (c.signatures, c.delay_seconds))[:t]
            if len(picked) < t:
                return UNKNOWN
        if any(c.signatures is None for c in picked):
            return UNKNOWN
        return Path(sum(c.signatures for c in picked), max((c.delay_seconds for c in picked), default=0))
    if kind == "timelock":
        inner = UNKNOWN
        for h in (holder.get("proposers") or []) + ([holder["controller"]] if holder.get("controller") else []):
            p = weakest(h, depth + 1)
            if p.better_than(inner):
                inner = p
        if inner.signatures is None:
            return UNKNOWN
        # A scheduled change also has to be executed. Nothing extra when anyone may execute or an
        # executor is also a proposer; otherwise the cheapest executor signs too.
        executors = holder.get("executors") or []
        proposers = {h.get("address", "").lower() for h in holder.get("proposers") or []}
        extra = 0
        if executors and not any(e.get("kind") == "anyone" or e.get("address", "").lower() in proposers
                                 for e in executors):
            costs = [weakest(e, depth + 1) for e in executors]
            known = [c.signatures for c in costs if c.signatures is not None]
            if not known:
                return UNKNOWN
            extra = min(known)
        return Path(inner.signatures + extra, inner.delay_seconds + (holder.get("delay_seconds") or 0))
    # A contract may have its own minters, signers or role registry that this reader does not
    # enumerate, so its owner is reported separately (owner_path), never as the weakest path.
    return UNKNOWN


def owner_path(holder: dict) -> Path | None:
    """For a contract holder: what it takes to act as the contract's owner, if that was read."""
    if holder.get("kind") == "contract" and holder.get("controller"):
        p = weakest(holder["controller"], 1)
        return p if p.signatures is not None else None
    return None


def power_of(role: str) -> str:
    name = role.split(" (")[0] if not role.startswith("proxy admin") else role
    for key, _, pattern in POWERS:
        if pattern.search(name):
            return key
    return "other"


def _delay(s: int) -> str:
    if not s:
        return "none"
    return f"{s // 86400} d" if s >= 86400 else f"{s // 3600} h" if s >= 3600 else f"{s} s"


def summarise(token: dict, chain: str) -> dict | None:
    """Rows for one token's control summary, or None when there are no roles."""
    roles = token.get("roles") or {}
    if token.get("error") or not roles:
        return None
    scheme = SCHEMES.get(chain, "classical signatures")
    rows = []
    labels = {k: label for k, label, _ in POWERS}
    labels["other"] = "Other roles"
    unfollowed = 0
    for key in [k for k, _, _ in POWERS] + ["other"]:
        names = [r for r in roles if power_of(r) == key]
        if not names:
            continue
        best, owner = UNKNOWN, None
        for r in names:
            p = weakest(roles[r])
            if p.signatures is None:
                unfollowed += 1
                o = owner_path(roles[r])
                if o and (owner is None or o.better_than(owner)):
                    owner = o
            if p.better_than(best):
                best = p
        if best.signatures is None:
            text = "contract, not followed"
            if owner:
                text = (f"contract; its owner needs {owner.signatures} key" + ("s" if owner.signatures != 1 else "")
                        + (f" and {_delay(owner.delay_seconds)} delay" if owner.delay_seconds else ""))
        else:
            text = ("anyone" if best.signatures == 0 else
                    f"{best.signatures} key" + ("s" if best.signatures != 1 else ""))
        rows.append({
            "power": key,
            "scheme": scheme if best.signatures is not None else "–",
            "label": labels[key],
            "roles": names,
            "signatures": best.signatures,
            "signatures_text": text,
            "delay": _delay(best.delay_seconds) if best.signatures is not None else "–",
        })
    if all(r["signatures"] is None for r in rows):
        verdict = ("No path could be followed to a key: every role holder is a contract whose own signers or "
                   "voters are not enumerated here.")
    elif unfollowed:
        verdict = (f"Every path that could be followed ends in {scheme} keys, which a large quantum computer can "
                   f"break; {unfollowed} role holder" + ("s are contracts" if unfollowed != 1 else " is a contract")
                   + " whose own signers are not enumerated here.")
    else:
        verdict = f"Every path ends in {scheme} keys, which a large quantum computer can break. None is post-quantum."
    return {"scheme": scheme, "rows": rows, "verdict": verdict}


def render_markdown(token: dict, chain: str) -> list[str]:
    s = summarise(token, chain)
    if not s:
        return []
    lines = ["### What it takes to use each power", "",
             "| Power | Roles | Fewest keys that can use it | Delay on that path | Signature scheme |", "|---|---|---|---|---|"]
    for r in s["rows"]:
        lines.append(f"| {r['label']} | {', '.join(r['roles'])} | {r['signatures_text']} | {r['delay']} | {r['scheme']} |")
    return lines + ["", s["verdict"], ""]
