#!/usr/bin/env python3
"""Täglicher Bericht zum KI-Helfer per Telegram (nur lesend bei Stripe und Cloudflare).

Zählt Abos nach Status (Stripe, Preise mit lookup_key ki_helfer_*), neue Abos und Kündigungen
der letzten 24 Stunden und die Demo-Nutzung von gestern (KV-Zähler demo:alle:<datum>).
Meldet nur, wenn etwas passiert ist; montags immer eine Wochenübersicht.

Env: STRIPE_API_KEY, CLOUDFLARE_API_TOKEN, CLOUDFLARE_ACCOUNT_ID, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID.
TROCKEN=1: nichts senden, nur ausgeben. Fehlende Zugänge werden als «nicht messbar» gemeldet, nie geraten.
"""
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

LOOKUP = {"ki_helfer_starter_monat": "Starter", "ki_helfer_pro_monat": "Pro"}


def _get(url, headers, timeout=20):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode()


def stripe_abos(key, get=_get):
    """Alle Abos mit KI-Helfer-Preis (alle Status), seitenweise."""
    abos, start = [], None
    while True:
        q = [("limit", "100"), ("status", "all"), ("expand[]", "data.items.data.price"), ("expand[]", "data.customer")]
        if start:
            q.append(("starting_after", start))
        s, t = get("https://api.stripe.com/v1/subscriptions?" + urllib.parse.urlencode(q), {"Authorization": "Bearer " + key})
        j = json.loads(t)
        for a in j.get("data", []):
            plan = next((LOOKUP[i["price"].get("lookup_key")] for i in a.get("items", {}).get("data", [])
                         if isinstance(i.get("price"), dict) and i["price"].get("lookup_key") in LOOKUP), None)
            if plan:
                abos.append({"id": a["id"], "plan": plan, "status": a.get("status"), "created": a.get("created") or 0,
                             "canceled_at": a.get("canceled_at") or 0,
                             "email": (a.get("customer") or {}).get("email") if isinstance(a.get("customer"), dict) else None})
        if not j.get("has_more") or not j.get("data"):
            return abos
        start = j["data"][-1]["id"]


def demo_gestern(token, account, tag, get=_get):
    h = {"Authorization": "Bearer " + token}
    base = f"https://api.cloudflare.com/client/v4/accounts/{account}/storage/kv/namespaces"
    s, t = get(base + "?per_page=100", h)
    ns = [n for n in json.loads(t).get("result") or [] if n.get("title") == "HELFER_KV"]
    if not ns:
        return None
    try:
        s, t = get(f"{base}/{ns[0]['id']}/values/" + urllib.parse.quote(f"demo:alle:{tag}", safe=""), h)
        return int(t.strip() or 0)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return 0
        raise


TITEL = {"offerte": "Offerte", "mail": "E-Mail", "nachfassen": "Nachfassen", "zahlung": "Zahlungserinnerung", "einwand": "Preis-Einwand", "bewertung": "Bewertung", "social": "Social Media", "ueberarbeiten": "Überarbeiten"}


def stat_monat(token, account, monat, get=_get):
    """Anonyme Monatszähler (Entwürfe und gelobte je Werkzeug) aus dem KV. None = nicht messbar, {} = noch nichts."""
    h = {"Authorization": "Bearer " + token}
    base = f"https://api.cloudflare.com/client/v4/accounts/{account}/storage/kv/namespaces"
    s, t = get(base + "?per_page=100", h)
    ns = [n for n in json.loads(t).get("result") or [] if n.get("title") == "HELFER_KV"]
    if not ns:
        return None
    try:
        s, t = get(f"{base}/{ns[0]['id']}/values/" + urllib.parse.quote(f"stat:{monat}", safe=""), h)
        d = json.loads(t or "{}")
        return d if isinstance(d, dict) else {}
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {}
        raise


def wuensche_monat(token, account, monat, get=_get):
    """Anzahl der Kundenwünsche im Monat (nur der Zähler, nie die Texte). None = nicht messbar, 0 = noch keine."""
    h = {"Authorization": "Bearer " + token}
    base = f"https://api.cloudflare.com/client/v4/accounts/{account}/storage/kv/namespaces"
    s, t = get(base + "?per_page=100", h)
    ns = [n for n in json.loads(t).get("result") or [] if n.get("title") == "HELFER_KV"]
    if not ns:
        return None
    try:
        s, t = get(f"{base}/{ns[0]['id']}/values/" + urllib.parse.quote(f"wuensche:{monat}", safe=""), h)
        return int(str(t).strip() or 0)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return 0
        raise
    except ValueError:
        return None


def stat_zeile(stat, monat):
    if stat is None:
        return "Gebrauch: nicht messbar"
    teile = []
    for a, z in sorted(stat.items(), key=lambda kv: -int((kv[1] or {}).get("n", 0))):
        if not isinstance(z, dict) or a not in TITEL:
            continue
        n, g = int(z.get("n", 0) or 0), int(z.get("g", 0) or 0)
        teile.append(f"{TITEL[a]} {n}" + (f" ({g} gelobt)" if g else ""))
    return f"Gebrauch {monat}: " + (", ".join(teile) if teile else "noch keine Entwürfe")


def klaviyo_status(abos, key, post=None):
    """Setzt ki_helfer_status je Kunde in Klaviyo (für die Testphasen-Erinnerung). Gibt Anzahl ok zurück."""
    def _post(url, body):
        req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST", headers={
            "Authorization": "Klaviyo-API-Key " + key, "revision": "2024-10-15",
            "content-type": "application/vnd.api+json", "accept": "application/vnd.api+json"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    post = post or _post
    neuester = {}
    for a in sorted(abos, key=lambda a: a["created"]):
        if a.get("email"):
            neuester[a["email"].lower()] = a
    ok = 0
    for email, a in neuester.items():
        try:
            s = post("https://a.klaviyo.com/api/profile-import/", {"data": {"type": "profile", "attributes": {
                "email": email, "properties": {"ki_helfer_status": a["status"], "ki_helfer_paket": a["plan"]}}}})
            ok += 1 if s in (200, 201, 202) else 0
        except Exception:
            pass
    return ok


