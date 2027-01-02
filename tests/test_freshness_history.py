"""P3 freshness and P4 score history (docs/plan-2027.md)."""

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from pqcouncil import freshness as fr
from pqcouncil import history

ROOT = Path(__file__).parents[1]


def _commit(repo: Path, lock: dict, msg: str, date: str) -> None:
    (repo / "data").mkdir(exist_ok=True)
    (repo / "data" / "score-lock.json").write_text(json.dumps(lock))
    env = {"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date, "PATH": "/usr/bin:/bin:/usr/local/bin"}
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", msg], cwd=repo, check=True, env=env)


def test_history_records_only_score_changes_with_reasons(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    base = [["baseline", 100], ["Shor-broken crypto", -60]]
    _commit(tmp_path, {"chains": {"a": {"score": 40, "breakdown": base}}}, "First lock", "2026-12-05T10:00:00")
    _commit(tmp_path, {"chains": {"a": {"score": 40, "breakdown": base, "note": "x"}}}, "Note only", "2026-12-06T10:00:00")
    _commit(tmp_path, {"chains": {"a": {"score": 48, "breakdown": base + [["migration plan: proposal", 8]]}}},
            "A: plan counts as proposal", "2026-12-10T10:00:00")
    h = history.build(tmp_path)["a"]
    assert [(c.date, c.previous, c.score) for c in h] == [("2026-12-05", None, 40), ("2026-12-10", 40, 48)]
    assert h[1].reason == "A: plan counts as proposal" and h[1].added == ["migration plan: proposal (+8)"]
    assert h[1].to_dict()["delta"] == 8 and h[0].to_dict()["delta"] is None


def test_history_without_git_is_empty(tmp_path):
    assert history.build(tmp_path) == {}


def test_links_are_collected_and_classified():
    urls = fr.collect_links(ROOT)
    assert len(urls) == len(set(urls)) > 30 and all(u.startswith("https://") for u in urls)
    assert fr.is_ok(200) and fr.is_ok(301) and fr.is_ok(403) and not fr.is_ok(404) and not fr.is_ok(0)
    res = fr.run_links(ROOT, check=lambda u: 404 if "bips" in u else 200)
    assert any(not v["ok"] for v in res["links"].values()) and res["checked"] == fr.today()


def test_watch_records_a_baseline_then_triggers_on_new_releases_and_specs():
    def gh_v1(path, token):
        if path.endswith("releases/latest"):
            return {"tag_name": "v1", "published_at": "2026-12-01T00:00:00Z", "html_url": "https://example.com/v1"}
        return {"items": [{"number": 1, "title": "PQ thing", "html_url": "https://example.com/pr/1"}]}
    state, triggers = fr.run_watch(ROOT, {}, gh=gh_v1)
    assert triggers == [] and state["releases"] and state["specs"]  # first run: baseline only

    def gh_v2(path, token):
        r = gh_v1(path, token)
        return {**r, "tag_name": "v2"} if path.endswith("releases/latest") else r
    state2, triggers2 = fr.run_watch(ROOT, state, gh=gh_v2)
    kinds = {t.kind for t in triggers2}
    assert kinds == {"release", "spec"} and all(v["tag"] == "v2" for v in state2["releases"].values())
    assert any(t.issue_title().startswith("Re-review ") for t in triggers2)


def test_median_time_to_update_needs_three_closed_issues():
    now = datetime(2027, 1, 10, tzinfo=timezone.utc)
    issue = lambda o, c: {"created_at": f"2027-01-0{o}T00:00:00Z", "closed_at": c and f"2027-01-0{c}T00:00:00Z"}  # noqa: E731
    few = fr.median_days([issue(1, 3), issue(2, 4), issue(3, None)], now)
    assert few["median_days"] is None and few["closed"] == 2 and few["open"] == 1
    enough = fr.median_days([issue(1, 3), issue(2, 6), issue(3, 4)], now)
    assert enough["median_days"] == 2.0 and enough["closed"] == 3
