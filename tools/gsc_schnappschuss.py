#!/usr/bin/env python3
"""gsc_schnappschuss.py — Search-Console-Seiten (OpenSEO) → dropship/_gsc_seiten.json (13.10.2026).

Search Console ist hier nur über den OpenSEO-Konnektor einer Claude-Sitzung lesbar (kein Schlüssel im Container).
Die Verbesserungsrunde ruft einmal täglich (0 Credits)
    mcp OpenSEO get_search_console_performance  projectId 443c940c-93c9-4feb-9d0c-1e4d1d88c6cf,
    dimensions ["page"], dateRange last_28_days, rowLimit 1000,
    filters [{dimension:"page", operator:"contains", expression:"/products/"}],  startRow 0
auf — und solange die Antwort hasMore=true meldet, erneut mit startRow 1000, 2000 … Jede Antwort landet als Datei
(der Harness legt grosse Antworten selbst ab); dieses Skript führt ALLE Seiten zusammen:

    python3 tools/gsc_schnappschuss.py <antwort_0.json> [<antwort_1000.json> …]
    python3 tools/gsc_schnappschuss.py --selbsttest

Prüfung 13.10. (Workflow wf_1c367cd7-abd, Befund bestätigt): die erste Fassung nahm EINE Datei und brach bei hasMore ab
— schon nach 7 Datentagen waren es 912 Seiten, ab ~1'000 wäre der Schnappschuss täglich gescheitert und der GSC-Teil von
tote_landeseiten.py nach 3 Tagen blind geworden. Abschneiden wäre falsch: hinter den Klick-Seiten sortiert GSC beliebig.
Jetzt: mehrere Dateien, gleiches Fenster (startDate/endDate) Pflicht, nur die LETZTE darf hasMore=false melden, Seiten
werden nach URL zusammengeführt. Der Filter «/products/» hält die Zahl klein (tote_landeseiten liest nur Produktseiten).
Daten gibt es erst ab 04.10.2026 — «tage» zählt nur Tage mit Daten.

04.12.2026 — DIE LETZTE, KLEINE SEITE: Der Harness legt nur Antworten über der Grössengrenze als Datei ab; die letzte Seite
(z. B. 122 Zeilen) kommt INLINE und lässt sich dem Skript nicht übergeben (Handarbeit, sechs Aufrufe). Jetzt: dieselbe Abfrage
ab startRow = Summe − 1000 wiederholen (wird gross, also Datei), die Dateien mit ihrem startRow aufrufen — die Überlappung
wird vorn abgeschnitten, nichts zählt doppelt — und die Summe (startRow + rowCount der Inline-Antwort) als --ende nennen,
weil der Konnektor bei rowCount == rowLimit hasMore=true meldet, auch wenn danach nichts mehr kommt:

    python3 tools/gsc_schnappschuss.py a.txt b.txt c.txt d.txt@2122 --ende=3122
"""
import datetime as dt, json, os, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZIEL = os.path.join(REPO, "dropship", "_gsc_seiten.json")
ERSTER_DATENTAG = dt.date(2026, 10, 4)


def lies(pfad):
    d = json.load(open(pfad, encoding="utf-8"))
    # Der Harness legt Antworten teils als [{"type":"text","text":"{…}"}] ab
    if isinstance(d, list) and d and isinstance(d[0], dict) and "text" in d[0]:
        d = json.loads(d[0]["text"])
    return d


def arg_zerlegen(arg):
    """'datei' oder 'datei@startRow' → (pfad, startRow|None). Die abgelegte Antwort kennt ihr startRow nicht — es wird mitgegeben."""
    if "@" in arg:
        pfad, s = arg.rsplit("@", 1)
        if s.isdigit():
            return pfad, int(s)
    return arg, None


