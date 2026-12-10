"""Wochenbericht über den vorliegenden Datenstand und lokale Entwürfe."""

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from enum import StrEnum
from pathlib import Path
from typing import Annotated

import typer

from .analyse.attribution import attribution
from .analyse.experimente import experiment_summary
from .analyse.kennzahlen import Kpi, funnel_summary, kpi_score, kpi_summary
from .analyse.wochenplanung import Planungsstand, planungsstand
from .ausgabe import Plan, publish
from .config import Settings
from .daten import Snapshot
from .eingang import snapshot
from .runtime import options
from .undo import Journal
from .vorlagen import render

app = typer.Typer(no_args_is_help=True)


class Vorschau(StrEnum):
    html = "html"
    kurz = "kurz"


@dataclass(frozen=True)
class Aufgabe:
    title: str
    reason: str
    command: str


def _tasks(data: Snapshot, plans: Planungsstand, kpis: list[Kpi]) -> list[Aufgabe]:
    result = []
    if plans.feed_errors:
        result.append(
            Aufgabe(
                "Feedfehler eingrenzen",
                f"{plans.feed_errors} Validierungsbefunde stehen zur Prüfung an.",
                "luxestyle-growth feeds validieren --ziel alle",
            )
        )
    else:
        result.append(
            Aufgabe(
                "Shopping-Dateien für CH und LI prüfen",
                "Versandkosten und Rückgaberegeln je Zielmarkt vor dem Import abgleichen.",
                "luxestyle-growth feeds bauen --ziel alle",
            )
        )
    optin = next(k for k in kpis if k.key == "optin")
    result.append(
        Aufgabe(
            "Einwilligung beim Anmelden prüfen",
            f"Opt-in-Rate {optin.display}, Planungsziel {optin.target_display}.",
            "luxestyle-growth email plan",
        )
    )
    empty = sum(not items for items in data.collections.values())
    if empty:
        result.append(
            Aufgabe(
                "Leere Kollektionen prüfen",
                f"{empty} Kollektionen haben im Datenstand keine Produkte.",
                "luxestyle-growth seo sitemap-check",
            )
        )
    else:
        result.append(
            Aufgabe(
                "Kaufberater für passende Produkte prüfen",
                "Die Produktauswahl folgt den belegten Bestellungen und Lagerdaten.",
                "luxestyle-growth seo inhalte --anzahl 10",
            )
        )
    result.append(
        Aufgabe(
            "Social-Plan und Medien prüfen",
            f"Die Vorschau enthält {plans.social_gaps} offene Kanaltermine.",
            "luxestyle-growth social planen --tage 30",
        )
    )
    if data.metrics_start is None or not data.history_complete:
        result.append(
            Aufgabe(
                "Datenbasis für Akquisitionskosten prüfen",
                "CAC benötigt passende Kanalkosten und belegte Erstkäufe.",
                "luxestyle-growth analyse attribution",
            )
        )
    else:
        result.append(
            Aufgabe(
                "Zustellung und Einladungsstatus prüfen",
                "Die manuelle Bewertungsliste berücksichtigt Opt-outs.",
                "luxestyle-growth bewertungen planen",
            )
        )
    return result


def _amount(value: Decimal | None, *, ratio: bool = False) -> str:
    if value is None:
        return "unbekannt"
    return f"{value:.2f} ×" if ratio else f"CHF {value:.2f}"


def weekly(data: Snapshot, root: Path, settings: Settings) -> Plan:
    start = data.as_of - timedelta(days=6)
    period = f"{start:%d.%m.%Y} bis {data.as_of:%d.%m.%Y} · Europe/Zurich"
    source = "Synthetische Beispieldaten" if data.is_fixture else "Lokaler SQLite-Datenstand"
    journal = Journal(root)
    plans = planungsstand(data, root, journal)
    kpis = kpi_summary(data, settings, start)
    score, measured = kpi_score(kpis)
    progress = (
        f"{score} % Zielerreichung · {measured} von {len(kpis)} Zielen messbar"
        if score is not None
        else "Zielerreichung unbekannt"
    )
    funnel = funnel_summary(data, start)
    stages = [
        {
            "label": stage.label,
            "value": "unbekannt" if stage.count is None else str(stage.count),
            "rate": (
                "unbekannt" if stage.visitor_rate is None else f"{stage.visitor_rate * 100:.1f} %"
            ),
        }
        for stage in funnel.stages
    ]
    rows = attribution(data, since=start)
    channels = [
        {
            "name": name,
            "revenue": _amount(row.revenue),
            "cost": _amount(row.cost),
            "cac": _amount(row.cac),
            "roas": _amount(row.roas, ratio=True),
        }
        for name, row in rows.items()
    ]
    top = []
    if start == data.metrics_start and data.content_consent_only:
        top = [
            {"path": path, "views": str(views)}
            for path, views in sorted(
                data.content_views.items(), key=lambda item: (-item[1], item[0])
            )[:5]
        ]
    trials = [
        {"name": trial.key, "status": trial.status, "metric": trial.metric}
        for trial in experiment_summary(journal, data.as_of)
    ]
    tasks = _tasks(data, plans, kpis)
    view = {
        "title": "LuxeStyle Wochenbericht",
        "period": period,
        "source": source,
        "metrics": [
            {"label": k.label, "value": k.display, "target": k.target_display, "color": k.color}
            for k in kpis
        ],
        "score": progress,
        "funnel": stages,
        "funnel_note": funnel.basis,
        "channels": channels,
        "top_content": top,
        "feeds": plans.feeds,
        "social": plans.social,
        "email": plans.email,
        "experiments": trials,
        "tasks": tasks,
    }
    brief = [
        "# LuxeStyle Wochenbericht",
        "",
        f"{period} · {source}",
        progress,
        "",
        *(f"- {k.label} · {k.display} (Ziel {k.target_display})" for k in kpis),
        "",
        f"Social · {plans.social}",
        f"E-Mail · {plans.email}",
        "",
        "## Fünf Aufgaben der Woche",
        "",
        *(f"{i}. {t.title} · `{t.command}`" for i, t in enumerate(tasks, 1)),
    ]
    return Plan(
        {
            "reports/index.html": render("bericht/index.html", view=view),
            "reports/kurz.md": "\n".join(brief) + "\n",
        },
        2,
    )


@app.command("woechentlich")
def wochenbericht(
    ctx: typer.Context,
    vorschau: Annotated[
        Vorschau | None,
        typer.Option(help="Eigenständige HTML- oder Markdown-Vorschau auf der Konsole ausgeben."),
    ] = None,
) -> None:
    """Die sieben Kalendertage bis zum lokalen Datenstand auswerten."""
    opts = options(ctx)
    if vorschau and opts.gate.apply:
        raise typer.BadParameter("Die Vorschau benötigt einen Trockenlauf.")
    plan = weekly(snapshot(ctx), opts.root, opts.settings)
    if vorschau:
        key = "reports/index.html" if vorschau == Vorschau.html else "reports/kurz.md"
        typer.echo(plan.files[key], nl=False)
        return
    publish(ctx, plan)
