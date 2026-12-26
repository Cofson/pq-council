from pathlib import Path

from pqcouncil import leaderboard

ROOT = Path(__file__).resolve().parents[1]


def test_readme_leaderboard_matches_the_score_lock():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert leaderboard.section(ROOT) in readme, (
        "README leaderboard is out of date: run python scripts/update_readme_leaderboard.py")


def test_rows_take_the_weakest_client_and_sort_by_score():
    lock = {"chains": {"a": {"score": 60, "breakdown": [["migration plan: proposal", 8]]},
                       "b": {"score": 45, "breakdown": [["migration plan: discussion", 3]]},
                       "c": {"score": 80, "breakdown": []}}}
    reg = {"coins": [{"rank": 1, "symbol": "TWO", "profiles": ["a", "b"]},
                     {"rank": 2, "symbol": "ONE", "profile": "c"},
                     {"rank": 3, "symbol": "TOK", "hosts": ["a"]}]}
    rows = leaderboard.rows(lock, reg)
    assert [(r["symbol"], r["score"], r["plan"]) for r in rows] == [("ONE", 80, "none found"), ("TWO", 45, "discussion")]
    assert "[a](reports/chains/a.md) + [b](reports/chains/b.md)" in leaderboard.render(lock, reg)


def test_documented_chains_are_listed_and_marked():
    from pqcouncil.documented import load_documented
    lock = {"chains": {}}
    reg = {"coins": [{"rank": 10, "symbol": "HYPE"}, {"rank": 86, "symbol": "PI"}]}
    out = leaderboard.render(lock, reg, load_documented())
    assert "| HYPE | closed source, scored from documentation | 48 | proposal |" in out
    assert "| PI | closed source, scored from documentation | 40 | none found |" in out
