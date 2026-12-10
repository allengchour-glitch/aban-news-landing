from typer.testing import CliRunner

from luxestyle_growth.cli import app, global_options


def test_ping_offline(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    result = CliRunner().invoke(app, ["ping"])
    assert result.exit_code == 0, result.exception
    assert "luxestyle.ch" in result.stdout and "Fixture" in result.stdout
    assert not list(tmp_path.iterdir())


def test_options_both_positions():
    assert global_options(["x", "--max", "2", "--apply", "--daten=a", "--", "--help"]) == [
        "--max", "2", "--apply", "--daten=a", "x", "--", "--help"
    ]
