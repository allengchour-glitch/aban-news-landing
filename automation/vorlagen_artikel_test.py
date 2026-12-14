#!/usr/bin/env python3
"""Tests für vorlagen_artikel.py ohne Netz."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vorlagen_artikel as va

n = 0
def ok(c, m):
    global n
    assert c, m
    n += 1

gut = {"beschreibung": "Vorlage für eine Offerte im Malerbetrieb, mit Mustertext zum Kopieren.",
       "einleitung": "Eine klare Offerte schafft Vertrauen. Hier findest du einen Aufbau, der für Malerarbeiten passt. " * 3,
       "checkliste": ["Leistung genau beschreiben", "Fläche und Material nennen", "Gültigkeit angeben", "Zahlungsbedingungen klären"],
       "mustertext": ("Guten Tag [Name]\nVielen Dank für Ihre Anfrage vom [Datum]. Gerne offerieren wir Ihnen den Innenanstrich für [Betrag]. " * 12),
       "fehler": ["Leistung zu ungenau beschrieben, das führt zu Rückfragen.", "Gültigkeit vergessen, der Preis bleibt dann offen.", "Kein nächster Schritt, der Kunde weiss nicht weiter."],
       "tipp": "Schicke die Offerte am selben Tag, solange das Gespräch frisch ist."}
ok(va.pruefen(gut, linter=False) == [], "gute Vorlage besteht")
def mit(**k):
    d = json.loads(json.dumps(gut)); d.update(k); return d
ok("Prozentzahl" in va.pruefen(mit(tipp="So sparst du 30 % Zeit."), linter=False), "Prozente gesperrt")
ok("Studienbehauptung" in va.pruefen(mit(tipp="Laut einer Studie lesen Kunden lieber kurze Mails."), linter=False), "Studien gesperrt")
ok("konkreter Preis" in va.pruefen(mit(mustertext=gut["mustertext"] + " Total CHF 450."), linter=False), "Preise gesperrt")
ok("Versprechen" in va.pruefen(mit(tipp="Damit ist der Auftrag garantiert."), linter=False), "Versprechen gesperrt")
ok("ß statt ss" in va.pruefen(mit(tipp="Grüße aus Bern."), linter=False), "ß gesperrt")
ok("Mustertext ohne Platzhalter" in va.pruefen(mit(mustertext="Guten Tag, danke. " * 40), linter=False), "Platzhalter nötig")
ok(any(f.startswith("Länge") for f in va.pruefen(mit(einleitung="Kurz.", mustertext="[A]", tipp="x"), linter=False)), "zu kurz")
ok(va.lesen('Hier: {"beschreibung":"a","einleitung":"b","checkliste":["c"],"mustertext":"[d]","fehler":["e"],"tipp":"f"} Ende')["tipp"] == "f", "JSON aus Text")
try:
    va.lesen('{"beschreibung":"a"}'); ok(False, "fehlende Felder")
except ValueError:
    ok(True, "fehlende Felder erkannt")
themen = [{"slug": "a"}, {"slug": "b"}]
ok(va.naechstes_thema(themen, {"vorlage-a.html"})["slug"] == "b", "nächstes offenes Thema")
ok(va.naechstes_thema(themen, {"vorlage-a.html", "vorlage-b.html"}) is None, "alles erledigt")
t = {"slug": "offerte-maler", "titel": "Offerte schreiben als Maler", "branche": "Malerbetrieb"}
s = va.seite(t, gut, "2026-12-03")
ok("<script" in s and "[Name]" in s and "<b>" not in gut["mustertext"] and "&lt;" not in "Guten Tag", "Seite enthält Mustertext")
ok(va.seite(t, mit(tipp="<script>x</script>"), "2026-12-03").count("<script") == 1, "HTML wird maskiert")
u = va.uebersicht([t, {"slug": "x", "titel": "X"}], {"vorlage-offerte-maler.html"})
ok("vorlage-offerte-maler.html" in u and "vorlage-x.html" not in u, "Übersicht nur vorhandene")
ok("Mustertext mischt du und Sie" in va.pruefen(mit(mustertext=gut["mustertext"] + " Danke für deine Anfrage."), linter=False), "du/Sie-Mix erkannt")
ok("style=" not in va.seite(t, gut, "2026-12-03") and "style=" not in u, "keine Inline-Stile")
# --- Takt: Abstand und Wochengrenze, unabhängig vom Wochentag
import datetime as dt, tempfile
D = dt.date
h = D(2026, 12, 8)
ok(va.abstand_ok([], h), "kein Artikel: erlaubt")
ok(va.abstand_ok([D(2026, 12, 5)], h), "genau 3 Tage Abstand: erlaubt")
ok(not va.abstand_ok([D(2026, 12, 6)], h), "2 Tage Abstand: zu früh")
ok(not va.abstand_ok([D(2026, 12, 8)], h), "gleicher Tag: zu früh")
ok(not va.abstand_ok([D(2026, 12, 2), D(2026, 12, 5)], h), "zwei in den letzten 7 Tagen: Wochengrenze")
ok(va.abstand_ok([D(2026, 12, 1), D(2026, 12, 5)], h), "nur einer in 7 Tagen (der andere genau 7 Tage alt): erlaubt")
ok(va.abstand_ok([D(2026, 12, 20)], h), "Datum in der Zukunft wird ignoriert")
ok(va.abstand_ok([D(2026, 11, 1)], h, min_tage=3, max_woche=2), "alter Artikel blockiert nicht")
ok(not va.abstand_ok([D(2026, 12, 6)], h, min_tage=3) and va.abstand_ok([D(2026, 12, 6)], h, min_tage=2), "min_tage wird ausgewertet")
ok(not va.abstand_ok([D(2026, 12, 2), D(2026, 12, 3)], D(2026, 12, 8), min_tage=1, max_woche=2), "max_woche wird ausgewertet")
with tempfile.TemporaryDirectory() as tmp:
    open(os.path.join(tmp, "vorlage-a.html"), "w", encoding="utf-8").write('{"datePublished": "2026-12-03"}')
    open(os.path.join(tmp, "vorlage-b.html"), "w", encoding="utf-8").write('{"datePublished":"2026-13-45"}')
    open(os.path.join(tmp, "vorlagen.html"), "w", encoding="utf-8").write('{"datePublished": "2026-12-07"}')
    open(os.path.join(tmp, "andere.html"), "w", encoding="utf-8").write('{"datePublished": "2026-12-07"}')
    ok(va.veroeffentlichungsdaten(tmp) == [D(2026, 12, 3)], "Daten nur aus vorlage-*.html, kaputte und fremde Seiten zählen nicht")
# text_aus: JSON-Antwort ohne Befund, Antwort ohne JSON mit lesbarem Befund (Grund, Blockarten, Länge)
t1, b1 = va.text_aus({"content": [{"type": "text", "text": 'Hier: {"a": 1}'}], "stop_reason": "end_turn"})
ok(t1 == 'Hier: {"a": 1}' and b1 == "", "text_aus: gültige Antwort ohne Befund")
t2, b2 = va.text_aus({"content": [{"type": "thinking", "thinking": "x"}], "stop_reason": "max_tokens", "usage": {"output_tokens": 2500}})
ok(t2 == "" and "stop_reason=max_tokens" in b2 and "Blöcke=thinking" in b2 and "Ausgabe-Tokens=2500" in b2 and "Länge=0" in b2, "text_aus: leere Antwort nennt Grund, Blockart, Tokens: " + b2)
t3, b3 = va.text_aus({"content": [{"type": "text", "text": "Ich kann das nicht\nschreiben."}], "stop_reason": "refusal"})
ok("stop_reason=refusal" in b3 and "Ich kann das nicht schreiben." in b3, "text_aus: Ablehnung zeigt den Anfang der Antwort: " + b3)
ok("Länge=29" in b3, "text_aus: Länge der Antwort steht im Befund: " + b3)
t5, b5 = va.text_aus({"content": [{"type": "thinking", "text": '{"a": 1}'}, {"type": "text", "text": "Nur Text"}], "stop_reason": "end_turn"})
ok(t5 == "Nur Text" and "Antwort ohne JSON" in b5, "text_aus: nur Blöcke vom Typ text zählen")
t4, b4 = va.text_aus({"fehler": "x"})
ok(t4 == "" and "Blöcke=keine" in b4, "text_aus: unerwartete Form stürzt nicht ab")
ok(va.text_aus(None)[0] == "", "text_aus: None stürzt nicht ab")
# rueckmeldung: erster Versuch ohne Zusatz, spätere nennen den Fehler und die Du/Sie-Regel
ok(va.rueckmeldung([]) == "" and va.rueckmeldung(None) == "", "rueckmeldung: ohne Fehler kein Zusatz")
r1 = va.rueckmeldung(["Brand-Voice-Linter: Sie-Drift: 1 occurrences"])
ok("Sie-Drift" in r1 and "abgelehnt" in r1 and "Behebe genau das" in r1 and "nur im Mustertext" in r1 and "«du»" in r1, "rueckmeldung: nennt den Fehler und die Regel: " + r1)
ok(len(va.rueckmeldung(["x" * 5000])) < 900, "rueckmeldung: lange Fehler werden gekürzt")
# Schleife: drei Versuche, der Fehler des Vorversuchs steht im Prompt der folgenden (Quelltextprüfung)
quelle = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vorlagen_artikel.py"), encoding="utf-8").read()
ok("for versuch in (1, 2, 3):" in quelle and "rueckmeldung(fehler) if versuch > 1" in quelle, "main: drei Versuche mit Rückmeldung ab dem zweiten")
print(f"ok Prüfungen Vorlagen-Artikel: {n}")
