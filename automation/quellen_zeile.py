#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""quellen_zeile.py — eine Zeile: woher kommen die Menschen aus der Schweiz, wer kauft, und bricht eine Quelle ein? (02.12.2026)

ANLASS: Betreiber 02.12. «push kundensuche und verkauf». Gemessen an diesem Tag: von 5'236 Sitzungen (30 T) sind nur 1'038 echte Menschen aus der
Schweiz (3'884 Roboter aus US/CN/PK/IN). ChatGPT bringt davon 55 % und 10 von 31 Bestellungen seit 01.10., Google 16 %; Social 0 Käufe.
Die wichtigste Quelle wurde bisher nur auf tote Landeseiten (chatgpt_landeseiten_wache) und Briefkasten geprüft, nie auf MENGE — ein
Einbruch (Theme-Fehler, robots, Prüfsperre) bliebe wochenlang unbemerkt, weil «VERKAUF-ZIEL» nur Bestellungen zählt.

AUSGABE (genau eine Zeile, Präfix «QUELLEN»): 28 T Menschen/Schweiz: Sitzungen, ChatGPT-, Google-Anteil, Käufe; 7 T gegen den Wochenschnitt der 3 Wochen davor;
Bestellungen der letzten 60 T nach letzter Quelle. ⚠️ wenn ChatGPT (Schnitt ≥ 40/Woche), Google (≥ 20/Woche) oder alle (≥ 100/Woche) in den
letzten 7 Tagen unter die Hälfte ihres Wochenschnitts fallen. Schreibt NICHTS im Shop; Verlauf in dropship/_quellen_verlauf.jsonl (eine Zeile je Tag,
nur Zahlen). Bei Fehler «QUELLEN: unklar (Grund)», nie «0».

  python3 automation/quellen_zeile.py              # misst, druckt START/Zeile/FERTIG, schreibt den Verlauf
  python3 automation/quellen_zeile.py --zeile      # wie oben (Aufseher)
  python3 automation/quellen_zeile.py --selbsttest
"""
import datetime as dt
import json
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

VERLAUF = os.path.join(REPO, "dropship", "_quellen_verlauf.jsonl")
TAGE = 28
BESTELL_TAGE = 60
MINDEST_WOCHE = {"ChatGPT": 40, "Google": 20, "alle": 100}   # darunter ist ein Einbruch Rauschen
EINBRUCH = 0.5                                              # letzte 7 Tage < 50 % des Wochenschnitts davor
BASIS = "WHERE human_or_bot_session = 'human' AND session_country = 'Switzerland'"
APP_IDS = {"3890849": "Shop-App"}                           # sourceName der Shop-App-Bestellungen (gemessen 02.12.)


def zahl(x):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return 0


def tage_serie(zeilen):
    """ShopifyQL-Zeilen (day, sessions, …) → {Datum: Sitzungen}."""
    return {z["day"][:10]: zahl(z.get("sessions")) for z in zeilen if z.get("day")}


def bewerten(serie, heute, name):
    """Reine Funktion. Letzte 7 volle Tage gegen den Wochenschnitt der 21 Tage davor. → (letzte7, wochenschnitt, einbruch?)"""
    def summe(von, bis):  # Tage heute-von … heute-bis (beide eingeschlossen)
        return sum(serie.get((heute - dt.timedelta(days=d)).isoformat(), 0) for d in range(bis, von + 1))
    letzte = summe(7, 1)
    davor = summe(28, 8) / 3.0
    mind = MINDEST_WOCHE.get(name, 100)
    return letzte, davor, bool(davor >= mind and letzte < EINBRUCH * davor)


def quelle_von(bestellung):
    """Letzte bekannte Quelle einer Bestellung: ChatGPT / Google / Shop-App / direkt / sonst der Name in Kleinbuchstaben."""
    sn = str(bestellung.get("sourceName") or "")
    if sn and sn != "web":
        return APP_IDS.get(sn, sn)
    j = bestellung.get("customerJourneySummary") or {}
    lv, fv = j.get("lastVisit") or {}, j.get("firstVisit") or {}
    utm = (lv.get("utmParameters") or {}).get("source") or (fv.get("utmParameters") or {}).get("source")
    q = (utm or lv.get("source") or fv.get("source") or "").strip().lower()
    if not q or q in ("direct", "direkt"):
        return "direkt"
    if "chatgpt" in q:
        return "ChatGPT"
    if q.startswith("google"):
        return "Google"
    return q


def zaehle_bestellungen(bestellungen):
    n = {}
    for b in bestellungen:
        if b.get("cancelledAt") or str(b.get("displayFinancialStatus") or "") in ("REFUNDED", "VOIDED"):
            continue
        k = quelle_von(b)
        n[k] = n.get(k, 0) + 1
    return n


def tsd(n):
    return f"{int(n):,}".replace(",", "’")


def zeile(sitz, carts, kaeufe, chat, goog, bew, alarme):
    """Reine Funktion → die Ausgabezeile."""
    gesamt = sum(sitz.values())
    c, g = sum(chat.values()), sum(goog.values())
    anteil = lambda x: f"{round(100.0 * x / gesamt)} %" if gesamt else "–"
    korb = f"{100.0 * carts / gesamt:.1f} %" if gesamt else "–"
    kopf = "⚠️ QUELLEN" if alarme else "QUELLEN"
    teile = [f"{kopf} {TAGE} T (Schweiz, Menschen): {tsd(gesamt)} Sitz. · ChatGPT {tsd(c)} ({anteil(c)}) · Google {tsd(g)} ({anteil(g)}) · Korb {korb} · Käufe {kaeufe}"]
    teile.append(" | ".join(f"{n}: 7 T {l} vs Ø {round(d)}" for n, (l, d, _) in alarme_oder_trend(sitz, chat, goog)))
    if bew:
        teile.append(f"Bestellungen {BESTELL_TAGE} T: " + " · ".join(f"{k} {v}" for k, v in sorted(bew.items(), key=lambda kv: -kv[1])))
    if alarme:
        teile.append("EINBRUCH: " + "; ".join(alarme))
    return " | ".join(teile)


def alarme_oder_trend(sitz, chat, goog, heute=None):
    heute = heute or dt.date.today()
    return [(n, bewerten(s, heute, n)) for n, s in (("alle", sitz), ("ChatGPT", chat), ("Google", goog))]


def ql(gql, q):
    t = gql("query($q:String!){shopifyqlQuery(query:$q){tableData{rows} parseErrors}}", {"q": q})["shopifyqlQuery"]
    if t.get("parseErrors"):
        raise RuntimeError("ShopifyQL " + str(t["parseErrors"])[:100])
    return (t.get("tableData") or {}).get("rows") or []


def messen(gql, heute=None):
    heute = heute or dt.date.today()
    zeit = f"TIMESERIES day SINCE -{TAGE}d UNTIL today"
    z_alle = ql(gql, f"FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_completed_checkout {BASIS} {zeit}")
    z_chat = ql(gql, f"FROM sessions SHOW sessions {BASIS} AND utm_source = 'chatgpt.com' {zeit}")
    z_goog = ql(gql, f"FROM sessions SHOW sessions {BASIS} AND referrer_name = 'google' {zeit}")
    sitz, chat, goog = tage_serie(z_alle), tage_serie(z_chat), tage_serie(z_goog)
    if sum(sitz.values()) < 50:
        raise RuntimeError(f"nur {sum(sitz.values())} Sitzungen gelesen — Abfrage unplausibel")
    carts = sum(zahl(z.get("sessions_with_cart_additions")) for z in z_alle)
    kaeufe = sum(zahl(z.get("sessions_that_completed_checkout")) for z in z_alle)
    seit = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=BESTELL_TAGE)).strftime("%Y-%m-%d")
    q = ("query($c:String){ orders(first:100, after:$c, query:\"created_at:>=%s\"){ pageInfo{hasNextPage endCursor} nodes{ sourceName cancelledAt displayFinancialStatus "
         "customerJourneySummary{ firstVisit{ source utmParameters{ source } } lastVisit{ source utmParameters{ source } } } } } }" % seit)
    alle, cur = [], None
    for _ in range(5):
        d = gql(q, {"c": cur})["orders"]
        alle += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    bew = zaehle_bestellungen(alle)
    alarme = []
    for n, s in (("alle", sitz), ("ChatGPT", chat), ("Google", goog)):
        l, dv, bruch = bewerten(s, heute, n)
        if bruch:
            alarme.append(f"{n} {l} in 7 T statt Ø {round(dv)}/Woche")
    return sitz, carts, kaeufe, chat, goog, bew, alarme


def verlauf_schreiben(heute, sitz, kaeufe, chat, goog, bew):
    try:
        schon = open(VERLAUF, encoding="utf-8").read() if os.path.exists(VERLAUF) else ""
        if f'"tag": "{heute.isoformat()}"' in schon:
            return
        with open(VERLAUF, "a", encoding="utf-8") as f:
            f.write(json.dumps({"tag": heute.isoformat(), "sitzungen_28t": sum(sitz.values()), "chatgpt_28t": sum(chat.values()), "google_28t": sum(goog.values()),
                                "kaeufe_28t": kaeufe, "bestellungen_60t": bew}, ensure_ascii=False) + "\n")
    except OSError:
        pass


def selbsttest():
    ok = n = 0

    def pruefe(name, ist, soll):
        nonlocal ok, n
        n += 1
        gut = ist == soll
        ok += gut
        print(f"  {'ok ' if gut else 'FEHLER'} {name}" + ("" if gut else f": {ist!r} (soll {soll!r})"))

    heute = dt.date(2026, 12, 2)
    def reihe(werte_je_tag):  # {Tage vor heute: Sitzungen}
        return {(heute - dt.timedelta(days=d)).isoformat(): w for d, w in werte_je_tag.items()}
    stabil = reihe({d: 20 for d in range(1, 29)})
    l, dv, b = bewerten(stabil, heute, "ChatGPT")
    pruefe("stabile Quelle: 140 in 7 T, Ø 140, kein Einbruch", (l, round(dv), b), (140, 140, False))
    bruch = reihe({**{d: 20 for d in range(8, 29)}, **{d: 3 for d in range(1, 8)}})
    pruefe("Einbruch auf 21 von Ø 140 wird erkannt", bewerten(bruch, heute, "ChatGPT")[2], True)
    klein = reihe({**{d: 2 for d in range(8, 29)}, **{d: 0 for d in range(1, 8)}})
    pruefe("kleine Quelle (Ø 14 < 40/Woche) meldet nie Alarm", bewerten(klein, heute, "ChatGPT")[2], False)
    heute_teil = dict(stabil); heute_teil[heute.isoformat()] = 1
    pruefe("der angebrochene heutige Tag zählt nicht", bewerten(heute_teil, heute, "ChatGPT")[0], 140)
    pruefe("tage_serie liest ShopifyQL-Zeilen", tage_serie([{"day": "2026-12-01", "sessions": "45"}, {"day": "2026-12-02", "sessions": "18"}]), {"2026-12-01": 45, "2026-12-02": 18})
    pruefe("Quelle ChatGPT per utm", quelle_von({"sourceName": "web", "customerJourneySummary": {"lastVisit": {"utmParameters": {"source": "chatgpt.com"}}}}), "ChatGPT")
    pruefe("Quelle Google (Gross/klein egal)", quelle_von({"sourceName": "web", "customerJourneySummary": {"lastVisit": {"source": "Google"}}}), "Google")
    pruefe("Quelle direkt ohne Besuchsdaten", quelle_von({"sourceName": "web"}), "direkt")
    pruefe("Shop-App über sourceName", quelle_von({"sourceName": "3890849"}), "Shop-App")
    pruefe("fremde Quelle bleibt sichtbar", quelle_von({"sourceName": "web", "customerJourneySummary": {"lastVisit": {"source": "pinterest"}}}), "pinterest")
    pruefe("erstattete und stornierte Bestellungen zählen nicht", zaehle_bestellungen([
        {"sourceName": "web", "displayFinancialStatus": "PAID"}, {"sourceName": "web", "displayFinancialStatus": "REFUNDED"},
        {"sourceName": "web", "displayFinancialStatus": "PAID", "cancelledAt": "2026-12-01T00:00:00Z"}]), {"direkt": 1})
    z = zeile({"a": 1038}, 40, 12, {"a": 575}, {"a": 171}, {"ChatGPT": 10, "direkt": 8}, [])
    pruefe("Zeile ohne Alarm beginnt mit «QUELLEN»", z.startswith("QUELLEN 28 T"), True)
    pruefe("Zeile nennt ChatGPT-Anteil und Bestellungen", ("ChatGPT 575 (55 %)" in z) and ("ChatGPT 10 · direkt 8" in z), True)
    z2 = zeile({"a": 1038}, 40, 12, {"a": 575}, {"a": 171}, {}, ["ChatGPT 20 in 7 T statt Ø 140/Woche"])
    pruefe("Zeile mit Alarm beginnt mit ⚠️ und nennt den Einbruch", z2.startswith("⚠️ QUELLEN") and "EINBRUCH: ChatGPT 20 in 7 T" in z2, True)
    print(f"Selbsttest {ok}/{n}")
    return ok == n


def main():
    if "--selbsttest" in sys.argv:
        return 0 if selbsttest() else 1
    print(f"START quellen_zeile {dt.datetime.now(dt.timezone.utc).strftime('%H:%M')}Z")
    try:
        from kaufwille_zeile import gql
        heute = dt.date.today()
        sitz, carts, kaeufe, chat, goog, bew, alarme = messen(gql, heute)
    except Exception as e:  # nie eine erfundene Null
        print(f"QUELLEN: unklar ({type(e).__name__}: {str(e)[:140]})")
        print("FERTIG rc=1 quellen_zeile")
        return 1
    z = zeile(sitz, carts, kaeufe, chat, goog, bew, alarme)
    print(z)
    verlauf_schreiben(heute, sitz, kaeufe, chat, goog, bew)
    print(f"FERTIG rc={1 if alarme else 0} quellen_zeile")
    return 1 if alarme else 0


if __name__ == "__main__":
    sys.exit(main())
