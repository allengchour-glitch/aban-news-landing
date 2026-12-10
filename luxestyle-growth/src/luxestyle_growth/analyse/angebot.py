"""Belegte Angebotskennzahlen und gemeinsame Auswahl für alle Kanalentwürfe."""

import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal

from ..belege import UNBELEGTE_AUSSAGE
from ..daten import Order, Product, Snapshot
from ..safety import protected_tags

ZERO = Decimal(0)

# Spiegel von automation/lib/kanal_sperren.mjs, geprüft gegen main (Blob 3adab736).
_MARKETING_BLOCK = re.compile(
    r"nicht-(?:[a-z]+-)?bewerben|google-policy-flag|nicht-live|18plus|adult|gmc-adult|"
    r"compliance-pruefen|verdeckte-ueberwachung|medizinprodukt|social-pause|raucher-rueckhol|"
    r"-raus-|geprueft-gesperrt|marge-verlust|verlust-auto|us-netzteil|nicht-versendbar",
    re.IGNORECASE,
)


def marketing_blocked(product: Product) -> bool:
    return (
        not any(tag.strip() for tag in product.tags)
        or any(_MARKETING_BLOCK.search(tag) for tag in product.tags)
        or bool(UNBELEGTE_AUSSAGE.search(f"{product.title} {product.category}"))
    )


def social_blocked(product: Product) -> bool:
    """Jede Rückholmarkierung sperrt Social-Ausspielungen inklusive TikTok-Katalog."""
    return marketing_blocked(product) or any(
        "rueckhol" in tag.casefold().replace("ü", "ue") for tag in product.tags
    )


@dataclass(frozen=True)
class Angebotszahlen:
    orders: int
    net_revenue: Decimal
    average_order: Decimal | None
    known_customers: int
    returning_customers: int
    repeat_rate: Decimal | None
    median_days_to_second: Decimal | None
    known_margin_orders: int
    margin_rate: Decimal | None
    by_variant: dict[str, Decimal]
    units: dict[str, int]
    categories: dict[str, Decimal]
    stock_source: dict[str, Decimal]


def _ratio(numerator: Decimal | int, denominator: Decimal | int) -> Decimal | None:
    return Decimal(numerator) / Decimal(denominator) if denominator else None


