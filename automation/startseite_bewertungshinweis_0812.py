#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""startseite_bewertungshinweis_0812.py — der Hinweis unter den Startseiten-Bewertungen sagt dasselbe wie die Produktseiten (08.12.2026).

BEFUND (gemessen 08.12.2026 05:20 UTC am Live-Theme 214565814663): `sections/luxe-home-reviews.liquid` zeigt unter «Bewertungen zu unseren Produkten» die Shop-Summe aus Judge.me («4.64 von 5 · 13'460 Bewertungen»)
und darunter `{{ 'luxe_home.customer_reviews.disclosure' | t }}`. Der Text sagte: «… teilweise vom Hersteller übernommen und ins Deutsche übersetzt.» Seit dem Sterne-Paket V1 (07.12., Betreiber «Hinweis ja»,
automation/sterne_theme_0712.py) steht an den Sternen jeder Produktseite: «Bewertungen überwiegend aus dem Katalog unseres Lieferanten … nicht von Kundinnen und Kunden unseres Shops.» Gemessen: alle Sterne des
Shops sind importierte Lieferantenkommentare, echte Käuferbewertungen 2 von 36 Käufern (echte_bewertungen_wache.py). «Teilweise» widersprach «überwiegend» und untertrieb (UWG Art. 3 Abs. 1 lit. b).

WAS ES TUT: ersetzt in drei Sprachdateien genau EINEN Satz (Schlüssel `luxe_home.customer_reviews.disclosure`), sonst nichts:
  locales/de.json          → «… überwiegend aus dem Katalog unseres Lieferanten übernommen und ins Deutsche übersetzt, nicht von Kundinnen und Kunden unseres Shops.»
  locales/fr.json          → Französisch (Wortlaut der Produktseiten: «issus pour l’essentiel du catalogue de notre fournisseur»)
  locales/en.default.json  → Englisch (unveröffentlicht, aber die Ausgangssprache des Schlüssels)
Veröffentlicht sind Deutsch und Französisch (shopLocales, 08.12.). Die Kennzahlen (4.64 / 13'460) bleiben: sie sind wahr, nur ihre Herkunft muss benannt sein.

SCHUTZ (wie sterne_theme_0712.py): fail-closed (die alte Fundstelle muss genau 1× vorkommen, sonst Abbruch ohne Schreiben); die Datei muss danach als JSON (ohne Kopfkommentar) lesbar sein UND sich
nur in diesem einen Wert unterscheiden; md5-Fenster (die Live-Datei muss beim Schreiben noch die gelesene sein); Sicherung der GANZEN Datei in dropship/bewertungshinweis-0812/sicherung/; Rücklesen;
jeder Fehler nach dem ersten Schreiben rollt alles zurück (Exit 3). `--zurueck` stellt die gesicherte Datei her, nur wenn die Live-Datei noch genau die von uns geschriebene ist (Prüfsumme), sonst
ersetzt es chirurgisch nur den neuen Satz durch den alten (wenn er genau 1× vorkommt), sonst Abbruch. Der Wächter `theme_marken_wache.py` meldet, wenn der Satz verschwindet.

  python3 automation/startseite_bewertungshinweis_0812.py                 # Trockenlauf (liest live, rechnet, beweist, schreibt nichts)
  SCHARF=1 python3 automation/startseite_bewertungshinweis_0812.py        # sichern, schreiben, zurücklesen
  SCHARF=1 python3 automation/startseite_bewertungshinweis_0812.py --zurueck
  python3 automation/startseite_bewertungshinweis_0812.py --selbsttest    # ohne Netz: Fixturen, Gegenproben, Mutationsprobe
Letzte Zeile jedes Laufs: «BEWERTUNGSHINWEIS: …».
"""
import copy
import hashlib
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
SICHERUNG = os.path.join(REPO, "dropship", "bewertungshinweis-0812", "sicherung")
KOPF = re.compile(r"\A\s*/\*.*?\*/", re.S)

DE_ALT = "Ausgewählte Bewertungen zu den jeweiligen Produkten, teilweise vom Hersteller übernommen und ins Deutsche übersetzt."
DE_NEU = ("Ausgewählte Bewertungen zu den jeweiligen Produkten, überwiegend aus dem Katalog unseres Lieferanten übernommen und ins Deutsche übersetzt, "
          "nicht von Kundinnen und Kunden unseres Shops.")
FR_ALT = "Sélection d’avis sur les produits concernés, en partie repris du fabricant et traduits en allemand."
FR_NEU = ("Sélection d’avis sur les produits concernés, issus pour l’essentiel du catalogue de notre fournisseur et traduits en allemand, "
          "et non de clientes et clients de notre boutique.")
EN_ALT = "Selected reviews for the respective products, partly imported from the manufacturer and translated into German."
EN_NEU = ("Selected reviews for the respective products, mostly taken from our supplier's catalogue and translated into German, "
          "not from customers of our shop.")
DATEIEN = {
    "locales/de.json": (DE_ALT, DE_NEU),
    "locales/fr.json": (FR_ALT, FR_NEU),
    "locales/en.default.json": (EN_ALT, EN_NEU),
}


def md5(t):
    return hashlib.md5(t.encode("utf-8")).hexdigest()


def laden(text):
    """JSON einer Sprachdatei ohne den Kopfkommentar."""
    return json.loads(KOPF.sub("", text, count=1))


def pfade(o, schluessel="disclosure", ueber="customer_reviews", weg=()):
    """Alle Pfade zu Werten mit dem Schlüssel `disclosure` direkt unter `customer_reviews`."""
    out = []
    if isinstance(o, dict):
        for k, v in o.items():
            if k == schluessel and weg and weg[-1] == ueber and isinstance(v, str):
                out.append(weg + (k,))
            out += pfade(v, schluessel, ueber, weg + (k,))
    return out


def setze(o, weg, wert):
    for k in weg[:-1]:
        o = o[k]
    o[weg[-1]] = wert


def beweis(alt_text, neu_text, alt_satz, neu_satz):
    """→ Fehlerliste. Die Datei muss lesbar bleiben und sich nur im einen Satz unterscheiden."""
    fehler = []
    try:
        ja, jn = laden(alt_text), laden(neu_text)
    except ValueError as e:
        return [f"JSON nicht lesbar: {e}"]
    pa, pn = pfade(ja), pfade(jn)
    if len(pa) != 1 or pa != pn:
        return [f"Pfad des Schlüssels {pa} → {pn} (erwartet genau einer, gleich)"]
    erwartet = copy.deepcopy(ja)
    setze(erwartet, pa[0], neu_satz)
    if erwartet != jn:
        fehler.append("andere Werte der Datei haben sich verändert")
    ka, kn = KOPF.match(alt_text), KOPF.match(neu_text)
    if (ka.group(0) if ka else "") != (kn.group(0) if kn else ""):
        fehler.append("Kopfkommentar verändert")
    if len(neu_text) - len(alt_text) != len(neu_satz) - len(alt_satz):
        fehler.append("Längenunterschied passt nicht zum Satz")
    return fehler


def umbauen(datei, text):
    """→ (neuer Text oder None, Meldung). Meldung 'bereits eingebaut' oder ein Fehler; sonst ''."""
    alt, neu = DATEIEN[datei]
    a, n = '"disclosure": ' + json.dumps(alt, ensure_ascii=False), '"disclosure": ' + json.dumps(neu, ensure_ascii=False)
    if text.count(n) == 1 and text.count(a) == 0:
        return text, "bereits eingebaut"
    if text.count(a) != 1:
        return None, f"alter Satz kommt {text.count(a)}× vor (erwartet genau 1×)"
    return text.replace(a, n, 1), ""


def zurueck_text(datei, text):
    alt, neu = DATEIEN[datei]
    a, n = '"disclosure": ' + json.dumps(alt, ensure_ascii=False), '"disclosure": ' + json.dumps(neu, ensure_ascii=False)
    if text.count(n) != 1:
        return None, f"neuer Satz kommt {text.count(n)}× vor (erwartet genau 1×)"
    return text.replace(n, a, 1), ""


# ── Netz ───────────────────────────────────────────────────────────────────────────────────────────
def _netz():
    import sterne_theme_0712 as s
    gql = s._gql()
    return s, gql, s._theme(gql)


def sicherungsname(datei):
    return datei.replace("/", "__") + ".vor-0812"


def lauf(scharf):
    s, gql, tid = _netz()
    live = s.holen(gql, tid, list(DATEIEN))
    neu, fehl, schon = {}, [], []
    for d in DATEIEN:
        n, m = umbauen(d, live[d][0])
        if m == "bereits eingebaut":
            schon.append(d)
        elif m:
            fehl.append(f"{d}: {m}")
        else:
            fb = beweis(live[d][0], n, DATEIEN[d][0], DATEIEN[d][1])
            if fb:
                fehl.append(f"{d}: Beweis fehlgeschlagen {fb}")
            else:
                neu[d] = n
    if fehl:
        print("⛔ " + "\n⛔ ".join(fehl))
        print("BEWERTUNGSHINWEIS: ABBRUCH, nichts geschrieben")
        return 2
    if schon:
        print("ℹ️ schon eingebaut: " + ", ".join(schon))
    if not neu:
        print("BEWERTUNGSHINWEIS: nichts zu tun (alle Sprachen tragen den ehrlichen Satz)")
        return 0
    for d in neu:
        print(f"{d}: md5 {live[d][1]}, {len(live[d][0])} → {len(neu[d])} Zeichen; Beweis bestanden (nur dieser Satz verändert)")
    if not scharf:
        print("BEWERTUNGSHINWEIS: Trockenlauf, nichts geschrieben (scharf: SCHARF=1)")
        return 0
    os.makedirs(SICHERUNG, exist_ok=True)
    for d in neu:
        with open(os.path.join(SICHERUNG, sicherungsname(d)), "w", encoding="utf-8") as f:
            f.write(live[d][0])
        with open(os.path.join(SICHERUNG, sicherungsname(d) + ".json"), "w", encoding="utf-8") as f:
            json.dump({"datei": d, "md5_alt": live[d][1], "md5_neu": md5(neu[d]), "theme": tid}, f, indent=1)
    geschrieben = []
    try:
        for d in neu:
            jetzt = s.holen(gql, tid, [d])[d]
            if jetzt[1] != live[d][1]:
                raise RuntimeError(f"{d}: die Live-Datei hat sich zwischen Lesen und Schreiben geändert, Abbruch")
            s.schreiben(gql, tid, d, neu[d])
            geschrieben.append(d)
            zur = s.holen(gql, tid, [d])[d][0]
            if zur != neu[d]:
                raise RuntimeError(f"{d}: Rücklesen weicht ab")
            fb = beweis(live[d][0], zur, DATEIEN[d][0], DATEIEN[d][1])
            if fb:
                raise RuntimeError(f"{d}: Beweis nach dem Schreiben fehlgeschlagen {fb}")
            print(f"✅ {d} geschrieben, zurückgelesen, Beweis bestanden")
    except Exception as e:  # noqa: BLE001 — jede Störung rollt alles zurück
        print(f"⛔ {e}")
        for d in geschrieben:
            try:
                s.schreiben(gql, tid, d, live[d][0])
                ok = s.holen(gql, tid, [d])[d][0] == live[d][0]
                print(f"↩️ {d} zurückgerollt ({'bestätigt' if ok else 'NICHT bestätigt'})")
            except Exception as e2:  # noqa: BLE001
                print(f"⛔ Rückrollen von {d} fehlgeschlagen: {e2}")
        print("BEWERTUNGSHINWEIS: FEHLER, zurückgerollt")
        return 3
    print(f"BEWERTUNGSHINWEIS: {len(geschrieben)} Sprachdateien geschrieben und zurückgelesen")
    return 0


def zurueck():
    s, gql, tid = _netz()
    live = s.holen(gql, tid, list(DATEIEN))
    for d in DATEIEN:
        text, m = live[d]
        pfad = os.path.join(SICHERUNG, sicherungsname(d))
        meta = pfad + ".json"
        if os.path.exists(pfad) and os.path.exists(meta) and md5(text) == json.load(open(meta, encoding="utf-8"))["md5_neu"] and os.environ.get("SCHARF") == "1":
            s.schreiben(gql, tid, d, open(pfad, encoding="utf-8").read())
            print(f"↩️ {d}: Sicherung wiederhergestellt")
            continue
        alt, f = zurueck_text(d, text)
        if f:
            print(f"⛔ {d}: {f}")
            print("BEWERTUNGSHINWEIS: Rückweg ABGEBROCHEN")
            return 2
        if os.environ.get("SCHARF") == "1":
            s.schreiben(gql, tid, d, alt)
            print(f"↩️ {d}: nur der Satz zurückgesetzt")
    print("BEWERTUNGSHINWEIS: zurückgesetzt" if os.environ.get("SCHARF") == "1" else "BEWERTUNGSHINWEIS: Rückweg Trockenlauf")
    return 0


# ── Selbsttest ─────────────────────────────────────────────────────────────────────────────────────
def fixtur(satz, extra=""):
    return ("/*\n * ------------------------------------------------------------\n * IMPORTANT: The contents of this file are auto-generated.\n */\n"
            + '{\n  "sections": {\n    "luxe_home": {\n      "customer_reviews": {\n        "eyebrow": "X",\n        "disclosure": '
            + json.dumps(satz, ensure_ascii=False) + extra + ',\n        "swipe": "Y"\n      }\n    }\n  }\n}\n')


def selbsttest():
    n = fehler = 0

    def pruefe(name, ist, soll):
        nonlocal n, fehler
        n += 1
        if ist != soll:
            fehler += 1
            print(f"FEHLER {name}: {ist!r} ≠ {soll!r}")

    for d, (alt, neu) in DATEIEN.items():
        t = fixtur(alt)
        r, m = umbauen(d, t)
        pruefe(f"{d}: umbauen ok", [m, r is not None and neu in r and alt not in r], ["", True])
        pruefe(f"{d}: Beweis bestanden", beweis(t, r, alt, neu), [])
        r2, m2 = umbauen(d, r)
        pruefe(f"{d}: zweiter Lauf = bereits eingebaut", [m2, r2 == r], ["bereits eingebaut", True])
        zt, mz = zurueck_text(d, r)
        pruefe(f"{d}: Rückweg stellt Byte für Byte den Ausgang her", [mz, zt == t], ["", True])
        # Gegenproben
        pruefe(f"{d}: fehlende Fundstelle → Fehler", umbauen(d, fixtur("anderer Satz"))[0], None)
        doppelt = t.replace('"swipe": "Y"', '"swipe": "Y",\n        "disclosure": ' + json.dumps(alt, ensure_ascii=False))
        pruefe(f"{d}: doppelte Fundstelle → Fehler", umbauen(d, doppelt)[0], None)
        # Mutationen: der Beweis MUSS anschlagen
        kaputt = r.replace('"eyebrow": "X"', '"eyebrow": "Z"')
        pruefe(f"{d}: Mutation fremder Wert wird erkannt", bool(beweis(t, kaputt, alt, neu)), True)
        kaputt2 = r.replace("}\n}\n", "}\n", 1)
        pruefe(f"{d}: Mutation kaputtes JSON wird erkannt", bool(beweis(t, kaputt2, alt, neu)), True)
        kaputt3 = r.replace("IMPORTANT", "CHANGED", 1)
        pruefe(f"{d}: Mutation Kopfkommentar wird erkannt", bool(beweis(t, kaputt3, alt, neu)), True)
        kaputt4 = r + " "
        pruefe(f"{d}: Mutation Längenunterschied wird erkannt", bool(beweis(t, kaputt4, alt, neu)), True)
    # Schutzbedingung «genau ein Schlüssel»: zweiter Schlüssel an anderer Stelle → der Beweis schlägt an; fehlt der neue Satz, bricht der Rückweg ab
    d0 = "locales/de.json"
    t0 = fixtur(DE_ALT)
    r0, _ = umbauen(d0, t0)
    zwei = lambda x: x.replace('"swipe": "Y"', '"swipe": "Y"') .rstrip().rstrip("}").rstrip() + ',\n  "andere": {"customer_reviews": {"disclosure": "x"}}\n}\n'
    pruefe("zwei Schlüssel im JSON → Beweis schlägt an", bool(beweis(zwei(t0), zwei(r0), DE_ALT, DE_NEU)), True)
    pruefe("Rückweg ohne neuen Satz → None", zurueck_text(d0, t0)[0], None)
    pruefe("Dateikopf fehlt in beiden → kein Absturz, Beweis ok", beweis(t0.split("*/", 1)[1], r0.split("*/", 1)[1], DE_ALT, DE_NEU), [])
    # die Sätze selbst: ehrlich und gleichlautend zu den Produktseiten
    pruefe("DE sagt «überwiegend» und «nicht von Kundinnen und Kunden unseres Shops»", ["überwiegend" in DE_NEU, "nicht von Kundinnen und Kunden unseres Shops" in DE_NEU, "teilweise" in DE_NEU], [True, True, False])
    pruefe("FR sagt «pour l’essentiel» und «et non de clientes et clients de notre boutique»", ["pour l’essentiel" in FR_NEU, "et non de clientes et clients de notre boutique" in FR_NEU, "en partie" in FR_NEU], [True, True, False])
    pruefe("EN sagt «mostly» und «not from customers of our shop»", ["mostly" in EN_NEU, "not from customers of our shop" in EN_NEU, "partly" in EN_NEU], [True, True, False])
    pruefe("Sätze enthalten keine Anführungszeichen, die JSON brechen", [any('"' in x for x in (DE_NEU, FR_NEU, EN_NEU))], [False])
    print(f"{'SELBSTTEST OK' if not fehler else 'SELBSTTEST FEHLER'} (startseite_bewertungshinweis_0812, {n} Prüfungen)")
    return 0 if not fehler else 1


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a:
        return selbsttest()
    if "--zurueck" in a:
        return zurueck()
    return lauf(os.environ.get("SCHARF") == "1")


if __name__ == "__main__":
    sys.exit(main())
