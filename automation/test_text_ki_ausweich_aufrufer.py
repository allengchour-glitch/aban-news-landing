#!/usr/bin/env python3
"""test_text_ki_ausweich_aufrufer.py — Gegenprobe der Aufrufer des Text-KI-Ausweichwegs (17.12.2026), OHNE Netz.

Simuliert «Groq 429 tokens per day» im Hauptweg und prüft je Aufrufer:
  * kategorie_ki: Erstprüfer Gemini → Zweitprüfer darf NICHT Gemini sein (Kimi am Boden → KiAussetzen, kein Gemini-Aufruf);
    Erstprüfer Groq + bezahltes Gemini leer → Gemini gratis trägt; Kimi-Antwort, die den wahl_guard verletzt, wird verworfen.
  * titel_kauderwelsch_wache: «Extra data» (zweites JSON angehängt) wird gelesen; gpt() setzt bei Kontingent-Fehler aus,
    statt mit einem Traceback zu enden; ein echter Programmfehler (KeyError) bleibt ein Fehler.
  * auswahl_werte (variantenwert_ki): Übersetzer fällt auf Gemini gratis; der Prüfer schliesst danach Gemini aus.
  * Gegenprobe: antwortet der Hauptweg, wird der Ausweichweg NICHT benutzt (Zähler bleibt 0).
"""
import json
import os
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

tmp = tempfile.mkdtemp(prefix="tka_aufrufer_")
os.environ.update({"TEXT_KI_ZAEHLER": tmp + "/z.json", "TEXT_KI_GEMINI_SPERRE": tmp + "/gs.json",
                   "KIMI_LOG_DATEI": tmp + "/kimi.tsv", "KIMI_SPERRE_DATEI": tmp + "/ks.json",
                   "GEMINI_API_KEY_TEXT": "TEST", "KIMI_API_KEY": "TEST"})
json.dump({"guthaben": 8.0, "guthabenT": 9e15}, open(tmp + "/ks.json", "w"))      # Kimi am Boden wie am 16.12. gemessen

import text_ki_ausweich as tka          # noqa: E402
import zweitmodell                      # noqa: E402
import titel_kauderwelsch_wache as tk   # noqa: E402
import kategorie_ki                     # noqa: E402
import auswahl_werte                    # noqa: E402

fehler, n = [], [0]


def pruefe(name, ist, soll):
    n[0] += 1
    if ist != soll:
        fehler.append(f"{name}: {ist!r} statt {soll!r}")


GROQ429 = zweitmodell.TagesKontingentLeer("Groq-Tageskontingent leer (openai/gpt-oss-120b) — HTTP 429 tokens per day (TPD)")
gemini_aufrufe = []


def gemini_frei_attrappe(text, max_tokens=4000):
    gemini_aufrufe.append(text[:40])
    tka.LETZTES_MODELL = "gemini-frei:test"
    if "Variantennamen" in text and "übersetzt" in text:
        return {"listen": [{"name": "Farbe", "werte": ["Rot", "Blau"]}]}
    return {"wahl": {"1": 1, "2": 2}}


def kaputt(*a, **k):
    raise GROQ429


