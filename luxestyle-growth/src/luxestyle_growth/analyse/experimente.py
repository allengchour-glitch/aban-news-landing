"""Vorab festgelegte A/B-Versuche mit anonymen Summen und festem Enddatum."""

from datetime import date, datetime
from enum import StrEnum
from math import erfc, hypot, sqrt
from statistics import NormalDist
from typing import Annotated, Self
from zoneinfo import ZoneInfo

import typer
from pydantic import Field, TypeAdapter, model_validator

from ..ausgabe import Plan, publish
from ..daten import Record, Slug
from ..runtime import options
from ..undo import Journal

app = typer.Typer(no_args_is_help=True)
STATE = "experimente.v1"
Z95 = NormalDist().inv_cdf(0.975)
Count = Annotated[int, Field(ge=0, le=10**12, strict=True)]
Text = Annotated[str, Field(min_length=1, max_length=400)]


class Metric(StrEnum):
    kauf = "kauf"
    opt_in = "opt-in"
    warenkorb = "warenkorb"


class Trial(Record):
    key: Slug
    hypothesis: Text
    a: Text
    b: Text
    metric: Metric
    minimum: Annotated[int, Field(gt=0, le=10**12, strict=True)]
    start: date
    end: date

    @model_validator(mode="after")
    def valid_trial(self) -> Self:
        if self.end < self.start or self.a.casefold() == self.b.casefold():
            raise ValueError("Zeitraum und zwei verschiedene Varianten angeben.")
        return self


class Counts(Record):
    visitors_a: Count
    events_a: Count
    visitors_b: Count
    events_b: Count
    through: date

    @model_validator(mode="after")
    def valid_counts(self) -> Self:
        if self.events_a > self.visitors_a or self.events_b > self.visitors_b:
            raise ValueError("Mehr Erfolge als teilnehmende Personen.")
        return self


class Entry(Record):
    trial: Trial
    registered: date
    final: Counts | None = None
    evaluated: date | None = None


class ExperimentSummary(Record):
    key: str
    metric: str
    status: str
    effect_pp: float | None = None
    p_value: float | None = None
    interval_pp: tuple[float, float] | None = None


Registry = dict[str, Entry]
REGISTRY = TypeAdapter(Registry)


def today() -> date:
    return datetime.now(ZoneInfo("Europe/Zurich")).date()


def _registry(journal: Journal) -> tuple[str | None, Registry]:
    raw = journal.get(STATE)
    return raw, REGISTRY.validate_json(raw) if raw is not None else {}


def _plan(raw: str | None, entries: Registry) -> Plan:
    return Plan({}, 1, {STATE: REGISTRY.dump_json(entries).decode()}, {STATE: raw})


def register(journal: Journal, trial: Trial, on: date) -> Plan:
    raw, entries = _registry(journal)
    previous = entries.get(trial.key)
    if previous:
        if previous.trial != trial:
            raise ValueError("Für diese Kennung wurde bereits ein anderer Versuch registriert.")
    else:
        if trial.start < on:
            raise ValueError("Rückwirkende Registrierung ist ausgeschlossen.")
        entries[trial.key] = Entry(trial=trial, registered=on)
    return _plan(raw, entries)


def _wilson(rate: float, size: int) -> tuple[float, float]:
    """Wilson-Score-Intervall für eine Binomialquote."""
    variance = Z95**2 / size
    denominator = 1 + variance
    middle = (rate + variance / 2) / denominator
    radius = Z95 * sqrt((rate * (1 - rate) + variance / 4) / size) / denominator
    return middle - radius, middle + radius


def evaluate(trial: Trial, counts: Counts, on: date) -> ExperimentSummary:
    summary = ExperimentSummary(key=trial.key, metric=trial.metric, status="keine Aussage")
    if counts.through > on or counts.through > trial.end or counts.through < trial.start:
        raise ValueError("Datenstichtag liegt ausserhalb des beobachtbaren Versuchszeitraums.")
    if on <= trial.end or counts.through < trial.end:
        summary.status += " · Zeitraum noch offen oder unvollständig"
        return summary
    n_a, n_b = counts.visitors_a, counts.visitors_b
    if min(n_a, n_b) < trial.minimum:
        summary.status += " · Mindeststichprobe pro Variante unterschritten"
        return summary
    pooled = (counts.events_a + counts.events_b) / (n_a + n_b)
    # Der vorab gewählte asymptotische Test benötigt genug erwartete Fälle in jeder Zelle.
    if min(n_a, n_b) * min(pooled, 1 - pooled) < 10:
        summary.status += " · zu wenige erwartete Erfolge oder Misserfolge"
        return summary
    rate_a, rate_b = counts.events_a / n_a, counts.events_b / n_b
    difference = rate_b - rate_a
    sigma = sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    summary.p_value = erfc(abs(difference) / (sqrt(2) * sigma))
    summary.effect_pp = 100 * difference
    # Newcombe-Intervall für B minus A aus zwei Wilson-Intervallen.
    lower_a, upper_a = _wilson(rate_a, n_a)
    lower_b, upper_b = _wilson(rate_b, n_b)
    summary.interval_pp = (
        100 * (difference - hypot(rate_b - lower_b, upper_a - rate_a)),
        100 * (difference + hypot(upper_b - rate_b, rate_a - lower_a)),
    )
    if summary.p_value < 0.05:
        summary.status = "Variante B höhere Quote" if difference > 0 else "Variante A höhere Quote"
    else:
        summary.status = "Kein statistisch gesicherter Unterschied"
    return summary