def zusammenfuehren(antworten, starts=None, ende=None):
    """→ (fenster(start, ende), zeilen) oder wirft ValueError mit Grund.

    starts[i] = startRow, ab dem Antwort i geladen wurde (None = lückenlos im Anschluss an die vorige). Überlappende Zeilen
    zählen NICHT doppelt (sie werden vorn abgeschnitten), eine Lücke ist ein Fehler. ende = Zeilen insgesamt (startRow + rowCount
    der letzten Inline-Antwort mit hasMore=false) — dann darf die letzte Datei hasMore=true melden: der Konnektor meldet true,
    sobald rowCount == rowLimit, auch wenn danach nichts mehr kommt (gemessen 04.12.2026: Zeilen 2122–3121 von 3122)."""
    if not antworten:
        raise ValueError("keine Antwort")
    starts = list(starts) if starts else [None] * len(antworten)
    if len(starts) != len(antworten):
        raise ValueError("starts passt nicht zu den Antworten")
    fenster = set()
    bisher = 0
    neue = []   # je Antwort die Zeilen OHNE Überlappung
    for i, d in enumerate(antworten):
        if not d.get("ok") or "rows" not in d:
            raise ValueError(f"Antwort {i + 1}: ohne rows/ok")
        fenster.add((d.get("startDate"), d.get("endDate")))
        letzte = i == len(antworten) - 1
        if not d.get("hasMore") and not letzte:
            raise ValueError(f"Antwort {i + 1} meldet hasMore=false, danach kommen noch {len(antworten) - i - 1} — Reihenfolge?")
        start = bisher if starts[i] is None else starts[i]
        if start > bisher:
            raise ValueError(f"Antwort {i + 1} beginnt bei Zeile {start}, davor fehlen {start - bisher} Zeilen — Lücke")
        weg = bisher - start
        if weg > len(d["rows"]):
            raise ValueError(f"Antwort {i + 1} (ab Zeile {start}) endet vor Zeile {bisher} — nichts Neues")
        neue.append(d["rows"][weg:])
        bisher += len(d["rows"]) - weg
    if antworten[-1].get("hasMore") and ende is None:
        raise ValueError(f"Antwort {len(antworten)} (letzte) meldet hasMore=true — startRow {bisher} nachladen")
    if ende is not None and bisher != ende:
        raise ValueError(f"{bisher} Zeilen gesammelt, ende={ende} erwartet")
    if len(fenster) != 1:
        raise ValueError(f"verschiedene Zeitfenster: {sorted(fenster)}")
    seiten = {}
    for rows in neue:
        for r in rows:
            page = (r.get("keys") or [r.get("page")])[0]
            if not page:
                continue
            k, i, _ = seiten.get(page, (0, 0, 0))
            pos = r.get("position") or 0
            seiten[page] = (k + (r.get("clicks") or 0), i + (r.get("impressions") or 0), pos)
    zeilen = [{"page": p, "clicks": k, "impressions": i, "position": round(pos, 1)} for p, (k, i, pos) in seiten.items()]
    return fenster.pop(), zeilen


def selbsttest():
    a = {"ok": True, "startDate": "2026-09-13", "endDate": "2026-10-10", "hasMore": True,
         "rows": [{"keys": ["https://luxestyle.ch/products/a"], "clicks": 2, "impressions": 10, "position": 5.0}]}
    b = {"ok": True, "startDate": "2026-09-13", "endDate": "2026-10-10", "hasMore": False,
         "rows": [{"keys": ["https://luxestyle.ch/products/b"], "clicks": 0, "impressions": 4, "position": 30.0}]}
    c = dict(b, startDate="2026-09-14")

    def row(n, k, i):
        return {"keys": [f"https://luxestyle.ch/products/{n}"], "clicks": k, "impressions": i, "position": 10.0}

    def ant(rows, mehr):
        return {"ok": True, "startDate": "2026-09-13", "endDate": "2026-10-10", "hasMore": mehr, "rows": rows}

    p = [row("p0", 1, 10), row("p1", 2, 20), row("p2", 3, 30), row("p3", 4, 40)]
    ueber = [ant(p[:2], True), ant(p[1:], True)]   # zweite Datei ab Zeile 1, meldet (wie der Konnektor) hasMore=true
    faelle = [
        ("zwei Seiten", [a, b], {}, 2),
        ("letzte hasMore", [a], {}, "hasMore=true"),
        ("Reihenfolge", [b, a], {}, "Reihenfolge"),
        ("Fenster", [a, c], {}, "Zeitfenster"),
        ("leer", [], {}, "keine Antwort"),
        ("eine Seite", [b], {}, 1),
        # 04.12.2026: die letzte, kleine Seite kommt inline (keine Datei) → ersatzweise eine grosse Abfrage ab startRow Summe − 1000
        ("Überlappung", ueber, {"starts": [None, 1], "ende": 4}, 4),
        ("Überlappung ohne ende", ueber, {"starts": [None, 1]}, "hasMore=true"),
        ("Lücke", [ant(p[:2], True), ant(p[3:], False)], {"starts": [None, 3]}, "Lücke"),
        ("ende passt nicht", ueber, {"starts": [None, 1], "ende": 5}, "ende=5"),
        ("Antwort liegt davor", [ant(p[:3], True), ant(p[:1], False)], {"starts": [None, 0]}, "endet vor"),
        ("starts falsch lang", [a, b], {"starts": [None]}, "passt nicht"),
    ]
    fehler = 0
    for name, eingabe, kw, soll in faelle:
        try:
            _, z = zusammenfuehren(eingabe, **kw)
            ist = len(z)
        except ValueError as e:
            ist = str(e)
        ok = ist == soll if isinstance(soll, int) else (isinstance(ist, str) and soll in ist)
        fehler += not ok
        print(f"  {'✓' if ok else '✗'} {name}: {ist}")
    _, z = zusammenfuehren(ueber, starts=[None, 1], ende=4)   # keine Doppelzählung der überlappenden Zeile p1
    summen = (sum(r["clicks"] for r in z), sum(r["impressions"] for r in z))
    ok = summen == (10, 100)
    fehler += not ok
    print(f"  {'✓' if ok else '✗'} Überlappung zählt nicht doppelt: Klicks/Impr. {summen}")
    for arg, soll in (("x/a.txt", ("x/a.txt", None)), ("x/a.txt@2122", ("x/a.txt", 2122)), ("x@y/a.txt", ("x@y/a.txt", None))):
        ok = arg_zerlegen(arg) == soll
        fehler += not ok
        print(f"  {'✓' if ok else '✗'} Argument {arg}: {arg_zerlegen(arg)}")
    print(f"SELBSTTEST {'OK' if not fehler else f'{fehler} FEHLER'}")
    return fehler == 0


