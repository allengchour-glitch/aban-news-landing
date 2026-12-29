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
  · «[zugestellt]» in der Bestellnotiz = zugestellt.
SEIT 29.12.2026 (#1033 stand acht Wochen als «FRIST», war aber am 09.11. zugestellt): Nummern der LETTISCHEN POST («LY…LV», Printful) werden
  direkt bei track.pasts.lv gelesen (HTML, gratis, keine Anmeldung). Shopify und Printful melden für sie wirklich keine Ereignisse, die Post schon.
  Die Post vergibt Nummern mehrfach (Probe LY000000000LV: Stationen von 2020) → es zählen nur Stationen ab unserem Versand.
  · NEUE NUMMER: Kommt ein Paket ins Abgangslager zurück, verschickt CJ es still mit einer anderen Nummer (#1067: 23.12.). Der Shop zeigte weiter
    die tote Nummer. `--messen` vergleicht mit dem CJ-Bestellstand, fragt CJ bei Abweichung frisch und trägt die neue Nummer im Shop ein
    (ohne Kundenmail; die Bestellstatus-Seite stimmt sofort). Höchstens MAX_NEU je Lauf.
  · Eine LEERE Antwort löscht keinen bekannten Stand (#1067: «Returned» verschwand am 24.12. und mit ihm der Alarm).
  · Printful auch ohne Tag: Versanddienst «Printful» an der Sendung (#1070).
  · Entwürfe liegen nur noch zu offenen Befunden in dropship/paket-waechter/; erledigte räumt die Messung weg.
  · Erstattete/stornierte Bestellungen werden nicht mehr verfolgt (#1017 stand seit 16.09. als FRIST/STILLSTAND in jeder Ampel, obwohl voll erstattet).

MODI:
  python3 automation/paket_waechter.py            # Ampel-Zeile aus dem Stand (schnell, kein CJ-Aufruf)
  python3 automation/paket_waechter.py --messen   # CJ abfragen (CJ-Takt!), Stand + Entwürfe schreiben; höchstens MAX_ABFRAGEN je Lauf,
                                                   # jede Sendung frühestens nach PRUEF_H Stunden wieder, Zugestelltes nie wieder
  python3 automation/paket_waechter.py --selbsttest
"""
import datetime as dt
import html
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
MAX_NEU = int(os.environ.get("PAKET_MAX_NEU", "3"))
BESTELLSTAND = os.path.join(REPO, "dropship", "_cj_order_watch_state.json")
CJ_API = "https://developers.cjdropshipping.com/api2.0/v1/"
ENTWURF_DATEIEN = ("cj_dispute.txt", "printful_anfrage.txt", "kunde_entwurf.txt")
ZEIT_SCHLUESSEL = ("acceptTime", "time", "date", "dateTime", "datetime", "createTime", "occurTime", "trackTime", "operateTime", "updateTime",
                   "scanTime", "eventTime", "timestamp", "pickupTime")
RE_ZEIT = re.compile(r"(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})")
LV_URL = "https://track.pasts.lv/consignment/tracking?type=pasts&id="   # ohne «language-picker-language»: der Zusatz leitet um und verliert die Nummer
LV_DA = ("item delivered", "sendung erfolgreich zugestellt")               # Sprache folgt Accept-Language; ohne Kopfzeile kommt Deutsch
RE_LV_NR = re.compile(r"^[A-Z]{2}\d{9}LV$")
RE_LV_STATION = re.compile(r'<td class="time">.*?<h4>\s*(\d{1,2}):(\d{2})\s*</h4>.*?<p>\s*(\d{2})\.(\d{2})\.(\d{4})\s*</p>'
                           r'.*?<td class="status">\s*<h4>(.*?)</h4>', re.S)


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


def cj_antwort_eintragen(e, d):
    """Trägt eine CJ-Antwort ein. Eine leere Antwort löscht nie einen bekannten Stand (24.12., #1067: «Returned» verschwand und mit ihm der Alarm)."""
    status, n, letzte, text = auswerten(d)
    if n == 0 and (e.get("stationen") or 0) > 0:
        e["fehler"] = "leere Antwort, letzter Stand bleibt"
        return
    e.update({"status": status, "stationen": n, "letzter_text": text, "quelle": "cj", "fehler": ""})
    e["letzte_zeit"] = letzte.strftime("%Y-%m-%dT%H:%MZ") if letzte else None
    if status.lower().startswith("deliver"):
        e["zugestellt"] = True


def neue_nummer(s, bestellstand):
    """CJ führt für denselben Auftrag eine andere Nummer als der Shop? → diese Nummer, sonst None. Nur ein Verdacht, CJ wird danach frisch gefragt."""
    if s.get("printful") or s.get("erstattet") or s.get("zugestellt") or s.get("mehrere"):
        return None                     # mehrere Nummern je Bestellung (Teilsendungen): nicht entscheidbar, welche ersetzt wurde
    c = bestellstand.get(lx(s["bestellung"])) or {}
    n = str(c.get("tracking") or "").strip()
    return n if n and n != s["nr"] and str(c.get("status") or "").upper() in ("SHIPPED", "DELIVERED") else None


def lv_auswerten(seite, versandt):
    """Trackingseite der lettischen Post → (zugestellt, anzahl_stationen, letzte_zeit|None, letzter_text). Nur Stationen ab unserem Versand."""
    ab = zeit_aus(versandt)
    ab = ab - dt.timedelta(days=2) if ab else None      # das Etikett kann vor der Versandmeldung an Shopify entstehen
    st = []
    for h, mi, t, mo, j, text in RE_LV_STATION.findall(seite or ""):
        try:
            z = min(dt.datetime(int(j), int(mo), int(t), int(h), int(mi), tzinfo=dt.timezone.utc), jetzt())
        except ValueError:
            continue
        if ab and z >= ab:                              # ohne Versanddatum ist nicht prüfbar, ob die Nummer schon einmal vergeben war
            st.append((z, re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text))).strip()[:80]))
    if not st:
        return False, 0, None, ""
    fertig = [x for x in st if x[1].lower().startswith(LV_DA)]
    letzte = max(fertig or st, key=lambda x: x[0])
    return bool(fertig), len(st), letzte[0], letzte[1]


def lv_seite(nr):
    r = urllib.request.Request(LV_URL + nr, headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/141.0 Safari/537.36", "Accept-Language": "en"})
    return lv_gueltig(urllib.request.urlopen(r, timeout=30).read().decode("utf-8", "replace"), nr)


def lv_gueltig(seite, nr):
    """Eine Antwort ohne die gefragte Nummer ist ein Fehler, nie «keine Station» (29.12.: die Umleitung lieferte genau so eine Seite)."""
    if nr not in seite:
        raise ValueError("Antwort ohne Sendungsnummer")
    return seite


def befunde(eintrag, heute):
    """Gibt Liste von Befundarten für eine NICHT zugestellte Sendung zurück."""
    if eintrag.get("zugestellt") or eintrag.get("erstattet") or eintrag.get("ersetzt"):
        return []                       # zugestellt, durch eine neue Nummer ersetzt, oder die Bestellung ist erstattet/storniert (01.12.2026: #1017 stand seit 16.09. als Alarm in jeder Ampel)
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
def shop(q, v=None):
    tok = open("/tmp/cj_shop_token.txt").read().strip()
    r = urllib.request.Request(f"https://{SHOP}/admin/api/2026-01/graphql.json", data=json.dumps({"query": q, "variables": v or {}}).encode(),
                               headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=30))
    if d.get("errors"):
        raise RuntimeError(str(d["errors"])[:200])
    return d["data"]


def sendungen(heute):
    seit = (heute - dt.timedelta(days=90)).strftime("%Y-%m-%d")
    q = ('query($c:String){orders(first:50,after:$c,query:"fulfillment_status:shipped AND created_at:>' + seit + '",sortKey:CREATED_AT,reverse:true)'
         '{pageInfo{hasNextPage endCursor} nodes{name createdAt note tags displayFinancialStatus cancelledAt '
         'fulfillments{id createdAt deliveredAt service{serviceName} trackingInfo{number company} events(first:5){nodes{status happenedAt}}}}}}')
    bestellungen, c = [], None
    for _ in range(20):                                 # 29.12.: 45 von höchstens 50 Bestellungen, die älteste wäre bald still herausgefallen
        r = shop(q, {"c": c})["orders"]
        bestellungen += r["nodes"]
        if not r["pageInfo"]["hasNextPage"]:
            break
        c = r["pageInfo"]["endCursor"]
    out = []
    for o in bestellungen:
        erstattet = bool(o.get("cancelledAt")) or o.get("displayFinancialStatus") in ("REFUNDED", "VOIDED")   # kein Paket mehr zu verfolgen (#1017)
        printful = any(str(t).lower().startswith("printful") for t in (o.get("tags") or []))
        bis = bearbeitet_bis(o.get("note"), heute)
        note_zugestellt = "[zugestellt]" in (o.get("note") or "").lower()
        nummern = {t["number"] for f in o["fulfillments"] or [] for t in f["trackingInfo"] or [] if t.get("number")}
        for f in o["fulfillments"] or []:
            dienst = ((f.get("service") or {}).get("serviceName") or "").lower()
            for t in f["trackingInfo"] or []:
                if t.get("number"):
                    ev = (f.get("events") or {}).get("nodes") or []
                    out.append({"nr": t["number"], "bestellung": o["name"], "bestellt": o["createdAt"], "versandt": f["createdAt"],
                                "firma": t.get("company") or "", "zugestellt": bool(f.get("deliveredAt")) or note_zugestellt,
                                "printful": printful or dienst == "printful", "bearbeitet_bis": bis, "erstattet": erstattet,
                                "sendung": f["id"], "mehrere": len(nummern) > 1,
                                "shopify_ereignis": max((e["happenedAt"] for e in ev), default=None)})
    return out


def cj_nummer(auftrag, tok, cj):
    """Aktuelle Sendungsnummer und Versandart des CJ-Auftrags, frisch gefragt: der Bestellstand kann älter sein als der Shop."""
    j, _ = cj(CJ_API + "shopping/order/list?pageNum=1&pageSize=100", tok)
    for o in ((j or {}).get("data") or {}).get("list") or []:
        if o.get("orderNum") == auftrag:
            d, _ = cj(CJ_API + "shopping/order/getOrderDetail?orderId=" + str(o.get("orderId")), tok)
            d = (d or {}).get("data") or {}
            return str(d.get("trackNumber") or "").strip(), d.get("logisticName") or ""
    return "", ""


def nummern_uebernehmen(lst, stand):
    """Neue CJ-Nummern (Zweitversand nach Rücklauf) in den Shop schreiben, zurücklesen und die alte Nummer im Stand als ersetzt führen."""
    try:
        bestellstand = json.load(open(BESTELLSTAND, encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return
    offen = [s for s in lst if neue_nummer(s, bestellstand)][:MAX_NEU]
    if not offen:
        return
    from versand_stillstand import cj, cj_token
    from cj_fulfill_engine import carrier_name
    tok = cj_token()
    for s in offen:
        neu, art = cj_nummer(lx(s["bestellung"]), tok, cj)
        if not neu or neu == s["nr"]:
            continue                                    # CJ bestätigt den Verdacht nicht
        m = ("mutation($id:ID!,$t:FulfillmentTrackingInput!){fulfillmentTrackingInfoUpdate(fulfillmentId:$id,trackingInfoInput:$t,notifyCustomer:false)"
             "{fulfillment{trackingInfo{number}} userErrors{field message}}}")
        firma = carrier_name("", art)
        try:
            r = shop(m, {"id": s["sendung"], "t": {"number": neu, "company": firma, "url": f"https://t.17track.net/en#nums={neu}"}})["fulfillmentTrackingInfoUpdate"]
        except Exception as x:  # noqa: BLE001
            print(f"PAKET-NUMMER: {s['bestellung']} nicht geschrieben ({type(x).__name__})")
            continue
        da = [t.get("number") for t in ((r.get("fulfillment") or {}).get("trackingInfo") or [])]
        if r.get("userErrors") or da != [neu]:
            print(f"PAKET-NUMMER: {s['bestellung']} nicht geschrieben ({str(r.get('userErrors'))[:120]})")
            continue
        stand.setdefault(s["nr"], {}).update({"bestellung": s["bestellung"], "ersetzt": neu})
        print(f"PAKET-NUMMER: {s['bestellung']} neue Sendungsnummer übernommen (CJ hat nach einem Rücklauf nochmals verschickt)")
        s["nr"], s["firma"] = neu, firma


def entwuerfe_raeumen(stand, heute):
    """Entwürfe gibt es nur zu offenen Befunden: ein alter Entwurf zu einem zugestellten Paket würde sonst irgendwann gesendet."""
    offen = {e.get("bestellung", "").lstrip("#") for e in stand.values() if befunde(e, heute)}
    if not stand or not os.path.isdir(ENTWURF_DIR):
        return
    for name in os.listdir(ENTWURF_DIR):
        ordner = os.path.join(ENTWURF_DIR, name)
        if not name.isdigit() or name in offen or not os.path.isdir(ordner):
            continue
        for datei in ENTWURF_DATEIEN:
            if os.path.exists(os.path.join(ordner, datei)):
                os.remove(os.path.join(ordner, datei))
        if not os.listdir(ordner):
            os.rmdir(ordner)


def messen():
    heute = jetzt()
    stand = lade()
    try:
        lst = sendungen(heute)
    except Exception as e:  # noqa: BLE001
        print(f"PAKET: unklar (Shopify: {str(e)[:80]})")
        return 0
    from versand_stillstand import cj, cj_token
    nummern_uebernehmen(lst, stand)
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
            alt = zeit_aus(e.get("geprueft")) if e.get("lv_gelesen") else None
            if RE_LV_NR.match(s["nr"]) and not (alt and (heute - alt).total_seconds() < PRUEF_H * 3600):
                try:
                    fertig, n, letzte, text = lv_auswerten(lv_seite(s["nr"]), s["versandt"])
                    e.update({"stationen": n, "letzter_text": text, "fehler": "", "lv_gelesen": True,
                              "geprueft": heute.strftime("%Y-%m-%dT%H:%MZ")})
                    if letzte:
                        e["letzte_zeit"] = letzte.strftime("%Y-%m-%dT%H:%MZ")
                    if fertig:
                        e["zugestellt"] = True
                except Exception as x:  # noqa: BLE001 — die Post antwortet nicht: alter Stand bleibt, der nächste Lauf versucht es wieder
                    e["fehler"] = f"lettische Post: {type(x).__name__}"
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
        cj_antwort_eintragen(e, d)
    speichere(stand)
    for nr, e in stand.items():
        for art in befunde(e, heute):
            entwurf(nr, e, art, heute)
            if not quittiert(e, heute):                  # bearbeitet (Notiz «Bis ca. TT.MM.»): keine Handy-Meldung bis zur Frist
                melden(nr, e, art)
    entwuerfe_raeumen(stand, heute)
    unklar = sum(1 for e in stand.values() if not (e.get("zugestellt") or e.get("ersetzt")) and not e.get("letzte_zeit"))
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
    alt = [e for e in stand.values() if (zeit_aus(e.get("geprueft")) or zeit_aus(e.get("versandt")) or heute - dt.timedelta(days=99)) < heute - dt.timedelta(days=3)
           and not (e.get("zugestellt") or e.get("erstattet") or e.get("ersetzt")) and e.get("quelle") not in ("shopify", "printful")]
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
    # 29.12.2026: leere Antwort, Zweitversand mit neuer Nummer (#1067)
    e = {"status": "Unsuccessful Delivery", "stationen": 5, "letzter_text": "Returned", "letzte_zeit": "2026-12-23T01:34Z"}
    cj_antwort_eintragen(e, {})
    gl("leere Antwort löscht den Rücklauf nicht", (e["status"], e["letzter_text"], e["stationen"], bool(e["fehler"])), ("Unsuccessful Delivery", "Returned", 5, True))
    e = {}
    cj_antwort_eintragen(e, {})
    gl("leere Antwort ohne Vorgeschichte wird eingetragen", (e["status"], e["stationen"], e["quelle"]), ("?", 0, "cj"))
    e = {"stationen": 5, "status": "En Route"}
    cj_antwort_eintragen(e, {"trackingStatus": "Delivered", "routes": [{"remark": "Delivered", "time": "2026-11-22 09:00:00"}]})
    gl("neue Antwort gewinnt", (e.get("zugestellt"), e["stationen"], e["fehler"]), (True, 1, ""))
    bst = {"LX1067": {"status": "SHIPPED", "tracking": "ZH1"}, "LX1073": {"status": "UNSHIPPED", "tracking": "EQ9"}, "LX1074": {"status": "SHIPPED", "tracking": ""}}
    b = {"bestellung": "#1067", "nr": "YT1"}
    gl("Zweitversand erkannt", neue_nummer(b, bst), "ZH1")
    gl("gleiche Nummer → nichts", neue_nummer({**b, "nr": "ZH1"}, bst), None)
    gl("noch nicht verschickt → nichts", neue_nummer({"bestellung": "#1073", "nr": "YT1"}, bst), None)
    gl("CJ ohne Nummer → nichts", neue_nummer({"bestellung": "#1074", "nr": "YT1"}, bst), None)
    gl("Auftrag unbekannt → nichts", neue_nummer({"bestellung": "#9", "nr": "YT1"}, bst), None)
    for k in ("printful", "erstattet", "zugestellt", "mehrere"):
        gl(f"{k} → Nummer bleibt", neue_nummer({**b, k: True}, bst), None)
    gl("ersetzte Nummer → kein Befund", befunde({"ersetzt": "ZH1", "status": "Unsuccessful Delivery", "geprueft": "2026-12-16T00:00Z", "letzte_zeit": "2026-10-01T00:00Z", "bestellt": "2026-09-01T00:00:00Z"}, h), [])
    ruf = []
    def cj_attrappe(url, tok):
        ruf.append(url)
        return ({"data": {"list": [{"orderNum": "LX1", "orderId": "A"}, {"orderNum": "LX1067", "orderId": "B"}]}} if "order/list" in url
                else {"data": {"trackNumber": " ZH1 ", "logisticName": "CJPacket Sensitive Z"}}), None
    gl("CJ frisch gefragt", (cj_nummer("LX1067", "t", cj_attrappe), ruf[-1].endswith("orderId=B")), (("ZH1", "CJPacket Sensitive Z"), True))
    gl("CJ kennt den Auftrag nicht", cj_nummer("LX2", "t", cj_attrappe), ("", ""))
    # 29.12.2026: lettische Post (Aufbau der echten Seite, gemessen an #1033)
    def reihe(uhr, tag, text):
        return (f'<tr><td class="time">\n <h4>{uhr}</h4>\n\n<p>{tag}</p>\n</td>\n<td class="place"><p>SWITZERLAND</p>\n</td>\n'
                f'<td class="status">\n<h4>{text}</h4>\n</td></tr>')
    da = reihe("10:24", "09.11.2026", "Item delivered") + reihe("06:15", "09.11.2026", "Item received at delivery location") + reihe("23:39", "03.11.2026", "Item sent abroad")
    ok, n, z, t = lv_auswerten(da, "2026-11-03T13:47:38Z")
    gl("LV zugestellt (#1033)", (ok, n, z.strftime("%d.%m. %H:%M"), t), (True, 3, "09.11. 10:24", "Item delivered"))
    ok, n, z, t = lv_auswerten(reihe("06:15", "09.11.2026", "Item received at delivery location") + reihe("23:39", "03.11.2026", "Item sent abroad"), "2026-11-03T13:47:38Z")
    gl("LV unterwegs", (ok, n, z.day, t), (False, 2, 9, "Item received at delivery location"))
    gl("LV alte Vergabe derselben Nummer zählt nicht", lv_auswerten(reihe("12:28", "02.07.2020", "Item delivered"), "2026-11-03T13:47:38Z"), (False, 0, None, ""))
    ok, n, z, t = lv_auswerten(reihe("12:28", "02.07.2020", "Item delivered") + reihe("23:39", "03.11.2026", "Item sent abroad"), "2026-11-03T13:47:38Z")
    gl("LV alte Zustellung plus neue Station = unterwegs", (ok, n, t), (False, 1, "Item sent abroad"))
    gl("LV Fehlversuch ist keine Zustellung", lv_auswerten(reihe("09:00", "09.11.2026", "Unsuccessful item delivery attempt; item delivered to post office"), "2026-11-03T13:47:38Z")[0], False)
    gl("LV ohne Versanddatum → nichts behaupten", lv_auswerten(da, None), (False, 0, None, ""))
    gl("LV leere Seite", lv_auswerten("", "2026-11-03T13:47:38Z"), (False, 0, None, ""))
    gl("LV Etikett einen Tag vor der Versandmeldung zählt", lv_auswerten(reihe("15:35", "02.11.2026", "Item information received"), "2026-11-03T13:47:38Z")[1], 1)
    gl("LV unmögliches Datum übergangen", lv_auswerten(reihe("10:00", "31.02.2027", "Item delivered"), "2026-11-03T13:47:38Z"), (False, 0, None, ""))
    gl("LV deutsche Seite zählt auch", lv_auswerten(reihe("10:24", "09.11.2026", "Sendung erfolgreich zugestellt"), "2026-11-03T13:47:38Z")[0], True)
    try:
        lv_gueltig("<html>Suche</html>", "LY076164335LV")
        gl("LV Antwort ohne Nummer ist ein Fehler", "kein Fehler", "Fehler")
    except ValueError:
        gl("LV Antwort ohne Nummer ist ein Fehler", "Fehler", "Fehler")
    gl("LV Antwort mit Nummer gilt", lv_gueltig("x LY076164335LV y", "LY076164335LV"), "x LY076164335LV y")
    gl("LV Nummernform", [bool(RE_LV_NR.match(x)) for x in ("LY076164335LV", "LX076164335NL", "EQKPT8613924043YQ", "LY07616433LV")], [True, False, False, False])
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f))
        return 1
    print(f"SELBSTTEST OK ({zaehler[0]} Prüfungen)")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(selbsttest() if "--selbsttest" in a else messen() if "--messen" in a else ampel())
