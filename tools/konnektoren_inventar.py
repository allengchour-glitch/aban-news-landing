#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""konnektoren_inventar.py — welcher verbundene Konnektor arbeitet in der Automatik, welcher nur von Hand, welcher gar nicht? (21.12.2026)

ANLASS: Betreiber 21.12.2026 «alle conector nutzen automatisierung, metricool und ads», «nutze alles». Skripte und der Aufseher können KEINE
MCP-Konnektoren aufrufen, das kann nur eine Sitzung (Routinen). Was ein Konnektor für den Shop tut, stand verstreut in Journal und
Routine-Prompts; der am 19.10. geplante Konnektor-Stand (KO-1) wurde nie gebaut. Dieses Werkzeug führt EIN Inventar (data/konnektoren.json)
und druckt daraus EINE Ampelzeile. Es ruft selbst nichts auf (kein Netz) und schreibt nur im Modus --abgleich --schreiben, dort nur Datumsfelder.
Wer startet DICH? automation/engine_keepalive.sh (--zeile, bei den Ampelzeilen, jede Stunde; seit 21.12. abends mit der Ankerprüfung) und
tools/taegliche_pruefungen.py (--pruefen, --selbsttest, --mutation; der Tageslauf bricht derzeit am 900-s-Deckel ab, bevor er dort ankommt).
Ablauf für die Sitzung, die Tabelle in Worten und die schnellen Gewinne: dropship/KONNEKTOREN-AUTOMATIK-2112.md.

INVENTAR data/konnektoren.json, je verbundenem Konnektor genau diese Felder:
  name           so, wie ListConnectors ihn nennt (für den mechanischen Abgleich)
  zweck          wozu er dem Shop dient, oder «kein Bezug zum Shop»
  in_automatik   ja = arbeitet ohne Handgriff (Routine oder Skript) · hand = nur auf Zuruf · nein = ungenutzt · gesperrt = gesperrt, abgelaufen oder Kontingent leer
  wo             Anker als Liste: Repo-Pfad (Datei oder Ordner) ODER «Routine: <Name> [trig_…]» (feste ID) ODER «Routine: <Namensteil>» (Kette aus
                 Einmal-Terminen, deren ID bei jedem Lauf wechselt)
  rhythmus       wann er läuft
  kosten_grenze  was er kostet und was mit ihm nie getan wird
  stand_datum    JJJJ-MM-TT der letzten Messung dieses Eintrags
  dazu frei:     kurz (Name für die Zeile), reset_datum (JJJJ-MM-TT, an dem ein Kontingent wiederkommt), hinweis
Im Kopf: bericht (Pfad des Ablaufdokuments), gemessen_utc (JJJJ-MM-TTTHH:MM:SSZ), abgleich_datum, nicht_verbunden (Namen), abgeschaltet (Einträge wie
oben mit in_automatik gesperrt: Werkzeuge, die es nicht mehr gibt, auf die aber noch Routinen bauen), dazu frei Schlüssel mit «_». Die Datei darf kein
«@» enthalten (öffentliches Repo; die Antworten von whoami und getBrandSettings tragen eine Mailadresse).

  python3 tools/konnektoren_inventar.py --zeile
      KONNEKTOREN: n verbunden · a in der Automatik · h nur von Hand · u ungenutzt (Namen) · g gesperrt/leer · Stand JJJJ-MM-TT
      ⚠️ KONNEKTOREN: …   wenn (1) eine Routine laut «wo» auf einen gesperrten oder abgeschalteten Konnektor baut, (2) die Ankerprüfung (dieselbe wie
                          --pruefen, liest dieselben zwei Dateien) einen Befund hat — die Zeile nennt die ersten zwei, --pruefen alle — oder (3) der
                          älteste stand_datum mehr als 14 Tage zurückliegt. «Stand» ist immer der ÄLTESTE stand_datum der verbundenen Konnektoren.
      Zusatz «Kontingent wieder da, neu messen: …» ab dem Tag NACH dem reset_datum (die Resets kommen im Lauf des Tages, gemessen vidIQ 07:24 und
      Firecrawl 16:51 UTC), solange stand_datum nicht nach dem reset_datum liegt: ein stand_datum AM Reset-Tag zählt nicht als Nachmessung (sie kann
      vor dem Reset gelegen haben). Wer nach dem Reset nachmisst, setzt stand_datum und das NÄCHSTE reset_datum (oder lässt es weg).
      KONNEKTOREN: unklar (…)   bei fehlender, kaputter oder widersprüchlicher Datei (auch: Sicherung fehlt, obwohl ein Anker eine Routine nennt),
                                nie eine stille Entwarnung.
      Exit immer 0, sobald die Zeile gedruckt ist (sonst hängt der Keepalive seine Ersatzzeile an).
  python3 tools/konnektoren_inventar.py --pruefen
      Jeder Anker «wo» zeigt auf eine vorhandene Datei im Repo oder auf eine in dropship/ERINNERUNGEN-SICHERUNG.tsv geführte Routine. Geführt ist
      eine Datenzeile (5 Tab-Spalten, ID vorn) oder eine Kommentarzeile «# [Vorsatz: ]trig_… | Termin oder Cron | Name [| Zusatz]» bzw.
      «# Termin<TAB>trig_…<TAB>Name» (so stehen dort die Routinen frischer Sitzungen und manche Nachträge). Eine ID, hinter der in irgendeiner Zeile
      «GELÖSCHT» steht, gilt NICHT als geführt. Ein Einmal-Termin, der mehr als 3 Tage zurückliegt, gilt als gerissene Kette bzw. erledigt.
      «ja» ohne Anker ist ein Befund. Exit 0 ok · 1 Befund (EINE ⚠️-Zeile, die Einzelheiten eingerückt darunter) · 2 unklar.
      Dieselbe Prüfung läuft in --zeile mit (Prüfer 21.12.2026: im Tageslauf stand KONNEKTOREN-WO an Stelle 120 von 140 und lief nie).
  python3 tools/konnektoren_inventar.py --abgleich LISTE.json [--schreiben]
      LISTE.json = die Antwort von ListConnectors, so wie sie kommt. Meldet: verbunden, aber nicht im Inventar · im Inventar, aber getrennt oder
      verschwunden. Ohne Befund setzt --schreiben stand_datum = heute bei allen UNGENUTZTEN (für sie ist «weiter verbunden» die ganze Messung) und
      abgleich_datum; alle anderen (ja/hand/gesperrt) nennt die Ausgabe zum Nachmessen von Hand. Gelesen werden nur name und connected.
      Exit 0 ok · 1 Befund (nichts geschrieben) · 2 unklar (nichts geschrieben).
  python3 tools/konnektoren_inventar.py --selbsttest     je Schutzbedingung ein Fall; läuft über eine KOPIE an einem anderen Pfad gegen einen Wegwerf-Baum
  python3 tools/konnektoren_inventar.py --mutation       jede Schutzbedingung einzeln ausgebaut: der Selbsttest der Kopie muss fallen
