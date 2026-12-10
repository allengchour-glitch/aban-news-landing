"""Angebots- und Vertriebsanalysen."""

from datetime import date
from typing import Annotated

import typer

from ..ausgabe import Plan, publish
from ..eingang import snapshot
from .angebot import angebot
from .attribution import attribution_report, manual_costs

app = typer.Typer(no_args_is_help=True)


@app.command("angebot")
def angebot_command(ctx: typer.Context) -> None:
    """Sortiment, zahlende Kundschaft und zehn datenbegründete Hebel auswerten."""
    data = snapshot(ctx)
    publish(ctx, Plan({"reports/angebot.md": angebot(data)}, 1))


@app.command("attribution")
def attribution_command(
    ctx: typer.Context,
    seit: Annotated[str | None, typer.Option(help="Periodenbeginn (JJJJ-MM-TT).")] = None,
    kosten: Annotated[
        list[str] | None, typer.Option(help="Kanal=CHF im gewählten Zeitraum; wiederholbar.")
    ] = None,
) -> None:
    """Einwilligungsbasiert zuordenbare Bestellungen und manuelle Kanalkosten auswerten."""
    data = snapshot(ctx)
    start = date.fromisoformat(seit) if seit else data.metrics_start
    report = attribution_report(data, since=start, costs=manual_costs(kosten or []))
    publish(ctx, Plan({"reports/attribution.md": report}, 1))
