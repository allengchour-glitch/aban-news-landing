#!/usr/bin/env python3
"""Erinnerungs-Sicherung gegen list_triggers abgleichen (Punkt reminder_session_bindung, 06.12.2026).

Problem: 33 Einmal-Erinnerungen und 3 Routinen hängen per persistent_session_id an der Hauptsitzung. Wird sie beendet oder archiviert, schaltet die
Plattform sie ab (ended_reason auto_disabled_session_gone, Beleg: «Slot-Kontrolle» 10.11.2026) — und 33 Termine feuern still nicht.
Die Sicherung dropship/ERINNERUNGEN-SICHERUNG.tsv führt ID, Termin, Name (KEINE Prompt-Texte: öffentliches Repo). Die Prompt-Volltexte stehen in
privaten #memory-Notizen: externalRef luxestyle-erinnerungen-sicherung (Index + Wiederherstellung) und luxestyle-erinnerungen-sicherung-t1 bis -t8.

Aufruf:
  python3 tools/erinnerungen_vergleich.py --erwartet
      Soll-Zustand und die billige Probe: je ein get_trigger auf den Eintrag mit dem spätesten Termin und auf die erste Routine. Wird die Sitzung
      ungültig, kippen ALLE an sie gebundenen Einträge gemeinsam — für jede Runde genügt die Probe (4 Seiten list_triggers kosten rund 100k Token).
  python3 tools/erinnerungen_vergleich.py --pruefen DATEI|-  [--jetzt 2026-12-07T05:00:00Z]
      Voll-Abgleich (Sitzungsbeginn, nach einem Befund der Probe, mindestens wöchentlich). DATEI = je Eintrag von list_triggers (alle Seiten bis
      has_more=false) eine Zeile, Tab-getrennt:
        id <TAB> enabled (true|false) <TAB> run_once_at ODER cron_expression <TAB> ended_reason <TAB> persistent_session_id <TAB> name
      Zeilen mit # und leere Zeilen zählen nicht. Nicht gebundene Einträge (persistent_session_id leer) gehören mit hinein, stören aber nicht.
      Gefeuerte Einmal-Erinnerungen verschwinden aus list_triggers (include_completed false): ein fehlender Eintrag NACH seinem Termin gilt als gefeuert;
      ist er sichtbar (get_trigger), steht dort enabled=false und ended_reason=run_once_fired — auch das gilt als gefeuert, jede andere Abschaltung als Befund.
Exit: 0 alles da · 1 Befund (der Text sagt, was zu tun ist) · 2 Eingabefehler (leerer Auszug, kaputte Zeile, Sicherung unlesbar) — nie «alles gut» bei Unklarem."""
import argparse
import datetime as dt
import os
import re
import sys

UTC = dt.timezone.utc
HIER = os.path.dirname(os.path.abspath(__file__))
SICHERUNG = os.path.join(os.path.dirname(HIER), "dropship", "ERINNERUNGEN-SICHERUNG.tsv")
ID_RE = re.compile(r"^trig_[0-9A-Za-z]{24}$")
SITZUNG_RE = re.compile(r"^session_[0-9A-Za-z]{24}$")
ZEIT_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
NOTIZ = "luxestyle-erinnerungen-sicherung"
UEBERFAELLIG_STUNDEN = 6
GEFEUERT = "run_once_fired"  # ended_reason einer gefeuerten Einmal-Erinnerung (gemessen 07.12.2026 am CH-Linien-Lauf trig_014ZcYYJ…, last_fired_at 01:40:27Z)
MAX_ZEILEN = 6


class Eingabefehler(Exception):
    pass


