"""Nur lesender Abgleich der privaten Monitor-Aufträge. Keine Rohdaten speichern."""
import logging
import os
from pathlib import Path
import re
import time


KONFIG = Path(__file__).resolve().parents[1] / "js/checkout-config.js"


def monitor_link():
    text = KONFIG.read_text(encoding="utf-8")
    links = re.findall(r'^\s*MONITOR_ABO_URL:\s*"(https://buy\.stripe\.com/[A-Za-z0-9]+)"', text, re.M)
    if len(links) != 1 or text.count("MONITOR_ABO_URL:") != 1 or text.count(links[0]) != 1:
        raise ValueError("Monitor-Link fehlt oder ist nicht eindeutig.")
    return links[0]


def leser():
    # Die SDK-Protokolle enthalten auch URLs mit Abo-ID und ganze Antworten.
    if (os.environ.get("STRIPE_LOG", "").lower() in {"info", "debug"}
            or logging.getLogger("stripe").isEnabledFor(logging.INFO)
            or logging.getLogger("urllib3.connectionpool").isEnabledFor(logging.DEBUG)):
        raise ValueError("Für den privaten Abgleich die ausführliche Protokollierung ausschalten.")
    key = os.environ.get("STRIPE_READ_ONLY_KEY", "").strip()
    if not key.startswith("rk_live_"):
        raise ValueError("Eingeschränkter Stripe-Lesezugang fehlt.")
    try:
        from stripe import RequestsClient, StripeClient
        return StripeClient(key, stripe_version="2026-11-18.endive", max_network_retries=0,
                            http_client=RequestsClient(timeout=15))
    except ImportError:
        raise ValueError("Stripe-SDK oder Abhängigkeit fehlt. Siehe monitor/README.md.") from None


def einzeln(liste):
    if liste["has_more"] is not False or not isinstance(liste["data"], list) or len(liste["data"]) != 1:
        raise ValueError("Keine eindeutige Zuordnung")
    return liste["data"][0]


def monatspreis(preis):
    return (preis["livemode"] is True and preis["id"].startswith("price_")
            and preis["product"].startswith("prod_") and preis["currency"] == "eur"
            and preis["unit_amount"] == 900 and preis["recurring"]["interval"] == "month"
            and preis["recurring"]["interval_count"] == 1)


def passt(abo, session, vertrag, link, jetzt):
    """Ein abgeschlossener Checkout allein belegt keine bezahlte Folgeperiode."""
    sid = abo["stripe_abo"]
    kunde = vertrag["customer"]
    ziel = session["payment_link"]
    kauf = einzeln(session["line_items"])
    posten = einzeln(vertrag["items"])
    preis = posten["price"]
    rechnung = vertrag["latest_invoice"]
    zeile = einzeln(rechnung["lines"])
    details = zeile["parent"]["subscription_item_details"]
    position = zeile["pricing"]["price_details"]
    start, ende = posten["current_period_start"], posten["current_period_end"]
    return (
        all(o["livemode"] is True for o in (session, ziel, vertrag, kunde, rechnung, zeile))
        and session["mode"] == "subscription" and session["status"] == "complete"
        and session["payment_status"] == "paid" and ziel["url"] == link
        and session["subscription"] == vertrag["id"] == posten["subscription"] == sid
        and kunde["id"].startswith("cus_") and session["customer"] == kunde["id"] == rechnung["customer"]
        and kunde["email"] == abo["email"]
        and vertrag["status"] == "active" and vertrag["pause_collection"] is None
        and monatspreis(kauf["price"]) and monatspreis(preis)
        and kauf["quantity"] == posten["quantity"] == zeile["quantity"] == 1
        and kauf["price"]["id"] == preis["id"] == position["price"]
        and kauf["price"]["product"] == preis["product"] == position["product"]
        and vertrag["currency"] == rechnung["currency"] == zeile["currency"] == "eur"
        and rechnung["parent"]["subscription_details"]["subscription"] == sid
        and rechnung["id"].startswith("in_") and zeile["invoice"] == rechnung["id"]
        and rechnung["status"] == "paid" and rechnung["amount_remaining"] == 0
        and type(rechnung["amount_paid"]) is int and rechnung["amount_paid"] > 0
        and rechnung.get("amount_paid_off_stripe") in (None, 0)
        and rechnung["post_payment_credit_notes_amount"] == 0
        and details["subscription"] == sid and details["proration"] is False
        and posten["id"].startswith("si_") and details["subscription_item"] == posten["id"]
        and zeile["period"]["start"] == start and zeile["period"]["end"] == ende
        and start <= jetzt < ende
    )


def pruefen(abos, client, link, jetzt=None, *, auftrag=None):
    """Lokal immer die ganze Liste prüfen, bei Einzelübergabe nur das gewählte Abo abrufen."""
    gesehen = set()
    auswahl = []
    for nr, abo in enumerate(abos, 1):
        sid = abo.get("stripe_abo")
        if (not isinstance(sid, str) or not re.fullmatch(r"sub_[A-Za-z0-9]+", sid)
                or sid in gesehen or not re.fullmatch(r"[^@\s]+@[^@\s]+", abo.get("email", ""))):
            raise ValueError(f"Stripe-Zuordnung oder E-Mail bei Eintrag {nr} fehlt oder ist uneindeutig.")
        gesehen.add(sid)
        if auftrag is None or abo.get("id") == auftrag:
            auswahl.append((nr, abo))

    if auftrag is not None and len(auswahl) != 1:
        raise ValueError("Auftrag fehlt in der aktuellen Aboliste oder ist uneindeutig.")
    for nr, abo in auswahl:
        sid = abo["stripe_abo"]
        try:
            sessions = client.v1.checkout.sessions.list(params={
                "subscription": sid, "limit": 2, "expand": ["data.payment_link", "data.line_items"]
            }).to_dict()
            session = einzeln(sessions)
            vertrag = client.v1.subscriptions.retrieve(sid, params={
                "expand": ["customer", "latest_invoice"]
            }).to_dict()
            ok = passt(abo, session, vertrag, link, time.time() if jetzt is None else jetzt)
        except Exception:
            # SDK-Fehler können Kunden- oder Anfragedaten enthalten.
            raise ValueError(f"Stripe-Abgleich bei Eintrag {nr} nicht möglich. Kein Bericht erstellt.") from None
        if not ok:
            raise ValueError(f"Bezahltes Monitor-Abo bei Eintrag {nr} nicht bestätigt. Kein Bericht erstellt.")
