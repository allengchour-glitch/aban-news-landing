"""Lokale Medienplanung. Jeder Kanal liefert ausschliesslich einen Textentwurf."""

from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
from enum import StrEnum
from typing import Annotated

import typer
from pydantic import Field

from ..analyse.angebot import analyse_angebot, focus
from ..analyse.utm import campaign_url
from ..ausgabe import Plan, publish
from ..belege import UNBELEGTE_AUSSAGE
from ..config import Settings
from ..daten import Money, Product, Record, Snapshot
from ..eingang import snapshot
from ..runtime import options

app = typer.Typer(no_args_is_help=True)
HEADER = "NICHT GESTARTET – Freigabe durch Betreiber nötig"
STATUS = "PAUSIERT / nicht gestartet"
CENT = Decimal("0.01")


class CostAssumptions(Record):
    fixed_cost: Money | None = None
    variable_rate: Annotated[Decimal, Field(ge=0, lt=1, allow_inf_nan=False)] | None = None


class Channel(StrEnum):
    google = "google"
    microsoft = "microsoft"
    meta = "meta"
    tiktok = "tiktok"


FORMATS = {
    Channel.google: "Suchkampagne mit einer Anzeigengruppe je Kategorie und Lieferland",
    Channel.microsoft: "Suchkampagne bei Microsoft mit Suchbegriffen je Produktgruppe und Lieferland",
    Channel.meta: "Kampagne mit Anzeigengruppen je Lieferland und geprüften Produktmotiven",
    Channel.tiktok: "Video-Kampagne mit Anzeigengruppen je Lieferland und freigegebenem Produktfilm",
}


def _candidates(data: Snapshot, channel: Channel) -> list[Product]:
    stats = analyse_angebot(data)
    return [
        p
        for p in focus(data)
        if p.is_ch_stock
        and stats.units.get(p.variant_id, 0) > 0
        and not UNBELEGTE_AUSSAGE.search(p.title)
        and not (
            channel in (Channel.meta, Channel.tiktok)
            and any("rueckhol" in t.casefold() for t in p.tags)
        )
    ]


def _amount(value: Decimal, rounding: str = ROUND_FLOOR) -> Decimal:
    return value.quantize(CENT, rounding=rounding)