def zeit(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def norm(name):
    """Namensvergleich ohne Auslassungszeichen, Gross-/Kleinschreibung und Mehrfach-Leerraum; die ersten 40 Zeichen genügen."""
    n = re.sub(r"\s+", " ", name.replace("…", "").replace("...", "")).strip().lower()
    return n[:40]


def lade_sicherung(pfad=SICHERUNG):
    try:
        with open(pfad, encoding="utf-8") as f:
            zeilen = f.read().splitlines()
    except OSError as e:
        raise Eingabefehler(f"Sicherung nicht lesbar: {e}")
    sitzung, rows, ids = "", [], set()
    for nr, roh in enumerate(zeilen, 1):
        if not roh.strip():
            continue
        if roh.startswith("#"):
            m = re.match(r"^#\s*SITZUNG:\s*(\S+)\s*$", roh)
            if m:
                sitzung = m.group(1)
            continue
        if "@" in roh:
            raise Eingabefehler(f"Sicherung Zeile {nr}: «@» gefunden (Mailadresse?) — die Datei liegt im öffentlichen Repo")
        sp = roh.split("\t")
        if len(sp) != 5:
            raise Eingabefehler(f"Sicherung Zeile {nr}: 5 Tab-Spalten erwartet (id, typ, termin_utc, name, prompt_in), gefunden {len(sp)}")
        i, typ, termin, name, notiz = [s.strip() for s in sp]
        if not ID_RE.match(i):
            raise Eingabefehler(f"Sicherung Zeile {nr}: ID «{i}» hat nicht die Form trig_ + 24 Zeichen")
        if i in ids:
            raise Eingabefehler(f"Sicherung Zeile {nr}: doppelte ID {i}")
        if typ not in ("einmal", "cron"):
            raise Eingabefehler(f"Sicherung Zeile {nr}: typ «{typ}» ist weder einmal noch cron")
        if typ == "einmal":
            if not ZEIT_RE.match(termin):
                raise Eingabefehler(f"Sicherung Zeile {nr}: Termin «{termin}» ist keine UTC-Zeit JJJJ-MM-TTTHH:MM:SSZ")
            zeit(termin)
        elif not termin:
            raise Eingabefehler(f"Sicherung Zeile {nr}: cron ohne Ausdruck")
        if not name or not notiz:
            raise Eingabefehler(f"Sicherung Zeile {nr}: name und prompt_in dürfen nicht leer sein")
        ids.add(i)
        rows.append(dict(id=i, typ=typ, termin=termin, name=name, notiz=notiz))
    if not SITZUNG_RE.match(sitzung):
        raise Eingabefehler("Sicherung: Kopfzeile «# SITZUNG: session_…» fehlt oder ist kaputt")
    if not rows:
        raise Eingabefehler("Sicherung ohne Datenzeilen")
    return dict(sitzung=sitzung, zeilen=rows)


def lade_snapshot(text):
    eintraege = []
    for nr, roh in enumerate(text.splitlines(), 1):
        if not roh.strip() or roh.lstrip().startswith("#"):
            continue
        sp = roh.split("\t")
        if len(sp) != 6:
            raise Eingabefehler(f"Auszug Zeile {nr}: 6 Tab-Spalten erwartet (id, enabled, termin/cron, ended_reason, persistent_session_id, name), gefunden {len(sp)}")
        i, en, termin, ended, sitz, name = [s.strip() for s in sp]
        if not ID_RE.match(i):
            raise Eingabefehler(f"Auszug Zeile {nr}: ID «{i}» hat nicht die Form trig_ + 24 Zeichen")
        if en not in ("true", "false"):
            raise Eingabefehler(f"Auszug Zeile {nr}: enabled muss true oder false sein, nicht «{en}»")
        eintraege.append(dict(id=i, enabled=en == "true", termin=termin, ended=ended, sitzung=sitz, name=name))
    if not eintraege:
        raise Eingabefehler("Auszug leer — ein leerer Auszug belegt weder «alles da» noch «alles weg»")
    return eintraege


def vergleiche(soll, snap, jetzt):
    sitz = soll["sitzung"]
    nach_id = {e["id"]: e for e in snap}
    nach_schluessel = {}
    for e in snap:
        nach_schluessel.setdefault((e["termin"], norm(e["name"])), e)
    r = {k: [] for k in ("ok", "gefeuert", "fehlt", "aus", "ungebunden", "id_abweichend", "ueberfaellig", "wartet", "neu")}
    benutzt = set()
    for z in soll["zeilen"]:
        e = nach_id.get(z["id"])
        if e is None:
            e = nach_schluessel.get((z["termin"], norm(z["name"])))
            if e is not None:
                r["id_abweichend"].append((z, e))
        faellig = z["typ"] == "einmal" and zeit(z["termin"]) <= jetzt
        if e is None:
            r["gefeuert" if faellig else "fehlt"].append(z)
            continue
        benutzt.add(e["id"])
        if not e["enabled"]:
            if e["ended"] == GEFEUERT:
                r["gefeuert"].append(z)
            else:
                r["aus"].append((z, e))
            continue
        if e["sitzung"] != sitz:
            r["ungebunden"].append((z, e))
            continue
        if faellig:
            std = (jetzt - zeit(z["termin"])).total_seconds() / 3600
            r["ueberfaellig" if std > UEBERFAELLIG_STUNDEN else "wartet"].append((z, e))
            continue
        r["ok"].append(z)
    for e in snap:
        if e["id"] not in benutzt and e["enabled"] and e["sitzung"] == sitz:
            r["neu"].append(e)
    return r


def _kurz(liste, fmt):
    zeilen = [fmt(x) for x in liste[:MAX_ZEILEN]]
    if len(liste) > MAX_ZEILEN:
        zeilen.append(f"  … und {len(liste) - MAX_ZEILEN} weitere")
    return zeilen


def bericht(soll, r):
    z = soll["zeilen"]
    einmal = [x for x in z if x["typ"] == "einmal"]
    cron = [x for x in z if x["typ"] == "cron"]
    gef = {x["id"] for x in r["gefeuert"]}
    da = {x["id"] for x in r["ok"]} | {x["id"] for (x, _) in r["wartet"]}
    n_gef = sum(1 for x in einmal if x["id"] in gef)
    n_erw = len(einmal) - n_gef
    n_da = sum(1 for x in einmal if x["id"] in da)
    c_da = sum(1 for x in cron if x["id"] in da)
    out = [f"ERINNERUNGEN: {n_da} von {n_erw} Einmal-Erinnerungen vorhanden ({n_gef} schon gefeuert), {c_da} von {len(cron)} Routinen an — Sitzung {soll['sitzung']}"]
    wo = lambda x: f"#memory {NOTIZ}: Prompt in {x['notiz']}"
    if r["fehlt"]:
        out.append(f"BEFUND FEHLT ({len(r['fehlt'])}): neu anlegen (create_trigger, Text aus der Notiz), danach ID in die Sicherung")
        out += _kurz(r["fehlt"], lambda x: f"  {x['termin']} {x['name']} [{x['id']}] — {wo(x)}")
    if r["aus"]:
        out.append(f"BEFUND AUS ({len(r['aus'])}): abgeschaltet — bei auto_disabled_session_gone ist die Sitzung weg: alle Einträge neu an die aktuelle Sitzung binden")
        out += _kurz(r["aus"], lambda p: f"  {p[0]['termin']} {p[0]['name']} [{p[0]['id']}] ended_reason={p[1]['ended'] or '(leer)'}")
    if r["ungebunden"]:
        out.append(f"BEFUND NICHT AN DIE SITZUNG GEBUNDEN ({len(r['ungebunden'])}): persistent_session_id weicht ab oder ist leer — neu anlegen")
        out += _kurz(r["ungebunden"], lambda p: f"  {p[0]['termin']} {p[0]['name']} [{p[0]['id']}] sitzung={p[1]['sitzung'] or '(leer)'}")
    if r["id_abweichend"]:
        out.append(f"BEFUND ID ABWEICHEND ({len(r['id_abweichend'])}): gleicher Termin und Name, andere ID — Sicherung nachziehen (Tippfehler oder Neuanlage)")
        out += _kurz(r["id_abweichend"], lambda p: f"  {p[0]['termin']} {p[0]['name']} Sicherung {p[0]['id']} / live {p[1]['id']}")
    if r["ueberfaellig"]:
        out.append(f"BEFUND UEBERFAELLIG ({len(r['ueberfaellig'])}): Termin vor mehr als {UEBERFAELLIG_STUNDEN} h, noch nicht gefeuert — Sitzung blockiert oder Zustellung verloren")
        out += _kurz(r["ueberfaellig"], lambda p: f"  {p[0]['termin']} {p[0]['name']} [{p[0]['id']}]")
    if r["neu"]:
        out.append(f"BEFUND NEU NICHT GESICHERT ({len(r['neu'])}): an die Sitzung gebunden, aber nicht in der Sicherung — Zeile eintragen und Prompt an die Notiz anhängen")
        out += _kurz(r["neu"], lambda e: f"  {e['termin']} {e['name']} [{e['id']}]")
    if r["wartet"]:
        out.append(f"Hinweis: {len(r['wartet'])} Termin(e) vor weniger als {UEBERFAELLIG_STUNDEN} h, wartet auf Zustellung (kein Befund)")
    probleme = any(r[k] for k in ("fehlt", "aus", "ungebunden", "id_abweichend", "ueberfaellig", "neu"))
    return out, probleme


def erwartet(soll, jetzt):
    z = soll["zeilen"]
    einmal = [x for x in z if x["typ"] == "einmal"]
    cron = [x for x in z if x["typ"] == "cron"]
    offen = sorted((x for x in einmal if zeit(x["termin"]) > jetzt), key=lambda x: x["termin"])
    spanne = f" ({offen[0]['termin']} bis {offen[-1]['termin']})" if offen else ""
    out = [f"ERINNERUNGEN-SICHERUNG: {len(offen)} offene Einmal-Erinnerungen{spanne} + {len(cron)} Routinen, gebunden an {soll['sitzung']} ({len(einmal) - len(offen)} Termin(e) schon vorbei)."]
    if not offen:
        out.append("Keine offenen Einmal-Erinnerungen mehr: die abgelaufenen Zeilen dürfen aus der Sicherung gestrichen werden (Notiz-Teile mitpflegen).")
    proben = []
    if offen:
        proben.append(f"{offen[-1]['id']} (spätester Termin {offen[-1]['termin']})")
    if cron:
        proben.append(f"{cron[0]['id']} ({cron[0]['name'].split(' (')[0]})")
    if proben:
        out.append("Billige Probe, je ein get_trigger: " + " und ".join(proben) + f". Erwartet: enabled=true, ended_reason leer, persistent_session_id={soll['sitzung']}.")
    out.append(f"Weicht eine Probe ab (enabled=false, ended_reason auto_disabled_session_gone, andere oder leere Sitzung): Voll-Abgleich (list_triggers bis has_more=false, je Eintrag eine Tab-Zeile, dann --pruefen DATEI), danach neu anlegen — Anleitung und Prompt-Texte in #memory {NOTIZ}.")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Erinnerungs-Sicherung gegen list_triggers abgleichen")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--erwartet", action="store_true", help="Soll-Zustand und billige Probe")
    g.add_argument("--pruefen", metavar="DATEI", help="Voll-Abgleich gegen einen list_triggers-Auszug (- = stdin)")
    ap.add_argument("--jetzt", help="ISO-Zeit UTC (Test/Zeitreise), Standard: jetzt")
    ap.add_argument("--sicherung", default=SICHERUNG, help="TSV der Sicherung (Standard: dropship/ERINNERUNGEN-SICHERUNG.tsv)")
    a = ap.parse_args(argv)
    try:
        jetzt = zeit(a.jetzt) if a.jetzt else dt.datetime.now(UTC).replace(microsecond=0)
        soll = lade_sicherung(a.sicherung)
        if a.erwartet:
            print("\n".join(erwartet(soll, jetzt)))
            return 0
        text = sys.stdin.read() if a.pruefen == "-" else open(a.pruefen, encoding="utf-8").read()
        r = vergleiche(soll, lade_snapshot(text), jetzt)
    except (Eingabefehler, ValueError, OSError) as e:
        print(f"EINGABEFEHLER: {e}", file=sys.stderr)
        return 2
    zeilen, probleme = bericht(soll, r)
    print("\n".join(zeilen))
    return 1 if probleme else 0


if __name__ == "__main__":
    sys.exit(main())
