from pathlib import Path

from typer.testing import CliRunner

from luxestyle_growth.cli import app, global_options
from luxestyle_growth.daten import load_snapshot


def test_einladungsplan_bleibt_privat(tmp_path: Path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    run = CliRunner()
    args = ["bewertungen", "planen"]
    result = run.invoke(app, args)
    assert result.exit_code == 0, result.exception
    assert not list(tmp_path.iterdir())
    applied = global_options([*args, "--apply"])
    for _ in range(2):
        result = run.invoke(app, applied)
        assert result.exit_code == 0, result.exception
    docs = list(tmp_path.rglob("*.md")) + list(tmp_path.rglob("*.html"))
    assert docs
    outputs = "\n".join(p.read_text() for p in docs)
    assert "Trustpilot" in outputs
    for order in load_snapshot().orders:
        assert order.id not in outputs
        if order.customer_key:
            assert order.customer_key not in outputs
