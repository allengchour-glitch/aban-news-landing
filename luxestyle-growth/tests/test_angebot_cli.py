from typer.testing import CliRunner

from luxestyle_growth.cli import app, global_options


def test_angebot_cli(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()
    args = ["analyse", "angebot"]
    preview = runner.invoke(app, args)
    assert preview.exit_code == 0, preview.exception
    assert "Trockenlauf" in preview.stdout and not list(tmp_path.iterdir())
    applied = runner.invoke(app, global_options([*args, "--apply"]))
    assert applied.exit_code == 0, applied.exception
    target = tmp_path / "reports/angebot.md"
    assert target.is_file() and len(target.read_text()) > 500
    assert "bereits aktuell" in runner.invoke(app, ["--apply", *args]).stdout
