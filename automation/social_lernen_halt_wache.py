#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""social_lernen_halt_wache.py — lernt die Lernschleife noch aus der SEHDAUER? (08.12.2026, Messrunde «Automation + Social», C5-lernen, Nachbesserung)

ANLASS: automation/social_lernen.mjs lernt TikTok seit 08.12. aus der mittleren Sehdauer (Metricool averageTimeWatched), weil die Aufrufe flach sind
(75 Posts 08.11.–07.12.: Median 234, ab 100 Aufrufen Variationskoeffizient 0,08; Sehdauer 0,53). Fällt die Sehdauer aus — Metricool ändert Feldnamen, eine Quelle
ist gestört, alle Posts liegen unter 100 Aufrufen —, lernt die Schleife STILL wieder aus den flachen Aufrufen: Exit 0, kein Fehler im Log, nur ein anderer Wert in
lernbasis.tiktok_lernwert. Dauerauftrag «jede behobene Klasse = Regel + Wächter»: diese Wache ist der Wächter dafür.

WAS: liest NUR social/_lernen.json (schreibt nichts, ruft nichts auf, kein Netz) und druckt EINE Zeile:
  SOCIAL-LERNEN: ok · Stand vor 3,5 h · TikTok 167 von 172 aus der Sehdauer · zählt nicht: pinterest (Median-Score 2)
  ⚠️ SOCIAL-LERNEN: TikTok lernt nur aus 0 von 172 Posts aus der Sehdauer — der Rest aus den flachen Aufrufen (Metricool-Felder geändert?) → dropship/SOCIAL-LERNEN.md · node automation/social_lernen.mjs
⚠️ bei (jeder Grund einzeln, mehrere in einer Zeile):
  1. Datei fehlt / unlesbar / kein JSON-Objekt;
  2. «stand» fehlt, liegt in der Zukunft oder ist älter als 12 h (die Schleife läuft alle 6 h, LERN_ABSTAND in social_autopilot.sh = zwei verpasste Läufe;
     unter dropship/_SOCIAL_STOPP läuft sie absichtlich nicht → dann nur «pausiert», kein ⚠️);
  3. «lernbasis» fehlt (Datei stammt aus der Fassung vor dem 08.12. → node automation/social_lernen.mjs einmal laufen lassen);
  4. mehr als 30 TikTok-Beobachtungen und weniger als die HÄLFTE davon aus der Sehdauer (lernbasis.tiktok_lernwert.halt; im Normalbetrieb 97 %: 167 von 172 am 08.12.,
     nur gedrosselte Posts unter 100 Aufrufen lernen aus den Aufrufen) oder lernbasis ohne lesbaren tiktok_lernwert;
  5. eine Metricool-Quelle meldet einen Fehler (quellen_fehler beginnt mit «Metricool»; Instagram-Graph-Meldungen zählen nicht: Meta-Zugang seit 05.10. aus).
Wer startet sie: der Aufseher (automation/engine_keepalive.sh, stündlich, eine Zeile — gescheitert oder leer = «unklar», nie Stille); wer prüft SIE: ihr Selbsttest
im Tagesregister (tools/taegliche_pruefungen.py, `--selbsttest`: Köder und echte Fälle, dann die Mutationsprobe: jede Schutzbedingung einzeln ausgebaut muss rot werden).
Ändert nie etwas. Exit 0 immer (ausser --selbsttest bei einem Fehler).

  python3 automation/social_lernen_halt_wache.py                 → eine Zeile
  python3 automation/social_lernen_halt_wache.py --still         → nur bei ⚠️ eine Zeile
  python3 automation/social_lernen_halt_wache.py --datei PFAD    → eine andere _lernen.json (Test, Nachmessung an einer Kopie)
  python3 automation/social_lernen_halt_wache.py --selbsttest    → hermetisch, schreibt nur in ein Wegwerf-Verzeichnis
