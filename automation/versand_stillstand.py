#!/usr/bin/env python3
"""Versand-Ampel: meldet Sendungen, die eine Nummer haben, aber nie losgefahren sind.

Warum es das braucht (09.09.2026): #1017 und #1018 wurden am 07.09. bezahlt, bekamen binnen
Minuten eine Sendungsnummer, und Shopify hat beide Kunden benachrichtigt. Zwei Tage spaeter
zeigte CJs Sendungsverfolgung fuer beide genau EINE leere Station — die Pakete waren nie beim
Carrier. Gesehen hat es nur der Betreiber, weil er zufaellig in die CJ-App schaute.

Die Bestell-Ampel konnte das NICHT sehen: sie meldet bezahlte, UNERFUELLTE Bestellungen.
Diese hier sind in Shopify FULFILLED — fuer sie sah alles erledigt aus.
**Eine Sendungsnummer ist ein Label, keine Uebergabe.**

Die Gegenprobe, die den Befund hart macht, ist gemessen: die zugestellte Sendung LX1014
(EQKPT8612454928YQ) hat 21 Stationen, die beiden haengenden je 1. Ein leeres Feld ist erst
ein Befund, wenn es bei einem bekannt-gelungenen Fall gefuellt waere.

MELDET NUR — schreibt nichts, storniert nichts. Eine Zeile in der Keepalive-Ausgabe, und nur
wenn es etwas zu melden gibt. Ein Ausfall meldet «unklar», nie Schweigen.
"""
import re, json, os, sys, time, urllib.request, datetime as dt
import os as _os_takt, sys as _sys_takt
_sys_takt.path.insert(0, _os_takt.path.join(_os_takt.environ.get('REPO', '/home/user/aban-news-landing'), 'automation'))
from cj_takt import takt  # 21.09.: reservierte Startzeiten gegen CJs 1/s-Drossel

SHOP = "au3j0y-hq.myshopify.com"
STILL_H = int(os.environ.get("STILL_H", "48"))   # ab hier zeigt die Ampel die Sendung (Info)
# 02.10.2026 (Betreiber «ab wann bei iris cj melden»): gemessen bezahlt → Übergabe an den Carrier 1–5 T (LX1012/LX1015
# je 3 T, Journal 02.10.) — 48 h ohne Scan ist NORMAL, kein ⛔. Erst ab IRIS_H wird es ein Fall für CJs Agentin Iris.
IRIS_H = int(os.environ.get("IRIS_H", "120"))
MAX_NR  = int(os.environ.get("MAX_NR", "15"))    # Deckel gegen CJs 1-Anfrage/Sekunde-Limit

def shop(q):
    tok = open("/tmp/cj_shop_token.txt").read().strip()
    req = urllib.request.Request(f"https://{SHOP}/admin/api/2026-01/graphql.json",
        data=json.dumps({"query": q}).encode(),
        headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    fehler = "keine Daten"
    for versuch in range(6):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=30))
        except Exception as e:
            fehler = str(e)[:80]; time.sleep(2 + 2 * versuch); continue
        if d.get("data"):
            return d["data"], ""
        errs = d.get("errors") or []
        fehler = (errs[0].get("message") if errs else "keine Daten")
        # Eine Drosselung ist kein Abbruchgrund — sie sagt nur, wie lange zu warten ist.
        ts = (d.get("extensions") or {}).get("cost", {}).get("throttleStatus") or {}
        if ts:
            fehlt = 20 - ts.get("currentlyAvailable", 0)
            time.sleep(max(2, fehlt / max(ts.get("restoreRate", 50), 1) + 1))
        else:
            time.sleep(2 + 2 * versuch)
    return None, fehler

def cj_token():
    return json.load(open("/tmp/cj_token.json"))["accessToken"]

def cj(url, tok, tries=6):
    for i in range(tries):
        try:
            takt()
            r = urllib.request.Request(url, headers={"CJ-Access-Token": tok})
            return json.load(urllib.request.urlopen(r, timeout=30)), ""
        except Exception as e:
            # 429 ist der geteilte Eimer (vier Grind-Runner), kein Ausfall.
            if "429" in str(e):
                time.sleep(2 + i); continue
            return None, str(e)[:60]
    return None, "gedrosselt"

