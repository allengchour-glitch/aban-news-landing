#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""paket_waechter.py — Paket-Wächter NACH dem Versand (29.11.2026, Betreiber «ja fix alles», Punkt 2 der PC-Sitzung).

LÜCKE: `versand_stillstand.py` sieht nur Sendungen mit höchstens EINER Station («nie losgefahren»). Eine Sendung, die auf
halbem Weg stehen bleibt oder die Lieferfrist überschreitet, sah danach niemand mehr (`cj_tracking.mjs` meldet nur bis zum
Tag cj-shipped). Shopify kennt für CJPacket/YunExpress keine Zustell-Ereignisse (gemessen 29.11.: nur DHL-Sendungen tragen
`events`), also bleibt eine Bestellung ewig «FULFILLED» — die CJ-Sendungsverfolgung ist die einzige Quelle.

BEFUNDE (je Sendung, nur wenn NICHT zugestellt):
  STILLSTAND   letztes Tracking-Ereignis älter als STILL_TAGE (6) Kalendertage
  FRIST        seit der Bestellung mehr als FRIST_WT (21) Werktage — das ist das späteste Datum, das die Kasse nennt (10–20 WT + Bearbeitung)
  OHNE_DATEN   CJ liefert keine Stationen mit Zeit (kein Befund, nur gezählt: «unklar», nie «alles gut»)

AUSGABE: eine Ampel-Zeile «PAKET: …» nur bei Befund (aus dem Stand, schnell); Entwürfe je Befund in dropship/paket-waechter/<Bestellung>/
  cj_dispute.txt (Englisch, für das CJ-Portal) und kunde_entwurf.txt (Deutsch). Keine Kundendaten in den Dateien (Repo ist öffentlich).
  NIE automatisch: senden, erstatten, bezahlen, einen Dispute eröffnen — das entscheidet der Betreiber (Dispute: nur er im CJ-Portal).
  Einmalige Handy-Meldung (ntfy, betreiber_push.py) je Sendung und Befundart.

MODI:
  python3 automation/paket_waechter.py            # Ampel-Zeile aus dem Stand (schnell, kein CJ-Aufruf)
  python3 automation/paket_waechter.py --messen   # CJ abfragen (CJ-Takt!), Stand + Entwürfe schreiben; höchstens MAX_ABFRAGEN je Lauf,
                                                   # jede Sendung frühestens nach PRUEF_H Stunden wieder, Zugestelltes nie wieder
  python3 automation/paket_waechter.py --selbsttest
