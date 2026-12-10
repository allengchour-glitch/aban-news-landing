from pathlib import Path

from typer.testing import CliRunner

from luxestyle_growth.cli import app, global_options


def test_three_offline_feeds_and_default_dry_run(tmp_path: Path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()
    args = ["feeds", "bauen", "--ziel", "alle"]
    before = runner.invoke(app, args)
    assert before.exit_code == 0, before.exception
    assert not list(tmp_path.iterdir())
    limited = runner.invoke(app, global_options([*args, "--apply", "--max", "1"]))
    assert limited.exit_code != 0
    assert not list(tmp_path.iterdir())
    result = runner.invoke(app, global_options([*args, "--apply"]))
    assert result.exit_code == 0, result.exception
    for suffix in ("*.xml", "*.tsv", "*.csv"):
        assert list(tmp_path.rglob(suffix)), suffix


def test_validierung_liest_die_vorhandene_datei(tmp_path: Path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()
    built = runner.invoke(app, global_options(["feeds", "bauen", "--ziel", "google", "--apply"]))
    assert built.exit_code == 0, built.exception
    file = next(tmp_path.rglob("*.xml"))
    file.write_text("<kaputt>", encoding="utf-8")
    result = runner.invoke(app, ["feeds", "validieren", "--ziel", "google", "--ordner", str(tmp_path)])
    assert result.exit_code != 0
    assert "Trockenlauf" in result.stdout and file.read_text() == "<kaputt>"
