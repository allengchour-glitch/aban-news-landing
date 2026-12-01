#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""faq_preise_nachziehen.py — den Preis-Satz der «Häufige Fragen»-Blöcke an den Bestand angleichen (01.12.2026, «weiter verb. alles mögliche»).

ANLASS: Der Preislauf `mindest_stueckgewinn.py` hebt seit Tagen Preise (+CHF 8 Mindest-Stückgewinn). Die Preis-Sätze der 25 ChatGPT-Antwortseiten
(«Ab CHF 14.90 bis CHF 22.90, der mittlere Einstiegspreis liegt bei CHF 17.90, und alle Armbänder starten unter CHF 25.») wurden damit falsch
(`edelstahl-titanarmbaender-vergoldet`: bis CHF 22.90 → 25.90, «alle unter CHF 25» → 100 % → weniger). ChatGPT zitiert genau diese Sätze wörtlich; der Wächter
`faq_preis_wache.py` meldet nur (wöchentlich). Dieses Werkzeug zieht den Standard-Satz nach — NUR diesen einen Satz, nichts sonst im Text.

STANDARD-SATZ (so schreiben ihn die Block-Bauer, Muster `P(nomen, g)` in dropship/chatgpt-antworten-0112/*.py):
  «Ab CHF A bis CHF B, der mittlere Einstiegspreis liegt bei CHF M[, und (alle|fast alle|die meisten) NOMEN starten unter CHF G].»
Neu gemessen wie der Wächter (aktive Produkte, im Onlineshop; ab = kleinster Einstiegspreis, bis = teuerste Variante, M = Median der Einstiegspreise).
Die Mengenaussage folgt dem Anteil: 100 % → «alle», ≥ 80 % → «fast alle», > 50 % → «die meisten»; wird es weniger, wandert die Grenze G in 5er-Schritten
nach oben, bis wieder «fast alle» stimmt (nie eine Aussage, die nicht stimmt).
Geschrieben wird nur, wenn ab/bis/Median um mehr als SCHWELLE (5 %) abweichen oder Wort/Grenze sich ändern (kein Rauschen). Andere Preis-Formulierungen
(nicht der Standard-Satz) werden NICHT angefasst, nur gemeldet — dafür bleibt der Wächter.

SICHERHEIT: DRY ist Vorgabe (`--live` schreibt). Je Kollektion: kurze Sperre (/tmp/lock_koll_seo_laengen_intern.lock, dieselbe wie S3/koll_seo_laengen), frisch lesen,
der alte Satz muss GENAU einmal vorkommen, collectionUpdate, Rücklesen (neuer Satz da, alter weg, Rest des Textes unverändert), Ledger
dropship/_faq_preise_nachgezogen.tsv (zeit, handle, alt, neu — umkehrbar: neu → alt). Mindestens MIN_AKTIV (10) aktive Produkte, sonst nur melden.

  python3 automation/faq_preise_nachziehen.py                 # DRY, alle Wächter-Kollektionen
  python3 automation/faq_preise_nachziehen.py --live [--handles a,b]
  python3 automation/faq_preise_nachziehen.py --selbsttest
Letzte Zeile: «FAQ-PREISE-NACHZIEHEN (DRY|LIVE): n geprüft · k nachgezogen · m ohne Standard-Satz · f Fehler».
"""
import fcntl
import json
import os
import re
import sys
import time
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

LEDGER = os.path.join(REPO, "dropship", "_faq_preise_nachgezogen.tsv")
SPERRE = "/tmp/lock_koll_seo_laengen_intern.lock"
SCHWELLE = 0.05
ZAHL = r"(\d[\d'’]*\.\d{2})"
SATZ = re.compile(r"Ab CHF " + ZAHL + r" bis CHF " + ZAHL + r", der mittlere Einstiegspreis liegt bei CHF " + ZAHL
                  + r"(?:, und (alle|fast alle|die meisten) ([^.,<]+?) starten unter CHF (\d+))?\.")


def chf_text(rappen):
    s = f"{rappen // 100:,}".replace(",", "'")
    return f"CHF {s}.{rappen % 100:02d}"


def rappen_aus(text):
    return int(round(float(text.replace("'", "").replace("’", "")) * 100))


def wort_fuer(anteil):
    return "alle" if anteil >= 1.0 else "fast alle" if anteil >= 0.8 else "die meisten" if anteil > 0.5 else None


def neuer_satz(m, ab, bis, med, mins):
    """m = Treffer des Standard-Satzes; ab/bis/med in Rappen, mins = Einstiegspreise (Rappen) der aktiven Produkte. → (neuer Satz, Grenze|None)."""
    teil = f"Ab {chf_text(ab)} bis {chf_text(bis)}, der mittlere Einstiegspreis liegt bei {chf_text(med)}"
    if m.group(4) is None:
        return teil + ".", None
    nomen, g = m.group(5), int(m.group(6))
    for grenze in range(g, g + 55, 5):
        wort = wort_fuer(sum(1 for x in mins if x < grenze * 100) / len(mins))
        if wort in ("alle", "fast alle") or (wort and grenze == g and wort == "die meisten" and m.group(4) == "die meisten"):
            return f"{teil}, und {wort} {nomen} starten unter CHF {grenze}.", grenze
    raise ValueError("keine Grenze bis +50 CHF, die «fast alle» trägt")


def weicht_ab(alt_text, ab, bis, med):
    for a, b in ((alt_text[0], ab), (alt_text[1], bis), (alt_text[2], med)):
        if b and abs(rappen_aus(a) - b) / b > SCHWELLE:
            return True
    return False


def selbsttest():
    f = []
    alt = "Ab CHF 14.90 bis CHF 22.90, der mittlere Einstiegspreis liegt bei CHF 17.90, und alle Armbänder starten unter CHF 25."
    m = SATZ.search(alt)
    if not m or m.group(5) != "Armbänder" or m.group(6) != "25":
        f.append("Regex Standard-Satz")
    mins = [1490, 1790, 1990, 2290, 2590]                       # 4 von 5 unter 25 → «fast alle»
    s, g = neuer_satz(m, 1490, 2590, 1990, mins)
    if s != "Ab CHF 14.90 bis CHF 25.90, der mittlere Einstiegspreis liegt bei CHF 19.90, und fast alle Armbänder starten unter CHF 25." or g != 25:
        f.append(f"neuer_satz fast alle: {s}")
    s, g = neuer_satz(m, 1490, 2990, 2290, [1490, 2290, 2690, 2790, 2990])   # nur 2 von 5 unter 25 → Grenze steigt auf 30
    if "starten unter CHF 30." not in s or "alle" not in s:
        f.append(f"neuer_satz Grenze steigt: {s}")
    kurz = SATZ.search("Ab CHF 19.90 bis CHF 118.90, der mittlere Einstiegspreis liegt bei CHF 39.40.")
    if not kurz or kurz.group(4) is not None or neuer_satz(kurz, 1990, 11890, 3940, [1990])[0] != "Ab CHF 19.90 bis CHF 118.90, der mittlere Einstiegspreis liegt bei CHF 39.40.":
        f.append("Satz ohne Anteilsaussage")
    if SATZ.search("Preise ab CHF 9 bis CHF 20.") is not None:
        f.append("fremder Satz darf nicht greifen")
    if weicht_ab(("14.90", "22.90", "17.90"), 1490, 2290, 1790) or not weicht_ab(("14.90", "22.90", "17.90"), 1490, 2590, 1790):
        f.append("weicht_ab (5 %)")
    if chf_text(112345) != "CHF 1'123.45" or rappen_aus("1'123.45") != 112345:
        f.append("chf_text/rappen_aus")
    if wort_fuer(1.0) != "alle" or wort_fuer(0.8) != "fast alle" or wort_fuer(0.6) != "die meisten" or wort_fuer(0.5) is not None:
        f.append("wort_fuer")
    if f:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(f))
        return 1
    print("SELBSTTEST OK (faq_preise_nachziehen, 7 Prüfungen)")
    return 0


def sperre_nehmen(warten=60):
    fd = open(SPERRE, "a+")
    ende = time.time() + warten
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fd
        except OSError:
            if time.time() > ende:
                fd.close()
                return None
            time.sleep(1)


def lauf(handles, live):
    import faq_preis_wache as w
    gepr = nachgezogen = ohne_standard = fehler = 0
    for h in handles:
        try:
            html, ps = w.lies_kollektion(h)
            if html is None or w.faq_block(html) is None:
                continue
            gepr += 1
            aktiv = [p for p in ps if p.get("status") == "ACTIVE"]
            online = [p for p in aktiv if p.get("onl")]
            basis = online if any(p.get("onl") is not None for p in aktiv) else aktiv
            if len(basis) < w.MIN_AKTIV:
                print(f"  ⏸ {h}: nur {len(basis)} aktive Produkte — nur melden")
                continue
            ist = w.ist_werte([(w.zu_rappen(p["priceRangeV2"]["minVariantPrice"]["amount"]),
                                w.zu_rappen(p["priceRangeV2"]["maxVariantPrice"]["amount"])) for p in basis])
            treffer = SATZ.findall(w.faq_block(html))
            sae = list(SATZ.finditer(html))
            if len(sae) != 1:
                if not sae:
                    ohne_standard += 1
                    print(f"  ○ {h}: kein Standard-Preissatz — nur der Wächter (manuell)")
                else:
                    print(f"  ○ {h}: {len(sae)} Standard-Sätze — nicht eindeutig, nichts geändert")
                continue
            m = sae[0]
            neu, grenze = neuer_satz(m, ist["ab"], ist["bis"], ist["median"], ist["_mins"])
            alt = m.group(0)
            wort_alt, g_alt = m.group(4), (int(m.group(6)) if m.group(6) else None)
            wort_neu = re.search(r"und (alle|fast alle|die meisten) ", neu).group(1) if "und " in neu and "starten" in neu else None
            geaendert = weicht_ab(m.groups()[:3], ist["ab"], ist["bis"], ist["median"]) or wort_alt != wort_neu or g_alt != grenze
            if not geaendert or neu == alt:
                continue
            print(f"  ✎ {h}\n      alt: {alt}\n      neu: {neu}")
            if not live:
                nachgezogen += 1
                continue
            fd = sperre_nehmen()
            if fd is None:
                print(f"  ⛔ {h}: Sperre nicht frei — später")
                fehler += 1
                continue
            try:
                c = w._abfrage('query($h:String!){collectionByHandle(handle:$h){id descriptionHtml}}', {"h": h})["collectionByHandle"]
                if c["descriptionHtml"].count(alt) != 1:
                    print(f"  ⛔ {h}: alter Satz nicht mehr genau einmal da — nichts geändert")
                    fehler += 1
                    continue
                neu_html = c["descriptionHtml"].replace(alt, neu, 1)
                r = w._abfrage('mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{id} userErrors{field message}}}',
                               {"i": {"id": c["id"], "descriptionHtml": neu_html}})["collectionUpdate"]
                if r["userErrors"]:
                    print(f"  ⛔ {h}: {r['userErrors']}")
                    fehler += 1
                    continue
                rb = w._abfrage('query($h:String!){collectionByHandle(handle:$h){descriptionHtml}}', {"h": h})["collectionByHandle"]["descriptionHtml"]
                if neu not in rb or alt in rb or rb.replace(neu, alt, 1) != c["descriptionHtml"]:
                    print(f"  ⛔ {h}: Rücklesen weicht ab (alter Satz: {alt in rb})")
                    fehler += 1
                    continue
                with open(LEDGER, "a", encoding="utf-8") as f:
                    f.write(f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}\t{h}\t{alt}\t{neu}\n")
                nachgezogen += 1
            finally:
                fd.close()
        except Exception as e:  # noqa: BLE001 — eine Kollektion darf den Lauf nicht beenden
            print(f"  ⛔ {h}: {type(e).__name__} {str(e)[:100]}")
            fehler += 1
    print(f"FAQ-PREISE-NACHZIEHEN ({'LIVE' if live else 'DRY'}): {gepr} geprüft · {nachgezogen} nachgezogen · {ohne_standard} ohne Standard-Satz · {fehler} Fehler")
    return 1 if fehler else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    import faq_preis_wache as w
    extra = []
    if "--handles" in argv:
        extra = argv[argv.index("--handles") + 1].split(",")
        hs = extra
    else:
        hs = w.handles_laden([])
    return lauf(hs, "--live" in argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