Datum: --heute JJJJ-MM-TT oder Umgebung KONNEKTOREN_HEUTE (der Parameter gewinnt), sonst heute in UTC. KONNEKTOREN_REPO=<ordner> lenkt Inventar und Sicherung um.
"""
import concurrent.futures as cf
import datetime as dt
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

BAUM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # hier liegt der Code (tools/)
REPO = os.environ.get("KONNEKTOREN_REPO") or BAUM                      # hier liegen Inventar und Sicherung
INVENTAR = os.path.join("data", "konnektoren.json")
SICHERUNG = os.path.join("dropship", "ERINNERUNGEN-SICHERUNG.tsv")
STUFEN = ("ja", "hand", "nein", "gesperrt")
PFLICHT = ("name", "zweck", "in_automatik", "wo", "rhythmus", "kosten_grenze", "stand_datum")
FREI = ("kurz", "reset_datum", "hinweis")
KOPF = ("bericht", "gemessen_utc", "abgleich_datum", "konnektoren", "nicht_verbunden", "abgeschaltet")
ALT_TAGE = 14            # ein Stand, der länger zurückliegt, ist ⚠️
ROUTINE_FRIST_TAGE = 3   # ein Einmal-Termin, der länger zurückliegt, trägt keine Automatik mehr
NAMENSTEIL_MIN = 8       # «Routine: <Namensteil>» ohne ID braucht mindestens so viele Zeichen (sonst trifft er jede Zeile)
NAME, NAME_WO, NAME_AB = "KONNEKTOREN", "KONNEKTOREN-WO", "KONNEKTOREN-ABGLEICH"
WARN = "\u26a0\ufe0f"    # «⚠️» mit Variationsselektor, so beginnen die Warnzeilen des Aufsehers
ID_RE = re.compile(r"^trig_[0-9A-Za-z]{24}$")
ZEIT_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
ROUTINE_RE = re.compile(r"^Routine:\s*(.+?)(?:\s*\[(trig_[0-9A-Za-z]{24})\])?\s*$")
KOMMENTAR_RE = re.compile(r"(trig_[0-9A-Za-z]{24})\s*\|\s*([^|]+?)\s*\|\s*(.+?)\s*$")                       # «# [Vorsatz: ]trig_… | Termin/Cron | Name …»
KOMMENTAR_TAB_RE = re.compile(r"^#\s*(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)\t(trig_[0-9A-Za-z]{24})\t(.+?)\s*$")   # «# Termin<TAB>trig_…<TAB>Name»
GELOESCHT_RE = re.compile(r"(trig_[0-9A-Za-z]{24})\s*(?:\([^)]*\)\s*)?GEL(?:Ö|OE)SCHT")                       # «trig_… [(Grund)] GELÖSCHT»


class Unklar(Exception):
    """Mit dieser Meldung lautet die Zeile «…: unklar (…)»."""


def tag(text, feld="Datum"):
    """«JJJJ-MM-TT» → date; alles andere → Unklar."""
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text) if isinstance(text, str) else None
    try:
        return dt.date(*[int(x) for x in m.groups()])
    except (AttributeError, ValueError):
        raise Unklar("%s «%s» ist kein Datum der Form JJJJ-MM-TT" % (feld, text))


def heute_von(text=None):
    """Der Tag, gegen den gerechnet wird: Parameter, sonst Umgebung KONNEKTOREN_HEUTE, sonst heute in UTC."""
    if text is None:
        text = os.environ.get("KONNEKTOREN_HEUTE") or None
    if text is None:
        return dt.datetime.now(dt.timezone.utc).date()
    return tag(text, "Tagesangabe")


def anzeige(e):
    """Der Name für die Zeile: «kurz», sonst der volle Name."""
    return e.get("kurz") or e["name"]


def _kurzliste(namen, n=5):
    return ", ".join(namen[:n]) + (" (+%d)" % (len(namen) - n) if len(namen) > n else "")


def routine_ref(w):
    """«Routine: Name [trig_…]» → (Name, ID oder None); jeder andere Anker ist ein Pfad → None."""
    m = ROUTINE_RE.match(w)
    return (m.group(1).strip(), m.group(2)) if m else None


def _eintrag_pruefen(e, ort, namen, nur_gesperrt=False):
    """Form eines Eintrags; jeder Verstoss ist «unklar» (ein Tippfehler darf nie als Zahl in der Zeile landen)."""
    if not isinstance(e, dict):
        raise Unklar("%s ist kein Objekt" % ort)
    fehlt = [f for f in PFLICHT if f not in e]
    if fehlt:
        raise Unklar("%s: Feld %s fehlt" % (ort, ", ".join(fehlt)))
    fremd = [f for f in e if f not in PFLICHT + FREI]
    if fremd:
        raise Unklar("%s: unbekanntes Feld %s (Tippfehler? erlaubt: %s)" % (ort, ", ".join(fremd), ", ".join(PFLICHT + FREI)))
    for f in ("name", "zweck", "rhythmus", "kosten_grenze") + tuple(x for x in ("kurz", "hinweis") if x in e):
        if not isinstance(e[f], str) or (f in ("name", "zweck", "kurz") and not e[f].strip()):
            raise Unklar("%s: Feld %s muss Text sein%s" % (ort, f, " und darf nicht leer sein" if f in ("name", "zweck", "kurz") else ""))
    ort = "%s «%s»" % (ort, e["name"])
    if e["name"].strip().lower() in namen:
        raise Unklar("%s steht doppelt im Inventar" % ort)
    namen.add(e["name"].strip().lower())
    if e["in_automatik"] not in STUFEN:
        raise Unklar("%s: in_automatik «%s» ist keiner der Werte %s" % (ort, e["in_automatik"], "/".join(STUFEN)))
    if nur_gesperrt and e["in_automatik"] != "gesperrt":
        raise Unklar("%s steht unter «abgeschaltet», dort muss in_automatik «gesperrt» sein" % ort)
    if not isinstance(e["wo"], list) or any(not isinstance(w, str) or not w.strip() for w in e["wo"]):
        raise Unklar("%s: wo muss eine Liste nicht-leerer Texte sein" % ort)
    tag(e["stand_datum"], "%s: stand_datum" % ort)
    if "reset_datum" in e:
        tag(e["reset_datum"], "%s: reset_datum" % ort)


def lade(repo):
    """Inventar lesen und auf Form prüfen. Fehlt es, ist es kein JSON oder widerspricht es sich → Unklar."""
    pfad = os.path.join(repo, INVENTAR)
    try:
        with open(pfad, encoding="utf-8") as f:
            roh = f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise Unklar("Inventar %s fehlt oder ist nicht lesbar (%s: %s)" % (INVENTAR, type(e).__name__, pfad))
    if "@" in roh:
        raise Unklar("Inventar %s enthält «@» (Mailadresse?): die Datei liegt im öffentlichen Repo" % INVENTAR)
    try:
        d = json.loads(roh)
    except ValueError as e:
        raise Unklar("Inventar %s ist kein gültiges JSON (%s)" % (INVENTAR, e))
    if not isinstance(d, dict):
        raise Unklar("Inventar %s: die oberste Ebene muss ein Objekt sein" % INVENTAR)
    fremd = [k for k in d if k not in KOPF and not k.startswith("_")]
    if fremd:
        raise Unklar("Inventar %s: unbekannter Schlüssel %s (Tippfehler? erlaubt: %s und Schlüssel mit «_»)" % (INVENTAR, ", ".join(fremd), ", ".join(KOPF)))
    if not isinstance(d.get("konnektoren"), list) or not d["konnektoren"]:
        raise Unklar("Inventar %s ohne nicht-leere Liste «konnektoren»" % INVENTAR)
    namen = set()
    for i, e in enumerate(d["konnektoren"], 1):
        _eintrag_pruefen(e, "Konnektor %d" % i, namen)
    if not isinstance(d.get("abgeschaltet", []), list):
        raise Unklar("Inventar %s: «abgeschaltet» muss eine Liste sein" % INVENTAR)
    for i, e in enumerate(d.get("abgeschaltet", []), 1):
        _eintrag_pruefen(e, "abgeschaltet %d" % i, namen, nur_gesperrt=True)
    nv = d.get("nicht_verbunden", [])
    if not isinstance(nv, list) or any(not isinstance(x, str) or not x.strip() for x in nv):
        raise Unklar("Inventar %s: «nicht_verbunden» muss eine Liste von Namen sein" % INVENTAR)
    doppelt = [x for x in nv if x.strip().lower() in namen]
    if doppelt:
        raise Unklar("Inventar %s: %s steht unter konnektoren UND unter nicht_verbunden" % (INVENTAR, ", ".join(doppelt)))
    if "abgleich_datum" in d:
        tag(d["abgleich_datum"], "abgleich_datum")
    if "gemessen_utc" in d and not (isinstance(d["gemessen_utc"], str) and ZEIT_RE.match(d["gemessen_utc"])):
        raise Unklar("Inventar %s: «gemessen_utc» «%s» ist keine UTC-Zeit JJJJ-MM-TTTHH:MM:SSZ" % (INVENTAR, d["gemessen_utc"]))
    if "bericht" in d and (not isinstance(d["bericht"], str) or not d["bericht"].strip()):
        raise Unklar("Inventar %s: «bericht» muss ein Pfad sein" % INVENTAR)
    return d


def bauen_auf_gesperrt(inv):
    """[(Konnektor, «gesperrt/leer» oder «abgeschaltet», [Routine-Namen])] für jeden gesperrten Eintrag, auf den laut «wo» eine Routine baut.
    Ein Datei-Anker zählt nicht: ein Skript kann keinen Konnektor aufrufen, eine Routine schon."""
    quellen = [(e, "gesperrt/leer") for e in inv["konnektoren"] if e["in_automatik"] == "gesperrt"]
    quellen += [(e, "abgeschaltet") for e in inv.get("abgeschaltet", [])]
    aus = []
    for e, wort in quellen:
        r = [routine_ref(w)[0] for w in e["wo"] if routine_ref(w)]
        if r:
            aus.append((anzeige(e), wort, r))
    return aus


def zeile_aus(inv, heute, anker=None):
    """Rein: die Ampelzeile aus dem geprüften Inventar, dem Tag und den Befunden der Ankerprüfung (Liste aus pruefe_wo; None = nicht geprüft)."""
    k = inv["konnektoren"]
    je = {s: [e for e in k if e["in_automatik"] == s] for s in STUFEN}
    staende = [(tag(e["stand_datum"]), anzeige(e)) for e in k]
    zukunft = [a for t, a in staende if t > heute]
    if zukunft:
        raise Unklar("stand_datum liegt nach dem %s bei %s (Tippfehler?)" % (heute.isoformat(), _kurzliste(zukunft)))
    stand = min(t for t, _ in staende)
    ungenutzt = " (%s)" % ", ".join(anzeige(e) for e in je["nein"]) if je["nein"] else ""
    kern = "%d verbunden · %d in der Automatik · %d nur von Hand · %d ungenutzt%s · %d gesperrt/leer · Stand %s" % (
        len(k), len(je["ja"]), len(je["hand"]), len(je["nein"]), ungenutzt, len(je["gesperrt"]), stand.isoformat())
    warn = []
    bau = bauen_auf_gesperrt(inv)
    if bau:
        n = sum(len(r) for _, _, r in bau)
        teile = "; ".join("%s (%s): %s" % (a, wort, ", ".join("«%s»" % x for x in r)) for a, wort, r in bau)
        ablauf = " (Ablauf: %s)" % inv["bericht"] if inv.get("bericht") else ""
        warn.append("%d Routine%s auf gesperrte Konnektoren — %s — Prompt umstellen, dann Inventar nachziehen%s" % (n, " baut" if n == 1 else "n bauen", teile, ablauf))
    if anker:
        n = len(anker)
        rest = " … (+%d)" % (n - 2) if n > 2 else ""
        warn.append("%d Anker-Befund%s — %s%s — Einzelheiten: tools/konnektoren_inventar.py --pruefen" % (n, "" if n == 1 else "e", "; ".join(anker[:2]), rest))
    if (heute - stand).days > ALT_TAGE:
        alt = [a for t, a in staende if (heute - t).days > ALT_TAGE]
        warn.append("Stand %s ist %d Tage alt (Grenze %d) bei %s — neu messen: ListConnectors und Guthaben lesen, dann tools/konnektoren_inventar.py --abgleich" % (
            stand.isoformat(), (heute - stand).days, ALT_TAGE, _kurzliste(alt)))
    # Prüfer 21.12.2026: erst ab dem Tag NACH dem Reset-Tag (der Reset kommt im Lauf des Tages), und ein stand_datum AM Reset-Tag ist keine Nachmessung
    wieder = ["%s (Reset %s)" % (anzeige(e), e["reset_datum"]) for e in k
              if "reset_datum" in e and tag(e["stand_datum"]) <= tag(e["reset_datum"]) < heute]
    zusatz = " · Kontingent wieder da, neu messen: " + ", ".join(wieder) if wieder else ""
    if warn:
        return "%s %s: %s · %s%s" % (WARN, NAME, " · ".join(warn), kern, zusatz)
    return "%s: %s%s" % (NAME, kern, zusatz)


def zeile(repo=None, heute_text=None):
    """Die eine Zeile, mit der Ankerprüfung (dieselben zwei Dateien wie --pruefen, kein Netz). Jede Störung wird zu «unklar (…)», nie zu einer Entwarnung."""
    repo = repo or REPO
    try:
        inv = lade(repo)
        heute = heute_von(heute_text)
        return zeile_aus(inv, heute, pruefe_wo(inv, repo, heute)[0])
    except Unklar as e:
        return "%s: unklar (%s)" % (NAME, e)


def norm(s):
    """Namensvergleich ohne Auslassungszeichen, Gross-/Kleinschreibung und Mehrfach-Leerraum."""
    return re.sub(r"\s+", " ", s.replace("…", "").replace("...", "")).strip().lower()


def lade_routinen(repo):
    """Sicherung → Liste {id, termin, name, einmal}: Datenzeilen (5 Tab-Spalten, ID vorn) und die Kommentarformen «# [Vorsatz: ]trig_… | Termin | Name»
    und «# Termin<TAB>trig_…<TAB>Name». Eine ID, hinter der in IRGENDEINER Zeile «GELÖSCHT» steht, zählt nicht (auch wenn sie vorher eingetragen war);
    eine ID, die nur im Fliesstext eines Nachtrags steht, zählt ebenfalls nicht."""
    pfad = os.path.join(repo, SICHERUNG)
    try:
        with open(pfad, encoding="utf-8") as f:
            zeilen = f.read().splitlines()
    except (OSError, UnicodeDecodeError) as e:
        raise Unklar("Sicherung %s fehlt oder ist nicht lesbar (%s: %s)" % (SICHERUNG, type(e).__name__, pfad))
    aus, weg = [], set()
    for z in zeilen:
        weg.update(GELOESCHT_RE.findall(z))
        if z.startswith("#"):
            m = KOMMENTAR_TAB_RE.match(z)
            if m:
                aus.append({"id": m.group(2), "termin": m.group(1), "name": m.group(3).strip()})
                continue
            m = KOMMENTAR_RE.search(z)
            if m:
                aus.append({"id": m.group(1), "termin": m.group(2).strip(), "name": m.group(3).strip()})
            continue
        sp = [s.strip() for s in z.split("\t")]
        if len(sp) == 5 and ID_RE.match(sp[0]):
            aus.append({"id": sp[0], "termin": sp[2], "name": sp[3]})
    aus = [r for r in aus if r["id"] not in weg]
    for r in aus:
        r["einmal"] = bool(ZEIT_RE.match(r["termin"]))
    return aus


def pruefe_wo(inv, repo, heute):
    """Rein lesend: (Befunde, Zahl der Datei-Anker, Zahl der Routine-Anker). Unklar, wenn eine Routine genannt ist und die Sicherung fehlt."""
    befunde, nd, nr, routinen = [], 0, 0, None
    if inv.get("bericht") and not os.path.exists(os.path.join(repo, inv["bericht"])):
        befunde.append("bericht: Datei fehlt: %s" % inv["bericht"])
    for e in inv["konnektoren"] + inv.get("abgeschaltet", []):
        a = anzeige(e)
        if e["in_automatik"] == "ja" and not e["wo"]:
            befunde.append("%s: «in der Automatik» ohne Anker (wo ist leer)" % a)
        for w in e["wo"]:
            ref = routine_ref(w)
            if ref is None:
                nd += 1
                if w.lower().startswith("routine") or "[trig_" in w:
                    befunde.append("%s: «%s» ist weder Pfad noch gültige Routine-Angabe (Form: Routine: Name [trig_ + 24 Zeichen])" % (a, w))
                elif os.path.isabs(w) or ".." in w.replace("\\", "/").split("/"):
                    befunde.append("%s: der Anker muss ein Pfad im Repo sein: %s" % (a, w))
                elif not os.path.exists(os.path.join(repo, w)):
                    befunde.append("%s: Datei fehlt: %s" % (a, w))
                continue
            nr += 1
            name, rid = ref
            if "[trig_" in name:
                befunde.append("%s: «%s» trägt keine gültige ID (trig_ + 24 Zeichen)" % (a, w))
                continue
            if routinen is None:
                routinen = lade_routinen(repo)
            if rid:
                treffer = [r for r in routinen if r["id"] == rid]
                if not treffer:
                    befunde.append("%s: Routine «%s» [%s] ist in %s nicht geführt" % (a, name, rid, SICHERUNG))
                elif norm(name) not in norm(treffer[0]["name"]):
                    befunde.append("%s: Routine [%s] heisst in der Sicherung «%s», nicht «%s»" % (a, rid, treffer[0]["name"], name))
            elif len(norm(name)) < NAMENSTEIL_MIN:
                befunde.append("%s: Namensteil «%s» ist zu kurz (mindestens %d Zeichen oder die ID nennen)" % (a, name, NAMENSTEIL_MIN))
                continue
            else:
                treffer = [r for r in routinen if norm(name) in norm(r["name"])]
                if not treffer:
                    befunde.append("%s: Routine «%s» ist in %s nicht geführt" % (a, name, SICHERUNG))
            if treffer and all(r["einmal"] for r in treffer):
                letzte = max(r["termin"] for r in treffer)[:10]
                if (heute - tag(letzte, "Termin")).days > ROUTINE_FRIST_TAGE:
                    befunde.append("%s: Routine «%s» zuletzt am %s geführt (Einmal-Termin, mehr als %d Tage her): Kette gerissen oder Termin erledigt, Eintrag nachziehen" % (
                        a, name, letzte, ROUTINE_FRIST_TAGE))
    return befunde, nd, nr


def lies_liste(pfad):
    """Antwort von ListConnectors → {name: True | False | None | «fehlt»}. Gelesen werden NUR name und connected."""
    try:
        with open(pfad, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, UnicodeDecodeError, ValueError) as e:
        raise Unklar("Liste %s fehlt oder ist kein JSON (%s)" % (pfad, type(e).__name__))
    if isinstance(d, list) and len(d) == 1 and isinstance(d[0], dict) and "name" not in d[0] and isinstance(d[0].get("text"), str):
        try:
            d = json.loads(d[0]["text"])       # so legt der Harness grosse Antworten ab: [{"type": "text", "text": "[…]"}]
        except ValueError:
            raise Unklar("Liste %s: der Text im Umschlag ist kein JSON" % pfad)
    if not isinstance(d, list) or not d:
        raise Unklar("Liste %s ist keine nicht-leere Liste (ein leerer Auszug belegt nichts)" % pfad)
    aus = {}
    for x in d:
        if not isinstance(x, dict) or not isinstance(x.get("name"), str) or not x["name"].strip():
            raise Unklar("Liste %s: Eintrag ohne name" % pfad)
        name = x["name"].strip()
        if name in aus:
            raise Unklar("Liste %s: «%s» steht doppelt" % (pfad, name))
        v = x.get("connected", "fehlt")
        aus[name] = v if v is True or v is False or v is None else "fehlt"
    return aus


def abgleich(inv, live):
    """Rein: (Befunde, Hinweise, Namen mit unklarem Status)."""
    kn = {e["name"]: e for e in inv["konnektoren"]}
    nv = set(inv.get("nicht_verbunden", []))
    befunde, hinweise, unklar = [], [], []
    for name, e in kn.items():
        v = live.get(name, "weg")
        if v is True:
            continue
        if v is None or v == "fehlt":
            unklar.append(anzeige(e))
        elif v == "weg":
            befunde.append("%s steht im Inventar (%s), fehlt aber in der Liste: getrennt oder umbenannt?" % (anzeige(e), e["in_automatik"]))
        else:
            befunde.append("%s ist nicht mehr verbunden (im Inventar: %s)" % (anzeige(e), e["in_automatik"]))
    for name, v in live.items():
        if name in kn:
            continue
        if v is True:
            befunde.append("%s ist verbunden, steht aber nicht im Inventar%s: Eintrag anlegen (Zweck, Stand, Kostengrenze)" % (
                name, " (bisher unter nicht_verbunden)" if name in nv else ""))
        elif name not in nv:
            hinweise.append("%s ist installiert, aber nicht verbunden und fehlt unter nicht_verbunden" % name)
    for name in sorted(nv - set(live)):
        hinweise.append("%s steht unter nicht_verbunden, fehlt aber in der Liste (deinstalliert?)" % name)
    return befunde, hinweise, unklar


def schreibe(repo, inv):
    """Inventar in der festen Form zurückschreiben (über eine Nachbardatei, dann umbenennen). Nie mit «@»."""
    text = json.dumps(inv, ensure_ascii=False, indent=2) + "\n"
    if "@" in text:
        raise Unklar("Schreiben abgelehnt: der neue Inhalt enthielte «@»")
    pfad = os.path.join(repo, INVENTAR)
    with open(pfad + ".neu", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(pfad + ".neu", pfad)


def cli_pruefen(heute_text=None, repo=None):
    try:
        inv = lade(repo or REPO)
        befunde, nd, nr = pruefe_wo(inv, repo or REPO, heute_von(heute_text))
    except Unklar as e:
        print("%s: unklar (%s)" % (NAME_WO, e))
        return 2
    if befunde:
        n = len(befunde)
        print("%s %s: %d Befund%s — %s%s" % (WARN, NAME_WO, n, "" if n == 1 else "e", "; ".join(befunde[:3]), " … (+%d)" % (n - 3) if n > 3 else ""))
        for b in befunde:
            print("  - " + b)
        return 1
    print("%s: ok — %d Anker geprüft (%d Dateien, %d Routinen) in %d Einträgen" % (NAME_WO, nd + nr, nd, nr, len(inv["konnektoren"]) + len(inv.get("abgeschaltet", []))))
    return 0


def cli_abgleich(pfad, schreiben, heute_text=None, repo=None):
    repo = repo or REPO
    try:
        inv = lade(repo)
        heute = heute_von(heute_text)
        befunde, hinweise, unklar = abgleich(inv, lies_liste(pfad))
        if unklar:
            raise Unklar("Verbindungsstatus nicht prüfbar (connected fehlt oder ist null) bei %s — nichts geschrieben, mit einer frischen Liste wiederholen" % _kurzliste(unklar))
        if befunde:
            n = len(befunde)
            print("%s %s: %d Befund%s, nichts geschrieben — %s%s" % (WARN, NAME_AB, n, "" if n == 1 else "e", "; ".join(befunde[:3]), " … (+%d)" % (n - 3) if n > 3 else ""))
            for b in befunde:
                print("  - " + b)
            for h in hinweise:
                print("  Hinweis: " + h)
            return 1
        ungenutzt = [e for e in inv["konnektoren"] if e["in_automatik"] == "nein"]
        rest = [anzeige(e) for e in inv["konnektoren"] if e["in_automatik"] != "nein" and tag(e["stand_datum"]) < heute]
        if schreiben:
            for e in ungenutzt:
                if tag(e["stand_datum"]) < heute:
                    e["stand_datum"] = heute.isoformat()
            inv["abgleich_datum"] = heute.isoformat()
            schreibe(repo, inv)
    except Unklar as e:
        print("%s: unklar (%s)" % (NAME_AB, e))
        return 2
    tat = "stand_datum %s gesetzt bei %d ungenutzten" % (heute.isoformat(), len(ungenutzt)) if schreiben else "Trockenlauf (--schreiben setzt stand_datum bei %d ungenutzten)" % len(ungenutzt)
    print("%s: ok — %d von %d Konnektoren weiter verbunden, kein neuer · %s%s" % (
        NAME_AB, len(inv["konnektoren"]), len(inv["konnektoren"]), tat, " · von Hand nachmessen und stand_datum setzen: " + _kurzliste(rest, 30) if rest else ""))
    for h in hinweise:
        print("  Hinweis: " + h)
    return 0


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    heute_text = None
    if "--heute" in a:
        i = a.index("--heute")
        if i + 1 >= len(a):
            print("%s: unklar (--heute ohne Datum)" % NAME)
            return 2
        heute_text = a[i + 1]
        del a[i:i + 2]
    if a == ["--selbsttest"]:
        return selbsttest()
    if a == ["--mutation"]:
        return mutation()
    if a == ["--zeile"]:
        print(zeile(heute_text=heute_text))
        return 0
    if a == ["--pruefen"]:
        return cli_pruefen(heute_text)
    if len(a) in (2, 3) and a[0] == "--abgleich" and (len(a) == 2 or a[2] == "--schreiben"):
        return cli_abgleich(a[1], len(a) == 3, heute_text)
    print("%s: unklar (unbekannter Aufruf «%s» — erlaubt: --zeile, --pruefen, --abgleich LISTE.json [--schreiben], --selbsttest, --mutation, dazu --heute JJJJ-MM-TT)" % (NAME, " ".join(a)))
    return 2


# ==== AB HIER NUR SELBSTTEST UND MUTATIONSPROBE (die Mutationsprobe verändert ausschliesslich den Programmcode ÜBER dieser Zeile) ====

def _id(b):
    return "trig_" + b * 24


def _e(name, stufe="nein", wo=(), stand="2026-12-21", **mehr):
    e = {"name": name, "zweck": "Zweck von " + name, "in_automatik": stufe, "wo": list(wo), "rhythmus": "täglich", "kosten_grenze": "keine", "stand_datum": stand}
    e.update(mehr)
    return e


def _gut():
    """Kleines Inventar mit jeder Stufe: 3 ja, 1 hand, 2 nein, 2 gesperrt (davon eines mit Datei-Anker, keines mit Routine)."""
    return {"bericht": "dropship/BERICHT.md", "gemessen_utc": "2026-12-21T17:00:00Z", "konnektoren": [
        _e("Shopify", "ja", ["automation/a.sh", "Routine: Bestellwächter [%s]" % _id("A")]),
        _e("Metricool Social Media Management", "ja", ["automation/b.py", "Routine: Selbstlernen Werbestil [%s]" % _id("B")], kurz="Metricool"),
        _e("HYPD AI", "ja", ["Routine: Werbe-Wache täglich", "dropship/ordner"], kurz="HYPD"),
        _e("vidIQ", "hand", reset_datum="2026-12-24"),
        _e("Canva"),
        _e("Picsart Media Studio", kurz="Picsart"),
        _e("Opus Growth", "gesperrt"),
        _e("Higgsfield", "gesperrt", ["dropship/BERICHT.md"]),
    ], "nicht_verbunden": ["Ahrefs", "Personal Finance"]}


KERN_GUT = "8 verbunden · 3 in der Automatik · 1 nur von Hand · 2 ungenutzt (Canva, Picsart) · 2 gesperrt/leer · Stand 2026-12-21"


def _tsv():
    return ("# Sicherung (Test)\n# SITZUNG: session_000000000000000000000000\n# id\ttyp\ttermin_utc\tname\tprompt_in\n"
            + "%s\tcron\tCRON_TZ=Europe/Zurich 17 7 * * 1\tLuxeStyle: Selbstlernen Werbestil (wöchentlich)\tnotiz-t1\n" % _id("B")
            + "%s\teinmal\t2026-12-20T20:08:00Z\tWerbe-Wache täglich (alles pausiert)\tKette\n" % _id("C")
            + "%s\teinmal\t2026-12-21T20:08:00Z\tWerbe-Wache täglich (alles pausiert)\tKette\n" % _id("D")
            + "%s\teinmal\t2026-12-01T09:00:00Z\tKlaviyo E1 Filter nachmessen\tnotiz-t3\n" % _id("F")
            + "%s\tcron\t25 */4 * * *\tLuxeStyle: Autonome Verbesserungsrunde (alle 4 h, misst…\tnotiz-t8\n" % _id("H")
            + "%s\teinmal\t2026-11-02T09:00:00Z\tAutonome Verbesserungsrunde: Sonderlauf\tnotiz-t8\n" % _id("I")
            + "# Nachtrag: %s (Kundenmail-Erinnerung) GELÖSCHT, weil der Entwurf gelöscht wurde\n" % _id("E")
            + "# %s | CRON_TZ=Europe/Zurich 20 8,18 * * * | LuxeStyle: Bestellwächter (08:20 und 18:20) | frische Sitzung\n" % _id("A")
            + "# %s | 2026-12-22T08:15:00Z | Ausgleichskasse Wiedervorlage, an diese Sitzung gebunden\n" % _id("G")
            + "# 15.12. 23:15 UTC: %s | 2026-12-29T09:20:00Z | Musik-A/B auswerten + Klaviyo nachmessen\n" % _id("J")
            + "# 15.12. 15:55 UTC: %s | 2027-01-22T08:37:00Z | AHV-Rechnung bis 30.01., einmalig\n" % _id("N")
            + "# 15.12. 18:40 UTC: %s GELÖSCHT (bezahlt); neu %s | 2027-01-05T08:47:00Z | UID-Brief prüfen, einmalig\n" % (_id("N"), _id("O"))
            + "# 2027-01-02T09:13:00Z\t%s\tSilvester-Reihe Startseite ausbauen (ZURUECK=1)\n" % _id("P")
            + "# 09.12. 09:45 UTC: %s (Gratis-Plan) abgearbeitet — nur Fliesstext, kein Eintrag\n" % _id("Q")
            + "%s\tcron\t0 9 * * *\tKundenmail-Nachfass alt (Löschvermerk ohne Umlaut)\tnotiz-t9\n" % _id("R")
            + "# Nachtrag: %s GELOESCHT (Schreibweise ohne Umlaut)\n" % _id("R")
            # die drei Routinen der Köder-Fälle (Routine auf gesperrtem Konnektor): geführt, damit die Ankerprüfung in --zeile dort nichts meldet
            + "%s\tcron\tCRON_TZ=Europe/Zurich 47 8 4 * *\tBuchhaltung: Monatslauf (4. des Monats)\tnotiz-t10\n" % _id("K")
            + "# %s | CRON_TZ=Europe/Zurich 37 5 * * * | Auswahl-Lauf täglich prüfen | frische Sitzung\n" % _id("L")
            + "# %s | CRON_TZ=Europe/Zurich 43 3 * * 1 | Krypto-Wochenroutine | frische Sitzung\n" % _id("M"))


def _liste(inv, **anders):
    """Antwort von ListConnectors zu einem Inventar: alle Konnektoren verbunden, die nicht verbundenen mit ihrem Status; anders = Name → Wert."""
    aus = [{"name": e["name"], "description": "Kontakt hilfe" + chr(64) + "example.invalid", "connected": True, "userEmail": "niemand" + chr(64) + "example.invalid"} for e in inv["konnektoren"]]
    aus += [{"name": n, "connected": False} if n != "Personal Finance" else {"name": n, "enabledInChat": False} for n in inv.get("nicht_verbunden", [])]
    for x in aus:
        if x["name"] in anders:
            if anders[x["name"]] == "weg":
                x["name"] = None
            else:
                x["connected"] = anders[x["name"]]
    return [x for x in aus if x["name"] is not None]


def _summen(z):
    """Gegenprobe der Zahlen einer Zeile: n = a + h + u + g und u = Zahl der Namen in der Klammer. None, wenn die Zeile keinen Kern trägt."""
    m = re.search(r"(\d+) verbunden · (\d+) in der Automatik · (\d+) nur von Hand · (\d+) ungenutzt(?: \(([^)]*)\))? · (\d+) gesperrt/leer · Stand ", z)
    if not m:
        return None
    n, a, h, u, namen, g = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)), m.group(5), int(m.group(6))
    return n == a + h + u + g and u == (len(namen.split(", ")) if namen else 0)


def selbsttest():
    """Je Schutzbedingung ein Fall. Geprüft wird eine KOPIE dieses Werkzeugs an einem anderen Pfad (als Modul geladen und als Prozess gestartet), gegen einen
    Wegwerf-Baum mit eigenem Inventar und eigener Sicherung, mit eingespritztem Tag. Kein Netz; im echten Repo wird nichts geschrieben."""
    faelle, fehler = [0], []

    def pruefe(name, ist, soll):
        faelle[0] += 1
        if ist != soll:
            fehler.append("%s: %r ≠ %r" % (name, ist, soll))

    echt = os.path.join(BAUM, INVENTAR)
    echt_vorher = hashlib.sha256(open(echt, "rb").read()).hexdigest() if os.path.exists(echt) else None
    pruefe("WARN trägt den Variationsselektor U+FE0F", WARN.encode("utf-8"), b"\xe2\x9a\xa0\xef\xb8\x8f")
    with tempfile.TemporaryDirectory(prefix="konnektoren_test_") as t:
        repo = os.path.join(t, "repo")
        for ordner in ("data", "automation", os.path.join("dropship", "ordner")):
            os.makedirs(os.path.join(repo, ordner))
        pi, ps = os.path.join(repo, INVENTAR), os.path.join(repo, SICHERUNG)
        kopie = os.path.join(t, "anderer_pfad", "tools", "konnektoren_inventar.py")
        os.makedirs(os.path.dirname(kopie))
        shutil.copyfile(os.path.abspath(__file__), kopie)
        spec = importlib.util.spec_from_file_location("konnektoren_inventar_kopie", kopie)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)                      # alle Regeln kommen ab hier aus der KOPIE

        def schreib(pfad, text):
            with open(pfad, "w", encoding="utf-8") as f:
                f.write(text)

        def setze(inv):
            schreib(pi, json.dumps(inv, ensure_ascii=False, indent=2) + "\n")

        for datei in ("automation/a.sh", "automation/b.py", "dropship/BERICHT.md"):
            schreib(os.path.join(repo, datei), "x\n")
        schreib(ps, _tsv())

        def zeile_von(inv, heute="2026-12-21"):
            setze(inv)
            return m.zeile(repo, heute)

        def lauf(*argv, repo_env=repo, heute_env=None, tz=None, skript=kopie):
            env = {k: v for k, v in os.environ.items() if k not in ("KONNEKTOREN_REPO", "KONNEKTOREN_HEUTE")}
            if repo_env is not None:
                env["KONNEKTOREN_REPO"] = repo_env
            if heute_env is not None:
                env["KONNEKTOREN_HEUTE"] = heute_env
            if tz:
                env["TZ"] = tz
            p = subprocess.run([sys.executable, skript] + list(argv), capture_output=True, text=True, env=env, cwd=t, timeout=120)
            return p.returncode, p.stdout

        # ---- die Zeile: Zählung, Namen, Stand
        z_gut = zeile_von(_gut())
        pruefe("gutes Inventar: Zählung je Stufe, Kurznamen, Stand", z_gut, "KONNEKTOREN: " + KERN_GUT)
        pruefe("Gegenprobe der Zahlen: verbunden = Summe der Stufen, ungenutzt = Zahl der Namen", _summen(z_gut), True)
        pruefe("Gegenprobe der Gegenprobe: eine verfälschte Zeile fällt auf", _summen(z_gut.replace("8 verbunden", "9 verbunden")), False)
        inv = _gut()
        inv["konnektoren"][4]["in_automatik"] = inv["konnektoren"][5]["in_automatik"] = "hand"
        pruefe("kein ungenutzter: «0 ungenutzt» ohne Klammer", zeile_von(inv),
               "KONNEKTOREN: 8 verbunden · 3 in der Automatik · 3 nur von Hand · 0 ungenutzt · 2 gesperrt/leer · Stand 2026-12-21")
        inv = _gut()
        inv["konnektoren"][4]["stand_datum"] = "2026-12-10"
        inv["konnektoren"][0]["stand_datum"] = "2026-12-15"
        inv["konnektoren"][2]["wo"] = ["dropship/ordner"]     # ohne die Kette «Werbe-Wache täglich»: die Ankerprüfung meldet sie ab dem 25.12. als gerissen
        pruefe("Stand = der ÄLTESTE stand_datum (11 Tage: keine Warnung)", zeile_von(inv), "KONNEKTOREN: " + KERN_GUT.replace("Stand 2026-12-21", "Stand 2026-12-10"))
        pruefe("genau 14 Tage alt: noch keine Warnung (die Grenze gehört zu «frisch»); am Reset-Tag 24.12. noch kein Reset-Zusatz", zeile_von(inv, "2026-12-24"),
               "KONNEKTOREN: " + KERN_GUT.replace("Stand 2026-12-21", "Stand 2026-12-10"))
        pruefe("15 Tage alt: ⚠️ mit Stand, Alter, Namen der alten Einträge und dem Weg; am Tag nach dem Reset der Zusatz", zeile_von(inv, "2026-12-25"),
               WARN + " KONNEKTOREN: Stand 2026-12-10 ist 15 Tage alt (Grenze 14) bei Canva — neu messen: ListConnectors und Guthaben lesen, dann tools/konnektoren_inventar.py --abgleich · "
               + KERN_GUT.replace("Stand 2026-12-21", "Stand 2026-12-10") + " · Kontingent wieder da, neu messen: vidIQ (Reset 2026-12-24)")
        alle_alt = _gut()
        for e in alle_alt["konnektoren"]:
            e["stand_datum"] = "2026-12-01"
        pruefe("viele alte Einträge: die ersten fünf Namen und der Rest als Zahl", zeile_von(alle_alt, "2026-12-21").split(" — ")[0],
               WARN + " KONNEKTOREN: Stand 2026-12-01 ist 20 Tage alt (Grenze 14) bei Shopify, Metricool, HYPD, vidIQ, Canva (+3)")

        # ---- die Zeile: Routine auf gesperrtem Konnektor (Köder = der echte Fall vom 21.12.: Buchhaltung liest die Werbekonten über Opus Growth)
        inv = _gut()
        inv["konnektoren"][6]["wo"] = ["Routine: Buchhaltung: Monatslauf [%s]" % _id("K")]
        pruefe("KÖDER Routine baut auf gesperrten Konnektor → ⚠️ mit Konnektor, Routine und Ablaufdokument", zeile_von(inv),
               WARN + " KONNEKTOREN: 1 Routine baut auf gesperrte Konnektoren — Opus Growth (gesperrt/leer): «Buchhaltung: Monatslauf» — Prompt umstellen, dann Inventar nachziehen"
               " (Ablauf: dropship/BERICHT.md) · " + KERN_GUT)
        del inv["bericht"]
        pruefe("ohne «bericht» im Kopf: dieselbe Warnung ohne Ablauf-Hinweis", zeile_von(inv),
               WARN + " KONNEKTOREN: 1 Routine baut auf gesperrte Konnektoren — Opus Growth (gesperrt/leer): «Buchhaltung: Monatslauf» — Prompt umstellen, dann Inventar nachziehen · " + KERN_GUT)
        pruefe("Gegenprobe: gesperrt mit Datei-Anker und «ja» mit Routine warnen nicht (im guten Inventar enthalten)", z_gut.startswith("KONNEKTOREN: 8 verbunden"), True)
        inv = _gut()
        inv["konnektoren"][3]["wo"] = ["Routine: Selbstlernen Werbestil [%s]" % _id("B")]
        pruefe("Gegenprobe: «hand» mit Routine warnt nicht", zeile_von(inv), "KONNEKTOREN: " + KERN_GUT)
        inv = _gut()
        inv["konnektoren"][5]["wo"] = ["Routine: Selbstlernen Werbestil [%s]" % _id("B")]
        pruefe("Gegenprobe: «nein» mit Routine warnt nicht", zeile_von(inv), "KONNEKTOREN: " + KERN_GUT)
        inv = _gut()
        inv["abgeschaltet"] = [_e("GitHub-MCP (eingebaut)", "gesperrt", ["Routine: Auswahl-Lauf täglich prüfen [%s]" % _id("L"), "Routine: Krypto-Wochenroutine [%s]" % _id("M"), "dropship/BERICHT.md"], kurz="GitHub-MCP")]
        inv["konnektoren"][6]["wo"] = ["Routine: Buchhaltung: Monatslauf [%s]" % _id("K")]
        z = zeile_von(inv)
        pruefe("abgeschaltetes Werkzeug mit zwei Routinen: mitgezählt in der Warnung (3 Routinen), NICHT in «verbunden»", z,
               WARN + " KONNEKTOREN: 3 Routinen bauen auf gesperrte Konnektoren — Opus Growth (gesperrt/leer): «Buchhaltung: Monatslauf»; GitHub-MCP (abgeschaltet): «Auswahl-Lauf täglich prüfen»,"
               " «Krypto-Wochenroutine» — Prompt umstellen, dann Inventar nachziehen (Ablauf: dropship/BERICHT.md) · " + KERN_GUT)
        pruefe("Gegenprobe der Zahlen auch in der ⚠️-Zeile", _summen(z), True)
        inv["abgeschaltet"][0]["wo"] = ["dropship/BERICHT.md"]
        inv["konnektoren"][6]["wo"] = []
        pruefe("abgeschaltetes Werkzeug ohne Routine: keine Warnung", zeile_von(inv), "KONNEKTOREN: " + KERN_GUT)
        inv = _gut()
        inv["konnektoren"][6]["wo"] = ["Routine: Buchhaltung: Monatslauf [%s]" % _id("K")]
        inv["konnektoren"][4]["stand_datum"] = "2026-12-01"
        z = zeile_von(inv)
        pruefe("beide Warnungen zusammen: erst die Routine, dann das Alter", (z.startswith(WARN + " KONNEKTOREN: 1 Routine baut"), " · Stand 2026-12-01 ist 20 Tage alt (Grenze 14) bei Canva — " in z, z.count(WARN)), (True, True, 1))

        # ---- die Zeile: Kontingent wieder da (Prüfer 21.12.: der Reset kommt im Lauf des Tages — vidIQ 07:24, Firecrawl 16:51 UTC —, darum erst ab dem Tag
        #      danach; ein stand_datum AM Reset-Tag kann vor dem Reset gemessen sein und löscht den Zusatz nicht)
        zusatz = " · Kontingent wieder da, neu messen: vidIQ (Reset 2026-12-24)"
        pruefe("am Tag vor dem Reset: kein Zusatz", zeile_von(_gut(), "2026-12-23"), "KONNEKTOREN: " + KERN_GUT)
        pruefe("am Reset-Tag selbst: noch kein Zusatz (der Reset kommt erst im Lauf des Tages)", zeile_von(_gut(), "2026-12-24"), "KONNEKTOREN: " + KERN_GUT)
        inv = _gut()
        inv["konnektoren"][2]["wo"] = ["dropship/ordner"]     # ohne Kette (s. o.)
        pruefe("am Tag nach dem Reset: Zusatz mit Name und Datum", zeile_von(inv, "2026-12-25"), "KONNEKTOREN: " + KERN_GUT + zusatz)
        inv["konnektoren"][3]["stand_datum"] = "2026-12-24"
        pruefe("stand_datum = Reset-Tag (vor oder nach dem Reset gemessen?): der Zusatz bleibt", zeile_von(inv, "2026-12-26"), "KONNEKTOREN: " + KERN_GUT + zusatz)
        inv["konnektoren"][3]["stand_datum"] = "2026-12-25"
        pruefe("nachgemessen am Tag nach dem Reset (stand_datum 25.12.): Zusatz weg", zeile_von(inv, "2026-12-26"), "KONNEKTOREN: " + KERN_GUT)
        inv["konnektoren"][3].update(stand_datum="2026-12-24", reset_datum="2027-01-24")
        pruefe("nachgemessen am Reset-Tag und das NÄCHSTE reset_datum gesetzt: Zusatz weg", zeile_von(inv, "2026-12-26"), "KONNEKTOREN: " + KERN_GUT)

        # ---- die Zeile: Ankerprüfung jede Stunde (Prüfer 21.12.: KONNEKTOREN-WO stand im Tageslauf an Stelle 120 von 140 und lief am 900-s-Deckel nie)
        weg = " — Einzelheiten: tools/konnektoren_inventar.py --pruefen · "
        inv = _gut()
        inv["konnektoren"][0]["wo"].append("automation/gibt_es_nicht.py")
        pruefe("Anker zeigt auf eine fehlende Datei → ⚠️ in der Zeile, mit Befund und Weg zu den Einzelheiten", zeile_von(inv),
               WARN + " KONNEKTOREN: 1 Anker-Befund — Shopify: Datei fehlt: automation/gibt_es_nicht.py" + weg + KERN_GUT)
        pruefe("Kette «Werbe-Wache täglich» 4 Tage ohne neuen Termin → ⚠️ in der Zeile, ohne dass jemand --pruefen startet", zeile_von(_gut(), "2026-12-25"),
               WARN + " KONNEKTOREN: 1 Anker-Befund — HYPD: Routine «Werbe-Wache täglich» zuletzt am 2026-12-21 geführt (Einmal-Termin, mehr als 3 Tage her):"
               " Kette gerissen oder Termin erledigt, Eintrag nachziehen" + weg + KERN_GUT + zusatz)
        inv = _gut()
        inv["konnektoren"][0]["wo"] += ["automation/x1.py", "automation/x2.py", "automation/x3.py"]
        pruefe("drei Anker-Befunde: die ersten zwei, der Rest als Zahl", zeile_von(inv),
               WARN + " KONNEKTOREN: 3 Anker-Befunde — Shopify: Datei fehlt: automation/x1.py; Shopify: Datei fehlt: automation/x2.py … (+1)" + weg + KERN_GUT)
        inv = _gut()
        inv["konnektoren"][6]["wo"] = ["Routine: Buchhaltung: Monatslauf [%s]" % _id("K")]
        inv["konnektoren"][4]["stand_datum"] = "2026-12-01"
        inv["konnektoren"][0]["wo"].append("automation/gibt_es_nicht.py")
        z = zeile_von(inv)
        stellen = [z.find(t) for t in ("1 Routine baut", "1 Anker-Befund", "ist 20 Tage alt")]
        pruefe("alle drei Warnungen: Routine, Anker, Alter — in dieser Reihenfolge, ein einziges ⚠️, Zahlen stimmen",
               (min(stellen) >= 0 and stellen == sorted(stellen), z.count(WARN), z.startswith(WARN), _summen(z)), (True, 1, True, True))
        os.unlink(ps)
        pruefe("Sicherung fehlt, ein Anker nennt eine Routine → «unklar» mit Grund, nie eine Entwarnung", zeile_von(_gut()).startswith("KONNEKTOREN: unklar (Sicherung %s fehlt" % SICHERUNG), True)
        inv = _gut()
        for e in inv["konnektoren"]:
            e["wo"] = [w for w in e["wo"] if not w.startswith("Routine")]
        pruefe("Gegenprobe: Sicherung fehlt, aber kein Anker nennt eine Routine → normale Zeile", zeile_von(inv), "KONNEKTOREN: " + KERN_GUT)
        schreib(ps, _tsv())

        # ---- «unklar»: nie eine Entwarnung; die Meldung nennt den Grund (sonst fiele ein Folgefehler mit anderem Grund nicht auf)
        def unklar(name, inhalt, heute="2026-12-21", teil=None):
            if inhalt is None:
                if os.path.exists(pi):
                    os.unlink(pi)
            elif isinstance(inhalt, str):
                schreib(pi, inhalt)
            else:
                setze(inhalt)
            z = m.zeile(repo, heute)
            pruefe("unklar: " + name, (z.startswith("KONNEKTOREN: unklar ("), "\n" in z, "verbunden ·" in z, teil is None or teil in z), (True, False, False, True))

        def mit(aendere):
            inv = _gut()
            aendere(inv)
            return inv

        unklar("Inventar fehlt", None, teil=os.path.join(repo, INVENTAR))
        unklar("Inventar leer", "", teil="kein gültiges JSON")
        unklar("Inventar ist kein JSON", "{konnektoren: ", teil="kein gültiges JSON")
        unklar("oberste Ebene ist eine Liste", json.dumps(_gut()["konnektoren"]), teil="oberste Ebene")
        unklar("ohne «konnektoren»", {"nicht_verbunden": []}, teil="nicht-leere Liste «konnektoren»")
        unklar("«konnektoren» leer", {"konnektoren": []}, teil="nicht-leere Liste «konnektoren»")
        unklar("Tippfehler im Kopf («konektoren» neben «konnektoren»)", mit(lambda i: i.update(konektoren=[])), teil="konektoren")
        unklar("Eintrag ist kein Objekt", mit(lambda i: i["konnektoren"].append("Slack")), teil="ist kein Objekt")
        for feld in PFLICHT:
            unklar("Feld %s fehlt" % feld, mit(lambda i, f=feld: i["konnektoren"][4].pop(f)), teil="Feld %s fehlt" % feld)
        unklar("unbekanntes Feld (Tippfehler «in_automatic»)", mit(lambda i: i["konnektoren"][4].update(in_automatic="ja")), teil="in_automatic")
        unklar("unbekannte Stufe «teilweise»", mit(lambda i: i["konnektoren"][4].update(in_automatik="teilweise")), teil="«teilweise»")
        unklar("Stufe gross geschrieben «Ja»", mit(lambda i: i["konnektoren"][0].update(in_automatik="Ja")), teil="«Ja»")
        unklar("Name doppelt (andere Gross-/Kleinschreibung)", mit(lambda i: i["konnektoren"].append(_e("shopify"))), teil="doppelt")
        unklar("Name leer", mit(lambda i: i["konnektoren"][4].update(name=" ")), teil="Feld name muss Text sein")
        unklar("zweck ist kein Text", mit(lambda i: i["konnektoren"][4].update(zweck=5)), teil="Feld zweck muss Text sein")
        unklar("wo ist ein Text statt einer Liste", mit(lambda i: i["konnektoren"][0].update(wo="automation/a.sh")), teil="wo muss eine Liste")
        unklar("wo enthält einen leeren Anker", mit(lambda i: i["konnektoren"][0].update(wo=["automation/a.sh", " "])), teil="wo muss eine Liste")
        unklar("stand_datum in falscher Form", mit(lambda i: i["konnektoren"][4].update(stand_datum="21.12.2026")), teil="stand_datum «21.12.2026»")
        unklar("stand_datum unmöglich (30. Februar)", mit(lambda i: i["konnektoren"][4].update(stand_datum="2026-02-30")), teil="«2026-02-30»")
        unklar("stand_datum mit Anhang («2026-12-21x», Prüfer 21.12.)", mit(lambda i: i["konnektoren"][4].update(stand_datum="2026-12-21x")), teil="«2026-12-21x»")
        unklar("stand_datum in der Zukunft", mit(lambda i: i["konnektoren"][4].update(stand_datum="2026-12-22")), teil="liegt nach dem 2026-12-21 bei Canva")
        unklar("reset_datum in falscher Form", mit(lambda i: i["konnektoren"][3].update(reset_datum="24.12.")), teil="reset_datum «24.12.»")
        unklar("«@» in der Datei (Mailadresse)", mit(lambda i: i["konnektoren"][4].update(hinweis="Konto niemand" + chr(64) + "example.invalid")), teil="öffentlichen Repo")
        unklar("Name unter konnektoren UND nicht_verbunden", mit(lambda i: i["nicht_verbunden"].append("Canva")), teil="UND unter nicht_verbunden")
        unklar("nicht_verbunden ist keine Liste", mit(lambda i: i.update(nicht_verbunden="Ahrefs")), teil="«nicht_verbunden» muss eine Liste")
        unklar("abgeschaltet ist keine Liste", mit(lambda i: i.update(abgeschaltet={"name": "x"})), teil="«abgeschaltet» muss eine Liste sein")
        unklar("Eintrag unter «abgeschaltet» ist nicht gesperrt", mit(lambda i: i.update(abgeschaltet=[_e("GitHub-MCP", "ja")])), teil="dort muss in_automatik")
        unklar("Name unter «abgeschaltet» doppelt zu einem Konnektor", mit(lambda i: i.update(abgeschaltet=[_e("Shopify", "gesperrt")])), teil="doppelt")
        unklar("abgleich_datum in falscher Form", mit(lambda i: i.update(abgleich_datum="gestern")), teil="abgleich_datum «gestern»")
        unklar("gemessen_utc in falscher Form", mit(lambda i: i.update(gemessen_utc="21.12.2026 17:00")), teil="«gemessen_utc»")
        unklar("bericht ist kein Pfad", mit(lambda i: i.update(bericht=["a"])), teil="«bericht» muss ein Pfad sein")
        unklar("Tagesangabe nicht lesbar", _gut(), heute="morgen", teil="Tagesangabe «morgen»")
        inv = _gut()
        inv["_notiz"] = "Schlüssel mit Unterstrich sind frei"
        pruefe("Gegenprobe: Schlüssel mit «_» im Kopf sind erlaubt", zeile_von(inv), "KONNEKTOREN: " + KERN_GUT)

        # ---- --pruefen: Anker
        setze(_gut())
        h21 = dt.date(2026, 12, 21)

        def wo(aendere=None, heute=h21, tsv=True):
            inv = _gut()
            if aendere:
                aendere(inv)
            if tsv is True:
                schreib(ps, _tsv())
            elif tsv is None:
                if os.path.exists(ps):
                    os.unlink(ps)
            else:
                schreib(ps, tsv)
            try:
                return m.pruefe_wo(inv, repo, heute)
            except m.Unklar as e:
                return "unklar: %s" % e

        def anker(text):
            return lambda i: i["konnektoren"][4].update(wo=[text])

        pruefe("gutes Inventar: kein Befund, 4 Datei-Anker, 3 Routine-Anker", wo(), ([], 4, 3))
        pruefe("Datei fehlt", wo(lambda i: i["konnektoren"][0]["wo"].append("automation/gibt_es_nicht.py"))[0], ["Shopify: Datei fehlt: automation/gibt_es_nicht.py"])
        pruefe("absoluter Pfad ist kein Repo-Anker (auch wenn es ihn gibt)", wo(lambda i: i["konnektoren"][0]["wo"].append(os.path.join(repo, "automation", "a.sh")))[0],
               ["Shopify: der Anker muss ein Pfad im Repo sein: " + os.path.join(repo, "automation", "a.sh")])
        pruefe("Pfad mit «..» ist kein Repo-Anker (auch wenn es ihn gibt)", wo(lambda i: i["konnektoren"][0]["wo"].append("dropship/../automation/a.sh"))[0],
               ["Shopify: der Anker muss ein Pfad im Repo sein: dropship/../automation/a.sh"])
        pruefe("«ja» ohne Anker ist ein Befund", wo(lambda i: i["konnektoren"][0].update(wo=[]))[0], ["Shopify: «in der Automatik» ohne Anker (wo ist leer)"])
        pruefe("Gegenprobe: hand/nein/gesperrt ohne Anker sind keiner (im guten Inventar enthalten)", wo()[0], [])
        pruefe("bericht zeigt auf eine fehlende Datei", wo(lambda i: i.update(bericht="dropship/FEHLT.md"))[0], ["bericht: Datei fehlt: dropship/FEHLT.md"])
        pruefe("Routine mit ID in einer Datenzeile: geführt", wo(anker("Routine: Selbstlernen Werbestil [%s]" % _id("B")))[0], [])
        pruefe("Routine mit ID in einer Kommentarzeile der festen Form: geführt (im guten Inventar: Bestellwächter)", wo()[0], [])
        pruefe("Kommentarzeile mit Datumsvorsatz («# 15.12. 23:15 UTC: trig_… | … | …»): geführt", wo(anker("Routine: Musik-A/B auswerten [%s]" % _id("J")))[0], [])
        pruefe("Kommentarzeile in Tab-Form («# Termin<TAB>trig_…<TAB>Name»): geführt", wo(anker("Routine: Silvester-Reihe Startseite [%s]" % _id("P")))[0], [])
        pruefe("eingetragen und SPÄTER «GELÖSCHT»: nicht mehr geführt", wo(anker("Routine: AHV-Rechnung [%s]" % _id("N")))[0],
               ["Canva: Routine «AHV-Rechnung» [%s] ist in %s nicht geführt" % (_id("N"), SICHERUNG)])
        pruefe("die neue ID in derselben Löschzeile: geführt", wo(anker("Routine: UID-Brief prüfen [%s]" % _id("O")))[0], [])
        pruefe("ID nur im Fliesstext eines Nachtrags: nicht geführt", wo(anker("Routine: Gratis-Plan [%s]" % _id("Q")))[0],
               ["Canva: Routine «Gratis-Plan» [%s] ist in %s nicht geführt" % (_id("Q"), SICHERUNG)])
        pruefe("Routine, deren ID nur in einem Nachtrag steht («GELÖSCHT»): NICHT geführt", wo(lambda i: i["konnektoren"][0]["wo"].append("Routine: Kundenmail-Erinnerung [%s]" % _id("E")))[0],
               ["Shopify: Routine «Kundenmail-Erinnerung» [%s] ist in %s nicht geführt" % (_id("E"), SICHERUNG)])
        pruefe("Routine mit unbekannter ID: nicht geführt (der passende Name rettet sie nicht)", wo(lambda i: i["konnektoren"][0]["wo"].append("Routine: Selbstlernen Werbestil [%s]" % _id("Z")))[0],
               ["Shopify: Routine «Selbstlernen Werbestil» [%s] ist in %s nicht geführt" % (_id("Z"), SICHERUNG)])
        pruefe("Routine mit ID, aber falschem Namen (ID verwechselt)", wo(lambda i: i["konnektoren"][0]["wo"].append("Routine: Bestellwächter [%s]" % _id("B")))[0],
               ["Shopify: Routine [%s] heisst in der Sicherung «LuxeStyle: Selbstlernen Werbestil (wöchentlich)», nicht «Bestellwächter»" % _id("B")])
        pruefe("Name mit Auslassungszeichen in der Sicherung und anderer Schreibung: passt", wo(lambda i: i["konnektoren"][0]["wo"].append("Routine: autonome  Verbesserungsrunde (alle 4 h, misst [%s]" % _id("H")))[0], [])
        pruefe("Anker mit «...», Sicherung mit «…»: passt (Auslassungszeichen zählen nicht; Prüfer 21.12.)", wo(lambda i: i["konnektoren"][0]["wo"].append("Routine: Verbesserungsrunde (alle 4 h, misst... [%s]" % _id("H")))[0], [])
        pruefe("Löschvermerk ohne Umlaut («GELOESCHT»): nicht mehr geführt (Prüfer 21.12.)", wo(anker("Routine: Kundenmail-Nachfass alt [%s]" % _id("R")))[0],
               ["Canva: Routine «Kundenmail-Nachfass alt» [%s] ist in %s nicht geführt" % (_id("R"), SICHERUNG)])
        pruefe("Routine nach Namensteil (Kette): geführt, jüngster Termin heute", wo()[0], [])
        pruefe("Kette: jüngster Termin genau 3 Tage her → noch geführt", wo(heute=dt.date(2026, 12, 24))[0], [])
        pruefe("Kette: jüngster Termin 4 Tage her → gerissen (nennt den JÜNGSTEN Termin)", wo(heute=dt.date(2026, 12, 25))[0],
               ["HYPD: Routine «Werbe-Wache täglich» zuletzt am 2026-12-21 geführt (Einmal-Termin, mehr als 3 Tage her): Kette gerissen oder Termin erledigt, Eintrag nachziehen"])
        pruefe("Einmal-Erinnerung mit ID, seit 20 Tagen vorbei → erledigt", wo(anker("Routine: Klaviyo E1 Filter [%s]" % _id("F")))[0],
               ["Canva: Routine «Klaviyo E1 Filter» zuletzt am 2026-12-01 geführt (Einmal-Termin, mehr als 3 Tage her): Kette gerissen oder Termin erledigt, Eintrag nachziehen"])
        pruefe("Einmal-Erinnerung in Kommentarform mit Termin morgen: geführt", wo(anker("Routine: Ausgleichskasse Wiedervorlage [%s]" % _id("G")))[0], [])
        pruefe("Cron-Routine mit ID veraltet nie (ein halbes Jahr später)", wo(lambda i: i["konnektoren"][2].update(wo=["dropship/ordner"]), heute=dt.date(2027, 6, 1))[0], [])
        pruefe("Namensteil trifft Cron UND alten Einmal-Termin: gilt als laufend", wo(anker("Routine: Autonome Verbesserungsrunde"))[0], [])
        pruefe("Namensteil ohne Treffer (Unsinn-Filter): nicht geführt", wo(anker("Routine: Wochenplanung Social"))[0],
               ["Canva: Routine «Wochenplanung Social» ist in %s nicht geführt" % SICHERUNG])
        pruefe("Namensteil zu kurz (träfe fast jede Zeile)", wo(anker("Routine: Wache"))[0],
               ["Canva: Namensteil «Wache» ist zu kurz (mindestens 8 Zeichen oder die ID nennen)"])
        pruefe("Namensteil mit genau 8 Zeichen ist lang genug", wo(anker("Routine: Werbe-Wa"))[0], [])
        pruefe("ID mit falscher Länge", wo(anker("Routine: Selbstlernen Werbestil [trig_kurz]"))[0],
               ["Canva: «Routine: Selbstlernen Werbestil [trig_kurz]» trägt keine gültige ID (trig_ + 24 Zeichen)"])
        pruefe("«routine» klein geschrieben ist keine Routine-Angabe und kein Pfad", wo(anker("routine: Selbstlernen Werbestil"))[0],
               ["Canva: «routine: Selbstlernen Werbestil» ist weder Pfad noch gültige Routine-Angabe (Form: Routine: Name [trig_ + 24 Zeichen])"])
        pruefe("Anker eines abgeschalteten Werkzeugs werden mitgeprüft", wo(lambda i: i.update(abgeschaltet=[_e("GitHub-MCP", "gesperrt", ["Routine: Auswahl-Lauf täglich prüfen [%s]" % _id("S"), "dropship/FEHLT.md"])]))[0],
               ["GitHub-MCP: Routine «Auswahl-Lauf täglich prüfen» [%s] ist in %s nicht geführt" % (_id("S"), SICHERUNG), "GitHub-MCP: Datei fehlt: dropship/FEHLT.md"])
        pruefe("Sicherung fehlt und eine Routine ist genannt → unklar", str(wo(tsv=None)).startswith("unklar: Sicherung %s fehlt" % SICHERUNG), True)
        pruefe("Sicherung fehlt, aber kein Routine-Anker → kein Befund", wo(lambda i: [e.update(wo=[w for w in e["wo"] if not w.startswith("Routine")]) for e in i["konnektoren"]], tsv=None), ([], 4, 0))
        pruefe("Sicherung ohne eine einzige Routine → jede genannte fehlt", len(wo(tsv="# leer\n")[0]), 3)

        # ---- --pruefen als Prozess: Zeilen und Exit-Codes
        setze(_gut())
        schreib(ps, _tsv())
        pruefe("Prozess --pruefen ohne Befund: Exit 0, eine Zeile", lauf("--pruefen", "--heute", "2026-12-21"), (0, "KONNEKTOREN-WO: ok — 7 Anker geprüft (4 Dateien, 3 Routinen) in 8 Einträgen\n"))
        inv = _gut()
        inv["konnektoren"][0]["wo"] += ["automation/x1.py", "automation/x2.py", "automation/x3.py", "automation/x4.py"]
        setze(inv)
        rc, out = lauf("--pruefen", "--heute", "2026-12-21")
        pruefe("Prozess --pruefen mit 4 Befunden: Exit 1, genau EINE ⚠️-Zeile (die erste), dahinter jede Einzelheit eingerückt",
               (rc, out.splitlines()[0], len([z for z in out.splitlines() if z.startswith(WARN)]), out.splitlines()[1:]),
               (1, WARN + " KONNEKTOREN-WO: 4 Befunde — Shopify: Datei fehlt: automation/x1.py; Shopify: Datei fehlt: automation/x2.py; Shopify: Datei fehlt: automation/x3.py … (+1)", 1,
                ["  - Shopify: Datei fehlt: automation/x%d.py" % i for i in (1, 2, 3, 4)]))
        inv["konnektoren"][0]["wo"] = inv["konnektoren"][0]["wo"][:3]
        setze(inv)
        pruefe("Prozess --pruefen mit einem Befund: «1 Befund» (Einzahl)", lauf("--pruefen", "--heute", "2026-12-21")[1].splitlines()[0], WARN + " KONNEKTOREN-WO: 1 Befund — Shopify: Datei fehlt: automation/x1.py")
        schreib(pi, "{")
        pruefe("Prozess --pruefen bei kaputtem Inventar: Exit 2, «unklar»", (lambda r: (r[0], r[1].startswith("KONNEKTOREN-WO: unklar (Inventar"), r[1].count("\n")))(lauf("--pruefen")), (2, True, 1))
        for feld, wert in (("stand_datum", "21.12.2026"), ("reset_datum", "24.12.")):
            setze(mit(lambda i, f=feld, w=wert: i["konnektoren"][3].update({f: w})))
            pruefe("Prozess --pruefen bei %s in falscher Form: Exit 2 «unklar» (die Ankerprüfung braucht kein Datum, die Form gilt trotzdem)" % feld,
                   (lambda r: (r[0], r[1].startswith("KONNEKTOREN-WO: unklar (") and ("%s «%s»" % (feld, wert)) in r[1]))(lauf("--pruefen", "--heute", "2026-12-21")), (2, True))
        setze(_gut())
        os.unlink(ps)
        pruefe("Prozess --pruefen ohne Sicherung: Exit 2, «unklar»", (lambda r: (r[0], r[1].startswith("KONNEKTOREN-WO: unklar (Sicherung")))(lauf("--pruefen", "--heute", "2026-12-21")), (2, True))
        schreib(ps, _tsv())
        pruefe("Prozess --pruefen: der Tag aus der Umgebung gilt (Kette 4 Tage alt → Befund)", lauf("--pruefen", heute_env="2026-12-25")[0], 1)

        # ---- die Zeile als Prozess: Exit immer 0, Tag aus Parameter/Umgebung/UTC
        pruefe("Prozess --zeile: gutes Inventar, Exit 0", lauf("--zeile", "--heute", "2026-12-21"), (0, "KONNEKTOREN: " + KERN_GUT + "\n"))
        # Tag aus der Umgebung: 400 Tage nach dem echten heute — das Alter in der Zeile zeigt, welcher Tag galt, an JEDEM Kalendertag
        # (vorher mit festem 24.12.: vom 25.12. bis 04.01. sah ein Werkzeug, das die Umgebung überhört, gleich aus — die Mutante überlebte dort)
        fern = dt.datetime.now(dt.timezone.utc).date() + dt.timedelta(days=400)
        setze({"konnektoren": [_e("Shopify", "ja", ["automation/a.sh"])]})
        pruefe("Prozess --zeile: der Tag aus der Umgebung KONNEKTOREN_HEUTE gilt (das Alter in der Zeile beweist es)", lauf("--zeile", heute_env=fern.isoformat()),
               (0, WARN + " KONNEKTOREN: Stand 2026-12-21 ist %d Tage alt (Grenze 14) bei Shopify — neu messen: ListConnectors und Guthaben lesen, dann tools/konnektoren_inventar.py --abgleich"
                " · 1 verbunden · 1 in der Automatik · 0 nur von Hand · 0 ungenutzt · 0 gesperrt/leer · Stand 2026-12-21\n" % (fern - dt.date(2026, 12, 21)).days))
        setze(_gut())
        pruefe("Prozess --zeile: der Parameter gewinnt gegen die Umgebung", lauf("--heute", "2026-12-21", "--zeile", heute_env=fern.isoformat()), (0, "KONNEKTOREN: " + KERN_GUT + "\n"))
        inv = _gut()
        inv["konnektoren"][6]["wo"] = ["Routine: Buchhaltung: Monatslauf [%s]" % _id("K")]
        setze(inv)
        rc, out = lauf("--zeile", "--heute", "2026-12-21")
        pruefe("Prozess --zeile bei ⚠️: Exit 0 (sonst käme die Ersatzzeile des Keepalive dazu), eine Zeile", (rc, out.startswith(WARN + " KONNEKTOREN: 1 Routine baut"), out.count("\n")), (0, True, 1))
        os.unlink(pi)
        rc, out = lauf("--zeile")
        pruefe("Prozess --zeile bei «unklar»: Exit 0, eine Zeile", (rc, out.startswith("KONNEKTOREN: unklar (Inventar"), out.count("\n")), (0, True, 1))
        for _versuch in range(2):
            jetzt = dt.datetime.now(dt.timezone.utc)
            h = jetzt.date()
            # Reset-Tag = heute: der Zusatz kommt erst am Tag danach (Prüfer 21.12.) — eine Ortszeit 12 h voraus («morgen») brächte ihn, UTC nicht
            inv = {"konnektoren": [_e("Shopify", "ja", ["automation/a.sh"], stand=h.isoformat()), _e("vidIQ", "hand", stand=h.isoformat(), reset_datum=h.isoformat())]}
            setze(inv)
            ortszeit = "LXT12" if jetzt.hour < 12 else "LXT-12"      # POSIX-TZ: 12 h hinter bzw. vor UTC → die Ortszeit zeigt gestern bzw. morgen
            ergebnis = lauf("--zeile", tz=ortszeit)
            if dt.datetime.now(dt.timezone.utc).date() == h:
                break
        pruefe("ohne Tagesangabe: heute in UTC (Ortszeit um 12 h verschoben: gestern wäre «Zukunft», morgen brächte den Reset-Zusatz)", ergebnis,
               (0, "KONNEKTOREN: 2 verbunden · 1 in der Automatik · 1 nur von Hand · 0 ungenutzt · 0 gesperrt/leer · Stand %s\n" % h.isoformat()))
        setze(_gut())
        rc, out = lauf("--zeile", "--heute", "2026-12-21", repo_env=None)
        pruefe("Kopie ohne KONNEKTOREN_REPO: «unklar» mit dem Pfad neben der Kopie (nicht das echte Repo)", (rc, out.startswith("KONNEKTOREN: unklar ("), os.path.join(t, "anderer_pfad", INVENTAR) in out), (0, True, True))
        rc, out = lauf("--zeile", "--heute", "2026-12-21", repo_env="")
        pruefe("leeres KONNEKTOREN_REPO zählt wie nicht gesetzt", (rc, os.path.join(t, "anderer_pfad", INVENTAR) in out), (0, True))
        pruefe("unbekannter Aufruf: Exit 2, «unklar», nichts gestartet", (lambda r: (r[0], r[1].startswith("KONNEKTOREN: unklar (unbekannter Aufruf «--schreiben»")))(lauf("--schreiben")), (2, True))
        pruefe("ohne Modus: Exit 2", lauf()[0], 2)
        pruefe("--heute ohne Datum: Exit 2", lauf("--zeile", "--heute")[0], 2)

        # ---- --abgleich
        liste = os.path.join(t, "liste.json")

        def ab(live, schreiben=False, heute="2026-12-28", inv=None):
            setze(inv or _gut())
            vorher = open(pi, encoding="utf-8").read()
            schreib(liste, live if isinstance(live, str) else json.dumps(live, ensure_ascii=False))
            rc, out = lauf(*(["--abgleich", liste] + (["--schreiben"] if schreiben else []) + ["--heute", heute]))
            return rc, out, open(pi, encoding="utf-8").read() == vorher

        rc, out, gleich = ab(_liste(_gut()))
        pruefe("Abgleich ohne Unterschied, Trockenlauf: Exit 0, Datei unberührt, nennt die Nachzumessenden", (rc, gleich, out),
               (0, True, "KONNEKTOREN-ABGLEICH: ok — 8 von 8 Konnektoren weiter verbunden, kein neuer · Trockenlauf (--schreiben setzt stand_datum bei 2 ungenutzten)"
                " · von Hand nachmessen und stand_datum setzen: Shopify, Metricool, HYPD, vidIQ, Opus Growth, Higgsfield\n"))
        rc, out, gleich = ab(_liste(_gut()), schreiben=True)
        nach = json.loads(open(pi, encoding="utf-8").read())
        pruefe("Abgleich --schreiben: nur die UNGENUTZTEN bekommen den Tag, dazu abgleich_datum; alle anderen Felder gleich", (rc, gleich, {e["name"]: e["stand_datum"] for e in nach["konnektoren"]}, nach["abgleich_datum"],
               {k: v for k, v in nach.items() if k != "abgleich_datum"} == mit(lambda i: [e.update(stand_datum="2026-12-28") for e in i["konnektoren"] if e["in_automatik"] == "nein"])),
               (0, False, {"Shopify": "2026-12-21", "Metricool Social Media Management": "2026-12-21", "HYPD AI": "2026-12-21", "vidIQ": "2026-12-21", "Canva": "2026-12-28", "Picsart Media Studio": "2026-12-28",
                           "Opus Growth": "2026-12-21", "Higgsfield": "2026-12-21"}, "2026-12-28", True))
        pruefe("Abgleich --schreiben: die Ausgabe nennt Tag und Zahl", out.split(" · von Hand")[0], "KONNEKTOREN-ABGLEICH: ok — 8 von 8 Konnektoren weiter verbunden, kein neuer · stand_datum 2026-12-28 gesetzt bei 2 ungenutzten")
        text1 = open(pi, encoding="utf-8").read()
        pruefe("geschriebene Datei: feste Form, kein «@» (die Liste trug Mailadressen), keine Nachbardatei übrig, die Zeile liest sie (Zahlen stimmen, kein «unklar»)",
               (text1 == json.dumps(nach, ensure_ascii=False, indent=2) + "\n", "@" in text1, os.path.exists(pi + ".neu"), _summen(m.zeile(repo, "2026-12-28"))), (True, False, False, True))
        schreib(liste, json.dumps(_liste(_gut())))
        lauf("--abgleich", liste, "--schreiben", "--heute", "2026-12-28")
        pruefe("zweiter Lauf am selben Tag: Datei Byte für Byte gleich", open(pi, encoding="utf-8").read(), text1)
        lauf("--abgleich", liste, "--schreiben", "--heute", "2026-12-25")
        pruefe("ein Lauf mit früherem Tag dreht kein stand_datum zurück", {e["name"]: e["stand_datum"] for e in json.loads(open(pi, encoding="utf-8").read())["konnektoren"] if e["in_automatik"] == "nein"},
               {"Canva": "2026-12-28", "Picsart Media Studio": "2026-12-28"})
        rc, out, gleich = ab(_liste(_gut()) + [{"name": "Slack", "connected": True}], schreiben=True)
        pruefe("neu verbundener Konnektor fehlt im Inventar: Exit 1, nichts geschrieben", (rc, gleich, out.splitlines()[0]),
               (1, True, WARN + " KONNEKTOREN-ABGLEICH: 1 Befund, nichts geschrieben — Slack ist verbunden, steht aber nicht im Inventar: Eintrag anlegen (Zweck, Stand, Kostengrenze)"))
        rc, out, gleich = ab(_liste(_gut(), Ahrefs=True), schreiben=True)
        pruefe("bisher nicht verbundener ist jetzt verbunden: Befund mit Herkunft", (rc, gleich, "Ahrefs ist verbunden, steht aber nicht im Inventar (bisher unter nicht_verbunden)" in out), (1, True, True))
        rc, out, gleich = ab(_liste(_gut(), Shopify=False), schreiben=True)
        pruefe("Konnektor aus dem Inventar ist getrennt: Exit 1, nichts geschrieben", (rc, gleich, out.splitlines()[0]),
               (1, True, WARN + " KONNEKTOREN-ABGLEICH: 1 Befund, nichts geschrieben — Shopify ist nicht mehr verbunden (im Inventar: ja)"))
        rc, out, gleich = ab(_liste(_gut(), Canva="weg"), schreiben=True)
        pruefe("Konnektor aus dem Inventar fehlt in der Liste: Exit 1, nichts geschrieben", (rc, gleich, "Canva steht im Inventar (nein), fehlt aber in der Liste: getrennt oder umbenannt?" in out), (1, True, True))
        rc, out, gleich = ab(_liste(_gut(), Canva=None), schreiben=True)
        pruefe("connected = null (Status nicht prüfbar): Exit 2 «unklar», nichts geschrieben, nie «getrennt»", (rc, gleich, out.startswith("KONNEKTOREN-ABGLEICH: unklar (Verbindungsstatus nicht prüfbar"), "Canva" in out, "nicht mehr verbunden" in out),
               (2, True, True, True, False))
        ohne = _liste(_gut())
        del ohne[4]["connected"]
        rc, out, gleich = ab(ohne, schreiben=True)
        pruefe("Eintrag eines Inventar-Konnektors ohne Feld connected: Exit 2 «unklar», nichts geschrieben", (rc, gleich), (2, True))
        rc, out, gleich = ab(_liste(_gut()) + [{"name": "Linear", "connected": False}], schreiben=True)
        pruefe("neuer, nicht verbundener Konnektor: nur ein Hinweis, Exit 0, es wird geschrieben", (rc, gleich, "  Hinweis: Linear ist installiert, aber nicht verbunden und fehlt unter nicht_verbunden" in out), (0, False, True))
        rc, out, gleich = ab([x for x in _liste(_gut()) if x["name"] != "Ahrefs"])
        pruefe("Name unter nicht_verbunden fehlt in der Liste: Hinweis, Exit 0", (rc, "  Hinweis: Ahrefs steht unter nicht_verbunden, fehlt aber in der Liste (deinstalliert?)" in out), (0, True))
        pruefe("«Personal Finance» ohne Feld connected, unter nicht_verbunden geführt: kein Befund (im guten Fall enthalten)", ab(_liste(_gut()))[0], 0)
        rc, out, gleich = ab([{"type": "text", "text": json.dumps(_liste(_gut()))}], schreiben=True)
        pruefe("Liste im Umschlag des Harness ([{type, text}]): gelesen wie die blanke Liste", (rc, gleich), (0, False))
        for name, inhalt in (("leere Liste", "[]"), ("kein JSON", "[{"), ("Objekt statt Liste", "{\"name\": \"Shopify\"}"), ("Eintrag ohne name", "[{\"connected\": true}]"),
                             ("Name doppelt", json.dumps(_liste(_gut()) + [{"name": "Canva", "connected": True}])), ("Umschlag mit kaputtem Text", "[{\"type\": \"text\", \"text\": \"[{\"}]")):
            rc, out, gleich = ab(inhalt, schreiben=True)
            pruefe("Liste unbrauchbar (%s): Exit 2 «unklar», nichts geschrieben" % name, (rc, gleich, out.startswith("KONNEKTOREN-ABGLEICH: unklar (")), (2, True, True))
        setze(_gut())
        pruefe("Liste fehlt: Exit 2", lauf("--abgleich", os.path.join(t, "gibt_es_nicht.json"), "--heute", "2026-12-28")[0], 2)
        schreib(pi, "{")
        schreib(liste, json.dumps(_liste(_gut())))
        pruefe("kaputtes Inventar beim Abgleich: Exit 2, Datei unberührt", (lauf("--abgleich", liste, "--schreiben", "--heute", "2026-12-28")[0], open(pi, encoding="utf-8").read()), (2, "{"))
        pruefe("schreibe() lehnt Inhalt mit «@» ab (Schutz vor einer Mailadresse im öffentlichen Repo)",
               _wirft(m, lambda: m.schreibe(repo, mit(lambda i: i["konnektoren"][4].update(hinweis="x" + chr(64) + "y")))), True)
        pruefe("… und die Datei ist danach unverändert", open(pi, encoding="utf-8").read(), "{")

    # ---- die ECHTEN Dateien: nur Form, Gegenproben und Verdrahtung (nur wenn das Inventar neben diesem Skript liegt; eine Kopie im Wegwerf-Baum hat keines)
    if echt_vorher is not None:
        try:
            inv = lade(BAUM)
            text = open(echt, encoding="utf-8").read()
            pruefe("echtes Inventar lädt, feste Form (json indent 2, Zeilenende)", text == json.dumps(inv, ensure_ascii=False, indent=2) + "\n", True)
            z = zeile_aus(inv, max(tag(e["stand_datum"]) for e in inv["konnektoren"]))
            pruefe("echtes Inventar: die Zeile ist nicht «unklar» (am Tag des jüngsten Stands gerechnet)", "unklar" in z, False)
            pruefe("echtes Inventar: Gegenprobe der Zahlen (verbunden = Summe der Stufen, ungenutzt = Zahl der Namen)", _summen(z), True)
        except Unklar as e:
            pruefe("echtes Inventar lädt", "unklar: %s" % e, "geladen")
        if os.path.exists(os.path.join(BAUM, SICHERUNG)):
            try:
                echte = lade_routinen(BAUM)
                pruefe("echte Sicherung: der Unsinn-Filter trifft keine Routine, ein echter Name mindestens eine",
                       (len([r for r in echte if norm("zzq unsinn qzz") in norm(r["name"])]) == 0, len([r for r in echte if norm("Autonome Verbesserungsrunde") in norm(r["name"])]) >= 1), (True, True))
            except Unklar as e:
                pruefe("echte Sicherung lädt", "unklar: %s" % e, "geladen")
        keep = os.path.join(BAUM, "automation", "engine_keepalive.sh")
        if os.path.exists(keep):
            aufrufe = [z for z in open(keep, encoding="utf-8").read().splitlines() if "konnektoren_inventar.py" in z and not z.lstrip().startswith("#")]
            pruefe("Verdrahtung: der Keepalive ruft die Zeile genau einmal auf, mit Zeitgrenze und Ersatzzeile, ohne «[ -f … ] &&» davor "
                   "(sonst fiele die Zeile bei fehlendem Werkzeug still weg; Prüfer 21.12.)",
                   (len(aufrufe), [("timeout " in z, '--zeile' in z, '|| echo "KONNEKTOREN: unklar' in z, not z.lstrip().startswith("[")) for z in aufrufe]),
                   (1, [(True, True, True, True)]))
        tag_pr = os.path.join(BAUM, "tools", "taegliche_pruefungen.py")
        if os.path.exists(tag_pr):
            q = open(tag_pr, encoding="utf-8").read()
            pruefe("Verdrahtung: die Tagesprüfungen führen Wache, Selbsttest und Mutationsprobe je genau einmal",
                   [q.count('["python3", "tools/konnektoren_inventar.py", "%s"]' % modus) for modus in ("--pruefen", "--selbsttest", "--mutation")], [1, 1, 1])
        pruefe("das echte Inventar ist nach allen Läufen unverändert (nur gelesen)", hashlib.sha256(open(echt, "rb").read()).hexdigest(), echt_vorher)

    if fehler:
        print("FEHLER (%d von %d Fällen):\n  %s" % (len(fehler), faelle[0], "\n  ".join(fehler)))
        return 1
    print("ALLES OK (%d Fälle%s)" % (faelle[0], "" if echt_vorher is not None else "; echtes Inventar liegt nicht neben dem Skript, Form und Verdrahtung nicht geprüft"))
    return 0


def _wirft(m, tue):
    try:
        tue()
    except m.Unklar:
        return True
    return False


MARKE = "\n# ==== AB HIER NUR SELBSTTEST UND MUTATIONSPROBE"
MUTATIONEN = [   # (Name, Muster, Ersatz) — das Muster muss genau 1× im Programmcode über der Marke stehen
    # Laden und Form
    ("At-Zeichen im Inventar erlaubt", 'if "@" in roh:', 'if False and "@" in roh:'),
    ("oberste Ebene ungeprüft", 'if not isinstance(d, dict):\n        raise Unklar("Inventar %s: die oberste Ebene', 'if False:\n        raise Unklar("Inventar %s: die oberste Ebene'),
    ("Tippfehler im Kopf erlaubt", 'fremd = [k for k in d if k not in KOPF and not k.startswith("_")]', 'fremd = []'),
    ("leere Liste «konnektoren» erlaubt", 'if not isinstance(d.get("konnektoren"), list) or not d["konnektoren"]:', 'if not isinstance(d.get("konnektoren"), list):'),
    ("Eintrag muss kein Objekt sein", 'if not isinstance(e, dict):\n        raise Unklar("%s ist kein Objekt" % ort)', 'if False:\n        raise Unklar("%s ist kein Objekt" % ort)'),
    ("Pflichtfeld darf fehlen", 'fehlt = [f for f in PFLICHT if f not in e]', 'fehlt = []'),
    ("fremdes Feld erlaubt", 'fremd = [f for f in e if f not in PFLICHT + FREI]', 'fremd = []'),
    ("Textfelder ungeprüft", 'if not isinstance(e[f], str) or (f in ("name", "zweck", "kurz") and not e[f].strip()):', 'if False:'),
    ("Name doppelt erlaubt", 'if e["name"].strip().lower() in namen:', 'if False:'),
    ("Stufe ungeprüft", 'if e["in_automatik"] not in STUFEN:', 'if False:'),
    ("abgeschaltet darf «ja» sein", 'if nur_gesperrt and e["in_automatik"] != "gesperrt":', 'if False:'),
    ("leerer Anker erlaubt", 'if not isinstance(e["wo"], list) or any(not isinstance(w, str) or not w.strip() for w in e["wo"]):', 'if not isinstance(e["wo"], list):'),
    ("stand_datum-Form beim Laden ungeprüft", 'tag(e["stand_datum"], "%s: stand_datum" % ort)', 'pass'),
    ("reset_datum-Form beim Laden ungeprüft", 'tag(e["reset_datum"], "%s: reset_datum" % ort)', 'pass'),
    ("«abgeschaltet» muss keine Liste sein", 'if not isinstance(d.get("abgeschaltet", []), list):', 'if False:'),
    ("«nicht_verbunden» ungeprüft", 'if not isinstance(nv, list) or any(not isinstance(x, str) or not x.strip() for x in nv):', 'if False:'),
    ("Name verbunden UND nicht verbunden erlaubt", 'doppelt = [x for x in nv if x.strip().lower() in namen]', 'doppelt = []'),
    ("abgleich_datum ungeprüft", 'tag(d["abgleich_datum"], "abgleich_datum")', 'pass'),
    ("gemessen_utc ungeprüft", 'if "gemessen_utc" in d and not (isinstance(d["gemessen_utc"], str) and ZEIT_RE.match(d["gemessen_utc"])):', 'if False:'),
    ("bericht ungeprüft", 'if "bericht" in d and (not isinstance(d["bericht"], str) or not d["bericht"].strip()):', 'if False:'),
    ("Tagesangabe ungeprüft", 'return tag(text, "Tagesangabe")', 'return dt.date(2026, 12, 21)'),
    ("Datum mit Anhang gilt (Prüfer 21.12.)", r're.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", text)', r're.match(r"(\d{4})-(\d{2})-(\d{2})", text)'),
    # Die Zeile
    ("gesperrte Konnektoren übersehen", 'quellen = [(e, "gesperrt/leer") for e in inv["konnektoren"] if e["in_automatik"] == "gesperrt"]', 'quellen = []'),
    ("abgeschaltete Werkzeuge übersehen", 'quellen += [(e, "abgeschaltet") for e in inv.get("abgeschaltet", [])]', 'pass'),
    ("Datei-Anker zählt als Routine", 'r = [routine_ref(w)[0] for w in e["wo"] if routine_ref(w)]', 'r = list(e["wo"])'),
    ("stand_datum in der Zukunft erlaubt", 'zukunft = [a for t, a in staende if t > heute]', 'zukunft = []'),
    ("Stand = jüngster statt ältester", 'stand = min(t for t, _ in staende)', 'stand = max(t for t, _ in staende)'),
    ("Altersgrenze schon am 14. Tag", 'if (heute - stand).days > ALT_TAGE:', 'if (heute - stand).days >= ALT_TAGE:'),
    ("Altersgrenze einen Tag zu spät", 'if (heute - stand).days > ALT_TAGE:', 'if (heute - stand).days > ALT_TAGE + 1:'),
    ("Grenze 15 statt 14 Tage", 'ALT_TAGE = 14 ', 'ALT_TAGE = 15 '),
    # Kontingent wieder da (Prüfer 21.12.: erst am Tag nach dem Reset-Tag; stand_datum am Reset-Tag ist keine Nachmessung)
    ("Reset-Zusatz schon am Reset-Tag", 'tag(e["reset_datum"]) < heute]', 'tag(e["reset_datum"]) <= heute]'),
    ("Reset-Zusatz erst zwei Tage danach", 'tag(e["reset_datum"]) < heute]', 'tag(e["reset_datum"]) < heute - dt.timedelta(days=1)]'),
    ("stand_datum am Reset-Tag löscht den Zusatz", 'tag(e["stand_datum"]) <= tag(e["reset_datum"])', 'tag(e["stand_datum"]) < tag(e["reset_datum"])'),
    ("Reset-Zusatz trotz Nachmessung", 'and tag(e["stand_datum"]) <= tag(e["reset_datum"]) < heute]', 'and tag(e["reset_datum"]) < heute]'),
    # Ankerprüfung in der Zeile (Prüfer 21.12.: KONNEKTOREN-WO lief im Tageslauf nie)
    ("Ankerprüfung fehlt in der Zeile", 'return zeile_aus(inv, heute, pruefe_wo(inv, repo, heute)[0])', 'return zeile_aus(inv, heute)'),
    ("Anker-Befunde ohne Warnung", '    if anker:\n        n = len(anker)', '    if False:\n        n = len(anker)'),
    ("Anker-Befunde: nur der erste genannt", '"; ".join(anker[:2])', '"; ".join(anker[:1])'),
    ("Anker-Befunde: Rest-Zahl fehlt", 'rest = " … (+%d)" % (n - 2) if n > 2 else ""', 'rest = ""'),
    ("Warnzeichen ohne Variationsselektor", r'WARN = "\u26a0\ufe0f"', r'WARN = "\u26a0"'),
    ("Tag in Ortszeit statt UTC", 'return dt.datetime.now(dt.timezone.utc).date()', 'return dt.date.today()'),
    ("Tag aus der Umgebung ignoriert", 'text = os.environ.get("KONNEKTOREN_HEUTE") or None', 'text = None'),
    ("Repo-Umlenkung ignoriert", 'REPO = os.environ.get("KONNEKTOREN_REPO") or BAUM', 'REPO = BAUM'),
    ("--zeile mit Exit 1", '        print(zeile(heute_text=heute_text))\n        return 0', '        print(zeile(heute_text=heute_text))\n        return 1'),
    ("--heute wird ignoriert", '        heute_text = a[i + 1]\n', '        heute_text = None\n'),
    # Sicherung lesen
    ("Kommentarform «trig_… | … | …» nicht erkannt", 'm = KOMMENTAR_RE.search(z)', 'm = None'),
    ("Tab-Kommentar nicht erkannt", 'm = KOMMENTAR_TAB_RE.match(z)', 'm = None'),
    ("Fliesstext zählt als Eintrag", r'KOMMENTAR_RE = re.compile(r"(trig_[0-9A-Za-z]{24})\s*\|\s*([^|]+?)\s*\|\s*(.+?)\s*$")', r'KOMMENTAR_RE = re.compile(r"(trig_[0-9A-Za-z]{24})()(.*)$")'),
    ("GELÖSCHT übersehen", 'aus = [r for r in aus if r["id"] not in weg]', 'pass'),
    ("Löschvermerk ohne Umlaut übersehen (Prüfer 21.12.)", 'GEL(?:Ö|OE)SCHT', 'GELÖSCHT'),
    ("Datenzeilen nicht gelesen", 'if len(sp) == 5 and ID_RE.match(sp[0]):', 'if False:'),
    ("Einmal-Termine wie Cron behandelt", 'r["einmal"] = bool(ZEIT_RE.match(r["termin"]))', 'r["einmal"] = False'),
    # Anker prüfen
    ("Berichtsdatei nicht geprüft", 'if inv.get("bericht") and not os.path.exists(os.path.join(repo, inv["bericht"])):', 'if False:'),
    ("«ja» ohne Anker erlaubt", 'if e["in_automatik"] == "ja" and not e["wo"]:', 'if False:'),
    ("verschriebene Routine-Angabe gilt als Pfad", 'if w.lower().startswith("routine") or "[trig_" in w:', 'if False:'),
    ("absoluter Pfad und «..» erlaubt", r'elif os.path.isabs(w) or ".." in w.replace("\\", "/").split("/"):', 'elif False:'),
    ("fehlende Datei erlaubt", 'elif not os.path.exists(os.path.join(repo, w)):', 'elif False:'),
    ("kaputte ID wie ein Name behandelt", 'if "[trig_" in name:', 'if False:'),
    ("ID-Treffer über den Namen", 'treffer = [r for r in routinen if r["id"] == rid]', 'treffer = [r for r in routinen if norm(name) in norm(r["name"])]'),
    ("fehlende ID erlaubt", '                if not treffer:\n                    befunde.append("%s: Routine «%s» [%s]', '                if False:\n                    befunde.append("%s: Routine «%s» [%s]'),
    ("Name zur ID ungeprüft", 'elif norm(name) not in norm(treffer[0]["name"]):', 'elif False:'),
    ("Auslassungszeichen zählen beim Namensvergleich (Prüfer 21.12.)", 's.replace("…", "").replace("...", "")', 's'),
    ("Namensteil-Länge ungeprüft", 'elif len(norm(name)) < NAMENSTEIL_MIN:', 'elif False:'),
    ("Namensteil 4 statt 8 Zeichen", 'NAMENSTEIL_MIN = 8 ', 'NAMENSTEIL_MIN = 4 '),
    ("Namensteil 9 statt 8 Zeichen", 'NAMENSTEIL_MIN = 8 ', 'NAMENSTEIL_MIN = 9 '),
    ("Namensteil ohne Treffer erlaubt", '                if not treffer:\n                    befunde.append("%s: Routine «%s» ist in %s nicht geführt" % (a, name, SICHERUNG))',
     '                if False:\n                    befunde.append("%s: Routine «%s» ist in %s nicht geführt" % (a, name, SICHERUNG))'),
    ("Einmal-Frist ungeprüft", 'if treffer and all(r["einmal"] for r in treffer):', 'if False:'),
    ("Frist schon am 3. Tag", '.days > ROUTINE_FRIST_TAGE:', '.days >= ROUTINE_FRIST_TAGE:'),
    ("ältester statt jüngster Termin", 'letzte = max(r["termin"] for r in treffer)[:10]', 'letzte = min(r["termin"] for r in treffer)[:10]'),
    ("Frist 4 statt 3 Tage", 'ROUTINE_FRIST_TAGE = 3 ', 'ROUTINE_FRIST_TAGE = 4 '),
    ("--pruefen: Befund mit Exit 0", '            print("  - " + b)\n        return 1', '            print("  - " + b)\n        return 0'),
    ("--pruefen: unklar mit Exit 0", '        print("%s: unklar (%s)" % (NAME_WO, e))\n        return 2', '        print("%s: unklar (%s)" % (NAME_WO, e))\n        return 0'),
    # Abgleich mit ListConnectors
    ("Umschlag des Harness nicht entpackt", 'd = json.loads(d[0]["text"])', 'd = d'),
    ("leere Liste belegt etwas", 'if not isinstance(d, list) or not d:', 'if not isinstance(d, list):'),
    ("Name doppelt in der Liste erlaubt", 'if name in aus:', 'if False:'),
    ("fehlendes connected gilt als getrennt", 'aus[name] = v if v is True or v is False or v is None else "fehlt"', 'aus[name] = bool(v) if v != "fehlt" else False'),
    ("connected null gilt als getrennt", 'if v is None or v == "fehlt":', 'if False:'),
    ("neu verbundener Konnektor ohne Befund", '        if v is True:\n            befunde.append(', '        if False:\n            befunde.append('),
    ("unklarer Status schreibt trotzdem", 'if unklar:\n            raise Unklar(', 'if False:\n            raise Unklar('),
    ("Befund schreibt trotzdem", '        if befunde:\n            n = len(befunde)\n            print("%s %s: %d Befund%s, nichts geschrieben',
     '        if False:\n            n = len(befunde)\n            print("%s %s: %d Befund%s, nichts geschrieben'),
    ("alle bekommen das Datum", 'ungenutzt = [e for e in inv["konnektoren"] if e["in_automatik"] == "nein"]', 'ungenutzt = list(inv["konnektoren"])'),
    ("Datum wird zurückgedreht", '                if tag(e["stand_datum"]) < heute:\n                    e["stand_datum"] = heute.isoformat()', '                if True:\n                    e["stand_datum"] = heute.isoformat()'),
    ("Trockenlauf schreibt", 'return cli_abgleich(a[1], len(a) == 3, heute_text)', 'return cli_abgleich(a[1], True, heute_text)'),
    ("schreibe() ohne At-Schutz", 'if "@" in text:', 'if False:'),
    ("Nachbardatei bleibt liegen", 'os.replace(pfad + ".neu", pfad)', 'shutil.copyfile(pfad + ".neu", pfad)'),
]


def mutation():
    """Mutationsprobe: je Eintrag eine Kopie an einem anderen Pfad mit EINER ausgebauten Schutzbedingung; ihr Selbsttest muss fallen.
    Die unveränderte Kopie muss bestehen, sonst zählt kein «erkannt». Schreibt nur in einen Wegwerf-Ordner."""
    if os.environ.get("KONNEKTOREN_MUTATION"):
        print("MUTATIONSPROBE ABGELEHNT: verschachtelter Aufruf — nichts gestartet")
        return 2
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    if quelle.count(MARKE) != 1:
        print("MUTATIONSPROBE ROT: die Marke zwischen Programm und Selbsttest steht nicht genau 1× in der Datei")
        return 1
    programm, rest = quelle.split(MARKE)
    echt = os.path.join(BAUM, INVENTAR)
    echt_vorher = hashlib.sha256(open(echt, "rb").read()).hexdigest() if os.path.exists(echt) else None
    env = dict(os.environ, KONNEKTOREN_MUTATION="1")
    for k in ("KONNEKTOREN_REPO", "KONNEKTOREN_HEUTE"):
        env.pop(k, None)

    def selbsttest_von(pfad):
        try:
            return subprocess.run([sys.executable, pfad, "--selbsttest"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, timeout=300).returncode
        except subprocess.TimeoutExpired:
            return 124

    def ablage(td, name, text):
        skript = os.path.join(td, name, "tools", "konnektoren_inventar.py")
        os.makedirs(os.path.dirname(skript))
        with open(skript, "w", encoding="utf-8") as f:
            f.write(text)
        return skript

    erkannt, ueber, jobs = 0, [], []
    with tempfile.TemporaryDirectory(prefix="konnektoren_mut_") as td:
        if selbsttest_von(ablage(td, "kontrolle", quelle)) != 0:
            print("KONTROLLE ROT: die unveränderte Kopie an einem anderen Pfad besteht den Selbsttest nicht — Probe wertlos")
            return 1
        for i, (name, alt, neu) in enumerate(MUTATIONEN, 1):
            if programm.count(alt) != 1:
                ueber.append("%s: Muster steht %d× im Programmcode (muss genau 1× stehen)" % (name, programm.count(alt)))
                continue
            mutant = programm.replace(alt, neu) + MARKE + rest
            try:
                compile(mutant, "<mutant>", "exec")
            except SyntaxError as e:
                ueber.append("%s: Mutant ist kein gültiger Python-Code (%s)" % (name, e.msg))
                continue
            jobs.append((name, ablage(td, "m%03d" % i, mutant)))
        with cf.ThreadPoolExecutor(max_workers=4) as pool:
            for (name, _pfad), rc in zip(jobs, pool.map(lambda j: selbsttest_von(j[1]), jobs)):
                if rc != 0:
                    erkannt += 1
                else:
                    ueber.append("%s (Selbsttest blieb grün)" % name)
    if echt_vorher is not None and hashlib.sha256(open(echt, "rb").read()).hexdigest() != echt_vorher:
        ueber.append("das echte Inventar wurde während der Probe verändert")
    print("MUTATIONSPROBE: %d von %d erkannt · unveränderte Kopie an anderem Pfad grün" % (erkannt, len(MUTATIONEN)))
    if ueber:
        print("ÜBERLEBT ODER DEFEKT:\n  " + "\n  ".join(ueber))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
