#!/usr/bin/env python3
"""overlay_stau_wache.py — liegt «Promotional overlay on image» unbearbeitet herum? (21.12.2026, Ampel «OVERLAY-STAU»)

ANLASS (gemessen 21.12.): grösste Free-Listings-Blocker-Klasse (17 von 36). google_bild_tausch.py legte 8 Produkte seit
10.–21.12. nur als «variantenbild»/«behalten» ab (Übergabe an google_variantenbild_overlay.py), aber niemand nahm sie auf:
Gemini/Zweitprüfer urteilen dort nicht mehr, die Sichtung (google_overlay_sichtung.py) läuft nur, wenn eine Sitzung sie
startet. Ein Übergabe-Vermerk ohne Abnehmer ist ein stiller Stau.

REGEL: Jedes gemeldete Overlay-Produkt (dropship/_google_feedback_stand.json) ist genau eines von
  gelöst      — Zeile zuschneiden/tauschen in dropship/_google_variantenbild_overlay.tsv ODER Tausch-Art (tausch*, nachgesetzt,
                bereinigt) als LETZTE Zeile in dropship/_google_bild_tausch.tsv; «wartet» = Google hat noch nicht neu gelesen;
  offen mit Grund — Zeile in dropship/_overlay_offen_grund.tsv (Sitzung hat entschieden, nicht zu reparieren);
  liegt       — sonst. Alter = Tage seit der jüngsten Ledger-Zeile (oder seit dem Stand, wenn es keine gibt).
⚠️ wenn ein Fall länger als STAU_TAGE (2) liegt → Sitzung: `python3 automation/google_overlay_sichtung.py boegen` (ohne Handle
nimmt es die ganze Klasse) und den Ablauf im Kopf jenes Skripts. ⚠️ auch, wenn ein gelöster Fall nach WARTE_TAGE (6) noch
gemeldet wird (dann neu sichten).

Liest nur lokale Dateien, kein Netz, schreibt nichts.
  python3 automation/overlay_stau_wache.py            Ampelzeile (+ Liste mit --liste)
  python3 automation/overlay_stau_wache.py --selbsttest   Kanarien inkl. Gegenprobe auf einer Kopie an anderem Pfad
"""
import datetime as dt, json, os, shutil, sys, tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KLASSE = "Promotional overlay on image"
STAU_TAGE, WARTE_TAGE = 2, 6
TAUSCH_ARTEN = ("tausch", "tausch-g", "tausch-q", "tausch-u", "tausch-m", "nachgesetzt", "bereinigt")


def _tsv(pfad):
    try:
        with open(pfad, encoding="utf-8") as f:
            return [l.rstrip("\n").split("\t") for l in f if l.strip() and not l.startswith("#")]
    except OSError:
        return []


def _tag(s):
    try:
        return dt.date.fromisoformat(s[:10])
    except (ValueError, TypeError):
        return None


def bewerten(basis, heute=None):
    """→ dict handle → (zustand, alter_tage, quelle). zustand ∈ gelöst | wartet-lange | offen-grund | liegt."""
    stand = json.load(open(os.path.join(basis, "dropship", "_google_feedback_stand.json"), encoding="utf-8"))
    handles = (stand.get("handles") or {}).get(KLASSE) or []
    heute = heute or _tag(stand.get("stand")) or dt.date.today()
    vgo = {}
    for z in _tsv(os.path.join(basis, "dropship", "_google_variantenbild_overlay.tsv")):
        if len(z) > 3 and z[3] in ("zuschneiden", "tauschen") and _tag(z[0]):
            vgo[z[1]] = max(vgo.get(z[1], _tag(z[0])), _tag(z[0]))
    bt_letzt = {}
    for z in _tsv(os.path.join(basis, "dropship", "_google_bild_tausch.tsv")):
        if len(z) > 2 and _tag(z[1]):
            bt_letzt[z[0]] = (z[2], _tag(z[1]))
    grund = {z[0]: z[2] if len(z) > 2 else "" for z in _tsv(os.path.join(basis, "dropship", "_overlay_offen_grund.tsv"))}
    aus = {}
    for h in handles:
        geloest = vgo.get(h)
        art, d_bt = bt_letzt.get(h, ("", None))
        if art in TAUSCH_ARTEN:
            geloest = max(geloest, d_bt) if geloest else d_bt
        if geloest:
            alter = (heute - geloest).days
            aus[h] = ("wartet-lange" if alter > WARTE_TAGE else "gelöst", alter, "Ledger")
        elif h in grund:
            aus[h] = ("offen-grund", 0, grund[h])
        else:
            aus[h] = ("liegt", (heute - d_bt).days if d_bt else 0, art or "kein Ledger")
    return aus


