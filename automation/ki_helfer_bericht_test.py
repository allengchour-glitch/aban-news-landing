#!/usr/bin/env python3
"""Tests für ki_helfer_bericht.py ohne Netz."""
import datetime as dt
import json
import os
import sys
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ki_helfer_bericht as kb

n = 0
def ok(c, m):
    global n
    assert c, m
    n += 1

jetzt = dt.datetime(2026, 12, 2, 6, 0, tzinfo=dt.timezone.utc)  # Mittwoch
t = jetzt.timestamp()

def preis(k):
    return {"items": {"data": [{"price": {"lookup_key": k}}]}}

seiten = [
    {"data": [dict(id="s1", status="active", created=t - 9 * 86400, canceled_at=None, **preis("ki_helfer_pro_monat")),
              dict(id="s2", status="trialing", created=t - 3600, canceled_at=None, **preis("ki_helfer_starter_monat")),
              dict(id="x", status="active", created=t - 3600, canceled_at=None, **preis("anderes"))], "has_more": True},
    {"data": [dict(id="s3", status="canceled", created=t - 20 * 86400, canceled_at=t - 600, **preis("ki_helfer_starter_monat"))], "has_more": False},
]
aufrufe = []
def get_stripe(url, h, timeout=20):
    aufrufe.append(url); ok(h["Authorization"] == "Bearer sk", "Stripe-Schlüssel")
    return 200, json.dumps(seiten[len(aufrufe) - 1])

abos = kb.stripe_abos("sk", get=get_stripe)
ok([a["id"] for a in abos] == ["s1", "s2", "s3"], "nur KI-Helfer-Abos, über Seiten")
ok("starting_after=x" in aufrufe[1], "Blättern mit letzter id")

text, senden = kb.bericht(abos, 7, jetzt)
ok("1 bezahlt, 1 in Testphase" in text and "1 gekündigt" in text, "Zählung")
ok("CHF 79" in text, "Monatsumsatz nur bezahlte")
ok("Neu (24 h): Starter (trialing)" in text, "neue Abos")
ok("Gekündigt (24 h): Starter" in text, "Kündigung")
ok("Demo gestern: 7 Anfragen" in text and senden, "Demo und senden")

ruhig = [dict(a, created=t - 30 * 86400, canceled_at=0) for a in abos]
text, senden = kb.bericht(ruhig, 0, jetzt)
ok(not senden, "nichts passiert, Mittwoch: still")
text, senden = kb.bericht(ruhig, 0, jetzt + dt.timedelta(days=5))
ok(senden, "Montag: immer senden")
text, senden = kb.bericht(ruhig, None, jetzt)
ok("nicht messbar" in text, "Demo unbekannt wird nicht geraten")

def get_cf(url, h, timeout=20):
    if url.endswith("per_page=100"):
        return 200, json.dumps({"result": [{"title": "ANDERS", "id": "a"}, {"title": "HELFER_KV", "id": "ns1"}]})
    ok("/ns1/values/demo%3Aalle%3A2026-12-01" in url, "richtiger Schlüssel")
    return 200, "12"
ok(kb.demo_gestern("tok", "acc", "2026-12-01", get=get_cf) == 12, "KV-Zähler gelesen")

def get_cf404(url, h, timeout=20):
    if url.endswith("per_page=100"):
        return 200, json.dumps({"result": [{"title": "HELFER_KV", "id": "ns1"}]})
    raise urllib.error.HTTPError(url, 404, "nf", {}, None)
ok(kb.demo_gestern("tok", "acc", "2026-12-01", get=get_cf404) == 0, "kein Zähler = 0")

def get_cf_leer(url, h, timeout=20):
    return 200, json.dumps({"result": []})
ok(kb.demo_gestern("tok", "acc", "2026-12-01", get=get_cf_leer) is None, "kein Namespace = nicht messbar")

