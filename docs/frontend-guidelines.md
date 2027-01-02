# Frontend guidelines

How every page of pqcouncil.com looks and behaves. The site is static HTML from `pqcouncil/site/build.py` with one stylesheet,
`pqcouncil/site/static/style.css`. A pull request that changes a page follows these rules; a reviewer checks them.

## Principles

1. **Little text, many actions.** A page says what it shows in a short heading and lets the data carry the rest. Explanations
   live on the Method and Learn pages, or in a collapsed `<details>`, not in paragraphs above the data.
2. **Aligned.** Every block sits on the same content width (`.wrap`, 1240 px) and left edge. Rows of cards have equal heights.
3. **Uniform.** The same thing looks the same on every page: one button, one stage badge, one score bar, one card.
4. **Phone first.** Every page works at 390 px wide with no sideways scrolling of the page itself.

## Navigation

- Header tabs, in this order: **Blockchain · Traditional finance · Security · News · Learn**. The order lives in `SECTIONS`.
- A tab's first page is where the tab leads; its other pages form the sub-navigation under the header.
  - Blockchain: Overview, Portfolio report, Playbook.
  - Traditional finance: Overview.
  - Security: Bridges, Wallets, PQ libraries.
  - Learn: Explainer, Learning path, Chain vs bank, Method.
- The Method page is also linked from the footer and from the home page.
- On screens 760 px wide or less, the tabs fold behind a menu button (three lines), and the sub-navigation scrolls sideways
  in one row instead of wrapping.

## Buttons (calls to action)

Every action is a button: a link styled with the `.btn` class (or a `<button>` for in-page actions). There are no text links
with arrows ("All chains →") for actions.

| Class | Looks | Use |
|---|---|---|
| `.btn` | outline | default: every secondary action ("Check my portfolio", "Bridges", "All news") |
| `.btn.primary` | filled blue | the main action of a section; at most one per section |
| `.btn.light` | filled white (dark in the light theme) | the second choice of a main pair, next to a primary (home page: Blockchain and Traditional finance) |
| `.btn.block` | full width | on phones, when the button is the only thing in its row |

- All buttons have the same height (44 px, also the minimum touch target), radius (10 px) and type (15 px, semibold).
- Labels are short verbs or destinations, without arrows.
- Two buttons next to each other never repeat a label that is already one screen away; each block offers a different action.
- On phones, buttons in the home page rows take the full width.

## Not buttons

- **Filter chips** (stage, sector): pill-shaped toggles with `aria-pressed`; they filter the page, they do not navigate.
- **Navigation links** in the header, sub-navigation and footer.
- **Table rows** may be links as a whole, with a `→` at the end of the row; the arrow belongs to the row, not to a button.
- **Links inside text** stay underlined text links.

## Naming

- "Blockchain" for networks and tokens (CoinGecko top 100), "Traditional finance" for banks, insurers, payment networks,
  market infrastructure, neobanks and token issuers. Do not use "Web3", "Crypto" or "Financial system" as section names.
- Page addresses do not change when a name changes (`crypto.html`, `institutions.html`), so links from elsewhere keep working.

## Checking a change

Build the site (`pqcouncil site registry/coingecko-top100.yaml --reports reports --out site`, then `python -m http.server -d site 8000`), then look at each changed page at 1440 px and at 390 px wide, in the
dark and the light theme. The page must not scroll sideways at 390 px.

## Agents

AI agents read the site as often as people do. They get the same facts in a format made for them, written at build time
by `pqcouncil/site/agents.py` from the same data as the pages:

| File | What it holds |
|---|---|
| `/llms.txt` | What PQ Council is, key figures, how an agent should use and cite the site, links to everything below, limits ([llmstxt.org](https://llmstxt.org) format) |
| `/llms-full.txt` | Method, every asset, every institution, bridges, wallets and libraries in one file |
| `/<page>.md` | A markdown twin of each page: overviews, method, news, security pages, every asset and every institution; the explainer, learning path, playbook and disclosure checklist are their own markdown sources |
| `/api/*.json` | `index`, `assets`, `institutions`, `bridges`, `wallets`, `libraries`, `news`, each with snapshot, build time, staleness, licence, how to cite and limits |
| `/robots.txt`, `/sitemap.xml` | Everyone welcome; every page and agent file listed |

Each HTML page links its markdown twin, `llms.txt` and the API in `<head>` (`rel="alternate"`), and the footer links them
for people. **Rule:** agent files never state a fact the pages do not. Different format, same facts; serving different
facts to agents than to people is cloaking and would make agents and search engines distrust the site.

## Footer

- One row of plain links (Method, GitHub, X, Contact, llms.txt, JSON API, Sources and terms, Privacy), wrapping on small screens; no paragraphs of link text.
- One muted meta line: data snapshot, build time, tool commit, licence and the CoinGecko attribution (the attribution stays visible).
- The disclaimer and the non-affiliation notice sit in a collapsed `<details>` whose summary says the key point ("Not a security rating, audit or investment advice").
- Target height on a 390 px phone: about 150 px. Add a link only if it earns its place.

