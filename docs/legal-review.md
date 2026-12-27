# Legal and terms review

Reviewed 24 December 2026. This is a checklist of what the project uses and what each source's terms say, written by the maintainers. It is not legal advice; items marked **open** need the maintainer's decision or a lawyer.

## Data sources

| Source | What we use | What its terms require | Status |
|---|---|---|---|
| CoinGecko API (Demo key) | Name, ticker and market-cap rank of the top 100, refreshed by the `registry` workflow; no prices | The Demo plan requires attribution ("Powered by CoinGecko", linked). The API terms discourage caching, ask that a cache be refreshed at least every 24 hours (clause 6.1.1) and restrict copying, storing and redistributing data (clauses 4.1.6, 6.2) | Attribution added on every page. **Open:** the committed snapshot in `registry/coingecko-top100.yaml` keeps rank, name and ticker between refreshes. Options: refresh more often, ask CoinGecko for written confirmation that a rank list in an open-source repository is fine, or keep only CoinGecko ids and rebuild names at build time |
| Etherscan API (free key) | Role registries on Ethereum from event logs (AccessControl members, wards, timelock roles), in `data/key-holders.json` | Terms of 1 October 2026: the Free plan is "Personal & Research use" only, and apps offered to third parties, even free, count as commercial use. Any display of API data or derived results needs a visible, linked "Powered by Etherscan.io APIs". Redistribution of data or output needs written approval | Attribution added on token pages, the method page and `NOTICE`. **Open, the most important item:** a public site with a public data file is probably outside the Free plan. Options: (a) ask Etherscan for written approval for a non-commercial open-source research site; (b) move log queries to a source whose terms allow it (Blockscout's open API, or an RPC provider that serves whole-history `eth_getLogs`); (c) a paid plan. Until decided, the weekly batch keeps working as before |
| PostQuantumSecurity.org bank tracker | Bank list and first hosts (`registry/largest-banks-2026.yaml`) | CC BY 4.0: credit, a link to the licence, and a note if changes were made | Credit was already given; the licence is now linked and the list is marked as adapted |
| Companies' own pages, reports, press | Customer figures, published plans, evidence notes | Copyright in the pages; facts are not protected | We store links, facts and our own one-line summaries, with at most a short quotation to identify a source. Fine as is |

## TLS probing

The probe makes three ordinary TLS handshakes per host and run (one offering only the hybrid group, one ordinary, one allowing only TLS 1.0 and 1.1) and, since security track V3.4, one `HEAD /` request on the ordinary connection to read the HSTS header: headers only, no body, no redirects followed, a User-Agent that names PQ Council. It signs in nowhere and submits nothing. The HEAD request can be turned off with `-no-hsts` if a reviewer prefers handshakes only. Since the monthly schedule (one run per sector per month, plus manual runs) each host sees a handful of handshakes a month. Website terms of banks and companies typically restrict automated access to content (scraping, crawling, framing), not connection set-up, and PostQuantumSecurity.org and academic scans publish the same kind of measurement. **Open:** nobody has read every listed company's terms; a lawyer can confirm the general position once rather than per site.

## Publishing scores about named companies

- Scores rest on reproducible measurements and the company's own public documents; the method and code are public.
- Every page says what the score cannot see, carries the disclaimer (not a security rating, audit or investment advice) and links a correction form.
- "Not found" entries carry a `searched` note, so absence of evidence is not presented as absence of work.
- Added with this review: a statement on every page that the project is not affiliated with, sponsored or endorsed by anyone listed, and that names and marks belong to their owners.
- **Open:** a lawyer's view on publishing comparative scores about named banks and companies (unfair-competition and defamation rules differ by country). The safeguards above are the usual ones.

## Paid reviews and independence

PQ Council is non-commercial and has no revenue. Its maintainer separately offers readiness reviews to crypto projects through his own consulting business; the review page (`review.html`) says so and carries no price. To keep the tracker credible:

- A review never changes a score or star. Scores change only through public evidence, by the same rules for everyone.
- Findings that would change a score are not kept private: the client publishes the evidence, and it is scored like anyone else's.
- Clients are named only with their permission, and being a client is never shown on a score page.

These rules are stated on the review page.

## The site itself

- No accounts, analytics, advertising, third-party scripts or cookies; the theme choice is kept in local storage. A privacy section is now on the method page. GitHub Pages processes visitors' IP addresses as the host.
- Licence: code under Apache-2.0; `NOTICE` says third-party data keeps its own terms.
- No terms-of-use page is needed for a read-only site without accounts; the disclaimer and the data-sources section cover what users need to know. **Open:** add a short terms page if a lawyer recommends one.

## X brand account

Posting through the official API is allowed. X asks automated accounts to carry the "Automated" label, which needs a managing account; the maintainer decided on 24 December 2026 to leave it for later. **Open.**
