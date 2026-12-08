#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_cj_punkte_anteil.py — Gegenprobe des CJ-Punkte-Messgeräts (Verbesserung C6, 08.12.2026): Selbsttest am Original UND an einer Kopie an anderem Pfad
(auch aus einem fremden Arbeitsverzeichnis gestartet, auch unter python -O), danach die Mutationsprobe.

Die Mutationsprobe baut je Schutzbedingung eine KAPUTTE Kopie (ein Textersatz in einer Kopie von cj_punkte_anteil.py, nie im Original), lässt dort `--test` laufen und
verlangt ROT — und zwar durch eine PRÜFUNG des Selbsttests («AssertionError: …», mit sichtbarer Ursache), nicht durch einen Absturz irgendwo. Wird ein Mutant nicht rot,
schützt der Selbsttest die Bedingung nicht («ÜBERLEBT»); findet der Ersatz seinen Anker nicht genau 1×, wurde der Quelltext umgebaut und die Probe muss nachgezogen werden
(ebenfalls Fehler — lieber ein lauter Kanarienvogel als eine Probe, die stillschweigend nichts mehr mutiert).
Der Selbsttest ruft die ECHTE Kommandozeile der (mutierten) Kopie als PROZESS auf — so wie der Aufseher sie stündlich aufruft — gegen Attrappenlogs in einem Wegwerf-Verzeichnis
($CJ_PUNKTE_TMP); darum wird auch der Live-Weg (standard_logs, Dateiwahl, Total, Sweep-Seiten, --bericht, Tagesdatei) mutiert (Gruppe 8). Ein Live-Mutant («live» als 4. Element) muss schon der
reine Prozess-Test (`cj_punkte_anteil.py --test-live`) ALLEIN erkennen — nicht erst eine direkte Prüfung der Innenfunktionen; sonst könnte der Live-Test seine Schärfe still verlieren.
Unter python -O (assert-Statements gestrichen) muss der Selbsttest grün bleiben UND ein bekannt roter Mutant rot — sonst prüft ok() per assert und ist dort wirkungslos.
Das Messgerät selbst macht KEINEN CJ-Aufruf und liest nur lokale Logs; dieser Test auch nicht: alles läuft im Wegwerf-Verzeichnis mit Attrappenlogs (mit und ohne
Meldung 16900500, mit Tages- und Mitternachtswechsel, Log-Ende ohne Folgemarker, Zeilen vor dem ersten Datum, Tabelle 2 h über die letzte Meldung hinaus, Wartschleifen-Sonden),
die echten Logs in /tmp werden nicht angefasst (nur ein Mutant, der $CJ_PUNKTE_TMP ignoriert, LIEST sie — und wird dadurch rot).
  python3 automation/test_cj_punkte_anteil.py             # Exit 0 = Original + Kopie + python -O + reiner Live-Test grün und jeder Mutant rot (≈ 13 s)
  python3 automation/test_cj_punkte_anteil.py --ursachen  # zusätzlich je Mutant die Prüfung, die ihn erkannt hat
