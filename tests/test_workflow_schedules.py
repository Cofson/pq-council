"""Every institution workflow runs once a month on its own day and can still be run by hand."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DAYS = {"banks": 1, "insurers": 2, "payments": 3, "fmi": 4, "neobanks": 5, "custodians": 6}


def test_institution_workflows_are_monthly_on_separate_days():
    for name, day in DAYS.items():
        wf = yaml.safe_load((ROOT / ".github" / "workflows" / f"{name}.yml").read_text())
        on = wf[True] if True in wf else wf["on"]  # PyYAML reads the key `on` as True
        assert "workflow_dispatch" in on, name
        assert on["schedule"] == [{"cron": f"17 3 {day} * *"}], name


def test_reports_workflow_is_weekly_and_copies_from_the_batch_artifact():
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "reports.yml").read_text())
    on = wf[True] if True in wf else wf["on"]
    assert "workflow_dispatch" in on and on["schedule"] == [{"cron": "17 5 * * 0"}]
    assert wf["permissions"] == {"contents": "write", "pull-requests": "write", "actions": "read"}
    text = (ROOT / ".github" / "workflows" / "reports.yml").read_text()
    assert "pq-readiness-reports" in text and "scripts/open_pr.sh" in text and "pqcouncil batch" not in text


def test_workflows_use_node24_action_versions():
    old = ("actions/checkout@v4", "actions/setup-python@v5", "actions/setup-go@v5", "actions/upload-artifact@v4")
    for wf in (ROOT / ".github" / "workflows").glob("*.yml"):
        text = wf.read_text()
        for ref in old:
            assert ref not in text, f"{wf.name} still uses {ref} (Node.js 20)"


def test_publish_workflow_rebuilds_from_the_batch_artifact_without_scanning():
    text = (ROOT / ".github" / "workflows" / "publish.yml").read_text()
    wf = yaml.safe_load(text)
    on = wf[True] if True in wf else wf["on"]
    assert "workflow_dispatch" in on and on["push"]["branches"] == ["main"]
    assert "pq-readiness-reports" in text and "pqcouncil site" in text and "deploy-pages" in text
    assert "pqcouncil batch" not in text and "pqcouncil keyholders" not in text


def test_batch_scans_with_eight_jobs():
    assert "--jobs 8" in (ROOT / ".github" / "workflows" / "batch.yml").read_text()


def test_publish_downloads_outside_the_committed_reports_folder():
    text = (ROOT / ".github" / "workflows" / "publish.yml").read_text()
    assert "-D /tmp/batch-reports" in text and "-D reports" not in text


def test_batch_restores_and_saves_the_scan_cache():
    text = (ROOT / ".github" / "workflows" / "batch.yml").read_text()
    # Any version: Dependabot keeps the actions current.
    assert "actions/cache/restore@v" in text and "actions/cache/save@v" in text
    assert "--cache-dir /tmp/pqc-cache" in text