"""
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "automation"))
STAND = os.path.join(REPO, "dropship", "_paket_stand.json")
ENTWURF_DIR = os.path.join(REPO, "dropship", "paket-waechter")
SHOP = "au3j0y-hq.myshopify.com"
STILL_TAGE = int(os.environ.get("PAKET_STILL_TAGE", "6"))
FRIST_WT = int(os.environ.get("PAKET_FRIST_WT", "21"))
MAX_ABFRAGEN = int(os.environ.get("PAKET_MAX", "12"))
PRUEF_H = int(os.environ.get("PAKET_PRUEF_H", "12"))
ZEIT_SCHLUESSEL = ("acceptTime", "time", "date", "dateTime", "datetime", "createTime", "occurTime", "trackTime", "operateTime", "updateTime",
                   "scanTime", "eventTime", "timestamp", "pickupTime")
RE_ZEIT = re.compile(r"(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})")


def jetzt():
    return dt.datetime.now(dt.timezone.utc)


def werktage(von, bis):
    """Mo–Fr zwischen zwei Daten (von exklusiv, bis inklusiv); Feiertage zählen als Werktag (vorsichtig = früher Befund)."""
    n, d = 0, von
    while d < bis:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n += 1
    return n


def zeit_aus(wert):
    """Beliebiger Wert → datetime (UTC) oder None: ISO-Text, «YYYY-MM-DD HH:MM», Epoche in s/ms."""
    if isinstance(wert, (int, float)) and wert > 1e9:
        return dt.datetime.fromtimestamp(wert / 1000 if wert > 1e11 else wert, dt.timezone.utc)
    if isinstance(wert, str):
        m = RE_ZEIT.search(wert)
        if m:
            return dt.datetime(*map(int, m.groups()), tzinfo=dt.timezone.utc)
        if wert.isdigit() and len(wert) in (10, 13):
            return zeit_aus(int(wert))
    return None


def route_zeit(r):
    z = _route_zeit(r)
    return min(z, jetzt()) if z else z      # acceptTime ist Ortszeit (30.11.: ein Ereignis stand 4 h in der Zukunft)


def _route_zeit(r):
    for k in ZEIT_SCHLUESSEL:
        z = zeit_aus(r.get(k))
        if z:
            return z
    for v in r.values():                # Feldname unbekannt → irgendein Wert, der wie eine Zeit aussieht
        z = zeit_aus(v)
        if z:
            return z
    return None


def auswerten(info):
    """CJ-trackInfo-Daten → (status, anzahl_stationen, letzte_zeit|None, letzter_text)."""
    routen = [r for r in (info.get("routes") or []) if isinstance(r, dict)]
    zeiten = [(route_zeit(r), (r.get("remark") or r.get("desc") or r.get("status") or "")[:80]) for r in routen]   # CJ: acceptTime/acceptAddress/remark (gemessen 30.11.)
    zeiten = [(z, t) for z, t in zeiten if z]
    letzte = max(zeiten, key=lambda x: x[0]) if zeiten else (None, "")
    return (info.get("trackingStatus") or "?"), len(routen), letzte[0], letzte[1]


def befunde(eintrag, heute):
    """Gibt Liste von Befundarten für eine NICHT zugestellte Sendung zurück."""
    if eintrag.get("zugestellt"):
        return []
    out = []
    if not (eintrag.get("geprueft") or eintrag.get("quelle")):
        return out                      # nie gemessen → «unklar», kein Befund (30.11.: 11 Altsendungen waren sonst Fehlalarm «FRIST»)
    best = zeit_aus(eintrag.get("bestellt"))
    if best and werktage(best.date(), heute.date()) > FRIST_WT:
        out.append("FRIST")
    letzte = zeit_aus(eintrag.get("letzte_zeit"))
    if letzte and (heute - letzte).days >= STILL_TAGE:
        out.append("STILLSTAND")
    return out


# ───────── Shopify / CJ ─────────
def shop(q):
    tok = open("/tmp/cj_shop_token.txt").read().strip()
    r = urllib.request.Request(f"https://{SHOP}/admin/api/2026-01/graphql.json", data=json.dumps({"query": q}).encode(),
                               headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=30))
    if d.get("errors"):
        raise RuntimeError(str(d["errors"])[:200])
    return d["data"]


def sendungen(heute):
    seit = (heute - dt.timedelta(days=90)).strftime("%Y-%m-%d")
    q = ('{orders(first:50,query:"fulfillment_status:shipped AND created_at:>' + seit + '",sortKey:CREATED_AT,reverse:true){nodes{name createdAt '
         'fulfillments{createdAt deliveredAt trackingInfo{number company} events(first:5){nodes{status happenedAt}}}}}}')
    out = []
    for o in shop(q)["orders"]["nodes"]:
        for f in o["fulfillments"] or []:
            for t in f["trackingInfo"] or []:
                if t.get("number"):
                    ev = (f.get("events") or {}).get("nodes") or []
                    out.append({"nr": t["number"], "bestellung": o["name"], "bestellt": o["createdAt"], "versandt": f["createdAt"],
                                "firma": t.get("company") or "", "zugestellt": bool(f.get("deliveredAt")),
                                "shopify_ereignis": max((e["happenedAt"] for e in ev), default=None)})
    return out


def messen():
    heute = jetzt()
    stand = lade()
    try:
        lst = sendungen(heute)
    except Exception as e:  # noqa: BLE001
        print(f"PAKET: unklar (Shopify: {str(e)[:80]})")
        return 0
    from versand_stillstand import cj, cj_token
    tok = None
    n_abfr = 0
    lst.sort(key=lambda s: (bool(stand.get(s["nr"], {}).get("geprueft")), stand.get(s["nr"], {}).get("geprueft") or ""))
    for s in lst:
        e = stand.setdefault(s["nr"], {})
        e.update({k: s[k] for k in ("bestellung", "bestellt", "versandt", "firma")})
        if s["zugestellt"]:
            e["zugestellt"] = True
        if e.get("zugestellt"):
            continue
        if s["shopify_ereignis"]:                       # DHL u. a.: Shopify trägt Ereignisse selbst, kein CJ-Aufruf nötig
            e["letzte_zeit"] = s["shopify_ereignis"]
            e["quelle"] = "shopify"
            continue
        gepr = zeit_aus(e.get("geprueft"))
        if gepr and (heute - gepr).total_seconds() < PRUEF_H * 3600:
            continue
        if n_abfr >= MAX_ABFRAGEN:
            continue
        tok = tok or cj_token()
        n_abfr += 1
        j, err = cj("https://developers.cjdropshipping.com/api2.0/v1/logistic/getTrackInfo?trackNumber=" + s["nr"], tok)
        e["geprueft"] = heute.strftime("%Y-%m-%dT%H:%MZ")
        if j is None:
            e["fehler"] = err
            continue
        d = j.get("data")
        d = (d[0] if isinstance(d, list) and d else d) or {}
        if not e.get("roh_gesichert") and d:          # erste Antwort als Beleg für die Feldnamen (ohne Personendaten)
            os.makedirs(ENTWURF_DIR, exist_ok=True)
            with open(os.path.join(ENTWURF_DIR, "_roh_beispiel.json"), "w", encoding="utf-8") as f:
                json.dump({k: d.get(k) for k in ("trackingStatus", "logisticName", "routes")}, f, ensure_ascii=False, indent=1)
            e["roh_gesichert"] = True
        status, n, letzte, text = auswerten(d)
        e.update({"status": status, "stationen": n, "letzter_text": text, "quelle": "cj", "fehler": ""})
        e["letzte_zeit"] = letzte.strftime("%Y-%m-%dT%H:%MZ") if letzte else None
        if status.lower().startswith("deliver"):
            e["zugestellt"] = True
    speichere(stand)
    for nr, e in stand.items():
        for art in befunde(e, heute):
            entwurf(nr, e, art, heute)
            melden(nr, e, art)
    unklar = sum(1 for e in stand.values() if not e.get("zugestellt") and not e.get("letzte_zeit"))
    print(f"PAKET-MESSUNG: {n_abfr} CJ-Abfragen · {sum(1 for e in stand.values() if e.get('zugestellt'))} zugestellt · {unklar} ohne Zeitdaten")
    return 0


# ───────── Stand, Entwürfe, Meldung ─────────
def lade():
    try:
        return json.load(open(STAND, encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return {}


def speichere(stand):
    with open(STAND, "w", encoding="utf-8") as f:
        json.dump(stand, f, ensure_ascii=False, indent=1, sort_keys=True)


def lx(bestellung):
    return "LX" + bestellung.lstrip("#")


def entwurf(nr, e, art, heute):
    best = zeit_aus(e.get("bestellt"))
    ordner = os.path.join(ENTWURF_DIR, e["bestellung"].lstrip("#"))
    os.makedirs(ordner, exist_ok=True)
    letzte = zeit_aus(e.get("letzte_zeit"))
    seit = f"{letzte:%d.%m.%Y}" if letzte else "unbekannt"
    grund_en = (f"no new tracking event since {letzte:%Y-%m-%d} (last event: {e.get('letzter_text') or 'n/a'})" if letzte
                else "no tracking events available")
    with open(os.path.join(ordner, "cj_dispute.txt"), "w", encoding="utf-8") as f:
        f.write(f"ENTWURF — nur der Betreiber eröffnet den Dispute im CJ-Portal (nicht gesendet)\nBefund: {art}\n\n"
                f"Subject: Parcel not progressing — order {lx(e['bestellung'])} / tracking {nr}\n\n"
                f"Hello CJ support,\n\norder {lx(e['bestellung'])} (tracking {nr}, carrier {e.get('firma') or 'n/a'}) was placed on "
                f"{best:%Y-%m-%d} and shipped on {zeit_aus(e.get('versandt')):%Y-%m-%d}. The tracking shows {grund_en}. "
                f"The customer was promised delivery within 10–20 business days.\n\n"
                f"Please (1) ask the carrier for the current location and ETA and send us the inquiry reference, and (2) if the parcel is "
                f"lost or cannot be located within 5 business days, reship it or refund the order amount to our CJ wallet.\n\nThank you.\n")
    with open(os.path.join(ordner, "kunde_entwurf.txt"), "w", encoding="utf-8") as f:
        f.write("ENTWURF — vor dem Senden den frischen Thread lesen (Hausregel); keine Erstattung zusagen ohne Betreiber-Entscheid\n\n"
                f"Betreff: Dein Paket (Bestellung {e['bestellung']}) — kurzer Zwischenstand\n\nHallo,\n\n"
                f"dein Paket ist unterwegs. Die Sendungsverfolgung zeigt allerdings seit dem {seit} keine neue Station. Das kommt bei "
                f"internationalen Lieferungen vor, zum Beispiel bei der Zollabfertigung oder der Übergabe an die Schweizer Post.\n\n"
                f"Wir haben bei unserem Versandpartner nachgefragt und melden uns bei dir, sobald wir Genaueres wissen. "
                f"Wenn du in der Zwischenzeit Fragen hast, antworte einfach auf diese E-Mail.\n\nFreundliche Grüsse\nLuxeStyle CH\n")


def melden(nr, e, art):
    try:
        from betreiber_push import senden
        senden(f"paket-{nr}-{art}", f"Paket {e['bestellung']}: {art}",
               f"{e['bestellung']} ({nr}): {art.lower()}. Entwürfe: dropship/paket-waechter/{e['bestellung'].lstrip('#')}/ — Dispute nur du im CJ-Portal.")
    except Exception:  # noqa: BLE001 — Meldung ist Beiwerk, der Befund steht in der Ampel
        pass


def ampel():
    heute = jetzt()
    stand = lade()
    if not stand:
        print("PAKET: noch keine Messung (python3 automation/paket_waechter.py --messen)")
        return 0
    zeilen = []
    for nr, e in sorted(stand.items(), key=lambda x: x[1].get("bestellung", "")):
        for art in befunde(e, heute):
            zeilen.append(f"{e['bestellung']} {art}" + (f" (letzte Station {zeit_aus(e['letzte_zeit']):%d.%m.}, {e.get('letzter_text', '')[:30]})" if e.get("letzte_zeit") else ""))
    alt = [e for e in stand.values() if (zeit_aus(e.get("geprueft")) or heute - dt.timedelta(days=99)) < heute - dt.timedelta(days=3)
           and not e.get("zugestellt") and e.get("quelle") != "shopify"]
    if zeilen:
        print("⚠️ PAKET: " + " · ".join(zeilen) + " — Entwürfe dropship/paket-waechter/<Nr>/ (Dispute nur Betreiber)")
    if alt:
        print(f"PAKET: {len(alt)} Sendung(en) seit > 3 T nicht abgefragt (CJ-Takt/Punkte?) — --messen")
    return 0


def selbsttest():
    f = []

    def gl(n, ist, soll):
        if ist != soll:
            f.append(f"{n}: {ist!r} ≠ {soll!r}")
    gl("Werktage Mo→Mo", werktage(dt.date(2026, 11, 23), dt.date(2026, 11, 30)), 5)
    gl("Werktage Fr→Mo", werktage(dt.date(2026, 11, 27), dt.date(2026, 11, 30)), 1)
    gl("Zeit ISO", zeit_aus("2026-11-20 14:05:33"), dt.datetime(2026, 11, 20, 14, 5, tzinfo=dt.timezone.utc))
    gl("Zeit ms", zeit_aus(1764000000000).year, 2025)
    gl("Zeit Müll", zeit_aus("hallo"), None)
    gl("route_zeit Schlüssel", route_zeit({"remark": "x", "time": "2026-11-20 10:00:00"}).day, 20)
    gl("route_zeit unbekannter Schlüssel", route_zeit({"foo": "2026-11-21T08:00:00Z"}).day, 21)
    h = dt.datetime(2026, 11, 30, 12, tzinfo=dt.timezone.utc)
    gl("zugestellt → nichts", befunde({"zugestellt": True, "letzte_zeit": "2026-10-01T00:00Z", "bestellt": "2026-09-01T00:00:00Z"}, h), [])
    gl("Stillstand 8 T", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-22T00:00Z", "bestellt": "2026-11-20T00:00:00Z"}, h), ["STILLSTAND"])
    gl("frisch → nichts", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-28T00:00Z", "bestellt": "2026-11-20T00:00:00Z"}, h), [])
    gl("Frist > 21 WT", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-29T00:00Z", "bestellt": "2026-10-20T00:00:00Z"}, h), ["FRIST"])
    gl("beides", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-10T00:00Z", "bestellt": "2026-10-20T00:00:00Z"}, h), ["FRIST", "STILLSTAND"])
    gl("ungeprüfte Altsendung → kein Befund", befunde({"bestellt": "2026-09-01T00:00:00Z", "versandt": "2026-09-05T00:00:00Z"}, h), [])
    gl("Zukunft gekappt", route_zeit({"acceptTime": "2099-01-01 00:00:00"}) <= jetzt(), True)
    gl("ohne Daten → kein Befund", befunde({"bestellt": "2026-11-20T00:00:00Z"}, h), [])
    st, n, z, t = auswerten({"trackingStatus": "In transit", "routes": [{"remark": "Departed", "time": "2026-11-20 10:00:00"},
                                                                       {"remark": "Arrived", "time": "2026-11-22 09:00:00"}]})
    gl("auswerten", (st, n, z.day, t), ("In transit", 2, 22, "Arrived"))
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f))
        return 1
    print("SELBSTTEST OK (16 Prüfungen)")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(selbsttest() if "--selbsttest" in a else messen() if "--messen" in a else ampel())