def analyse_angebot(snapshot: Snapshot) -> Angebotszahlen:
    products = {product.variant_id: product for product in snapshot.products}
    qualified = sorted((o for o in snapshot.orders if o.qualifies), key=lambda o: o.id)
    by_variant: dict[str, Decimal] = defaultdict(Decimal)
    units: Counter[str] = Counter()
    categories: dict[str, Decimal] = defaultdict(Decimal)
    stock_source: dict[str, Decimal] = defaultdict(Decimal)
    by_customer: dict[str, list[Order]] = defaultdict(list)
    revenue = margin_base = known_costs = ZERO
    known = 0
    for order in qualified:
        revenue += order.net_total
        if order.customer_key:
            by_customer[order.customer_key].append(order)
        gross = sum((line.unit_price * line.quantity for line in order.lines), ZERO)
        if not gross:
            continue
        if all(line.unit_cost is not None for line in order.lines):
            known += 1
            margin_base += order.net_total
            known_costs += sum(
                ((line.unit_cost or ZERO) * line.quantity for line in order.lines), ZERO
            )
        for line in order.lines:
            value = order.net_total * (line.unit_price * line.quantity) / gross
            by_variant[line.variant_id] += value
            units[line.variant_id] += line.quantity
            product = products.get(line.variant_id)
            categories[product.category if product else "Unbekannt"] += value
            origin = (
                "Unbekannt"
                if product is None
                else ("Schweizer Lager" if product.is_ch_stock else "Übriges Sortiment")
            )
            stock_source[origin] += value
    intervals: list[Decimal] = []
    for purchases in by_customer.values():
        if len(purchases) >= 2:
            dates = sorted(o.created_at for o in purchases)
            intervals.append(Decimal((dates[1] - dates[0]).days))
    intervals.sort()
    median = None
    if intervals:
        median = (intervals[(len(intervals) - 1) // 2] + intervals[len(intervals) // 2]) / 2
    return Angebotszahlen(
        orders=len(qualified),
        net_revenue=revenue,
        average_order=_ratio(revenue, len(qualified)),
        known_customers=len(by_customer),
        returning_customers=len(intervals),
        repeat_rate=_ratio(len(intervals), len(by_customer)),
        median_days_to_second=median,
        known_margin_orders=known,
        margin_rate=_ratio(margin_base - known_costs, margin_base),
        by_variant=dict(by_variant),
        units=dict(units),
        categories=dict(categories),
        stock_source=dict(stock_source),
    )


def focus(snapshot: Snapshot) -> list[Product]:
    """Je Produkt die umsatzstärkste zulässige Variante, Schweizer Lager zuerst."""
    return _selection(snapshot, analyse_angebot(snapshot))


def _selection(snapshot: Snapshot, stats: Angebotszahlen) -> list[Product]:
    blocked = {p.id for p in snapshot.products if protected_tags(p.tags) or marketing_blocked(p)}
    candidates = [
        p
        for p in snapshot.products
        if p.tags
        and p.id not in blocked
        and p.deliverable
        and p.image_checked
        and not p.is_gift_card
    ]
    candidates.sort(
        key=lambda p: (
            not p.is_ch_stock,
            -stats.by_variant.get(p.variant_id, ZERO),
            -stats.units.get(p.variant_id, 0),
            p.id,
            p.variant_id,
        )
    )
    seen: set[str] = set()
    result = []
    for p in candidates:
        if p.id not in seen:
            seen.add(p.id)
            result.append(p)
    return result


def _money(value: Decimal | None) -> str:
    return "unbekannt" if value is None else f"CHF {value:.2f}"


def _percent(value: Decimal | None) -> str:
    return "unbekannt" if value is None else f"{value * 100:.1f} %"


def _ranked(values: dict[str, Decimal]) -> list[tuple[str, Decimal]]:
    return sorted(values.items(), key=lambda pair: (-pair[1], pair[0]))


def angebot(snapshot: Snapshot) -> str:
    stats = analyse_angebot(snapshot)
    selection = _selection(snapshot, stats)
    products = {p.variant_id: p for p in snapshot.products}
    categories = _ranked(stats.categories)
    popular = _ranked(stats.by_variant)[:10]
    swiss = [p for p in selection if p.is_ch_stock]
    media_missing = len({p.id for p in snapshot.products if p.deliverable and not p.image_checked})
    missing_ids = sum(
        not (p.gtin or (p.brand and p.mpn) or p.identifiers_unassigned) for p in selection
    )
    international = sum(o.qualifies and o.country == "LI" for o in snapshot.orders)
    consent = sum(
        o.qualifies and o.marketing_consent.valid_at(snapshot.as_of) for o in snapshot.orders
    )
    top_category = (
        f"{categories[0][0]} mit {_money(categories[0][1])}"
        if categories
        else "Kategorie unbekannt"
    )
    levers = [
        f"Schweizer-Lager-Artikel in kostenlosen Feeds vorziehen. {len(swiss)} Fokusprodukte haben einen Lagerbeleg.",
        f"Kaufberater zum stärksten Themenfeld erstellen. Höchster beobachteter Kategorienumsatz: {top_category}.",
        "Das erste Fokusprodukt prominent verlinken. "
        + (
            f"{selection[0].title} führt die Fokusliste an."
            if selection
            else "Die aktuelle Fokusliste ist leer."
        ),
        f"Produktbilder für weitere Angebote freigeben. Bei {media_missing} lieferbaren Produkten fehlt der Bildbeleg.",
        f"Herstellerkennungen für kostenlose Einträge klären. Bei {missing_ids} Fokusvarianten ist die Kennzeichnung offen.",
        f"Erst- und Wiederkäufer getrennt ansprechen. {stats.returning_customers} von {stats.known_customers} zuordenbaren Käufern kauften mehrfach.",
        f"Die Willkommensserie auf dokumentierte Anmeldungen ausrichten. {consent} qualifizierte Bestellungen haben einen Einwilligungsbeleg.",
        f"Passende Ergänzungen auf Produktseiten zeigen. Mittlerer Bestellwert der Stichprobe: {_money(stats.average_order)}.",
        f"Lieferhinweise für Liechtenstein am Artikel zeigen. {international} qualifizierte Bestellungen gingen nach Liechtenstein.",
        f"Margen vor Empfehlungs- und Anzeigenentwürfen absichern. Bei {stats.known_margin_orders} von {stats.orders} Bestellungen sind alle Einkaufskosten bekannt.",
    ]

    def share(part: Decimal | int, total: Decimal | int) -> Decimal:
        return _ratio(part, total) or ZERO

    # Reihenfolge aus beobachteten Anteilen. Bei Gleichstand gilt die redaktionelle Reihenfolge.
    priorities = [
        share(len(swiss), len(selection)),
        share(categories[0][1], stats.net_revenue) if categories else ZERO,
        share(stats.by_variant.get(selection[0].variant_id, ZERO), stats.net_revenue)
        if selection
        else ZERO,
        share(media_missing, len({p.id for p in snapshot.products if p.deliverable})),
        share(missing_ids, len(selection)),
        stats.repeat_rate or ZERO,
        share(consent, stats.orders),
        share(
            sum(
                o.qualifies and sum(line.quantity for line in o.lines) > 1 for o in snapshot.orders
            ),
            stats.orders,
        ),
        share(international, stats.orders),
        share(stats.orders - stats.known_margin_orders, stats.orders),
    ]
    ranked_levers = [
        lever
        for _, lever in sorted(zip(priorities, levers, strict=True), key=lambda item: -item[0])
    ]
    lines = [
        "# Angebotsanalyse",
        "",
        f"Datenstand {snapshot.as_of.isoformat()} · "
        + ("synthetische Beispieldaten" if snapshot.is_fixture else "lokal gelieferte Daten"),
        "",
        "## Kunden und Umsatz",
        "",
        f"- Qualifizierte Bestellungen: {stats.orders}. Nettowarenumsatz: {_money(stats.net_revenue)}.",
        f"- Wiederkäuferbasis: {stats.known_customers} bekannte Kundenkennungen, davon {stats.returning_customers} mit mindestens zwei qualifizierten Bestellungen.",
        f"- Mittlerer Bestellwert: {_money(stats.average_order)}. Wiederkäuferquote: {_percent(stats.repeat_rate)}.",
        f"- Zeit bis zum Zweitkauf (Median in vollen Tagen): {stats.median_days_to_second if stats.median_days_to_second is not None else 'unbekannt'}.",
        (
            f"- Warenmarge nach bekannten Einkaufskosten: {_percent(stats.margin_rate)}. "
            f"Vollständig belegte Bestellungen: {stats.known_margin_orders}/{stats.orders}."
        ),
        "",
        (
            "Rabatte und Erstattungen sind proportional zum Positionswert verteilt. Die Marge "
            "berücksichtigt belegte Einkaufskosten. Für zurückgesandte Mengen wird kein Lagerguthaben angenommen."
        ),
        "",
        "## Kategorien und Lager",
        "",
    ]
    for label, value in categories + _ranked(stats.stock_source):
        lines.append(f"- {label} · {_money(value)}")
    if not categories:
        lines.append("Keine qualifizierten Positionsumsätze.")
    lines.extend(["", "## Bestseller nach Nettoumsatz", ""])
    for variant, value in popular:
        title = products[variant].title if variant in products else "Artikel ohne Produktbeleg"
        lines.append(f"- {title} · {_money(value)} · {stats.units[variant]} bestellte Stück")
    if not popular:
        lines.append("Keine qualifizierten Positionen.")
    lines.extend(["", "## Fokusprodukte", ""])
    lines.extend(
        f"- [{p.title}]({p.url}) · {'Schweizer Lager' if p.is_ch_stock else 'übriges Sortiment'}"
        for p in selection
    )
    if not selection:
        lines.append("Keine belegten Fokusprodukte.")
    lines.extend(
        [
            "",
            "## Zehn Hebel für die Kundengewinnung",
            "",
            "Priorisiert nach dem betroffenen Anteil der jeweiligen Stichprobe. Die Reihenfolge ist ein Vorschlag, keine Absatzprognose.",
            "",
        ]
    )
    lines.extend(f"{number}. {lever}" for number, lever in enumerate(ranked_levers, start=1))
    return "\n".join(lines) + "\n"
