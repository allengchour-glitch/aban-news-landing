from pathlib import Path

from typer.testing import CliRunner

from luxestyle_growth.cli import app, global_options


def test_seo_cli_from_an_empty_directory(tmp_path: Path, monkeypatch):
    runner = CliRunner()
    monkeypatch.chdir(tmp_path)
    for args in (["seo", "keywords"], ["seo", "sitemap-check"], ["seo", "inhalte", "--anzahl", "4"]):
        result = runner.invoke(app, args)
        assert result.exit_code == 0, result.exception
        assert "Trockenlauf" in result.stdout
    assert not list(tmp_path.iterdir())
    result = runner.invoke(app, global_options(["seo", "inhalte", "--anzahl", "4", "--apply"]))
    assert result.exit_code == 0, result.exception
    assert len(list(tmp_path.rglob("*.html"))) >= 4
