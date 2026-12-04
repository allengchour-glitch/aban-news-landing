#!/usr/bin/env python3
"""chatgpt_kanal_messen.py — ChatGPT ist seit Oktober die GRÖSSTE Quelle echter Besucher: wie viele, wie viel Warenkorb, wie viel Kasse→Kauf (04.12.2026). Nur lesend.

ANLASS (Betreiber 04.12. «viel besser machen alles»): Die Verbesserungsrunde ging von «Google ist der einzige Kanal mit Gewinn» aus (Stand 14.09./01.10.).
GEMESSEN 04.12. (ShopifyQL `sessions`, nur Menschen, `utm_source = 'chatgpt.com'`, 30 T): 653 von 1'307 Sitzungen (50 %), 85 % mobil; Woche 05.10. 6 → 150–168
Mitte Nov.; Warenkorb 7,7 % (alle übrigen 3,4 %); 6 von 19 Bestellungen im November (Google 5, direkt/unbekannt 8). DIE LÜCKE: von 22 mobilen ChatGPT-Kassen
endeten 4 mit einem Kauf (18 %; 60 T 7 von 30 = 23 %) — bei allen übrigen mobilen Besuchern 4 von 8 (50 %). Bei gleichem Verkehr wären das etwa +7 Käufe im Monat.
URSACHE UNBEKANNT. Hypothesen: (1) die Kasse läuft im In-App-Browser der ChatGPT-App (Shopify: ChatGPT ist ein Entdeckungskanal, bezahlt wird im Online-Shop «auch im
In-App-Browser»); (2) kalte Käuferinnen, die nach der Empfehlung noch Preis und Lieferzeit vergleichen. Belegt ist nur: Apple Pay / Google Pay funktionieren bei
ChatGPT-Käufen (3 von 9 bezahlten Bestellungen). ShopifyQL kennt keine Kassen-Teilschritte (Kontakt/Versand/Zahlung) — ein Schritt-Detail gibt es hier nicht.

WAS DAS SKRIPT TUT: drei Abfragen (30 T ChatGPT je Gerät, 30 T alle übrigen je Gerät, Wochenreihe ChatGPT), eine Zeile für den Aufseher («CHATGPT: …»), die Tabelle
dropship/CHATGPT-KANAL.md und je Tag eine Zeile in dropship/_chatgpt_kanal_verlauf.tsv (so lässt sich jede Änderung — Theme, Testkauf-Fund — nachmessen).
⚠️ NUR bei einem Befund, der Handeln verlangt: der Verkehr bricht ein (letzte volle Woche unter der Hälfte des Medians der drei Wochen davor). Die Kassen-Lücke
selbst steht ohne ⚠️ in der Zeile (ein Dauerbefund ohne Handgriff wäre Rauschen); sie ist ein Betreiber-Testkauf-Auftrag, siehe Bericht.
Kleine Zahlen: 22 Kassen sind wenig. Die Zeile nennt immer «a/b»; das Urteil «LÜCKE» braucht mindestens 15 mobile ChatGPT-Kassen und 6 der übrigen.

    python3 automation/chatgpt_kanal_messen.py            # eine Zeile (höchstens alle 6 h neu gemessen, sonst aus /tmp/_chatgpt_kanal.json)
    python3 automation/chatgpt_kanal_messen.py --neu      # sofort neu messen, Bericht + Verlauf schreiben
    python3 automation/chatgpt_kanal_messen.py --selbsttest
Zugang: SHOPIFY_SHOP + SHOPIFY_ADMIN_TOKEN aus der Umgebung (der Aufseher setzt sie wie bei variant_links_wache); der Host wird mit lib/shopify_host geprüft.
Fehler (kein Zugang, Abfrage, leere Tabellen) = «unklar», nie «0». Ein unbekannter Schalter bricht mit Exit 2 ab und startet nie einen Lauf.
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(HIER, "lib"))
from shopify_host import assert_shopify_host  # noqa: E402

API = "2025-10"
FELDER = "sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout"
BERICHT = os.path.join(REPO, "dropship", "CHATGPT-KANAL.md")
VERLAUF = os.path.join(REPO, "dropship", "_chatgpt_kanal_verlauf.tsv")
STAND = os.environ.get("CHATGPT_KANAL_STAND", "/tmp/_chatgpt_kanal.json")
FRISCH_H = 6
MIN_KASSEN_CHAT = 15      # mobile ChatGPT-Kassen für ein Urteil
MIN_KASSEN_REST = 6       # mobile Kassen der übrigen Besucher für den Vergleich
FAKTOR_LUECKE = 0.6       # Abschluss unter 60 % des Abschlusses der übrigen = Lücke
EINBRUCH = 0.5            # letzte volle Woche unter 50 % des Medians der drei Wochen davor = ⚠️


def zahl(x):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return 0


def tabelle(td):
    """ShopifyQL-tableData → Liste von Zeilen (dict). Zeilen kommen als dict oder als Liste."""
    spalten = [c["name"] for c in (td or {}).get("columns", [])]
    return [{c: (r.get(c) if isinstance(r, dict) else r[i]) for i, c in enumerate(spalten)} for r in (td or {}).get("rows", [])]


def trichter(rows, schluessel="session_device_type"):
    """Zeilen → {Gerät: (Sitzungen, Warenkorb, Kasse erreicht, Kauf)}."""
    out = {}
    for r in rows:
        out[str(r.get(schluessel))] = (zahl(r.get("sessions")), zahl(r.get("sessions_with_cart_additions")),
                                       zahl(r.get("sessions_that_reached_checkout")), zahl(r.get("sessions_that_completed_checkout")))
    return out


def summe(t, geraete=None):
    s = w = k = b = 0
    for g, v in t.items():
        if geraete is None or g in geraete:
            s, w, k, b = s + v[0], w + v[1], k + v[2], b + v[3]
    return (s, w, k, b)


def rate(a, b):
    return None if not b else a / b


def prozent(x, stellen=0):
    return "–" if x is None else (f"{100 * x:.{stellen}f}".replace(".", ",") + " %")


def urteil(chat_mobil, rest_mobil):
    """→ 'LUECKE' | 'OK' | 'ZU_WENIG'. Vergleicht den Kasse→Kauf-Abschluss der mobilen ChatGPT-Besucher mit dem der übrigen."""
    if chat_mobil[2] < MIN_KASSEN_CHAT or rest_mobil[2] < MIN_KASSEN_REST:
        return "ZU_WENIG"
    a, b = rate(chat_mobil[3], chat_mobil[2]), rate(rest_mobil[3], rest_mobil[2])
    return "LUECKE" if a < FAKTOR_LUECKE * b else "OK"


def frisch(ts, jetzt, stunden=FRISCH_H):
    return ts is not None and 0 <= jetzt - ts < stunden * 3600


def median(xs):
    xs = sorted(xs)
    n = len(xs)
    return 0 if not n else (xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2)


def einbruch(wochen):
    """wochen = Sitzungen je Woche, die letzte ist die laufende (unvollständig). → (True, Text) bei Einbruch."""
    if len(wochen) < 5:
        return False, ""
    letzte_volle, davor = wochen[-2], wochen[-5:-2]
    m = median(davor)
    if m >= 20 and letzte_volle < EINBRUCH * m:
        return True, f"letzte volle Woche {letzte_volle} gegen Median {m:g} der drei davor"
    return False, ""


def zeile(d):
    """d = Messung (siehe messen()) → eine Zeile für den Aufseher."""
    chat, rest = d["chat"], d["rest"]
    cs, cw, ck, cb = summe(chat)
    rs, rw, rk, rb = summe(rest)
    ges = cs + rs
    mob = summe(chat, {"mobile"})
    rmob = summe(rest, {"mobile"})
    teile = [f"{cs} Sitzungen/{d['tage']} T ({prozent(rate(cs, ges))} der echten, {prozent(rate(mob[0], cs))} mobil)",
             f"Warenkorb {prozent(rate(cw, cs), 1)} (übrige {prozent(rate(rw, rs), 1)})",
             f"Kasse→Kauf mobil {prozent(rate(mob[3], mob[2]))} ({mob[3]}/{mob[2]}) gegen {prozent(rate(rmob[3], rmob[2]))} ({rmob[3]}/{rmob[2]}) bei den übrigen"]
    u = urteil(mob, rmob)
    teile.append({"LUECKE": "Lücke, Ursache offen → Betreiber-Testkauf per ChatGPT-App (dropship/CHATGPT-KANAL.md)",
                  "OK": "kein Abstand", "ZU_WENIG": "zu wenig Kassen für ein Urteil"}[u])
    w = d.get("wochen") or []
    if len(w) >= 2:
        teile.append("Wochen " + "/".join(str(x) for x in w[-6:-1]) + f" (laufend {w[-1]})")
    alarm, text = einbruch(w)
    return ("⚠️ CHATGPT: Verkehr bricht ein (" + text + ") · " if alarm else "CHATGPT: ") + " · ".join(teile)


def ql_ausfuehren(host, token, q, timeout=60):
    body = {"query": "query($q:String!){ shopifyqlQuery(query:$q){ tableData{ columns{ name } rows } parseErrors } }", "variables": {"q": q}}
    r = urllib.request.Request(f"https://{host}/admin/api/{API}/graphql.json", data=json.dumps(body).encode(),
                               headers={"Content-Type": "application/json", "X-Shopify-Access-Token": token})
    d = json.load(urllib.request.urlopen(r, timeout=timeout))
    if d.get("errors"):
        raise RuntimeError("GraphQL: " + json.dumps(d["errors"])[:200])
    s = d["data"]["shopifyqlQuery"]
    if s.get("parseErrors"):
        raise RuntimeError("ShopifyQL: " + str(s["parseErrors"])[:200])
    return tabelle(s.get("tableData"))


def messen(ql, tage=30):
    """ql(q) → Zeilen. Gibt die Messung zurück oder wirft (dann «unklar»)."""
    def gruppe(bed, t):
        return trichter(ql(f"FROM sessions SHOW {FELDER} WHERE human_or_bot_session = 'human' AND {bed} "
                           f"GROUP BY session_device_type SINCE -{t}d UNTIL today ORDER BY sessions DESC"))
    chat, rest = gruppe("utm_source = 'chatgpt.com'", tage), gruppe("utm_source != 'chatgpt.com'", tage)
    if summe(chat)[0] + summe(rest)[0] == 0:
        raise RuntimeError("alle Tabellen leer (Kanarienvogel)")
    wochen = [zahl(r.get("sessions")) for r in ql(
        "FROM sessions SHOW sessions WHERE human_or_bot_session = 'human' AND utm_source = 'chatgpt.com' TIMESERIES week SINCE -35d UNTIL today")]
    return {"tage": tage, "chat": chat, "rest": rest, "wochen": wochen,
            "chat60": gruppe("utm_source = 'chatgpt.com'", 60), "rest60": gruppe("utm_source != 'chatgpt.com'", 60)}


def bericht(d, jetzt):
    def tab(titel, chat, rest):
        z = [f"### {titel}", "", "| Gruppe | Gerät | Sitzungen | Warenkorb | Kasse erreicht | Kauf | Warenkorb/Sitzung | Kasse/Warenkorb | Kauf/Kasse |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        for name, t in (("ChatGPT", chat), ("übrige", rest)):
            for g, v in sorted(t.items(), key=lambda kv: -kv[1][0]):
                z.append(f"| {name} | {g} | {v[0]} | {v[1]} | {v[2]} | {v[3]} | {prozent(rate(v[1], v[0]), 1)} | {prozent(rate(v[2], v[1]))} | {prozent(rate(v[3], v[2]))} |")
        return z
    zeit = dt.datetime.fromtimestamp(jetzt, dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    z = ["# ChatGPT-Kanal — Trichter und Lücke (Messgerät `automation/chatgpt_kanal_messen.py`)", "",
         f"Stand {zeit}. ShopifyQL `sessions`, nur Menschen (`human_or_bot_session = 'human'`), Quelle `utm_source = 'chatgpt.com'` gegen alle übrigen (NULL zählt zu «übrige»).", "",
         "Lesart: ChatGPT bringt rund die Hälfte der echten Besucher und legt doppelt so oft in den Warenkorb wie alle anderen — aber nur etwa jede fünfte mobile Kasse endet",
         "mit einem Kauf (übrige: jede zweite). Kleine Zahlen (Kassen im Bereich 20–30): ein Hinweis, kein Beweis.", ""]
    z += tab(f"{d['tage']} Tage", d["chat"], d["rest"]) + [""] + tab("60 Tage", d["chat60"], d["rest60"]) + [""]
    z += ["### Wochen (Sitzungen ChatGPT, letzte = laufende Woche)", "", "`" + " / ".join(str(x) for x in d["wochen"]) + "`", "",
          "## Was die Lücke sein kann (nicht belegt)", "",
          "1. **In-App-Browser der ChatGPT-App:** Shopify beschreibt ChatGPT als Entdeckungskanal; bezahlt wird im Online-Shop, auch im In-App-Browser. Zahlungswege mit",
          "   App-Wechsel (TWINT) oder Weiterleitung (Klarna) könnten dort stocken. Belegt ist nur: Apple Pay und Google Pay gingen bei ChatGPT-Käufen (3 von 9 bezahlten).",
          "2. **Kalte Käuferinnen:** nach der Empfehlung wird noch nach Preis, Lieferzeit, Bewertungen gesucht; der unbekannte Shop verliert gegen bekannte.",
          "3. **Versandzuschlag:** unter CHF 50 kommen CHF 7.00 dazu (5 von 11 abgebrochenen Kassen seit 04.11. mit Kontaktdaten); der Warenkorb zeigt die Regel schon.", "",
          "## Testkauf (3 Minuten, nur der Betreiber kann ihn machen)", "",
          "ChatGPT-App auf dem Handy öffnen → «Rizinusöl Wickel Schweiz kaufen» (oder ein anderes Produkt aus dem Shop) fragen → den Link zu luxestyle.ch antippen →",
          "Artikel in den Warenkorb → zur Kasse → bis zum Bezahlschritt gehen und notieren, WO es hakt (Seite lädt nicht, Zahlart fehlt, TWINT öffnet die App nicht, Warenkorb leer,",
          "Preis überrascht). Danach dieselbe Kette in Safari/Chrome. Ein Unterschied zwischen beiden zeigt die Ursache.", "",
          "## Nachmessen", "", "Verlauf: `dropship/_chatgpt_kanal_verlauf.tsv` (je Tag eine Zeile; Spalten Datum · ChatGPT S/W/K/B · mobil K/B · übrige mobil K/B). Nach jeder Änderung",
          "(Theme, Testkauf-Fund) 14 Tage warten und `Kasse→Kauf mobil` neu lesen; erst ab etwa 40 mobilen Kassen ist der Abstand belastbar.", ""]
    return "\n".join(z)


def verlauf_zeile(d, tag):
    c, r = d["chat"], d["rest"]
    cm, rm = summe(c, {"mobile"}), summe(r, {"mobile"})
    return "\t".join(str(x) for x in [tag, *summe(c), cm[2], cm[3], rm[2], rm[3]])


def schreibe(d, jetzt):
    os.makedirs(os.path.dirname(BERICHT), exist_ok=True)
    open(BERICHT, "w", encoding="utf-8").write(bericht(d, jetzt))
    tag = dt.datetime.fromtimestamp(jetzt, dt.timezone.utc).strftime("%Y-%m-%d")
    alt = open(VERLAUF, encoding="utf-8").read() if os.path.exists(VERLAUF) else "# Datum\tChatGPT S\tW\tK\tB\tmobil K\tmobil B\tübrige mobil K\tübrige mobil B (30-Tage-Fenster)\n"
    if not any(z.startswith(tag + "\t") for z in alt.splitlines()):
        open(VERLAUF, "w", encoding="utf-8").write(alt + verlauf_zeile(d, tag) + "\n")


def lauf(neu=False, ausgabe=print, jetzt=None, ql=None):
    jetzt = time.time() if jetzt is None else jetzt
    if not neu and os.path.exists(STAND):
        try:
            s = json.load(open(STAND, encoding="utf-8"))
            if frisch(s.get("ts"), jetzt):
                ausgabe(s["zeile"])
                return 0
        except (OSError, ValueError, KeyError):
            pass
    try:
        if ql is None:
            host = assert_shopify_host(os.environ.get("SHOPIFY_SHOP"))
            token = (os.environ.get("SHOPIFY_ADMIN_TOKEN") or "").strip()
            if not host or not token:
                raise RuntimeError("kein Zugang (SHOPIFY_SHOP/SHOPIFY_ADMIN_TOKEN)")
            ql = lambda q: ql_ausfuehren(host, token, q)  # noqa: E731
        d = messen(ql)
        z = zeile(d)
        schreibe(d, jetzt)
        json.dump({"ts": jetzt, "zeile": z}, open(STAND, "w", encoding="utf-8"), ensure_ascii=False)
        ausgabe(z)
        return 0
    except Exception as e:  # noqa: BLE001 — Fehler = «unklar», nie «0»
        ausgabe(f"CHATGPT: unklar ({str(e)[:120]})")
        return 0


def selbsttest():
    n = [0, 0]

    def pr(name, ok):
        n[0] += 1
        n[1] += (not ok)
        print(f"  {'✓' if ok else '✗'} {name}")

    chat = {"mobile": (557, 43, 22, 4), "desktop": (94, 7, 2, 1), "tablet": (2, 0, 0, 0)}
    rest = {"mobile": (477, 16, 8, 4), "desktop": (173, 9, 4, 2), "tablet": (4, 1, 1, 0)}
    d = {"tage": 30, "chat": chat, "rest": rest, "wochen": [6, 31, 90, 109, 150, 168, 118, 161, 96], "chat60": chat, "rest60": rest}
    pr("summe ChatGPT = (653, 50, 24, 5)", summe(chat) == (653, 50, 24, 5))
    pr("summe mobil", summe(chat, {"mobile"}) == (557, 43, 22, 4))
    pr("Rate 4/22 = 18 %", prozent(rate(4, 22)) == "18 %")
    pr("Rate durch null = None, nie 0", rate(3, 0) is None and prozent(None) == "–")
    pr("Urteil LÜCKE (4/22 gegen 4/8)", urteil((557, 43, 22, 4), (477, 16, 8, 4)) == "LUECKE")
    pr("Urteil OK bei gleichem Abschluss", urteil((557, 43, 22, 11), (477, 16, 8, 4)) == "OK")
    pr("Urteil ZU_WENIG bei 14 Kassen (Grenze 15)", urteil((557, 43, 14, 1), (477, 16, 8, 4)) == "ZU_WENIG")
    pr("Urteil LÜCKE ab genau 15 Kassen", urteil((557, 43, 15, 1), (477, 16, 8, 4)) == "LUECKE")
    pr("Urteil ZU_WENIG bei 5 übrigen Kassen (Grenze 6)", urteil((557, 43, 22, 4), (477, 16, 5, 3)) == "ZU_WENIG")
    pr("Grenze 0,6: 60 % genau = OK", urteil((1, 1, 20, 6), (1, 1, 10, 5)) == "OK" and urteil((1, 1, 20, 5), (1, 1, 10, 5)) == "LUECKE")
    z = zeile(d)
    pr("Zeile nennt 653, 50 %, 18 %, 22", all(s in z for s in ("653", "50 %", "18 %", "4/22", "4/8")))
    pr("Zeile ohne ⚠️ bei normalem Verkehr", not z.startswith("⚠️") and z.startswith("CHATGPT:"))
    pr("Einbruch: 161 gegen Median 150 = nein", einbruch([6, 31, 90, 109, 150, 168, 118, 161, 96])[0] is False)
    pr("Einbruch: 40 gegen Median 150 = ja", einbruch([150, 168, 118, 40, 30])[0] is True)
    pr("Einbruch: genau 50 % = nein", einbruch([100, 100, 100, 50, 10])[0] is False)
    pr("Einbruch: 45 gegen Median 100 = ja (Schwelle liegt bei 50 %, nicht bei 40 %)", einbruch([100, 100, 100, 45, 10])[0] is True)
    pr("Zeile markiert die laufende Woche", "Wochen 109/150/168/118/161 (laufend 96)" in z)
    pr("Einbruch: zu kurze Reihe / kleine Zahlen = nein", einbruch([1, 2, 3]) == (False, "") and einbruch([10, 10, 10, 1, 0])[0] is False)
    d2 = dict(d, wochen=[150, 168, 118, 40, 30])
    pr("Zeile mit ⚠️ bei Einbruch", zeile(d2).startswith("⚠️ CHATGPT: Verkehr bricht ein"))
    pr("frisch: 5 h ja, 7 h nein, Zukunft nein, None nein", frisch(0, 5 * 3600) and not frisch(0, 7 * 3600) and not frisch(5, 1) and not frisch(None, 1))
    pr("zahl: Text, None, Unsinn", zahl("653") == 653 and zahl(None) == 0 and zahl("x") == 0 and zahl("12.0") == 12)
    td = {"columns": [{"name": "session_device_type"}, {"name": "sessions"}, {"name": "sessions_with_cart_additions"}, {"name": "sessions_that_reached_checkout"},
                      {"name": "sessions_that_completed_checkout"}], "rows": [["mobile", "557", "43", "22", "4"], {"session_device_type": "desktop", "sessions": 94,
          "sessions_with_cart_additions": 7, "sessions_that_reached_checkout": 2, "sessions_that_completed_checkout": 1}]}
    pr("tabelle+trichter lesen Liste und dict", trichter(tabelle(td)) == {"mobile": (557, 43, 22, 4), "desktop": (94, 7, 2, 1)})
    pr("Verlaufszeile", verlauf_zeile(d, "2026-12-04") == "2026-12-04\t653\t50\t24\t5\t22\t4\t8\t4")
    import tempfile
    tmp = tempfile.mkdtemp()
    alt_b, alt_v = globals()["BERICHT"], globals()["VERLAUF"]
    globals()["BERICHT"], globals()["VERLAUF"] = os.path.join(tmp, "b.md"), os.path.join(tmp, "v.tsv")
    try:
        t0 = dt.datetime(2026, 12, 4, 12, 0, tzinfo=dt.timezone.utc).timestamp()
        schreibe(d, t0)
        schreibe(d, t0 + 3600)                       # zweiter Lauf am selben Tag: keine zweite Zeile
        schreibe(d, t0 + 86400)                      # nächster Tag: neue Zeile
        zeilen = [z for z in open(globals()["VERLAUF"], encoding="utf-8").read().splitlines() if not z.startswith("#")]
        pr("Verlauf: eine Zeile je Tag (2 Läufe am selben Tag, 1 am nächsten = 2 Zeilen)", len(zeilen) == 2 and zeilen[1].startswith("2026-12-05\t"))
    finally:
        globals()["BERICHT"], globals()["VERLAUF"] = alt_b, alt_v
    pr("Bericht nennt Testkauf und Wochen", all(s in bericht(d, 0) for s in ("Testkauf", "6 / 31 / 90", "In-App-Browser")))

    def ql_falsch(q):
        raise RuntimeError("Netz weg")
    aus = []
    lauf(neu=True, ausgabe=aus.append, ql=ql_falsch)
    pr("Fehler = «unklar», nie 0", len(aus) == 1 and aus[0].startswith("CHATGPT: unklar"))

    def ql_leer(q):
        return []
    aus = []
    lauf(neu=True, ausgabe=aus.append, ql=ql_leer)
    pr("leere Tabellen = «unklar» (Kanarienvogel)", len(aus) == 1 and "unklar" in aus[0])
    print(f"SELBSTTEST {'OK' if not n[1] else str(n[1]) + ' FEHLER'} ({n[0]} Prüfungen)")
    return n[1] == 0


def main():
    args = sys.argv[1:]
    if "--selbsttest" in args:
        return 0 if selbsttest() else 1
    unbekannt = [a for a in args if a not in ("--neu", "--zeile")]
    if unbekannt:
        print("unbekannter Schalter: " + " ".join(unbekannt))
        return 2
    return lauf(neu="--neu" in args)


if __name__ == "__main__":
    sys.exit(main())