def zeile(aus):
    n = len(aus)
    z = lambda k: [h for h, v in aus.items() if v[0] == k]
    liegt = z("liegt"); alt = [h for h in liegt if aus[h][1] > STAU_TAGE]; lange = z("wartet-lange")
    warn = "⚠️ " if alt or lange else ""
    s = (f"{warn}OVERLAY-STAU: {n} gemeldet · {len(z('gelöst')) + len(lange)} gelöst ({len(lange)} > {WARTE_TAGE} T noch gemeldet) · "
         f"{len(z('offen-grund'))} offen mit Grund · {len(liegt)} liegen ({len(alt)} > {STAU_TAGE} T)")
    if alt or lange:
        s += " → google_overlay_sichtung.py boegen"
    return s


def selbsttest():
    f = n = 0

    def soll(x, y, t):
        nonlocal f, n
        n += 1
        if x != y:
            f += 1
            print(f"FALSCH {t}: {x!r} ≠ {y!r}")

    tmp = tempfile.mkdtemp(prefix="overlay_stau_")
    try:
        os.makedirs(os.path.join(tmp, "dropship"))
        w = lambda name, txt: open(os.path.join(tmp, "dropship", name), "w", encoding="utf-8").write(txt)
        w("_google_feedback_stand.json", json.dumps({"stand": "2026-12-21T07:29Z", "handles": {KLASSE: ["a", "b", "c", "d", "e", "f"]}}))
        w("_google_variantenbild_overlay.tsv", "2026-12-20\ta\t1\tzuschneiden\tx\ty\tv\tm\tn\n2026-12-01\te\t1\tzuschneiden\tx\ty\tv\tm\tn\n"
                                               "2026-12-20\tf\t1\tbegonnen-zuschneiden\tx\ty\tv\tm\tn\n")
        w("_google_bild_tausch.tsv", "b\t2026-12-10\tvariantenbild\tx\t\tg\nc\t2026-12-20\ttausch-m\tx\ty\tg\nd\t2026-12-10\tvariantenbild\tx\t\tg\n"
                                     "f\t2026-12-20\tbehalten\tx\t\tg\n")
        w("_overlay_offen_grund.tsv", "# kopf\nd\t2026-12-17\tFehlurteil\n")
        a = bewerten(tmp)
        soll(a["a"][0], "gelöst", "Zuschnitt-Zeile = gelöst")
        soll(a["b"][:2], ("liegt", 11), "nur «variantenbild» = liegt, Alter 11")
        soll(a["c"][0], "gelöst", "tausch-m als letzte Bildtausch-Zeile = gelöst")
        soll(a["d"][0], "offen-grund", "Grund-Tabelle = offen mit Grund")
        soll(a["e"][0], "wartet-lange", "Lösung 20 T alt und noch gemeldet")
        soll(a["f"][0], "liegt", "begonnen-zuschneiden zählt NICHT als gelöst")
        soll(zeile(a).startswith("⚠️ OVERLAY-STAU: 6 gemeldet"), True, "Ampel warnt")
        # Gegenprobe: dieselbe Kopie, Stau behoben → keine Warnung
        w("_google_variantenbild_overlay.tsv", "2026-12-20\ta\t1\tzuschneiden\tx\ty\tv\tm\tn\n2026-12-20\tb\t1\tzuschneiden\tx\ty\tv\tm\tn\n"
                                               "2026-12-20\te\t1\ttauschen\tx\ty\tv\tm\tn\n2026-12-20\tf\t1\tzuschneiden\tx\ty\tv\tm\tn\n")
        b = bewerten(tmp)
        soll([v[0] for v in b.values()].count("liegt"), 0, "Gegenprobe: nach Bearbeitung liegt nichts")
        soll(zeile(b).startswith("OVERLAY-STAU"), True, "Gegenprobe: keine Warnung")
        # Kopie an anderem Pfad liefert dasselbe Urteil (kein fester Pfad im Code)
        tmp2 = tmp + "_kopie"
        shutil.copytree(tmp, tmp2)
        soll(bewerten(tmp2), b, "Kopie an anderem Pfad: gleiches Urteil")
        shutil.rmtree(tmp2, ignore_errors=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"SELBSTTEST {'OK' if not f else 'FEHLER'}: {n - f}/{n}")
    return 1 if f else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    aus = bewerten(REPO)
    if "--liste" in sys.argv:
        for h, (z, a, q) in sorted(aus.items(), key=lambda x: x[1][0]):
            print(f"{z:13} {a:3} T  {h[:60]:60} {q[:60]}")
    print(zeile(aus))