alt_chat, alt_gfj, alt_leer = zweitmodell.chat_json, tka.gemini_frei_json, zweitmodell.gemini_leer
try:
    zweitmodell.chat_json = kaputt
    tka.gemini_frei_json = gemini_frei_attrappe
    kand = [("hg-3", "Home & Garden > Decor"), ("ha-15", "Hardware > Tools")]
    block = [{"titel": "A", "text": ""}, {"titel": "B", "text": ""}]

    # 1 Erstprüfer Gemini → Zweitprüfer ohne Gemini, Kimi am Boden → aussetzen, KEIN Gemini-Aufruf
    tk.ERSTPRUEFER = "gemini-2.5-flash"
    try:
        kategorie_ki.fragen(kategorie_ki.zweitpruefer(kand, block), kand, block)
        pruefe("kategorie: Erst=Gemini → aussetzen", "Antwort", "KiAussetzen")
    except tka.KiAussetzen as e:
        pruefe("kategorie: Erst=Gemini → aussetzen", "Gemini ausgeschlossen" in str(e), True)
    pruefe("kategorie: Erst=Gemini → kein Gemini-Aufruf", len(gemini_aufrufe), 0)

    # 2 Erstprüfer Groq qwen, bezahltes Gemini leer gemerkt → Gemini gratis trägt den Zweitblick
    tk.ERSTPRUEFER = "qwen/qwen3.8-27b"
    zweitmodell.gemini_leer = lambda: True
    w = kategorie_ki.fragen(kategorie_ki.zweitpruefer(kand, block), kand, block)
    pruefe("kategorie: Erst=Groq → Gemini gratis", (w, zweitmodell.LETZTES_MODELL), ({0: "hg-3", 1: "ha-15"}, "gemini-frei:test"))

    # 3 Erstprüfer Groq, aber bezahltes Gemini NICHT leer (könnte im nächsten Block wieder Erstprüfer sein) → kein Gemini
    zweitmodell.gemini_leer = lambda: False
    vorher = len(gemini_aufrufe)
    try:
        kategorie_ki.fragen(kategorie_ki.zweitpruefer(kand, block), kand, block)
        pruefe("kategorie: bezahltes Gemini offen → kein Gemini-Zweitblick", "Antwort", "KiAussetzen")
    except tka.KiAussetzen:
        pruefe("kategorie: bezahltes Gemini offen → kein Gemini-Zweitblick", len(gemini_aufrufe) - vorher, 0)

    # 4 wahl_guard: Antworten mit fehlendem Produkt, fremder Zahl oder Bool werden verworfen; vollständige gelten
    g = kategorie_ki.wahl_guard(2, 2)
    pruefe("guard ok", g({"wahl": {"1": 1, "2": 0}}), True)
    pruefe("guard Zahlstring", g({"wahl": {"1": "2", "2": 0}}), True)
    pruefe("guard fehlt", g({"wahl": {"1": 1}}), False)
    pruefe("guard zu gross", g({"wahl": {"1": 1, "2": 7}}), False)
    pruefe("guard bool", g({"wahl": {"1": True, "2": 1}}), False)

    # 5 titel_kauderwelsch: «Extra data» lesbar; gpt() setzt aus (RuntimeError-Unterklasse, also PAUSE statt Traceback)
    pruefe("Extra data gelesen", tk._json_erstes('{"titel": []}\n{"titel": [1]}'), {"titel": []})
    tk.ERSTPRUEFER = "gemini-2.5-flash"
    try:
        tk.gpt("x", kimi_guard=lambda o: isinstance(o.get("titel"), list))
        pruefe("tk.gpt aussetzen", "Antwort", "RuntimeError")
    except RuntimeError as e:
        pruefe("tk.gpt aussetzen", isinstance(e, tka.KiAussetzen), True)
    zweitmodell.chat_json = lambda *a, **k: (_ for _ in ()).throw(KeyError("feld"))
    try:
        tk.gpt("x")
        pruefe("tk.gpt Programmfehler", "Antwort", "KeyError")
    except KeyError:
        pruefe("tk.gpt Programmfehler", "KeyError", "KeyError")
    zweitmodell.chat_json = kaputt

    # 6 auswahl_werte: Übersetzer → Gemini gratis; Prüfer schliesst danach Gemini aus (Kimi am Boden → aussetzen)
    out = auswahl_werte._uebersetzer_mit_ausweich("Du übersetzt Lieferanten-Variantennamen …")
    pruefe("Übersetzer → Gemini gratis", (out["listen"][0]["werte"], zweitmodell.LETZTES_MODELL), (["Rot", "Blau"], "gemini-frei:test"))
    alt_groq_leer = zweitmodell.groq_leer
    zweitmodell.groq_leer = lambda n, m: True
    vorher = len(gemini_aufrufe)
    try:
        auswahl_werte._pruefer_mit_ausweich(["gemini-frei:test"], 2)("Du prüfst Übersetzungen …")
        pruefe("Prüfer nach Gemini-Übersetzung", "Antwort", "KiAussetzen")
    except tka.KiAussetzen:
        pruefe("Prüfer nach Gemini-Übersetzung: kein Gemini", len(gemini_aufrufe) - vorher, 0)
    # Prüfer nach Groq-Übersetzung darf Gemini gratis nehmen
    tka_alt = tka.gemini_frei_json
    tka.gemini_frei_json = lambda t, max_tokens=4000: (setattr(tka, "LETZTES_MODELL", "gemini-frei:test")
                                                       or {"urteile": [{"ok": True}, {"ok": True}]})
    r = auswahl_werte._pruefer_mit_ausweich(["groq:openai/gpt-oss-120b"], 2)("Du prüfst Übersetzungen …")
    pruefe("Prüfer nach Groq-Übersetzung → Gemini gratis", (len(r["urteile"]), auswahl_werte.LETZTER_PRUEFER), (2, "gemini-frei:test"))
    tka.gemini_frei_json = tka_alt
    zweitmodell.groq_leer = alt_groq_leer

    # 7 Gegenprobe: Hauptweg antwortet → Ausweichweg unbenutzt
    tka.gemini_frei_json = gemini_frei_attrappe
    zweitmodell.chat_json = lambda *a, **k: {"wahl": {"1": 2, "2": 2}}
    vorher = len(gemini_aufrufe)
    w = kategorie_ki.fragen(kategorie_ki.zweitpruefer(kand, block), kand, block)
    pruefe("Gegenprobe: Hauptweg trägt", (w, len(gemini_aufrufe) - vorher), ({0: "ha-15", 1: "ha-15"}, 0))
finally:
    zweitmodell.chat_json, tka.gemini_frei_json, zweitmodell.gemini_leer = alt_chat, alt_gfj, alt_leer

print(f"SELBSTTEST text_ki_ausweich Aufrufer: {n[0] - len(fehler)}/{n[0]} ok" + ("" if not fehler else " — " + "; ".join(fehler)))
sys.exit(1 if fehler else 0)
