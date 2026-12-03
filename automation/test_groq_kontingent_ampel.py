"""Gegenprobe für die Ampelzeile GROQ-KONTINGENT (03.12.2026): gemeldet wird nur DAUERNDE Not der Text-KI (Merker seit ≥ 8 h ohne Lücke von 2 h),
nie die tägliche Tagespause. Fälle in BEIDE Richtungen (ein Test, der nur «still» kann, ist keiner).
Aufruf: python3 automation/test_groq_kontingent_ampel.py   (Exit 0 = alle grün)"""
import importlib, json, os, re, shutil, subprocess, sys, tempfile, time

REAL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REAL, "automation"))
b = importlib.import_module("betreiber_ampel")
H = 3600


def mit(merker, kontingent=None, rohmerker=None, rohkont=None, reset=None, gemini=None, gemini_merker=None):
    """gemini = Schlüssel-Text für GEMINI_API_KEY_TEXT (None = nicht gesetzt); gemini_merker = Datei des Gratis-Anbieters, Sekunden relativ zu jetzt."""
    d = tempfile.mkdtemp(prefix="groq_ampel_test_")
    b.GROQ_MERKER, b.GROQ_KONTINGENT, b.GEMINI_FREI_DATEI = d + "/tpd.json", d + "/kont.json", d + "/frei.json"
    alt_env = os.environ.pop("GEMINI_API_KEY_TEXT", None)
    if gemini is not None:
        os.environ["GEMINI_API_KEY_TEXT"] = gemini
    jetzt = time.time()
    if gemini_merker is not None:
        json.dump({k: int((jetzt + v) * 1000) for k, v in gemini_merker.items()}, open(b.GEMINI_FREI_DATEI, "w"))
    if merker is not None:
        json.dump({k: (v if isinstance(v, str) or k == "stufe" else int((jetzt + v) * 1000)) for k, v in merker.items()}, open(b.GROQ_MERKER, "w"))
    if rohmerker is not None:
        open(b.GROQ_MERKER, "w").write(rohmerker)
    if kontingent is not None:
        json.dump({k: dict({"rest": r, "lim": l, "t": int((jetzt + dt) * 1000)}, **({"reset": reset} if reset else {})) for k, (r, l, dt) in kontingent.items()}, open(b.GROQ_KONTINGENT, "w"))
    if rohkont is not None:
        open(b.GROQ_KONTINGENT, "w").write(rohkont)
    try:
        return b.groq_kontingent()
    finally:
        shutil.rmtree(d, ignore_errors=True)
        os.environ.pop("GEMINI_API_KEY_TEXT", None)
        if alt_env is not None:
            os.environ["GEMINI_API_KEY_TEXT"] = alt_env


