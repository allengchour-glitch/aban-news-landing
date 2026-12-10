"""Kalkulation und lokale Spezifikation des Empfehlungsprogramms."""

import json
from collections.abc import Iterable
from datetime import date, timedelta
from decimal import ROUND_CEILING, Decimal
from typing import Annotated

import typer
from pydantic import Field

from ..analyse.angebot import focus
from ..analyse.utm import campaign_url
from ..ausgabe import Plan, publish
from ..config import Settings
from ..daten import Money, Order, Product, Record, Snapshot
from ..eingang import snapshot
from ..runtime import options
from ..vorlagen import render
from .email_flows import spam_check
from .email_texte import MailText
from .missbrauch import referral_allowed

app = typer.Typer(no_args_is_help=True)
CENT = Decimal("0.01")
Rate = Annotated[Decimal, Field(ge=0, lt=1, allow_inf_nan=False)]


class Terms(Record):
    """Fixkosten und Quote sind obere Schranken für Kosten zusätzlich zur Ware."""

    minimum: Annotated[Money, Field(gt=0)] = Decimal("50.00")
    welcome: Annotated[Money, Field(gt=0)] = Decimal("5.00")
    reward: Annotated[Money, Field(gt=0)] = Decimal("5.00")
    fixed_cost: Money | None = None
    variable_rate: Rate | None = None


def permitted_margin(product: Product, terms: Terms, minimum_margin: Decimal) -> bool:
    """Konservative Prüfung am Mindestwert mit jeder zugelassenen Variante.

    Die Warenkostenquote eines gemischten Korbs liegt höchstens bei der teuersten
    zugelassenen Quote. Positive Fixkosten pro Bestellung sind am Mindestwert
    relativ zum Umsatz am höchsten. Der ersten Bestellung werden beide Vorteile
    belastet, selbst wenn der Bestandskunde den Gutschein später einlöst.
    """
    if (
        product.is_gift_card
        or product.cost is None
        or product.price <= 0
        or terms.fixed_cost is None
        or terms.variable_rate is None
    ):
        return False
    if not minimum_margin.is_finite() or not 0 <= minimum_margin < 1:
        raise ValueError("Ungültige Mindestmarge.")
    net = terms.minimum - terms.welcome
    # Beide Codes brauchen einen positiven tatsächlich bezahlten Artikelwert.
    if net <= 0 or terms.minimum <= terms.reward:
        return False
    cogs = (terms.minimum * product.cost / product.price).quantize(CENT, rounding=ROUND_CEILING)
    fees = (terms.variable_rate * terms.minimum).quantize(CENT, rounding=ROUND_CEILING)
    left = net - terms.reward - cogs - fees - terms.fixed_cost
    return left >= net * minimum_margin


def reward_eligible(
    order: Order,
    history: Iterable[Order],
    *,
    as_of: date,
    referrer_key: str,
    confirmed_history: bool,
    already_rewarded: bool,
    referrer_email: str,
    newcomer_email: str,
    referrer_address: str,
    newcomer_address: str,
) -> bool:
    """Private Prüfung für den manuellen Entscheid nach dem ersten gültigen Kauf."""
    if (
        already_rewarded
        or order.delivered_at is None
        or as_of < order.delivered_at + timedelta(days=30)
        or not confirmed_history
        or not referrer_key
        or not order.customer_key
        or referrer_key == order.customer_key
        or not order.qualifies
        or order.refund != 0
    ):
        return False
    earlier = [
        other
        for other in history
        if other.id != order.id and other.created_at <= order.created_at and other.qualifies
    ]
    known_referrer = any(
        other.customer_key == referrer_key and other.created_at < order.created_at
        for other in earlier
    )
    repeat = any(other.customer_key == order.customer_key for other in earlier)
    return (
        known_referrer
        and not repeat
        and referral_allowed(referrer_email, newcomer_email, referrer_address, newcomer_address)
    )


