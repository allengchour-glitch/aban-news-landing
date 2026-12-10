"""Einwilligungsbasierte E-Mail-Vorlagen und lokale Klaviyo-Ablaufspezifikation."""

import json
import re
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import typer
from jinja2 import Environment, PackageLoader, StrictUndefined, select_autoescape

from ..analyse.angebot import focus, marketing_blocked
from ..analyse.utm import campaign_url
from ..ausgabe import Plan, publish
from ..config import Settings
from ..daten import Consent, Product, Snapshot
from ..eingang import snapshot
from .email_texte import FORMULARE, MAILS, SEGMENTE

app = typer.Typer(no_args_is_help=True, help="Klaviyo-Abläufe als lokale Entwürfe planen.")
SPAM = re.compile(
    r"!!!|\b(?:jetzt zuschlagen|risikofrei|letzte chance|garantierter gewinn)\b"
    r"|\bgratis\s*!|\b100\s*%\s*garantiert|\bnur noch \d+ (?:stück|verfügbar)",
    re.IGNORECASE,
)
ZURICH = ZoneInfo("Europe/Zurich")


@dataclass(frozen=True)
class MailRule:
    event: str
    delay_hours: int
    gates: tuple[str, ...]
    once: str


RULES: dict[str, MailRule] = {
    "willkommen-1": MailRule("doi_confirmed", 0, (), "Anmeldung, Schritt 1"),
    "willkommen-2": MailRule("doi_confirmed", 48, (), "Anmeldung, Schritt 2"),
    "willkommen-3": MailRule("doi_confirmed", 120, (), "Anmeldung, Schritt 3"),
    "warenkorb-1": MailRule(
        "checkout_started", 2, ("tracking", "cart_open", "no_later_purchase"), "Checkout, Schritt 1"
    ),
    "warenkorb-2": MailRule(
        "checkout_started",
        24,
        ("tracking", "cart_open", "no_later_purchase"),
        "Checkout, Schritt 2",
    ),
    "browse": MailRule(
        "product_viewed",
        24,
        ("tracking", "verified_product_url", "no_later_checkout", "no_later_purchase"),
        "Besuch",
    ),
    "nachkauf": MailRule("order_delivered", 24, ("order_completed",), "Bestellung"),
    "bewertung": MailRule(
        "order_delivered",
        168,
        ("order_completed", "review_eligible"),
        "Bestellung und M9-Einladung",
    ),
    "reaktivierung": MailRule(
        "last_paid_purchase", 90 * 24, ("no_later_purchase",), "Letzter bezahlter Kauf"
    ),
    "anlass": MailRule("occasion_today", 0, ("voluntary_date",), "Anlass und Kalenderjahr"),
}

FILTERS = {
    "tracking": "Tracking-Einwilligung beim Ereignis und bei der aktuellen Prüfung belegt.",
    "verified_product_url": "event.product_url stammt von der tatsächlich besuchten freigegebenen Fokusvariante.",
    "cart_open": "Warenkorb noch offen und enthält Positionen.",
    "no_later_purchase": "Seit dem auslösenden Ereignis wurde kein qualifizierter neuer Kauf erfasst.",
    "no_later_checkout": "Seit der Produktansicht wurde kein neuer Checkout erfasst.",
    "order_completed": "Bezahlte, vollständig zugestellte Bestellung ohne Storno.",
    "review_eligible": "M9 bestätigt Berechtigung und freien Einladungseintrag. Ein gültiger "
    "persönlicher Bewertungslink liegt beim Betreiber vor. Nur einen der beiden "
    "Entwürfe pro Bestellung verwenden.",
    "voluntary_date": "Datum freiwillig für Anlass-Mails angegeben. Tag und Monat stimmen in "
    "Europe/Zurich überein. Der 29. Februar gilt ausschliesslich in Schaltjahren.",
}


@dataclass(frozen=True)
class MailContext:
    """Minimale Testeingabe für dieselben Ablaufregeln wie in der Exportdatei."""

    event: str
    event_at: datetime
    now: datetime
    consent: Consent
    country: str
    already_used: bool = False
    tracking_at_event: bool = False
    tracking_now: bool = False
    verified_product_url: bool = False
    cart_open: bool = False
    later_purchase: bool | None = None
    later_checkout: bool | None = None
    completed_and_delivered: bool = False
    review_eligible: bool = False
    voluntary_occasion: date | None = None


