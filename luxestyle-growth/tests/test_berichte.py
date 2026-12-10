from decimal import Decimal
from pathlib import Path

from typer.testing import CliRunner

from luxestyle_growth.berichte import _amount, weekly
from luxestyle_growth.cli import app
from luxestyle_growth.config import Settings
from luxestyle_growth.daten import load_snapshot


def test_weekly_stdout_files_short_and_undo(tmp_path: Path) -> None:
    runner = CliRunner()
    root = ["--arbeitsordner", str(tmp_path)]
    command = ["bericht", "woechentlich"]

    def call(*args: str) -> str:
        outcome = runner.invoke(app, [*root, *args])
        assert outcome.exit_code == 0, outcome.exception
        return outcome.stdout

    assert "Trockenlauf" in call(*command)
    html = call(*command, "--vorschau", "html")
    brief = call(*command, "--vorschau", "kurz")
    assert "Synthetische Beispieldaten" in html and "04.12.2026" in html and "10.12.2026" in html
    assert html.lower().strip().startswith("<!doctype html")
    assert "190" in html and "unbekannt" in html and "/products/velotasche" in html
    assert "CHF" in html and "TikTok" in html and "Instagram" in html
    assert len(brief.splitlines()) <= 25
    assert brief.count("luxestyle-growth ") == 5
    assert not list(tmp_path.iterdir())
    assert runner.invoke(app, [*root, "--apply", *command, "--vorschau", "html"]).exit_code != 0
    assert not list(tmp_path.iterdir())
    call("--apply", *command)
    assert (tmp_path / "reports/index.html").read_text() == html
    assert (tmp_path / "reports/kurz.md").read_text() == brief
    assert "bereits aktuell" in call("--apply", *command)


def test_anonymous_top_content_requires_timeframe_and_consent(tmp_path: Path) -> None:
    snap = load_snapshot()
    for update in ({"content_consent_only": False}, {"metrics_start": None}):
        data = snap.model_copy(
            update={**update, "funnel_basis": None, "content_views": {"/pruefstichwort": 123}}
        )
        result = weekly(data, tmp_path, Settings.from_env()).files
        assert "pruefstichwort" not in result["reports/index.html"]
        assert "unbekannt" in result["reports/index.html"]


def test_actionable_plan_with_incomplete_inputs(tmp_path: Path) -> None:
    (tmp_path / "feeds").mkdir()
    data = load_snapshot().model_copy(
        update={
            "products": [],
            "collections": {},
            "orders": [],
            "funnel": {},
            "funnel_basis": None,
            "history_complete": False,
            "metrics_start": None,
            "is_fixture": False,
        }
    )
    outputs = weekly(data, tmp_path, Settings.from_env()).files
    short = outputs["reports/kurz.md"]
    assert "Feedfehler eingrenzen" in short and "Zielerreichung unbekannt" in short
    assert "analyse attribution" in short and "seo inhalte" in short
    assert "Lokaler SQLite-Datenstand" in short and "unbekannt" in short
    assert _amount(Decimal(2), ratio=True) == "2.00 ×"
