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
