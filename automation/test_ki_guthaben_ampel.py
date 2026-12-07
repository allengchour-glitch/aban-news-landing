"""Gegenprobe für die Ampelzeile «KI-Guthaben leer» (07.12.2026): bei leerem bezahltem Gemini nennt sie den kostenlosen Weg (Gratis-Schlüssel
GEMINI_API_KEY_TEXT) oder, wenn er da ist, dass die Social-Bildprüfung über ihn läuft; bei alten Marken (> 6 h) und ohne Marke schweigt sie.
Fälle in BEIDE Richtungen (ein Test, der nur «still» kann, ist keiner).
Aufruf: python3 automation/test_ki_guthaben_ampel.py   (Exit 0 = alle grün)"""
import importlib, os, sys, tempfile, time

REAL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REAL, "automation"))
if os.environ.get("AMPEL_MUT_DIR"):                # Mutationsprobe: eine veränderte Kopie von betreiber_ampel.py aus einem anderen Ordner laden
    sys.path.insert(0, os.environ["AMPEL_MUT_DIR"])
b = importlib.import_module("betreiber_ampel")
FEHLER = []


def lauf(gemini_alter_h=None, openai_alter_h=None, schluessel=None, ohne_api=False):
    d = tempfile.mkdtemp(prefix="ki_guthaben_test_")
    b.GEMINI_LEER_MARKE, b.OPENAI_LEER_MARKE = d + "/gemini_leer", d + "/openai_leer"
    jetzt = time.time()
    for pfad, alter in ((b.GEMINI_LEER_MARKE, gemini_alter_h), (b.OPENAI_LEER_MARKE, openai_alter_h)):
        if alter is not None:
            open(pfad, "w").write("x\n")
            os.utime(pfad, (jetzt - alter * 3600, jetzt - alter * 3600))
    alt_env = os.environ.pop("GEMINI_API_KEY_TEXT", None)
    if schluessel is not None:
        os.environ["GEMINI_API_KEY_TEXT"] = schluessel
    alt_repo = b.REPO
    b.REPO = d                                   # nie das echte Repo lesen: dort steht die Marke «OpenAI gewollt ohne API»
    os.makedirs(d + "/dropship", exist_ok=True)
    if ohne_api:
        open(d + "/dropship/_openai_ohne_api.txt", "w").write("x\n")
    try:
        return b.ki_guthaben()
    finally:
        b.REPO = alt_repo
        os.environ.pop("GEMINI_API_KEY_TEXT", None)
        if alt_env is not None:
            os.environ["GEMINI_API_KEY_TEXT"] = alt_env


def pruefe(name, ist, soll):
    if ist != soll:
        FEHLER.append(f"{name}: {ist!r} statt {soll!r}")


r = lauf()
pruefe("1 keine Marke → still", r, None)
r = lauf(gemini_alter_h=1)
pruefe("2 Gemini leer, kein Gratis-Schlüssel → Zeile mit Gratis-Weg", bool(r) and "GEMINI_API_KEY_TEXT" in r and "kostenlos" in r and "aufladen" in r, True)
pruefe("2b ohne Gratis-Schlüssel nennt die Zeile den Sitzungsweg (jury_sitzung.py)", bool(r) and "jury_sitzung.py --liste" in r, True)
r = lauf(gemini_alter_h=1, schluessel="AIza-test-nicht-echt")
pruefe("3 Gemini leer, Gratis-Schlüssel da → Zeile sagt «läuft über»", bool(r) and "läuft über den Gratis-Schlüssel" in r and "kostenlos lösbar" not in r, True)
pruefe("3b der Schlüssel selbst steht nie in der Zeile", r is not None and "AIza-test-nicht-echt" not in r, True)
pruefe("3c mit Gratis-Schlüssel entfällt der Sitzungsweg", r is not None and "jury_sitzung" not in r, True)
r = lauf(gemini_alter_h=7)
pruefe("4 Gemini-Marke älter als 6 h → still", r, None)
r = lauf(openai_alter_h=1)
pruefe("5 nur OpenAI leer → Zeile ohne Gratis-Hinweis", bool(r) and "OpenAI" in r and "GEMINI_API_KEY_TEXT" not in r, True)
r = lauf(openai_alter_h=1, ohne_api=True)
pruefe("6 OpenAI leer, aber gewollt ohne API → still", r, None)
r = lauf(gemini_alter_h=1, openai_alter_h=1)
pruefe("7 beide leer → beide genannt, Gratis-Weg dabei", bool(r) and "Gemini" in r and "OpenAI" in r and "GEMINI_API_KEY_TEXT" in r, True)
r = lauf(gemini_alter_h=1, schluessel="   ")
pruefe("8 leerer Schlüssel (nur Leerzeichen) zählt als fehlend", bool(r) and "kostenlos lösbar" in r, True)

if FEHLER:
    print("ROT:", *FEHLER, sep="\n  ")
    sys.exit(1)
print("OK test_ki_guthaben_ampel: alle Fälle grün")