def faellig_zeile(max_h=20):
    """19.10.2026: --faellig — Zeile für den Keepalive (die 4-h-Routine liest sie). Search Console ist nur über den OpenSEO-Konnektor einer
    Sitzung lesbar; ohne diese Zeile stand die Pflicht nirgends (Schnappschuss 13.10., Ampel «GSC-TOT 5 T alt»). Exit 0 = fällig."""
    try:
        h = (dt.datetime.utcnow() - dt.datetime.strptime(json.load(open(ZIEL, encoding="utf-8"))["stand"], "%Y-%m-%dT%H:%MZ")).total_seconds() / 3600
    except Exception:  # noqa: BLE001
        h = 999
    if h < max_h:
        return 1
    print(f"⚠️ SESSION-AUFGABE GSC-Schnappschuss ({int(h)} h alt): OpenSEO get_search_console_performance projectId "
          "443c940c-93c9-4feb-9d0c-1e4d1d88c6cf, dimensions [page], dateRange last_28_days, rowLimit 1000, "
          "Filter page contains /products/, startRow 0/1000/… solange hasMore → python3 tools/gsc_schnappschuss.py <Antworten>; "
          "kam die letzte, kleine Seite INLINE (keine Datei): dieselbe Abfrage ab startRow = Summe − 1000 (gross → Datei) und "
          "<Dateien> <letzte>@<startRow> --ende=<Summe> übergeben")
    return 0


def main():
    if "--selbsttest" in sys.argv:
        return 0 if selbsttest() else 1
    if "--faellig" in sys.argv:
        faellig_zeile()
        return 0
    dateien = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not dateien:
        print(__doc__); return 2
    ende = None
    for a in sys.argv[1:]:
        if a.startswith("--ende="):
            try:
                ende = int(a.split("=", 1)[1])
            except ValueError:
                print(f"⚠️ kein Schnappschuss: {a} ist keine Zahl"); return 2
    paare = [arg_zerlegen(a) for a in dateien]
    try:
        (von, bis), zeilen = zusammenfuehren([lies(p) for p, _ in paare], [s for _, s in paare], ende)
    except ValueError as e:
        print(f"⚠️ kein Schnappschuss: {e}"); return 1
    start = max(dt.date.fromisoformat(von), ERSTER_DATENTAG)
    tage = (dt.date.fromisoformat(bis) - start).days + 1
    out = {"stand": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "von": str(start), "bis": bis,
           "tage": tage, "quelle": f"OpenSEO get_search_console_performance [page] last_28_days, {len(dateien)} Seite(n)",
           "zeilen": zeilen}
    json.dump(out, open(ZIEL, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"FERTIG: {len(zeilen)} Seiten aus {len(dateien)} Antwort(en), {tage} Tage Daten → {os.path.relpath(ZIEL, REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
