"""Attribution beobachteter Käufe. Keine Hochrechnung aus Seitenaufrufen."""

import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from urllib.parse import parse_qs, urlsplit
from zoneinfo import ZoneInfo

from ..daten import Order, Snapshot
from .angebot import analyse_angebot
from .utm import FIELDS, SLUG

ZERO = Decimal(0)
ZURICH = ZoneInfo("Europe/Zurich")
CHANNELS = {
    "google",
    "microsoft",
    "meta",
    "instagram",
    "facebook",
    "tiktok",
    "pinterest",
    "klaviyo",
    "youtube",
    "threads",
    "chatgpt",
    "referral",
    "unbekannt",
}
REFERRERS = {
    "google.ch": "google",
    "google.li": "google",
    "google.com": "google",
    "bing.com": "microsoft",
    "instagram.com": "instagram",
    "facebook.com": "facebook",
    "tiktok.com": "tiktok",
    "pinterest.ch": "pinterest",
    "pinterest.com": "pinterest",
    "youtube.com": "youtube",
    "threads.net": "threads",
    "chatgpt.com": "chatgpt",
}
PAID = frozenset({"cpc", "ppc", "paid", "paid_social", "paid_search", "display"})


def _origin(order: Order) -> tuple[str, bool]:
    if not order.tracking_consent:
        return "unbekannt", False
    params = parse_qs(urlsplit(order.landing_path or "").query, keep_blank_values=True)
    if any(key in params for key in FIELDS):
        # Doppelte oder unvollständige Kampagnencodes dürfen nicht als Klicknachweis gelten.
        if not all(
            len(params.get(key, ())) == 1 and SLUG.fullmatch(params[key][0]) for key in FIELDS
        ):
            return "unbekannt", False
        source = params["utm_source"][0]
        if source not in CHANNELS or source == "unbekannt":
            return "unbekannt", False
        return source, params["utm_medium"][0] in PAID
    host = (order.referrer or "").rstrip(".").lower()
    for domain, site in REFERRERS.items():
        if host == domain or host.endswith("." + domain):
            return site, False
    return "unbekannt", False


@dataclass
class Kanalwert:
    orders: int = 0
    revenue: Decimal = ZERO
    paid_revenue: Decimal = ZERO
    observed_firsts: int = 0
    anonymous_orders: int = 0
    cost: Decimal | None = None
    cac: Decimal | None = None
    roas: Decimal | None = None


def manual_costs(values: list[str]) -> dict[str, Decimal]:
    result: dict[str, Decimal] = {}
    for value in values:
        channel, _, amount = value.partition("=")
        if (
            channel not in CHANNELS - {"unbekannt"}
            or channel in result
            or not re.fullmatch(r"\d{1,14}(?:[.,]\d{1,2})?", amount)
        ):
            raise ValueError(
                "Jede Kostenposition benötigt einen eindeutigen Kanal und gültige CHF."
            )
        result[channel] = Decimal(amount.replace(",", "."))
    return result


def attribution(
    snapshot: Snapshot,
    *,
    since: date | None = None,
    costs: dict[str, Decimal] | None = None,
) -> dict[str, Kanalwert]:
    if since is not None and since > snapshot.as_of:
        raise ValueError("Der Periodenbeginn liegt nach dem Datenstand.")
    rows: dict[str, Kanalwert] = {}
    known: set[str] = set()
    complete_identity = True
    for order in sorted(snapshot.orders, key=lambda o: (o.created_at, o.id)):
        if not order.qualifies:
            continue
        day = order.created_at.astimezone(ZURICH).date()
        if day > snapshot.as_of:
            continue
        first = bool(order.customer_key and order.customer_key not in known)
        if order.customer_key:
            known.add(order.customer_key)
        else:
            complete_identity = False
        if since is not None and day < since:
            continue
        source, paid = _origin(order)
        row = rows.setdefault(source, Kanalwert())
        row.orders += 1
        row.revenue += order.net_total
        if paid:
            row.paid_revenue += order.net_total
        row.observed_firsts += int(first)
        row.anonymous_orders += int(order.customer_key is None)
    # Periodenkosten aus extern bereitgestellten Daten benötigen ein passendes Datumsfenster.
    amounts: dict[str, Decimal | None] = {}
    if since is not None and since == snapshot.metrics_start:
        amounts.update({k: v for k, v in snapshot.costs.items() if k in CHANNELS - {"unbekannt"}})
    if costs is not None:
        for channel, override in costs.items():
            if channel not in CHANNELS - {"unbekannt"} or not override.is_finite() or override < 0:
                raise ValueError("Ungültige Kanal-Kostenposition.")
            amounts[channel] = override
    for channel, amount in amounts.items():
        row = rows.setdefault(channel, Kanalwert())
        row.cost = amount
        if amount is None:
            continue
        if snapshot.history_complete and complete_identity and row.observed_firsts:
            row.cac = amount / row.observed_firsts
        if amount > 0 and (
            row.paid_revenue > 0 or (snapshot.history_complete and "unbekannt" not in rows)
        ):
            row.roas = row.paid_revenue / amount
    return dict(sorted(rows.items()))


def _display(value: Decimal | None, unit: str) -> str:
    return "unbekannt" if value is None else f"{value:.2f} {unit}".strip()


def attribution_report(
    data: Snapshot, *, since: date | None = None, costs: dict[str, Decimal] | None = None
) -> str:
    rows = attribution(data, since=since, costs=costs)
    stats = analyse_angebot(data)
    lines = [
        "# Attribution",
        "",
        f"Zeitraum: {since or 'gesamter Datenstand'} bis {data.as_of} (Europe/Zurich). "
        + ("Synthetische Beispieldaten." if data.is_fixture else "Lokal erfasste Daten."),
        "",
        "| Kanal | Käufe | Umsatz CHF | Davon bezahlter Traffic CHF | Beobachtete Erstkäufe | Kosten CHF | CAC CHF | ROAS |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for source, row in rows.items():
        lines.append(
            f"| {source} | {row.orders} | {row.revenue:.2f} | {row.paid_revenue:.2f} | "
            f"{row.observed_firsts} | {_display(row.cost, '')} | {_display(row.cac, '')} | {_display(row.roas, '×')} |"
        )
    lines.extend(
        [
            "",
            f"Gesamte Kaufhistorie im Datenstand: mittlerer Warenkorb {_display(stats.average_order, 'CHF')}, "
            + f"Wiederkäuferquote {_display(stats.repeat_rate * 100 if stats.repeat_rate is not None else None, '%')}, "
            + f"Median bis Zweitkauf {_display(stats.median_days_to_second, 'Tage')}.",
            "",
            "Gezählt werden bezahlte Nettowarenkäufe in CHF aus CH/LI nach Abzug von Rabatten und Erstattungen.",
            "Zuordnung über dokumentierte Tracking-Einwilligung und vollständige Landing-UTMs, sonst über einen bekannten Referrer. Fehlende Belege erscheinen unter unbekannt.",
            "Der beobachtete ROAS verwendet nur den durch bezahlte Kampagnenlinks zugeordneten Umsatz. CAC verwendet die angegebenen Kanalkosten und neue Käufer bei vollständiger identifizierbarer Kaufhistorie. Bei fehlenden Kosten oder ohne Nenner erscheint unbekannt.",
            "Manuelle Kosten gelten explizit für den gewählten Zeitraum. Der Bericht belegt eine Zuordnung und keine Werbewirkung.",
        ]
    )
    return "\n".join(lines) + "\n"
