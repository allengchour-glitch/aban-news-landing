"""Prüft den tatsächlichen Workflow einschließlich des manuellen Bestätigungstexts."""

import os
import subprocess
from pathlib import Path

import pytest
import yaml

WORKFLOWS = Path(__file__).resolve().parents[2] / ".github" / "workflows"


def workflow(name):
    return yaml.safe_load((WORKFLOWS / f"luxestyle-growth-{name}.yml").read_text(encoding="utf-8"))


def test_ci_uses_checked_package_and_required_gates():
    ci = workflow("ci")
    assert ci["permissions"] == {"contents": "read"}
    assert set(ci["on"]) == {"push", "pull_request"}
    assert all("luxestyle-growth/**" in event["paths"] for event in ci["on"].values())
    steps = ci["jobs"]["pruefen"]["steps"]
    assert steps[0]["with"]["persist-credentials"] is False
    assert (
        next(s for s in steps if "actions/setup-python" in s.get("uses", ""))["with"][
            "python-version"
        ]
        == "3.12"
    )
    commands = "\n".join(step.get("run", "") for step in steps)
    for gate in ("ruff check .", "mypy --strict", "--cov-fail-under=85", "git grep"):
        assert gate in commands
    assert "--apply" not in commands


@pytest.mark.parametrize(
    ("event", "confirmation", "expected"),
    [
        ("schedule", "", "vorschau"),
        ("schedule", "BEISPIELBERICHT SPEICHERN", "vorschau"),
        ("workflow_dispatch", "", "vorschau"),
        ("workflow_dispatch", "BEISPIELBERICHT SPEICHERN", "beispiel"),
        ("workflow_dispatch", "beispielbericht speichern", None),
        ("workflow_dispatch", "$(touch unerwartet)", None),
    ],
)
def test_confirmation_script(tmp_path, event, confirmation, expected):
    steps = workflow("berichte")["jobs"]["berichten"]["steps"]
    assert steps[0]["id"] == "modus"
    assert "inputs.bestaetigung" in steps[0]["env"]["BESTAETIGUNG"]
    output = tmp_path / "outputs"
    result = subprocess.run(
        ["bash", "-eu", "-c", steps[0]["run"]],
        cwd=tmp_path,
        env={
            **os.environ,
            "ANLASS": event,
            "BESTAETIGUNG": confirmation,
            "GITHUB_OUTPUT": str(output),
        },
        capture_output=True,
        check=False,
    )
    if expected is None:
        assert result.returncode != 0
        assert not output.exists()
    else:
        assert result.returncode == 0
        assert output.read_text().strip() == f"modus={expected}"
    assert not (tmp_path / "unerwartet").exists()


def test_daily_preview_and_manual_artifact_rules():
    config = workflow("berichte")
    assert set(config["on"]) == {"schedule", "workflow_dispatch"}
    assert config["on"]["schedule"] == [{"cron": "23 5 * * *"}]
    assert config["permissions"] == {"contents": "read"}
    assert config["concurrency"]["cancel-in-progress"] is False
    steps = config["jobs"]["berichten"]["steps"]
    preview = next(step for step in steps if "--vorschau html" in step.get("run", ""))
    assert "--vorschau kurz" in preview["run"]
    assert "--apply" not in preview["run"]
    assert preview["if"] == "steps.modus.outputs.modus == 'vorschau'"
    writes = [step for step in steps if "--apply" in step.get("run", "")]
    assert len(writes) == 1
    assert (
        writes[0]["if"]
        == "github.event_name == 'workflow_dispatch' && steps.modus.outputs.modus == 'beispiel'"
    )
    commands = "\n".join(step.get("run", "") for step in steps)
    assert "${{ inputs." not in commands
    assert "--daten" not in commands
    assert "secrets." not in str(config)
    upload = next(step for step in steps if "actions/upload-artifact" in step.get("uses", ""))
    assert upload["with"]["path"].splitlines() == [
        "${{ runner.temp }}/luxe-beispiel/reports/index.html",
        "${{ runner.temp }}/luxe-beispiel/reports/kurz.md",
    ]
    assert upload["with"]["retention-days"] == 7
