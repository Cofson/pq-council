"""Stable, versioned JSON Schemas for the public API (docs/plan-2027.md, P8).

SCHEMA_VERSION changes only when a field is removed, renamed or changes type; adding a field keeps the version.
The schemas are written to /api/schema/v1/*.schema.json, every API file carries "schema_version", and a test
validates the built API against them, so a breaking change cannot ship by accident.
"""

from __future__ import annotations

SCHEMA_VERSION = "1"
BASE = "https://pqcouncil.com/api/schema/v1/"

_META = {
    "snapshot": {"type": ["string", "null"], "description": "CoinGecko ranking snapshot date (YYYY-MM-DD)."},
    "built": {"type": ["string", "null"], "description": "When the site was built (ISO 8601, UTC)."},
    "stale": {"description": "Freshness flags; check before quoting a score."},
    "license": {"type": "string"},
    "cite_as": {"type": "string"},
    "limits": {"type": "array", "items": {"type": "string"}},
    "schema_version": {"const": SCHEMA_VERSION},
}

_EVIDENCE = {
    "type": ["object", "null"],
    "required": ["level", "level_label", "level_rank", "artifacts", "derived"],
    "properties": {
        "level": {"enum": ["none", "announced", "specified", "in-code", "testnet", "mainnet-opt-in", "default"]},
        "level_label": {"type": "string"},
        "level_rank": {"type": "integer", "minimum": 0, "maximum": 6},
        "artifacts": {"type": "array", "items": {"type": "object", "required": ["kind", "ref", "url"],
                                                   "properties": {"kind": {"type": "string"}, "ref": {"type": "string"},
                                                                  "url": {"type": "string", "format": "uri"}}}},
        "derived": {"type": "boolean"},
        "via": {"type": ["string", "null"]},
        "reviewed": {"type": ["string", "null"]},
    },
}

ASSET = {
    "type": "object",
    "required": ["rank", "symbol", "name", "type", "coverage", "stage", "stage_label", "score", "evidence", "page"],
    "properties": {
        "rank": {"type": "integer", "minimum": 1},
        "symbol": {"type": "string"},
        "name": {"type": "string"},
        "type": {"type": "string"},
        "coverage": {"enum": ["client", "documented", "host", "none"]},
        "stage": {"type": "string", "description": "live, released, plan, discussion, none or na"},
        "stage_label": {"type": "string"},
        "score": {"type": ["integer", "null"], "minimum": 0, "maximum": 100},
        "headline": {"type": ["string", "null"]},
        "plan": {"type": ["string", "null"]},
        "plan_source": {"type": ["string", "null"]},
        "host_chains": {"type": "array", "items": {"type": "string"}},
        "evidence": _EVIDENCE,
        "score_history": {"type": "object", "description": "Per scanned client: reviewed score changes, oldest first."},
        "page": {"type": "string", "format": "uri"},
        "markdown": {"type": "string", "format": "uri"},
    },
}

SCHEMAS = {
    "assets.schema.json": {
        "$schema": "https://json-schema.org/draft/2020-12/schema", "$id": BASE + "assets.schema.json",
        "title": "PQ Council assets (CoinGecko top 100)", "type": "object", "required": ["schema_version", "assets"],
        "properties": {**_META, "assets": {"type": "array", "items": ASSET}},
    },
    "comparison.schema.json": {
        "$schema": "https://json-schema.org/draft/2020-12/schema", "$id": BASE + "comparison.schema.json",
        "title": "PQ Council comparison audit", "type": "object", "required": ["schema_version", "reviewed", "trackers", "rows"],
        "properties": {**_META, "reviewed": {"type": "string"}, "trackers": {"type": "object"},
                       "rows": {"type": "array", "items": {"type": "object",
                                                            "required": ["symbol", "ours", "cmc", "defillama", "verdict", "note"],
                                                            "properties": {"verdict": {"enum": ["agree", "we_updated", "we_are_stricter",
                                                                                                "we_found_more", "unverified"]}}}}},
    },
    "index.schema.json": {
        "$schema": "https://json-schema.org/draft/2020-12/schema", "$id": BASE + "index.schema.json",
        "title": "PQ Council API index", "type": "object", "required": ["schema_version", "endpoints", "llms_txt", "mcp"],
        "properties": {**_META, "endpoints": {"type": "object", "additionalProperties": {"type": "string", "format": "uri"}},
                       "llms_txt": {"type": "string"}, "mcp": {"type": "string"}, "schemas": {"type": "object"}},
    },
}
# Files that are documented but not yet pinned by a schema keep only the shared envelope.
ENVELOPE = {"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object", "required": ["schema_version"],
            "properties": _META}