# Nutzungszähler (anonym, montags im Bericht)
def get_stat(url, h, timeout=20):
    if url.endswith("per_page=100"):
        return 200, json.dumps({"result": [{"title": "HELFER_KV", "id": "ns1"}]})
    ok("/ns1/values/stat%3A2026-12" in url, "richtiger Zählerschlüssel")
    return 200, json.dumps({"mail": {"n": 5, "g": 2}, "offerte": {"n": 41, "g": 29}, "hack": {"n": 9, "g": 9}, "social": {"n": 0, "g": 0}})
st = kb.stat_monat("tok", "acc", "2026-12", get=get_stat)
ok(st["offerte"]["n"] == 41, "Zähler gelesen")
zeile = kb.stat_zeile(st, "2026-12")
ok(zeile == "Gebrauch 2026-12: Offerte 41 (29 gelobt), E-Mail 5 (2 gelobt), Social Media 0", "Zählerzeile sortiert nach Gebrauch, unbekannte Werkzeuge ignoriert: " + zeile)
ok(kb.stat_zeile({}, "2026-12") == "Gebrauch 2026-12: noch keine Entwürfe", "keine Zähler = noch keine Entwürfe")
ok("nicht messbar" in kb.stat_zeile(None, "2026-12"), "Zähler unbekannt wird nicht geraten")
ok(kb.stat_monat("tok", "acc", "2026-12", get=get_cf404) == {}, "kein Zählerwert = leer")
ok(kb.stat_monat("tok", "acc", "2026-12", get=get_cf_leer) is None, "kein Namespace = nicht messbar (Zähler)")
montag = dt.datetime(2026, 12, 7, 6, 0, tzinfo=dt.timezone.utc)
text, senden = kb.bericht(ruhig, 0, montag, stat=st)
ok("Gebrauch 2026-12: Offerte 41" in text, "Montag: Zählerzeile im Bericht")
text, senden = kb.bericht(ruhig, 0, montag + dt.timedelta(days=2), stat=st)
ok("Gebrauch" not in text, "Mittwoch: keine Zählerzeile")
text, senden = kb.bericht(ruhig, 0, montag)
ok("Gebrauch" not in text, "ohne Zähler-Angabe keine Zeile (alte Aufrufe unverändert)")

posts = []
def post(url, body):
    posts.append(body); return 202
abos_mail = [dict(abos[0], email="A@x.ch", created=1, status="canceled"), dict(abos[1], email="a@x.ch", created=2, status="trialing"), dict(abos[2], email=None)]
ok(kb.klaviyo_status(abos_mail, "pk", post=post) == 1, "ein Profil je E-Mail, ohne E-Mail übersprungen")
ok(posts[0]["data"]["attributes"]["properties"]["ki_helfer_status"] == "trialing", "neuestes Abo zählt")
ok(posts[0]["data"]["attributes"]["email"] == "a@x.ch", "E-Mail klein")
def post_fehler(url, body):
    raise OSError("netz")
ok(kb.klaviyo_status(abos_mail, "pk", post=post_fehler) == 0, "Fehler bricht nicht ab")
text, senden = kb.bericht(ruhig, 0, jetzt, klaviyo=False)
ok("Klaviyo-Schlüssel fehlt" in text and not senden, "Klaviyo fehlt: Zeile im Bericht, löst aber keine Meldung aus")
text, senden = kb.bericht(ruhig, 0, jetzt)
ok("Klaviyo" not in text, "Klaviyo da (Vorgabe): keine Zeile")
text, senden = kb.bericht(ruhig, 0, montag if 'montag' in globals() else jetzt + dt.timedelta(days=5), wuensche=4)
ok("Kundenwünsche" in text and ": 4" in text, "Montag: Wunschzähler im Bericht")
text, senden = kb.bericht(ruhig, 0, jetzt, wuensche=4)
ok("Kundenwünsche" not in text, "Mittwoch: keine Wunschzeile")
def kv_get(url, h):
    if "namespaces?" in url: return 200, json.dumps({"result": [{"title": "HELFER_KV", "id": "n1"}]})
    return 200, "7"
ok(kb.wuensche_monat("t", "a", "2026-12", get=kv_get) == 7, "Wunschzähler aus dem KV gelesen")
print(f"ok Prüfungen KI-Helfer-Bericht: {n}")
