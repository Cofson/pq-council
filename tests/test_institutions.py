from pqcouncil import institutions

HTML = """<html><body>
<a href="/meine-allianz/">Meine Allianz</a>
<a href="https://login.example-insurer.com/auth?x=1"><span>Sign in</span></a>
<a href="https://broker.example-insurer.com/portal" aria-label="Broker portal"></a>
<a href="/about">About us</a>
<a href="mailto:x@y.z">Mail</a>
<a href="https://sso.example-insurer.com/oauth/login">&#8594;</a>
<a href="/meine-allianz/">Meine Allianz</a>
</body></html>"""


def test_candidates_from_html():
    c = institutions.candidates_from_html(HTML, "https://www.allianz.de/")
    hosts = [x["host"] for x in c]
    assert hosts == ["www.allianz.de", "login.example-insurer.com", "broker.example-insurer.com", "sso.example-insurer.com"]
    assert c[0]["same_host_as_page"] and not c[1]["same_host_as_page"]
    assert c[3]["matched"] == "address"


def test_discover_records_errors_and_candidates():
    reg = {"insurers": [{"number": 1, "name": "A", "sites": ["https://a.example", "https://b.example"]}]}

    def fake(url):
        if url == "https://a.example":
            return 200, url, HTML, ""
        return None, url, "", "URLError: timed out"

    found = institutions.discover(reg, fetcher=fake)
    pages = found[0]["pages"]
    assert pages[0]["status"] == 200 and len(pages[0]["candidates"]) == 4
    assert pages[1]["error"].startswith("URLError")
    md = institutions.discover_markdown(found)
    assert "1 institutions, 2 pages fetched, 1 pages failed, 0 institutions with no candidate" in md
    assert "`login.example-insurer.com`" in md
