"""Angebots- und Vertriebsanalysen."""
import typer

from ..ausgabe import Plan, publish
from ..eingang import snapshot
from .angebot import angebot

app = typer.Typer(no_args_is_help=True)


@app.command("angebot")
def angebot_command(ctx: typer.Context) -> None:
    """Sortiment, zahlende Kundschaft und zehn datenbegründete Hebel auswerten."""
    data = snapshot(ctx)
    publish(ctx, Plan({"reports/angebot.md": angebot(data)}, 1))