def referral_plan(data: Snapshot, settings: Settings, terms: Terms) -> Plan:
    products = focus(data)
    allowed = [p for p in products if permitted_margin(p, terms, settings.min_marge)]
    ready = bool(allowed)
    status = (
        "rechnerisch geprüft · Betreiberfreigabe ausstehend" if ready else "nicht freigabefähig"
    )
    reason = (
        "Die zugelassenen Varianten erfüllen die Mindestmarge am Mindestbestellwert."
        if ready
        else "Für keine Fokusvariante sind die vollständigen Kosten und die Mindestmarge belegt."
    )
    spec: dict[str, object] = {
        "status": "entwurf",
        "freigabe": status,
        "begruendung": reason,
        "datenstand": data.as_of.isoformat(),
        "fixture": data.is_fixture,
        "laender": ["CH", "LI"],
        "waehrung": "CHF",
        "einloesungen": 1,
        "gueltigkeit_tage_ab_ausstellung": 30,
        "kombinierbar": False,
        "mindestwarenwert_vor_code_ohne_versand_chf": str(terms.minimum),
        "min_marge": str(settings.min_marge),
        "zusaetzliche_kostenobergrenzen": {
            "chf_pro_bestellung": None if terms.fixed_cost is None else str(terms.fixed_cost),
            "anteil_vom_warenwert": None
            if terms.variable_rate is None
            else str(terms.variable_rate),
        },
        "zugelassene_varianten": [p.variant_id for p in allowed],
        "anzahl_nicht_kalkulierbar_oder_unrentabel": len(products) - len(allowed),
        "bedingungen": [
            "Logik für zwei separate, personenbezogene Shopify-Einmalcodes. Manuelle Freigabe.",
            (
                "Beide Codes gelten ab dem Mindestwarenwert und nur bei vollständig zugelassenem "
                "Warenkorb. Geschenkkarten, gemischte nicht freigegebene Warenkörbe und weitere "
                "Vergünstigungen sperren. Auch automatische Mengenrabatte auf Nichtkombinierbarkeit prüfen."
            ),
            (
                "Vor Ausgabe und Einlösung Kosten, tatsächliche Preise und Warenkorb erneut prüfen. "
                "Die Kostenobergrenzen müssen für das Lieferland Abwicklung, Versand, Gebühren, "
                "Steueranteil und sonstige variable Kosten abdecken, soweit nicht in den Stückkosten erfasst."
            ),
            (
                "Willkommensvorteil ausschliesslich beim ersten Kauf. Gutschein für den Bestandskunden "
                "einmalig nach bestätigtem bezahltem Erstkauf und Ablauf der Rückgabefrist bereitstellen. "
                "Bei Storno, Rückerstattung, Testauftrag oder ungeklärter Kaufhistorie sperren."
            ),
            (
                "Bestandskunde muss vor der Empfehlung gekauft haben. Private Kundenkennung, "
                "normalisierte Adresse und E-Mail-Adresse vergleichen. Selbstempfehlung und gleiche "
                "Adresse oder E-Mail sperren. Erteilten Gutschein vor jeder neuen Zuteilung prüfen."
            ),
            (
                "Freunde entscheiden selbst über ihren Besuch. Dritte geben keine fremden Adressen ein. "
                "Mail nur nach dokumentiertem Double-Opt-in und erneuter Abmeldeprüfung."
            ),
        ],
    }
    if ready:
        spec["willkommensvorteil_chf"] = str(terms.welcome)
        spec["gutschein_bestandskunde_chf"] = str(terms.reward)
    tier = (
        (
            f"Für zugelassene Warenkörbe ab CHF {terms.minimum:.2f} ist für den ersten "
            f"Einkauf ein Vorteil von CHF {terms.welcome:.2f} vorgesehen. Nach dem bestätigten "
            f"Erstkauf und Ablauf der Rückgabefrist ist ein Gutschein über CHF {terms.reward:.2f} "
            "für die empfehlende Person vorgesehen."
        )
        if ready
        else (
            "Der Betreiber prüft die Konditionen für den ersten Einkauf und den späteren Gutschein."
        )
    )
    mail = MailText(
        "Freunde auf LuxeStyle aufmerksam machen",
        "Wie eine Empfehlung funktioniert",
        "Entwurf für das Empfehlungsprogramm von LuxeStyle CH.",
        "LuxeStyle weiterempfehlen",
        (
            tier,
            (
                "Teile den Shop privat mit einer Person, die sich für das Sortiment interessiert. "
                "Sie entscheidet selbst, ob sie den Shop besuchen möchte."
            ),
        ),
        "LuxeStyle ansehen",
    )
    html = render(
        "email/nachricht.html",
        text=mail,
        target=campaign_url("https://luxestyle.ch/", source="klaviyo", medium="email",
                            campaign="freunde-einladen", content="empfehlung"),
        owner=settings.owner,
        contact=settings.contact,
        voucher=None,
    )
    spam_check(html)
    return Plan(
        {
            "entwuerfe/empfehlung/spezifikation.json": json.dumps(
                spec, ensure_ascii=False, indent=2
            )
            + "\n",
            "entwuerfe/empfehlung/freunde-einladen.html": render(
                "empfehlung/seite.html", konditionen=tier
            ),
            "entwuerfe/empfehlung/mail.html": html,
        },
        count=len(products) + 3,
    )


@app.command("entwurf")
def entwurf(
    ctx: typer.Context,
    fixkosten: Annotated[
        str | None, typer.Option(help="Belegte fixe Zusatzkosten je Auftrag in CHF.")
    ] = None,
    kostenquote: Annotated[
        str | None, typer.Option(help="Belegte zusätzliche variable Kostenquote (0 bis unter 1).")
    ] = None,
) -> None:
    """Seite, Mail und geprüfte Spezifikation für die Betreiberfreigabe vorbereiten."""
    terms = Terms.model_validate({"fixed_cost": fixkosten, "variable_rate": kostenquote})
    publish(ctx, referral_plan(snapshot(ctx), options(ctx).settings, terms))
