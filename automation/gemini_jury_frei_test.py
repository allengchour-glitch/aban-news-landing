#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gemini_jury_frei_test.py — hermetischer Test der Gemini-Schlüsselfolge der Social-Jury (07.12.2026).

ANLASS: Das bezahlte Gemini-Guthaben war leer (HTTP 402) und das Groq-Bildkontingent aufgebraucht: «kein Urteil = kein Post», seit ~14:53 UTC kein Reel,
Instagram/Facebook 28 h ohne Post. Die Jury kennt jetzt einen GRATIS-Schlüssel GEMINI_API_KEY_TEXT (Google-AI-Studio-Projekt ohne Abrechnung), der VOR dem
bezahlten gefragt wird; ist er für heute leer (429 «PerDay»), gilt der bezahlte, danach wie bisher der Zweitprüfer (ChatGPT, dann Groq).

PRÜFT (ohne Netz, ohne Schreiben ausser einer Wegwerf-Marke; urlopen und zweitmodell sind Attrappen, /tmp/dienste.env wird nicht gelesen):
  1 Gratis-Schlüssel antwortet            → nur dieser wird gefragt, keine Marke
  2 Gratis 429 PerDay                     → Marke gesetzt, bezahlter antwortet
  3 Gratis-Marke frisch                   → Gratis wird übersprungen; Marke älter als 6 h → wieder gefragt
  4 Gratis 429 PerDay + bezahlt 402       → Zweitprüfer (handle_gemini_402 + fragen_gpt) genau einmal
  5 kein Gratis-Schlüssel, bezahlt 402    → Zweitprüfer wie vor der Änderung
  6 Gratis 429 «per minute»               → 3 Versuche am Gratis-Schlüssel, dann bezahlter (kein Tageslimit-Fehlalarm)
  7 kontingent-Wahrheitstafel             → «leer» nur, wenn KEIN Gemini-Schlüssel frei ist
  8 schluessel() bleibt der bezahlte      → andere Skripte nehmen dem Jury-Kontingent nichts weg
  9 main(): ein Gratis-Schlüssel allein genügt (sonst «GEMINI_API_KEY fehlt»)
 10 kontingent_leer() (--kontingent): ein freier Gratis-Schlüssel hebt «alles leer» auf

  python3 automation/gemini_jury_frei_test.py          # Exit 0 = alles grün
  JURY_MOD=<Pfad> python3 automation/gemini_jury_frei_test.py   # andere Fassung prüfen (Mutationsprobe: muss ROT werden)
