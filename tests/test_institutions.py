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


def test_registry_hosts_and_probe_summary():
    reg = {"insurers": [
        {"number": 1, "name": "A", "hosts": {"homepage": "a.example", "login": "login.a.example"}},
        {"number": 2, "name": "B", "hosts": {"homepage": "b.example", "login": "a.example"}},
        {"number": 3, "name": "C", "hosts": {"homepage": "c.example"}},
        {"number": 4, "name": "D", "hosts": {"homepage": "d.example"}},
    ]}
    assert institutions.registry_hosts(reg) == ["a.example", "login.a.example", "b.example", "c.example", "d.example"]
    probe = [{"host": "a.example", "hybrid": True}, {"host": "login.a.example", "hybrid": True},
             {"host": "b.example", "hybrid": False}, {"host": "c.example", "hybrid": False},
             {"host": "d.example", "hybrid": False, "error": "timeout"}]
    s = institutions.probe_summary(reg, probe)
    assert s["counts"] == {"all_hybrid": 1, "some_hybrid": 1, "none_hybrid": 1, "no_answer": 1}
    md = institutions.probe_summary_markdown(s)
    assert "| 2 | B | `b.example` classical | `a.example` hybrid |" in md


def test_insurer_registry_hosts_are_sourced():
    import yaml
    from pathlib import Path
    reg = yaml.safe_load((Path(__file__).parents[1] / "registry" / "insurers-iaig-2026.yaml").read_text())
    for i in reg["insurers"]:
        assert i["hosts"]["homepage"], i["name"]
        for kind in i["hosts"]:
            assert kind in i["host_sources"], (i["name"], kind)
        if "login" in i["hosts"]:
            src = i["host_sources"]["login"]
            assert src["page"].startswith("https://") and src["link"].startswith("https://") and src["kind"]
            assert i["hosts"]["login"] in src["link"], i["name"]


def test_every_insurer_has_a_login_host_or_a_recorded_search():
    import yaml
    from pathlib import Path
    reg = yaml.safe_load((Path(__file__).parents[1] / "registry" / "insurers-iaig-2026.yaml").read_text())
    for i in reg["insurers"]:
        if "login" in i["hosts"]:
            assert "login_search" not in i, i["name"]
            continue
        s = i.get("login_search")
        assert s and s["pages"] and all(p.startswith("https://") for p in s["pages"]) and s["result"], i["name"]
