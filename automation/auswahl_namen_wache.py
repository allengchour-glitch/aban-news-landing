#!/usr/bin/env python3
"""auswahl_namen_wache.py — wie viele Artikel zeigen in der Auswahl noch Namen, die niemand versteht? (28.12.2026)

ANLASS (gemessen 28.12.2026): 1'305 aktive Artikel trugen englische Lieferantenwörter in Farbe, Grösse oder Ausführung («Offwhite Thickened Bule»), 237 Uhren wörtlich übersetztes
Lieferantenchinesisch («Gold Nudeln», «Schwarz Gürtel», «Weiss X Weiss X G»). Beides hat die Sitzung mit Blick auf Bild und Artikel berichtigt; ein Wörterbuch kann es nicht (gleiches Wort,
andere Ware). Neue Importe bringen beides wieder, darum zählt diese Zeile täglich und nennt den Weg:
  englische Namen  → Workflow auswahl-englisch  (Stapel: automation/auswahl_englisch.py stapel 440)
  Uhren            → Workflow uhren-auswahl     (Stapel und Bildbogen: ARBEIT=<Ordner> python3 dropship/auswahl-etiketten-2812/uhren_bau.py 1)
Liest nur den Tagesexport /tmp/anschluss_katalog.jsonl, schreibt nie in den Shop.
  python3 automation/auswahl_namen_wache.py [--liste | --zeile | --selbsttest]      Exit 0 ruhig, 1 ⚠️, 2 unklar; --zeile immer 0 (Ampel in engine_keepalive.sh)
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
EXPORT = os.environ.get("EXPORT", "/tmp/anschluss_katalog.jsonl")
AB_ENGLISCH, AB_UHR = 80, 15                     # darunter lohnt sich kein Übersetzungslauf
UHR = re.compile(r"uhr(?!werk|enarmb|enbox|enhalter|enst|enroll|enbew)|chronograph", re.I)
KEINE = re.compile(r"uhrarmband|armband für|wanduhr|wecker|tischuhr|standuhr|smartwatch|spieluhr", re.I)
XYZ = re.compile(r"[A-Za-zäöüé]+ ?[xX×] ?[A-Za-zäöüé]+ ?[xX×] ?[A-Za-zäöüé ]+")
BAD = re.compile(r"\bNadel\b|Dornschliess|Rotstrick|\bGramm?s?\b|\bG\b|\bKex?\b|Room ?Gold|\bShell\b|[Oo]berfl(?:ä|a)che|Nood|Nudel|Pasta|\bMehl\b|\bSurface\b|\bGesicht|gesichtig|[Gg]ürtel(?!schnalle)|\bBelt\b|belt\b|steel\b|\bSchale\b|\bHülle\b|\bCase\b|\bKreis\b|\bHaut\b|Gefäss|\bSegel\b|\bDis[ck]\b|\bTeller\b|\bPlatte\b|platte\b|Schuppen|Fläche\b|\bBoden\b|Stahl Stahl|[Ll]etter\b|\bStrick\b|\bWatch\b|Meteorite|Breath|Greenst|\bs$|\bst$|Intermetall|Meijin|Jian Jin|Bohrfl|\bZhu\b|\bRing\b|Zeichen\b|Mittelgold|Streak|Farblos|Farbige blaue|Hongjin|Platin\b|Streifen$|leicht$|hohl$|Vorderseite|\bFront|Akupunktur",0)


def uhr_unlesbar(titel, werte):
    """→ Werte, die auf einer Armbanduhr wörtlich übersetztes Lieferantenchinesisch sind."""
    if not UHR.search(titel or "") or KEINE.search(titel or ""):
        return []
    return [w for w in werte if BAD.search(w) or (XYZ.fullmatch(w) and not re.fullmatch(r"[XSMLx×/ -]+", w))]


def messen():
    from auswahl_englisch import REGEL, artikel
    ENG = list(artikel()); UHREN = []
    for l in open(EXPORT, encoding="utf-8"):
        if "uhr" not in l.lower() and "chrono" not in l.lower():
            continue
        d = json.loads(l)
        if d.get("status", "ACTIVE") != "ACTIVE":
            continue
        i = d["id"].split("/")[-1]; ruhe = REGEL["lassen"].get(i, ())
        for o in d.get("options") or []:
            x = [w for w in uhr_unlesbar(d["title"], o.get("values") or [v["name"] for v in o.get("optionValues", [])]) if w not in ruhe]
            if x:
                UHREN.append((i, d["title"], x)); break
    return ENG, UHREN


def urteil(eng, uhren, alter_h):
    if alter_h > 60:
        return 2, f"AUSWAHL-NAMEN: unklar (Export {alter_h:.0f} h alt)"
    t = f"{eng} Artikel mit englischen Namen, {uhren} Uhren mit unlesbaren"
    if eng < AB_ENGLISCH and uhren < AB_UHR:
        return 0, "AUSWAHL-NAMEN: " + t
    return 1, f"AUSWAHL-NAMEN: ⚠️ {t} → " + " + ".join([w for w, j in (("Workflow auswahl-englisch", eng >= AB_ENGLISCH), ("Workflow uhren-auswahl", uhren >= AB_UHR)) if j])


def selbsttest():
    F = []
    def ok(n, ist, soll):
        if ist != soll: F.append(f"{n}: {ist!r} statt {soll!r}")
    ok("Uhr", uhr_unlesbar("Herren-Quarzuhr", ["Gold Nudeln", "Schwarz Gürtel", "Weiss X Weiss X G", "Schwarz", "Silber, Zifferblatt Blau"]), ["Gold Nudeln", "Schwarz Gürtel", "Weiss X Weiss X G"])
    ok("Gürtelschnalle ist deutsch", uhr_unlesbar("Herrenuhr", ["Gürtelschnalle Gold"]), [])
    ok("Grösse ist keine Farbe", uhr_unlesbar("Herrenuhr", ["XL x L x M"]), [])
    ok("keine Armbanduhr", [uhr_unlesbar(t, ["Schwarz Gürtel", "Gold Nudeln"]) for t in ("Ledergürtel", "Wanduhr", "Armband für Apple Watch, passt zur Uhr", "Uhrenbox")], [[]] * 4)
    ok("ruhig", urteil(AB_ENGLISCH - 1, AB_UHR - 1, 1)[0], 0)
    ok("englisch", urteil(AB_ENGLISCH, 0, 1), (1, f"AUSWAHL-NAMEN: ⚠️ {AB_ENGLISCH} Artikel mit englischen Namen, 0 Uhren mit unlesbaren → Workflow auswahl-englisch"))
    ok("Uhren", urteil(0, AB_UHR, 1)[1][-22:], "Workflow uhren-auswahl")
    ok("beide", urteil(999, 999, 1)[1].count("Workflow"), 2)
    ok("alter Export ist kein Befund", urteil(0, 0, 61)[0], 2)
    print("AUSWAHL-NAMEN Selbsttest:", "OK (9)" if not F else "FEHLER\n  " + "\n  ".join(F)); return 1 if F else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    try:
        E, U = messen(); code, zeile = urteil(len({z[0] for z in E}), len(U), (time.time() - os.path.getmtime(EXPORT)) / 3600)
        if "--liste" in sys.argv:
            for z in E: print("englisch", z[0], z[1][:50], "|", z[2], "|", z[4][:8])
            for z in U: print("uhr     ", z[0], z[1][:50], "|", z[2][:8])
    except Exception as e:  # noqa: BLE001 — eine Ampel darf nie den Aufseher stoppen
        code, zeile = 2, f"AUSWAHL-NAMEN: unklar ({type(e).__name__})"
    print(zeile); sys.exit(0 if "--zeile" in sys.argv else code)
