"""Vergleich belegter Messwerte mit den vom Betreiber gesetzten Planungszielen."""

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from itertools import pairwise
from typing import Literal
from zoneinfo import ZoneInfo

from ..config import Settings
from ..daten import Snapshot
from .angebot import analyse_angebot

ZURICH = ZoneInfo("Europe/Zurich")
STAGE_LABELS = {
    "visitors": "Besucher",
    "optins": "Opt-in",
    "carts": "Warenkorb",
    "purchases": "Kauf",
    "repeat": "Wiederkauf",
}
STAGES = tuple(STAGE_LABELS)
Status = Literal["grün", "gelb", "rot", "unbekannt"]
Unit = Literal["CHF", "%"]


def _format(value: Decimal | None, unit: Unit) -> str:
    if value is None:
        return "unbekannt"
    return f"CHF {value:.2f}" if unit == "CHF" else f"{value * 100:.1f} %"


@dataclass(frozen=True)
class Kpi:
    key: str
    label: str
    value: Decimal | None
    target: Decimal
    unit: Unit
    basis: str

    @property
    def color(self) -> Status:
        if self.value is None:
            return "unbekannt"
        if self.value >= self.target:
            return "grün"
        if self.value >= self.target * Decimal("0.8"):
            return "gelb"
        return "rot"

    @property
    def display(self) -> str:
        return _format(self.value, self.unit)

    @property
    def target_display(self) -> str:
        return _format(self.target, self.unit)


def measurement_issue(data: Snapshot, start: date | None) -> str | None:
    proof = data.funnel_basis
    if proof is None:
        return "Ein Beleg für Zeitraum und Zählweise fehlt."
    if start is not None and (start != proof.start or data.as_of != proof.end):
        return "Der Messzeitraum weicht vom Berichtszeitraum ab."
    if not (proof.consent_only and proof.unique_visitors and proof.same_cohort):
        return "Die Zählung eindeutiger, eingewilligter Besucher derselben Kohorte ist unbestätigt."
    visitors = data.funnel.get("visitors")
    observed = [value for stage in STAGES if (value := data.funnel.get(stage)) is not None]
    if visitors is not None and any(value > visitors for value in observed):
        return "Eine Teilmenge übersteigt die gemessene Besucherzahl."
    purchases, repeat = data.funnel.get("purchases"), data.funnel.get("repeat")
    if purchases is not None and repeat is not None and repeat > purchases:
        return "Die Zahl der Wiederkäufer übersteigt die Zahl der Käufer."
    if proof.sequential and any(b > a for a, b in pairwise(observed)):
        return "Die als aufeinanderfolgend gemeldeten Stufen widersprechen sich."
    return None


def _visitor_rate(data: Snapshot, stage: str, issue: str | None) -> Decimal | None:
    users, visitors = data.funnel.get(stage), data.funnel.get("visitors")
    if issue is not None or not visitors or users is None:
        return None
    return Decimal(users) / visitors


def kpi_summary(data: Snapshot, settings: Settings, start: date | None = None) -> list[Kpi]:
    """Bei Wochenberichten liegt der Start sechs Kalendertage vor dem Stichtag."""
    if start is not None and start > data.as_of:
        raise ValueError("Der Auswertungsbeginn liegt nach dem Stichtag.")
    historical = analyse_angebot(data)
    if start is None:
        period = historical
        period_note = f"Bestellungen im Datenstand bis {data.as_of}."
    else:
        orders = [
            o for o in data.orders if start <= o.created_at.astimezone(ZURICH).date() <= data.as_of
        ]
        period = analyse_angebot(data.model_copy(update={"orders": orders}))
        period_note = f"Qualifizierte Bestellungen von {start} bis {data.as_of}."
    issue = measurement_issue(data, start)
    cohort = issue or "Eindeutige Besucher mit Tracking-Einwilligung im belegten Messzeitraum."
    history_note = (
        f"Im Datenstand bis {data.as_of} haben {historical.returning_customers} von "
        f"{historical.known_customers} zuordenbaren Kunden mindestens zweimal gekauft."
    )
    return [
        Kpi(
            "conversion",
            "Konversionsrate",
            _visitor_rate(data, "purchases", issue),
            settings.conversion_target,
            "%",
            cohort,
        ),
        Kpi(
            "aov",
            "Mittlerer Bestellwert",
            period.average_order,
            settings.aov_target,
            "CHF",
            period_note,
        ),
        Kpi(
            "optin",
            "Opt-in-Rate",
            _visitor_rate(data, "optins", issue),
            settings.optin_target,
            "%",
            cohort,
        ),
        Kpi(
            "repeat",
            "Historische Wiederkäuferquote",
            historical.repeat_rate,
            settings.repeat_target,
            "%",
            history_note,
        ),
    ]


@dataclass(frozen=True)
class FunnelStage:
    key: str
    label: str
    count: int | None
    visitor_rate: Decimal | None
    step_rate: Decimal | None


@dataclass(frozen=True)
class FunnelSummary:
    stages: tuple[FunnelStage, ...]
    basis: str
    reliable: bool


def funnel_summary(data: Snapshot, start: date | None = None) -> FunnelSummary:
    """Die Quote zur Vorstufe setzt einen belegten sequenziellen Trichter voraus."""
    first = start if start is not None else data.as_of - timedelta(days=6)
    issue = measurement_issue(data, first)
    proof = data.funnel_basis
    if issue is not None or proof is None:
        missing = tuple(FunnelStage(k, STAGE_LABELS[k], None, None, None) for k in STAGES)
        return FunnelSummary(missing, issue or "Messbeleg fehlt.", False)
    rows: list[FunnelStage] = []
    previous: int | None = None
    for key, label in STAGE_LABELS.items():
        count = data.funnel.get(key)
        step_rate = (
            Decimal(count) / previous
            if proof.sequential and previous and count is not None
            else None
        )
        rows.append(FunnelStage(key, label, count, _visitor_rate(data, key, None), step_rate))
        previous = count
    description = (
        f"{proof.start} bis {proof.end}, Europe/Zurich. Quelle {proof.source}. "
        "Eindeutige Besucher mit Tracking-Einwilligung, gemeinsame Kohorte."
    )
    if proof.sequential:
        description += (
            " Jede Stufe zählt Personen, die auch die vorigen Schritte durchlaufen haben."
        )
    else:
        description += " Die Schritte werden unabhängig innerhalb der Besucherkohorte gezählt."
    return FunnelSummary(tuple(rows), description, True)


def kpi_score(kpis: list[Kpi]) -> tuple[int | None, int]:
    """Mittlere Zielerreichung in Prozent und Anzahl der tatsächlich messbaren Ziele."""
    ratios = [min(Decimal(1), item.value / item.target) for item in kpis if item.value is not None]
    if not ratios:
        return None, 0
    percentage = sum(ratios, Decimal(0)) * 100 / len(ratios)
    return int(percentage.quantize(Decimal(1), rounding=ROUND_HALF_UP)), len(ratios)
