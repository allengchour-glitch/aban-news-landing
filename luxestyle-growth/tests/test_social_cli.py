import json

from typer.testing import CliRunner

from luxestyle_growth.cli import app, global_options


def test_social_30_tage_und_wiederholung(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()
    args = ["social", "planen", "--tage", "30"]
    preview = runner.invoke(app, args)
    assert preview.exit_code == 0, preview.exception
    assert not list(tmp_path.iterdir())
    apply = global_options([*args, "--apply"])
    first = runner.invoke(app, apply)
    assert first.exit_code == 0, first.exception
    path = tmp_path / "entwuerfe/social/kalender.json"
    calendar = json.loads(path.read_text())
    assert len(calendar["posts"]) + len(calendar["gaps"]) == 60
    assert "bereits aktuell" in runner.invoke(app, apply).stdout
