"""Load the primitive catalogue, layer heuristics and project profiles."""

from __future__ import annotations

import fnmatch
import re
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path

import yaml

STATUS_ORDER = ["shor-broken", "review", "grover-weakened", "quantum-safe", "pq", "non-security"]


@dataclass(frozen=True)
class Primitive:
    id: str
    name: str
    family: str
    use: str
    status: str
    patterns: tuple[re.Pattern, ...]
    replacement: tuple[str, ...] = ()
    note: str = ""

    def match(self, line: str) -> bool:
        return any(p.search(line) for p in self.patterns)


@dataclass(frozen=True)
class Component:
    id: str
    name: str
    layer: str
    globs: tuple[str, ...]
    impact: str = ""
    migration: str = ""
    user_actions: tuple[str, ...] = ()

    def owns(self, path: str) -> bool:
        return any(fnmatch.fnmatchcase(path, g) for g in self.globs)


@dataclass(frozen=True)
class Mitigation:
    id: str
    description: str
    points: int


@dataclass(frozen=True)
class Profile:
    id: str
    project: str
    repo: str
    chain: str
    detect: tuple[str, ...]
    components: tuple[Component, ...] = field(default_factory=tuple)
    extends: str | None = None
    mitigations: tuple[Mitigation, ...] = ()
    # status: none | discussion | proposal | scheduled | activated
    migration_plan_status: str = "none"
    migration_plan_url: str = ""
    depth: int = 0  # inheritance depth, used to prefer specific profiles in auto-detection
    # Multi-repository projects: {checkout dir name: git URL}. Paths in globs
    # and detect are then relative to the parent directory holding the checkouts.
    repos: tuple[tuple[str, str], ...] = ()
    # Plain-language summary for business readers (dashboard): the main risk
    # in one sentence, and the plan with its timing in one sentence.
    headline: str = ""
    plan_note: str = ""
    # Ledger model, used to match playbook entries: "account" or "utxo".
    model: str = "account"
    # Extra repo-relative globs to skip, e.g. a vendored copy of another scanned project.
    exclude: tuple[str, ...] = ()

    def applies_to(self, root: Path) -> bool:
        return bool(self.detect) and all((root / p).exists() for p in self.detect)

    def component_for(self, path: str) -> Component | None:
        # Most specific glob wins: prefer components whose matching glob is longest.
        best: tuple[int, Component] | None = None
        for c in self.components:
            for g in c.globs:
                if fnmatch.fnmatchcase(path, g) and (best is None or len(g) > best[0]):
                    best = (len(g), c)
        return best[1] if best else None


def _read_yaml(package: str, name: str) -> dict:
    return yaml.safe_load(resources.files(package).joinpath(name).read_text(encoding="utf-8"))


def load_primitives(path: Path | None = None) -> list[Primitive]:
    data = yaml.safe_load(path.read_text()) if path else _read_yaml("pqcouncil.rules", "primitives.yaml")
    out = []
    for p in data["primitives"]:
        if p["status"] not in STATUS_ORDER:
            raise ValueError(f"unknown status {p['status']!r} for primitive {p['id']}")
        out.append(
            Primitive(
                id=p["id"],
                name=p["name"],
                family=p["family"],
                use=p["use"],
                status=p["status"],
                patterns=tuple(re.compile(x) for x in p["patterns"]),
                replacement=tuple(p.get("replacement", [])),
                note=" ".join(p.get("note", "").split()),
            )
        )
    return out


def load_layers() -> list[tuple[str, tuple[str, ...]]]:
    data = _read_yaml("pqcouncil.rules", "layers.yaml")
    return [(entry["layer"], tuple(entry["globs"])) for entry in data["layers"]]


def split_ref(url: str) -> tuple[str, str]:
    """`https://host/org/repo@<commit>` -> (url, commit). A pinned commit lets a
    profile scan the dependency version a chain actually runs (e.g. a fork of
    the Cosmos SDK pinned in go.mod) instead of the fork's default branch."""
    m = re.fullmatch(r"(.+?)@([0-9a-f]{7,40})", url or "")
    return (m.group(1), m.group(2)) if m else (url, "")


def generic_layer(path: str, layers: list[tuple[str, tuple[str, ...]]]) -> str:
    for layer, globs in layers:
        if any(fnmatch.fnmatchcase(path, g) for g in globs):
            return layer
    return "other"


