"""Vorhandene Läufe lesen und Änderungen rückgängig machen."""
import typer

from .runtime import options
from .undo import Journal

app = typer.Typer(no_args_is_help=True)


@app.command("list")
def list_runs(ctx: typer.Context) -> None:
    typer.echo("\n".join(Journal(options(ctx).root).runs()) or "Keine lokalen Läufe.")


@app.command("show")
def show(ctx: typer.Context, lauf: str) -> None:
    typer.echo("\n".join(Journal(options(ctx).root).show(lauf)))


@app.command("revert")
def revert(ctx: typer.Context, lauf: str) -> None:
    opts = options(ctx)
    lines = Journal(opts.root).revert(lauf, apply=opts.gate.apply, maximum=opts.gate.maximum)
    typer.echo("\n".join(lines))
