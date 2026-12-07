#!/usr/bin/env python3
"""auftraege_stau_entschaerfen.py — räumt den Stau im Auftragskasten auf, solange der Hetzner-Agent steht.

ANLASS 06.12.2026 (Inventar «ich_jetzt», Punkt bot_quittungen_13_laufend): Der Server (luxe_auftrag_runner) ist seit
03.11. 00:11 UTC still. Gemessen: 13 Quittungen auf «laufend» (alles rein lesende Reihen), 123 Aufträge in auftraege/offen
(110 Pinterest-Pins, 13 Storefront-Prüfungen). Beim Wiederanlauf arbeitet der Runner ALLES in EINEM Lauf ab (je Auftrag
Claim = Commit + Push, bei Pins ein echter Klick im Server-Browser): ein Stoss von über 100 Pins auf einem Konto.
Die Regel des Schliessers (auftrag_haenger_schliessen.py) fasst das bewusst nicht an («zweimal hintereinander gestorben»
bleibt rot) — hier ist die Ursache aber bekannt und steht in der Zeile «BOT STILL» der Ampel.

WAS DAS HIER TUT (nur Dateiarbeit unter auftraege/, nichts wird gelöscht, alles mit Sicherung und Rückweg):
  1. Quittungen in erledigt/ mit stand «laufend», die zu einer WIEDERKEHRENDEN Reihe gehören (auftraege/wiederkehrend/<id>.json)
     UND rein lesend sind (Storefront-/Anmeldungs-Prüfung, Wartungsaktion mit `aendert: false`), Tag im Namen ≤ BIS
     → stand «verworfen», `verworfen`, `grund`, `hinweis` ergänzt.
  2. Offene Aufträge in offen/ derselben Art ODER Tages-Pin-Aufträge (pinterest-pin-JJJJ-MM-TT-N, Skript
     pinterest_pin_erstellen.mjs), Tag ≤ BIS → als Quittung «verworfen» nach erledigt/ (Muster 20.10.2026: 20 Pins), offen/ weg.
     Ein offener Auftrag ist nie geclaimt (Claim = Quittung + Löschen der Datei) → es wurde nichts ausgeführt.
  Die Queue-Einträge der Pins bleiben unberührt: «erledigt» zählt nur `ergebnis.gepinnt/unklar`, eine verworfene Quittung hat
  keins → der nächste Tagesplan nimmt dieselben Handles.
NIE angefasst: Einmal-Aufträge (Name ohne Reihe/Pin), verändernde Wartungsaktionen, Aufträge mit Tag > BIS, Pin-Quittungen auf
«laufend» (dort kann ein Klick passiert sein — «unklar» entscheidet der Schliesser), alles Unlesbare.

SPERRE: scharf nur, wenn der Puls (auftraege/_puls.json, `letzter_lauf`) älter als STILL_AB_STUNDEN (2 h = bot_puls.py) ist.
Frischer, fehlender oder unlesbarer Puls → Exit 2, nichts geschrieben (ein lebender Runner arbeitet seinen Kasten selbst ab).

  python3 automation/auftraege_stau_entschaerfen.py                      # Trockenlauf, BIS = gestern (UTC)
  BIS=2026-12-05 python3 automation/auftraege_stau_entschaerfen.py       # Trockenlauf mit festem Stichtag
  SCHARF=1 BIS=2026-12-05 SICHERUNG=pfad/vorher.json python3 …           # schreibt (Sicherung VORHER, Rücklesen NACHHER)
  SCHARF=1 python3 automation/auftraege_stau_entschaerfen.py --zurueck pfad/vorher.json   # Rückweg (nur Dateien, die noch «verworfen» sind)
  python3 automation/auftraege_stau_entschaerfen.py --selbsttest         # Fälle + Köder + Rückweg + Mutanten
Exit: 0 ok · 1 Fehler/Konflikt · 2 Sperre (Puls frisch/unklar) · 3 Aufruffehler
"""
import contextlib, glob, json, os, re, sys, tempfile, types
from datetime import datetime, timedelta, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
SCHARF = os.environ.get("SCHARF") == "1"
STILL_AB_STUNDEN = 2.0              # = bot_puls.STILL_AB_STUNDEN (der Selbsttest prüft die Gleichheit)
PIN_SKRIPT = "pinterest_pin_erstellen.mjs"
LESENDE_SKRIPTE = {"storefront_wahrheit.mjs", "anmeldungen_pruefen.mjs"}   # beide im Kopf «rein lesend»
_REIHE = re.compile(r"^(?P<basis>.+)-(?P<tag>\d{4}-\d{2}-\d{2})$")
_PIN = re.compile(r"^pinterest-pin-(?P<tag>\d{4}-\d{2}-\d{2})-\d+$")


