from typer.testing import CliRunner

from luxestyle_growth.cli import app, global_options


def test_lokale_recherche_und_presseprofil(tmp_path, monkeypatch):
    runner = CliRunner()
    monkeypatch.chdir(tmp_path)
    for args in (["outreach", "liste"], ["lokal"]):
        preview = runner.invoke(app, args)
        assert preview.exit_code == 0, preview.exception
        assert "Trockenlauf" in preview.stdout
    assert not list(tmp_path.iterdir())
    for args in (["outreach", "liste"], ["lokal"]):
        result = runner.invoke(app, global_options([*args, "--apply"]))
        assert result.exit_code == 0, result.exception
    docs = "\n".join(p.read_text() for p in tmp_path.rglob("*.md"))
    assert "Belp" in docs and "Google" in docs