"""
import importlib.util
import io
import json
import os
import re
import sys
import tempfile
import time
import types
import urllib.error
from unittest import mock

HIER = os.path.dirname(os.path.abspath(__file__))
MOD_PFAD = os.environ.get("JURY_MOD") or os.path.join(HIER, "gemini_jury.py")
WEG = tempfile.mkdtemp(prefix="jury_frei_test_")
MARKE = os.path.join(WEG, "gemini_text_leer")
os.environ["JURY_FREI_MARKE"] = MARKE          # VOR dem Laden: das Modul liest die Variable beim Import
URTEIL = {"noten": {"erstes_bild": 8, "bildqualitaet": 8, "sauberkeit": 8, "text_im_bild": 8, "stimmigkeit": 8, "wirkung": 8}, "ko": [], "gruende": "t", "verbesserung": ""}
ZWEIT = {"zweitpruefer": True}
FEHLER = []


def laden():
    spec = importlib.util.spec_from_file_location("gemini_jury_unter_test", MOD_PFAD)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def prueft(name, ist, soll):
    if ist != soll:
        FEHLER.append(f"{name}: {ist!r} statt {soll!r}")


def lauf(verhalten, frei=None, bezahlt="BEZ", marke_frisch=False, z_leer=False):
    """Eine Anfrage an fragen() mit Attrappen. verhalten: Schlüssel → 'ok' | (Code, Text). Gibt (Ergebnis, Schlüsselfolge, Marke gesetzt, zweit-Aufrufe)."""
    if os.path.exists(MARKE):
        os.unlink(MARKE)
    if marke_frisch:
        open(MARKE, "w").write("test\n")
        if marke_frisch == "alt":                      # 7 h alt: älter als die 6 h Gültigkeit
            alt = time.time() - 7 * 3600
            os.utime(MARKE, (alt, alt))
    aufrufe = []
    zweit = {"402": 0, "gpt": 0}

    def urlopen(req, timeout=None):
        key = re.search(r"key=([^&]+)", req.full_url).group(1)
        aufrufe.append(key)
        v = verhalten[key]
        if v == "ok":
            return io.BytesIO(json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(URTEIL)}]}}]}).encode())
        code, text = v
        raise urllib.error.HTTPError(req.full_url, code, "x", {}, io.BytesIO(text.encode()))

    z = types.SimpleNamespace(gemini_leer=lambda: z_leer, handle_gemini_402=lambda g: zweit.__setitem__("402", zweit["402"] + 1),
                              LETZTES_MODELL="", GROQ_BILD="g", groq_schluessel=lambda: [], groq_leer=lambda *a: True,
                              openai_leer=lambda: True, openai_schluessel=lambda: "")
    umgebung = {"GEMINI_API_KEY": bezahlt or "", "GEMINI_API_KEY_TEXT": frei or ""}
    m = laden()
    echt_exists = os.path.exists
    with mock.patch.dict(os.environ, umgebung), mock.patch.dict(sys.modules, {"zweitmodell": z}), \
            mock.patch.object(m.urllib.request, "urlopen", urlopen), mock.patch.object(m.time, "sleep", lambda s: None), \
            mock.patch.object(m.os.path, "exists", lambda p: False if p == "/tmp/dienste.env" else echt_exists(p)), \
            mock.patch.object(m, "fragen_gpt", lambda *a, **k: (zweit.__setitem__("gpt", zweit["gpt"] + 1), ZWEIT)[1]):
        try:
            erg = m.fragen([b"x"], "Caption", "reel", True)
        except Exception as e:  # noqa: BLE001
            erg = f"{type(e).__name__}: {str(e)[:60]}"
    return erg, aufrufe, os.path.exists(MARKE), zweit


def kontingent(frei, bezahlt, marke_frisch, z_leer):
    if os.path.exists(MARKE):
        os.unlink(MARKE)
    if marke_frisch:
        open(MARKE, "w").write("test\n")
        if marke_frisch == "alt":                      # 7 h alt: älter als die 6 h Gültigkeit
            alt = time.time() - 7 * 3600
            os.utime(MARKE, (alt, alt))
    z = types.SimpleNamespace(gemini_leer=lambda: z_leer)
    m = laden()
    echt_exists = os.path.exists
    with mock.patch.dict(os.environ, {"GEMINI_API_KEY": bezahlt or "", "GEMINI_API_KEY_TEXT": frei or ""}), \
            mock.patch.object(m.os.path, "exists", lambda p: False if p == "/tmp/dienste.env" else echt_exists(p)):
        return m.gemini_kontingent_leer(z)


TAG = (429, '{"error":{"code":429,"message":"Quota exceeded for metric generate_content_free_tier_requests, limit: 250 PerDay"}}')
MINUTE = (429, '{"error":{"code":429,"message":"Resource has been exhausted (e.g. check quota). requests per minute"}}')
PAY = (402, '{"error":"Payment Required"}')

# 1 Gratis antwortet
erg, aufr, marke, zw = lauf({"FREI": "ok", "BEZ": PAY}, frei="FREI")
prueft("1 Ergebnis", erg, URTEIL); prueft("1 Schlüsselfolge", aufr, ["FREI"]); prueft("1 Marke", marke, False); prueft("1 Zweitprüfer", zw, {"402": 0, "gpt": 0})
# 2 Gratis Tageslimit → bezahlt
erg, aufr, marke, zw = lauf({"FREI": TAG, "BEZ": "ok"}, frei="FREI")
prueft("2 Ergebnis", erg, URTEIL); prueft("2 Schlüsselfolge", aufr, ["FREI", "BEZ"]); prueft("2 Marke", marke, True); prueft("2 Zweitprüfer", zw, {"402": 0, "gpt": 0})
# 3 Marke frisch → Gratis übersprungen
erg, aufr, marke, zw = lauf({"FREI": "ok", "BEZ": "ok"}, frei="FREI", marke_frisch=True)
prueft("3 Ergebnis", erg, URTEIL); prueft("3 Schlüsselfolge", aufr, ["BEZ"])
# 3b Marke ALT (7 h): der Gratis-Schlüssel wird wieder gefragt
erg, aufr, marke, zw = lauf({"FREI": "ok", "BEZ": "ok"}, frei="FREI", marke_frisch="alt")
prueft("3b Ergebnis", erg, URTEIL); prueft("3b Schlüsselfolge", aufr, ["FREI"])
# 4 beide leer → Zweitprüfer genau einmal
erg, aufr, marke, zw = lauf({"FREI": TAG, "BEZ": PAY}, frei="FREI")
prueft("4 Ergebnis", erg, ZWEIT); prueft("4 Schlüsselfolge", aufr, ["FREI", "BEZ"]); prueft("4 Zweitprüfer", zw, {"402": 1, "gpt": 1})
# 5 kein Gratis-Schlüssel, bezahlt leer
erg, aufr, marke, zw = lauf({"BEZ": PAY}, frei=None)
prueft("5 Ergebnis", erg, ZWEIT); prueft("5 Schlüsselfolge", aufr, ["BEZ"]); prueft("5 Marke", marke, False); prueft("5 Zweitprüfer", zw, {"402": 1, "gpt": 1})
# 6 Minutenlimit ist KEIN Tageslimit: 3 Versuche am Gratis-Schlüssel, dann bezahlter, keine Marke
erg, aufr, marke, zw = lauf({"FREI": MINUTE, "BEZ": "ok"}, frei="FREI")
prueft("6 Ergebnis", erg, URTEIL); prueft("6 Schlüsselfolge", aufr, ["FREI", "FREI", "FREI", "BEZ"]); prueft("6 Marke", marke, False)
# 11 (08.12.2026) HTTP 404 «no longer available to new users» am Gratis-Schlüssel: kein Tageslimit, aber unbrauchbar → EIN Versuch, Marke, nächster Schlüssel
NEU404 = (404, '{"error":{"code":404,"message":"This model models/gemini-2.5-flash is no longer available to new users. Please update your code to use models/gemini-3.5-flash-lite"}}')
erg, aufr, marke, zw = lauf({"FREI": NEU404, "BEZ": "ok"}, frei="FREI")
prueft("11a Ergebnis", erg, URTEIL); prueft("11a Schlüsselfolge (ein Versuch am 404-Schlüssel)", aufr, ["FREI", "BEZ"]); prueft("11a Marke", marke, True); prueft("11a Zweitprüfer", zw, {"402": 0, "gpt": 0})
erg, aufr, marke, zw = lauf({"FREI": NEU404, "BEZ": PAY}, frei="FREI")
prueft("11b 404 + bezahlt leer → Zweitprüfer", erg, ZWEIT); prueft("11b Schlüsselfolge", aufr, ["FREI", "BEZ"]); prueft("11b Zweitprüfer", zw, {"402": 1, "gpt": 1})
erg, aufr, marke, zw = lauf({"FREI": NEU404, "BEZ": (500, "kaputt")}, frei="FREI")
prueft("11c 404 + bezahlt echter Fehler 500 → KEIN Zweitprüfer (Fehler bleibt sichtbar)", str(erg).startswith("RuntimeError"), True)
prueft("11c Schlüsselfolge (500 wird 3× versucht)", aufr, ["FREI", "BEZ", "BEZ", "BEZ"]); prueft("11c Zweitprüfer", zw, {"402": 0, "gpt": 0})
erg, aufr, marke, zw = lauf({"FREI": "ok", "BEZ": NEU404}, frei="FREI")
prueft("11d 404 nur am BEZAHLTEN Schlüssel ändert nichts, solange der Gratis-Schlüssel antwortet", (erg, aufr), (URTEIL, ["FREI"]))
# 7 Wahrheitstafel «Gemini-Kontingent leer»
prueft("7a Gratis da, nicht leer", kontingent("F", "B", False, True), False)
prueft("7b Gratis da aber leer, bezahlt leer", kontingent("F", "B", True, True), True)
prueft("7c Gratis da aber leer, bezahlt frei", kontingent("F", "B", True, False), False)
prueft("7d kein Gratis, bezahlt frei", kontingent(None, "B", False, False), False)
prueft("7e kein Gratis, bezahlt leer", kontingent(None, "B", False, True), True)
prueft("7f gar kein Schlüssel", kontingent(None, None, False, False), True)
prueft("7g Gratis mit alter Marke (7 h), bezahlt leer", kontingent("F", "B", "alt", True), False)
# 8 schluessel() bleibt der bezahlte
m = laden()
with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "BEZ", "GEMINI_API_KEY_TEXT": "FREI"}):
    prueft("8 schluessel()", m.schluessel(), "BEZ"); prueft("8 frei_schluessel()", m.frei_schluessel(), "FREI")

def kontingent_ganz(frei, bezahlt, marke_frisch, z_gemini_leer):
    """kontingent_leer() (die Messung hinter --kontingent): Groq und OpenAI sind hier immer leer, es entscheidet allein Gemini."""
    if os.path.exists(MARKE):
        os.unlink(MARKE)
    if marke_frisch:
        open(MARKE, "w").write("test\n")
        if marke_frisch == "alt":                      # 7 h alt: älter als die 6 h Gültigkeit
            alt = time.time() - 7 * 3600
            os.utime(MARKE, (alt, alt))
    z = types.SimpleNamespace(gemini_leer=lambda: z_gemini_leer, groq_schluessel=lambda: ["k"], groq_leer=lambda *a: True, GROQ_BILD="g",
                              openai_leer=lambda: True, openai_schluessel=lambda: "")
    m = laden()
    echt_exists = os.path.exists
    with mock.patch.dict(os.environ, {"GEMINI_API_KEY": bezahlt or "", "GEMINI_API_KEY_TEXT": frei or ""}), \
            mock.patch.dict(sys.modules, {"zweitmodell": z}), \
            mock.patch.object(m.os.path, "exists", lambda p: False if p == "/tmp/dienste.env" else echt_exists(p)):
        return m.kontingent_leer()


def schluessel_tor(frei, bezahlt):
    """main() ohne Netz mit einer Quelle, die es nicht gibt: Ohne jeden Gemini-Schlüssel meldet es «GEMINI_API_KEY fehlt», sonst kommt es
    bis zum Öffnen der Datei (Exit 2 mit anderem Grund)."""
    m = laden()
    echt_exists = os.path.exists
    puffer = io.StringIO()
    code = None
    with mock.patch.dict(os.environ, {"GEMINI_API_KEY": bezahlt or "", "GEMINI_API_KEY_TEXT": frei or ""}), \
            mock.patch.object(sys, "argv", ["gemini_jury.py", os.path.join(WEG, "gibt_es_nicht.jpg")]), \
            mock.patch.object(m.os.path, "exists", lambda p: False if p == "/tmp/dienste.env" else echt_exists(p)), \
            mock.patch.object(sys, "stdout", puffer):
        try:
            m.main()
        except SystemExit as e:
            code = e.code
    return code, "GEMINI_API_KEY fehlt" in puffer.getvalue()


# 9 Schlüssel-Tor in main(): ein Gratis-Schlüssel allein genügt
prueft("9a nur Gratis-Schlüssel", schluessel_tor("FREI", None), (2, False))
prueft("9b nur bezahlter Schlüssel", schluessel_tor(None, "BEZ"), (2, False))
prueft("9c kein Schlüssel", schluessel_tor(None, None), (2, True))
# 10 kontingent_leer() (--kontingent): ein freier Gratis-Schlüssel hebt «alles leer» auf
prueft("10a Gratis frisch, bezahlt leer", kontingent_ganz("F", "B", False, True), False)
prueft("10b Gratis leer (Marke), bezahlt leer", kontingent_ganz("F", "B", True, True), True)
prueft("10c kein Gratis, bezahlt leer", kontingent_ganz(None, "B", False, True), True)
prueft("10d kein Gratis, bezahlt frei", kontingent_ganz(None, "B", False, False), False)
prueft("10e Gratis mit alter Marke (7 h), bezahlt leer", kontingent_ganz("F", "B", "alt", True), False)

if FEHLER:
    print("ROT:", *FEHLER, sep="\n  ")
    sys.exit(1)
print("OK gemini_jury_frei_test: alle Fälle grün (Schlüsselfolge frei → bezahlt → Zweitprüfer)")