ETIKETT = re.compile(r"label created|shipping label|warehouse is processing|order (has been )?(received|placed)", re.I)

def stationen(tok, nummer):
    """(Zahl der Stationen, Status, Fehler). data ist bei getTrackInfo eine LISTE."""
    j, err = cj("https://developers.cjdropshipping.com/api2.0/v1/logistic/"
                f"getTrackInfo?trackNumber={nummer}", tok)
    if j is None:
        return None, None, err
    d = j.get("data")
    if isinstance(d, list):
        d = d[0] if d else {}
    d = d or {}
    # 03.10.2026: #1020 bekam eine ZWEITE Lager-Zeile («Shipping Label Created» 12:48 nach «Label created. Warehouse
    # is processing» 04:48) und CJ-Status «Dispatched» — die Ampel zählte 2 Stationen und schwieg, obwohl kein
    # Carrier-Scan existiert. Gezählt werden nur echte Stationen; Etiketten-/Lagerzeilen nicht.
    echte = [r for r in (d.get("routes") or []) if not ETIKETT.search(r.get("remark") or "")]
    return len(echte), (d.get("trackingStatus") or "?"), ""

def ist_abgeschlossen(o):
    """True, wenn die Bestellung kaufmännisch zu ist: ganz erstattet oder storniert. Dann wartet niemand mehr auf das Paket.
    ANLASS 21.12.2026: #1061 (Drohne, Rückläufer aus Shanghai) war seit 17.12. von CJ erstattet und in Shopify mit CHF 75.51
    ganz erstattet (REFUNDED), die Ampel rief aber noch vier Tage lang «⛔ VERSAND STEHT STILL … JETZT Iris melden».
    Eine TEIL-Erstattung (PARTIALLY_REFUNDED) schliesst die Bestellung NICHT: der Rest der Ware ist noch unterwegs."""
    return bool(o.get("cancelledAt")) or (o.get("displayFinancialStatus") or "").upper() == "REFUNDED"


def kandidaten_aus(orders, now, still_h=None, iris_h=None):
    """Rein, ohne Netz: [(Bestellnummer, Sendungsnummer, Alter in h, Zeitpunkt «Iris ab»)] aller Sendungen, die älter als
    still_h sind, eine Nummer tragen und zu einer NICHT abgeschlossenen Bestellung gehören."""
    still_h = STILL_H if still_h is None else still_h
    iris_h = IRIS_H if iris_h is None else iris_h
    kandidaten = []
    for o in orders:
        if ist_abgeschlossen(o):
            continue
        for f in (o.get("fulfillments") or []):
            ts = f.get("createdAt")
            if not ts:
                continue
            erstellt = dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))
            alter = (now - erstellt).total_seconds() / 3600
            if alter < still_h:
                continue
            for t in (f.get("trackingInfo") or []):
                if t.get("number"):
                    kandidaten.append((o["name"], t["number"], alter, erstellt + dt.timedelta(hours=iris_h)))
    return kandidaten