PLAN_STATUSES = ("none", "discussion", "proposal", "scheduled", "activated")


def _component(c: dict) -> Component:
    return Component(
        id=c["id"],
        name=c["name"],
        layer=c["layer"],
        globs=tuple(c["globs"]),
        impact=" ".join(c.get("impact", "").split()),
        migration=" ".join(c.get("migration", "").split()),
        user_actions=tuple(c.get("user_actions", []) or []),
    )


def _merge(parent: dict, child: dict) -> dict:
    """Child profile overrides parent: scalars replace, components merge by id."""
    merged = {**parent, **{k: v for k, v in child.items() if k not in ("components", "mitigations")}}
    comps = {c["id"]: dict(c) for c in parent.get("components", [])}
    for c in child.get("components", []):
        comps[c["id"]] = {**comps.get(c["id"], {}), **c}
    for cid in child.get("remove_components", []) or []:
        comps.pop(cid, None)
    merged["components"] = list(comps.values())
    mits = {m["id"]: m for m in parent.get("mitigations", []) or []}
    mits.update({m["id"]: m for m in child.get("mitigations", []) or []})
    for mid in child.get("remove_mitigations", []) or []:
        mits.pop(mid, None)
    merged["mitigations"] = list(mits.values())
    if "migration_plan" not in child and child.get("chain") != parent.get("chain"):
        merged.pop("migration_plan", None)  # a fork does not inherit its parent's governance progress
    if "briefing" not in child and child.get("chain") != parent.get("chain"):
        merged.pop("briefing", None)
    return merged


def _resolve(pid: str, raw: dict[str, dict], seen: tuple[str, ...] = ()) -> tuple[dict, int]:
    if pid in seen:
        raise ValueError(f"profile inheritance cycle: {' -> '.join(seen + (pid,))}")
    if pid not in raw:
        raise ValueError(f"unknown parent profile {pid!r}")
    data = raw[pid]
    parent = data.get("extends")
    if not parent:
        return data, 0
    pdata, depth = _resolve(parent, raw, seen + (pid,))
    return _merge(pdata, data), depth + 1


def _profile_from_dict(pid: str, data: dict, depth: int = 0) -> Profile:
    plan = data.get("migration_plan") or {}
    status = plan.get("status", "none")
    if status not in PLAN_STATUSES:
        raise ValueError(f"profile {pid}: unknown migration_plan.status {status!r}")
    return Profile(
        id=pid,
        project=data["project"],
        repo=data.get("repo", "") or (next(iter((data.get("repos") or {}).values()), "")),
        chain=data.get("chain", ""),
        detect=tuple(data.get("detect", [])),
        components=tuple(_component(c) for c in data.get("components", [])),
        extends=data.get("extends"),
        mitigations=tuple(
            Mitigation(m["id"], " ".join(m["description"].split()), int(m["points"]))
            for m in data.get("mitigations", []) or []
        ),
        migration_plan_status=status,
        migration_plan_url=plan.get("url", ""),
        depth=depth,
        repos=tuple((data.get("repos") or {}).items()),
        headline=" ".join(((data.get("briefing") or {}).get("headline") or "").split()),
        plan_note=" ".join(((data.get("briefing") or {}).get("plan") or "").split()),
        model=data.get("model", "account"),
        exclude=tuple(data.get("exclude", []) or []),
    )


def _builtin_raw() -> dict[str, dict]:
    pkg = resources.files("pqcouncil.profiles")
    return {
        e.name[:-5]: yaml.safe_load(e.read_text(encoding="utf-8"))
        for e in sorted(pkg.iterdir(), key=lambda e: e.name)
        if e.name.endswith(".yaml")
    }


def load_profiles() -> list[Profile]:
    """Built-in profiles, most specific (deepest inheritance) first."""
    raw = _builtin_raw()
    out = []
    for pid in raw:
        data, depth = _resolve(pid, raw)
        out.append(_profile_from_dict(pid, data, depth))
    return sorted(out, key=lambda p: (-p.depth, p.id))


def load_profile_file(path: Path) -> Profile:
    """Load a profile from disk; `extends:` may name a built-in profile."""
    raw = _builtin_raw()
    raw[path.stem] = yaml.safe_load(path.read_text())
    data, depth = _resolve(path.stem, raw)
    return _profile_from_dict(path.stem, data, depth)
