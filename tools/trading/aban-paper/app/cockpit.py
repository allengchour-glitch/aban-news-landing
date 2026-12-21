#!/usr/bin/env python3
"""Krypto-Cockpit — Live-Dashboard im Browser und Steuerung per Telegram, für Pilot, KI-Trader (Claude) und ETH-Sammler.

  py tools/trading/krypto_bot/cockpit.py            # startet http://127.0.0.1:8765 und öffnet den Browser
  py tools/trading/krypto_bot/cockpit.py --kein-browser --port 8765

Das Cockpit liest nur die Logbücher in data/ und den Zwischenspeicher der Markt-Infos und handelt nicht selbst.
/markt ist die Live-Ansicht im Stil einer Börse (Kerzen, Volumen, MA/BOLL, RSI, MACD, Orderbuch, Markttiefe, Trades, Märkte):
der Browser holt die Kurse direkt bei Binance (öffentliche Marktdaten, ohne Schlüssel). Einzige Aktion: der Not-Aus-Knopf (schliesst die Pilot-Positionen und stoppt alle Bots, wie stop.bat).
Es lauscht nur auf diesem PC (127.0.0.1), nicht im Netzwerk. Einzige Ausnahme: die HANDY-ANSICHT (fernsicht.py) — ein zweiter, NUR LESENDER Server mit Zugangsschlüssel für
das Heimnetz und einen privaten Tunnel (Tailscale). Sie ist ab Werk AUS und wird nur hier am PC (Karte «Handy-Ansicht») eingeschaltet.

Telegram-Steuerung (läuft mit, wenn TELEGRAM_BOT_TOKEN und TELEGRAM_CHAT_ID gesetzt sind). Im privaten Chat öffnet /start das Menü.
Die folgenden Auskünfte kommen nur auf Knopfdruck. Steuerbefehle wie /stop bleiben direkt verfügbar.
  /profit  Gewinn + offene Positionen · /status  Pilot heute · /konto  Wochenbericht · /ki  Claude-Einschätzung · /lage  Markt-Infos
  /news    die letzten News-Alarme (der News-Wächter läuft mit dem Cockpit alle 30 Minuten und meldet Hacks, gestoppte
           Abhebungen, Insolvenzen, Depegs, SEC/ETF und BTC/ETH-Delistings — nur Info, der Bot handelt nicht nach News)
  /uebersicht  Konto, Märkte, Satellit, Labor und Ampel in einem kurzen Text · /handy  Stand der Handy-Ansicht (/handy aus · /handy erneuern)
  /stop    Not-Aus: Positionen schliessen, alle Bots stoppen · /weiter  Not-Aus aufheben · /hilfe
"""
from __future__ import annotations

import argparse
import json
import ntpath
import queue
import os
import re
import secrets
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
from collections import deque
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
sys.path.insert(0, str(HIER.parent))
sys.path.insert(0, str(HIER.parent / "ki_bot"))

ROOT = HIER.parents[2]
DATA = ROOT / "data"
STOP = HIER.parent / "ki_bot" / "STOP"    # Not-Aus: nichts eröffnen, der Pilot schliesst seine Positionen
PAUSE = HIER.parent / "ki_bot" / "PAUSE"  # Auto-Handel aus: nichts handeln, Positionen bleiben
SEITE = HIER / "cockpit.html"
MARKT = HIER / "markt.html"
try:  # die Update-Module stehen absichtlich allein: ein Fehler darin darf das Cockpit nie lahmlegen
    import autoupdate as AU
    import pflege as PF
except Exception:  # noqa: BLE001
    AU = PF = None
try:  # das Satelliten-Modul steht ebenfalls allein: ein Fehler darin darf das Cockpit nie lahmlegen
    import satellit as SAT
except Exception:  # noqa: BLE001
    SAT = None
try:  # das Scalping-Labor (Papier) ebenso: ein Fehler darin darf das Cockpit nie lahmlegen
    import scalping_labor as SL
except Exception:  # noqa: BLE001
    SL = None
try:  # die Handy-Ansicht (nur lesend, ab Werk aus) steht ebenfalls allein: ein Fehler darin darf das Cockpit nie lahmlegen
    import fernsicht as FS
except Exception:  # noqa: BLE001
    FS = None
HILFE = ("Befehle: /profit Gewinn und Positionen · /status Pilot heute · /konto Wochenbericht · /ki Claude-Einschätzung · /lage Markt-Infos · "
         "/calls Telegram-Calls (Schatten-Bilanz) · /news News-Alarme · /scalp Scalping-Labor (Papier) · "
         "/uebersicht alles in Kürze · /handy Handy-Ansicht (aus · erneuern) · "
         "/stop Not-Aus (Positionen schliessen) · /weiter Not-Aus aufheben")


UMGEBUNG_PRAEFIXE = ("BINANCE_", "KI_BOT_", "KRYPTO_", "CALLS_", "TELEGRAM_", "ANTHROPIC_", "ETH_", "ALPACA_", "PILOT2_")


def _registry_lesen():
    """Windows: die Benutzer-Variablen, wie setx sie gerade gespeichert hat (HKCU\\Environment)."""
    import winreg
    out = {}
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
        i = 0
        while True:
            try:
                name, wert, _ = winreg.EnumValue(k, i)
            except OSError:
                break
            out[name] = str(wert)
            i += 1
    return out


def umgebung(basis=None, lesen=None):
    """Umgebung für Not-Aus, Knöpfe und Anzeige: os.environ, darüber die AKTUELLEN Benutzer-Variablen aus der Registry.
    Ein seit Tagen laufendes Cockpit sähe sonst einen Wechsel auf Echtgeld oder neue Schlüssel nicht (setx wirkt nur in
    neuen Prozessen) — und der Not-Aus würde das falsche Konto prüfen und «alles zu» melden."""
    env = dict(os.environ if basis is None else basis)
    if lesen is None:
        if os.name != "nt":
            return env
        lesen = _registry_lesen
    try:
        werte = lesen() or {}
    except OSError:
        return env
    for name, wert in werte.items():
        if name.upper().startswith(UMGEBUNG_PRAEFIXE):
            if wert:
                env[name.upper()] = wert
            else:
                env.pop(name.upper(), None)  # setx NAME "" = entfernt
    return env


def notaus_env_aktiv(env=None):
    env = umgebung() if env is None else env
    return STOP.exists() or env.get("KI_BOT_STOP", "") == "1"


def _wurzel():
    """Wurzel des Programms für Update-Anzeige und Update-Knopf: der Ordner über data/. (Liegt DATA anderswo, wie in den Tests, dann ein Ordner ohne Update-Dateien.)"""
    return DATA.parent if DATA.name == "data" else DATA / "_ohne_update"


def programm_version():
    """Nummer der Programmversion auf der Platte (tools/trading/VERSION.json), leer wenn unbekannt."""
    try:
        v = AU.lokale_version(_wurzel()) if AU else None
    except Exception:  # noqa: BLE001
        v = None
    return v["version"] if v else ""


VERSION_GELADEN = programm_version()   # die Version, mit der DIESES Cockpit-Fenster gestartet wurde: ein Update danach zeigt den Hinweis «neu öffnen»


def _json(name, standard):
    p = DATA / name
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else standard
    except ValueError:
        return standard


# ───────────────────────── Aktionen (Cockpit-Knopf und Telegram) ─────────────────────────
def notaus_an(schliessen=True, ausfuehren=None):
    """Not-Aus setzen und die Pilot-Positionen sofort schliessen (reduceOnly). Meldet je Markt, was WIRKLICH zu ist:
    «geschlossen» nur, wenn die Position danach 0 ist. Scheitert das Schliessen, bleibt der bisherige Stop an der Börse."""
    STOP.parent.mkdir(parents=True, exist_ok=True)
    STOP.write_text(datetime.now(timezone.utc).isoformat(timespec="seconds") + " Not-Aus (Cockpit/Telegram)\n", encoding="utf-8")
    if not schliessen:
        return "🛑 Not-Aus aktiv."
    import pilot as PI
    import sperre
    vorab, alles_zu = [], True
    try:
        gesperrt = sperre.lauf_sperre(warten=60, alt_nach=sperre.ALT_NACH_TOT)  # (16. Prüfung) eine tote Sperre (kein Herzschlag seit 150 s) hält den Not-Aus nicht auf
        gesperrt.__enter__()
    except sperre.Besetzt:
        gesperrt = None
        alles_zu = False  # ein anderer Lauf könnte gleichzeitig noch etwas aufgebaut haben → nicht «alles zu» melden
        # (17. Prüfung K4) die Sperre kann auch ein ABGESTÜRZTER Lauf hinterlassen haben: sie gilt erst nach ALT_NACH_TOT (150 s) ohne Herzschlag als tot — länger als die 60 s Wartezeit hier. Die Nachkontrolle unten
        # (Not-Aus-Modus) wartet darauf und schliesst Pilot 2.0 dann selbst; die Meldung sagt es.
        vorab.append("⚠️ Ein anderer Lauf hält die Sperre (oder ist abgestürzt: eine tote Sperre gilt erst nach 150 s als tot) — Not-Aus trotzdem ausgeführt; die Nachkontrolle schliesst Pilot 2.0, sobald die Sperre frei "
                     "oder tot ist. In 5 Minuten nochmals «Not-Aus» drücken.")
    try:
        env = umgebung()  # aktuelle Schalter + Schlüssel (auch PILOT2_*) aus der Einstellungsdatei, nicht die beim Start
        if ausfuehren is None:
            import broker_futures as BF

            def ausfuehren(e, symbol, gewicht):
                return BF.ausfuehren(e, env=env, symbol=symbol, gewicht=gewicht)
        zu, zeilen = PI.schliessen_alle(ausfuehren, env=env, ohne_p2=gesperrt is None)  # Sperre besetzt: P2 schliesst der andere Lauf
        alles_zu = alles_zu and zu
    finally:
        if gesperrt is not None:
            gesperrt.__exit__(None, None, None)
    zeilen = vorab + zeilen
    PI.lauf_merken(alles_zu, ["Not-Aus (Cockpit/Telegram)"] + zeilen, logbuch=DATA / "krypto-pilot.json")
    try:  # wie stop.bat: blieb bei Pilot 2.0 etwas unklar oder offen, versucht es die Nachkontrolle in jedem Takt nochmals
        if nachkontrolle_starten():
            zeilen.append("Nachkontrolle Pilot 2.0 läuft im Hintergrund (bis ~11 Minuten: klärt Unklares, schliesst nochmals) — "
                          "Status im Cockpit prüfen.")
    except Exception as ex:  # noqa: BLE001
        zeilen.append(f"⚠️ Nachkontrolle Pilot 2.0 nicht gestartet ({type(ex).__name__}) — zusätzlich stop.bat ausführen!")
    return ("🛑 Not-Aus aktiv." if alles_zu else "🛑 Not-Aus aktiv — ⚠️ NICHT ALLES GESCHLOSSEN!") + "\n" + "\n".join(zeilen)


def nachkontrolle_starten():
    """Wie stop.bat: nach dem Not-Aus die Nachkontrolle von Pilot 2.0 als eigenen Prozess im Hintergrund (bis ~11 Minuten:
    unklare Aufträge klären, in jedem Takt nochmals schliessen) — nur, wenn Pilot 2.0 einen Bestand hat. True = gestartet"""
    import pilot2_live as P2L
    if not Path(P2L.BESTAND).exists():
        return False
    threading.Thread(target=_skript, args=(["pilot.py", "--nachkontrolle"], P2L.NACHKONTROLLE_MAX_S + 600), daemon=True).start()
    return True


def pause_an():
    PAUSE.parent.mkdir(parents=True, exist_ok=True)
    PAUSE.write_text(datetime.now(timezone.utc).isoformat(timespec="seconds") + " Pause (Cockpit)\n", encoding="utf-8")
    return "⏸ Auto-Handel aus. Die Bots handeln nicht mehr; offene Positionen bleiben stehen, ihr Stop an der Börse bleibt aktiv. Sofort schliessen: roter Not-Aus-Knopf."


def notaus_aus():
    for d in (STOP, PAUSE):
        if d.exists():
            d.unlink()
    return "✅ Not-Aus aufgehoben. Der nächste Lauf handelt wieder."


# ───────────────────────── Knöpfe (nur fest eingetragene Aktionen, kein beliebiger Befehl) ─────────────────────────
# Name → (Skript und Argumente, Zeitlimit in Sekunden, Titel)
AKTIONEN = {
    "probe": (["pilot.py", "--lauf", "--trocken"], 300, "Pilot – Probelauf ohne Aufträge"),
    # Handels-Läufe nie nach Minuten hart beenden (ein Abbruch zwischen Auftrag und Stop liesse eine Position ohne Schutz);
    # die Skripte haben eigene Zeitlimits je Anfrage. 1 Std. ist nur das Netz unter dem Netz.
    "handeln": (["pilot.py", "--lauf"], 3600, "Pilot – jetzt handeln"),
    "ki": (["ki_trader.py", "--lauf"], 900, "Claude fragen"),
    "sparplan": (["eth_sammler.py", "--lauf"], 3600, "ETH-Sparplan ausführen"),
    "infos": (["infos.py"], 600, "Markt-Infos aktualisieren"),
    "backtest": (["pilot.py", "--backtest"], 600, "Backtest rechnen"),
    "selbsttest": ([], 900, "Selbsttest"),
    "aufgabe": ([], 60, "Täglich automatisch einrichten"),
    "autostart_an": ([], 60, "Cockpit-Autostart einschalten"),
    "autostart_aus": ([], 60, "Cockpit-Autostart ausschalten"),
    "heilen": ([], 1500, "Alles prüfen und reparieren"),
    "heilen_auto": ([], 1500, "Automatische Prüfung (ohne Probelauf)"),
    "update": ([], 600, "Update holen"),
    "bericht": ([], 120, "Wochenbericht aufs Handy"),
    "auto_an": ([], 10, "Auto-Handel an"),
    "risiko_1": ([], 10, "Risiko-Stufe 1× (Standard)"),
    "risiko_1_5": ([], 10, "Risiko-Stufe 1,5×"),
    "risiko_1_75": ([], 10, "Risiko-Stufe 1,75×"),
    "risiko_2": ([], 10, "Risiko-Stufe 2×"),
    "auto_aus": ([], 10, "Auto-Handel aus"),
}
SELBSTTESTS = ["test_pilot.py", "test_sammler.py", "test_infos.py", "test_binance.py", "test_profit.py", "test_calls.py",
              "test_pilot2_plan.py", "test_pilot2_live.py", "test_pilot2_streng.py", "test_testnetz_pruefung.py"]
PROTOKOLL = deque(maxlen=40)
_LAUFEND, _SPERRE = {}, threading.Lock()  # Name → Startzeit