"""
import datetime
import json
import math
import os
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
LERNEN = os.path.join(REPO, "social", "_lernen.json")
STOPP = os.path.join(REPO, "dropship", "_SOCIAL_STOPP")
MAX_ALTER_H = 12.0   # die Schleife läuft alle 6 h (LERN_ABSTAND 21600): zwei verpasste Läufe = ⚠️
ZUKUNFT_H = 0.2      # ein Stand mehr als 12 Minuten in der Zukunft ist ein Uhr- oder Dateifehler, kein frischer Stand
MIN_TIKTOK = 30      # bis zu so vielen TikTok-Beobachtungen ist die Zahl zu klein für ein Urteil
MIN_ANTEIL = 0.5     # weniger als die Hälfte der TikTok-Beobachtungen aus der Sehdauer = die Schleife lernt (wieder) aus den flachen Aufrufen


def zahl(x):
    """Eine endliche, nicht negative Zahl (kein bool, keine Zeichenfolge), sonst None."""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return None
    return x if math.isfinite(x) and x >= 0 else None


def komma(x):
    return ("%.1f" % x).replace(".", ",")


def lesen(pfad):
    """(Objekt, None) oder (None, Grund)."""
    try:
        with open(pfad, encoding="utf-8") as f:
            d = json.load(f)
    except FileNotFoundError:
        return None, "social/_lernen.json fehlt"
    except (OSError, ValueError) as e:
        return None, "social/_lernen.json unlesbar (%s)" % type(e).__name__
    if not isinstance(d, dict):
        return None, "social/_lernen.json ist kein JSON-Objekt"
    return d, None


def alter_stunden(d, jetzt):
    s = d.get("stand")
    if not isinstance(s, str):
        return None
    try:
        t = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=datetime.timezone.utc)
    return (jetzt - t).total_seconds() / 3600.0


def analyse(pfad, jetzt, stopp=False):
    """→ (gruende, info, alter_h). Keine Gründe = in Ordnung."""
    d, grund = lesen(pfad)
    if d is None:
        return [grund], [], None
    gruende, info = [], []
    alter = alter_stunden(d, jetzt)
    if alter is None:
        gruende.append("Stand fehlt oder ist unlesbar")
    elif alter < -ZUKUNFT_H:
        gruende.append("Stand liegt in der Zukunft (Uhr oder Datei)")
    elif alter > MAX_ALTER_H:
        if stopp:
            info.append("pausiert (dropship/_SOCIAL_STOPP)")
        else:
            gruende.append("Stand vor %s h — die Schleife läuft alle 6 h" % komma(alter))
    lb = d.get("lernbasis")
    if not isinstance(lb, dict):
        gruende.append("alte Fassung (ohne «lernbasis»): der Lauf nach dem 08.12. fehlt")
    else:
        beob = d.get("beobachtungen")
        n = zahl(beob.get("tiktok")) if isinstance(beob, dict) else None
        lw = lb.get("tiktok_lernwert")
        halt = zahl(lw.get("halt")) if isinstance(lw, dict) else None
        if n is None:
            gruende.append("beobachtungen.tiktok fehlt")
        elif n > MIN_TIKTOK:
            if halt is None:
                gruende.append("lernbasis ohne lesbaren tiktok_lernwert")
            elif halt < MIN_ANTEIL * n:
                gruende.append("TikTok lernt nur aus %d von %d Posts aus der Sehdauer — der Rest aus den flachen Aufrufen (Metricool-Felder geändert?)" % (halt, n))
            else:
                info.append("TikTok %d von %d aus der Sehdauer" % (halt, n))
        else:
            info.append("TikTok nur %d Beobachtungen (zu wenig für ein Urteil)" % n)
        rk = lb.get("rauschkanaele")
        if isinstance(rk, dict) and rk:
            teile = []
            for k, v in sorted(rk.items()):
                ms = v.get("median_score", "?") if isinstance(v, dict) else "?"
                teile.append("%s (Median-Score %s)" % (k, ms))
            info.append("zählt nicht: " + ", ".join(teile))
    fehler = d.get("quellen_fehler")
    if not isinstance(fehler, list):
        gruende.append("quellen_fehler fehlt")
    else:
        mc = [str(f) for f in fehler if str(f).startswith("Metricool")]
        if mc:
            gruende.append("Metricool-Quelle gestört: " + mc[0][:70])
    return gruende, info, alter


def zeile(gruende, info, alter):
    if gruende:
        return "⚠️ SOCIAL-LERNEN: " + " · ".join(gruende) + " → dropship/SOCIAL-LERNEN.md · node automation/social_lernen.mjs"
    teile = ["ok"] + (["Stand vor %s h" % komma(max(alter, 0.0))] if alter is not None else []) + info
    return "SOCIAL-LERNEN: " + " · ".join(teile)


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    still = "--still" in argv
    try:
        pfad = argv[argv.index("--datei") + 1] if "--datei" in argv else LERNEN
        jetzt = datetime.datetime.now(datetime.timezone.utc)
        gruende, info, alter = analyse(pfad, jetzt, os.path.exists(STOPP))
        z = zeile(gruende, info, alter)
    except Exception as e:   # die Wache schweigt nie: ein Fehler IN ihr ist eine Zeile, kein Exit
        z, gruende = "⚠️ SOCIAL-LERNEN: unklar (Wache gescheitert: %s)" % type(e).__name__, [True]
    if gruende or not still:
        print(z)
    return 0


# ==== SELBSTTEST ====   (alles oberhalb dieser Zeile ist die geprüfte Regel; die Mutationsprobe baut nur diesen Teil um)
def _gesund(jetzt, alter=3.5, tiktok=172, halt=167):
    stand = (jetzt - datetime.timedelta(hours=alter)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    return {"stand": stand, "beobachtungen": {"instagram": 283, "tiktok": tiktok, "pinterest": 471, "facebook": 107, "youtube": 100, "zu_jung": 6}, "quellen_fehler": [],
            "lernbasis": {"min_signal": 20, "signal_kanaele": ["pinterest"], "rauschkanaele": {"pinterest": {"n": 471, "median_score": 2}}, "nur_hinweis_unter_grenze": {},
                          "beobachtungen_gezaehlt": 662, "beobachtungen_nicht_gezaehlt": 471, "tiktok_lernwert": {"halt": halt, "aufrufe": tiktok - halt}}}


def _kern(modpfad):
    """Alle Fälle gegen die Regel in der Datei `modpfad` (das Original oder eine Mutante). → Liste der Fehler."""
    import importlib.util
    import shutil
    import subprocess
    import tempfile
    spec = importlib.util.spec_from_file_location("wache_unter_test", modpfad)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    fehler, zaehler = [], [0]
    d = tempfile.mkdtemp(prefix="slhw-")
    jetzt = datetime.datetime(2026, 12, 8, 12, 0, 0, tzinfo=datetime.timezone.utc)

    def fall(name, daten, soll_warnung, enthaelt=None, stopp=False, rohtext=None):
        zaehler[0] += 1
        pfad = os.path.join(d, "x.json")
        if daten is None and rohtext is None:
            if os.path.exists(pfad):
                os.remove(pfad)
        else:
            with open(pfad, "w", encoding="utf-8") as f:
                f.write(rohtext if rohtext is not None else json.dumps(daten))
        try:
            gruende, info, alter = m.analyse(pfad, jetzt, stopp)
            z = m.zeile(gruende, info, alter)
        except Exception as e:
            fehler.append("%s: Absturz %s" % (name, type(e).__name__))
            return
        if bool(gruende) != soll_warnung:
            fehler.append("%s: %s, erwartet %s (%s)" % (name, "⚠️" if gruende else "ok", "⚠️" if soll_warnung else "ok", z[:110]))
        if soll_warnung != z.startswith("⚠️"):
            fehler.append("%s: das ⚠️-Zeichen der Zeile passt nicht zum Urteil (%s)" % (name, z[:60]))
        if enthaelt and enthaelt not in z:
            fehler.append("%s: die Zeile nennt «%s» nicht (%s)" % (name, enthaelt, z[:110]))

    try:
        # ---- Köder: darf NICHT warnen --------------------------------------------------------------------------------------------------------------
        fall("K1 gesund (3,5 h, 167 von 172)", _gesund(jetzt), False, "TikTok 167 von 172")
        fall("K2 viele gedrosselte Posts, aber 52 % aus der Sehdauer", _gesund(jetzt, tiktok=172, halt=90), False)
        fall("K3 genau die Hälfte (20 von 40) ist noch in Ordnung", _gesund(jetzt, tiktok=40, halt=20), False)
        fall("K4 genau 30 TikTok-Beobachtungen mit 0 aus der Sehdauer: zu klein für ein Urteil", _gesund(jetzt, tiktok=30, halt=0), False, "zu wenig für ein Urteil")
        fall("K5 Stand vor 11,9 h", _gesund(jetzt, alter=11.9), False)
        fall("K6 Stand genau vor 12,0 h ist noch in Ordnung", _gesund(jetzt, alter=12.0), False)
        k7 = _gesund(jetzt); k7["quellen_fehler"] = ["Instagram: Attrappe: kein Meta-Zugang"]
        fall("K7 nur eine Instagram-Graph-Meldung (Meta-Zugang seit 05.10. aus)", k7, False)
        fall("K8 Pinterest als Rauschkanal wird genannt, nicht gewarnt", _gesund(jetzt), False, "zählt nicht: pinterest (Median-Score 2)")
        k9 = _gesund(jetzt); k9["stand"] = (jetzt - datetime.timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%S+00:00")
        fall("K9 Stand in anderer Schreibweise (+00:00, ohne Millisekunden)", k9, False)
        fall("K10 Stand 30 h alt unter dem Social-Stopp: pausiert, kein Alarm", _gesund(jetzt, alter=30), False, "pausiert", stopp=True)
        fall("K11 Stand 6 Minuten in der Zukunft (Uhrabweichung) ist kein Fehler", _gesund(jetzt, alter=-0.1), False)
        # ---- echte Fälle: MUSS warnen --------------------------------------------------------------------------------------------------------------
        fall("E1 Sehdauer ausgefallen: 0 von 172", _gesund(jetzt, tiktok=172, halt=0), True, "0 von 172")
        fall("E2 nur 35 % aus der Sehdauer (60 von 172)", _gesund(jetzt, tiktok=172, halt=60), True, "60 von 172")
        fall("E3 knapp unter der Hälfte (19 von 40)", _gesund(jetzt, tiktok=40, halt=19), True, "19 von 40")
        fall("E4 31 TikTok-Beobachtungen mit 0 aus der Sehdauer: schon ein Urteil", _gesund(jetzt, tiktok=31, halt=0), True, "0 von 31")
        fall("E5 Stand vor 12,1 h", _gesund(jetzt, alter=12.1), True, "Stand vor 12,1 h")
        fall("E6 Stand 30 h alt ohne Stopp", _gesund(jetzt, alter=30), True, "Stand vor 30,0 h")
        e7 = _gesund(jetzt); del e7["lernbasis"]
        fall("E7 Datei aus der alten Fassung (ohne lernbasis)", e7, True, "alte Fassung")
        fall("E8 Datei fehlt", None, True, "social/_lernen.json fehlt")
        fall("E9 Datei ist kein JSON", None, True, "social/_lernen.json unlesbar", rohtext="{nicht json")
        fall("E10 Datei ist eine Liste", [1, 2], True, "kein JSON-Objekt")
        e11 = _gesund(jetzt); del e11["stand"]
        fall("E11 Stand fehlt", e11, True, "Stand fehlt")
        e12 = _gesund(jetzt); e12["stand"] = "gestern"
        fall("E12 Stand ist keine Zeit", e12, True, "Stand fehlt oder ist unlesbar")
        fall("E13 Stand liegt 2 h in der Zukunft", _gesund(jetzt, alter=-2), True, "Zukunft")
        e14 = _gesund(jetzt); e14["quellen_fehler"] = ["Metricool tiktok: HTTP 401"]
        fall("E14 Metricool-TikTok-Quelle gestört", e14, True, "Metricool tiktok: HTTP 401")
        e15 = _gesund(jetzt); e15["quellen_fehler"] = ["Metricool: kein Token (Env oder /tmp/metricool.env) → nur Instagram"]
        fall("E15 Metricool ganz ohne Token", e15, True, "Metricool-Quelle gestört")
        e16 = _gesund(jetzt); del e16["lernbasis"]["tiktok_lernwert"]
        fall("E16 lernbasis ohne tiktok_lernwert", e16, True, "tiktok_lernwert")
        e17 = _gesund(jetzt); e17["lernbasis"]["tiktok_lernwert"]["halt"] = "167"
        fall("E17 halt als Zeichenfolge (Typfehler) gilt nicht als Zahl", e17, True, "tiktok_lernwert")
        e18 = _gesund(jetzt); del e18["beobachtungen"]["tiktok"]
        fall("E18 beobachtungen.tiktok fehlt", e18, True, "beobachtungen.tiktok")
        e19 = _gesund(jetzt); del e19["quellen_fehler"]
        fall("E19 quellen_fehler fehlt (beschädigte Datei)", e19, True, "quellen_fehler")
        fall("E20 Stand 30 h alt UND Sehdauer ausgefallen, mit Social-Stopp: die Sehdauer warnt trotzdem", _gesund(jetzt, alter=30, tiktok=172, halt=0), True, "0 von 172", stopp=True)
        e21 = _gesund(jetzt, alter=13, tiktok=100, halt=0); e21["quellen_fehler"] = ["Metricool tiktok: HTTP 500"]
        fall("E21 mehrere Gründe stehen alle in EINER Zeile", e21, True, "Stand vor 13,0 h")
        z21 = m.zeile(*m.analyse(os.path.join(d, "x.json"), jetzt))
        if not ("0 von 100" in z21 and "Metricool tiktok: HTTP 500" in z21 and "\n" not in z21):
            fehler.append("E21: nicht alle Gründe in einer Zeile (%s)" % z21[:120])
        # ---- die Befehlszeile (echter Aufruf der Datei `modpfad`, so wie sie der Aufseher aufruft) ----------------------------------------------------
        def cli(*arg):
            zaehler[0] += 1
            r = subprocess.run([sys.executable, modpfad, *arg], capture_output=True, text=True, timeout=60)
            return r.returncode, (r.stdout or "").strip()
        jetzt_echt = datetime.datetime.now(datetime.timezone.utc)
        ok_pfad, bad_pfad, nix_pfad = os.path.join(d, "ok.json"), os.path.join(d, "bad.json"), os.path.join(d, "nirgends.json")
        json.dump(_gesund(jetzt_echt), open(ok_pfad, "w"))
        json.dump(_gesund(jetzt_echt, halt=0), open(bad_pfad, "w"))
        rc, aus = cli("--datei", ok_pfad)
        if rc != 0 or not aus.startswith("SOCIAL-LERNEN: ok"):
            fehler.append("CLI ok: Exit %s, «%s»" % (rc, aus[:80]))
        rc, aus = cli("--datei", bad_pfad)
        if rc != 0 or not aus.startswith("⚠️ SOCIAL-LERNEN:"):
            fehler.append("CLI Alarm: Exit %s, «%s»" % (rc, aus[:80]))
        rc, aus = cli("--datei", ok_pfad, "--still")
        if rc != 0 or aus != "":
            fehler.append("CLI --still bei ok muss schweigen: Exit %s, «%s»" % (rc, aus[:80]))
        rc, aus = cli("--datei", bad_pfad, "--still")
        if rc != 0 or not aus.startswith("⚠️ SOCIAL-LERNEN:"):
            fehler.append("CLI --still bei Alarm muss die Zeile drucken: Exit %s, «%s»" % (rc, aus[:80]))
        rc, aus = cli("--datei", nix_pfad)
        if rc != 0 or not aus.startswith("⚠️ SOCIAL-LERNEN:") or "fehlt" not in aus:
            fehler.append("CLI fehlende Datei: Exit %s, «%s»" % (rc, aus[:80]))
        rc, aus = cli("--datei")
        if rc != 0 or not aus.startswith("⚠️ SOCIAL-LERNEN: unklar"):
            fehler.append("CLI --datei ohne Wert muss «unklar» sagen, nicht schweigen oder abstürzen: Exit %s, «%s»" % (rc, aus[:80]))
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return fehler, zaehler[0]


# Mutationsprobe: (Name, alt, neu) — `alt` muss GENAU EINMAL im geprüften Teil (oberhalb der Markierung) stehen; die Mutante muss mindestens einen Fehler erzeugen.
_MUTANTEN = [
    ("Altersgrenze 12 h → 1200 h (veralteter Stand fällt nicht auf)", "MAX_ALTER_H = 12.0", "MAX_ALTER_H = 1200.0"),
    ("Altersgrenze: genau 12,0 h schon ein Alarm (> wird >=)", "elif alter > MAX_ALTER_H:", "elif alter >= MAX_ALTER_H:"),
    ("Zukunftsstand wird nicht erkannt", "elif alter < -ZUKUNFT_H:", "elif False:"),
    ("Zukunftsgrenze 12 Minuten → 1000 Stunden", "ZUKUNFT_H = 0.2 ", "ZUKUNFT_H = 1000.0 "),
    ("Zukunftsgrenze 0: schon 6 Minuten Uhrabweichung alarmieren", "ZUKUNFT_H = 0.2 ", "ZUKUNFT_H = 0.0 "),
    ("Stand fehlt: kein Befund", 'if alter is None:\n        gruende.append("Stand fehlt oder ist unlesbar")', "if alter is None:\n        pass"),
    ("Social-Stopp wird ignoriert (alter Stand alarmiert trotz Stopp)", "        if stopp:\n            info.append", "        if False:\n            info.append"),
    ("Social-Stopp unterdrückt jeden Alarm", "    gruende, info = [], []\n    alter = alter_stunden(d, jetzt)", "    gruende, info = [], []\n    alter = alter_stunden(d, jetzt)\n    if stopp:\n        return [], [], alter"),
    ("alte Fassung (ohne lernbasis) wird nicht gemeldet", 'if not isinstance(lb, dict):\n        gruende.append("alte Fassung', 'if not isinstance(lb, dict):\n        info.append("alte Fassung'),
    ("Anteilsgrenze 0,5 → 0 (nichts warnt je)", "MIN_ANTEIL = 0.5", "MIN_ANTEIL = 0.0"),
    ("Anteilsgrenze 0,5 → 1,0 (schon 97 % warnen)", "MIN_ANTEIL = 0.5", "MIN_ANTEIL = 1.0"),
    ("Anteil: genau die Hälfte warnt schon (< wird <=)", "elif halt < MIN_ANTEIL * n:", "elif halt <= MIN_ANTEIL * n:"),
    ("Urteil erst ab 3000 TikTok-Beobachtungen", "MIN_TIKTOK = 30 ", "MIN_TIKTOK = 3000 "),
    ("Urteil schon bei genau 30 Beobachtungen (> wird >=)", "elif n > MIN_TIKTOK:", "elif n >= MIN_TIKTOK:"),
    ("halt als Zeichenfolge wird angenommen", "if isinstance(x, bool) or not isinstance(x, (int, float)):\n        return None", "if isinstance(x, bool):\n        return None\n    x = float(x) if isinstance(x, str) else x\n    if not isinstance(x, (int, float)):\n        return None"),
    ("lernbasis ohne tiktok_lernwert wird nicht gemeldet", 'if halt is None:\n                gruende.append("lernbasis ohne lesbaren tiktok_lernwert")', 'if halt is None:\n                info.append("lernbasis ohne lesbaren tiktok_lernwert")'),
    ("beobachtungen.tiktok fehlt: kein Befund", 'if n is None:\n            gruende.append("beobachtungen.tiktok fehlt")', 'if n is None:\n            info.append("beobachtungen.tiktok fehlt")'),
    ("Rauschkanäle werden nicht genannt", "if isinstance(rk, dict) and rk:", "if False:"),
    ("Metricool-Fehler werden nicht gemeldet", 'if mc:\n            gruende.append', 'if mc:\n            info.append'),
    ("jeder Quellenfehler (auch Instagram) alarmiert", 'mc = [str(f) for f in fehler if str(f).startswith("Metricool")]', "mc = [str(f) for f in fehler]"),
    ("quellen_fehler fehlt: kein Befund", 'if not isinstance(fehler, list):\n        gruende.append("quellen_fehler fehlt")', 'if not isinstance(fehler, list):\n        pass'),
    ("fehlende Datei: kein Befund", 'return None, "social/_lernen.json fehlt"', 'return {"stand": "x"}, None'),
    ("unlesbare Datei: kein Befund", 'return None, "social/_lernen.json unlesbar (%s)" % type(e).__name__', 'return {"stand": "x"}, None'),
    ("Liste statt Objekt wird angenommen", "    if not isinstance(d, dict):\n        return None, \"social/_lernen.json ist kein JSON-Objekt\"", "    if not isinstance(d, dict):\n        return {}, None"),
    ("⚠️-Zeichen fehlt in der Alarmzeile", 'return "⚠️ SOCIAL-LERNEN: " + " · ".join(gruende)', 'return "SOCIAL-LERNEN: " + " · ".join(gruende)'),
    ("nur der erste Grund steht in der Zeile", 'return "⚠️ SOCIAL-LERNEN: " + " · ".join(gruende)', 'return "⚠️ SOCIAL-LERNEN: " + gruende[0]'),
    ("--still schweigt auch bei Alarm", "    if gruende or not still:\n        print(z)", "    if not still:\n        print(z)"),
    ("--still druckt auch bei ok", "    if gruende or not still:\n        print(z)", "    print(z)"),
    ("ein Fehler in der Wache schweigt", 'z, gruende = "⚠️ SOCIAL-LERNEN: unklar (Wache gescheitert: %s)" % type(e).__name__, [True]', 'z, gruende = "", []'),
    ("Exit ≠ 0 im Normalbetrieb", "        print(z)\n    return 0", "        print(z)\n    return 1 if gruende else 0"),
]


def selbsttest():
    import shutil
    import tempfile
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    marke = "# ==== SELBSTTEST ===="
    kopf, trenn, rest = quelle.partition(marke)
    if not trenn:
        print("❌ Selbsttest: Markierung fehlt — die Mutationsprobe kann den geprüften Teil nicht abgrenzen")
        return 1
    fehler, n_pruefungen = _kern(os.path.abspath(__file__))
    ungefangen = []
    if not fehler:
        for name, alt, neu in _MUTANTEN:
            anzahl = kopf.count(alt)
            if anzahl != 1:
                ungefangen.append("%s: Ersetzungsstelle kommt %d× vor (muss genau 1× stehen — die Probe ist selbst kaputt)" % (name, anzahl))
                continue
            d = tempfile.mkdtemp(prefix="slhw-mut-")
            try:
                p = os.path.join(d, "wache_mutante.py")
                with open(p, "w", encoding="utf-8") as f:
                    f.write(kopf.replace(alt, neu, 1) + trenn + rest)
                try:
                    f, _ = _kern(p)
                except Exception as e:   # eine Mutante, die gar nicht mehr läuft, ist auch gefangen
                    f = ["Absturz %s" % type(e).__name__]
                if not f:
                    ungefangen.append(name)
            finally:
                shutil.rmtree(d, ignore_errors=True)
    if fehler or ungefangen:
        print("❌ social_lernen_halt_wache Selbsttest: %d Fehler, %d ungefangene Mutanten" % (len(fehler), len(ungefangen)))
        for z in fehler + ["UNGEFANGEN: " + u for u in ungefangen]:
            print(" - " + z)
        return 1
    print("✅ social_lernen_halt_wache Selbsttest ok (%d Prüfungen, %d/%d Mutanten gefangen)" % (n_pruefungen, len(_MUTANTEN), len(_MUTANTEN)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