def _haenger():
    """auftrag_haenger_schliessen.py (gleicher Ordner): einzige Quelle für «welche Wartungsaktion ist rein lesend»."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("auftrag_haenger_schliessen", os.path.join(HIER, "auftrag_haenger_schliessen.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def serien(auftraege):
    """Ids der wiederkehrenden Reihen (auftraege/wiederkehrend/<id>.json, Feld id oder Dateiname)."""
    ids = set()
    for p in glob.glob(os.path.join(auftraege, "wiederkehrend", "*.json")):
        try:
            ids.add(str(json.load(open(p, encoding="utf-8")).get("id") or os.path.basename(p)[:-5]))
        except Exception:
            ids.add(os.path.basename(p)[:-5])
    return ids


def ist_lesend(d, lesende):
    t = d.get("typ")
    if t in ("screenshot", "seite_text"):
        return True
    if t == "wartung":
        return d.get("aktion") in lesende
    return d.get("skript") in LESENDE_SKRIPTE


def klassifiziere(name, d, reihen, lesende):
    """('serie'|'pin', Tag) oder None — None heisst: nicht anfassen."""
    m = _REIHE.match(name)
    if m and m.group("basis") in reihen and ist_lesend(d, lesende):
        return ("serie", m.group("tag"))
    m = _PIN.match(name)
    if m and d.get("skript") == PIN_SKRIPT:
        return ("pin", m.group("tag"))
    return None


def plane(auftraege, bis, lesende, reihen):
    """{'quittungen': [(name, tag)], 'offen': [(name, art, tag)], 'bleibt': [(name, grund)]} — liest nur."""
    plan = {"quittungen": [], "offen": [], "bleibt": []}
    for p in sorted(glob.glob(os.path.join(auftraege, "erledigt", "*.json"))):
        name = os.path.basename(p)[:-5]
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        if d.get("stand") != "laufend":
            continue
        k = klassifiziere(name, d, reihen, lesende)
        if not k or k[0] != "serie":
            plan["bleibt"].append((name, "laufend, aber keine lesende Reihe — der Schliesser/Mensch entscheidet"))
        elif k[1] > bis:
            plan["bleibt"].append((name, f"laufend, Tag {k[1]} nach Stichtag {bis}"))
        else:
            plan["quittungen"].append((name, k[1]))
    for p in sorted(glob.glob(os.path.join(auftraege, "offen", "*.json"))):
        name = os.path.basename(p)[:-5]
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            plan["bleibt"].append((name, "unlesbar"))
            continue
        k = klassifiziere(name, d, reihen, lesende)
        if not k:
            plan["bleibt"].append((name, "kein Reihen-/Pin-Auftrag (Einmal-Auftrag?) — nie anfassen"))
        elif k[1] > bis:
            plan["bleibt"].append((name, f"offen, Tag {k[1]} nach Stichtag {bis}"))
        else:
            plan["offen"].append((name, k[0], k[1]))
    return plan


def puls_lage(auftraege, jetzt):
    """('still'|'frisch'|'unklar', Text, letzter_lauf|None)."""
    try:
        d = json.load(open(os.path.join(auftraege, "_puls.json"), encoding="utf-8"))
        wann = datetime.fromisoformat(str(d["letzter_lauf"]).replace("Z", "+00:00"))
        if wann.tzinfo is None:
            wann = wann.replace(tzinfo=timezone.utc)
    except Exception as e:
        return ("unklar", f"Puls fehlt/unlesbar ({type(e).__name__})", None)
    alter_h = (jetzt - wann).total_seconds() / 3600
    text = f"letzter Lauf {wann:%d.%m. %H:%M} UTC, {alter_h:.1f} h her"
    return ("still" if alter_h > STILL_AB_STUNDEN else "frisch", text, wann)


def _schreibe(pfad, text):
    tmp = pfad + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    os.replace(tmp, pfad)
    if open(pfad, encoding="utf-8", newline="").read() != text:
        raise RuntimeError(f"Rücklesen gescheitert: {pfad}")


def _json(d):
    return json.dumps(d, ensure_ascii=False, indent=2)


def anwenden(auftraege, plan, wann_still, jetzt, sicherung):
    """Sicherung VORHER, dann je Datei schreiben + zurücklesen. Gibt (n_quittungen, n_offen, konflikte) zurück."""
    ts = jetzt.strftime("%Y-%m-%dT%H:%M:%SZ")
    still = f"{wann_still:%d.%m.}" if wann_still else "?"
    heute = f"{jetzt:%d.%m.}"
    rd = lambda sub, n: open(os.path.join(auftraege, sub, n + ".json"), encoding="utf-8", newline="").read()
    orig = {"erstellt": ts, "quittungen": {n: rd("erledigt", n) for n, _ in plan["quittungen"]},
            "offen": {n: rd("offen", n) for n, _, _ in plan["offen"]}}
    os.makedirs(os.path.dirname(os.path.abspath(sicherung)), exist_ok=True)
    _schreibe(sicherung, _json(orig) + "\n")
    if json.load(open(sicherung, encoding="utf-8"))["offen"] != orig["offen"]:
        raise RuntimeError("Sicherung nicht lesbar — nichts geändert")
    n_pins = sum(1 for _, a, _ in plan["offen"] if a == "pin")
    basis = f"Server seit {still} still; am {heute} von der Sitzung verworfen"
    grund = f"{basis}. Rein lesende Reihe — nichts nachzuholen, sie wird neu angelegt, sobald der Agent wieder läuft."
    grund_pin = (f"Veralteter Tagesauftrag (nie geclaimt, es wurde KEIN Pin gesetzt): {basis}. Bei Wiederanlauf wären sonst "
                 f"{n_pins} Tages-Pins als Stoss gelaufen. Die Queue-Einträge bleiben unberührt, der nächste Tagesplan legt frische Aufträge an.")
    grund_serie = (f"Veraltete Tagesprüfung (nie geclaimt, rein lesend): {basis}. Nichts nachzuholen, "
                   "die Reihe wird neu angelegt, sobald der Agent wieder läuft.")
    n_q = n_o = 0
    konflikte = []
    for name, _ in plan["quittungen"]:
        pfad = os.path.join(auftraege, "erledigt", name + ".json")
        d = json.loads(orig["quittungen"][name])
        d["stand"], d["verworfen"], d["grund"] = "verworfen", ts, grund
        d["hinweis"] = ((d.get("hinweis") or "") + " ⇒ " + grund).strip()
        _schreibe(pfad, _json(d))
        n_q += 1
    for name, art, _ in plan["offen"]:
        ziel = os.path.join(auftraege, "erledigt", name + ".json")
        quelle = os.path.join(auftraege, "offen", name + ".json")
        if os.path.exists(ziel):
            try:
                vorhanden = json.load(open(ziel, encoding="utf-8")).get("stand")
            except Exception:
                vorhanden = "unlesbar"
            if vorhanden != "verworfen":
                konflikte.append(f"{name}: erledigt/ hat schon eine Quittung mit stand «{vorhanden}» — offen/ bleibt")
                continue
            os.unlink(quelle)               # schon verworfen (Wiederholung nach Abbruch): nur noch offen/ räumen
            n_o += 1
            continue
        d = json.loads(orig["offen"][name])
        d["stand"], d["verworfen"] = "verworfen", ts
        d["grund"] = grund_pin if art == "pin" else grund_serie
        _schreibe(ziel, _json(d))           # erst die Quittung, dann offen/ weg — ein Abbruch dazwischen lässt nichts verloren
        os.unlink(quelle)
        n_o += 1
    return n_q, n_o, konflikte


def zurueck(auftraege, sicherung, scharf):
    """Stellt die Originale aus der Sicherung wieder her; nur Dateien, die noch «verworfen» sind (nichts Fremdes überschreiben)."""
    s = json.load(open(sicherung, encoding="utf-8"))
    n_q = n_o = 0
    ausgelassen = []
    for name, text in s["quittungen"].items():
        pfad = os.path.join(auftraege, "erledigt", name + ".json")
        try:
            stand = json.load(open(pfad, encoding="utf-8")).get("stand")
        except Exception:
            stand = None
        if stand != "verworfen":
            ausgelassen.append(f"{name} (stand «{stand}»)")
            continue
        if scharf:
            _schreibe(pfad, text)
        n_q += 1
    for name, text in s["offen"].items():
        ziel = os.path.join(auftraege, "erledigt", name + ".json")
        offen = os.path.join(auftraege, "offen", name + ".json")
        try:
            stand = json.load(open(ziel, encoding="utf-8")).get("stand")
        except Exception:
            stand = None
        if stand != "verworfen" or os.path.exists(offen):
            ausgelassen.append(f"{name} (erledigt/ stand «{stand}», offen/ {'da' if os.path.exists(offen) else 'fehlt'})")
            continue
        if scharf:
            _schreibe(offen, text)
            os.unlink(ziel)
        n_o += 1
    return n_q, n_o, ausgelassen


def lauf(auftraege, bis, scharf, jetzt, sicherung, lesende=None):
    """Hauptlogik; gibt (exitcode, zeilen). Testbar ohne Prozessgrenze."""
    lesende = _haenger().lesende_aktionen() if lesende is None else lesende
    reihen = serien(auftraege)
    plan = plane(auftraege, bis, lesende, reihen)
    lage, ptext, wann = puls_lage(auftraege, jetzt)
    z = [f"{'SCHARF' if scharf else 'TROCKEN'} · Stichtag BIS={bis} · Puls: {lage} ({ptext}) · Reihen: {', '.join(sorted(reihen)) or '—'}"]
    verb = "VERWERFE" if scharf else "WÜRDE verwerfen"
    z += [f"{verb} Quittung {n} (laufend → verworfen)" for n, _ in plan["quittungen"]]
    z += [f"{verb} offenen {a}-Auftrag {n}" for n, a, _ in plan["offen"]][:6]
    if len(plan["offen"]) > 6:
        z.append(f"  … und {len(plan['offen']) - 6} weitere offene Aufträge")
    bleibt = ", ".join(n for n, _ in plan["bleibt"][:6]) + (" …" if len(plan["bleibt"]) > 6 else "")
    schluss = (f"{len(plan['quittungen'])} Quittungen laufend→verworfen · {len(plan['offen'])} offene Aufträge → erledigt/verworfen · "
               f"{len(plan['bleibt'])} bleiben unberührt{(' (' + bleibt + ')') if plan['bleibt'] else ''}")
    if not scharf:
        z.append("FERTIG (Trockenlauf): " + schluss)
        return 0, z
    if lage != "still":
        z.append(f"SPERRE: Puls {lage} — scharf nur bei stillem Agenten (> {STILL_AB_STUNDEN:g} h). Nichts geschrieben.")
        return 2, z
    n_q, n_o, konflikte = anwenden(auftraege, plan, wann, jetzt, sicherung)
    z += [f"KONFLIKT {k}" for k in konflikte]
    z.append(f"FERTIG: {n_q} Quittungen laufend→verworfen · {n_o} offene Aufträge → erledigt/verworfen · "
             f"{len(plan['bleibt'])} bleiben unberührt · Sicherung {sicherung}")
    return (1 if konflikte else 0), z


# ───────────────────────── Selbsttest ─────────────────────────
JETZT_T = datetime(2026, 12, 7, 0, 30, tzinfo=timezone.utc)


def _bau(tmp, puls="2026-11-03T00:11:04.570Z"):
    """Wegwerf-Auftragskasten mit Ködern (alles, was bleiben MUSS) und Treffern (alles, was gehen MUSS)."""
    a = os.path.join(tmp, "auftraege")
    for sub in ("offen", "erledigt", "wiederkehrend"):
        os.makedirs(os.path.join(a, sub))

    def w(sub, name, d):
        open(os.path.join(a, sub, name + ".json"), "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=2))
    for r in ("storefront", "server-zustand", "anmeldungen"):
        w("wiederkehrend", r, {"id": r, "alle_tage": 1, "vorlage": {}})
    h = "Vor der Ausfuehrung gesichert. Steht hier spaeter immer noch \"laufend\", ist der Lauf mittendrin gestorben."
    sf = {"typ": "skript", "skript": "storefront_wahrheit.mjs", "warum": "Tagespruefung"}
    # Treffer (Quittungen): lesende Reihen auf «laufend»
    w("erledigt", "storefront-2026-10-23", {**sf, "id": "storefront-2026-10-23", "stand": "laufend", "hinweis": h})
    w("erledigt", "server-zustand-2026-10-24", {"typ": "wartung", "aktion": "waechter_zustand", "id": "server-zustand-2026-10-24",
                                                 "warum": "x [wiederkehrend, alle 1 Tag(e)]", "stand": "laufend", "hinweis": h})
    w("erledigt", "anmeldungen-2026-10-24", {"typ": "skript", "skript": "anmeldungen_pruefen.mjs", "id": "anmeldungen-2026-10-24",
                                              "stand": "laufend", "hinweis": h})
    # Köder (Quittungen): müssen bleiben
    w("erledigt", "storefront-2026-12-06", {**sf, "id": "storefront-2026-12-06", "stand": "laufend"})                      # Tag nach Stichtag
    w("erledigt", "server-zustand-2026-10-25", {"typ": "wartung", "aktion": "updates_einspielen", "stand": "laufend"})     # verändernd
    w("erledigt", "einmal-bestellt-2026-10-24", {"typ": "skript", "skript": "storefront_wahrheit.mjs", "stand": "laufend"})  # keine Reihe
    w("erledigt", "pinterest-pin-2026-10-24-1", {"typ": "skript", "skript": PIN_SKRIPT, "stand": "laufend"})                 # Pin-Quittung: Klick möglich
    w("erledigt", "storefront-2026-10-22", {**sf, "stand": "ok", "ergebnis": {"x": 1}})                                       # nicht laufend
    w("erledigt", "storefront-2026-10-26", {"typ": "skript", "skript": "cj_quellvideo_holen.mjs", "stand": "laufend"})      # Reihenname, aber verändernd/fremdes Skript
    # Treffer (offen)
    for i in (1, 2):
        w("offen", f"pinterest-pin-2026-12-05-{i}", {"typ": "skript", "skript": PIN_SKRIPT, "id": f"pinterest-pin-2026-12-05-{i}", "warum": "Pin"})
    w("offen", "pinterest-pin-2026-11-23-10", {"typ": "skript", "skript": PIN_SKRIPT, "id": "pinterest-pin-2026-11-23-10"})
    w("offen", "storefront-2026-12-05", {**sf, "id": "storefront-2026-12-05"})
    # Köder (offen)
    w("offen", "pinterest-pin-2026-12-06-1", {"typ": "skript", "skript": PIN_SKRIPT})                                      # Tag nach Stichtag
    w("offen", "storefront-2026-12-06", {**sf})                                                                            # Tag nach Stichtag
    w("offen", "pinterest-pin-2026-12-04-1", {"typ": "skript", "skript": "etwas_anderes.mjs"})                              # Name Pin, Skript fremd
    w("offen", "mein-einmal-auftrag", {"typ": "skript", "skript": "anmeldungen_pruefen.mjs"})                               # Einmal-Auftrag
    w("offen", "cj-torquellen-2026-12-01-c", {"typ": "skript", "skript": "cj_quellvideo_holen.mjs"})                        # fremde Art
    w("offen", "server-zustand-2026-12-04", {"typ": "wartung", "aktion": "alt_cron_aus"})                                   # Reihe, aber verändernd
    open(os.path.join(a, "offen", "kaputt-2026-12-01.json"), "w").write("{kein json")                                     # unlesbar
    if puls is not None:
        open(os.path.join(a, "_puls.json"), "w").write(json.dumps({"letzter_lauf": puls}))
    return a


def _stand(a):
    return {sub: sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(a, sub, "*.json"))) for sub in ("offen", "erledigt")}


def _snapshot(a):
    return {p: open(p, "rb").read() for p in glob.glob(os.path.join(a, "*", "*.json")) + glob.glob(os.path.join(a, "_puls.json"))}


TREFFER_Q = {"storefront-2026-10-23", "server-zustand-2026-10-24", "anmeldungen-2026-10-24"}
TREFFER_O = {"pinterest-pin-2026-12-05-1", "pinterest-pin-2026-12-05-2", "pinterest-pin-2026-11-23-10", "storefront-2026-12-05"}
KOEDER_O = {"pinterest-pin-2026-12-06-1", "storefront-2026-12-06", "pinterest-pin-2026-12-04-1", "mein-einmal-auftrag",
            "cj-torquellen-2026-12-01-c", "server-zustand-2026-12-04", "kaputt-2026-12-01"}
KOEDER_Q = {"storefront-2026-12-06", "server-zustand-2026-10-25", "einmal-bestellt-2026-10-24", "pinterest-pin-2026-10-24-1",
            "storefront-2026-10-22", "storefront-2026-10-26"}


@contextlib.contextmanager
def kasten(puls="2026-11-03T00:11:04.570Z"):
    """Wegwerf-Auftragskasten (Köder + Treffer); das Verzeichnis lebt nur im with-Block."""
    with tempfile.TemporaryDirectory() as tmp:
        yield tmp, _bau(tmp, puls)


def faelle(mod):
    """Fachliche Fälle gegen ein Modul (das echte oder eine Mutante). Gibt die Liste der VERLETZTEN Fälle zurück."""
    f = []
    lesende = _haenger().lesende_aktionen()

    def pruefe(ok, text):
        if not ok:
            f.append(text)

    def quittung(a, sub, n):
        try:
            return json.load(open(os.path.join(a, sub, n + ".json"), encoding="utf-8"))
        except Exception:
            return None

    # 1 Trockenlauf schreibt NICHTS, meldet aber die richtigen Zahlen
    with kasten() as (tmp, a):
        s0 = _snapshot(a)
        code, zeilen = mod.lauf(a, "2026-12-05", False, JETZT_T, os.path.join(tmp, "s", "v.json"), lesende)
        pruefe(code == 0 and _snapshot(a) == s0 and not os.path.exists(os.path.join(tmp, "s")), "1a Trockenlauf darf nichts ändern (auch keine Sicherung)")
        pruefe("3 Quittungen" in zeilen[-1] and "4 offene" in zeilen[-1], f"1b Trockenlauf-Zahlen 3/4 erwartet: {zeilen[-1]}")
    # 2 scharf bei stillem Puls: genau die Treffer, kein Köder; 3 Rückweg byteidentisch; 4 Wiederholung leer
    with kasten() as (tmp, a):
        s0 = _snapshot(a)
        sich = os.path.join(tmp, "s", "vorher.json")
        code, zeilen = mod.lauf(a, "2026-12-05", True, JETZT_T, sich, lesende)
        st = _stand(a)
        pruefe(code == 0, f"2a scharf, stiller Puls → Exit 0 (war {code}: {zeilen[-1]})")
        pruefe(not (TREFFER_O & set(st["offen"])), "2b Treffer müssen aus offen/ verschwinden")
        pruefe(KOEDER_O <= set(st["offen"]), f"2c KÖDER in offen/ müssen bleiben: fehlt {sorted(KOEDER_O - set(st['offen']))}")
        pruefe(TREFFER_O <= set(st["erledigt"]), "2d Treffer müssen als Quittung in erledigt/ liegen")
        for n in TREFFER_Q | TREFFER_O:
            d = quittung(a, "erledigt", n)
            pruefe(bool(d) and d.get("stand") == "verworfen" and d.get("verworfen") and d.get("grund"), f"2e {n}: stand/verworfen/grund fehlt")
        for n in KOEDER_Q:
            d = quittung(a, "erledigt", n)
            pruefe(bool(d) and d.get("stand") != "verworfen", f"2h KÖDER-Quittung {n} wurde verworfen oder fehlt")
        d = quittung(a, "erledigt", "storefront-2026-10-23") or {}
        pruefe("Vor der Ausfuehrung" in d.get("hinweis", "") and "von der Sitzung verworfen" in d.get("hinweis", "") and "03.11." in d.get("hinweis", ""),
               "2i hinweis: alter Text bleibt, neuer wird ergänzt (mit Datum des letzten Laufs)")
        pruefe(os.path.exists(sich) and set(json.load(open(sich, encoding="utf-8"))["offen"]) == TREFFER_O, "2j Sicherung muss die 4 Originale enthalten")
        gp = (quittung(a, "erledigt", "pinterest-pin-2026-12-05-1") or {}).get("grund", "")
        gs = (quittung(a, "erledigt", "storefront-2026-12-05") or {}).get("grund", "")
        pruefe("KEIN Pin gesetzt" in gp and "lesend" not in gp and "Queue-Einträge bleiben" in gp, f"2k Wortlaut der Pin-Quittung (kein «rein lesend»!): {gp[:90]}")
        pruefe("rein lesend" in gs and "Pin" not in gs, f"2l Wortlaut der Storefront-Quittung: {gs[:90]}")
        n_q, n_o, aus = mod.zurueck(a, sich, True)
        pruefe((n_q, n_o, aus) == (3, 4, []), f"3a Rückweg-Zahlen 3/4 erwartet: {(n_q, n_o, aus)}")
        pruefe(_snapshot(a) == s0, "3b Rückweg muss den Ausgangszustand BYTEGLEICH herstellen")
    with kasten() as (tmp, a):
        sich = os.path.join(tmp, "s", "vorher.json")
        mod.lauf(a, "2026-12-05", True, JETZT_T, sich, lesende)
        s1 = _snapshot(a)
        code2, z2 = mod.lauf(a, "2026-12-05", True, JETZT_T, sich + "2", lesende)
        pruefe(code2 == 0 and _snapshot(a) == s1 and z2[-1].startswith("FERTIG: 0 Quittungen") and "· 0 offene" in z2[-1],
               f"4 zweiter scharfer Lauf muss 0/0 sein und nichts ändern: {z2[-1]}")
        # 3c Rückweg überschreibt nichts, was inzwischen anderes geworden ist (der Server lief wieder und schloss die Prüfung ab)
        neu_q = {"typ": "skript", "skript": "storefront_wahrheit.mjs", "stand": "ok", "ergebnis": {"echt": 1}}
        open(os.path.join(a, "erledigt", "storefront-2026-10-23.json"), "w").write(json.dumps(neu_q))
        n_q, n_o, aus = mod.zurueck(a, sich, True)
        pruefe(quittung(a, "erledigt", "storefront-2026-10-23") == neu_q and len(aus) == 1 and (n_q, n_o) == (2, 4),
               f"3c Rückweg darf eine inzwischen geänderte Quittung NICHT überschreiben: {(n_q, n_o, aus)}")
    # 5 SPERRE: frischer, knapp frischer, fehlender, kaputter, feldloser Puls → Exit 2 und nichts geändert
    for puls, was in (("2026-12-07T00:00:00Z", "frisch (30 min)"), ("2026-12-06T22:45:00Z", "knapp frisch (1,75 h)"), (None, "fehlt")):
        with kasten(puls) as (tmp, a):
            s0 = _snapshot(a)
            code, zeilen = mod.lauf(a, "2026-12-05", True, JETZT_T, os.path.join(tmp, "s", "v.json"), lesende)
            pruefe(code == 2 and _snapshot(a) == s0, f"5 Puls {was}: Exit 2 und nichts geändert (war {code})")
    for inhalt, was in (("{kein json", "kaputt"), (json.dumps({"zustand": "arbeitet"}), "ohne letzter_lauf")):
        with kasten() as (tmp, a):
            open(os.path.join(a, "_puls.json"), "w").write(inhalt)
            s0 = _snapshot(a)
            code, _ = mod.lauf(a, "2026-12-05", True, JETZT_T, os.path.join(tmp, "s", "v.json"), lesende)
            pruefe(code == 2 and _snapshot(a) == s0, f"5 Puls {was}: Exit 2, nichts geändert (war {code})")
    with kasten("2026-12-06T22:24:00Z") as (tmp, a):          # 2,1 h → still
        s0 = _snapshot(a)
        code, _ = mod.lauf(a, "2026-12-05", True, JETZT_T, os.path.join(tmp, "s", "v.json"), lesende)
        pruefe(code == 0 and _snapshot(a) != s0, "5f Puls 2,1 h alt gilt als still → scharf erlaubt")
    # 6 Stichtag: früherer Stichtag nimmt weniger mit
    with kasten() as (tmp, a):
        code, zeilen = mod.lauf(a, "2026-11-30", False, JETZT_T, os.path.join(tmp, "v.json"), lesende)
        pruefe("3 Quittungen" in zeilen[-1] and "· 1 offene" in zeilen[-1], f"6 BIS=2026-11-30 → 3 Quittungen, 1 offener Pin (11-23): {zeilen[-1]}")
    # 7 Konflikt: erledigt/ hat schon eine Quittung mit anderem Stand → NICHT überschreiben, offen/ bleibt
    with kasten() as (tmp, a):
        fremd = {"typ": "skript", "skript": PIN_SKRIPT, "stand": "ok", "ergebnis": {"gepinnt": ["x"]}}
        open(os.path.join(a, "erledigt", "pinterest-pin-2026-12-05-1.json"), "w").write(json.dumps(fremd))
        code, zeilen = mod.lauf(a, "2026-12-05", True, JETZT_T, os.path.join(tmp, "v.json"), lesende)
        pruefe(quittung(a, "erledigt", "pinterest-pin-2026-12-05-1") == fremd, "7a fremde Quittung (ok, gepinnt) darf NIE überschrieben werden")
        pruefe(os.path.exists(os.path.join(a, "offen", "pinterest-pin-2026-12-05-1.json")) and code == 1, "7b Konflikt: offen/ bleibt, Exit 1")
    # 8/9 Konstante und Parser
    quelle = open(os.path.join(HIER, "bot_puls.py"), encoding="utf-8").read()
    m = re.search(r"^STILL_AB_STUNDEN = ([0-9.]+)", quelle, re.M)
    pruefe(bool(m) and float(m.group(1)) == mod.STILL_AB_STUNDEN, "8 STILL_AB_STUNDEN weicht von bot_puls.py ab")
    pruefe("waechter_zustand" in lesende and "updates_einspielen" not in lesende and "alt_cron_aus" not in lesende,
           "9 lesende Aktionen aus wartung.mjs unplausibel")
    return f


def selbsttest():
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    fehler = faelle(sys.modules[__name__])
    # ⚠️ Jede Ersetzungsstelle ist in zwei Literale geteilt, sonst fände der Selbsttest sich selbst (count = 2).
    mutanten = [
        ("Reihen-Prüfung entfernt (jeder Name mit Datum gilt)", 'm.group("basis") in rei' + 'hen and ist_lesend', 'ist_lesend'),
        ("Lesend-Prüfung entfernt", 'and ist_les' + 'end(d, lesende):\n        return ("serie"', ':\n        return ("serie"'),
        ("Stichtag ignoriert (offen)", 'elif k[1] > b' + 'is:\n            plan["bleibt"].append((name, f"offen', 'elif False:\n            plan["bleibt"].append((name, f"offen'),
        ("Stichtag ignoriert (Quittung)", 'elif k[1] > b' + 'is:\n            plan["bleibt"].append((name, f"laufend, Tag', 'elif False:\n            plan["bleibt"].append((name, f"laufend, Tag'),
        ("Puls-Sperre entfernt", 'if lage != "st' + 'ill":', 'if False:'),
        ("Puls-Grenze auf 200 h", 'STILL_AB_STUNDEN = 2' + '.0 ', 'STILL_AB_STUNDEN = 200.0 '),
        ("Pin-Skript nicht geprüft", 'm and d.get("skript") == PIN_' + 'SKRIPT', 'm'),
        ("fremde Quittung wird überschrieben", 'if vorhanden != "verwor' + 'fen":', 'if False:'),
        ("offen/ wird ohne Quittung gelöscht", '_schreibe(ziel, _json(d))   ' + '        # erst', 'pass                                # erst'),
        ("Rückweg überschreibt auch Fremdes", 'if stand != "verwor' + 'fen":\n            ausgelassen.append(f"{name} (stand', 'if False:\n            ausgelassen.append(f"{name} (stand'),
        ("Pin-Quittungen auf laufend werden mitverworfen", 'if not k or k[0] != "ser' + 'ie":', 'if not k:'),
        ("Sicherung wird nicht geschrieben", '_schreibe(sicherung, _json(orig) + "\\n")', 'pass'),
    ]
    erkannt = 0
    for name, alt, neu in mutanten:
        if quelle.count(alt) != 1:
            fehler.append(f"Mutant «{name}»: Ersetzungsstelle {quelle.count(alt)}× gefunden (soll 1×) — Selbsttest veraltet")
            continue
        mod = types.ModuleType("mutant")
        mod.__file__ = os.path.abspath(__file__)
        try:
            exec(compile(quelle.replace(alt, neu), "mutant", "exec"), mod.__dict__)
            verletzt = faelle(mod)
        except Exception:
            verletzt = ["Absturz"]          # ein Absturz der Mutante zählt als erkannt
        if os.environ.get("STAU_LAUT"):
            print(f"  Mutant «{name}» → verletzt: {verletzt[:2]}")
        if verletzt:
            erkannt += 1
        else:
            fehler.append(f"Mutant «{name}» NICHT erkannt")
    if fehler:
        print("SELBSTTEST FEHLGESCHLAGEN:\n  " + "\n  ".join(fehler))
        return 1
    print(f"SELBSTTEST OK: Fälle 1–9 (Köder, Sperre, Konflikt, Rückweg byteidentisch), {erkannt}/{len(mutanten)} Mutanten erkannt")
    return 0


def main():
    args = sys.argv[1:]
    auftraege = os.environ.get("AUFTRAEGE_DIR") or os.path.join(REPO, "auftraege")
    jetzt = datetime.now(timezone.utc)
    if "--zurueck" in args:
        i = args.index("--zurueck")
        if i + 1 >= len(args):
            print("--zurueck braucht den Pfad der Sicherung", file=sys.stderr)
            return 3
        n_q, n_o, aus = zurueck(auftraege, args[i + 1], SCHARF)
        print(f"{'ZURÜCK' if SCHARF else 'WÜRDE zurückstellen'}: {n_q} Quittungen · {n_o} offene Aufträge"
              f"{(' · ausgelassen: ' + '; '.join(aus[:5])) if aus else ''}")
        return 1 if aus else 0
    bis = os.environ.get("BIS") or (jetzt - timedelta(days=1)).strftime("%Y-%m-%d")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", bis):
        print(f"BIS={bis!r} ist kein Datum JJJJ-MM-TT", file=sys.stderr)
        return 3
    sich = os.environ.get("SICHERUNG") or os.path.join(REPO, "dropship", f"_auftraege_stau_sicherung_{jetzt:%Y%m%dT%H%M%SZ}.json")
    code, zeilen = lauf(auftraege, bis, SCHARF, jetzt, sich)
    print("\n".join(zeilen))
    return code


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    sys.exit(main())