def _skript(args, zeit):
    """Ein Bot-Skript als eigenen Prozess starten (wie von Hand), Ausgabe einsammeln."""
    env = dict(umgebung(), PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    try:
        r = subprocess.run([sys.executable, str(HIER / args[0]), *args[1:]], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=zeit, cwd=str(ROOT), env=env)
        return r.returncode == 0, (r.stdout + ("\n" + r.stderr if r.stderr.strip() else "")).strip()
    except subprocess.TimeoutExpired:
        return False, f"Abgebrochen: länger als {zeit} Sekunden."


AUFGABE = "Krypto-Pilot"
AUFGABE_CP = "Krypto-Cockpit-Start"  # Autostart (Besitzer 05.11.: «cockpit autostart ja»): das Cockpit unsichtbar bei der Anmeldung und alle 15 Minuten starten; läuft es schon, passiert nichts
CP_STARTER = "cockpit-start-still.vbs"  # startet cockpit-start-still.bat ohne sichtbares Fenster (wscript //B)
CP_BAT = "cockpit-start-still.bat"  # cockpit.py --autostart: kein Browser, kein Fenster
CP_AUS = "krypto-cockpit-autostart-aus.txt"  # data/: der Besitzer hat den Autostart ausgeschaltet (Knopf oder diese Datei): die Selbstheilung legt die Aufgabe dann NICHT neu an
CP_MIN = 15  # so oft (Minuten) wiederholt die Aufgabe den Start: holt ein Cockpit zurück, das sich nach einem Programm-Update beendet hat oder abgestürzt ist
AUFGABE_NK = "Krypto-Pilot-Nachkontrolle"  # (17. Prüfung W4) zweite Aufgabe: alle 10 Minuten und bei der Anmeldung die Nachkontrolle von Pilot 2.0


def _befehl(cmd, zeit):
    """Fester Befehl (Liste, keine Shell) mit gesammelter Ausgabe."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=zeit, cwd=str(ROOT))
        return r.returncode == 0, (r.stdout + ("\n" + r.stderr if r.stderr.strip() else "")).strip() or "(keine Ausgabe)"
    except FileNotFoundError as ex:
        return False, f"Programm nicht gefunden: {ex.filename}"
    except subprocess.TimeoutExpired:
        return False, f"Abgebrochen: länger als {zeit} Sekunden."


def aufgabe_befehl():
    """Einfacher Rückfall: täglich 02:30 krypto-auto.bat «auto» (Windows-Standard: nicht auf Akku, verpasst = verpasst)."""
    bat = HIER / "krypto-auto.bat"
    return ["schtasks", "/create", "/sc", "daily", "/st", "02:30", "/tn", AUFGABE, "/tr", f'"{bat}" auto', "/f"]


def aufgabe_xml():
    """Aufgabe als XML: täglich 02:30, AUCH AUF AKKU, und ein verpasster Lauf (PC aus/Schlaf) wird beim nächsten Start
    nachgeholt (StartWhenAvailable). Läuft nur, wenn der Benutzer angemeldet ist — wie die einfache Variante."""
    from xml.sax.saxutils import escape
    bat = escape(str(HIER / "krypto-auto.bat"))
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Krypto-Pilot: täglicher Lauf (krypto-auto.bat auto)</Description></RegistrationInfo>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>2026-01-01T02:30:00</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByDay><DaysInterval>1</DaysInterval></ScheduleByDay>
    </CalendarTrigger>
  </Triggers>
  <Principals><Principal id="Author"><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <ExecutionTimeLimit>PT1H</ExecutionTimeLimit>
    <Enabled>true</Enabled>
  </Settings>
  <Actions Context="Author">
    <Exec><Command>{bat}</Command><Arguments>auto</Arguments></Exec>
  </Actions>
</Task>
"""


NK_LEBT = "krypto-nachkontrolle-lebt.txt"      # Lebenszeichen: krypto-auto.bat «nachkontrolle» schreibt es bei JEDEM Start (data/) — fehlt es zu lange, läuft der unsichtbare Starter nicht (Windows Script Host gesperrt, Virenscanner, Pfad)
NK_RC = "krypto-nachkontrolle-rc.txt"          # (18. Prüfung K5) die Bat schreibt hier NACH der Nachkontrolle «<Zeit> rc=N»: 0 = in Ordnung, 3 = Warnung (schon gemeldet), alles andere = Absturz von pilot.py
NK_LEBT_MAX_MIN = 30                           # drei verpasste Takte der Aufgabe (alle 10 Minuten) — dann steht die Ampel auf Rot
NK_ENDE_MAX_MIN = 15                           # (19. Prüfung K5) so lange darf ein Durchgang höchstens laufen, bevor «nie zu Ende gegangen» gilt (normal: Sekunden bis wenige Minuten; die Aufgabe startet alle 10 Minuten)
NK_DURCHGANG_MAX_MIN = 5                       # (20. Prüfung, klein 1) so lange darf ein einzelner Durchgang höchstens laufen (Wiederholungs-Budget 60 s + Anfragen); ist der Rückgabewert dann noch älter als NK_LEBT_MAX_MIN, gingen die letzten Durchgänge nie zu Ende
NK_SERIE = "krypto-nachkontrolle-serie.json"   # (20. Prüfung) `pilot.py --nachkontrolle --einmal` führt hier Buch über die Reihe gleichartiger Durchgänge: {art: ok|warnung|besetzt, anzahl, seit, zeit}
NK_WARN_ROT = 2                                # so viele Durchgänge IN FOLGE mit Warnung (Rückgabewert 3) sind eine Dauerwarnung → rot; ein einzelner bleibt grau (⚠) mit Text
NK_BESETZT_ROT = 4                             # so viele Durchgänge in Folge «Lauf-Sperre besetzt» (Rückgabewert 0) → rot: der Tageslauf braucht Minuten, die lange Nachkontrolle höchstens 11,5 — mehr als 2 in Folge sind kein Zufall, der Halter steht (z. B. angeklicktes Konsolenfenster)
NK_SERIE_VORSPRUNG_MIN = 2                     # (Code-Review der R20) liegt der letzte Eintrag der Reihe mehr als so viele Minuten VOR dem Rückgabewert der Bat, hat die Bat danach einen Durchgang beendet, der `pilot.py` gar nicht aufrief (`:nk_ohne_buch`, kein Buch → rc=0): die Reihe ist überholt und zählt nicht
NK_STARTER = "krypto-nachkontrolle-still.vbs"  # startet krypto-auto.bat «nachkontrolle» ohne sichtbares Fenster (alle 10 Minuten ein Konsolenfenster würde stören — und dazu verleiten, die Aufgabe abzuschalten)


def aufgabe_befehl_nk():
    """Einfacher Rückfall der Nachkontroll-Aufgabe: alle 10 Minuten der unsichtbare Starter (wscript → krypto-auto.bat «nachkontrolle»)."""
    return ["schtasks", "/create", "/sc", "minute", "/mo", "10", "/tn", AUFGABE_NK, "/tr", f'wscript.exe //B //Nologo "{HIER / NK_STARTER}"', "/f"]


def _anmelde_benutzer():
    """«RECHNER\\Benutzer» der laufenden Anmeldung (Windows: USERDOMAIN\\USERNAME), sonst None. Ein Anmelde-Auslöser OHNE Benutzer gilt für JEDEN Benutzer und lässt sich nur mit Administratorrechten anlegen
    (schtasks: «Zugriff verweigert») — mit dem eigenen Benutzer geht er ohne."""
    d_, u_ = os.environ.get("USERDOMAIN"), os.environ.get("USERNAME")
    return f"{d_}\\{u_}" if d_ and u_ else None


def aufgabe_xml_nk(benutzer=None):
    """(17. Prüfung W4) Die Nachkontrolle von Pilot 2.0 hatte keinen eigenen Takt: sie lief nur hinter dem Tageslauf (krypto-auto.bat) und nach «Jetzt handeln». Starb die Bat mit dem Prozess (Fenster zu, Neustart),
    blieb ein unvermerkter oder unfertiger Markt bis zum nächsten Tageslauf (02:30) ohne Stop. Diese Aufgabe startet krypto-auto.bat «nachkontrolle» (über den unsichtbaren Starter krypto-nachkontrolle-still.vbs) alle 10 Minuten UND bei jeder
    Anmeldung — ohne Vermerk im Buch ist sie nach einer Sekunde fertig. Auch auf Akku, nie zwei Instanzen zugleich."""
    from xml.sax.saxutils import escape
    vbs = escape(str(HIER / NK_STARTER))
    benutzer = _anmelde_benutzer() if benutzer is None else benutzer
    # Anmelde-Auslöser nur MIT Benutzer (sonst Administratorrechte nötig → die ganze XML-Variante scheiterte und es bliebe die einfache ohne Anmeldung); ohne Benutzer fehlt er — StartWhenAvailable holt den Takt nach dem Einschalten nach
    logon = f"\n    <LogonTrigger><Enabled>true</Enabled><UserId>{escape(benutzer)}</UserId></LogonTrigger>" if benutzer else ""
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Krypto-Pilot: Nachkontrolle von Pilot 2.0 (alle 10 Minuten und, wenn der Benutzer bekannt ist, bei der Anmeldung; ohne sichtbares Fenster; ohne Vermerk sofort fertig)</Description></RegistrationInfo>
  <Triggers>
    <TimeTrigger>
      <Repetition><Interval>PT10M</Interval></Repetition>
      <StartBoundary>2026-01-01T00:03:00</StartBoundary>
      <Enabled>true</Enabled>
    </TimeTrigger>{logon}
  </Triggers>
  <Principals><Principal id="Author"><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <ExecutionTimeLimit>PT30M</ExecutionTimeLimit>
    <Enabled>true</Enabled>
  </Settings>
  <Actions Context="Author">
    <Exec><Command>wscript.exe</Command><Arguments>//B //Nologo "{vbs}"</Arguments></Exec>
  </Actions>
</Task>
"""


def _aufgabe_nk_einrichten(befehl, td):
    """Die Nachkontroll-Aufgabe: erst XML, sonst die einfache Variante. → (ok, Text). Scheitert sie, geht die tägliche trotzdem."""
    datei = Path(td) / "krypto-pilot-nachkontrolle.xml"
    datei.write_text(aufgabe_xml_nk(), encoding="utf-16")
    ok, text = befehl(["schtasks", "/create", "/tn", AUFGABE_NK, "/xml", str(datei), "/f"], 60)
    if ok:
        return True, "Nachkontrolle: alle 10 Minuten und bei der Anmeldung (Aufgabe «" + AUFGABE_NK + "»)."
    ok2, text2 = befehl(aufgabe_befehl_nk(), 60)
    if ok2:
        return True, ("Nachkontrolle: alle 10 Minuten (einfache Variante, Aufgabe «" + AUFGABE_NK + "») — OHNE die Einstellungen «auch auf Akku» und «verpassten Lauf nachholen»: "
                      "auf einem Laptop im Akkubetrieb läuft sie dann nicht, und nach dem Einschalten wartet sie auf den nächsten Takt.")
    return False, "⚠️ Die Nachkontroll-Aufgabe ließ sich nicht einrichten (" + (text2 or text or "?").strip()[:120] + ") — ohne sie läuft die Nachkontrolle nur hinter dem Tageslauf."


def aufgabe_einrichten(befehl=None, ordner=None):
    """Erst die XML-Variante (Akku + nachholen); geht die nicht, die einfache. Dazu (zuerst, best effort) die Nachkontroll-Aufgabe. → (ok, Text)."""
    befehl = befehl or _befehl
    import tempfile
    with tempfile.TemporaryDirectory(dir=ordner) as td:
        nk_ok, nk_text = _aufgabe_nk_einrichten(befehl, td)  # zuerst: der letzte Befehl bleibt der der täglichen Aufgabe
        datei = Path(td) / "krypto-pilot-aufgabe.xml"
        datei.write_text(aufgabe_xml(), encoding="utf-16")
        ok, text = befehl(["schtasks", "/create", "/tn", AUFGABE, "/xml", str(datei), "/f"], 60)
    if ok:
        return True, ("✅ Eingerichtet: täglich 02:30 startet krypto-auto.bat (Aufgabe «" + AUFGABE + "»), auch auf Akku. "
                      "War der PC aus oder im Ruhezustand, läuft er beim nächsten Start nach.\n" + nk_text + "\n" + text)
    ok2, text2 = befehl(aufgabe_befehl(), 60)
    if ok2:
        return True, ("✅ Eingerichtet (einfache Variante): täglich 02:30 startet krypto-auto.bat. Achtung: Windows startet sie dann "
                      "nicht auf Akku und holt verpasste Läufe nicht nach.\n" + nk_text + "\n" + text2)
    return False, "❌ Einrichten fehlgeschlagen:\n" + text + "\n" + text2 + "\n" + nk_text


def aufgabe_befehl_cp():
    """Einfacher Rückfall der Autostart-Aufgabe: alle 15 Minuten der unsichtbare Starter (ohne Anmelde-Auslöser: der braucht den Benutzer, siehe aufgabe_xml_cp)."""
    return ["schtasks", "/create", "/sc", "minute", "/mo", str(CP_MIN), "/tn", AUFGABE_CP, "/tr", f'wscript.exe //B //Nologo "{HIER / CP_STARTER}"', "/f"]


def aufgabe_xml_cp(benutzer=None):
    """Autostart des Cockpits (Besitzer 05.11.: «cockpit autostart ja»): startet cockpit-start-still.vbs (→ cockpit-start-still.bat → `cockpit.py --autostart`) bei der Anmeldung (mit 30 Sekunden Vorlauf fürs Netz) und danach
    alle 15 Minuten, ohne sichtbares Fenster, auch auf Akku, nie zwei Instanzen der Aufgabe. Läuft das Cockpit schon, beendet sich der Start sofort; so holt die Wiederholung ein Cockpit zurück, das sich nach einem
    Programm-Update beendet hat oder abgestürzt ist. Ohne bekannten Benutzer fehlt der Anmelde-Auslöser (er bräuchte Administratorrechte), die Wiederholung genügt dann."""
    from xml.sax.saxutils import escape
    vbs = escape(str(HIER / CP_STARTER))
    benutzer = _anmelde_benutzer() if benutzer is None else benutzer
    logon = f"\n    <LogonTrigger><Enabled>true</Enabled><UserId>{escape(benutzer)}</UserId><Delay>PT30S</Delay></LogonTrigger>" if benutzer else ""
    return f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo><Description>Krypto-Cockpit: unsichtbarer Autostart (bei der Anmeldung und alle {CP_MIN} Minuten; läuft das Cockpit schon, passiert nichts)</Description></RegistrationInfo>
  <Triggers>
    <TimeTrigger>
      <Repetition><Interval>PT{CP_MIN}M</Interval></Repetition>
      <StartBoundary>2026-01-01T00:07:00</StartBoundary>
      <Enabled>true</Enabled>
    </TimeTrigger>{logon}
  </Triggers>
  <Principals><Principal id="Author"><LogonType>InteractiveToken</LogonType><RunLevel>LeastPrivilege</RunLevel></Principal></Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <ExecutionTimeLimit>PT10M</ExecutionTimeLimit>
    <Enabled>true</Enabled>
  </Settings>
  <Actions Context="Author">
    <Exec><Command>wscript.exe</Command><Arguments>//B //Nologo "{vbs}"</Arguments></Exec>
  </Actions>
</Task>
"""


def autostart_gewollt(env=None, daten=None):
    """Soll das Cockpit beim Anmelden von selbst starten? Ab Werk JA (Besitzer 05.11.). Aus mit: Knopf «Cockpit-Autostart ausschalten», Datei data\\krypto-cockpit-autostart-aus.txt oder `setx KRYPTO_AUTOSTART aus`."""
    env = os.environ if env is None else env
    if str(env.get("KRYPTO_AUTOSTART", "")).strip().lower() in ("aus", "0", "nein", "off", "false"):
        return False
    return not ((Path(daten) if daten else DATA) / CP_AUS).exists()


def autostart_einrichten(befehl=None, daten=None, ordner=None):
    """Legt die Autostart-Aufgabe an (erst die XML-Variante mit Anmeldung, sonst die einfache alle 15 Minuten) und nimmt den Ausschalter weg. → (ok, Text).
    Legt NIE etwas an, wenn die beiden Startdateien in diesem Ordner fehlen (eine Aufgabe auf eine fehlende Datei wäre nur Lärm)."""
    befehl = befehl or _befehl
    fehlt = [n for n in (CP_STARTER, CP_BAT) if not (HIER / n).exists()]
    if fehlt:
        return False, "❌ Autostart nicht eingerichtet: " + ", ".join(fehlt) + " fehlt in diesem Ordner — bitte das neueste ZIP entpacken oder das automatische Update abwarten."
    d = Path(daten) if daten else DATA
    try:
        (d / CP_AUS).unlink()
    except FileNotFoundError:
        pass
    except OSError as ex:
        return False, f"❌ Autostart: die Ausschalt-Datei {CP_AUS} lässt sich nicht entfernen ({type(ex).__name__})."
    import tempfile
    with tempfile.TemporaryDirectory(dir=ordner) as td:
        datei = Path(td) / "krypto-cockpit-start.xml"
        datei.write_text(aufgabe_xml_cp(), encoding="utf-16")
        ok, text = befehl(["schtasks", "/create", "/tn", AUFGABE_CP, "/xml", str(datei), "/f"], 60)
    if ok:
        return True, ("✅ Cockpit-Autostart ein: das Cockpit startet unsichtbar bei der Anmeldung und prüft alle " + str(CP_MIN) + " Minuten, ob es noch läuft (Aufgabe «" + AUFGABE_CP + "»). "
                      "Ausschalten: Knopf «Cockpit-Autostart ausschalten».")
    ok2, text2 = befehl(aufgabe_befehl_cp(), 60)
    if ok2:
        return True, ("✅ Cockpit-Autostart ein (einfache Variante, Aufgabe «" + AUFGABE_CP + "»): alle " + str(CP_MIN) + " Minuten wird geprüft, ob das Cockpit läuft; ohne den Anmelde-Auslöser "
                      "und ohne «auch auf Akku»: nach dem Anmelden dauert es bis zu " + str(CP_MIN) + " Minuten, auf einem Laptop im Akkubetrieb startet es nicht.")
    return False, "❌ Autostart: Einrichten fehlgeschlagen (" + (text2 or text or "?").strip()[:160] + ")"


def autostart_ausschalten(befehl=None, daten=None):
    """Schaltet den Autostart aus: erst die Ausschalt-Datei (damit die Selbstheilung die Aufgabe nicht neu anlegt), dann die Aufgabe löschen. → (ok, Text).
    Das gerade laufende Cockpit bleibt bis zum Abmelden oder Neustart (Fenster gibt es keins: Task-Manager → Details → python.exe, oder abmelden)."""
    befehl = befehl or _befehl
    d = Path(daten) if daten else DATA
    try:
        d.mkdir(parents=True, exist_ok=True)
        (d / CP_AUS).write_text("Cockpit-Autostart ausgeschaltet. Diese Datei löschen oder den Knopf «Cockpit-Autostart einschalten» drücken, um ihn wieder einzuschalten.\n", encoding="utf-8")
    except OSError as ex:
        return False, f"❌ Autostart bleibt an: die Ausschalt-Datei lässt sich nicht schreiben ({type(ex).__name__})."
    ok, text = befehl(["schtasks", "/delete", "/tn", AUFGABE_CP, "/f"], 30)
    if ok:
        return True, "✅ Cockpit-Autostart aus: die Aufgabe «" + AUFGABE_CP + "» ist gelöscht und wird nicht neu angelegt. Das jetzt laufende Cockpit bleibt bis zum Abmelden oder Neustart."
    if aufgabe_da(befehl, AUFGABE_CP) is False:
        return True, "✅ Cockpit-Autostart aus: die Aufgabe gab es schon nicht mehr, sie wird nicht neu angelegt."
    return False, "❌ Autostart: Löschen der Aufgabe fehlgeschlagen (" + (text or "?").strip()[:160] + "). Die Ausschalt-Datei liegt; Aufgabenplanung → «" + AUFGABE_CP + "» von Hand löschen."


def cockpit_laeuft(port, timeout=8.0):
    """Läuft auf 127.0.0.1:<port> schon ein Krypto-Cockpit? Fragt /api/stand und erkennt es an der Antwort (ein anderes Programm auf dem Port zählt nicht). Nur lesend.
    Nötig, weil Windows beim Binden eines Ports, der schon belegt ist, nicht immer einen Fehler meldet: zwei Cockpits sollen nie zugleich laufen."""
    import http.client
    c = None
    try:
        c = http.client.HTTPConnection("127.0.0.1", int(port), timeout=timeout)
        c.request("GET", "/api/stand")
        r = c.getresponse()
        if r.status != 200:
            return False
        d = json.loads(r.read(4_000_000).decode("utf-8", "replace"))
        return isinstance(d, dict) and "gesundheit" in d
    except Exception:  # noqa: BLE001 — jede Störung heisst «läuft nicht (erkennbar)»
        return False
    finally:
        if c is not None:
            try:
                c.close()
            except Exception:  # noqa: BLE001
                pass


def port_belegt(port, timeout=1.5):
    """Hört auf 127.0.0.1:<port> IRGENDETWAS? (Nur ein Verbindungsversuch, es wird nichts gesendet.)"""
    import socket
    try:
        with socket.create_connection(("127.0.0.1", int(port)), timeout=timeout):
            return True
    except OSError:
        return False


def version_jetzt(wurzel=None):
    """Die Programmversion der Installation (VERSION.json) oder None."""
    if AU is None:
        return None
    try:
        v = AU.lokale_version(wurzel or _wurzel())
    except Exception:  # noqa: BLE001
        return None
    return v["version"] if v else None


def neustart_noetig(start_version, jetzt_version, laufend):
    """Soll sich das unsichtbare Cockpit beenden, damit die Aufgabe es mit der neuen Fassung neu startet? Nur wenn sich die Version geändert hat und gerade keine Knopf-Aktion läuft."""
    return bool(start_version and jetzt_version and start_version != jetzt_version and not laufend)


def neustart_wacht(srv, start_version, minuten=10.0, schlafen=time.sleep, runden=None, version=None):
    """Hintergrundfaden des unsichtbaren Cockpits: sieht er nach einem Update eine neue Programmversion, beendet er den Server (die Aufgabe startet das Cockpit innerhalb von CP_MIN Minuten neu)."""
    version = version or version_jetzt
    n = 0
    while runden is None or n < runden:
        schlafen(minuten * 60)
        n += 1
        with _SPERRE:
            laufend = bool(_LAUFEND)
        if neustart_noetig(start_version, version(), laufend):
            print("Neue Programmversion installiert: das Cockpit beendet sich, die Aufgabe startet es neu.", flush=True)
            srv.shutdown()
            return True
    return False


def aufgabe_da(befehl=None, name=None):
    """True/False auf Windows, None anderswo. name: die Aufgabe (Standard: die tägliche; AUFGABE_NK = die Nachkontrolle)."""
    if os.name != "nt" and befehl is None:
        return None
    ok, _ = (befehl or _befehl)(["schtasks", "/query", "/tn", name or AUFGABE], 20)
    return ok


def aufgabe_ziel(befehl=None, name=None, datei="krypto-auto.bat"):
    """Der Pfad der Datei `datei`, die die Windows-Aufgabe (Standard: die tägliche) wirklich startet: aus `schtasks /query /tn <Name> /xml`
    (<Command> und <Arguments>; die einfache und die XML-Variante schreiben ihn dorthin). None, wenn er sich nicht SICHER lesen lässt
    (nicht Windows, Aufgabe fehlt, kein Laufwerks- oder Netzpfad zu `datei`). Nur lesen: die Aufgabe wird hier nie verändert."""
    if os.name != "nt" and befehl is None:
        return None
    ok, text = (befehl or _befehl)(["schtasks", "/query", "/tn", name or AUFGABE, "/xml"], 10)  # kürzer als bei aufgabe_da: bleibt die Aufgabenplanung hängen, soll die Anzeige nicht lange warten
    if not ok:
        return None
    import html
    for teil in re.findall(r"<(?:Command|Arguments)>(.*?)</(?:Command|Arguments)>", text, re.S):
        t = html.unescape(teil)
        i = t.lower().rfind(datei.lower())
        if i < 0:
            continue
        pfad = t[t.rfind('"', 0, i) + 1:i + len(datei)].strip()  # ein Pfad in Anführungszeichen beginnt hinter dem letzten davor, sonst am Anfang
        if re.match(r"^(?:[A-Za-z]:[\\/]|\\\\)", pfad):
            return pfad
    return None


def _winpfad(s):
    """Vergleichsform eines Windows-Pfads: klein, nur Rückstriche, ohne «\\\\?\\». Zeichen ausserhalb von ASCII fallen weg: schtasks schreibt in der
    Zeichentafel der Konsole, ein «ü» im Ordnernamen darf keinen falschen Alarm auslösen (ein echter Unterschied zeigt sich an den übrigen Zeichen)."""
    s = ntpath.normcase(ntpath.normpath(str(s).strip().strip('"')))
    if s.startswith("\\\\?\\"):
        s = s[4:]
    return "".join(c for c in s if ord(c) < 128)


def _datei_da(pfad):
    return os.path.exists(pfad)


def _selbe_datei(a, b):
    return os.path.samefile(a, b)


def _soll_cp():
    """Die Datei in DIESEM Ordner, auf die die Autostart-Aufgabe zeigen muss (der unsichtbare Starter)."""
    return HIER / CP_STARTER


def _soll_ziele():
    """Die Dateien in DIESEM Ordner, auf die die beiden Aufgaben zeigen müssen: (täglicher Start, Starter der Nachkontrolle)."""
    return HIER / "krypto-auto.bat", HIER / NK_STARTER


def aufgabe_lage(ziel, soll, existiert=None, gleich=None):
    """Zeigt die Aufgabe auf DIESE Kopie des Programms? ziel = Pfad aus der Aufgabe (oder None), soll = die Datei in diesem Ordner.
    → None (nicht beurteilbar) | «gleich» | «anders» (eine andere Kopie, die Datei gibt es dort) | «weg» (die Datei gibt es nicht mehr).
    Eine andere Schreibweise derselben Datei (8.3-Name, Verknüpfung) zählt als gleich."""
    if not ziel:
        return None
    if _winpfad(ziel) == _winpfad(soll):
        return "gleich"
    existiert, gleich = existiert or _datei_da, gleich or _selbe_datei
    try:
        if existiert(ziel):
            return "gleich" if existiert(soll) and gleich(ziel, soll) else "anders"
    except OSError:
        return None
    return "weg" if str(ziel).isascii() else "anders"  # mit «ü» o. ä. kann die Ausgabe von schtasks verstümmelt sein: dann sagen wir nur «anders», nie «weg»


HEIL_HINWEISE = {
    "Futures-Schlüssel (Pilot)": "Testnetz-Schlüssel anlegen, setx BINANCE_FUTURES_API_KEY und BINANCE_FUTURES_API_SECRET, neues Fenster (siehe LIES-MICH).",
    "Claude (KI-Trader)": "optional: neuen Schlüssel auf console.anthropic.com anlegen, setx ANTHROPIC_API_KEY, neues Fenster.",
    "Letzter Lauf mit Aufträgen": "der Grund steht in dieser Zeile; der nächste Lauf gleicht die Position selbst wieder an.",
    "Letzter Pilot-Lauf": "läuft der tägliche Start? In der Windows-Aufgabenplanung «Krypto-Pilot» das letzte Ausführungsergebnis ansehen.",
    "Telegram-Calls mitlesen": "optional, kann ignoriert werden.",
    "Risiko-Stufe": "im Block «Risiko-Stufe (Hebel)» auf 1× oder 1,75× stellen.",
}


def _punkte_jetzt():
    """Die Gesundheits-Ampel aus den frischen Dateien, wie das Cockpit sie zeigt."""
    return gesundheit(umgebung(), _json("krypto-pilot.json", {"entscheide": [], "kontostand": []}),
                      _json("ki-trader.json", {"entscheide": []}))


def selbstheilung(starter=None, befehl=None, punkte_lesen=None, mit_probelauf=True):
    """«Alles prüfen und reparieren»: heilt NUR, was ohne Handel und ohne Geld heilbar ist: fehlende Windows-Aufgaben anlegen
    (nur bei Auto-Handel AN), veraltete Markt-Infos auffrischen, dazu ein Prüflauf ohne Aufträge, der die ganze Kette testet
    (Schlüssel, Börse, Entscheid). NIE: Aufträge senden, Risiko-Stufe ändern, Schlüssel anfassen, Auto-Handel ein- oder ausschalten.
    Was sich so nicht heilen lässt, steht danach mit einer Anweisung da. → (ok, Text); ok, wenn jeder versuchte Schritt gelang.
    mit_probelauf=False: ohne den Prüflauf (die automatische Prüfung beim Start und nach dem Tageslauf: der Tageslauf war der Test)."""
    starter = starter or _skript
    punkte_lesen = punkte_lesen or _punkte_jetzt
    vor = {x["name"]: x for x in punkte_lesen()}
    rot_vor = [n for n, x in vor.items() if x["ok"] is False]
    z = ["🩹 Prüfung und Reparatur (sendet keine Aufträge). Vorher rot: " + (", ".join(rot_vor) if rot_vor else "nichts") + "."]
    ok_alles = True
    # 1) fehlende Windows-Aufgaben (nur wenn sie wirklich FEHLEN; «läuft nicht» ist etwas anderes und bleibt als Hinweis stehen)
    fehlt = [n for n in ("Täglicher Start (Aufgabenplanung)", "Nachkontrolle (Aufgabenplanung)")
             if vor.get(n, {}).get("ok") is False and "fehlt" in str(vor[n].get("text", ""))]
    if fehlt:
        if notaus_env_aktiv() or PAUSE.exists():
            z.append("⏸ Aufgaben NICHT angelegt: Auto-Handel ist aus (Not-Aus oder Pause). Erst einschalten, dann nochmals.")
        elif os.name != "nt" and befehl is None:
            z.append("ℹ️ Die Aufgabenplanung gibt es nur unter Windows (Linux/Mac: crontab).")
        else:
            ok, text = aufgabe_einrichten(befehl)
            _AUFGABE_CACHE["zeit"] = 0.0  # Ampel sofort neu prüfen
            grund = next((l.strip() for l in text.splitlines() if l.strip() and "fehlgeschlagen" not in l), "")
            z.append("✅ Aufgabenplanung eingerichtet: täglicher Start und Nachkontrolle." if ok
                     else "❌ Aufgabenplanung: Einrichten fehlgeschlagen" + (f" — {grund[:200]}" if grund else ""))
            ok_alles = ok_alles and ok
    # 1b) Autostart des Cockpits (Besitzer 05.11.): fehlt die Aufgabe und ist der Autostart nicht ausgeschaltet, anlegen. Das hat mit Handel nichts zu tun, gilt also auch bei Pause und Not-Aus.
    _cp_name = "Cockpit-Autostart (Aufgabenplanung)"
    if vor.get(_cp_name, {}).get("ok") is False and "fehlt" in str(vor[_cp_name].get("text", "")) and autostart_gewollt():
        if os.name != "nt" and befehl is None:
            pass  # die Aufgabenplanung gibt es nur unter Windows (die Zeile gibt es dort auch nicht)
        else:
            ok, text = autostart_einrichten(befehl)
            _CP_CACHE["zeit"] = 0.0
            grund = next((l.strip() for l in text.splitlines() if l.strip() and "fehlgeschlagen" not in l), "")
            z.append("✅ Cockpit-Autostart eingerichtet." if ok else "❌ Cockpit-Autostart: Einrichten fehlgeschlagen" + (f" — {grund[:200]}" if grund else ""))
            ok_alles = ok_alles and ok
    # 2) veraltete Markt-Infos (öffentliche Daten, ohne Schlüssel)
    if vor.get("Markt-Infos", {}).get("ok") is False:
        ok, text = starter(["infos.py"], 600)
        z.append("✅ Markt-Infos aufgefrischt." if ok else "❌ Markt-Infos: " + (text.strip().splitlines() or ["?"])[-1][:200])
        ok_alles = ok_alles and ok
    # 3) Prüflauf ohne Aufträge: testet Schlüssel, Börse und Entscheid in einem
    if mit_probelauf:
        ok, text = starter(["pilot.py", "--lauf", "--trocken"], 300)
        letzte = (text.strip().splitlines() or ["keine Ausgabe"])[-1][:200]
        z.append(("✅ Prüflauf ohne Aufträge ok: " if ok else "❌ Prüflauf ohne Aufträge FEHLGESCHLAGEN: ") + letzte)
        ok_alles = ok_alles and ok
    # Danach: was bleibt, mit Anweisung
    nach = punkte_lesen()
    rest = [x for x in nach if x["ok"] is False or x.get("warnung")]
    if rest:
        z.append("Danach noch offen:")
        for x in rest:
            z.append(f" {'✗' if x['ok'] is False else '⚠'} {x['name']}: {x['text']}"
                     + (f"  → {HEIL_HINWEISE[x['name']]}" if x["name"] in HEIL_HINWEISE else ""))
    else:
        z.append("Danach: alles in Ordnung.")
    return ok_alles, "\n".join(z)


def aktion(name, starter=None, befehl=None, update=None):
    """Führt eine Knopf-Aktion aus → Protokoll-Eintrag {zeit, aktion, titel, ok, text}. starter, befehl, update: für Tests."""
    if name not in AKTIONEN:
        raise KeyError(name)
    args, zeit, titel = AKTIONEN[name]
    with _SPERRE:
        if name in _LAUFEND:
            return {"aktion": name, "titel": titel, "ok": False, "text": "Läuft schon — bitte warten.", "besetzt": True}
        _LAUFEND[name] = time.time()
    try:
        starter = starter or _skript
        if name == "auto_an":
            ok, text = True, notaus_aus().replace("Not-Aus aufgehoben", "Auto-Handel an")
        elif name == "auto_aus":
            ok, text = True, pause_an()
        elif name.startswith("risiko_"):
            import pilot_kern as K
            stufe = {"risiko_1": 1.0, "risiko_1_5": 1.5, "risiko_1_75": 1.75, "risiko_2": 2.0}[name]
            gesetzt = umgebung().get("KRYPTO_RISIKO")
            if gesetzt:  # zuerst prüfen: sonst läge eine nie bestätigte Stufe gespeichert und wirkte später still
                ok, text = False, (f"KRYPTO_RISIKO={gesetzt} ist als Umgebungsvariable gesetzt und hat Vorrang — NICHTS geändert. "
                                   "Erst entfernen (setx KRYPTO_RISIKO \"\"), dann nochmals wählen.")
            else:
                K.EINSTELLUNGEN.parent.mkdir(parents=True, exist_ok=True)
                K.EINSTELLUNGEN.write_text(json.dumps({"risiko": stufe, "geaendert": datetime.now(timezone.utc).isoformat(timespec="seconds")}) + "\n",
                                           encoding="utf-8")
                r = K.risiko({}, K.EINSTELLUNGEN)
                ok, text = True, (f"Risiko-Stufe {r['stufe']:g}×: Schwankungsziel {r['ziel_vol'] * 100:.0f} %, Hebel höchstens {r['max_hebel']:g}×. "
                                  "Gilt ab dem nächsten Lauf." + ("" if stufe == 1 else " Achtung: im Test deutlich tiefere Einbrüche als mit 1×."))
        elif name == "handeln" and (notaus_env_aktiv() or PAUSE.exists()):
            ok, text = False, ("Not-Aus ist aktiv — erst Auto-Handel einschalten." if notaus_env_aktiv()
                               else "Auto-Handel ist aus (Pause) — erst einschalten.")
        elif name == "selbsttest":
            teile, ok = [], True
            for t in SELBSTTESTS:
                o, out = starter([t], zeit)
                ok = ok and o
                teile.append(f"{t}: {out.strip().splitlines()[-1] if out.strip() else 'keine Ausgabe'}")
            text = "\n".join(teile)
        elif name == "aufgabe":
            if os.name != "nt" and befehl is None:
                ok, text = False, ("Die Aufgabenplanung gibt es nur unter Windows. Linux/Mac: crontab -e und eintragen:\n"
                                   f"30 2 * * * cd {ROOT} && {sys.executable} tools/trading/krypto_bot/pilot.py --lauf")
            else:
                ok, text = aufgabe_einrichten(befehl)
                _AUFGABE_CACHE["zeit"] = 0.0  # Ampel sofort neu prüfen, nicht erst nach 5 Minuten
        elif name == "autostart_an":
            if os.name != "nt" and befehl is None:
                ok, text = False, "Die Aufgabenplanung gibt es nur unter Windows. Linux/Mac: das Cockpit mit `python3 tools/trading/krypto_bot/cockpit.py --autostart` aus dem Anmeldeskript starten."
            else:
                ok, text = autostart_einrichten(befehl)
                _CP_CACHE["zeit"] = 0.0  # Ampel sofort neu prüfen
        elif name == "autostart_aus":
            ok, text = autostart_ausschalten(befehl)
            _CP_CACHE["zeit"] = 0.0
        elif name == "heilen":
            ok, text = selbstheilung(starter=starter, befehl=befehl)
        elif name == "heilen_auto":
            ok, text = selbstheilung(starter=starter, befehl=befehl, mit_probelauf=False)
        elif name == "update" and update is None and befehl is None and not (ROOT / ".git").exists():
            # Das ZIP-Paket hat kein Git: das Programm holt sich das geprüfte Paket selbst (autoupdate.py, Probelauf in einer Kopie, Rückweg bei Fehlern)
            if AU is None:
                ok, text = False, "Das Update-Modul (autoupdate.py) fehlt — bitte das neueste ZIP entpacken."
            else:
                r = AU.einspielen(wurzel=_wurzel(), env=umgebung(), hand=True)
                ok, text = r["ok"], r["text"]
                if r["ergebnis"] == "eingespielt":
                    text += "\n\n→ Cockpit-Fenster schliessen und cockpit.bat neu starten, damit alles wirkt."
        elif name == "update" and update is not None:
            r = update()
            ok, text = r["ok"], r["text"]
            if r["ergebnis"] == "eingespielt":
                text += "\n\n→ Cockpit-Fenster schliessen und cockpit.bat neu starten, damit alles wirkt."
        elif name == "update":
            # Die Bots schreiben eingecheckte Kursdateien (tools/trading/daten) bei jedem Lauf neu; als «lokale Änderung»
            # würden sie git pull blockieren. Es sind nur Zwischenspeicher — der nächste Lauf lädt sie frisch.
            (befehl or _befehl)(["git", "checkout", "--", "tools/trading/daten"], 60)
            ok, text = (befehl or _befehl)(["git", "pull", "--ff-only"], zeit)
            if ok and "Already up to date" not in text and "Bereits aktuell" not in text:
                text += "\n\n→ Neue Version geladen. Cockpit-Fenster schliessen und cockpit.bat neu starten, damit alles wirkt."
            elif not ok:
                text = "Update fehlgeschlagen (eigene Änderungen im Ordner? Internet? Anmeldung bei GitHub?):\n" + text
        elif name == "bericht":
            import pilot as PI
            import signale as SG
            t = PI.wochenbericht(PI.lies(), datetime.now(timezone.utc).date().isoformat(), erzwingen=True)
            ok, text = bool(t), t or "Noch kein Kontostand — erst ein Lauf mit Futures-Schlüssel."
            if t and SG.push(t + "\nKeine Anlageberatung."):
                text += "\n\n→ Über ntfy gesendet."
        else:
            ok, text = starter(args, zeit)
            if name == "handeln":  # (16. Prüfung) wie krypto-auto.bat: danach die Nachkontrolle von Pilot 2.0 (klärt Unklares, holt fehlende Stops nach, auch nach einem Zeitlimit-Abbruch)
                try:
                    nachkontrolle_starten()
                except Exception:  # noqa: BLE001 — nicht startbar: der nächste Lauf prüft ohnehin
                    pass
            if name == "backtest":
                _BACKTEST.clear()  # neue Kursdateien: Diagramm beim nächsten Abruf neu rechnen (nicht erst nach Neustart)
    finally:
        with _SPERRE:
            _LAUFEND.pop(name, None)
    e = {"zeit": datetime.now(timezone.utc).isoformat(timespec="seconds"), "aktion": name, "titel": titel, "ok": ok, "text": text[-6000:]}
    PROTOKOLL.appendleft(e)
    return e


# ───────────────────────── Profit (Binance-Konto, nur lesen) ─────────────────────────
_PROFIT, _PROFIT_SPERRE = {"zeit": 0.0, "daten": None}, threading.Lock()


def profit_stand(max_alter=14.0, abrufen=None):
    """Profit vom Konto, höchstens alle max_alter Sekunden neu abgefragt (mehrere offene Fenster teilen sich den Abruf)."""
    with _PROFIT_SPERRE:
        if _PROFIT["daten"] is None or time.time() - _PROFIT["zeit"] > max_alter:
            if abrufen is None:
                import profit as PR
                abrufen = PR.abrufen
            try:
                _PROFIT["daten"] = abrufen()
            except Exception as ex:  # noqa: BLE001
                _PROFIT["daten"] = {"hinweis": f"Profit nicht lesbar: {type(ex).__name__}"}
            _PROFIT["zeit"] = time.time()
        return _PROFIT["daten"]


# ───────────────────────── Daten fürs Cockpit ─────────────────────────
_BACKTEST = {}


def backtest_kurven():
    """Pilot (BTC 150 + ETH 200 + MVRV-Bremse) gegen Bitcoin halten ab 2019 — nur aus dem Zwischenspeicher, einmal je Start."""
    if "k" in _BACKTEST:
        return _BACKTEST["k"]
    try:
        import info_pruefung as IP
        import pilot_kern as K
        import pilot_pruefung as P
        daten = HIER.parent / "daten"
        if not ((daten / "BTC-USD_hlc.json").exists() and (daten / "ETH-USD_hlc.json").exists()):
            _BACKTEST["k"] = None
            return None
        tage, ((hb, lb, cb), (he, le, ce)) = P.ausrichten([P.ohlc("BTC-USD"), P.ohlc("ETH-USD")])
        zb = IP.filter_z(K.roh_hebel(cb, n_sma=150), *IP.bremsen("mvrv_tief", IP.flaggen("btc", tage, nur_speicher=True)))
        ze = IP.filter_z(K.roh_hebel(ce, n_sma=200), *IP.bremsen("mvrv_tief", IP.flaggen("eth", tage, nur_speicher=True)))
        a = next(i for i, t in enumerate(tage) if t >= "2019-01-01")
        wb, _ = P.lauf(zb, hb, lb, cb, a, len(cb), K.STOP_SIGMA)
        we, _ = P.lauf(ze, he, le, ce, a, len(ce), K.STOP_SIGMA)
        halten = [cb[i] / cb[a - 1] for i in range(a - 1, len(cb))]  # echtes Halten (Spot), kein Perpetual mit Funding
        t = tage[a:]
        schritt = max(1, len(t) // 400)  # höchstens ~400 Punkte
        mix = P.mix_taeglich(wb, we)  # täglich neu aufgeteilt, wie live
        _BACKTEST["k"] = {"Pilot": [[t[i], round(mix[i], 4)] for i in range(0, len(t), schritt)],
                          "BTC halten": [[t[i], round(halten[i], 4)] for i in range(0, len(t), schritt)]}
    except Exception:  # noqa: BLE001
        _BACKTEST["k"] = None
    return _BACKTEST["k"]


def konto_anteil(env):
    """Welcher Teil des Kontos der Pilot einsetzt (KI_BOT_ANTEIL, Standard 0,5). Die Testzahlen je Stufe gelten für das GANZE Konto —
    bei 50 % wirken Rendite und Einbruch aufs Gesamtkonto etwa halb so stark. None, wenn nicht lesbar."""
    try:
        import broker_futures as BF
        return BF.einstellungen(env)["anteil"]
    except Exception:  # noqa: BLE001
        return None


def stufen_test():
    """Testzahlen je Risiko-Stufe für Anzeige und Rückfrage. Quelle: der Max-Profit-Prüfstand (ab 2020 und ab 2022, dazu die
    Wahrscheinlichkeit eines Jahres mit Einbruch unter −60 %); fehlt eine Stufe dort, der ältere Hebel-Prüfstand (ab 2019)."""
    mp = _json("krypto-maxprofit-pruefung.json", {}).get("kandidaten", {})
    hb = _json("krypto-hebel-pruefung.json", {}).get("varianten", {})
    out = {}
    for st, kand, alt in ((1.0, "F-1", "B alles × 1×"), (1.5, "F-1.5", "B alles × 1.5×"), (1.75, "F-1.75", None), (2.0, "F-2", "B alles × 2×")):
        k = mp.get(kand)
        if k and all(x in k for x in ("cagr_oos", "einbruch_oos", "cagr_2022", "einbruch_2022")):
            out[f"{st:g}"] = {"2020–heute": {"cagr": k["cagr_oos"], "einbruch": k["einbruch_oos"]},
                              "2022–heute": {"cagr": k["cagr_2022"], "einbruch": k["einbruch_2022"]}}
            if k.get("p_einbruch60") is not None:
                out[f"{st:g}"]["p60"] = k["p_einbruch60"]
        elif alt:
            v = hb.get(alt, {})
            out[f"{st:g}"] = {f: {"cagr": v[f]["cagr"], "einbruch": v[f]["einbruch"]} for f in ("2019–heute", "2022–heute") if f in v}
        else:
            out[f"{st:g}"] = {}
    return out


def stand(env=None):
    env = umgebung() if env is None else env
    import ki_trader as KT
    import pilot as PI
    lb = _json("krypto-pilot.json", {"entscheide": [], "kontostand": []})
    lb.setdefault("entscheide", [])
    lb.setdefault("kontostand", [])
    maerkte = {}
    for e in lb["entscheide"]:
        maerkte[e.get("markt", "BTC")] = e
    ks = PI.kontostand_modus(lb["kontostand"])  # Testnetz und Echtgeld nie mischen
    konto = None
    if ks:
        jetzt, start, spitze = ks[-1]["kapital"], ks[0]["kapital"], max(x["kapital"] for x in ks)
        vor7 = [x for x in ks if (datetime.fromisoformat(ks[-1]["tag"]) - datetime.fromisoformat(x["tag"])).days >= 7]
        konto = {"wert": jetzt, "seit_start": jetzt / start - 1 if start else None,
                 "seit_woche": jetzt / vor7[-1]["kapital"] - 1 if vor7 and vor7[-1]["kapital"] else None,
                 "unter_hoch": jetzt / spitze - 1 if spitze else None, "start_tag": ks[0]["tag"],
                 "modus": ks[-1].get("modus", "testnetz")}
    auftraege = []
    for p in reversed(_json("ki-bot-broker.json", [])):
        if p.get("broker") != "binance-futures":
            continue
        for a in p.get("auftraege", []):
            auftraege.append({"zeit": p["zeit"], "symbol": p.get("symbol"), "modus": p.get("modus"), "trocken": p.get("trocken"),
                              "seite": a.get("seite"), "menge": a.get("menge"), "nur_verkleinern": a.get("reduce_only"),
                              "status": a.get("status") or a.get("fehler") or ("trocken" if p.get("trocken") else ""),
                              "fehler": bool(a.get("fehler"))})
        if p.get("hinweis") and not p.get("auftraege"):
            auftraege.append({"zeit": p["zeit"], "symbol": p.get("symbol"), "modus": p.get("modus"), "hinweis": p["hinweis"]})
        if len(auftraege) >= 25:
            break
    try:
        import infos as I
        lage = I.lagebild(nur_speicher=True)
    except Exception:  # noqa: BLE001
        lage = {}
    ki = _json("ki-trader.json", {"entscheide": []})
    vgl = {}
    if ki.get("entscheide"):
        try:
            reihen = KT.kurse_laden(offline=True)
            vgl = KT.vergleich(ki, lb["entscheide"], {c: dict(reihen[c]) for c in KT.COINS})
        except Exception:  # noqa: BLE001
            vgl = {}
    import pilot_kern as K
    risiko = {"stufe": K.risiko()["stufe"], "test": stufen_test(), "anteil": konto_anteil(env)}
    sam = _json("eth-sammler.json", {})
    echt_futures = (env.get("BINANCE_FUTURES_TESTNET") or "true").strip().lower() == "false" and env.get("KI_BOT_ECHTGELD", "") == "JA, MIT ECHTEM GELD"
    echt_spot = (env.get("BINANCE_TESTNET") or "true").strip().lower() == "false" and env.get("KI_BOT_ECHTGELD", "") == "JA, MIT ECHTEM GELD"
    buch = sam.get("echtgeld" if echt_spot else "testnetz", {"kaeufe": [], "gestakt": []})
    kaeufe = buch.get("kaeufe", [])
    sammler = None
    if kaeufe:
        # «unklar» gebuchte Käufe (Antwort verloren) haben 0 ETH: aus Ø-Preis und Gewinn heraushalten, getrennt zeigen
        klar = [k for k in kaeufe if not k.get("unklar")]
        unklar = [k for k in kaeufe if k.get("unklar")]
        usdt, eth = sum(k["usdt"] for k in klar), sum(k["eth"] for k in klar)
        sammler = {"kaeufe": len(kaeufe), "eingesetzt": round(usdt, 2), "eth": round(eth, 6), "schnitt": round(usdt / eth, 2) if eth else None,
                   "gestakt": round(sum(s["eth"] for s in buch.get("gestakt", [])), 4), "letzte": kaeufe[-8:],
                   "unklar": len(unklar), "unklar_usdt": round(sum(k["usdt"] for k in unklar), 2),
                   "modus": "ECHTGELD" if echt_spot else "TESTNETZ"}
    gesund = gesundheit(env, lb, ki)
    kurse = kurse_stand()
    return {"zeit": datetime.now(timezone.utc).isoformat(timespec="seconds"), "modus": "ECHTGELD" if echt_futures else "TESTNETZ",
            "modus_spot": "ECHTGELD" if echt_spot else "TESTNETZ",
            "gesundheit": gesund,
            "notaus": notaus_env_aktiv(env), "pause": PAUSE.exists(), "maerkte": [markt_mit_stop(maerkte[m]) for m in PI.MAERKTE if m in maerkte], "konto": konto,
            "kontostand": [[x["tag"], x["kapital"]] for x in ks], "auftraege": auftraege, "lage": lage,
            "ki": {"letzter": ki["entscheide"][-1] if ki.get("entscheide") else None, "vergleich": vgl,
                   "kosten": round(sum(x.get("kosten_usd", 0) for x in ki.get("entscheide", [])), 2),
                   "modelle": KT.kosten_uebersicht(_json(KT.KOSTEN_BUCH.name, {}))},  # Anfragen und Kosten je Modell (Entscheide UND Calls), live
            "sammler": sammler, "backtest": backtest_kurven(), "risiko": risiko, "telegram": bool(env.get("TELEGRAM_BOT_TOKEN") and env.get("TELEGRAM_CHAT_ID")),
            "calls": calls_stand(), "programm": {"geladen": VERSION_GELADEN, "auf_platte": programm_version()},
            "satellit": satellit_stand(env), "scalp": scalp_stand(env), "kurse": kurse[0], "kurse_schnitt": kurse[1]}


def markt_mit_stop(e):
    """Pilot-Markt fürs Cockpit mit dem Stop an der Börse: `stop` = was der letzte Lauf WIRKLICH gesetzt hat (broker.stop), sonst None (ehrlich «kein Stop bekannt»);
    `stop_berechnet` = der Stop aus der Regel (stop_long/stop_short), nur als Hinweis, nicht bestätigt. Ändert den Eintrag im Logbuch nie (Kopie)."""
    e = dict(e)
    b = e.get("broker") if isinstance(e.get("broker"), dict) else {}
    s = b.get("stop")
    e["stop"] = float(s) if isinstance(s, (int, float)) and not isinstance(s, bool) and s > 0 else None
    h = e.get("hebel")
    roh = e.get("stop_long") if isinstance(h, (int, float)) and h > 0 else e.get("stop_short") if isinstance(h, (int, float)) and h < 0 else None
    e["stop_berechnet"] = float(roh) if isinstance(roh, (int, float)) and not isinstance(roh, bool) and roh > 0 else None
    return e


def satellit_stand(env=None):
    """Satelliten-Angaben fürs Cockpit — nur lesen, nie ein Absturz: None, wenn das Modul fehlt oder nichts lesbar ist. Sonst Schalter, Ziele der letzten Entscheidung,
    Positionen (mit Stop), ausgestoppte Coins und der nächste Entscheidungstag. Ein unlesbares Buch steht als `hinweis`, die Listen sind dann leer."""
    if SAT is None:
        return None
    try:
        env = umgebung() if env is None else env
        import broker_futures as BF
        cfg = BF.einstellungen(env)
        ein = SAT.einstellung(env)
        buch, hinweis = SAT.lesen()
        heute = datetime.now(timezone.utc).date().isoformat()
        return {"aus": bool(ein["aus"]), "grund": ein["grund"], "anteil": ein["anteil"], "echtgeld": bool(cfg["echtgeld"]), "hat_schluessel": bool(cfg["key"] and cfg["secret"]),
                "hinweis": hinweis or "", "entschieden": buch["entschieden"],
                "ziele": [{"symbol": s, "gewicht": w} for s, w in buch["ziele"].items()],
                "positionen": [{"symbol": f, "spot": p.get("spot"), "menge": p.get("menge"), "stop": p.get("stop"), "seit": p.get("seit"), "stop_anteil": p.get("stop_anteil")}
                               for f, p in buch["positionen"].items()],
                "ausgestoppt": [{"symbol": f, "tag": t} for f, t in buch["ausgestoppt"].items()],
                "naechster_tag": SAT.naechster_entscheidungstag(heute),
                "letzter_lauf": buch["letzter_lauf"] if isinstance(buch["letzter_lauf"], dict) else None}
    except Exception:  # noqa: BLE001 — eine Anzeige darf das Cockpit nie stören
        return None


def scalp_stand(env=None):
    """Scalping-Labor (Papier) fürs Cockpit — nur lesen, nie ein Absturz und nie eine Datei anfassen: None, wenn das Modul fehlt oder nichts lesbar ist.
    Sonst Schalter, die 8 Bücher (Markt × Stufe k) mit der Erwartung des Prüfstands, das vorab festgelegte Urteil, die letzten Handel und die mittleren Kosten je Trade."""
    if SL is None:
        return None
    try:
        env = umgebung() if env is None else env
        ein = SL.einstellung(env)
        buch, hinweis = SL.lesen(beiseite=False)
        d = SL.cockpit_daten(buch)
        mit = [z for z in d["zeilen"] if z["n"]]
        kosten = sum(z["kosten_bp"] * z["n"] for z in mit) / sum(z["n"] for z in mit) if mit else None
        ok, text, warn = SL.ampel(buch, env=env)
        return {"aus": bool(ein["aus"]), "grund": ein["grund"], "hinweis": hinweis or "", "gelaufen": bool(mit) or bool(d["letzter_lauf"]),
                "zeilen": d["zeilen"], "urteil": d["urteil"], "letzter_lauf": d["letzter_lauf"], "letzte_trades": d["letzte_trades"], "daten_ab": d["daten_ab"],
                "kosten_bp": None if kosten is None else round(abs(kosten), 2), "ampel": {"ok": ok, "text": text, "warnung": warn}}
    except Exception:  # noqa: BLE001 — eine Anzeige darf das Cockpit nie stören
        return None


def kurse_stand(tage=90):
    """Schlusskurse der letzten `tage` Tage und der gleitende Schnitt (BTC 150, ETH 200 Tage, wie der Pilot) fürs Preis-Diagramm — NUR aus dem Offline-Zwischenspeicher,
    nie aus dem Netz. → ({"BTC": [[tag, schluss], …]}, {"BTC": [[tag, schnitt], …]}); bei jedem Fehler leere Angaben."""
    try:
        import ki_trader as KT
        import pilot as PI
        import pilot_kern as K
        reihen = KT.kurse_laden(offline=True)
        kurse, schnitt = {}, {}
        for markt, (_sym, _yahoo, n) in PI.MAERKTE.items():
            r = reihen.get(markt.lower())
            if not r:
                continue
            p = [float(x[1]) for x in r]
            s = K.sma(p, n)
            ab = max(0, len(r) - tage)
            kurse[markt] = [[r[i][0], round(p[i], 2)] for i in range(ab, len(r))]
            schnitt[markt] = [[r[i][0], round(s[i], 2)] for i in range(ab, len(r)) if s[i] is not None]
        return kurse, schnitt
    except Exception:  # noqa: BLE001
        return {}, {}


def calls_stand():
    """Telegram-Calls fürs Cockpit: Schatten-Bilanz je Gruppe, letzte Calls, Prüfung (None, wenn nie eingerichtet)."""
    import calls_kopierer as CK
    if not ((DATA / "calls-kopierer.json").exists() or (DATA / "calls-pruefung.json").exists()):
        return None
    try:
        return CK.stand(DATA / "calls-kopierer.json", DATA / "calls-pruefung.json")
    except Exception as ex:  # noqa: BLE001
        return {"hinweis": f"Calls nicht lesbar: {type(ex).__name__}", "gruppen": {}, "letzte": []}


_AUFGABE_CACHE = {"zeit": 0.0, "wert": None}
_CP_CACHE = {"zeit": 0.0, "wert": None, "ziel": None}  # Autostart-Aufgabe: wie _AUFGABE_CACHE (5 Minuten), getrennt, damit die anderen Zeilen unberührt bleiben


def nk_serie(jetzt=None):
    """(20. Prüfung) Die Reihe gleichartiger Durchgänge der Nachkontrolle (data/krypto-nachkontrolle-serie.json, von `pilot.py --nachkontrolle --einmal` geführt) → {art, anzahl, seit, zeit}
    oder None, wenn die Datei fehlt, kaputt oder älter als NK_LEBT_MAX_MIN ist (dann sagt sie nichts über die Gegenwart)."""
    jetzt = time.time() if jetzt is None else jetzt
    try:
        d = json.loads((DATA / NK_SERIE).read_text())
        serie = {"art": str(d["art"]), "anzahl": int(d["anzahl"]), "seit": float(d["seit"]), "zeit": float(d["zeit"])}
    except Exception:  # noqa: BLE001 — fehlt/kaputt: keine Reihe
        return None
    return serie if 0 <= jetzt - serie["zeit"] <= NK_LEBT_MAX_MIN * 60 else None


def _letzter_auftragsfehler():
    """Fehlertext des jüngsten gescheiterten Futures-Auftrags (die Antwort von Binance), nur lesend aus dem Broker-Protokoll.
    Der Gesundheits-Punkt sagte bisher nur «mindestens ein Auftrag scheiterte»; der Grund stand weiter unten bei «Letzte Aufträge»."""
    try:
        protokoll = _json("ki-bot-broker.json", [])
        for p in reversed(protokoll if isinstance(protokoll, list) else []):
            if not isinstance(p, dict) or p.get("broker") != "binance-futures" or p.get("trocken"):
                continue
            for a in p.get("auftraege", []):
                if isinstance(a, dict) and a.get("fehler"):
                    return " ".join(f"{p.get('symbol', '?')} {a.get('seite', '')} {a.get('menge', '')}: {a['fehler']}".split())
    except Exception:  # noqa: BLE001 — eine Anzeige darf das Cockpit nie stören
        pass
    return ""


def gesundheit(env, lb, ki, heute=None):
    """Ampel-Liste: was läuft, was fehlt. Jeder Punkt: {name, ok (True/False/None = Info), text}; ein grauer Punkt mit warnung=True ist eine WARNUNG (zählt in der Kopfzeile mit)."""
    heute = heute or datetime.now(timezone.utc).date()
    punkte = []

    def p(name, ok, text, warnung=False):
        punkte.append({"name": name, "ok": ok, "text": text, **({"warnung": True} if warnung else {})})

    p("Futures-Schlüssel (Pilot)", bool(env.get("BINANCE_FUTURES_API_KEY") and env.get("BINANCE_FUTURES_API_SECRET")),
      "gesetzt" if env.get("BINANCE_FUTURES_API_KEY") else "fehlt — ohne Schlüssel nur Probeläufe")
    import pilot_kern as _K
    stufe = _K.risiko(env if env.get("KRYPTO_RISIKO") else None)["stufe"]
    echt_f = (env.get("BINANCE_FUTURES_TESTNET") or "true").strip().lower() == "false" and env.get("KI_BOT_ECHTGELD", "") == "JA, MIT ECHTEM GELD"
    sl = f"{stufe:g}".replace(".", ",") + "×"
    if stufe <= 1.0:
        p("Risiko-Stufe", True, f"{sl} (Standard)")
    elif stufe <= 1.75:
        p("Risiko-Stufe", None, f"{sl}: mehr Rendite, aber tiefere Einbrüche — im Rückblick bis zu −53 % (1,75×)")
    elif echt_f:
        p("Risiko-Stufe", False, f"{sl} mit ECHTEM GELD: der Test mit Zufallsjahren bestand 2× nicht (8 % der Jahre tiefer als −60 %) — auf höchstens 1,75× stellen")
    else:
        p("Risiko-Stufe", None, f"{sl}: bestand den Test nicht (8 % der Zufallsjahre tiefer als −60 %) — im Testnetz erlaubt, für echtes Geld nicht empfohlen", warnung=True)
    try:  # Handelstempo: wie gross und wie schnell der Pilot aufbaut (Testnetz-Turbo oder vorsichtig) — nur Anzeige
        import broker_futures as _BF
        _c = _BF.einstellungen(env)
        _anteil, _auftrag = f"{_c['anteil'] * 100:.0f} %", f"{_c['max_auftrag']:,.0f}".replace(",", "'")
        if _c["tempo"] == "turbo":
            p("Handelstempo", None, f"Turbo (Testnetz): {_anteil} des Kontos als Grundlage, Aufbau in einem Lauf (Auftrag bis {_auftrag} USDT) — vorsichtiger: setx KRYPTO_TEMPO normal")
        else:
            p("Handelstempo", None, f"vorsichtig: {_anteil} des Kontos, höchstens {_auftrag} USDT je Auftrag" + (" (echtes Geld: immer vorsichtig)" if _c["echtgeld"] else " — Turbo im Testnetz: setx KRYPTO_TEMPO \"\""))
    except Exception:  # noqa: BLE001 — eine Anzeige darf das Cockpit nie stören
        pass
    if env.get("ETH_SPARPLAN_BETRAG"):
        p("ETH-Sparplan", bool(env.get("BINANCE_API_KEY")), f"an: {env['ETH_SPARPLAN_BETRAG']} USDT" if env.get("BINANCE_API_KEY")
          else "eingeschaltet, aber BINANCE_API_KEY (Spot) fehlt")
    else:
        p("ETH-Sparplan", None, "aus (einschalten: setx ETH_SPARPLAN_BETRAG \"50\")")
    if env.get("ANTHROPIC_API_KEY"):
        letzte_ki = max((x.get("stand", "") for x in (ki or {}).get("entscheide", [])), default="")
        alt_ki = (heute - datetime.fromisoformat(letzte_ki).date()).days if letzte_ki else None
        fehler_ki = (ki or {}).get("letzter_fehler")  # vom KI-Trader beim letzten gescheiterten Versuch gemerkt (ki_trader.lauf)
        grund_ki = ""
        if isinstance(fehler_ki, dict) and fehler_ki.get("hinweis"):
            grund_ki = f" — letzter Versuch {str(fehler_ki.get('zeit', ''))[:16].replace('T', ' ')} UTC gescheitert: {' '.join(str(fehler_ki['hinweis']).split())[:220]}"
        p("Claude (KI-Trader)", alt_ki is not None and alt_ki <= 2, (f"letzte Einschätzung {letzte_ki}" if letzte_ki and alt_ki <= 2
          else (f"letzte Einschätzung {alt_ki} Tage alt — Guthaben/Schlüssel prüfen" if letzte_ki else "noch keine Einschätzung")) + grund_ki)
    else:
        p("Claude (KI-Trader)", None, "nicht gesetzt (optional)")
    tg_token, tg_chat, ntfy = bool(env.get("TELEGRAM_BOT_TOKEN")), bool(env.get("TELEGRAM_CHAT_ID")), bool(env.get("KI_BOT_NTFY"))
    if echt_f and not ntfy:
        p("Handy-Nachrichten", False, "Mit ECHTEM Geld fehlt der automatische Warnkanal. Telegram antwortet nur auf Anfrage.")
    elif tg_token and tg_chat:
        p("Handy-Nachrichten", True if ntfy else None, ("ntfy · " if ntfy else "") + "Telegram nur auf Anfrage über /start")
    elif ntfy:
        p("Handy-Nachrichten", True, "ntfy" + (f" (Telegram ist nur halb eingerichtet: {'Chat-Nummer' if tg_token else 'Token'} fehlt, telegram-einrichten.bat nochmals starten)" if tg_token or tg_chat else ""))
    elif tg_token or tg_chat:  # z. B. der Einrichter brach nach dem Token ab: der Token allein schickt und empfängt nichts
        p("Handy-Nachrichten", None, f"Telegram ist nur halb eingerichtet: {'Chat-Nummer' if tg_token else 'Token'} fehlt — telegram-einrichten.bat nochmals doppelklicken (2 Minuten)", warnung=True)
    else:
        p("Handy-Nachrichten", None, "nicht eingerichtet (optional): telegram-einrichten.bat doppelklicken, 2 Minuten, danach Telegram-Menü über /start")
    letzte = max((e.get("stand", "") for e in lb.get("entscheide", [])), default="")
    if letzte:
        alt = (heute - datetime.fromisoformat(letzte).date()).days
        p("Letzter Pilot-Lauf", alt <= 2, f"Tagesstand {letzte}" + ("" if alt <= 2 else f" — {alt} Tage alt: läuft der tägliche Start?"))
    else:
        p("Letzter Pilot-Lauf", False, "noch nie — Knopf «Probelauf» oder krypto-auto.bat starten")
    ll = lb.get("letzter_lauf")
    if ll and ll.get("zeit"):
        alt = (heute - datetime.fromisoformat(ll["zeit"]).date()).days
        warn = next((h for h in ll.get("hinweise", []) if "⚠️" in h or "❌" in h), "") or "Warnung (siehe Handy-Nachricht)"
        if not ll.get("ok"):
            grund = _letzter_auftragsfehler()
            if grund and grund not in warn:
                warn = f"{warn} · Grund: {grund}"
        p("Letzter Lauf mit Aufträgen", bool(ll.get("ok")) and alt <= 2,
          f"{ll['zeit'][:16].replace('T', ' ')} UTC — " + ("ohne Warnung" if ll.get("ok") else warn[:320])
          + ("" if alt <= 2 else f" — {alt} Tage alt"))
    elif env.get("BINANCE_FUTURES_API_KEY"):
        p("Letzter Lauf mit Aufträgen", None, "noch keiner — kommt mit dem ersten Lauf ohne «Probe»")
    auto = _json("krypto-auto-status.json", None)
    if isinstance(auto, dict) and auto.get("zeit"):
        alt = (heute - datetime.fromisoformat(auto["zeit"]).date()).days
        p("Täglicher Lauf (krypto-auto.bat)", bool(auto.get("ok")) and alt <= 2,
          f"{auto['zeit'][:16].replace('T', ' ')} UTC — " + (auto.get("text") or ("ok" if auto.get("ok") else "Fehler"))[:200]
          + ("" if alt <= 2 else f" — {alt} Tage alt: läuft der PC um 02:30?"))
    if env.get("TELEGRAM_CALL_GRUPPEN"):
        lebt = _json("calls/leser-lebt.json", None)
        if isinstance(lebt, dict) and lebt.get("zeit"):
            minuten = (datetime.now(timezone.utc) - datetime.fromisoformat(lebt["zeit"])).total_seconds() / 60
            p("Telegram-Calls mitlesen", minuten < 15, f"läuft ({', '.join(lebt.get('gruppen', []))})" if minuten < 15
              else f"seit {minuten / 60:.0f} Std. still — calls.bat läuft nicht?")
        else:
            p("Telegram-Calls mitlesen", False, "noch nie gelaufen — calls.bat starten")
    na = notaus_env_aktiv(env)
    p("Not-Aus", not na, "aus" if not na else "AKTIV — der Pilot schliesst seine Positionen, nichts Neues"
      + (" (Variable KI_BOT_STOP=1 — aufheben: setx KI_BOT_STOP \"\")" if env.get("KI_BOT_STOP") == "1" and not STOP.exists() else ""))
    p("Auto-Handel", not PAUSE.exists(), "an" if not PAUSE.exists() else "aus (Pause) — es wird nicht gehandelt, Positionen bleiben")
    if os.name == "nt":
        if time.time() - _AUFGABE_CACHE["zeit"] > 300:
            _w, _wn = aufgabe_da(), aufgabe_da(name=AUFGABE_NK)
            _AUFGABE_CACHE.update({"zeit": time.time(), "wert": _w, "wert_nk": _wn,
                                   "ziel": aufgabe_ziel() if _w else None, "ziel_nk": aufgabe_ziel(name=AUFGABE_NK, datei=NK_STARTER) if _wn else None})
        da = _AUFGABE_CACHE["wert"]
        # Zeigt die Aufgabe auf DIESE Kopie? Nach dem Entpacken in einen NEUEN Ordner liefe der Pilot sonst still mit der alten, nicht aktualisierten Kopie weiter (nur Warnung, nichts wird umgebogen)
        soll_bat, soll_vbs = _soll_ziele()
        lage = aufgabe_lage(_AUFGABE_CACHE.get("ziel"), soll_bat) if da else None
        if lage == "anders":
            p("Täglicher Start (Aufgabenplanung)", None, f"eingerichtet (02:30), startet krypto-auto.bat aber aus einem ANDEREN Ordner: {ntpath.dirname(_AUFGABE_CACHE['ziel'])} — dieses Cockpit läuft in {ntpath.dirname(str(soll_bat))}. "
              "Die Aufgabe nutzt sonst die alte Kopie. Soll dieser Ordner gelten: Knopf «Täglich automatisch einrichten» stellt sie um; sonst das Cockpit aus dem Ordner der Aufgabe öffnen.", warnung=True)
        elif lage == "weg":
            p("Täglicher Start (Aufgabenplanung)", False, f"eingerichtet, zeigt aber auf {_AUFGABE_CACHE['ziel']}: diese Datei gibt es nicht mehr (Ordner verschoben oder gelöscht?) — der tägliche Lauf kann so nicht starten. "
              "Knopf «Täglich automatisch einrichten» legt die Aufgabe für diesen Ordner neu an.")
        else:
            p("Täglicher Start (Aufgabenplanung)", da, "eingerichtet (02:30)" if da else "fehlt — Knopf «Täglich automatisch einrichten»")
        da_nk = _AUFGABE_CACHE.get("wert_nk")  # (17. Prüfung W4) ohne sie läuft die Nachkontrolle nur hinter dem Tageslauf — stirbt der mit dem Prozess, bleibt ein Markt bis morgen ohne Stop
        lage_nk = aufgabe_lage(_AUFGABE_CACHE.get("ziel_nk"), soll_vbs) if da_nk else None
        # Der Starter läuft UNSICHTBAR (kein Konsolenfenster alle 10 Minuten) — ein stiller Ausfall (Windows Script Host gesperrt, Virenscanner, falscher Pfad) wäre sonst nicht zu sehen: das Lebenszeichen zeigt es
        try:
            minuten_nk = (time.time() - (DATA / NK_LEBT).stat().st_mtime) / 60
        except OSError:
            minuten_nk = None
        if lage_nk == "anders":
            p("Nachkontrolle (Aufgabenplanung)", None, f"eingerichtet, startet den unsichtbaren Starter aber aus einem ANDEREN Ordner: {ntpath.dirname(_AUFGABE_CACHE['ziel_nk'])} — dieses Cockpit läuft in {ntpath.dirname(str(soll_vbs))}. "
              "Das Lebenszeichen hier stammt dann nicht von ihr. Knopf «Täglich automatisch einrichten» stellt auch die Nachkontrolle auf diesen Ordner um.", warnung=True)
        elif lage_nk == "weg":
            p("Nachkontrolle (Aufgabenplanung)", False, f"eingerichtet, zeigt aber auf {_AUFGABE_CACHE['ziel_nk']}: diese Datei gibt es nicht mehr — die Nachkontrolle kann so nicht laufen. "
              "Knopf «Täglich automatisch einrichten» legt sie für diesen Ordner neu an.")
        elif not da_nk:
            p("Nachkontrolle (Aufgabenplanung)", da_nk, "fehlt — Knopf «Täglich automatisch einrichten» legt sie mit an")
        elif minuten_nk is None:
            p("Nachkontrolle (Aufgabenplanung)", None, "eingerichtet (alle 10 Minuten), noch kein Lauf gesehen — bis zu 10 Minuten warten, dann sollte hier ein Lebenszeichen stehen")
        elif minuten_nk > NK_LEBT_MAX_MIN:
            p("Nachkontrolle (Aufgabenplanung)", False, f"eingerichtet, aber seit {minuten_nk:.0f} Min. kein Lauf — läuft der unsichtbare Starter ({NK_STARTER}) nicht? "
              "Aufgabenplanung → «Krypto-Pilot-Nachkontrolle» → Verlauf ansehen, Windows Script Host und Virenscanner prüfen")
        else:
            rc_nk, rc_alter = None, None  # (18. Prüfung K5) das Lebenszeichen schreibt die Bat VOR Python — ein abstürzendes `pilot.py --nachkontrolle` liess die Ampel grün; der Rückgabewert steht NACH dem Lauf in NK_RC
            try:
                rc_datei = DATA / NK_RC
                rc_alter = (time.time() - rc_datei.stat().st_mtime) / 60
                if rc_alter <= NK_LEBT_MAX_MIN:
                    m_rc = re.search(r"rc=(-?\d+)\s*$", rc_datei.read_text(errors="replace").strip())  # (19. Prüfung) auch negative Rückgabewerte (NTSTATUS bei Kill/Absturz) sind ein Absturz
                    rc_nk = int(m_rc.group(1)) if m_rc else None
            except OSError:
                rc_nk = None
            serie = nk_serie()  # (20. Prüfung) die Reihe der letzten Durchgänge: seit wann steht eine Warnung, wie lange war die Sperre besetzt
            if serie is not None and rc_alter is not None and (time.time() - serie["zeit"]) / 60 - rc_alter > NK_SERIE_VORSPRUNG_MIN:
                serie = None  # überholt: die Bat hat nach dem letzten Eintrag einen Durchgang ohne pilot.py beendet (kein Buch) — ein alter Stand «besetzt ×4» bliebe sonst bis zu 30 Minuten rot
            if minuten_nk > NK_ENDE_MAX_MIN and (rc_alter is None or rc_alter > minuten_nk):
                # (19. Prüfung K5) jeder Start schreibt NACH seinem Ende einen neuen Rückgabewert (auch «ohne Buch»): ist der letzte Start älter als NK_ENDE_MAX_MIN und der Rückgabewert älter als er, ging der Durchgang nie zu Ende
                # (hängt, oder das Zeitlimit der Aufgabe beendet ihn jedes Mal) — das Lebenszeichen allein zeigte «läuft»
                p("Nachkontrolle (Aufgabenplanung)", False, f"gestartet vor {minuten_nk:.0f} Min., aber der Durchgang ist nie zu Ende gegangen (kein neuer Rückgabewert) — hängt er oder beendet ihn das Zeitlimit der Aufgabe? "
                  "Aufgabenplanung → «Krypto-Pilot-Nachkontrolle» → Verlauf und data\\krypto-nachkontrolle.log ansehen")
            elif (rc_alter is None or rc_alter > NK_LEBT_MAX_MIN) and minuten_nk > NK_DURCHGANG_MAX_MIN:
                # (20. Prüfung, klein 1) das Lebenszeichen ist frisch, der Rückgabewert aber älter als drei Takte (oder gar nicht da): die Durchgänge gehen seit einer halben Stunde nicht mehr zu Ende — vorher stand die Ampel in den ersten
                # 15 Minuten nach jedem Start grün (rund 43 % der Zeit), wenn das Zeitlimit der Aufgabe jeden Durchgang abbrach, und blieb es ganz, wenn die Rückgabewert-Datei nie erneuert wurde (Code-Review: auch wenn sie fehlte)
                rc_wort = "es gibt noch gar keinen Rückgabewert" if rc_alter is None else f"der letzte Rückgabewert ist {rc_alter:.0f} Min. alt"
                p("Nachkontrolle (Aufgabenplanung)", False, f"gestartet vor {minuten_nk:.0f} Min., aber {rc_wort} — die Durchgänge gehen nicht zu Ende (hängt es, oder beendet das Zeitlimit der Aufgabe jeden?) "
                  "Aufgabenplanung → «Krypto-Pilot-Nachkontrolle» → Verlauf und data\\krypto-nachkontrolle.log ansehen")
            elif rc_nk not in (None, 0, 3):
                p("Nachkontrolle (Aufgabenplanung)", False, f"läuft (zuletzt vor {minuten_nk:.0f} Min.), aber `pilot.py --nachkontrolle` endete mit Rückgabewert {rc_nk} — Absturz? data\\krypto-nachkontrolle.log ansehen")
            elif rc_nk == 3:
                # (19. Prüfung) eine Dauerwarnung («Markt weiterhin nicht vollständig gesichert») ist nicht «grün» — grau mit Text, der Push kommt höchstens einmal je Stunde
                # (20. Prüfung, wichtig 1) … und sie steht in der Kopfzeile (warnung=True); hält sie über NK_WARN_ROT Durchgänge in Folge an, ist sie rot — ein Markt, den zwei Durchgänge nacheinander nicht sichern konnten, braucht einen Menschen
                n_warn = serie["anzahl"] if serie and serie["art"] == "warnung" else 1
                if n_warn >= NK_WARN_ROT:
                    seit_min = max(0.0, (time.time() - serie["seit"]) / 60)
                    p("Nachkontrolle (Aufgabenplanung)", False, f"läuft (zuletzt vor {minuten_nk:.0f} Min.), aber die WARNUNG (Rückgabewert 3: ein Markt nicht vollständig gesichert oder ein Auftrag noch unklar) steht seit {n_warn} Durchgängen "
                      f"in Folge (rund {seit_min:.0f} Min.) — bitte im Binance-Konto prüfen; Handy-Nachricht und data\\krypto-nachkontrolle.log ansehen")
                else:
                    p("Nachkontrolle (Aufgabenplanung)", None, f"läuft (zuletzt vor {minuten_nk:.0f} Min.), der letzte Durchgang meldete eine WARNUNG (Rückgabewert 3: ein Markt nicht vollständig gesichert oder ein Auftrag noch unklar) — Handy-Nachricht und data\\krypto-nachkontrolle.log ansehen",
                      warnung=True)
            elif serie and serie["art"] == "besetzt" and serie["anzahl"] >= NK_BESETZT_ROT:
                # (20. Prüfung, klein 8) ein überspringender Durchgang (die Sperre hält ein anderer Lauf) endet mit Rückgabewert 0 — hielte den Hauptfaden des Halters etwas an (angeklicktes Konsolenfenster), lebt sein Herzschlag weiter und
                # niemand prüft mehr
                seit_min = max(0.0, (time.time() - serie["seit"]) / 60)
                p("Nachkontrolle (Aufgabenplanung)", False, f"die letzten {serie['anzahl']} Durchgänge (rund {seit_min:.0f} Min.) wurden übersprungen: die Lauf-Sperre hält ein anderer Lauf — hängt der Tageslauf oder die lange Nachkontrolle "
                  "(ein angeklicktes Konsolenfenster hält ein Programm an)? Fenster ansehen, Taste drücken oder schliessen; data\\krypto-nachkontrolle.log ansehen")
            else:
                p("Nachkontrolle (Aufgabenplanung)", True, f"eingerichtet (alle 10 Minuten), zuletzt vor {minuten_nk:.0f} Min."
                  + (f" — der letzte Durchgang wurde übersprungen (Lauf-Sperre belegt, {serie['anzahl']}×)" if serie and serie["art"] == "besetzt" else ""))
    if os.name == "nt":  # Autostart des Cockpits (Besitzer 05.11.)
        _cp = "Cockpit-Autostart (Aufgabenplanung)"
        if not autostart_gewollt(env):
            p(_cp, None, "aus (von dir ausgeschaltet) — Knopf «Cockpit-Autostart einschalten» schaltet ihn wieder ein")
        else:
            if time.time() - _CP_CACHE["zeit"] > 300:
                _w = aufgabe_da(name=AUFGABE_CP)
                _CP_CACHE.update({"zeit": time.time(), "wert": _w, "ziel": aufgabe_ziel(name=AUFGABE_CP, datei=CP_STARTER) if _w else None})
            if not _CP_CACHE["wert"]:
                p(_cp, False, "fehlt — Knopf «Cockpit-Autostart einschalten» (oder «Alles prüfen und reparieren»)")
            else:
                _lage_cp = aufgabe_lage(_CP_CACHE.get("ziel"), _soll_cp())
                if _lage_cp == "anders":
                    p(_cp, None, f"eingerichtet, startet das Cockpit aber aus einem ANDEREN Ordner: {ntpath.dirname(_CP_CACHE['ziel'])} — dieses Cockpit läuft in {ntpath.dirname(str(_soll_cp()))}. "
                      "Knopf «Cockpit-Autostart einschalten» stellt sie auf diesen Ordner um.", warnung=True)
                elif _lage_cp == "weg":
                    p(_cp, False, f"eingerichtet, zeigt aber auf {_CP_CACHE['ziel']}: diese Datei gibt es nicht mehr (Ordner verschoben oder gelöscht?). Knopf «Cockpit-Autostart einschalten» legt sie für diesen Ordner neu an.")
                else:
                    p(_cp, True, f"eingerichtet: startet das Cockpit unsichtbar bei der Anmeldung und prüft alle {CP_MIN} Minuten, ob es noch läuft")
    for _name, _quelle in (("Programm-Update (automatisch)", lambda: AU.ampel(env, _wurzel())),
                           ("Selbstpflege (automatisch)", lambda: PF.ampel(_wurzel()))):
        try:
            _ok, _text, _warn = _quelle()
            p(_name, _ok, _text, warnung=_warn)
        except Exception:  # noqa: BLE001 — eine Anzeige darf das Cockpit nie stören
            pass
    if SAT is not None and env.get("BINANCE_FUTURES_API_KEY"):  # nur mit Futures-Schlüsseln: ohne sie handelt der Satellit nie und die Zeile wäre Lärm
        try:
            _ok, _text, _warn = SAT.ampel(env)
            p("Satellit (Testnetz-Zusatz)", _ok, _text, warnung=_warn)
        except Exception:  # noqa: BLE001
            pass
    if SL is not None:  # Papier: braucht weder Schlüssel noch Konto; grau solange es nie lief, gelb bei Hinweis oder beschädigtem Buch, rot nur bei Stillstand über 36 Stunden
        try:
            _buch, _hin = SL.lesen(beiseite=False)
            _ok, _text, _warn = SL.ampel(_buch, env=env)
            if _hin:  # Buch beschädigt (Sicherungskopie benutzt oder neu begonnen): gelbe Warnung mit dem Satz, nie «noch kein Lauf»
                _ok, _text, _warn = None, _hin, True
            p("Scalping-Labor (Papier)", _ok, _text, warnung=_warn)
        except Exception:  # noqa: BLE001
            pass
    mvrv = HIER.parent / "daten" / "info_mvrv_btc.json"
    if mvrv.exists():
        stunden = (time.time() - mvrv.stat().st_mtime) / 3600
        p("Markt-Infos", stunden < 72, f"vor {stunden:.0f} Std. geladen" + ("" if stunden < 72 else " — Knopf «Markt-Infos»"))
    return punkte


# ───────────────────────── Handy-Ansicht (nur lesend, ab Werk aus) ─────────────────────────
FERN = None


def fern_server():
    """Der lesende Zweit-Server (fernsicht.py), beim ersten Gebrauch gebaut. Er läuft nur, wenn er eingeschaltet ist; ohne das Modul None."""
    global FERN
    if FS is None:
        return None
    if FERN is None:
        def melden(text):
            import signale as SG
            SG.push(text)
        FERN = FS.FernServer(DATA, stand_fn=stand, profit_fn=profit_stand, seite_fn=SEITE.read_bytes, markt_fn=MARKT.read_bytes, meldung=melden)
    return FERN


def fern_ui():
    """Für die Karte «Handy-Ansicht» (nur über 127.0.0.1): Stand, Adressen MIT Schlüssel, letzte Zugriffe."""
    f = fern_server()
    if f is None:
        return {"verfuegbar": False}
    return {"verfuegbar": True, **f.ui()}


def handy_befehl(text):
    """Telegram /handy: Stand der Handy-Ansicht (ohne Schlüssel und Adressen) · /handy aus · /handy erneuern (alle alten Links und Geräte ungültig).
    Einschalten geht bewusst nur am PC."""
    f = fern_server()
    if f is None:
        return "📱 Handy-Ansicht: in dieser Programmversion nicht vorhanden."
    teile = (text or "").split()
    arg = teile[1].lower() if len(teile) > 1 else ""
    if arg == "aus":
        return "📱 " + f.schalten(False)[1]
    if arg == "erneuern":
        if not f.laeuft():
            return "📱 Die Handy-Ansicht ist aus, es gibt nichts zu erneuern (einschalten geht nur am PC)."
        return "📱 " + f.schalten(True, erneuern=True)[1] + " Neuen Link gibt es am PC (Karte «Handy-Ansicht»)."
    u = f.status()
    if not u["an"]:
        return "📱 Handy-Ansicht: aus. Einschalten nur am PC (Karte «Handy-Ansicht» im Cockpit)."
    if not u["laeuft"]:
        return "📱 Handy-Ansicht ist eingeschaltet, läuft aber nicht" + (f": {u['fehler']}" if u["fehler"] else " (Cockpit neu öffnen).")
    abgewiesen = sum(e.get("n", 1) for e in u["ereignisse"] if e["art"] in ("falscher-schluessel", "gesperrt", "fremde-quelle", "falscher-host", "fremder-aufruf"))
    z = [f"📱 Handy-Ansicht (nur lesen): AN auf Port {u['port']}."]
    if u["geraete"]:
        g = u["geraete"][0]
        z.append(f"Zuletzt gesehen: {g['quelle']} vor {g['vor_s'] // 60} Min.")
    if abgewiesen:
        z.append(f"⚠️ {abgewiesen} abgewiesene Versuche (falscher Schlüssel, Host, Quelle oder fremde Seite). Warst du das nicht: /handy erneuern.")
    z.append("/handy aus · /handy erneuern")
    return "\n".join(z)


def uebersicht_text(d):
    """Die Übersicht als kurzer Handy-Text (Telegram /uebersicht): Konto, Märkte, Satellit, Labor, Ampel. Nur Anzeige, aus stand()."""
    def pct(x):
        return "—" if x is None else f"{x * 100:+.1f} %".replace("-", "−")

    def zahl(x):
        return f"{x:,.0f}".replace(",", "'")
    z = [f"🛩️ Krypto-Cockpit · {'⚠️ ECHTGELD' if d.get('modus') == 'ECHTGELD' else 'Testnetz (Spielgeld)'}"]
    k = d.get("konto")
    z.append(f"💼 Konto {zahl(k['wert'])} USDT · seit Start {pct(k.get('seit_start'))} · 7 Tage {pct(k.get('seit_woche'))} · unter Hoch {pct(k.get('unter_hoch'))}" if k else "💼 Noch kein Kontostand.")
    for m in d.get("maerkte") or []:
        h = m.get("hebel") or 0
        z.append(f"📌 {m.get('markt')}: " + (f"LONG {abs(h):.2f}×" if h > 0 else f"SHORT {abs(h):.2f}×" if h < 0 else "FLACH") + (f" · Stop {zahl(m['stop'])}" if m.get("stop") else ""))
    s = d.get("satellit")
    if s and not s.get("aus"):
        z.append(f"🛰️ Satellit: {len(s.get('positionen') or [])} Position(en), nächster Entscheidungstag {s.get('naechster_tag') or '—'}")
    sc = d.get("scalp")
    if sc and sc.get("ampel"):
        z.append("📊 Scalping-Labor: " + str(sc["ampel"].get("text", "")))
    g = d.get("gesundheit") or []
    rot, gelb = [p["name"] for p in g if p.get("ok") is False], [p["name"] for p in g if p.get("ok") is None and p.get("warnung")]
    z.append("🩺 Alles in Ordnung." if not rot and not gelb else "🩺 " + (f"Rot: {', '.join(rot)}. " if rot else "") + (f"Achtung: {', '.join(gelb)}." if gelb else ""))
    if d.get("notaus"):
        z.append("🛑 Not-Aus ist aktiv.")
    elif d.get("pause"):
        z.append("⏸️ Auto-Handel ist aus (Pause).")
    return "\n".join(z)


# ───────────────────────── Webserver (nur 127.0.0.1) ─────────────────────────
class Cockpit(BaseHTTPRequestHandler):
    port = 8765

    def _senden(self, code, daten, typ="application/json; charset=utf-8"):
        b = daten if isinstance(daten, bytes) else json.dumps(daten, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", typ)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")  # keine fremde Seite darf das Cockpit einbetten (Clickjacking)
        self.send_header("Content-Security-Policy", "frame-ancestors 'none'")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(b)

    def _host_ok(self):
        """DNS-Rebinding: eine fremde Seite, deren Name plötzlich auf 127.0.0.1 zeigt, schickt ihren eigenen Host-Kopf."""
        return (self.headers.get("Host") or "").lower() in {f"127.0.0.1:{self.port}", f"localhost:{self.port}"}

    def do_GET(self):
        if not self._host_ok():
            return self._senden(403, {"fehler": "falscher Host — Cockpit nur über http://127.0.0.1"})
        pfad = urllib.parse.urlparse(self.path).path
        if pfad in ("/", "/index.html"):
            return self._senden(200, SEITE.read_bytes(), "text/html; charset=utf-8")
        if pfad in ("/markt", "/markt.html"):
            return self._senden(200, MARKT.read_bytes(), "text/html; charset=utf-8")
        if pfad == "/api/profit":
            return self._senden(200, profit_stand())
        if pfad == "/api/protokoll":
            jetzt = time.time()
            return self._senden(200, {"protokoll": list(PROTOKOLL), "laufend": [
                {"aktion": n, "titel": AKTIONEN[n][2], "sekunden": round(jetzt - t)} for n, t in sorted(_LAUFEND.items())]})
        if pfad == "/api/stand":
            try:
                return self._senden(200, stand())
            except Exception as ex:  # noqa: BLE001
                return self._senden(500, {"fehler": type(ex).__name__})
        if pfad == "/api/fern":  # NUR hier am PC (127.0.0.1): die Adressen tragen den Schlüssel der Handy-Ansicht
            return self._senden(200, fern_ui())
        return self._senden(404, {"fehler": "nicht gefunden"})

    def do_POST(self):
        # Schutz gegen fremde Webseiten: eigener Kopf (löst im Browser eine Vorabfrage aus, die wir nicht beantworten)
        herkunft = self.headers.get("Origin")
        erlaubt = {f"http://127.0.0.1:{self.port}", f"http://localhost:{self.port}"}
        if not self._host_ok() or self.headers.get("X-Cockpit") != "1" or (herkunft and herkunft not in erlaubt):
            return self._senden(403, {"fehler": "verboten"})
        pfad = urllib.parse.urlparse(self.path).path
        if pfad not in ("/api/notaus", "/api/aktion", "/api/fern"):
            return self._senden(404, {"fehler": "nicht gefunden"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            daten = json.loads(self.rfile.read(n).decode() or "{}")
        except ValueError:
            return self._senden(400, {"fehler": "ungültig"})
        if pfad == "/api/aktion":
            name = str(daten.get("aktion", ""))
            if name not in AKTIONEN:
                return self._senden(400, {"fehler": "unbekannte Aktion"})
            if name in _LAUFEND:
                return self._senden(409, {"fehler": "läuft schon"})
            # Im Hintergrund: manche Läufe dauern Minuten (erster Abruf der Markt-Infos), der Browser fragt das Protokoll ab
            threading.Thread(target=aktion, args=(name,), daemon=True).start()
            return self._senden(202, {"gestartet": name})
        if pfad == "/api/fern":
            f = fern_server()
            if f is None:
                return self._senden(404, {"fehler": "in dieser Programmversion nicht vorhanden"})
            ok, text = f.schalten(daten.get("an") is True, erneuern=daten.get("erneuern") is True)
            PROTOKOLL.appendleft({"zeit": datetime.now(timezone.utc).isoformat(timespec="seconds"), "aktion": "fern", "titel": "Handy-Ansicht", "ok": ok, "text": text})
            return self._senden(200, {"ok": ok, "meldung": text, **fern_ui()})
        an = bool(daten.get("an"))
        meldung = notaus_an() if an else notaus_aus()
        PROTOKOLL.appendleft({"zeit": datetime.now(timezone.utc).isoformat(timespec="seconds"), "aktion": "notaus" if an else "auto_an",
                              "titel": "Not-Aus" if an else "Not-Aus aufgehoben", "ok": "NICHT ALLES" not in meldung, "text": meldung})
        return self._senden(200, {"meldung": meldung, "notaus": STOP.exists()})

    def log_message(self, *a):
        pass


# ───────────────────────── Telegram ─────────────────────────
def befehl(text):
    """Antworttext auf einen Telegram-Befehl (None = ignorieren)."""
    b = (text or "").strip().split()[0].split("@")[0].lower() if (text or "").strip() else ""
    if b in ("/start", "/hilfe", "/help"):
        return HILFE
    if b == "/profit":
        import profit as PR
        return PR.text(profit_stand())  # gemeinsamer Zwischenspeicher + Sperre mit den Cockpit-Fenstern
    if b == "/stop":
        return notaus_an()
    if b == "/weiter":
        return notaus_aus()
    if b == "/status":
        import pilot as PI
        teile = [PI.text(PI.entscheid(m, offline=True)) for m in PI.maerkte()]  # Kurse aus dem Speicher: schnell
        return "\n".join(teile) + ("\n🛑 Not-Aus ist aktiv." if STOP.exists() else "")
    if b == "/konto":
        import pilot as PI
        return PI.wochenbericht(PI.lies(), datetime.now(timezone.utc).date().isoformat(), erzwingen=True) or "Noch kein Kontostand."
    if b == "/ki":
        import ki_trader as KT
        ki = KT.lies()
        return KT.stand_text(ki, KT.vergleich(ki, KT.pilot_entscheide(), {c: dict(r) for c, r in KT.kurse_laden(offline=True).items()}))
    if b == "/lage":
        import infos as I
        return "Lagebild (nur Info, Stand des letzten Laufs): " + I.text(I.lagebild(nur_speicher=True))
    if b == "/news":
        import news_waechter as NW
        return NW.letzte()
    if b == "/uebersicht":
        return uebersicht_text(stand())
    if b == "/handy":
        return handy_befehl(text)
    if b == "/scalp":
        if SL is None:
            return "📊 Scalping-Labor: in dieser Programmversion nicht vorhanden."
        buch, hinweis = SL.lesen(beiseite=False)
        return SL.zusammenfassung(buch) + (("\n" + hinweis) if hinweis else "")
    if b == "/calls":
        import calls_kopierer as CK
        s = calls_stand()
        return CK.stand_text(s) if s and s.get("gruppen") is not None else "📣 Telegram-Calls: noch nicht eingerichtet (calls_leser.py)."
    return None


SOFORT = {"/stop", "/weiter", "/handy"}  # Not-Aus nie hinter langsamen Info-Befehlen einreihen


# Nur lesende Abfragen. Steuerbefehle dürfen nie aus frei gewählten Callback-Daten entstehen.
_TG_INFOS = {"uebersicht": "Übersicht", "status": "Status", "konto": "Wochenbericht",
             "profit": "Positionen", "news": "News", "lage": "Marktlage", "ki": "KI",
             "calls": "Calls", "scalp": "Scalping", "handy": "Handy-Ansicht"}
_TG_UPDATES = json.dumps(["message", "callback_query"])


def _tg_api(url, methode, **daten):
    try:
        req = urllib.request.Request(f"{url}/{methode}", data=urllib.parse.urlencode(daten).encode())
        with urllib.request.urlopen(req, timeout=10) as r:
            antwort = json.load(r)
        if antwort.get("ok") is True:
            return antwort.get("result")
    except Exception:  # Keine Wiederholung bei unklarer Zustellung.
        pass
    return None


def _tg_eigen(von, chat):
    return (isinstance(von, dict) and von.get("is_bot") is False
            and type(von.get("id")) is int and str(von["id"]) == chat)


def _tg_privat(m, chat):
    if not isinstance(m, dict) or any(k.startswith("forward_") or k in ("via_bot", "sender_chat", "is_automatic_forward") for k in m):
        return False
    ziel = m.get("chat")
    return isinstance(ziel, dict) and ziel.get("type") == "private" and str(ziel.get("id")) == chat


def _rueckstau_ueberspringen(url):
    """Alte Befehle beim Start lautlos überspringen. Bei Netzfehler bleibt das Cockpit gesperrt."""
    q = {"offset": -1, "timeout": 0, "allowed_updates": _TG_UPDATES}
    with urllib.request.urlopen(f"{url}/getUpdates?{urllib.parse.urlencode(q)}", timeout=20) as r:
        letzte = json.load(r)["result"]
    return letzte[-1]["update_id"] + 1 if letzte else None


def telegram_schleife(env=None, basis="https://api.telegram.org", runden=None, warte=50):
    """Keine automatischen Meldungen. Der private Start-Knopf öffnet die Auswahl.
    /stop und /weiter laufen sofort. Abfragen können die Notbremse nicht blockieren."""
    env = os.environ if env is None else env
    token, chat = env.get("TELEGRAM_BOT_TOKEN", ""), str(env.get("TELEGRAM_CHAT_ID", ""))
    if not token or not re.fullmatch(r"[1-9][0-9]*", chat):
        return
    url = f"{basis.rstrip('/')}/bot{token}"
    offset, n, bereit = None, 0, False
    nebenher = runden is None  # in Tests alles der Reihe nach
    arbeit = queue.Queue()
    menue, gesehen = None, deque(maxlen=100)

    def ausfuehren(text, klick=None):
        nonlocal menue
        if text == "/start":
            nonce = secrets.token_hex(12)
            tasten = [{"text": titel, "callback_data": f"{nonce}:{name}"} for name, titel in _TG_INFOS.items()]
            tastatur = {"inline_keyboard": [tasten[i:i+2] for i in range(0, len(tasten), 2)]}
            m = _tg_api(url, "sendMessage", chat_id=chat, text="Cockpit · Auskunft wählen. Steuerung wie bisher über /stop, /weiter, /handy aus oder /handy erneuern.",
                        reply_markup=json.dumps(tastatur))
            if (_tg_privat(m, chat) and type(m.get("message_id")) is int and m["message_id"] > 0
                    and m.get("from", {}).get("is_bot") is True and type(m["from"].get("id")) is int):
                menue = (nonce, m["message_id"], m["from"]["id"])
            return
        if klick is not None:
            m = klick.get("message")
            ident = klick.get("id")
            if (not menue or not _tg_eigen(klick.get("from"), chat) or not _tg_privat(m, chat)
                    or not isinstance(ident, str) or not ident or ident in gesehen or "inline_message_id" in klick):
                return
            nonce, mid, bot = menue
            von = m.get("from") or {}
            prefix, _, aktion = str(klick.get("data", "")).partition(":")
            if (prefix != nonce or aktion not in _TG_INFOS or m.get("message_id") != mid
                    or von.get("is_bot") is not True or von.get("id") != bot):
                return
            gesehen.append(ident)
            # Nur einen von Telegram bestätigten, noch aktuellen Klick beantworten.
            if _tg_api(url, "answerCallbackQuery", callback_query_id=ident) is not True:
                return
            text = "/" + aktion
        try:
            antwort = befehl(text)
        except Exception as ex:  # noqa: BLE001
            antwort = f"Fehler: {type(ex).__name__}"
        if antwort:
            _tg_api(url, "sendMessage", chat_id=chat, text=antwort[:4000])

    def arbeiter():
        while True:
            ausfuehren(*arbeit.get())

    if nebenher:
        threading.Thread(target=arbeiter, daemon=True).start()
    while runden is None or n < runden:
        n += 1
        if not bereit:
            try:
                offset, bereit = _rueckstau_ueberspringen(url), True
            except Exception:  # Netz noch nicht da. Nichts ausführen.
                time.sleep(5 if runden is None else 0)
                continue
        try:
            q = {"timeout": warte, "allowed_updates": _TG_UPDATES} | ({"offset": offset} if offset is not None else {})
            with urllib.request.urlopen(f"{url}/getUpdates?{urllib.parse.urlencode(q)}", timeout=warte + 15) as r:
                updates = json.load(r)["result"]
        except Exception:
            time.sleep(5 if runden is None else 0)
            continue
        for u in updates:
            if offset is not None and u["update_id"] < offset:
                continue
            offset = u["update_id"] + 1
            klick = u.get("callback_query")
            if isinstance(klick, dict):
                text = None
            else:
                m = u.get("message")
                if not _tg_privat(m, chat) or not _tg_eigen(m.get("from"), chat):
                    continue
                text = (m.get("text") or "").strip()
                teile = text.lower().split()
                b = teile[0].split("@")[0] if teile else ""
                if b in SOFORT and (b != "/handy" or teile[1:2] in (["aus"], ["erneuern"])):
                    ausfuehren(text)
                    continue
                if text != "/start" or type(m.get("date")) is not int or not 0 <= time.time() - m["date"] <= 300:
                    continue
            if nebenher:
                arbeit.put((text, klick))
            else:
                ausfuehren(text, klick)


def pflege_beim_start(warte=4.0, stunden=6.0, runden=None, schlafen=time.sleep, ausfuehren=None):
    """Hintergrund-Faden des Cockpits: kurz nach dem Start und danach alle `stunden` Stunden «Alles prüfen und reparieren» (ohne Probelauf, sendet nie Aufträge) —
    ohne Klick. Legt fehlende Windows-Aufgaben an (nur bei Auto-Handel AN) und frischt veraltete Markt-Infos auf. runden: für Tests."""
    ausfuehren = ausfuehren or (lambda: aktion("heilen_auto"))
    schlafen(warte)
    n = 0
    while runden is None or n < runden:
        try:
            ausfuehren()
        except Exception:  # noqa: BLE001 — die Prüfung darf das Cockpit nie stören
            pass
        n += 1
        if runden is not None and n >= runden:
            break
        schlafen(stunden * 3600)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--kein-browser", action="store_true")
    ap.add_argument("--ohne-telegram", action="store_true")
    ap.add_argument("--ohne-news", action="store_true")
    ap.add_argument("--ohne-pflege", action="store_true", help="keine automatische Prüfung im Hintergrund")
    ap.add_argument("--ohne-fern", action="store_true", help="die Handy-Ansicht nicht starten, auch wenn sie eingeschaltet ist")
    ap.add_argument("--heilen", action="store_true", help="ohne Fenster «Alles prüfen und reparieren» einmal ausführen und beenden (Aufgabenplanung; sendet nie Aufträge)")
    ap.add_argument("--probelauf", action="store_true", help="mit --heilen: zusätzlich ein Prüflauf des Piloten ohne Aufträge")
    ap.add_argument("--autostart", action="store_true", help="unsichtbarer Start (Aufgabe «Krypto-Cockpit-Start»): kein Browser; läuft das Cockpit schon, passiert nichts; beendet sich nach einem Programm-Update, die Aufgabe startet es innerhalb von 15 Minuten neu")
    a = ap.parse_args()
    if a.heilen:
        ok, text = selbstheilung(mit_probelauf=a.probelauf)
        print(text)
        return 0 if ok else 1
    # Nie zwei Cockpits zugleich (Windows lässt das Binden eines belegten Ports nicht immer scheitern): läuft schon eins, passiert hier nichts (Autostart) oder die Seite wird geöffnet (von Hand)
    if cockpit_laeuft(a.port):
        if a.autostart:
            return 0
        print(f"Das Krypto-Cockpit läuft schon (unsichtbar, vom Autostart oder in einem anderen Fenster): http://127.0.0.1:{a.port}")
        if not a.kein_browser:
            import webbrowser
            webbrowser.open(f"http://127.0.0.1:{a.port}")
        return 0
    if a.autostart and port_belegt(a.port):
        return 0  # etwas anderes hält den Port: still beenden, die Aufgabe versucht es in einer Viertelstunde wieder
    Cockpit.port = a.port
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Cockpit)
    adresse = f"http://127.0.0.1:{a.port}"
    print(f"Krypto-Cockpit läuft: {adresse}  (Fenster schliessen = Cockpit aus; die Bots laufen unabhängig davon)")
    if os.environ.get("TELEGRAM_BOT_TOKEN") and os.environ.get("TELEGRAM_CHAT_ID") and not a.ohne_telegram:
        threading.Thread(target=telegram_schleife, daemon=True).start()
        print("Telegram-Steuerung aktiv. /start öffnet das Menü. /stop und /weiter bleiben direkt verfügbar.")
    f = None if a.ohne_fern else fern_server()
    if f is not None and FS.eingeschaltet(DATA):
        if f.starten():
            print(f"Handy-Ansicht (nur lesen) läuft auf Port {f.port} — Adressen und Schlüssel: Karte «Handy-Ansicht» im Cockpit; Telegram über /start")
        else:
            print(f"⚠️ Die Handy-Ansicht ließ sich nicht starten: {f.fehler}")
    if not a.ohne_news:
        import news_waechter as NW
        import signale as SG
        threading.Thread(target=NW.schleife, args=(SG.push,), daemon=True).start()
        print(f"News-Wächter aktiv: prüft alle {NW.NEWS_MINUTEN} Minuten, Alarme kommen aufs Handy (/news zeigt die letzten).")
    if not a.ohne_pflege:
        threading.Thread(target=pflege_beim_start, daemon=True).start()
        print("Automatische Prüfung aktiv: legt fehlende Aufgaben an und frischt Markt-Infos auf (beim Start und alle 6 Stunden).")
    if a.autostart:
        threading.Thread(target=neustart_wacht, args=(srv, version_jetzt()), daemon=True).start()
    if not (a.kein_browser or a.autostart):
        import webbrowser
        threading.Timer(1.0, lambda: webbrowser.open(adresse)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
