"""Private Planung freiwilliger Bewertungen aus belegten Zustellungen."""

import hashlib
from datetime import date, timedelta
from typing import Literal
from zoneinfo import ZoneInfo

import typer
from pydantic import BaseModel, Field, ValidationError

from ..ausgabe import Plan, publish
from ..config import Settings, delivery_window
from ..daten import Order, Product, Snapshot
from ..eingang import snapshot
from ..runtime import options
from ..undo import Journal

app = typer.Typer(no_args_is_help=True, help="Trustpilot-Einladungen lokal planen und vermerken.")
KEY = "trustpilot/einladungen"
ZURICH = ZoneInfo("Europe/Zurich")
WARTEZEIT = timedelta(days=7)
BCC_PATH = "bewertungen/bcc-anleitung.md"


class Einladung(BaseModel):
    referenz: str
    faellig_ab: date
    person: str | None = None
    status: Literal["offen", "prüfen", "widerrufen", "erledigt"] = "offen"


class Register(BaseModel):
    stichtag: date | None = None
    einladungen: dict[str, Einladung] = Field(default_factory=dict)
    widerrufe: dict[str, date] = Field(default_factory=dict)


def _lesen(journal: Journal) -> tuple[str | None, Register]:
    raw = journal.get(KEY)
    try:
        return raw, Register.model_validate_json(raw) if raw is not None else Register()
    except ValidationError:
        raise ValueError("Das private Einladungsregister ist unlesbar.") from None


def _werktage(start: date, anzahl: int) -> date:
    day = start
    while anzahl:
        day += timedelta(days=1)
        if day.weekday() < 5:
            anzahl -= 1
    return day


def faellig_ab(order: Order, produkte: dict[str, Product]) -> date | None:
    """Nach echter Zustellung und dem oberen Lieferfenster sieben Tage einräumen."""
    if (
        not order.paid
        or order.test
        or order.cancelled
        or order.currency != "CHF"
        or order.country not in {"CH", "LI"}
        or order.delivered_at is None
    ):
        return None
    start = order.created_at.astimezone(ZURICH).date()
    if order.country == "LI":
        ende = start + timedelta(days=45)
    else:
        schweizer_lager = all(
            line.variant_id in produkte and produkte[line.variant_id].is_ch_stock
            for line in order.lines
        )
        ende = _werktage(start, 2 if schweizer_lager else 20)
    return max(ende, order.delivered_at) + WARTEZEIT


def _bcc(register: Register) -> str:
    offen = sum(entry.status == "offen" for entry in register.einladungen.values())
    return f"""# Trustpilot-Einladungen manuell abgleichen

Stichtag des geprüften Datenstands: {register.stichtag}. Offene Einladungen: {offen}.

Die private Liste liegt im Arbeitsordner in `.luxestyle-growth/journal.sqlite3`.
In einer lokalen schreibgeschützten SQLite-Ansicht zeigt diese Abfrage die offene Auswahl:

```sql
SELECT json_extract(e.value, '$.referenz') AS referenz, e.key AS bestellbezug,
       json_extract(e.value, '$.faellig_ab') AS faellig_ab
FROM state AS s, json_each(s.value, '$.einladungen') AS e
WHERE s.key = 'trustpilot/einladungen'
  AND json_extract(e.value, '$.status') = 'offen'
ORDER BY faellig_ab, referenz;
```

Die Liste bleibt privat. Jede Referenz gehört zu einer Bestellung.
Ein bekannter Widerruf sperrt die offenen Einladungen derselben Person. Eine erneute
Freigabe benötigt einen jüngeren belegten Double-Opt-in und einen aktuellen Datenstand
ohne widersprechenden Widerruf. Bei Gastbestellungen ohne Kundenkennung gilt die
Prüfung je Bestellbezug.
Vor dem Einzelversand den Bestellbezug, die aktuell gültige Einwilligung, eine mögliche
Abmeldung sowie den bisherigen Versand in Trustpilot und im eigenen Postausgang prüfen.
Auch mit dem Nachkauf-Entwurf aus dem E-Mail-Plan und dem zuständigen Team abgleichen.
Ein bereits erfolgter Versand erhält nur einen lokalen Vermerk.

Für den BCC-Weg die kontoeigene BCC-Adresse direkt im LuxeStyle-Trustpilot-Konto prüfen.
Diesen Weg nur verwenden, wenn er im Konto verfügbar ist und der Betreiber die
Datenübermittlung geprüft hat. Die kontoeigene Adresse ausschliesslich in das
BCC-Feld der passenden einzelnen Kundennachricht übernehmen. Die Einladung ist freiwillig,
unabhängig von der Zufriedenheit und ohne Vorteil für eine Bewertung.

Nach tatsächlichem Versand die private Referenz lokal mit `bewertungen vermerken REFERENZ --apply`
quittieren. Der Status «offen» belegt ausschliesslich die Planung. Vor einem weiteren
manuellen Versand immer den Postausgang prüfen, auch nach einem lokalen Undo.
"""


SEITEN = {
    "Impressum": (
        ("/policies/legal-notice", "/pages/impressum"),
        "Inhaber und Adresse abgleichen.",
    ),
    "Datenschutz": (
        ("/policies/privacy-policy", "/pages/datenschutz"),
        "Einwilligung, Widerruf und Kontakt prüfen.",
    ),
    "Versand": (
        ("/policies/shipping-policy", "/pages/versand", "/pages/versandinformationen"),
        "Länder CH/LI und Lieferfristen abgleichen.",
    ),
    "Kontakt": (
        ("/pages/contact", "/pages/kontakt", "/contact"),
        "Erreichbarkeit und Kontaktangaben prüfen.",
    ),
}


