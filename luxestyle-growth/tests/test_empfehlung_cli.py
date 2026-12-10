import json

from typer.testing import CliRunner

from luxestyle_growth.cli import app, global_options


def test_ohne_kosten_nur_konzept(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()
    args = ["empfehlung", "entwurf"]
    result = runner.invoke(app, args)
    assert result.exit_code == 0, result.exception
    assert not list(tmp_path.iterdir())
    result = runner.invoke(app, global_options([*args, "--apply"]))
    assert result.exit_code == 0, result.exception
    folder = tmp_path / "entwuerfe/empfehlung"
    spec = json.loads((folder / "spezifikation.json").read_text())
    assert "nicht freigabefähig" in json.dumps(spec, ensure_ascii=False).lower()
    assert "Impressum" in (folder / "mail.html").read_text()
