"""scripts/pr_report.py: the PR body a probe workflow opens for its snapshot branch."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("pr_report", Path(__file__).resolve().parents[1] / "scripts" / "pr_report.py")
pr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pr)


def test_changes_lists_moves_and_lost_scores():
    old = {"banks": [{"name": "A", "score": 40, "hosts": {"homepage": "classical"}},
                     {"name": "B", "score": 40, "hosts": {"homepage": "classical", "login": "classical"}},
                     {"name": "C", "score": 50, "hosts": {"homepage": "hybrid"}}]}
    new = {"banks": [{"name": "A", "score": 40, "hosts": {"homepage": "classical"}},
                     {"name": "B", "score": None, "hosts": {}},
                     {"name": "C", "score": 50, "hosts": {"homepage": "hybrid", "login": "hybrid"}},
                     {"name": "D", "score": 45, "hosts": {"homepage": "hybrid"}}]}
    lines, lost = pr.changes(old, new)
    assert lost == ["B"]
    assert any(l.startswith("| B | 40 (homepage classical, login classical) | None | no answer |") for l in lines)
    assert any(l.startswith("| C | 50 (homepage hybrid) | 50 | homepage hybrid, login hybrid |") for l in lines)
    assert any(l.startswith("| D | new | 45 |") for l in lines)
    assert not any(l.startswith("| A |") for l in lines)


def test_body_warns_and_stays_under_the_limit(tmp_path, monkeypatch):
    import json
    lock = tmp_path / "lock.json"
    lock.write_text(json.dumps({"published": True, "banks": [{"name": "B", "score": None, "hosts": {}}]}))
    monkeypatch.setattr(pr, "main_lock", lambda path: {"banks": [{"name": "B", "score": 40, "hosts": {"homepage": "classical"}}]})
    summary = tmp_path / "s.md"
    summary.write_text("x" * 70000)
    monkeypatch.setattr("sys.argv", ["pr_report.py", "--lock", str(lock), "--summary", str(summary)])
    out = []
    monkeypatch.setattr("sys.stdout.write", lambda s: out.append(s))
    assert pr.main() == 0
    body = "".join(out)
    assert "Do not merge without review" in body and "published: true" in body and len(body) < 65536