def vertrauen(data: Snapshot) -> dict[str, str]:
    paths = {path.rstrip("/") for path in data.sitemap}
    rows = ["# Vertrauen prüfen", "", f"Lokaler Sitemap-Stand vom {data.as_of}.", ""]
    for title, (candidates, check) in SEITEN.items():
        found = ", ".join(path for path in candidates if path in paths)
        evidence = (
            f"Pfad im Datenstand: {found}" if found else "Kein passender Pfad im lokalen Datenstand"
        )
        rows.append(f"- **{title}** · {evidence}. Inhalt und Erreichbarkeit offen. {check}")
    draft = f"""# Warum LuxeStyle

Status: Entwurf zur manuellen Prüfung.

## Startseite

LuxeStyle ist ein Einzelunternehmen in Belp BE. Wir liefern in die Schweiz und nach
Liechtenstein. Bei Fragen erreichst du uns unter {Settings.contact}.

## Produktseite

Für Artikel aus dem Schweizer Lager beträgt die Lieferzeit in der Schweiz
{delivery_window("CH", True)}, für die übrige Ware {delivery_window("CH", False)}.
Für Liechtenstein beträgt sie {delivery_window("LI", False)}.
Die Rückgabefrist beträgt {Settings.return_days} Tage. Selbst gestaltete Artikel sind davon ausgenommen.
Kontakt: {Settings.owner}, {Settings.contact}.
"""
    return {
        "bewertungen/vertrauenscheck.md": "\n".join(rows) + "\n",
        "bewertungen/warum-luxestyle.md": draft,
    }


def _referenz(order_id: str) -> str:
    return hashlib.sha256(("luxestyle.ch/review/" + order_id).encode()).hexdigest()[:32]


def bewertungsplan(data: Snapshot, journal: Journal) -> Plan:
    raw, register = _lesen(journal)
    if register.stichtag and register.stichtag > data.as_of:
        raise ValueError("Der Datenstand liegt vor dem letzten Einladungsplan.")
    register.stichtag = data.as_of
    produkte = {p.variant_id: p for p in data.products}
    personen = {
        order.id: _referenz(
            f"kunde/{order.customer_key}" if order.customer_key else f"gast/{order.id}"
        )
        for order in data.orders
    }
    aktuelle_widerrufe = {personen[o.id] for o in data.orders if o.marketing_consent.opted_out}
    changed = 0
    for person in sorted(aktuelle_widerrufe):
        if register.widerrufe.get(person) != data.as_of:
            register.widerrufe[person] = data.as_of
            changed += 1

    offen: set[str] = set()
    gesperrt: set[str] = set()
    for order in sorted(data.orders, key=lambda o: o.id):
        due = faellig_ab(order, produkte)
        consent = order.marketing_consent
        person = personen[order.id]
        doi = consent.confirmed_at.astimezone(ZURICH).date() if consent.confirmed_at else None
        sperrtag = register.widerrufe.get(person)
        if sperrtag is not None and (
            doi is None or doi <= sperrtag or person in aktuelle_widerrufe
        ):
            gesperrt.add(order.id)
            continue
        if due is None or due > data.as_of or not consent.valid or doi is None or doi > data.as_of:
            continue
        existing = register.einladungen.get(order.id)
        if existing is not None and existing.status == "erledigt":
            continue
        offen.add(order.id)
        proposed = Einladung(referenz=_referenz(order.id), faellig_ab=due, person=person)
        if existing != proposed:
            register.einladungen[order.id] = proposed
            changed += 1
    for order_id, invitation in register.einladungen.items():
        if order_id in offen or invitation.status == "erledigt":
            continue
        zuordnung = personen.get(order_id, invitation.person)
        if order_id in gesperrt or zuordnung in aktuelle_widerrufe:
            if invitation.status != "widerrufen":
                invitation.status = "widerrufen"
                invitation.person = zuordnung
                changed += 1
        elif invitation.status == "offen":
            invitation.status = "prüfen"
            changed += 1
    files = vertrauen(data)
    files[BCC_PATH] = _bcc(register)
    return Plan(files, changed, {KEY: register.model_dump_json()}, {KEY: raw})


def vermerk(journal: Journal, referenz: str) -> Plan:
    raw, register = _lesen(journal)
    invitation = next(
        (item for item in register.einladungen.values() if item.referenz == referenz), None
    )
    if invitation is None:
        raise ValueError("Unbekannte private Einladungsreferenz.")
    if invitation.status == "erledigt":
        return Plan({}, 0)
    if invitation.status != "offen":
        raise ValueError("Die Einladung benötigt eine erneute Prüfung.")
    invitation.status = "erledigt"
    return Plan({BCC_PATH: _bcc(register)}, 1, {KEY: register.model_dump_json()}, {KEY: raw})


@app.command("planen")
def planen(ctx: typer.Context) -> None:
    publish(ctx, bewertungsplan(snapshot(ctx), Journal(options(ctx).root)))


@app.command("vermerken")
def vermerken(ctx: typer.Context, referenz: str) -> None:
    """Eine extern bereits versandte Einladung lokal quittieren."""
    publish(ctx, vermerk(Journal(options(ctx).root), referenz))