def campaign_plan(
    data: Snapshot,
    channel: Channel,
    settings: Settings,
    *,
    fixed_cost: Decimal | None = None,
    variable_rate: Decimal | None = None,
) -> Plan:
    terms = CostAssumptions.model_validate(
        {"fixed_cost": fixed_cost, "variable_rate": variable_rate}
    )
    stats = analyse_angebot(data)
    candidates = _candidates(data, channel)
    group: list[str] = []
    usable: list[tuple[Decimal, Decimal]] = []
    # Auch volle Erstattungen kosten potenziell Ware. Jede betroffene Variante benötigt
    # ihren tatsächlichen damaligen Einstandspreis. Fehlende Beträge bleiben unbekannt.
    historical_cost: dict[str, Decimal] = {}
    historic_units: dict[str, int] = {}
    unknown: set[str] = set()
    for order in data.orders:
        if not (
            order.paid
            and not order.cancelled
            and not order.test
            and order.currency == "CHF"
            and order.country in {"CH", "LI"}
        ):
            continue
        for line in order.lines:
            key = line.variant_id
            historic_units[key] = historic_units.get(key, 0) + line.quantity
            if line.unit_cost is None:
                unknown.add(key)
            else:
                historical_cost[key] = (
                    historical_cost.get(key, Decimal(0)) + line.quantity * line.unit_cost
                )
    for item in candidates:
        key = item.variant_id
        revenue = stats.by_variant.get(key, Decimal(0))
        if (
            key not in unknown
            and revenue > 0
            and item.cost is not None
            and item.price > 0
            and terms.fixed_cost is not None
            and terms.variable_rate is not None
        ):
            unit_net = min(item.price, revenue / historic_units[key])
            unit_cogs = max(item.cost, historical_cost[key] / historic_units[key])
            contribution = _amount(
                unit_net * (1 - terms.variable_rate) - unit_cogs - terms.fixed_cost
            )
            headroom = _amount(contribution - settings.min_marge * unit_net)
            if headroom > 0:
                usable.append((contribution / unit_net, headroom))
            else:
                continue
        elif terms.fixed_cost is not None and terms.variable_rate is not None:
            continue
        markets = ", ".join(sorted(set(item.ships_to)))
        target = campaign_url(
            item.url,
            source=channel.value,
            medium="cpc" if channel in (Channel.google, Channel.microsoft) else "paid_social",
            campaign="ch-lager-entwurf",
            content=item.handle,
        )
        group.append(
            f"- {item.category} · {item.title} · {markets} · {stats.units[key]} bestellte Stück · {target}"
        )
    proposal = "Tagesbudget-Vorschlag und Break-even-ROAS offen. Es fehlen geeignete Artikel oder vollständige positive Kostenbelege."
    if usable:
        break_even = _amount(1 / min(rate for rate, _ in usable), ROUND_CEILING)
        daily = _amount(min(room for _, room in usable) / 2)
        proposal = (
            (
                f"Rechnerischer Break-even-ROAS mindestens {break_even:.2f}×. "
                f"Tagesbudget-Vorschlag für einen manuellen Eintagestest: CHF {daily:.2f}. "
                "Die Hälfte des kleinsten verbleibenden Deckungsbeitrags einer verkauften Einheit bildet die Obergrenze. "
                "Auch bei diesem Vorschlag ist ein Verlust möglich, wenn kein Kauf erfolgt."
            )
            if daily > 0
            else "Tagesbudget-Vorschlag offen. Der Spielraum für einen Test liegt unter einem Rappen."
        )
    medium_copy = {
        Channel.google: "LuxeStyle Schweizer Lager | Artikel und Ausführungen ansehen",
        Channel.microsoft: "Artikel aus dem Schweizer Lager bei LuxeStyle entdecken",
        Channel.meta: "Ein Blick ins Schweizer Lager. Wähle den Artikel und sieh dir die Ausführungen an.",
        Channel.tiktok: "Ein Produkt im Detail. Die gezeigte Ausführung findest du auf der Produktseite.",
    }
    batch = [
        HEADER,
        "",
        f"Status: {STATUS}",
        f"Kanal: {channel.value}",
        "Sprache: Deutsch (Schweiz)",
        "Standorte: CH / LI. Nur Personen mit Präsenz im jeweiligen Lieferland.",
        f"Datenstand: {data.as_of} · {'synthetische Beispieldaten' if data.is_fixture else 'lokaler Datenstand'}",
        "",
        "## Kampagnenstruktur",
        "",
        FORMATS[channel] + ".",
        "Für jede Gruppe ausschliesslich die am Artikel aufgeführten Lieferländer auswählen.",
        *(group or ["Keine kalkulierbare passende Schweizer-Lager-Gruppe im Datenstand."]),
        "",
        "## Text und Ausschlüsse",
        "",
        medium_copy[channel],
        "CTA: Produkt ansehen.",
        "Negativ-Keywords für Suchinventar: gratis, Jobs, Reparaturanleitung, gebraucht.",
        "Bei Social-Formaten dienen diese Begriffe der manuellen Inhaltsprüfung.",
        "",
        "## Wirtschaftlichkeit",
        "",
        proposal,
        (
            f"Zusatzkosten je Kauf: {('CHF ' + str(terms.fixed_cost)) if terms.fixed_cost is not None else 'unbekannt'}. "
            f"Zusätzliche Kostenquote: {str(terms.variable_rate * 100) + ' %' if terms.variable_rate is not None else 'unbekannt'}."
        ),
        (
            "Die Kostenannahmen müssen Versand, Zahlungsgebühren, Steuern und weitere variable Kosten abdecken. "
            "Pro Einheit gilt der tiefere aktuelle oder historische Nettoerlös und der höhere der beiden Einkaufskosten. "
            "Erstattungen mindern den historischen Erlös. Die Kalkulation reserviert die konfigurierte Mindestmarge vor dem Testbudget."
        ),
    ]
    return Plan(
        {f"campaigns/entwurf-{channel.value}.md": "\n".join(batch) + "\n"}, len(candidates) + 1
    )


@app.command("entwurf")
def entwurf(
    ctx: typer.Context,
    kanal: Annotated[Channel, typer.Option(help="Zielplattform für den Dateientwurf.")],
    fixkosten: Annotated[
        str | None, typer.Option(help="Belegte zusätzliche Kosten pro Auftrag in CHF.")
    ] = None,
    kostenquote: Annotated[
        str | None, typer.Option(help="Belegter variabler Zusatzkostenanteil (0 bis unter 1).")
    ] = None,
) -> None:
    """Pausierte Kampagnen-Blaupause lokal vorbereiten."""
    terms = CostAssumptions.model_validate({"fixed_cost": fixkosten, "variable_rate": kostenquote})
    publish(
        ctx,
        campaign_plan(
            snapshot(ctx),
            kanal,
            options(ctx).settings,
            fixed_cost=terms.fixed_cost,
            variable_rate=terms.variable_rate,
        ),
    )
