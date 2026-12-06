#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""autopilot_takt.py — die EINE Quelle für den Takt der Reel-Kanäle: die Vorgaben in automation/social_autopilot.sh (03.12.2026).

ANLASS (GEMESSEN 03.12.2026 12:00 UTC): drei Stellen führten den Takt von Hand mit — REEL-KADENZ (reel_kadenz_wache.py: IG/FB 8 h · TikTok 8 h · YouTube 12 h),
CLAUDE.md («TikTok 8 h, YouTube 12 h») und der Routinen-Text («Reel 8 h / TikTok 8 h»). Der Autopilot selbst postet seit dem 06.10. (Betreiber «Pinterest zurück,
frei werdende Posts auf TikTok am Abend») TikTok alle 6 h und seit dem 13.10. (Betreiber «youtube sind super, pushe mehr») IG/FB-Reels alle 12 h und YouTube alle 8 h:
Soll 2 + 4 + 3 = 9 Posts je Tag, nicht 8. Die Wache schwelte darum für IG/FB zu früh (12 h statt 18 h) und für TikTok zu spät (12 h statt 9 h).
Die Wahrheit steht in den Vorgaben `NAME=${NAME:-Sekunden}` von social_autopilot.sh; dieses Modul liest sie, statt sie ein viertes Mal abzuschreiben.

  import autopilot_takt;  autopilot_takt.takt_stunden()  → {'instagram': 12, 'tiktok': 6, 'youtube': 8}   («instagram» = Instagram UND Facebook, ein Poster)
  python3 automation/autopilot_takt.py            → Takt, Quelle und Posts je Tag
  python3 automation/autopilot_takt.py --test     → Kanarienvögel (Parser, Umgebungsvorrang, Rückfall)