faelle = [
    ("kein Merker → still", dict(merker=None), None),
    ("Merker aktiv, Not erst seit 2 h → still (Tagespause)", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -2 * H}), None),
    ("Merker aktiv, Not seit 7 h 59 min → still (Schwelle 8 h)", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -(8 * H - 60)}), None),
    ("Merker aktiv, Not seit 9 h → MELDET «seit 9 h»", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}), "seit 9 h"),
    ("Merker 1 h abgelaufen, Not seit 10 h → MELDET (Lücke < 2 h gilt als dieselbe Not)", dict(merker={"bis": -1 * H, "gesetzt": -90 * 60, "erstmals": -10 * H}), "seit 10 h"),
    ("Merker 3 h abgelaufen, Not früher 20 h → still (längst vorbei)", dict(merker={"bis": -3 * H, "gesetzt": -210 * 60, "erstmals": -20 * H}), None),
    ("alter Merker ohne «erstmals» (Format vor 03.12.) → still, kein Absturz", dict(merker={"bis": 20 * 60, "gesetzt": 0}), None),
    ("kaputte Merker-Datei → still, kein Absturz", dict(merker=None, rohmerker="{kaputt"), None),
    ("Meldung nennt den Importer-Halt und den zweiten Anbieter", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}), "zweiten Gratis-KI-Anbieter"),
    ("Eimer: tiefster Stand je Modell (12 % statt 80 %) + Limit", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H},
        kontingent={"openai/gpt-oss-20b|aaaaaa": (12, 100, 0), "openai/gpt-oss-20b|bbbbbb": (80, 100, 0), "qwen/qwen3.8-27b|cccccc": (60, 100, 0)}), "gpt-oss-20b 12 %"),
    ("Eimer: Limit 100/Tag steht in der Zeile", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, kontingent={"openai/gpt-oss-20b|aaaaaa": (12, 100, 0)}), "Limit 100/Tag"),
    ("Eimer: Nachfüll-Schätzung (12 von 100, vor 24 h gemessen) → wieder voll (100 %)", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, kontingent={"openai/gpt-oss-20b|aaaaaa": (12, 100, -24 * H)}), "gpt-oss-20b 100 %"),
    ("Eimer: Beobachtung älter als 36 h zählt nicht", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, kontingent={"openai/gpt-oss-20b|aaaaaa": (1, 100, -40 * H)}), "KEIN:Anfrage-Eimer"),
    ("kaputte Kontingent-Datei → meldet trotzdem die Not, ohne Eimer", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, rohkont="[[["), "KEIN:Anfrage-Eimer"),
    ("Limit: die JÜNGSTE Beobachtung zählt (100 statt des alten 1000 von vor 20 h)", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H},
        kontingent={"openai/gpt-oss-20b|org:g0": (900, 1000, -20 * H), "openai/gpt-oss-120b|org:g0": (40, 100, -1 * H)}), "Limit 100/Tag"),
    ("Limit: nicht das Maximum alter Einträge (kein «Limit 1000/Tag», wenn der jüngste 100 meldet)", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H},
        kontingent={"openai/gpt-oss-20b|org:g0": (900, 1000, -20 * H), "openai/gpt-oss-120b|org:g0": (40, 100, -1 * H)}), "KEIN:Limit 1000"),
    ("Eimer mit reset: vor 1 h bei 10 von 100 und «reset 7200 s» (festes Fenster) → ~54 % (der 24-h-Takt gäbe 10 %)", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H},
        kontingent={"openai/gpt-oss-20b|org:g0": (10, 100, -1 * H)}, reset=7200), "gpt-oss-20b 55 %"),
    # ── Zeitstempel aus der Zukunft (Uhrsprung / Prüflauf mit vorgestellter Uhr, 03.12.2026) ──
    ("«erstmals» 3 h in der Zukunft (negative Dauer) → still", dict(merker={"bis": 20 * 60, "gesetzt": -60, "erstmals": 3 * H}), None),
    ("«bis» 24 h voraus → unplausibel → still", dict(merker={"bis": 24 * H, "gesetzt": 0, "erstmals": -9 * H}), None),
    ("«bis» 2 h voraus (Obergrenze der Marke) → gilt → MELDET", dict(merker={"bis": 2 * H, "gesetzt": 0, "erstmals": -9 * H}), "seit 9 h"),
    ("«gesetzt» 1 h in der Zukunft → unplausibel → still", dict(merker={"bis": 20 * 60, "gesetzt": 1 * H, "erstmals": -9 * H}), None),
    # ── zweiter Gratis-Anbieter (Gemini, GEMINI_API_KEY_TEXT) ──
    ("Gemini gratis eingerichtet und offen (keine Sperr-Datei) → still, die Importer laufen weiter", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, gemini="x"), None),
    ("Gemini gratis eingerichtet, Sperre abgelaufen → still", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, gemini="x", gemini_merker={"bis": -60, "gesetzt": -1800}), None),
    ("Gemini gratis eingerichtet, Sperre unplausibel lang (5 h voraus) → gilt als offen → still", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, gemini="x", gemini_merker={"bis": 5 * H, "gesetzt": 0}), None),
    ("Gemini gratis eingerichtet, aber gesperrt (15 min) → MELDET und sagt «gesperrt bis»", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, gemini="x", gemini_merker={"bis": 15 * 60, "gesetzt": 0}), "gesperrt bis"),
    ("Gemini gratis gesperrt: die Zeile nennt NICHT mehr «zweiten Gratis-KI-Anbieter» (er ist ja da)", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, gemini="x", gemini_merker={"bis": 15 * 60, "gesetzt": 0}), "KEIN:zweiten Gratis-KI-Anbieter"),
    ("Gemini nicht eingerichtet → MELDET und nennt den Schlüsselnamen GEMINI_API_KEY_TEXT", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}), "GEMINI_API_KEY_TEXT"),
    ("Gemini-Schlüssel nur Leerraum → gilt als nicht eingerichtet → MELDET", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, gemini="   "), "GEMINI_API_KEY_TEXT"),
    ("Gemini kaputte Sperr-Datei → gilt als offen → still", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, gemini="x"), None),
    # ── Ausfall-Merker (kein Tageslimit): schon ab 2 h gemeldet, anderer Text ──
    ("Ausfall seit 2 h 30 → MELDET «AUSGEFALLEN»", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -150 * 60, "art": "ausfall", "stufe": 3}), "AUSGEFALLEN"),
    ("Ausfall seit 1 h 59 → still (Schwelle 2 h)", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -(2 * H - 60), "art": "ausfall", "stufe": 2}), None),
    ("Ausfall: die Zeile nennt 401/403 und sagt, was zu prüfen ist", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -3 * H, "art": "ausfall", "stufe": 3}), "401/403"),
    ("Ausfall: nennt NICHT «am Tageslimit»", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -3 * H, "art": "ausfall", "stufe": 3}), "KEIN:am Tageslimit"),
    ("Tageslimit-Merker (art «tag») seit 3 h → still (Schwelle bleibt 8 h)", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -3 * H, "art": "tag"}), None),
    ("Ausfall + Gemini gratis offen → still (die Importer laufen über Gemini weiter)", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -3 * H, "art": "ausfall", "stufe": 3}, gemini="x"), None),
    ("Ausfall ohne Gemini: nennt Gemini als möglichen Träger", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -3 * H, "art": "ausfall", "stufe": 3}), "GEMINI_API_KEY_TEXT"),
    # ── Schwellen von BEIDEN Seiten (Gegenlesung 03.12.: die Mutationsjagd verschob jede einzeln, ohne dass ein Fall rot wurde) ──
    ("Merker 2 h 30 min abgelaufen → still (Grenze 2 h)", dict(merker={"bis": -150 * 60, "gesetzt": -180 * 60, "erstmals": -10 * H}), None),
    ("Merker 1 h 50 min abgelaufen → meldet (Grenze 2 h)", dict(merker={"bis": -110 * 60, "gesetzt": -140 * 60, "erstmals": -10 * H}), "seit 10 h"),
    ("Not seit 8 h 10 min → meldet (Schwelle 8 h)", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -(8 * H + 600)}), "seit 8 h"),
    ("Beobachtung 37 h alt zählt nicht (Grenze 36 h)", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, kontingent={"openai/gpt-oss-20b|aaaaaa": (1, 100, -37 * H)}), "KEIN:Anfrage-Eimer"),
    ("Beobachtung 35 h alt zählt (Grenze 36 h)", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, kontingent={"openai/gpt-oss-20b|aaaaaa": (1, 100, -35 * H)}), "gpt-oss-20b"),
    ("Eintrag mit Limit 0 verdirbt die gültigen nicht", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, kontingent={"x/y|nul": (5, 0, 0), "openai/gpt-oss-20b|org:g0": (12, 100, 0)}), "gpt-oss-20b 12 %"),
    ("Beobachtung aus der Zukunft (Uhrenabweichung) senkt den Stand nicht: 50 %", dict(merker={"bis": 20 * 60, "gesetzt": 0, "erstmals": -9 * H}, kontingent={"openai/gpt-oss-20b|org:g0": (50, 100, 3600)}, reset=7200), "gpt-oss-20b 50 %"),
    ("Altformat ohne «erstmals», aber «gesetzt» vor 9 h → meldet", dict(merker={"bis": 20 * 60, "gesetzt": -9 * H}), "seit 9 h"),
    ("Merker ohne Zeitangaben (nur «bis») → still, keine «seit 490000 h»", dict(merker={"bis": 20 * 60}), None),
]
ok = True
for name, kw, erwartet in faelle:
    r = mit(**kw)
    if erwartet is None:
        gut = r is None
    elif erwartet.startswith("KEIN:"):
        gut = r is not None and erwartet[5:] not in r and "GROQ-KONTINGENT" in r
    else:
        gut = r is not None and erwartet in r
    ok &= gut
    print(f"  {'ok  ' if gut else 'FEHL'} {name}" + ("" if gut else f"\n        → {r}"))