def evaluation_plan(
    journal: Journal, key: str, counts: Counts, on: date, *, consent: bool
) -> tuple[Plan, ExperimentSummary]:
    if not consent:
        raise ValueError("Bestätigte Einwilligung für alle gezählten Personen erforderlich.")
    raw, entries = _registry(journal)
    if key not in entries:
        raise ValueError("Experiment unbekannt.")
    entry = entries[key]
    if entry.final is not None and entry.final != counts:
        raise ValueError("Die abschliessende Auswertung wurde bereits festgehalten.")
    result = evaluate(entry.trial, counts, on)
    if counts.through == entry.trial.end and on > entry.trial.end and entry.final is None:
        entry.final = counts
        entry.evaluated = on
    return _plan(raw, entries), result


def experiment_summary(journal: Journal, as_of: date) -> list[ExperimentSummary]:
    _, entries = _registry(journal)
    summaries = []
    for key, entry in sorted(entries.items()):
        if entry.registered > as_of:
            continue
        if entry.final and entry.evaluated and as_of >= entry.evaluated:
            summaries.append(evaluate(entry.trial, entry.final, entry.evaluated))
            continue
        status = "Zur Auswertung bereit"
        if as_of < entry.trial.start:
            status = "Geplant"
        elif as_of <= entry.trial.end:
            status = "Laufend"
        summaries.append(ExperimentSummary(key=key, metric=entry.trial.metric, status=status))
    return summaries


@app.command("neu")
def new_command(
    ctx: typer.Context,
    key: Annotated[str, typer.Option("--id")],
    hypothese: Annotated[str, typer.Option()],
    variante_a: Annotated[str, typer.Option()],
    variante_b: Annotated[str, typer.Option()],
    metrik: Annotated[Metric, typer.Option()],
    mindestens: Annotated[int, typer.Option(min=1)],
    start: Annotated[str, typer.Option(help="Erster Versuchstag im Format JJJJ-MM-TT.")],
    ende: Annotated[str, typer.Option(help="Letzter Versuchstag, einschliesslich.")],
) -> None:
    """Eine Hypothese, eine binäre Metrik und zwei zufällige, disjunkte Gruppen vorab festlegen."""
    trial = Trial(
        key=key,
        hypothesis=hypothese,
        a=variante_a,
        b=variante_b,
        metric=metrik,
        minimum=mindestens,
        start=date.fromisoformat(start),
        end=date.fromisoformat(ende),
    )
    publish(ctx, register(Journal(options(ctx).root), trial, today()))
    typer.echo(
        f"{trial.key} · {trial.metric} · {start} bis {ende} · mindestens {mindestens} je Arm"
    )


@app.command("auswerten")
def evaluate_command(
    ctx: typer.Context,
    key: Annotated[str, typer.Option("--id")],
    besucher_a: Annotated[int, typer.Option(min=0)],
    erfolge_a: Annotated[int, typer.Option(min=0)],
    besucher_b: Annotated[int, typer.Option(min=0)],
    erfolge_b: Annotated[int, typer.Option(min=0)],
    daten_bis: Annotated[str, typer.Option(help="Letzter vollständig erfasster Versuchstag.")],
    einwilligung_bestaetigt: Annotated[bool, typer.Option("--einwilligung-bestaetigt")] = False,
) -> None:
    """Summen über eindeutige Personen auswerten, höchstens einen Erfolg pro Person zählen."""
    counts = Counts(
        visitors_a=besucher_a,
        events_a=erfolge_a,
        visitors_b=besucher_b,
        events_b=erfolge_b,
        through=date.fromisoformat(daten_bis),
    )
    plan, result = evaluation_plan(
        Journal(options(ctx).root), key, counts, today(), consent=einwilligung_bestaetigt
    )
    publish(ctx, plan)
    typer.echo(result.status)
    if result.p_value is not None and result.interval_pp is not None:
        lo, hi = result.interval_pp
        typer.echo(
            f"Zweiseitiger Anteilstest · p={result.p_value:.5g} · Differenz B−A "
            f"{result.effect_pp:.2f} Prozentpunkte · 95%-KI [{lo:.2f}, {hi:.2f}]"
        )