Umgebungsvariablen (REEL_ABSTAND, TIKTOK_ABSTAND, YOUTUBE_ABSTAND) gewinnen wie im Skript, soweit der AUFRUFER sie gesetzt hat; der Autopilot-Prozess selbst
kann sie anders tragen — die Datei ist die Vorgabe, nicht eine Messung seines Laufs. Unlesbar oder nicht parsebar → STANDARD_H (Stand 03.12.2026) und `quelle()` sagt es.
"""
import math
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
AUTOPILOT = os.path.join(HIER, "social_autopilot.sh")
NAMEN = {"instagram": "REEL_ABSTAND", "tiktok": "TIKTOK_ABSTAND", "youtube": "YOUTUBE_ABSTAND"}
STANDARD_H = {"instagram": 12, "tiktok": 6, "youtube": 8}   # nur Rückfall (Stand 03.12.2026); die Datei gewinnt


def _stunden(sek):
    h = int(sek) / 3600
    return int(h) if h == int(h) else round(h, 2)


def vorgaben(pfad=AUTOPILOT):
    """{kanal: Sekunden} aus `NAME=${NAME:-123}` am Zeilenanfang; fehlende Namen fehlen im Ergebnis."""
    try:
        text = open(pfad, encoding="utf-8").read()
    except OSError:
        return {}
    aus = {}
    for kanal, name in NAMEN.items():
        m = re.search(r"^%s=\$\{%s:-(\d+)\}" % (name, name), text, re.M)
        if m and int(m.group(1)) > 0:
            aus[kanal] = int(m.group(1))
    return aus


def vorgabe_sekunden(name, pfad=AUTOPILOT):
    """Sekunden aus EINER Vorgabe `NAME=${NAME:-123}` von social_autopilot.sh (None, wenn Datei/Zeile fehlt) — für Format-Takte ausserhalb der Reel-Kanäle
    (06.12.2026: KARUSSELL_ABSTAND für karussell_takt_wache.py), ohne `NAMEN`/`takt_stunden()` der Reel-Kanäle zu verändern."""
    try:
        text = open(pfad, encoding="utf-8").read()
    except OSError:
        return None
    m = re.search(r"^%s=\$\{%s:-(\d+)\}" % (re.escape(name), re.escape(name)), text, re.M)
    return int(m.group(1)) if m and int(m.group(1)) > 0 else None


def takt_stunden(pfad=AUTOPILOT, env=None):
    """{kanal: Stunden}: ENV des Aufrufers > Vorgabe in der Datei > STANDARD_H."""
    env = os.environ if env is None else env
    datei = vorgaben(pfad)
    ergebnis = {}
    for kanal, name in NAMEN.items():
        sek = None
        if str(env.get(name, "")).isdigit() and int(env[name]) > 0:
            sek = int(env[name])
        elif kanal in datei:
            sek = datei[kanal]
        ergebnis[kanal] = _stunden(sek) if sek else STANDARD_H[kanal]
    return ergebnis


def quelle(pfad=AUTOPILOT):
    """'Datei' wenn alle drei Vorgaben gelesen wurden, sonst Text mit dem, was fehlt (dann gilt dort STANDARD_H)."""
    fehlt = [k for k in NAMEN if k not in vorgaben(pfad)]
    return "Datei" if not fehlt else "Rückfall für " + "/".join(fehlt)


def posts_je_tag(takt=None):
    t = takt or takt_stunden()
    return {k: math.ceil(24 / h) for k, h in t.items()}


def test():
    import tempfile
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {ist!r} ≠ {soll!r}")
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "a.sh")
        open(p, "w").write("BILD_ABSTAND=${BILD_ABSTAND:-21600}      # 6 h\nREEL_ABSTAND=${REEL_ABSTAND:-43200}      # 12 h\n"
                           "TIKTOK_ABSTAND=${TIKTOK_ABSTAND:-21600}   # 6 h\n  # YOUTUBE_ABSTAND=${YOUTUBE_ABSTAND:-1}   (eingerückt = Kommentar/Beispiel)\n"
                           "YOUTUBE_ABSTAND=${YOUTUBE_ABSTAND:-28800} # 8 h\n")
        gleich("Vorgaben gelesen", vorgaben(p), {"instagram": 43200, "tiktok": 21600, "youtube": 28800})
        gleich("Stunden", takt_stunden(p, {}), {"instagram": 12, "tiktok": 6, "youtube": 8})
        gleich("ENV gewinnt", takt_stunden(p, {"TIKTOK_ABSTAND": "10800"})["tiktok"], 3)
        gleich("ENV Unsinn wird ignoriert", takt_stunden(p, {"TIKTOK_ABSTAND": "abc"})["tiktok"], 6)
        gleich("ENV 0 wird ignoriert", takt_stunden(p, {"TIKTOK_ABSTAND": "0"})["tiktok"], 6)
        gleich("Quelle Datei", quelle(p), "Datei")
        gleich("Posts je Tag", posts_je_tag(takt_stunden(p, {})), {"instagram": 2, "tiktok": 4, "youtube": 3})
        q = os.path.join(d, "b.sh")
        open(q, "w").write("TIKTOK_ABSTAND=${TIKTOK_ABSTAND:-21600}\n")
        gleich("Teil fehlt → Rückfall nur dort", takt_stunden(q, {}), {"instagram": 12, "tiktok": 6, "youtube": 8})
        gleich("Quelle nennt das Fehlende", quelle(q), "Rückfall für instagram/youtube")
        gleich("Datei fehlt", takt_stunden(os.path.join(d, "nichts.sh"), {}), STANDARD_H)
        r = os.path.join(d, "c.sh")
        open(r, "w").write("REEL_ABSTAND=${REEL_ABSTAND:-5400}\n")
        gleich("halbe Stunden bleiben genau", takt_stunden(r, {})["instagram"], 1.5)
        s = os.path.join(d, "d.sh")
        open(s, "w").write("KARUSSELL_ABSTAND=${KARUSSELL_ABSTAND:-86400}   # 24 h\n  # KARUSSELL_ABSTAND=${KARUSSELL_ABSTAND:-1}   (eingerückt = Kommentar)\nNULL_ABSTAND=${NULL_ABSTAND:-0}\n")
        gleich("vorgabe_sekunden liest EINE Vorgabe", vorgabe_sekunden("KARUSSELL_ABSTAND", s), 86400)
        gleich("vorgabe_sekunden: Null gilt nicht", vorgabe_sekunden("NULL_ABSTAND", s), None)
        gleich("vorgabe_sekunden: fehlende Zeile", vorgabe_sekunden("GIBT_ES_NICHT", s), None)
        gleich("vorgabe_sekunden: fehlende Datei", vorgabe_sekunden("KARUSSELL_ABSTAND", os.path.join(d, "nichts.sh")), None)
        gleich("vorgabe_sekunden: Namen sind Literale (kein Regex-Treffer auf '.')", vorgabe_sekunden("KARUSSELL.ABSTAND", s), None)
    # die echte Datei muss alle drei Vorgaben tragen (sonst liest ein Umbau des Autopiloten still den Rückfall)
    gleich("echte Datei: alle drei Vorgaben", quelle(), "Datei")
    gleich("echte Datei: KARUSSELL_ABSTAND vorhanden", bool(vorgabe_sekunden("KARUSSELL_ABSTAND")), True)
    print("TEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"BESTANDEN ({n[0]} Prüfungen)"))
    return 1 if f else 0


if __name__ == "__main__":
    if "--test" in sys.argv:
        sys.exit(test())
    t = takt_stunden()
    print("Takt (Stunden): " + " · ".join(f"{k} {v}" for k, v in t.items()) + f" · Quelle: {quelle()} · Posts je Tag: {sum(posts_je_tag(t).values())} (" +
          " + ".join(str(v) for v in posts_je_tag(t).values()) + ")")