def selbsttest():
    """Je Schutzbedingung ein Fall, in dem NUR sie entscheidet (Mutationsprobe von aussen: automation/versand_stillstand.py
    kopieren, eine Bedingung ausbauen, der Selbsttest muss rot werden)."""
    now = dt.datetime(2026, 12, 21, 16, 0, tzinfo=dt.timezone.utc)
    alt = "2026-12-13T06:00:00Z"      # 202 h vor now
    jung = "2026-12-20T16:00:00Z"     # 24 h vor now
    def o(name, status="PAID", storno=None, ts=alt, nr="EQKPT1"):
        return {"name": name, "displayFinancialStatus": status, "cancelledAt": storno,
                "fulfillments": [{"createdAt": ts, "trackingInfo": ([{"number": nr}] if nr else [])}]}
    faelle = [
        ("Gutfall: bezahlt, alt, mit Nummer → Kandidat", [o("#A")], ["#A"]),
        ("ganz erstattet (REFUNDED) → kein Kandidat (#1061)", [o("#B", status="REFUNDED")], []),
        ("Schreibweise refunded klein → kein Kandidat", [o("#B2", status="refunded")], []),
        ("storniert → kein Kandidat", [o("#C", storno="2026-12-18T05:16:41Z")], []),
        ("TEIL-erstattet bleibt Kandidat", [o("#D", status="PARTIALLY_REFUNDED")], ["#D"]),
        ("jünger als STILL_H → kein Kandidat", [o("#E", ts=jung)], []),
        ("ohne Sendungsnummer → kein Kandidat", [o("#F", nr=None)], []),
        ("Fulfillment ohne Datum → kein Kandidat", [o("#G", ts=None)], []),
        ("Sendungseintrag mit leerer Nummer → kein Kandidat", [{"name": "#G2", "displayFinancialStatus": "PAID", "cancelledAt": None,
            "fulfillments": [{"createdAt": alt, "trackingInfo": [{"number": None}, {"number": ""}]}]}], []),
        ("Status fehlt ganz (alte Antwort) → Kandidat, nicht verschluckt", [{"name": "#H", "fulfillments": [{"createdAt": alt, "trackingInfo": [{"number": "X"}]}]}], ["#H"]),
        ("gemischt: nur die offene bleibt", [o("#I", status="REFUNDED"), o("#J")], ["#J"]),
    ]
    fehler = 0
    for name, orders, soll in faelle:
        ist = [k[0] for k in kandidaten_aus(orders, now, still_h=48, iris_h=120)]
        ok = ist == soll
        fehler += not ok
        print(("  ok     " if ok else "  FEHLER ") + f"{name}: {ist}")
    k = kandidaten_aus([o("#A")], now, still_h=48, iris_h=120)[0]
    ok = abs(k[2] - 202.0) < 0.01 and k[3] == dt.datetime(2026, 12, 18, 6, 0, tzinfo=dt.timezone.utc)
    fehler += not ok
    print(("  ok     " if ok else "  FEHLER ") + f"Alter 202 h und «Iris ab» = Fulfillment + 120 h: {k[2]:.1f} h, {k[3]:%d.%m. %H:%M}")
    print("versand_stillstand selbsttest: " + ("ALLES OK" if not fehler else f"{fehler} FEHLER"))
    return 0 if not fehler else 1


def main():
    seit = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=30)).strftime("%Y-%m-%d")
    q = ('{orders(first:25,query:"fulfillment_status:shipped AND created_at:>' + seit + '",'
         'sortKey:CREATED_AT,reverse:true){nodes{name cancelledAt displayFinancialStatus '
         'fulfillments{createdAt trackingInfo{number}}}}}')
    data, fehler = shop(q)
    if data is None:
        print(f"VERSAND: unklar (Shopify: {fehler})"); return 0
    try:
        tok = cj_token()
    except Exception as e:
        print(f"VERSAND: unklar (kein CJ-Token: {e})"); return 0

    now = dt.datetime.now(dt.timezone.utc)
    kandidaten = kandidaten_aus(data["orders"]["nodes"], now)

    befunde, warten, unklar = [], [], 0
    for name, nr, alter, iris_ab in kandidaten[:MAX_NR]:
        n, status, err = stationen(tok, nr)
        time.sleep(1.2)
        if n is None:
            unklar += 1; continue
        # Kennt CJ die Nummer gar nicht (0 Stationen, kein Status), ist das eine ANDERE
        # Klasse — etwa eine Printful-Sendung. Kein Befund, sonst meldet die Ampel Fremdes.
        if n == 0 and status in ("?", None):
            continue
        if (status or "").lower().startswith("deliver"):
            continue
        if n <= 1:
            if alter >= IRIS_H:
                befunde.append(f"{name} {nr} seit {alter:.0f}h ohne Scan → JETZT Iris melden (Text: COWORK-BEFEHL «Iris»)")
            else:
                warten.append(f"{name} {alter:.0f}h im Lager (normal bis {IRIS_H // 24} T) · Iris erst ab "
                              f"{iris_ab:%d.%m. %H:%M} UTC")

    if befunde:
        print("⛔ VERSAND STEHT STILL: " + " · ".join(befunde + warten))
        return 1
    if warten:
        print("VERSAND: " + " · ".join(warten))
    if unklar:
        print(f"VERSAND: unklar ({unklar} Sendung(en) bei CJ nicht abfragbar)")
    return 0

if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main())
