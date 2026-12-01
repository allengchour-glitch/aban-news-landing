#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""social_formate.py — welche Social-Formate sind AUS? (Betreiber 01.12.2026, Gegenstück zu automation/lib/social_formate.mjs)

«keine Bild-Beiträge und keine Bild-Storys mehr, nur Videos … auch gute Karussells sind in Ordnung, oder Karussell mit verschiedenen
Produkten» → dropship/_social_formate_aus.txt (eine Zeile je Format: «bild», «story_bild»; «#» = Kommentar; Kopfzeile «# seit <ISO-UTC>»).
Datei fehlt = alles an. Test-Umleitung: SOCIAL_FORMATE_DATEI.

  python3 automation/social_formate.py            # zeigt die ausgeschalteten Formate
  python3 automation/social_formate.py --selbsttest
"""
import os
import re
import sys
import tempfile
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
STANDARD = os.path.join(os.path.dirname(HIER), "dropship", "_social_formate_aus.txt")

# Planer-Format (automation/data/vorlauf_regeln.json) → Name in der Regeldatei
PLANER_NAME = {"bild": "bild", "story": "story_bild"}


def _roh(datei=None):
    try:
        with open(datei or os.environ.get("SOCIAL_FORMATE_DATEI") or STANDARD, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def formate_aus(datei=None):
    return {z.strip().lower() for z in _roh(datei).splitlines() if z.strip() and not z.strip().startswith("#")}


def format_aus(name, datei=None):
    return str(name).strip().lower() in formate_aus(datei)


def planer_format_aus(planer_format, datei=None):
    """Vorlauf-Planer-Format («bild», «story», …) → ist es aus?"""
    return PLANER_NAME.get(planer_format, "\0") in formate_aus(datei)


def seit(datei=None):
    """Zeitpunkt aus der Kopfzeile «# seit 2026-12-01T16:35:00Z» (aware UTC) oder None."""
    m = re.search(r"^#\s*seit\s+(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?Z?)", _roh(datei), re.M)
    if not m:
        return None
    s = m.group(1).rstrip("Z")
    try:
        return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def selbsttest():
    f = []

    def ok(b, was):
        if not b:
            f.append(was)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as t:
        t.write("# Kommentar mit bild\n# seit 2026-12-01T16:35:00Z\n  Bild \n\nSTORY_BILD\n#story\n")
        pfad = t.name
    ok(formate_aus(pfad) == {"bild", "story_bild"}, f"Zeilen/Kommentare falsch gelesen: {formate_aus(pfad)}")
    ok(format_aus("BILD", pfad) and not format_aus("karussell", pfad), "format_aus: Gross/klein, Karussell bleibt an")
    ok(planer_format_aus("bild", pfad) and planer_format_aus("story", pfad), "Planer-Formate bild/story gelten als aus")
    ok(not planer_format_aus("karussell", pfad) and not planer_format_aus("tiktok", pfad) and not planer_format_aus("pin", pfad), "Karussell/TikTok/Pin bleiben an")
    ok(seit(pfad) == datetime(2026, 12, 1, 16, 35, tzinfo=timezone.utc), f"seit falsch: {seit(pfad)}")
    os.unlink(pfad)
    ok(formate_aus("/tmp/gibt-es-nicht-%d" % os.getpid()) == set(), "fehlende Datei = alles an")
    echt = formate_aus(STANDARD)
    ok({"bild", "story_bild"} <= echt, f"echte Regeldatei muss bild + story_bild enthalten (ist {echt})")
    ok(seit(STANDARD) is not None, "echte Regeldatei trägt «# seit …»")
    for an in ("karussell", "tiktok", "youtube", "reel_igfb", "pin"):
        ok(an not in echt, f"echte Regeldatei: {an} muss AN bleiben")
    if f:
        print("SELBSTTEST FEHLER:\n - " + "\n - ".join(f))
        return 1
    print("SELBSTTEST OK: social_formate.py")
    return 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    aus = sorted(formate_aus())
    print("Formate AUS:", ", ".join(aus) if aus else "(keine)", "· seit", seit() or "?")