# Standardpfade: Ampel und Modul müssen dieselben Dateien meinen (sonst schweigt die Ampel für immer)
src_js = open(os.environ.get("GROQ_TEXT_MOD") or os.path.join(REAL, "automation", "groq_text.mjs"), encoding="utf-8").read()      # GROQ_TEXT_MOD: andere Fassung des Moduls (Mutationsprobe)
js = {k: re.search(k + r" \|\| '([^']+)'", src_js).group(1) for k in ("GROQ_TPD_DATEI", "GROQ_KONTINGENT_DATEI", "GEMINI_FREI_DATEI")}
env = {k: v for k, v in os.environ.items() if k not in js}
env["PYTHONPATH"] = os.path.join(REAL, "automation")
r = subprocess.run([sys.executable, "-c", "import betreiber_ampel as b; print(b.GROQ_MERKER); print(b.GROQ_KONTINGENT); print(b.GEMINI_FREI_DATEI)"],
                   capture_output=True, text=True, env=env, cwd=REAL, timeout=60)
zeilen = r.stdout.strip().splitlines()[-3:]
for name, ist, soll in (("Standardpfad Merker: Ampel = Modul", zeilen[0] if len(zeilen) == 3 else None, js["GROQ_TPD_DATEI"]),
                        ("Standardpfad Kontingent: Ampel = Modul", zeilen[1] if len(zeilen) == 3 else None, js["GROQ_KONTINGENT_DATEI"]),
                        ("Standardpfad Gratis-Gemini-Sperre: Ampel = Modul", zeilen[2] if len(zeilen) == 3 else None, js["GEMINI_FREI_DATEI"])):
    gut = ist == soll
    ok &= gut
    print(f"  {'ok  ' if gut else 'FEHL'} {name}" + ("" if gut else f"\n        → {ist} ≠ {soll}"))
# Die Prüfung ist in main() eingehängt (sonst schweigt die Zeile für immer)
quelle = open(os.path.join(REAL, "automation", "betreiber_ampel.py"), encoding="utf-8").read()
m = re.search(r"pruefungen = \(([^)]*)\)", quelle)
gut = bool(m) and "groq_kontingent" in [x.strip() for x in m.group(1).split(",")]
ok &= gut
print(f"  {'ok  ' if gut else 'FEHL'} groq_kontingent steht in main().pruefungen")
print("ALLE GRUEN" if ok else "FEHLSCHLAG")
sys.exit(0 if ok else 1)
