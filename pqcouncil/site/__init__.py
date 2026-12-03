"""Static dashboard for business readers, built from the batch output.

`build_site(reports, registry, out)` reads reports/index.json, the per-chain
JSON reports and the built-in profiles, and writes a self-contained static
site (no external scripts) that GitHub Pages can serve:

    index.html          overview: migration stage per chain, all top-100 assets
    asset-<sym>.html    plain-language briefing per asset
    portfolio.html      portfolio exposure report (client-side, print to PDF)
    method.html         how stages and progress are measured, limits
    data.json           the data behind the pages
"""

from pqcouncil.site.build import build_site

__all__ = ["build_site"]
