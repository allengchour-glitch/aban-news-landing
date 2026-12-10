import pytest
from typer.testing import CliRunner

from luxestyle_growth.cli import app, global_options


@pytest.mark.parametrize("kanal", ["google", "microsoft", "meta", "tiktok"])
def test_anzeigen_erzeugt_nur_lokalen_entwurf(tmp_path, monkeypatch, kanal):
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()
    args = ["anzeigen", "entwurf", "--kanal", kanal]
    assert runner.invoke(app, args).exit_code == 0
    assert not list(tmp_path.iterdir())
    result = runner.invoke(app, global_options([*args, "--apply"]))
    assert result.exit_code == 0, result.exception
    [file] = (tmp_path / "campaigns").glob("entwurf-*")
    content = file.read_text()
    assert "NICHT GESTARTET – Freigabe durch Betreiber nötig" in content.splitlines()[0]
    assert "PAUSIERT / nicht gestartet" in content
