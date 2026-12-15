import re
from datetime import datetime, timezone

from pqcouncil import news

RSS = """<?xml version="1.0"?><rss version="2.0"><channel><title>t</title>
<item><title>Design for a post-quantum upgrade</title><link>https://example.org/a</link><pubDate>Mon, 07 Dec 2026 10:00:00 +0000</pubDate></item>
<item><title>Fee market thoughts</title><link>https://example.org/b</link><pubDate>Mon, 07 Dec 2026 11:00:00 +0000</pubDate></item>
<item><title>Old quantum post</title><link>https://example.org/c</link><pubDate>Mon, 01 Jun 2026 11:00:00 +0000</pubDate></item>
</channel></rss>"""

ATOM = """<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom"><title>t</title>
<entry><title>SHRINCS parameters</title><link rel="alternate" href="https://example.org/d"/><updated>2026-12-10T08:00:00Z</updated></entry>
</feed>"""


def test_parse_rss_and_atom():
    r = news.parse_feed(RSS, "f", "bitcoin")
    assert [i.url for i in r] == ["https://example.org/a", "https://example.org/b", "https://example.org/c"]
    assert r[0].date == "2026-12-07"
    a = news.parse_feed(ATOM, "g", "bitcoin")
    assert a[0].title == "SHRINCS parameters" and a[0].date == "2026-12-10"


def test_collect_filters_dates_and_failures():
    rules = {"feeds": [{"name": "rss", "url": "u1", "filter": True}, {"name": "atom", "url": "u2", "filter": False},
                       {"name": "down", "url": "u3"}]}

    def fetcher(url):
        if url == "u3":
            raise OSError("down")
        return {"u1": RSS, "u2": ATOM}[url]

    out = news.collect(rules, fetcher=fetcher, now=datetime(2026, 12, 15, tzinfo=timezone.utc))
    titles = [i["title"] for i in out["items"]]
    assert titles == ["SHRINCS parameters", "Design for a post-quantum upgrade"]  # keyword filter + 60-day window
    assert {f["feed"]: f["ok"] for f in out["feeds"]} == {"rss": True, "atom": True, "down": False}


def test_curated_entries_are_complete_and_short():
    rules = news.load_rules()
    assert len(rules["curated"]) >= 8
    for c in rules["curated"]:
        assert re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", c["date"]), c
        assert c["url"].startswith("https://") and c["who"] and c["title"]
        assert len(c["summary"]) <= 420, c["title"]  # a summary, not a copy
    for f in rules["feeds"]:
        assert f["url"].startswith("https://")
