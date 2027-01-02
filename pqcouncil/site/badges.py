"""Embeddable readiness badges (docs/plan-2027.md, P5).

One flat SVG per asset at /badges/<asset>.svg showing stage, score and evidence level, rebuilt with the site, so an
embedded badge always shows today's data. The badge links back to the asset page; it is not an endorsement.
"""

from __future__ import annotations

from html import escape

SITE = "https://pqcouncil.com/"
# Colours by score band, matching the site's bands (A >= 80, B >= 60, C >= 40).
BAND_COLOURS = [(80, "#2e7d32"), (60, "#558b2f"), (40, "#b26a00"), (0, "#c62828")]
NO_SCORE = "#6b7280"


def _width(text: str) -> int:
    """Approximate rendered width of 11px Verdana-like text, as shields-style badges do."""
    return int(sum(7.2 if c.isupper() or c.isdigit() else 6.1 if c != " " else 3.4 for c in text)) + 12


def colour(score: int | None) -> str:
    if score is None:
        return NO_SCORE
    return next(c for floor, c in BAND_COLOURS if score >= floor)


def badge_text(stage_label: str, score: int | None, evidence_label: str | None) -> str:
    parts = [stage_label]
    if score is not None:
        parts.append(f"{score}/100")
    if evidence_label:
        parts.append(evidence_label)
    return " · ".join(parts)


def badge_svg(symbol: str, stage_label: str, score: int | None, evidence_label: str | None) -> str:
    left = "PQ readiness"
    right = badge_text(stage_label, score, evidence_label)
    lw, rw = _width(left), _width(right)
    w = lw + rw
    title = escape(f"{symbol}: {right}. PQ Council, pqcouncil.com")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="20" role="img" aria-label="{title}">'
            f"<title>{title}</title>"
            f'<rect width="{lw}" height="20" fill="#1f2937"/><rect x="{lw}" width="{rw}" height="20" fill="{colour(score)}"/>'
            f'<g fill="#fff" font-family="Verdana,DejaVu Sans,sans-serif" font-size="11" text-anchor="middle">'
            f'<text x="{lw / 2:.1f}" y="14">{escape(left)}</text><text x="{lw + rw / 2:.1f}" y="14">{escape(right)}</text>'
            f"</g></svg>")


def badge_name(slug: str) -> str:
    """asset-sol.html -> badges/asset-sol.svg"""
    return "badges/" + slug[:-5] + ".svg"


def snippets(name: str, slug: str) -> dict:
    img, page = SITE + badge_name(slug), SITE + slug
    return {"markdown": f"[![Post-quantum readiness: {name}]({img})]({page})",
            "html": f'<a href="{page}"><img src="{img}" alt="Post-quantum readiness: {escape(name)}" height="20"></a>'}
