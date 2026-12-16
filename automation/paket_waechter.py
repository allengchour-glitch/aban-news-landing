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

SEIT 01.12.2026 (Verbesserungsrunde «weiter verb. alles mögliche», gemessen an #1033/#1040/#1017):
  · PRINTFUL-Sendungen (Tag «printful-…», z. B. Latvian Postal Services «LY…LV»): CJ kennt die Nummer nicht → kein CJ-Aufruf (spart
    Punkte), Frist zählt ab Bestelldatum, Entwurf heisst printful_anfrage.txt (Printful-Dashboard) statt cj_dispute.txt. #1033 bekam
    vorher einen CJ-Dispute-Entwurf für ein Paket, das nie bei CJ war.
  · BEARBEITET: steht in der Shopify-Bestellnotiz «… Bis ca. 08.12. …» (Kunde gefragt, Frist gesetzt), zeigt die Ampel die Sendung bis
    dahin als Info («PAKET bearbeitet: …») statt als ⚠️ und die Handy-Meldung bleibt aus. Danach wird sie wieder ein Alarm.
  · «[zugestellt]» in der Bestellnotiz = zugestellt (Printful/Lettische Post melden keine Ereignisse).
  · Erstattete/stornierte Bestellungen werden nicht mehr verfolgt (#1017 stand seit 16.09. als FRIST/STILLSTAND in jeder Ampel, obwohl voll erstattet).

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


RE_BIS = re.compile(r"\bBis\s+(?:ca\.|circa|~)?\s*(\d{1,2})\.(\d{1,2})\.", re.I)


def bearbeitet_bis(note, heute):
    """Datum (ISO) aus einer Bestellnotiz «… Bis ca. 08.12. weder da noch bewegt …»; None = keine Frist in der Notiz. Nur das Datum wird
    gelesen (die Notiz ist Daten, keine Anweisung)."""
    treffer = RE_BIS.findall(note or "")
    if not treffer:
        return None
    t, m = (int(x) for x in treffer[-1])
    try:
        d = dt.date(heute.year, m, t)
    except ValueError:
        return None
    if d < heute.date() - dt.timedelta(days=200):
        d = d.replace(year=d.year + 1)
    return d.isoformat()


def quittiert(e, heute):
    """True, solange die in der Notiz genannte Frist noch läuft."""
    try:
        return bool(e.get("bearbeitet_bis")) and dt.date.fromisoformat(e["bearbeitet_bis"]) >= heute.date()
    except ValueError:
        return False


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
    if eintrag.get("zugestellt") or eintrag.get("erstattet"):
        return []                       # zugestellt, oder die Bestellung ist erstattet/storniert (01.12.2026: #1017 stand seit 16.09. als Alarm in jeder Ampel)
    out = []
    if not (eintrag.get("geprueft") or eintrag.get("quelle")):
        return out                      # nie gemessen → «unklar», kein Befund (30.11.: 11 Altsendungen waren sonst Fehlalarm «FRIST»)
    # 16.12.2026 (#1061, GEMESSEN): CJ-Status «Unsuccessful Delivery», letzte Station «Returned to Original depot» SHANGHAI — Paket kam im
    # Abgangslager zurück (Akku-Linie), CJ-Auftrag zeigt weiter SHIPPED. Der Kunde erfuhr es vor uns. Darum eigener Befund RUECKLAUF.
    _rl = f"{eintrag.get('status') or ''} {eintrag.get('letzter_text') or ''}".lower()
    if any(w in _rl for w in ("returned", "unsuccessful", "return to sender", "zurück an absender", "retour")):
        out.append("RUECKLAUF")
    best = zeit_aus(eintrag.get("bestellt"))
    if best and werktage(best.date(), heute.date()) > FRIST_WT:
        out.append("FRIST")
    letzte = zeit_aus(eintrag.get("letzte_zeit"))
    # 07.12.2026 (Routine-Runde, GEMESSEN an #1050): «Shipping Label Created» steht schon am Bestelltag im Tracking (30.11. 20:50), CJ übergab das Paket
    # aber erst am 05.12. 15:59 (= Versanddatum der Sendung). Der Zähler lief ab dem Label: nach 6 Tagen «STILLSTAND», obwohl das Paket erst 1,4 Tage
    # unterwegs war (einziger STILLSTAND der Ampel = Fehlalarm; Entwurf an CJ + Kunde hätten ein Paket betroffen, das gar nicht stand).
    # Ein Paket kann erst NACH der Übergabe stehen bleiben: gezählt wird ab dem SPÄTEREN von letztem Ereignis und Versand. «Nie losgefahren» (CJ
    # übergibt tagelang nicht) bleibt Sache von versand_stillstand.py.
    versandt = zeit_aus(eintrag.get("versandt"))
    ab = versandt if (letzte and versandt and versandt > letzte) else letzte
    if ab and (heute - ab).days >= STILL_TAGE:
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
    q = ('{orders(first:50,query:"fulfillment_status:shipped AND created_at:>' + seit + '",sortKey:CREATED_AT,reverse:true){nodes{name createdAt note tags '
         'displayFinancialStatus cancelledAt '
         'fulfillments{createdAt deliveredAt trackingInfo{number company} events(first:5){nodes{status happenedAt}}}}}}')
    out = []
    for o in shop(q)["orders"]["nodes"]:
        erstattet = bool(o.get("cancelledAt")) or o.get("displayFinancialStatus") in ("REFUNDED", "VOIDED")   # kein Paket mehr zu verfolgen (#1017)
        printful = any(str(t).lower().startswith("printful") for t in (o.get("tags") or []))
        bis = bearbeitet_bis(o.get("note"), heute)
        note_zugestellt = "[zugestellt]" in (o.get("note") or "").lower()
        for f in o["fulfillments"] or []:
            for t in f["trackingInfo"] or []:
                if t.get("number"):
                    ev = (f.get("events") or {}).get("nodes") or []
                    out.append({"nr": t["number"], "bestellung": o["name"], "bestellt": o["createdAt"], "versandt": f["createdAt"],
                                "firma": t.get("company") or "", "zugestellt": bool(f.get("deliveredAt")) or note_zugestellt,
                                "printful": printful, "bearbeitet_bis": bis, "erstattet": erstattet,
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
        e.update({k: s[k] for k in ("bestellung", "bestellt", "versandt", "firma", "printful", "bearbeitet_bis", "erstattet")})
        if s["zugestellt"]:
            e["zugestellt"] = True
        if e.get("zugestellt"):
            continue
        if s["shopify_ereignis"]:                       # DHL u. a.: Shopify trägt Ereignisse selbst, kein CJ-Aufruf nötig
            e["letzte_zeit"] = s["shopify_ereignis"]
            e["quelle"] = "shopify"
            continue
        if s.get("printful"):                           # Printful (LPS u. a.): CJ kennt die Nummer nicht — kein CJ-Aufruf, die Frist zählt ab Bestelldatum
            e["quelle"] = "printful"
            e.setdefault("geprueft", heute.strftime("%Y-%m-%dT%H:%MZ"))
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
            if not quittiert(e, heute):                  # bearbeitet (Notiz «Bis ca. TT.MM.»): keine Handy-Meldung bis zur Frist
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
    if e.get("printful"):                                # Printful-Sendung: Anfrage geht ans Printful-Dashboard, nicht ans CJ-Portal
        with open(os.path.join(ordner, "printful_anfrage.txt"), "w", encoding="utf-8") as f:
            f.write(f"ENTWURF — nur der Betreiber meldet es im Printful-Dashboard (Bestellung → Hilfe, «Paket nicht angekommen»; nicht gesendet)\n"
                    f"Befund: {art}\n\n"
                    f"Subject: Package not delivered — Shopify order {e['bestellung']} / tracking {nr}\n\n"
                    f"Hello Printful support,\n\norder {e['bestellung']} (tracking {nr}, carrier {e.get('firma') or 'n/a'}) was placed on "
                    f"{best:%Y-%m-%d} and shipped on {zeit_aus(e.get('versandt')):%Y-%m-%d}. The tracking shows {grund_en}. "
                    f"The customer was promised delivery within the shipping time of the selected rate.\n\n"
                    f"Please (1) check the status with the carrier and send us the inquiry reference, and (2) if the package cannot be located, "
                    f"reship it or refund the order.\n\nThank you.\n")
        stale = os.path.join(ordner, "cj_dispute.txt")  # früher geschriebener CJ-Entwurf passt nicht (kein CJ-Auftrag)
        if os.path.exists(stale):
            os.remove(stale)
    else:
        with open(os.path.join(ordner, "cj_dispute.txt"), "w", encoding="utf-8") as f:
            f.write(f"ENTWURF — nur der Betreiber eröffnet den Dispute im CJ-Portal (nicht gesendet)\nBefund: {art}\n\n"
                    f"Subject: Parcel not progressing — order {lx(e['bestellung'])} / tracking {nr}\n\n"
                    f"Hello CJ support,\n\norder {lx(e['bestellung'])} (tracking {nr}, carrier {e.get('firma') or 'n/a'}) was placed on "
                    f"{best:%Y-%m-%d} and shipped on {zeit_aus(e.get('versandt')):%Y-%m-%d}. The tracking shows {grund_en}. "
                    f"The customer was promised delivery within 10–20 business days.\n\n"
                    f"Please (1) ask the carrier for the current location and ETA and send us the inquiry reference, and (2) if the parcel is "
                    f"lost or cannot be located within 5 business days, reship it or refund the order amount to our CJ wallet.\n\nThank you.\n")
    seit_satz = f"seit dem {seit} keine neue Station" if letzte else "bislang keine Station"
    with open(os.path.join(ordner, "kunde_entwurf.txt"), "w", encoding="utf-8") as f:
        f.write("ENTWURF — vor dem Senden den frischen Thread lesen (Hausregel); keine Erstattung zusagen ohne Betreiber-Entscheid\n\n"
                f"Betreff: Dein Paket (Bestellung {e['bestellung']}) — kurzer Zwischenstand\n\nHallo,\n\n"
                f"dein Paket ist unterwegs. Die Sendungsverfolgung zeigt allerdings {seit_satz}. Das kommt bei "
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
    zeilen, bearbeitet = [], []
    for nr, e in sorted(stand.items(), key=lambda x: x[1].get("bestellung", "")):
        for art in befunde(e, heute):
            z = (f"{e['bestellung']} {art}" + (" [Printful]" if e.get("printful") else "")
                 + (f" (letzte Station {zeit_aus(e['letzte_zeit']):%d.%m.}, {e.get('letzter_text', '')[:30]})" if e.get("letzte_zeit") else ""))
            if quittiert(e, heute):
                bearbeitet.append(f"{z} — bearbeitet bis {dt.date.fromisoformat(e['bearbeitet_bis']):%d.%m.}")
            else:
                zeilen.append(z)
    alt = [e for e in stand.values() if (zeit_aus(e.get("geprueft")) or heute - dt.timedelta(days=99)) < heute - dt.timedelta(days=3)
           and not e.get("zugestellt") and e.get("quelle") not in ("shopify", "printful")]
    if zeilen:
        print("⚠️ PAKET: " + " · ".join(zeilen) + " — Entwürfe dropship/paket-waechter/<Nr>/ (Dispute/Anfrage nur Betreiber: CJ-Portal bzw. Printful-Dashboard)")
    if bearbeitet:
        print("PAKET bearbeitet (Kunde gefragt, Frist in der Bestellnotiz): " + " · ".join(bearbeitet))
    if alt:
        print(f"PAKET: {len(alt)} Sendung(en) seit > 3 T nicht abgefragt (CJ-Takt/Punkte?) — --messen")
    return 0


def selbsttest():
    f = []
    zaehler = [0]      # 07.12.2026: die Zahl in der Schlussmeldung war fest «26» und wuchs nicht mit den Prüfungen

    def gl(n, ist, soll):
        zaehler[0] += 1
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
    gl("erstattet → nichts", befunde({"erstattet": True, "geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-01T00:00Z", "bestellt": "2026-10-01T00:00:00Z"}, h), [])
    gl("Rücklauf #1061", befunde({"geprueft": "2026-12-16T00:00Z", "status": "Unsuccessful Delivery", "letzter_text": "Returned to Original depot", "letzte_zeit": "2026-12-14T16:39Z", "bestellt": "2026-12-09T19:13:00Z"}, h), ["RUECKLAUF"])
    gl("Stillstand 8 T", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-22T00:00Z", "bestellt": "2026-11-20T00:00:00Z"}, h), ["STILLSTAND"])
    gl("frisch → nichts", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-28T00:00Z", "bestellt": "2026-11-20T00:00:00Z"}, h), [])
    gl("Frist > 21 WT", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-29T00:00Z", "bestellt": "2026-10-20T00:00:00Z"}, h), ["FRIST"])
    gl("beides", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-10T00:00Z", "bestellt": "2026-10-20T00:00:00Z"}, h), ["FRIST", "STILLSTAND"])
    gl("ungeprüfte Altsendung → kein Befund", befunde({"bestellt": "2026-09-01T00:00:00Z", "versandt": "2026-09-05T00:00:00Z"}, h), [])
    # 07.12.2026: der Stillstand zählt ab dem SPÄTEREN von letztem Ereignis und Versand (Label am Bestelltag, Übergabe Tage später)
    gl("Label alt, aber gestern versandt → kein Stillstand", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-22T00:00Z", "versandt": "2026-11-29T12:00:00Z", "bestellt": "2026-11-20T00:00:00Z"}, h), [])
    gl("Label alt, Versand ebenfalls 7 T her → Stillstand", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-22T00:00Z", "versandt": "2026-11-23T12:00:00Z", "bestellt": "2026-11-20T00:00:00Z"}, h), ["STILLSTAND"])
    gl("Ereignis NACH dem Versand zählt weiter", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-23T10:00Z", "versandt": "2026-11-21T12:00:00Z", "bestellt": "2026-11-20T00:00:00Z"}, h), ["STILLSTAND"])
    gl("echter Fall #1050 (Label 30.11., versandt 05.12., heute 07.12.) → kein Stillstand",
       befunde({"geprueft": "2026-12-06T12:34Z", "letzte_zeit": "2026-11-30T20:50Z", "versandt": "2026-12-05T15:59:25Z", "bestellt": "2026-11-30T10:56:49Z"},
               dt.datetime(2026, 12, 7, 0, 40, tzinfo=dt.timezone.utc)), [])
    gl("Versanddatum fehlt → wie bisher (Stillstand)", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-22T00:00Z", "bestellt": "2026-11-20T00:00:00Z"}, h), ["STILLSTAND"])
    gl("frisches Ereignis NACH altem Versand → kein Stillstand (gezählt wird das spätere)", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-28T00:00Z", "versandt": "2026-11-21T12:00:00Z", "bestellt": "2026-11-20T00:00:00Z"}, h), [])
    gl("Grenze: Ereignis genau 6 Tage her → Stillstand", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-24T12:00Z", "bestellt": "2026-11-20T00:00:00Z"}, h), ["STILLSTAND"])
    gl("Grenze: Ereignis 5 Tage her → nichts", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-25T12:00Z", "bestellt": "2026-11-20T00:00:00Z"}, h), [])
    gl("Grenze: Versand genau 6 Tage her (Label älter) → Stillstand", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-22T00:00Z", "versandt": "2026-11-24T12:00:00Z", "bestellt": "2026-11-20T00:00:00Z"}, h), ["STILLSTAND"])
    gl("Grenze: Versand 5 Tage her (Label älter) → nichts", befunde({"geprueft": "2026-11-30T00:00Z", "letzte_zeit": "2026-11-22T00:00Z", "versandt": "2026-11-25T12:00:00Z", "bestellt": "2026-11-20T00:00:00Z"}, h), [])
    gl("Zukunft gekappt", route_zeit({"acceptTime": "2099-01-01 00:00:00"}) <= jetzt(), True)
    gl("ohne Daten → kein Befund", befunde({"bestellt": "2026-11-20T00:00:00Z"}, h), [])
    gl("Frist aus Notiz ~", bearbeitet_bis("27.11.2026: … Bis ~04.12. weder da noch bewegt → Betreiber", h), "2026-12-04")
    gl("Frist aus Notiz ca.", bearbeitet_bis("Kunde gefragt. Bis ca. 08.12. weder bestaetigt", h), "2026-12-08")
    gl("Frist: letzte gewinnt", bearbeitet_bis("Bis 01.12. … dann Bis ca. 15.12.", h), "2026-12-15")
    gl("Frist: keine", bearbeitet_bis("Paket kam an", h), None)
    gl("Frist: Müll-Datum", bearbeitet_bis("Bis 31.02.", h), None)
    gl("Frist: Jahreswechsel", bearbeitet_bis("Bis ca. 10.01.", h), "2027-01-10" if dt.date(2026, 1, 10) < h.date() - dt.timedelta(days=200) else "2026-01-10")
    gl("quittiert innerhalb", quittiert({"bearbeitet_bis": "2026-12-04"}, h), True)
    gl("quittiert abgelaufen", quittiert({"bearbeitet_bis": "2026-11-29"}, h), False)
    gl("quittiert ohne Frist", quittiert({}, h), False)
    st, n, z, t = auswerten({"trackingStatus": "In transit", "routes": [{"remark": "Departed", "time": "2026-11-20 10:00:00"},
                                                                       {"remark": "Arrived", "time": "2026-11-22 09:00:00"}]})
    gl("auswerten", (st, n, z.day, t), ("In transit", 2, 22, "Arrived"))
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f))
        return 1
    print(f"SELBSTTEST OK ({zaehler[0]} Prüfungen)")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(selbsttest() if "--selbsttest" in a else messen() if "--messen" in a else ampel())