def bericht(abos, demo, jetzt, wochentag_immer=0, stat=False, klaviyo=True, wuensche=None):
    tag = 24 * 3600
    t = jetzt.timestamp()
    neu = [a for a in abos if a["created"] >= t - tag]
    weg = [a for a in abos if a["canceled_at"] and a["canceled_at"] >= t - tag]
    zahl = {}
    for a in abos:
        zahl[a["status"]] = zahl.get(a["status"], 0) + 1
    aktiv = zahl.get("active", 0); test = zahl.get("trialing", 0)
    mrr = sum(29 if a["plan"] == "Starter" else 79 for a in abos if a["status"] in ("active", "past_due"))
    zeilen = ["KI-Helfer, Stand " + jetzt.strftime("%d.%m.%Y")]
    zeilen.append(f"Abos: {aktiv} bezahlt, {test} in Testphase, {zahl.get('past_due', 0)} Zahlung offen, {zahl.get('canceled', 0)} gekündigt")
    zeilen.append(f"Monatsumsatz laufend: CHF {mrr}")
    if neu:
        zeilen.append("Neu (24 h): " + ", ".join(f"{a['plan']} ({a['status']})" for a in neu))
    if weg:
        zeilen.append("Gekündigt (24 h): " + ", ".join(a["plan"] for a in weg))
    zeilen.append("Demo gestern: " + ("nicht messbar" if demo is None else f"{demo} Anfragen"))
    if stat is not False and jetzt.weekday() == wochentag_immer:
        zeilen.append(stat_zeile(stat, jetzt.strftime("%Y-%m")))
    if wuensche is not None and jetzt.weekday() == wochentag_immer:
        zeilen.append(f"Kundenwünsche {jetzt.strftime('%Y-%m')}: {wuensche}")
    if not klaviyo:
        zeilen.append("Klaviyo-Schlüssel fehlt: keine Willkommens- und Testende-Mails (Besitzer-Schritt offen).")
    etwas = bool(neu or weg or (demo or 0) > 0)
    return "\n".join(zeilen), etwas or jetzt.weekday() == wochentag_immer


def main():
    jetzt = dt.datetime.now(dt.timezone.utc)
    gestern = (jetzt - dt.timedelta(days=1)).strftime("%Y-%m-%d")
    fehler = []
    abos, demo = [], None
    if os.environ.get("STRIPE_API_KEY"):
        try:
            abos = stripe_abos(os.environ["STRIPE_API_KEY"].strip())
        except Exception as e:
            fehler.append(f"Stripe nicht lesbar ({type(e).__name__})")
    else:
        fehler.append("STRIPE_API_KEY fehlt")
    if os.environ.get("CLOUDFLARE_API_TOKEN") and os.environ.get("CLOUDFLARE_ACCOUNT_ID"):
        try:
            demo = demo_gestern(os.environ["CLOUDFLARE_API_TOKEN"].strip(), os.environ["CLOUDFLARE_ACCOUNT_ID"].strip(), gestern)
        except Exception as e:
            fehler.append(f"Cloudflare nicht lesbar ({type(e).__name__})")
    if abos and os.environ.get("KLAVIYO_PRIVATE_KEY") and os.environ.get("TROCKEN") != "1":
        n_ok = klaviyo_status(abos, os.environ["KLAVIYO_PRIVATE_KEY"].strip())
        print(f"Klaviyo-Status nachgeführt: {n_ok}")
    stat = False
    if os.environ.get("CLOUDFLARE_API_TOKEN") and os.environ.get("CLOUDFLARE_ACCOUNT_ID"):
        try:
            stat = stat_monat(os.environ["CLOUDFLARE_API_TOKEN"].strip(), os.environ["CLOUDFLARE_ACCOUNT_ID"].strip(), jetzt.strftime("%Y-%m"))
        except Exception as e:
            fehler.append(f"Zähler nicht lesbar ({type(e).__name__})")
    wuensche = None
    if os.environ.get("CLOUDFLARE_API_TOKEN") and os.environ.get("CLOUDFLARE_ACCOUNT_ID"):
        try:
            wuensche = wuensche_monat(os.environ["CLOUDFLARE_API_TOKEN"].strip(), os.environ["CLOUDFLARE_ACCOUNT_ID"].strip(), jetzt.strftime("%Y-%m"))
        except Exception as e:
            fehler.append(f"Wunschzähler nicht lesbar ({type(e).__name__})")
    text, senden = bericht(abos, demo, jetzt, stat=stat, klaviyo=bool(os.environ.get("KLAVIYO_PRIVATE_KEY")), wuensche=wuensche)
    if fehler:
        text += "\nWarnung: " + "; ".join(fehler)
        senden = True
    print(text)
    print("senden:", senden)
    if senden and os.environ.get("TROCKEN") != "1":
        tok, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
        if not (tok and chat):
            print("Telegram nicht eingerichtet, nichts gesendet")
            return 0
        body = json.dumps({"chat_id": chat, "text": text}).encode()
        req = urllib.request.Request(f"https://api.telegram.org/bot{tok}/sendMessage", data=body, headers={"content-type": "application/json"})
        urllib.request.urlopen(req, timeout=20).read()
        print("Telegram gesendet")
    return 1 if fehler and not abos and demo is None else 0


if __name__ == "__main__":
    sys.exit(main())