def eligible(message_id: str, context: MailContext) -> bool:
    """Prüft einen Entwurf mit deidentifizierten Ereignisdaten, ohne Nebenwirkungen."""
    rule = RULES[message_id]
    confirmed = context.consent.confirmed_at
    if (
        context.country not in {"CH", "LI"}
        or not context.consent.valid
        or confirmed is None
        or context.event_at.tzinfo is None
        or context.now.tzinfo is None
        or confirmed > context.event_at
        or context.event != rule.event
        or context.already_used
        or context.now < context.event_at + timedelta(hours=rule.delay_hours)
    ):
        return False
    if rule.event == "doi_confirmed" and confirmed != context.event_at:
        return False
    today = context.now.astimezone(ZURICH).date()
    occasion = context.voluntary_occasion
    checks = {
        "tracking": context.tracking_at_event and context.tracking_now,
        "verified_product_url": context.verified_product_url,
        "cart_open": context.cart_open,
        "no_later_purchase": context.later_purchase is False,
        "no_later_checkout": context.later_checkout is False,
        "order_completed": context.completed_and_delivered,
        "review_eligible": context.review_eligible,
        "voluntary_date": occasion is not None
        and (occasion.month, occasion.day) == (today.month, today.day)
        and context.event_at.astimezone(ZURICH).date() == today,
    }
    return all(checks[key] for key in rule.gates)


def spam_check(value: str) -> None:
    if SPAM.search(value):
        raise ValueError("Die E-Mail enthält eine gesperrte Werbeaussage.")


def _target(key: str, product: Product | None) -> str:
    if key.startswith("warenkorb"):
        return "https://luxestyle.ch/cart"
    if key == "bewertung":
        return "{{ event.review_url }}"
    if key == "browse":
        return "{{ event.product_url }}"
    if product and key == "willkommen-2":
        return product.url
    return "https://luxestyle.ch"


def email_plan(data: Snapshot) -> Plan:
    env = Environment(
        loader=PackageLoader("luxestyle_growth", "templates/email"),
        autoescape=select_autoescape(["html"]),
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    )
    template = env.get_template("nachricht.html")
    # Ein gemeinsamer Mailentwurf geht an beide Märkte. Ein nur in einem Land kaufbarer
    # Artikel kann diesen gemeinsamen CTA nicht belegen.
    first = next((p for p in focus(data) if set(p.ships_to) == {"CH", "LI"}), None)
    voucher = next(
        (p for p in data.products if p.is_gift_card and p.handle == "luxestyle-gutschein"
         and p.deliverable and set(p.ships_to) == {"CH", "LI"} and not marketing_blocked(p)),
        None,
    )
    files = {"email/formulare.md": FORMULARE, "email/segmente.md": SEGMENTE}
    steps: list[dict[str, object]] = []
    for key, rule in RULES.items():
        text = MAILS[key]
        target = _target(key, first)
        if target.startswith("https://luxestyle.ch"):
            target = campaign_url(target, source="klaviyo", medium="email", campaign=rule.event, content=key)
        page = template.render(
            text=text,
            target=target,
            owner=Settings.owner,
            contact=Settings.contact,
            voucher={
                "title": voucher.title, "url": campaign_url(voucher.url, source="klaviyo", medium="email",
                    campaign=rule.event, content="anlass-gutschein")
            } if voucher and key == "anlass" else None,
        )
        spam_check(f"{text.subject_a} {text.subject_b} {page}")
        path = f"email/vorlagen/{key}.html"
        files[path] = page
        steps.append(
            {
                "id": key,
                **asdict(rule),
                "html": path,
                "status": "entwurf",
                "subject_variants": [text.subject_a, text.subject_b],
                "preheader": text.preheader,
                "target": target,
            }
        )
    spec = {
        "status": "entwurf",
        "shop": "luxestyle.ch",
        "countries": ["CH", "LI"],
        "source": "synthetische Fixture" if data.is_fixture else "lokaler Datenstand",
        "as_of": data.as_of.isoformat(),
        "channel": "Klaviyo · manuell zu übertragende Spezifikation",
        "global_filters": [
            "Dokumentierter Double-Opt-in mit Zeitstempel und Quelle bereits beim Ereignis.",
            "Einwilligung bei jedem Schritt erneut prüfen. Abmeldung und Suppression sperren.",
            "Nur bestätigtes Land CH oder LI. Fehlende Bedingungen sperren.",
            "Schritt pro Ereignis höchstens einmal. Keine Wiederaufnahme nach Abmeldung.",
        ],
        "gate_definitions": FILTERS,
        "fields": {
            "doi": ["double_opt_in", "confirmed_at", "source", "opted_out"],
            "unsubscribe": "{% unsubscribe_link %}",
            "review_url": "Nur bestätigter privater Trustpilot-Einladungslink.",
        },
        "messages": steps,
    }
    files["email/flows.json"] = json.dumps(spec, ensure_ascii=False, indent=2) + "\n"
    return Plan(files, len(steps) + 3 + 5)


@app.command("plan")
def plan_command(ctx: typer.Context) -> None:
    """E-Mail-Spezifikation, zwei Betreffe pro Schritt, Formulare und HTML ausgeben."""
    publish(ctx, email_plan(snapshot(ctx)))