"""
import concurrent.futures
import os
import py_compile
import re
import shutil
import signal
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
MESSGERAET = "cj_punkte_anteil.py"
SCHLUSS = re.compile(r"Selbsttest (?:Live-Weg )?(\d+)/\1\b")   # «Selbsttest 110/110» (alle Prüfungen gezählt und bestanden)

TF = "if t0 <= e < t0 + 86400]  # MUT tagesfilter"
FE = "if (von is not None and ep < von) or (bis is not None and ep >= bis):  # MUT fenster"
SF = "if (von is not None and ep < von) or (bis is not None and ep >= bis):  # MUT sweep_fenster"
EOF_ = "out += [(_zeit_nach(marke, mt), v) for v in offen]"
SL = "return abstand is None or abstand >= SONDE_LUECKE_S  # MUT sonde_luecke"
MI = "if t < uhr - 3600:  # MUT mitternacht"
ZL = "letzte = max(lis, key=lambda x: (x[1], x[0]))"
FZ = "return hz[2] + 1  # MUT fenster_ende"
TR = "return gesamt - nach - danach, nach, danach, bis  # MUT topf_rest"
DA = "if danach:  # MUT danach"
BS = "bis = sum(rechnen(zl, sweep_fehler, bis=ende)[0].values())  # MUT bis_sweeps"
SU = "sonde = uhr.lang(ep)  # MUT sweep_uhr"
RU = "sonde = ep is not None and t[1].startswith(SWEEP) and uhr.lang(ep)  # MUT rechnen_uhr"
LOGS = 'return [os.path.join(t, "cj_queue_runner.log")] + sorted(glob.glob(os.path.join(glob.escape(t), "cj_runner*.log")))  # MUT standard_logs'
NUR_ZEILE = "sweeps_heute(tag=tag)))  # MUT cli_zeile_args\n    return 0"
ZB = 'print(bericht(zl, tag, total_lesen(), sweeps_heute(tag=tag)))  # MUT cli_bericht_args'
ZZ = 'print(zeile_heute(zl, tag, total_lesen(), sweeps_heute(tag=tag)))  # MUT cli_zeile_args'
KEIN_TAKT = 'print("CJ-PUNKTE: kein Takt-Protokoll heute")\n        return 0'
WARN = "warn = summe > 0 and verschwendet / summe > WARN_ANTEIL  # MUT warn"
ANTEILE = "for name, p in pk.most_common(4)] if summe else []  # MUT zeile_anteile"
FANG = "except Exception as ex:  # noqa: BLE001 — Messzeile ohne Aktion: lieber sagen «unklar» als schweigen  # MUT fangnetz"
BFANG = "except Exception as ex:  # noqa: BLE001 — wie zeile_heute: ein kaputtes Datum im Log darf den Bericht nicht abstürzen lassen  # MUT bericht_fangnetz"


def preis_mutant(name, alt, neu=10):
    return (f"Preis {name}: {alt} → {neu}", f'("{name}", {alt})', f'("{name}", {neu})')


# (Name, Anker = EXAKT einmal im Quelltext, Ersatz)
MUTANTEN = [
    # ── 1. Gewicht und Gratis-Sonde (Sweep: 1 Sonde + 1 Abfrage + 1 Fracht je Handle = 20 Punkte ÷ 3 Aufrufe)
    ("Gewicht: der Sweep zählt wieder 10 je Aufruf", "(SWEEP, SWEEP_GEWICHT),  # MUT gewicht", "(SWEEP, 10),  # MUT gewicht"),
    ("Sonde kostet 10 statt 0 Punkte", "SONDE = 0        #", "SONDE = 10       #"),
    ("Mischpreis durch 2 statt 3 Aufrufe je Handle", "SWEEP_GEWICHT = (SONDE + ABFRAGE + FRACHT) / 3", "SWEEP_GEWICHT = (SONDE + ABFRAGE + FRACHT) / 2"),
    # ── 2. Log-Leser: Schnitt = erste Meldung des UTC-Tages, Zeit der Meldung, Zähler
    ("Schnitt = LETZTE statt erste Meldung", "erste = min(lis)", "erste = max(lis)"),
    ("Tagesfilter aus (Meldungen anderer Tage zählen)", TF, "if True]  # MUT tagesfilter"),
    ("Tagesfilter ohne Obergrenze (Meldung von MORGEN zählt heute)", TF, "if t0 <= e]  # MUT tagesfilter"),
    ("Tagesfilter ohne Untergrenze (Meldung von GESTERN zählt heute)", TF, "if e < t0 + 86400]  # MUT tagesfilter"),
    ("Meldung gilt am Marker DAVOR statt am Folgemarker", "out += [(_zeit_nach(marke, ep), v) for v in offen]  # MUT folgemarker", "out += [(marke, v) for v in offen]  # MUT folgemarker"),
    ("Tageswechsel-Wache ausgebaut (23:59 wird 00:20 des nächsten Tages)", "if ep // 86400 != marke // 86400:  # MUT tageswechsel", "if False:  # MUT tageswechsel"),
    ("Zeitgrenze 45 min ausgebaut (Folgemarker nach der Pause datiert die Meldung)", "if not 0 <= ep - marke <= ZEIT_MAX_S:  # MUT zeit_max", "if False:  # MUT zeit_max"),
    ("Mitternachts-Rücksprung der Uhrzeit ausgebaut", MI, "if False:  # MUT mitternacht"),
    ("Rücksprung-Toleranz 0 (jeder kleine Rücksprung, z. B. −23 s, gilt als Mitternacht)", MI, "if t < uhr:  # MUT mitternacht"),
    ("Meldung vor dem ersten datierten Marker wird datiert statt verworfen", "if m and marke is not None:", "if m:"),
    ("Zeilen vor dem ersten datierten Marker werden ausgewertet (Uhrzeit ohne Datum)", "elif tag0 is not None:  # MUT erster_marker", "elif True:  # MUT erster_marker"),
    ("Log-Ende ohne Folgemarker: Meldung verworfen", EOF_, "out += []"),
    ("Log-Ende ohne Folgemarker: Meldung am Marker davor statt zur Änderungszeit", EOF_, "out += [(marke, v) for v in offen]"),
    ("Log-Ende ohne Folgemarker: Änderungszeit ohne Zeitgrenze", EOF_, "out += [(mt, v) for v in offen]"),
    ("Zähler = Meldung mit der spätesten Zeit statt dem grössten Wert", ZL, "letzte = max(lis, key=lambda x: (x[0], x[1]))"),
    ("Zähler = kleinster statt grösster Wert", ZL, "letzte = min(lis)"),
    ("Zähler am Schnitt ist der letzte Wert", "return erste[0], erste[1], letzte[0], letzte[1]", "return erste[0], letzte[1], letzte[0], letzte[1]"),
    ("Undatierbare Meldungen werden nicht gezählt (Hinweis im Bericht bliebe leer)", "undatiert += 1  # MUT undatiert", "pass  # MUT undatiert"),
    # ── 3. Tabelle: Topf, Nachfluss (bis zur letzten Zähler-Meldung), danach
    ("Fenster Topf/Nachfluss ausgebaut (beide zählen alles)", FE, "if False:  # MUT fenster"),
    ("Schnitt-Sekunde gehört zum Topf statt zum Nachfluss", FE, "if (von is not None and ep <= von) or (bis is not None and ep >= bis):  # MUT fenster"),
    ("Sekunde nach der letzten Meldung gehört noch zum Nachfluss", FE, "if (von is not None and ep < von) or (bis is not None and ep > bis):  # MUT fenster"),
    ("Zeile ohne lesbare Epoche zählt im Fenster", "continue  # MUT epoche", "pass  # MUT epoche"),
    ("Nachfluss läuft bis zum Ende der Tabelle statt bis zur letzten Zähler-Meldung", FZ, "return 10 ** 12  # MUT fenster_ende"),
    ("Nachfluss endet eine Sekunde zu früh (Sekunde der letzten Meldung fehlt)", FZ, "return hz[2]  # MUT fenster_ende"),
    ("Topf = Gesamtsumme statt Rest", TR, "return gesamt, nach, danach, bis  # MUT topf_rest"),
    ("Topf ohne Abzug von danach (Topf + Nachfluss + danach ≠ Zeilensumme)", TR, "return gesamt - nach, nach, danach, bis  # MUT topf_rest"),
    ("Sweep-Seiten ohne Takt fehlen im Topf", "gesamt = sum(rechnen(zl, sweep_fehler)[0].values())", "gesamt = sum(rechnen(zl, 0)[0].values())"),
    ("Sweep-Seiten ohne Takt zählen auch im Nachfluss", "nach = sum(rechnen(zl, 0, von=hz[0], bis=ende)[0].values())", "nach = sum(rechnen(zl, sweep_fehler, von=hz[0], bis=ende)[0].values())"),
    ("danach zählt ab dem Schnitt statt ab der letzten Meldung (doppelt gezählt)", "danach = sum(rechnen(zl, 0, von=ende)[0].values())", "danach = sum(rechnen(zl, 0, von=hz[0])[0].values())"),
    ("Tabelle gegen Zähler läuft bis zum Tabellenende statt bis zur letzten Meldung", BS, "bis = sum(rechnen(zl, sweep_fehler)[0].values())  # MUT bis_sweeps"),
    ("Tabelle gegen Zähler ohne die Sweep-Seiten ohne Takt (Zeile in sich uneinheitlich)", BS, "bis = sum(rechnen(zl, 0, bis=ende)[0].values())  # MUT bis_sweeps"),
    # ── 4. Zeile: Text, danach, Abweichung, Kapazität
    ("ohne Meldung wird trotzdem ein Nachfluss ausgewiesen", "if hz is None:  # MUT ohne_meldung", "if False:  # MUT ohne_meldung"),
    ("Nachfluss ohne «bis hh:mm» (Ende des Fensters nicht genannt)", ' bis {hm(hz[2])} (Zähler +{_k(hz[3] - hz[1])})"  # MUT nachfluss_bis', ' (Zähler +{_k(hz[3] - hz[1])})"  # MUT nachfluss_bis'),
    ("danach wird nie ausgewiesen", DA, "if False:  # MUT danach"),
    ("danach wird auch bei 0 ausgewiesen", DA, "if True:  # MUT danach"),
    ("Abweichung mit falschem Vorzeichen", "{100 * (bis - hz[3]) / hz[3]:+.0f} %", "{100 * (hz[3] - bis) / hz[3]:+.0f} %"),
    ("Kapazität 2×Total fehlt in der Zeile", 'tb = f" von 2×Total {_k(2 * total)}" if total else ""   # MUT kapazitaet', 'tb = ""   # MUT kapazitaet'),
    # ── 5. Bericht
    ("Bericht: Nachfluss ohne Fenster-Ende (Tabelle bis «jetzt» gegen Zähler bis zur letzten Meldung)", '("Nachfluss", hz[0], fenster_ende(hz), hz[2])', '("Nachfluss", hz[0], None, hz[2])'),
    ("Bericht: Faktor mit dem Zählerstand statt mit dem Zuwachs", "{s / zuwachs:.1f}", "{s / hz[3]:.1f}"),
    ("Bericht: Faktor auch ohne Zuwachs (Division durch 0)", 'if zuwachs > 0 else "")  # MUT bericht_faktor', 'if True else "")  # MUT bericht_faktor'),
    ("Bericht: Sweep-Seiten ohne Takt zählen in jedem Block", 'sweeps if name == "Topf" else 0', "sweeps"),
    ("Bericht: leerer Block danach wird ausgegeben", 'if name == "danach" and not n:', "if False:"),
    ("Bericht: Auslastung gegen Total statt gegen 2×Total", "{100 * hz[3] / (2 * total):.0f} % der Kapazität", "{100 * hz[3] / total:.0f} % der Kapazität"),
    ("Bericht: Handles = alle kurzen Aufrufe (nicht ÷ 3)", "punkte = kurz / 3 * HANDLE_PUNKTE  # MUT handle_drittel", "punkte = kurz * HANDLE_PUNKTE  # MUT handle_drittel"),
    ("Bericht: kaputtes Datum im Log stürzt den Bericht ab (kein Fangnetz)", BFANG, "except ZeroDivisionError as ex:  # MUT bericht_fangnetz"),
    ("Bericht: Hinweis «undatierbar» fehlt", "if hinweis:", "if False:"),
    # ── 6. Wartschleifen-Sonden: EINE Klassifikation (SweepUhr) für rechnen() und sweep_handles() (Abstand ≥ 14 s zum vorigen Sweep-Aufruf = gratis Sonde der Wartschleife)
    ("Sonden: Sondenschleife erst ab 15 s", "SONDE_LUECKE_S = 14  #", "SONDE_LUECKE_S = 15  #"),
    ("Sonden: Sondenschleife schon ab 13 s", "SONDE_LUECKE_S = 14  #", "SONDE_LUECKE_S = 13  #"),
    ("Sonden: genau 14 s zählt noch als Handle-Aufruf", SL, "return abstand is None or abstand > SONDE_LUECKE_S  # MUT sonde_luecke"),
    ("Sonden: der erste Aufruf (Sonde ohne Vorgänger) zählt als Handle-Aufruf", SL, "return abstand is not None and abstand >= SONDE_LUECKE_S  # MUT sonde_luecke"),
    ("Sonden: der Vorgänger wird nicht gemerkt (jeder Aufruf gilt als erster)", "self.vor = ep  # MUT sweep_vor", "pass  # MUT sweep_vor"),
    ("Sonden: Abstand mit falschem Vorzeichen", "abstand = None if self.vor is None else ep - self.vor  # MUT sweep_abstand", "abstand = None if self.vor is None else self.vor - ep  # MUT sweep_abstand"),
    ("Tabelle ignoriert die Wartschleife (Sonden zählen voll)", RU, "sonde = False  # MUT rechnen_uhr"),
    ("Tabelle: Aufrufe anderer Skripte verkürzen den Abstand", RU, "sonde = ep is not None and uhr.lang(ep) and t[1].startswith(SWEEP)  # MUT rechnen_uhr"),
    ("Tabelle: Abstand nur innerhalb des Fensters (Aufruf VOR dem Fenster vergessen)", RU,
     "sonde = ep is not None and t[1].startswith(SWEEP) and not ((von is not None and ep < von) or (bis is not None and ep >= bis)) and uhr.lang(ep)  # MUT rechnen_uhr"),
    ("Tabelle: Wartschleifen-Sonde kostet 10 statt 0", "pk[t[1]] += 0 if sonde else preis(t[1])  # MUT rechnen_sonde", "pk[t[1]] += 10 if sonde else preis(t[1])  # MUT rechnen_sonde"),
    ("Tabelle: Wartschleifen-Sonde zählt nicht als Aufruf", "n[t[1]] += 1", "n[t[1]] += 0 if sonde else 1"),
    ("Sweep-Gegenprobe ignoriert die Klassifikation (alles kurz)", SU, "sonde = False  # MUT sweep_uhr"),
    ("Sweep-Gegenprobe: Abstand nur innerhalb des Fensters (Aufruf VOR dem Fenster vergessen)", SU,
     "sonde = uhr.lang(ep) if not ((von is not None and ep < von) or (bis is not None and ep >= bis)) else True  # MUT sweep_uhr"),
    ("Sweep-Gegenprobe: kurze und lange Aufrufe vertauscht", "if sonde:  # MUT sweep_zaehlen", "if not sonde:  # MUT sweep_zaehlen"),
    ("Sweep-Gegenprobe zählt alle Skripte", "if not t[1].startswith(SWEEP):  # MUT sweep_name", 'if not t[1].startswith("cj_"):  # MUT sweep_name'),
    ("Sweep-Gegenprobe: Aufrufe anderer Skripte verkürzen den Abstand", "continue  # MUT sweep_skip", "uhr.lang(ep); continue  # MUT sweep_skip"),
    ("Sweep-Gegenprobe: Zeile ohne lesbare Epoche zählt", "continue  # MUT sweep_epoche", "pass  # MUT sweep_epoche"),
    ("Sweep-Gegenprobe: Fenster ausgebaut", SF, "if False:  # MUT sweep_fenster"),
    ("Sweep-Gegenprobe: Schnitt-Sekunde gehört nicht zum Fenster", SF, "if (von is not None and ep <= von) or (bis is not None and ep >= bis):  # MUT sweep_fenster"),
    ("Sweep-Gegenprobe: Fenster-Ende gehört noch zum Fenster", SF, "if (von is not None and ep < von) or (bis is not None and ep > bis):  # MUT sweep_fenster"),
    # ── 6b. Grenzen und Randfälle des Log-Lesers (Zusatz-Audit mit einfachen Operator-/Zahlen-Mutanten über den ganzen Quelltext; diese überlebten den Selbsttest vorher)
    ("Grenze 45 min: 2701 s statt 2700 s", "ZEIT_MAX_S = 2700    #", "ZEIT_MAX_S = 2701    #"),
    ("Grenze 45 min: 2699 s statt 2700 s", "ZEIT_MAX_S = 2700    #", "ZEIT_MAX_S = 2699    #"),
    ("Grenze 45 min: genau 2700 s datiert nicht mehr", "if not 0 <= ep - marke <= ZEIT_MAX_S:  # MUT zeit_max", "if not 0 <= ep - marke < ZEIT_MAX_S:  # MUT zeit_max"),
    ("Mitternacht: genau −1 h zählt schon als Rücksprung", MI, "if t <= uhr - 3600:  # MUT mitternacht"),
    ("Mitternacht: Grenze 3601 s statt 3600 s", MI, "if t < uhr - 3601:  # MUT mitternacht"),
    ("Mitternacht: Grenze 3599 s statt 3600 s", MI, "if t < uhr - 3599:  # MUT mitternacht"),
    ("Mitternacht: Uhrzeit des Datumsmarkers ohne Sekunden", "uhr = int(m[4]) * 3600 + int(m[5]) * 60 + int(m[6])", "uhr = int(m[4]) * 3600 + int(m[5]) * 60"),
    ("Mitternacht: Uhrzeit des Datumsmarkers mit falschem Minutenfaktor", "uhr = int(m[4]) * 3600 + int(m[5]) * 60 + int(m[6])", "uhr = int(m[4]) * 3600 + int(m[5]) * 61 + int(m[6])"),
    ("Mitternacht: Sekunden des Datumsmarkers abgezogen statt addiert", "uhr = int(m[4]) * 3600 + int(m[5]) * 60 + int(m[6])", "uhr = int(m[4]) * 3600 + int(m[5]) * 60 - int(m[6])"),
    ("Tagesgrenze: 00:00:00 gehört noch zum Vortag", TF, "if t0 < e < t0 + 86400]  # MUT tagesfilter"),
    ("Tagesgrenze: 00:00:00 des Folgetags gehört noch zu heute", TF, "if t0 <= e <= t0 + 86400]  # MUT tagesfilter"),
    ("Tagesgrenze: Tag ist eine Sekunde zu lang", TF, "if t0 <= e < t0 + 86401]  # MUT tagesfilter"),
    ("Tagesgrenze: Tag ist eine Sekunde zu kurz (23:59:59 fehlt)", TF, "if t0 <= e < t0 + 86399]  # MUT tagesfilter"),
    ("Gleicher Zählerstand: die FRÜHERE Meldung gilt als letzte", ZL, "letzte = max(lis, key=lambda x: (x[1], x[1]))"),
    ("Zähler 0: «Tabelle gegen Zähler» teilt durch 0 (kein Schutz)", "if hz[3] and bis is not None:", "if bis is not None:"),
    ("Zähler 0: der Schutz prüft die Epoche statt des Zählers", "if hz[3] and bis is not None:", "if hz[2] and bis is not None:"),
    ("Zeilen ohne genau 2 Spalten: die Tabelle zählt sie mit", 'if len(t) != 2:\n            continue\n        try:\n            ep = int(t[0])\n        except ValueError:\n            ep = None',
     'if len(t) != 2:\n            pass\n        try:\n            ep = int(t[0])\n        except ValueError:\n            ep = None'),
    ("Zeilen ohne genau 2 Spalten: die Sweep-Gegenprobe zählt sie mit", 'if len(t) != 2:\n            continue\n        try:\n            ep = int(t[0])\n        except ValueError:\n            continue  # MUT sweep_epoche',
     'if len(t) != 2:\n            pass\n        try:\n            ep = int(t[0])\n        except ValueError:\n            continue  # MUT sweep_epoche'),
    ("Bericht: sechs Skriptzeilen je Block werden zu fünf", "pk.most_common(6)", "pk.most_common(5)"),
    ("Bericht: sechs Skriptzeilen je Block werden zu sieben", "pk.most_common(6)", "pk.most_common(7)"),
    ("Bericht: Sweep-Zeile fehlt, wenn kurze und lange Aufrufe gleich viele sind", "if kurz + lang:", "if kurz - lang:"),
    ("Bericht: Prozent des Zähler-Zuwachses auch bei Zuwachs 0 (Division durch 0)", 'if name == "Nachfluss" and zuwachs > 0 else ""', 'if name == "Nachfluss" and zuwachs >= 0 else ""'),
    # ── 7. Fangnetz und Grenzen des Messgeräts
    ("Fangnetz ausgebaut (ein Logfehler schluckt die ganze Zeile)", FANG, "except ZeroDivisionError as ex:  # MUT fangnetz"),
    ("Netz/Prozess im Messgerät (kein CJ-Aufruf erlaubt)", "import calendar, collections, glob, os, re, sys, time", "import calendar, collections, glob, os, re, subprocess, sys, time"),
    ("ok() prüft nichts (der Selbsttest bliebe immer grün)", "if not bed:  # kein assert-Statement", "if False:  # kein assert-Statement"),
    ("Tausendertrenner anders (131.350 statt 131'350)", '.replace(",", "\'")', '.replace(",", ".")'),
    ("Uhrzeit mit Punkt statt Doppelpunkt", '"%H:%M"', '"%H.%M"'),
    # ── 8. LIVE-WEG: die echte Kommandozeile als Prozess (Zweitprüfer 08.12.: alle fünf Mutanten des Prüfers + je Pfad der Logs)
    ("Live: standard_logs() liefert keine Logs", LOGS, "return []  # MUT standard_logs", "live"),
    ("Live: standard_logs() nur der Queue-Runner (Grind-Runner fehlen)", LOGS, 'return [os.path.join(t, "cj_queue_runner.log")]  # MUT standard_logs', "live"),
    ("Live: standard_logs() nur die Grind-Runner (Queue-Runner fehlt)", LOGS, 'return sorted(glob.glob(os.path.join(glob.escape(t), "cj_runner*.log")))  # MUT standard_logs', "live"),
    ("Live: Queue-Runner fest unter /tmp", LOGS, 'return ["/tmp/cj_queue_runner.log"] + sorted(glob.glob(os.path.join(glob.escape(t), "cj_runner*.log")))  # MUT standard_logs', "live"),
    ("Live: Grind-Runner fest unter /tmp", LOGS, 'return [os.path.join(t, "cj_queue_runner.log")] + sorted(glob.glob("/tmp/cj_runner*.log"))  # MUT standard_logs', "live"),
    ("Live: Runner-Muster ohne glob.escape (Sonderzeichen im Pfad)", "glob.escape(t)", "t"),
    ("Live: tmp() ignoriert $CJ_PUNKTE_TMP", 'return os.environ.get(TMP_ENV) or "/tmp"  # MUT tmp_env', 'return "/tmp"  # MUT tmp_env', "live"),
    ("Live: tmp() nimmt eine leere Umgebungsvariable wörtlich", 'return os.environ.get(TMP_ENV) or "/tmp"  # MUT tmp_env', 'return os.environ.get(TMP_ENV, "/tmp")  # MUT tmp_env'),
    ("Live: __main__ liest das Takt-Protokoll von GESTERN", 'return os.path.join(tmp(), f"cj_takt_{tag}.log")  # MUT takt_pfad',
     "return os.path.join(tmp(), f\"cj_takt_{time.strftime('%Y-%m-%d', time.gmtime(time.time() - 86400))}.log\")  # MUT takt_pfad", "live"),
    ("Live: Takt-Protokoll fest unter /tmp", 'return os.path.join(tmp(), f"cj_takt_{tag}.log")  # MUT takt_pfad', 'return f"/tmp/cj_takt_{tag}.log"  # MUT takt_pfad', "live"),
    ("Live: cj_perp.log fest unter /tmp", 'pfad = pfad or os.path.join(tmp(), "cj_perp.log")  # MUT perp_pfad', 'pfad = pfad or "/tmp/cj_perp.log"  # MUT perp_pfad', "live"),
    ("Live: besuchte_seiten_lieferbar.log fest unter /tmp", 'os.path.join(tmp(), "besuchte_seiten_lieferbar.log")', '"/tmp/besuchte_seiten_lieferbar.log"', "live"),
    ("Live: Total = erster statt letzter Wert der Datei", "return t[-1] if t else None  # MUT total_letzter", "return t[0] if t else None  # MUT total_letzter", "live"),
    ("Live: Total = zweiter statt letzter Wert der Datei", "return t[-1] if t else None  # MUT total_letzter", "return t[+1] if t else None  # MUT total_letzter", "live"),
    ("Live: der Schalter --bericht ist tot (immer die Zeile)", 'if "--bericht" in argv:  # MUT cli_bericht', "if False:  # MUT cli_bericht", "live"),
    ("Live: --bericht ohne Total", ZB, "print(bericht(zl, tag, None, sweeps_heute(tag=tag)))  # MUT cli_bericht_args", "live"),
    ("Live: --bericht ohne Sweep-Seiten", ZB, "print(bericht(zl, tag, total_lesen(), 0))  # MUT cli_bericht_args", "live"),
    ("Live: __main__ ohne Total", ZZ, "print(zeile_heute(zl, tag, None, sweeps_heute(tag=tag)))  # MUT cli_zeile_args", "live"),
    ("Live: __main__ ohne Sweep-Seiten", ZZ, "print(zeile_heute(zl, tag, total_lesen(), 0))  # MUT cli_zeile_args", "live"),
    ("Live: __main__ ohne Total und ohne Sweep-Seiten", ZZ, "print(zeile_heute(zl, tag, None, 0))  # MUT cli_zeile_args", "live"),
    ("Live: Exit-Code 1 nach der Zeile", NUR_ZEILE, "sweeps_heute(tag=tag)))  # MUT cli_zeile_args\n    return 1", "live"),
    ("Live: ohne Takt-Protokoll heute keine Meldung", KEIN_TAKT, 'print("")\n        return 0', "live"),
    ("Live: ohne Takt-Protokoll heute Exit-Code 1", KEIN_TAKT, 'print("CJ-PUNKTE: kein Takt-Protokoll heute")\n        return 1', "live"),
    ("Hülle: --test wird nicht erkannt (die Kommandozeile läuft stattdessen als Messgerät)", 'if "--test" in argv:\n        test()', 'if "--test" not in argv:\n        test()'),
    ("Hülle: die Argumente werden falsch geschnitten (sys.argv[2:])", "argv = sys.argv[1:] if argv is None else argv", "argv = sys.argv[2:] if argv is None else argv"),
    ("Hülle: Exit-Code 1 nach dem Selbsttest", 'if "--test" in argv:\n        test()\n        return 0', 'if "--test" in argv:\n        test()\n        return 1'),
    ("Hülle: die Schlusszeile «Selbsttest N/N» wird nicht gedruckt", 'print(f"Selbsttest {n_ok[0]}/{n_ok[0]}")', "pass"),
    ("Hülle: __main__ startet nichts", 'if __name__ == "__main__":', 'if __name__ != "__main__":'),
    ("Hülle: --test-live wird ohne Argument gestartet (Selbsttest in jedem Kind-Prozess: Prozesslawine, vom Rekursionsschutz gestoppt)", 'if "--test-live" in argv:', 'if "--test-live" not in argv:'),
    ("Hülle: --test wird ohne Argument gestartet (Selbsttest in jedem Kind-Prozess: Prozesslawine, vom Rekursionsschutz gestoppt)", 'if "--test" in argv:\n        test()', 'if "--test" in argv or not argv:\n        test()'),
    ("Hülle: der Rekursionsschutz ($CJ_PUNKTE_TMP gesetzt → Abbruch) fehlt", "if os.environ.get(TMP_ENV):  # MUT rekursion", "if False:  # MUT rekursion"),
    # ── 9. Zeilenformat und Altregeln (Zweitprüfer 08.12.: most_common(4), Null-Preise, Warnschwelle, sweeps_heute)
    ("Zeile zeigt nur noch 2 Anteile", "pk.most_common(4)", "pk.most_common(2)"),
    ("Zeile zeigt 5 statt 4 Anteile", "pk.most_common(4)", "pk.most_common(5)"),
    ("Zeile zeigt die KLEINSTEN 4 Anteile", "pk.most_common(4)", "pk.most_common()[-4:]"),
    ("Zeile: Endung .mjs bleibt stehen", ".replace('.mjs', '')", ""),
    ("Zeile: Endung .py bleibt stehen", ".replace('.py', '')", ""),
    ("Zeile: Anteil mit einer Nachkommastelle", "{100 * p / summe:.0f} %", "{100 * p / summe:.1f} %"),
    ("Zeile: leere Summe teilt durch 0 (kein Schutz für ≈ 0)", " if summe else []  # MUT zeile_anteile", "  # MUT zeile_anteile"),
    ("Warnschwelle 0 (alles warnt)", "WARN_ANTEIL = 0.10", "WARN_ANTEIL = 0.0"),
    ("Warnschwelle 60 % (nichts warnt)", "WARN_ANTEIL = 0.10", "WARN_ANTEIL = 0.60"),
    ("Warnung umgekehrt (unter der Schwelle)", WARN, "warn = summe > 0 and verschwendet / summe < WARN_ANTEIL  # MUT warn"),
    ("Warnung bei leerer Summe teilt durch 0", WARN, "warn = verschwendet / summe > WARN_ANTEIL  # MUT warn"),
    ("Warnzeichen fehlt am Zeilenanfang", 'kopf = "⚠️ " if warn else ""', 'kopf = ""'),
    ("Ohne Ergebnis zählt nur cj_perpetual (Sweep-Seiten nicht)", 'OHNE_ERGEBNIS = ("cj_perpetual", "cj_trending_import")', 'OHNE_ERGEBNIS = ("cj_perpetual",)'),
    ("Ohne Ergebnis zählt nur cj_trending_import (cj_perpetual nicht)", 'OHNE_ERGEBNIS = ("cj_perpetual", "cj_trending_import")', 'OHNE_ERGEBNIS = ("cj_trending_import",)'),
    ("Standardpreis 5 statt 10", "STANDARD = 10 ", "STANDARD = 5 "),
    preis_mutant("cj_category_fill", 29), preis_mutant("cj_sku_import", 29), preis_mutant("cj_perpetual", 50), preis_mutant("cj_video_index", 50),
    preis_mutant("cj_order", 0), preis_mutant("cj_fulfill", 0), preis_mutant("cj_zahlung", 0), preis_mutant("versand_stillstand", 0),
    preis_mutant("paket_waechter", 0), preis_mutant("cj_dispute", 0), preis_mutant("bestell", 0), preis_mutant("cj_takt", 0),
    ("sweeps_heute: Tagesvergleich umgekehrt (zählt jeden ANDEREN Tag)", "heute = m.group(1) == tag  # MUT sweeps_tag", "heute = m.group(1) != tag  # MUT sweeps_tag"),
    ("sweeps_heute: zählt ohne Tagesvergleich", 'if heute and "API-Fehler code=1600300" in l:  # MUT sweeps_zeile', 'if "API-Fehler code=1600300" in l:  # MUT sweeps_zeile'),
    ("sweeps_heute: Zeilen vor dem ersten Zeitstempel zählen", "heute, z = False, 0", "heute, z = True, 0"),
    ("sweeps_heute: zählt jeden Fehlercode", '"API-Fehler code=1600300" in l', '"Fehler code=" in l'),
    ("sweeps_heute: ohne Tag gilt ein fester Tag statt heute", 'tag = tag or time.strftime("%Y-%m-%d", time.gmtime())\n    pfad', 'tag = tag or "1999-01-01"\n    pfad'),
]


def kopie(wurzel, mutant=None):
    """Legt <wurzel>/automation/cj_punkte_anteil.py an (Kopie, ggf. mutiert). → (Pfad, Fehlertext|None)"""
    ordner = os.path.join(wurzel, "automation")
    os.makedirs(ordner)
    ziel = os.path.join(ordner, MESSGERAET)
    shutil.copy(os.path.join(HIER, MESSGERAET), ziel)
    if mutant:
        _, alt, neu = mutant[:3]
        src = open(ziel, encoding="utf-8").read()
        if src.count(alt) != 1:
            return None, f"Anker {alt[:60]!r} kommt {src.count(alt)}× vor (nicht genau 1×) — Mutationsprobe nachziehen"
        mutiert = src.replace(alt, neu, 1)
        try:
            compile(mutiert, "<mutant>", "exec")  # ein Mutant, der nur an einem Syntaxfehler stirbt, bewiese nichts
        except SyntaxError as ex:
            return None, f"Mutant ist kein gültiger Python-Code ({ex.msg}) — Ersatztext prüfen"
        open(ziel, "w", encoding="utf-8").write(mutiert)
    return ziel, None


def selbsttest(pfad, cwd=None, flags=(), arg="--test"):
    """→ (Exit-Code, Ausgabe). Eigene Prozessgruppe: bei einer Zeitüberschreitung (120 s) stirbt die ganze Gruppe, nicht nur der Selbsttest — ein hängender Mutant lässt keine Enkel-Prozesse zurück."""
    p = subprocess.Popen([sys.executable, *flags, "-B", pfad, arg], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=cwd or os.path.dirname(pfad), start_new_session=True)
    try:
        out, _ = p.communicate(timeout=120)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        out, _ = p.communicate()
        return 124, "Zeitüberschreitung (120 s): " + (out or "")[-200:]
    return p.returncode, (out or "").strip()


def gruen(rc, out):
    """Grün = Exit 0 UND die Schlusszeile «Selbsttest N/N». Ein Exit 0 ohne sie heisst: der Selbsttest ist gar nicht gelaufen (z. B. ein Mutant am Aufrufweg)."""
    return rc == 0 and bool(SCHLUSS.search(out))


def ursache(out):
    """→ (True, «AssertionError: …») wenn eine PRÜFUNG des Selbsttests angeschlagen hat; sonst (False, letzte Zeile) = Absturz an anderer Stelle."""
    for zeile in out.splitlines():
        if zeile.startswith("AssertionError"):
            return True, zeile[:230]
    zeilen = out.splitlines()
    return False, (zeilen[-1] if zeilen else "(keine Ausgabe)")[:230]


def probe(i, m, wurzel):
    """Ein Mutant: → (Nummer, Name, Fehlertext|None, Ursache)"""
    pfad, f = kopie(os.path.join(wurzel, f"m{i}"), m)
    if f:
        return i, m[0], f"Mutant «{m[0]}»: {f}", ""
    live = len(m) > 3 and m[3] == "live"  # ein Live-Mutant muss schon der Prozess-Test ALLEIN erkennen (--test-live), nicht erst eine direkte Prüfung der Innenfunktionen (er läuft darum NUR so: --test enthält ihn ohnehin)
    rc, out = selbsttest(pfad, arg="--test-live" if live else "--test")
    if gruen(rc, out):
        return i, m[0], f"Mutant ÜBERLEBT: «{m[0]}» — {'der reine Live-Test (--test-live)' if live else 'der Selbsttest'} bleibt grün, obwohl die Bedingung fehlt", ""
    pruefung, text = ursache(out)
    if pruefung:
        return i, m[0], None, ("[live] " if live else "") + text
    if rc == 0 or SCHLUSS.search(out):  # die Hülle des Selbsttests ist kaputt (Exit 0 ohne Schlusszeile bzw. Exit ≠ 0 trotz Schlusszeile): das erkennt die Probe selbst
        return i, m[0], None, ("[Schlusszeile fehlt] " if rc == 0 else "[Exit ≠ 0 trotz Schlusszeile] ") + (out.splitlines() or ["(keine Ausgabe)"])[-1][:150]
    return i, m[0], f"Mutant «{m[0]}» ist rot durch einen ABSTURZ statt durch eine Prüfung ({text}) — den Selbsttest absturzsicher machen", text


def main():
    fehler, rot = [], []
    wurzel = tempfile.mkdtemp(prefix="cj_punkte_kopie_")
    try:
        for d in (MESSGERAET, os.path.basename(__file__)):
            try:
                py_compile.compile(os.path.join(HIER, d), cfile=os.path.join(wurzel, "pyc", d + "c"), doraise=True)  # Syntaxprüfung ohne Spuren im Repo
            except py_compile.PyCompileError as ex:
                fehler.append(f"Syntax {d}: {str(ex)[:160]}")
        rc, out = selbsttest(os.path.join(HIER, MESSGERAET))
        if not gruen(rc, out):
            fehler.append("Selbsttest am Original rot (oder ohne Schlusszeile): " + out[-300:])
        pfad, f0 = kopie(os.path.join(wurzel, "gruen"))
        rc, out = selbsttest(pfad)
        if not gruen(rc, out):
            fehler.append("Selbsttest an der Kopie (anderer Pfad) rot — fest verdrahteter Pfad? " + out[-300:])
        rc, out = selbsttest(pfad, cwd="/")
        if not gruen(rc, out):
            fehler.append("Selbsttest an der Kopie, aus einem fremden Arbeitsverzeichnis gestartet, rot — Pfad relativ zum Arbeitsverzeichnis? " + out[-300:])
        for ziel, wo in ((os.path.join(HIER, MESSGERAET), "Original"), (pfad, "Kopie")):
            rc, out = selbsttest(ziel, arg="--test-live")
            if not gruen(rc, out):
                fehler.append(f"Live-Test (--test-live) an der Kopie/am Original rot ({wo}): " + out[-300:])
        # python -O streicht jedes assert-Statement: der Selbsttest muss trotzdem grün sein (Original) und ein bekannt roter Mutant muss auch dort rot bleiben (sonst prüft ok() nichts)
        rc, out = selbsttest(pfad, flags=("-O",))
        if not gruen(rc, out):
            fehler.append("Selbsttest unter python -O rot: " + out[-300:])
        pfad_o, f_o = kopie(os.path.join(wurzel, "opt"), MUTANTEN[0])
        if f_o:
            fehler.append(f"-O-Probe: {f_o}")
        else:
            rc, out = selbsttest(pfad_o, flags=("-O",))
            if rc == 0:
                fehler.append("Mutant bleibt unter python -O grün — ok() des Selbsttests prüft per assert-Statement und ist unter -O wirkungslos")
            elif not ursache(out)[0]:
                fehler.append("-O-Probe: der Mutant ist unter python -O rot durch einen Absturz statt durch eine Prüfung: " + ursache(out)[1])
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            ergebnisse = sorted(ex.map(lambda im: probe(im[0], im[1], wurzel), enumerate(MUTANTEN)))
        for i, name, fehltext, text in ergebnisse:
            if fehltext:
                fehler.append(fehltext)
            else:
                rot.append((name, text))
    finally:
        shutil.rmtree(wurzel, ignore_errors=True)
    if "--ursachen" in sys.argv:
        print("\n".join(f"  rot: {n}\n       ← {t}" for n, t in rot))
    if fehler:
        print("TEST FEHLER (cj_punkte_anteil):\n  " + "\n  ".join(fehler))
        print(f"MUTATIONSPROBE: {len(rot)} von {len(MUTANTEN)} Mutanten rot durch eine Prüfung")
        return 1
    live_n = sum(1 for m in MUTANTEN if len(m) > 3 and m[3] == "live")
    print(f"TEST OK (cj_punkte_anteil): Selbsttest am Original, an einer Kopie und unter python -O grün · MUTATIONSPROBE: {len(rot)} von {len(MUTANTEN)} Mutanten rot, jeder durch eine Prüfung"
          f" (davon {live_n} Live-Mutanten schon im reinen Prozess-Test)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
