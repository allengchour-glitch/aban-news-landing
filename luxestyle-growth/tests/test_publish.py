from pathlib import Path

import typer
from typer.testing import CliRunner

from luxestyle_growth.ausgabe import Plan, publish
from luxestyle_growth.cli import app, global_options
from luxestyle_growth.undo import Journal


def test_complete_lifecycle(tmp_path: Path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    local = typer.Typer(callback=app.registered_callback.callback)
    from luxestyle_growth.undo_cli import app as undo_app
    local.add_typer(undo_app, name="undo")

    @local.command()
    def material(ctx: typer.Context):
        publish(ctx, Plan({"reports/test.md": "Text\n"}, 3))

    run = CliRunner()
    assert run.invoke(local, ["material"]).exit_code == 0
    assert not list(tmp_path.iterdir())
    assert run.invoke(local, global_options(["material", "--apply", "--max", "2"])).exit_code != 0
    assert not list(tmp_path.iterdir())
    assert run.invoke(local, ["--apply", "material"]).exit_code == 0
    journal = Journal(tmp_path)
    rid = journal.runs()[0]
    for args in [["undo", "list"], ["undo", "show", rid], ["undo", "revert", rid]]:
        assert run.invoke(local, args).exit_code == 0
    assert (tmp_path / "reports/test.md").read_text() == "Text\n"
    assert run.invoke(local, ["--apply", "undo", "revert", rid]).exit_code == 0
    assert not (tmp_path / "reports/test.md").exists()
