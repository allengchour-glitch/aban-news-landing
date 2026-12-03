"""Gegenprobe für die Ampelzeile GROQ-KONTINGENT (03.12.2026): gemeldet wird nur DAUERNDE Not der Text-KI (Merker seit ≥ 8 h ohne Lücke von 2 h),
nie die tägliche Tagespause. Fälle in BEIDE Richtungen (ein Test, der nur «still» kann, ist keiner).
Aufruf: python3 automation/test_groq_kontingent_ampel.py   (Exit 0 = alle grün)"""
import importlib, json, os, shutil, sys, tempfile, time

REAL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REAL, "automation"))
b = importlib.import_module("betreiber_ampel")
H = 3600


def mit(merker, kontingent=None, rohmerker=None, rohkont=None, reset=None):
    d = tempfile.mkdtemp(prefix="groq_ampel_test_")
    b.GROQ_MERKER, b.GROQ_KONTINGENT = d + "/tpd.json", d + "/kont.json"
    jetzt = time.time()
    if merker is not None:
        json.dump({k: int((jetzt + v) * 1000) for k, v in merker.items()}, open(b.GROQ_MERKER, "w"))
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
print("ALLE GRUEN" if ok else "FEHLSCHLAG")
sys.exit(0 if ok else 1)
