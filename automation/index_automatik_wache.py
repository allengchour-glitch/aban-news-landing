#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""index_automatik_wache.py — steht die Index-Liste von heute? EINE Ampelzeile «INDEX-AUTOMATIK: …» für den stündlichen Keepalive (21.12.2026).

ANLASS: Betreiber 21.12. «index in 24 h automatisieren» — die Index-Runde (Skill betreiber-seite, Abschnitt A0) läuft ab 22.12. täglich über die
Routine «Index-Runde täglich» und den Workflow .claude/workflows/index-runde.js. Eine Routine, die still ausfällt (26.10.–01.12. waren zwei
Routinen aus, Verursacher unbekannt), fiele sonst erst auf, wenn der Betreiber eine leere oder alte Liste auf seiner Seite findet.
Wer startet DICH? automation/engine_keepalive.sh, ein Aufruf bei den Ampelzeilen.

Gelesen werden nur drei Repo-Dateien (kein Netz, schreibt nichts):
  dropship/_gsc_index_angefragt.tsv            Zeilen mit Status «angeboten …» (dieselbe Regel wie tools/index_ausschluss.py — von dort geladen, EINE Regel)
  dropship/betreiber-seite/index_heute.json    Felder «datum», «runde» (so schreibt es tools/index_runde.py) und die Zahl der «links»
  dropship/betreiber-seite/_index_gesetzt.tsv  Quittungen der Seite (tools/index_runde.py --quittung nach ArtifactData set + get): datum, runde, version, …

Die Zeile (Uhrzeit immer UTC):
  Ledger hat heute «angeboten», das Dokument ist von heute UND die Seite
  hat diese Runde quittiert (Quittung mit Datum + Runde des Dokuments)    INDEX-AUTOMATIK: Liste von heute steht (n Adressen)
  … aber ohne Quittung für diese Runde                                    ⚠️ INDEX-AUTOMATIK: Liste von heute im Repo (n Adressen), Seite nicht bestätigt — ArtifactData get → set → get, dann --quittung (…)
  heute nichts, vor 06:30                                                  INDEX-AUTOMATIK: heute noch nicht fällig (letzte Liste JJJJ-MM-TT, n Adressen)
  heute nichts, ab 06:30                                                   ⚠️ INDEX-AUTOMATIK: bis HH:MM UTC keine Liste von heute — Routine «Index-Runde täglich» prüfen (get_trigger), sonst von Hand: Skill betreiber-seite A0
  Ledger hat heute Zeilen, das Dokument ist älter                          ⚠️ INDEX-AUTOMATIK: Liste im Ledger, Seiten-Dokument aber vom JJJJ-MM-TT — tools/index_runde.py … --schreiben wiederholen, dann set + --quittung (…)
  Dokument von heute, aber keine Zeile von heute im Ledger                 ⚠️ INDEX-AUTOMATIK: Seiten-Dokument von heute, aber keine «angeboten»-Zeile von heute im Ledger — …
  Dokument von heute ohne Links                                            ⚠️ INDEX-AUTOMATIK: Seiten-Dokument von heute hat keine Links — …
  Ledger oder Dokument fehlt, ist leer oder nicht lesbar                   INDEX-AUTOMATIK: unklar (…)      — nie eine stille Entwarnung
Die Halb-Zustände (Ledger ohne Dokument, Dokument ohne Ledger, Seite nicht bestätigt) melden sich zu jeder Uhrzeit: tools/index_runde.py schreibt
Ledger und Dokument in einem Zug, ob ArtifactData set die Seite erreichte, belegt erst die Quittung (Befund 21.12.: ohne sie sagte die Zeile «steht»,
auch wenn das Setzen scheiterte). Eine fehlende Quittungsdatei heisst «nicht bestätigt», nie «unklar». Steht die Liste schon vor 06:30, heisst es «steht».
Der Exit-Code ist 0, sobald die Zeile gedruckt ist (auch bei ⚠️ und «unklar») — der Keepalive hängt sonst seine Ersatzzeile an.

    python3 automation/index_automatik_wache.py                           die Zeile für jetzt
    python3 automation/index_automatik_wache.py --jetzt 2026-12-22T07:00  die Zeile für einen Zeitpunkt (UTC); auch per Umgebung INDEX_AUTOMATIK_JETZT
    python3 automation/index_automatik_wache.py --selbsttest              je Zweig ein Fall, auf einer Kopie an einem anderen Pfad
    python3 automation/index_automatik_wache.py --mutation                jede Schutzbedingung einzeln ausgebaut: der Selbsttest muss fallen
Mit INDEX_RUNDE_REPO=<ordner> lassen sich die zwei Dateien umlenken (wie tools/index_runde.py; der Selbsttest nutzt es).
"""
import datetime as dt
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

BAUM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # hier liegt der Code (automation/, tools/)
REPO = os.environ.get("INDEX_RUNDE_REPO") or BAUM                      # hier liegen die zwei Dateien
LEDGER = os.path.join("dropship", "_gsc_index_angefragt.tsv")
DOKUMENT = os.path.join("dropship", "betreiber-seite", "index_heute.json")
QUITTUNG = os.path.join("dropship", "betreiber-seite", "_index_gesetzt.tsv")
REGELN = os.path.join("tools", "index_ausschluss.py")
FAELLIG = (6, 30)                # ab 06:30 UTC muss die Liste von heute stehen
NAME = "INDEX-AUTOMATIK"
WARN = "\u26a0\ufe0f"            # «⚠️» mit Variationsselektor, so beginnen die Warnzeilen des Aufsehers


class Unklar(Exception):
    """Mit dieser Meldung lautet die Zeile «INDEX-AUTOMATIK: unklar (…)»."""


def lade_regeln(baum=BAUM):
    """Die Regeln «was ist eine angebotene Zeile», «welcher Pfad», «was ist ein Datum» kommen aus tools/index_ausschluss.py — zwei Werkzeuge, EINE Regel."""
    pfad = os.path.join(baum, REGELN)
    try:
        spec = importlib.util.spec_from_file_location("index_ausschluss_regeln", pfad)
        modul = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modul)
        for name in ("datenzeilen", "status_a", "ist_angeboten", "norm", "tag", "Abbruch"):
            getattr(modul, name)
    except Exception as e:      # fehlende Datei, Syntaxfehler, umbenannte Funktion: alles «unklar», nie ein stiller Erfolg
        raise Unklar("Regeln %s nicht ladbar (%s) — neben diesem Skript erwartet: %s" % (REGELN, type(e).__name__, pfad))
    return modul


def zeitpunkt(text):
    """«JJJJ-MM-TTTHH:MM[:SS][Z]» (UTC) → datetime; alles andere → Unklar."""
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})[T ](\d{2}):(\d{2})(?::\d{2})?Z?", str(text or "").strip())
    try:
        return dt.datetime(*[int(x) for x in m.groups()])
    except (AttributeError, ValueError):
        raise Unklar("Zeitangabe «%s» nicht lesbar, erwartet JJJJ-MM-TTTHH:MM in UTC" % text)


def angebotene(repo, regeln):
    """Ledger → {tag: {pfade}} aller Zeilen mit Status «angeboten …». Fehlendes/leeres Ledger → Unklar."""
    try:
        zeilen = regeln.datenzeilen(os.path.join(repo, LEDGER), LEDGER)
    except regeln.Abbruch as e:
        raise Unklar(str(e))
    aus = {}
    for t, sp in zeilen:
        if regeln.ist_angeboten(regeln.status_a(sp)):
            aus.setdefault(t, set()).add(regeln.norm(sp[1]) or sp[1].strip())
    return aus


def quittiert(repo, datum, runde):
    """Hat die Seite die Runde «runde» vom Tag «datum» quittiert? Eine Zeile der Quittungsdatei mit genau diesem Datum, dieser Runde und einer
    Version (ganze Zahl ab 1). Datei fehlt oder ist nicht lesbar → False («nicht bestätigt», nie eine Entwarnung)."""
    try:
        with open(os.path.join(repo, QUITTUNG), encoding="utf-8") as f:
            zeilen = f.read().split("\n")
    except (OSError, UnicodeDecodeError):
        return False
    for z in zeilen:
        sp = z.rstrip("\r").split("\t")
        if len(sp) >= 3 and sp[0] == datum.isoformat() and sp[1] == runde and re.fullmatch(r"[1-9]\d*", sp[2]):
            return True
    return False


def dokument(repo, regeln):
    """Seiten-Dokument → (tag, zahl der links, runde). Fehlt es, ist es kein JSON oder trägt es kein gültiges «datum»/«links» → Unklar."""
    pfad = os.path.join(repo, DOKUMENT)
    try:
        with open(pfad, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, UnicodeDecodeError, ValueError) as e:
        raise Unklar("Seiten-Dokument %s fehlt oder ist nicht lesbar (%s: %s)" % (DOKUMENT, type(e).__name__, pfad))
    t = regeln.tag(d.get("datum")) if isinstance(d, dict) else None
    if t is None:
        raise Unklar("Seiten-Dokument %s ohne gültiges Feld «datum» (JJJJ-MM-TT)" % DOKUMENT)
    if not isinstance(d.get("links"), list):
        raise Unklar("Seiten-Dokument %s ohne Liste «links»" % DOKUMENT)
    return t, len(d["links"]), d.get("runde") if isinstance(d.get("runde"), str) else ""


def urteil(angeboten, dok_tag, dok_links, jetzt, bestaetigt=False, dok_runde=""):
    """Rein: die Ampelzeile aus dem Ledger-Stand ({tag: {pfade}}), dem Seiten-Dokument (Datum, Zahl der Links, Runde), der Quittung der Seite
    (bestaetigt: hat die Seite genau diese Runde von heute quittiert?) und der Uhrzeit (UTC)."""
    heute = jetzt.date()
    n_heute = len(angeboten.get(heute, ()))
    if n_heute and dok_tag == heute:
        if dok_links < 1:
            return "%s %s: Seiten-Dokument von heute hat keine Links — tools/index_runde.py … --schreiben und ArtifactData set wiederholen (Skill betreiber-seite A0, Schritt 4)" % (WARN, NAME)
        zusatz = "" if n_heute == dok_links else " · heute im Ledger angeboten: %d" % n_heute
        if not bestaetigt:
            return ("%s %s: Liste von heute im Repo (%d Adressen%s), Seite nicht bestätigt — ArtifactData get → set (if_version) → get, dann "
                    "python3 tools/index_runde.py --quittung %s \"%s\" <version> (Skill betreiber-seite A0, Schritt 4)" % (WARN, NAME, dok_links, zusatz, heute.isoformat(), dok_runde))
        return "%s: Liste von heute steht (%d Adressen%s)" % (NAME, dok_links, zusatz)
    if n_heute:
        return ("%s %s: Liste im Ledger, Seiten-Dokument aber vom %s — tools/index_runde.py … --schreiben wiederholen, dann ArtifactData set und --quittung "
                "(ein blosses set legte die Liste von gestern auf die Seite; Skill betreiber-seite A0, Schritt 4)" % (WARN, NAME, dok_tag.isoformat()))
    if dok_tag == heute:
        return ("%s %s: Seiten-Dokument von heute, aber keine «angeboten»-Zeile von heute im Ledger — Ledger nachtragen (tools/index_runde.py … --schreiben), "
                "sonst bietet die nächste Runde dieselben Adressen wieder an" % (WARN, NAME))
    if (jetzt.hour, jetzt.minute) < FAELLIG:
        frueher = [t for t in angeboten if t <= heute]
        letzte = "letzte Liste %s, %d Adressen" % (max(frueher).isoformat(), len(angeboten[max(frueher)])) if frueher else "noch keine Liste im Ledger"
        return "%s: heute noch nicht fällig (%s)" % (NAME, letzte)
    return ("%s %s: bis %02d:%02d UTC keine Liste von heute — Routine «Index-Runde täglich» prüfen (get_trigger), sonst von Hand: Skill betreiber-seite A0"
            % (WARN, NAME, jetzt.hour, jetzt.minute))


def zeile(repo=None, jetzt_text=None):
    """Die eine Zeile. Jede Störung (Datei fehlt, Regeln fehlen, Zeitangabe kaputt) wird zu «unklar (…)», nie zu einer Entwarnung."""
    try:
        if jetzt_text is None:
            jetzt_text = os.environ.get("INDEX_AUTOMATIK_JETZT") or None
        jetzt = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) if jetzt_text is None else zeitpunkt(jetzt_text)
        regeln = lade_regeln()
        angeboten = angebotene(repo or REPO, regeln)
        dok_tag, dok_links, dok_runde = dokument(repo or REPO, regeln)
        return urteil(angeboten, dok_tag, dok_links, jetzt, quittiert(repo or REPO, dok_tag, dok_runde), dok_runde)
    except Unklar as e:
        return "%s: unklar (%s)" % (NAME, e)


def ausgabe_utf8():
    """Die Zeile trägt ⚠️, «» und Umlaute: stdout schreibt UTF-8, auch wenn die Umgebung ASCII verlangt — sonst würde aus einer Warnung ein Absturz
    und der Keepalive druckte nur seine Ersatzzeile «unklar (Skript fehlt oder abgebrochen)»."""
    for strom in (sys.stdout, sys.stderr):
        try:
            strom.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    ausgabe_utf8()
    a = list(sys.argv[1:] if argv is None else argv)
    if a == ["--selbsttest"]:
        return selbsttest()
    if a == ["--mutation"]:
        return mutation()
    jetzt_text = None
    if len(a) == 2 and a[0] == "--jetzt":
        jetzt_text = a[1]
    elif len(a) == 1 and a[0].startswith("--jetzt="):
        jetzt_text = a[0].split("=", 1)[1]
    elif a:
        print("%s: unklar (unbekanntes Argument «%s» — erlaubt: --jetzt JJJJ-MM-TTTHH:MM, --selbsttest, --mutation)" % (NAME, " ".join(a)))
        return 0
    print(zeile(jetzt_text=jetzt_text))
    return 0


# ==== AB HIER NUR SELBSTTEST UND MUTATIONSPROBE (die Mutationsprobe verändert ausschliesslich den Programmcode ÜBER dieser Zeile) ====

KOPF = "datum\tseite\tgoogle_stand\tchatgpt_sitzungen_30t\tstatus\n"
WARNZEILE_KEINE = WARN + " INDEX-AUTOMATIK: bis %s UTC keine Liste von heute — Routine «Index-Runde täglich» prüfen (get_trigger), sonst von Hand: Skill betreiber-seite A0\n"


def _ledger(*bloecke):
    """bloecke = (datum, zahl, status) → Ledgertext mit zahl Zeilen je Block (Pfade collections/s-<TT>-<i>)."""
    zeilen = []
    for datum, zahl, status in bloecke:
        zeilen += ["%s\tcollections/s-%s-%d\tURL is unknown to Google\t\t%s" % (datum, datum[-2:], i, status) for i in range(zahl)]
    return KOPF + "".join(z + "\n" for z in zeilen)


def _dok(datum, links, runde="Index-Runde"):
    return json.dumps({"datum": datum, "runde": runde, "titel": "Google-Index", "warum": "…",
                       "links": [{"label": "%d. Seite" % i, "url": "https://search.google.com/search-console/inspect?resource_id=x&id=%d" % i} for i in range(1, links + 1)]}, ensure_ascii=False)


QUITTUNG_TEST = os.path.join("dropship", "betreiber-seite", "_index_gesetzt.tsv")      # so schreibt tools/index_runde.py --quittung


def _quittung(*zeilen):
    """zeilen = (datum, runde, version) → Quittungsdatei wie tools/index_runde.py --quittung sie schreibt."""
    return "datum\trunde\tversion\thaken\tgesetzt_utc\n" + "".join("%s\t%s\t%s\tindex_%s\t%sT05:10:00Z\n" % (d, r, v, d, d) for d, r, v in zeilen)


def selbsttest():
    """Je Zweig ein Fall. Alle Fälle laufen über eine KOPIE des Baums (automation/ + tools/) an einem anderen Pfad, gegen eigene Dateien in einem
    Wegwerf-Ordner (INDEX_RUNDE_REPO), mit eingespritzter Uhrzeit. Kein Netz; im Repo wird nichts gelesen und nichts geschrieben."""
    faelle, fehler = [0], []

    def pruefe(name, ist, soll):
        faelle[0] += 1
        if ist != soll:
            fehler.append("%s: %r ≠ %r" % (name, ist, soll))

    pruefe("WARN trägt den Variationsselektor U+FE0F", WARN.encode("utf-8"), b"\xe2\x9a\xa0\xef\xb8\x8f")
    with tempfile.TemporaryDirectory(prefix="index_automatik_test_") as t:
        repo = os.path.join(t, "repo")
        os.makedirs(os.path.join(repo, "dropship", "betreiber-seite"))
        pl, pd = os.path.join(repo, LEDGER), os.path.join(repo, DOKUMENT)
        kopie_baum = os.path.join(t, "anderer_pfad")
        kopie = os.path.join(kopie_baum, "automation", "index_automatik_wache.py")
        os.makedirs(os.path.dirname(kopie))
        os.makedirs(os.path.join(kopie_baum, "tools"))
        shutil.copyfile(os.path.abspath(__file__), kopie)
        shutil.copyfile(os.path.join(BAUM, REGELN), os.path.join(kopie_baum, REGELN))
        shutil.copyfile(os.path.join(BAUM, "tools", "index_runde.py"), os.path.join(kopie_baum, "tools", "index_runde.py"))

        def schreibe(pfad, text):
            with open(pfad, "w", encoding="utf-8") as f:
                f.write(text)

        def lauf(*argv, repo_env=repo, jetzt_env=None, tz=None, skript=kopie, kodierung=None):
            env = {k: v for k, v in os.environ.items() if k not in ("INDEX_RUNDE_REPO", "INDEX_AUTOMATIK_JETZT", "PYTHONIOENCODING")}
            if kodierung:
                env["PYTHONIOENCODING"] = kodierung
            if repo_env is not None:
                env["INDEX_RUNDE_REPO"] = repo_env
            if jetzt_env is not None:
                env["INDEX_AUTOMATIK_JETZT"] = jetzt_env
            if tz:
                env["TZ"] = tz
            p = subprocess.run([sys.executable, skript] + list(argv), capture_output=True, env=env, cwd=t, timeout=120)
            return p.returncode, p.stdout.decode("utf-8", "replace")

        pq = os.path.join(repo, QUITTUNG_TEST)

        def fall(name, ledger, dok, jetzt, soll, quittung=None):
            schreibe(pl, ledger)
            for pfad, text in ((pd, dok), (pq, quittung)):
                if text is None:
                    if os.path.exists(pfad):
                        os.unlink(pfad)
                else:
                    schreibe(pfad, text)
            pruefe(name, lauf("--jetzt", jetzt), (0, soll))

        gestern = ("2026-12-21", 10, "angeboten (Index-Runde 21.12.)")
        heute = ("2026-12-22", 10, "angeboten (Index-Runde 22.12.)")
        reserve_heute = ("2026-12-22", 3, "Kandidat (Reserve für die nächste Runde)")

        # Zweig «noch nicht fällig» und seine Grenze
        fall("vor 06:30 ohne Liste von heute → noch nicht fällig, nennt die letzte Liste", _ledger(gestern), _dok("2026-12-21", 10), "2026-12-22T06:29",
             "INDEX-AUTOMATIK: heute noch nicht fällig (letzte Liste 2026-12-21, 10 Adressen)\n")
        fall("genau 06:30 ohne Liste von heute → ⚠️ (die Grenze gehört zu «fällig»)", _ledger(gestern), _dok("2026-12-21", 10), "2026-12-22T06:30", WARNZEILE_KEINE % "06:30")
        fall("07:10 ohne Liste von heute → ⚠️ (die Stunde zählt, nicht nur die Minute)", _ledger(gestern), _dok("2026-12-21", 10), "2026-12-22T07:10", WARNZEILE_KEINE % "07:10")
        fall("14:05 ohne Liste von heute → ⚠️ mit der Uhrzeit des Laufs", _ledger(gestern), _dok("2026-12-21", 10), "2026-12-22T14:05:59Z", WARNZEILE_KEINE % "14:05")
        fall("00:45 ohne Liste von heute → noch nicht fällig (die Minute allein entscheidet nicht)", _ledger(gestern), _dok("2026-12-21", 10), "2026-12-22 00:45",
             "INDEX-AUTOMATIK: heute noch nicht fällig (letzte Liste 2026-12-21, 10 Adressen)\n")
        fall("letzte Liste: eine Zeile mit Zukunftsdatum ist nicht die letzte Liste", _ledger(gestern, ("2026-12-23", 4, "angeboten (Index-Runde 23.12.)")), _dok("2026-12-21", 10), "2026-12-22T05:00",
             "INDEX-AUTOMATIK: heute noch nicht fällig (letzte Liste 2026-12-21, 10 Adressen)\n")
        fall("letzte Liste: die jüngste, nicht die erste im Ledger", _ledger(("2026-12-19", 7, "angeboten"), gestern, ("2026-12-20", 4, "angeboten")), _dok("2026-12-21", 10), "2026-12-22T05:00",
             "INDEX-AUTOMATIK: heute noch nicht fällig (letzte Liste 2026-12-21, 10 Adressen)\n")
        fall("Ledger ohne eine einzige angebotene Zeile → sagt das, statt ein Datum zu erfinden", _ledger(("2026-12-21", 3, "Kandidat (Reserve)")), _dok("2026-12-21", 10), "2026-12-22T05:00",
             "INDEX-AUTOMATIK: heute noch nicht fällig (noch keine Liste im Ledger)\n")

        # Zweig «steht» (Ledger von heute + Dokument von heute + Quittung der Seite für genau diese Runde)
        q_heute = _quittung(("2026-12-21", "Index-Runde", "17"), ("2026-12-22", "Index-Runde", "18"))
        fall("ab 06:30 mit Ledger-Zeilen, Dokument und Quittung von heute → steht", _ledger(gestern, heute, reserve_heute), _dok("2026-12-22", 10), "2026-12-22T07:00",
             "INDEX-AUTOMATIK: Liste von heute steht (10 Adressen)\n", q_heute)
        fall("die Liste steht schon vor 06:30 → «steht», nicht «noch nicht fällig»", _ledger(gestern, heute), _dok("2026-12-22", 10), "2026-12-22T05:10",
             "INDEX-AUTOMATIK: Liste von heute steht (10 Adressen)\n", q_heute)
        fall("zwei Runden am selben Tag: die Zahl der Seite, dazu die Zahl im Ledger", _ledger(gestern, ("2026-12-22", 20, "angeboten (Index-Runde 22.12. (Teil 2))")),
             _dok("2026-12-22", 10, "Index-Runde 22.12. (Teil 2)"), "2026-12-22T17:00", "INDEX-AUTOMATIK: Liste von heute steht (10 Adressen · heute im Ledger angeboten: 20)\n",
             _quittung(("2026-12-22", "Index-Runde 22.12.", "18"), ("2026-12-22", "Index-Runde 22.12. (Teil 2)", "19")))
        doppel = _ledger(gestern, heute) + "2026-12-22\thttps://www.luxestyle.ch/collections/s-22-0/?x=1\tURL is unknown to Google\t\tangeboten (Index-Runde 22.12.)\n"
        fall("dieselbe Adresse zweimal im Ledger (andere Schreibweise) zählt einmal", doppel, _dok("2026-12-22", 10), "2026-12-22T07:00", "INDEX-AUTOMATIK: Liste von heute steht (10 Adressen)\n", q_heute)
        fall("«Angeboten» grossgeschrieben zählt (Regel aus tools/index_ausschluss.py)", _ledger(gestern, ("2026-12-22", 10, "Angeboten (von Hand)")), _dok("2026-12-22", 10), "2026-12-22T07:00",
             "INDEX-AUTOMATIK: Liste von heute steht (10 Adressen)\n", q_heute)
        fall("Jahreswechsel: 01.01. mit Liste von heute", _ledger(("2026-12-31", 10, "angeboten"), ("2027-01-01", 9, "angeboten (Index-Runde 01.01.)")), _dok("2027-01-01", 9, "Index-Runde 01.01."), "2027-01-01T06:40",
             "INDEX-AUTOMATIK: Liste von heute steht (9 Adressen)\n", _quittung(("2027-01-01", "Index-Runde 01.01.", "30")))
        fall("Quittungsdatei mit einer kaputten Zeile daneben: die gültige Zeile zählt", _ledger(gestern, heute), _dok("2026-12-22", 10), "2026-12-22T07:00",
             "INDEX-AUTOMATIK: Liste von heute steht (10 Adressen)\n", q_heute + "kaputt ohne tab\n")

        # Zweig «Seite nicht bestätigt» (Befund 21.12.: «steht» belegte nur die zwei Repo-Dateien; ob ArtifactData set die Seite erreichte, sah die Wache nicht)
        def zeile_nicht_bestaetigt(n, runde, datum):
            return (WARN + " INDEX-AUTOMATIK: Liste von heute im Repo (%d Adressen), Seite nicht bestätigt — ArtifactData get → set (if_version) → get, dann "
                    "python3 tools/index_runde.py --quittung %s \"%s\" <version> (Skill betreiber-seite A0, Schritt 4)\n" % (n, datum, runde))
        fall("Ledger und Dokument von heute, aber keine Quittungsdatei → ⚠️ «Seite nicht bestätigt» (nie «steht»)", _ledger(gestern, heute), _dok("2026-12-22", 10), "2026-12-22T07:00",
             zeile_nicht_bestaetigt(10, "Index-Runde", "2026-12-22"), None)
        fall("derselbe Halb-Zustand vor 06:30 → auch ⚠️", _ledger(gestern, heute), _dok("2026-12-22", 10), "2026-12-22T05:10",
             zeile_nicht_bestaetigt(10, "Index-Runde", "2026-12-22"), None)
        fall("nur eine Quittung von gestern → ⚠️ «Seite nicht bestätigt»", _ledger(gestern, heute), _dok("2026-12-22", 10), "2026-12-22T07:00",
             zeile_nicht_bestaetigt(10, "Index-Runde", "2026-12-22"), _quittung(("2026-12-21", "Index-Runde", "17")))
        fall("Quittung von heute für die ERSTE Runde, das Dokument ist Teil 2 → ⚠️ (die Seite trägt vielleicht noch Teil 1)",
             _ledger(gestern, ("2026-12-22", 20, "angeboten (Index-Runde 22.12. (Teil 2))")), _dok("2026-12-22", 10, "Index-Runde 22.12. (Teil 2)"), "2026-12-22T17:00",
             zeile_nicht_bestaetigt(10, "Index-Runde 22.12. (Teil 2)", "2026-12-22").replace("(10 Adressen)", "(10 Adressen · heute im Ledger angeboten: 20)"),
             _quittung(("2026-12-22", "Index-Runde 22.12.", "18")))
        fall("Quittungsdatei nur mit Kopfzeile → ⚠️", _ledger(gestern, heute), _dok("2026-12-22", 10), "2026-12-22T07:00",
             zeile_nicht_bestaetigt(10, "Index-Runde", "2026-12-22"), _quittung())
        fall("Quittung von heute ohne Version (von Hand, nicht zurückgelesen) → ⚠️", _ledger(gestern, heute), _dok("2026-12-22", 10), "2026-12-22T07:00",
             zeile_nicht_bestaetigt(10, "Index-Runde", "2026-12-22"), _quittung(("2026-12-22", "Index-Runde", "")))

        # Kette mit dem echten Schreiber: tools/index_runde.py --quittung (Kopie im Baum der Wache) schreibt, die Wache liest → «steht»
        schreibe(pl, _ledger(gestern, heute))
        schreibe(pd, _dok("2026-12-22", 10, "Index-Runde 22.12."))
        if os.path.exists(pq):
            os.unlink(pq)
        env_q = {k: v for k, v in os.environ.items() if k != "INDEX_RUNDE_REPO"}
        env_q["INDEX_RUNDE_REPO"] = repo
        schreiber = subprocess.run([sys.executable, os.path.join(kopie_baum, "tools", "index_runde.py"), "--quittung", "2026-12-22", "Index-Runde 22.12.", "18", "--links", "10"],
                                   capture_output=True, env=env_q, cwd=t, timeout=120)
        pruefe("Kette: tools/index_runde.py --quittung schreibt, die Wache sagt «steht»", (schreiber.returncode, lauf("--jetzt", "2026-12-22T07:00")),
               (0, (0, "INDEX-AUTOMATIK: Liste von heute steht (10 Adressen)\n")))

        # Halb-Zustände und Zeilen, die keine Liste sind
        zeile_dok_alt = (WARN + " INDEX-AUTOMATIK: Liste im Ledger, Seiten-Dokument aber vom 2026-12-21 — tools/index_runde.py … --schreiben wiederholen, "
                         "dann ArtifactData set und --quittung (ein blosses set legte die Liste von gestern auf die Seite; Skill betreiber-seite A0, Schritt 4)\n")
        fall("Ledger hat heute Zeilen, Dokument von gestern → ⚠️ mit dem Datum des Dokuments", _ledger(gestern, heute), _dok("2026-12-21", 10), "2026-12-22T07:00", zeile_dok_alt)
        fall("derselbe Halb-Zustand vor 06:30 → auch ⚠️ (kein «noch nicht fällig»)", _ledger(gestern, heute), _dok("2026-12-21", 10), "2026-12-22T05:00", zeile_dok_alt)
        zeile_ledger_fehlt = (WARN + " INDEX-AUTOMATIK: Seiten-Dokument von heute, aber keine «angeboten»-Zeile von heute im Ledger — Ledger nachtragen (tools/index_runde.py … --schreiben), "
                              "sonst bietet die nächste Runde dieselben Adressen wieder an\n")
        fall("Dokument von heute, Ledger ohne Zeile von heute → ⚠️ (nie «steht»)", _ledger(gestern), _dok("2026-12-22", 10), "2026-12-22T07:00", zeile_ledger_fehlt)
        fall("derselbe Halb-Zustand vor 06:30 → auch ⚠️", _ledger(gestern), _dok("2026-12-22", 10), "2026-12-22T05:00", zeile_ledger_fehlt)
        fall("heute nur «Kandidat»-Zeilen → keine Liste von heute", _ledger(gestern, reserve_heute), _dok("2026-12-21", 10), "2026-12-22T07:00", WARNZEILE_KEINE % "07:00")
        fall("heute nur eine «Nachmessung … wieder anbietbar» → keine Liste von heute", _ledger(gestern, ("2026-12-22", 1, "Nachmessung nach Runde 16: weiter Discovered → wieder anbietbar")), _dok("2026-12-21", 10),
             "2026-12-22T07:00", WARNZEILE_KEINE % "07:00")
        fall("Dokument von heute ohne Links → ⚠️ (eine leere Liste «steht» nicht)", _ledger(gestern, heute), _dok("2026-12-22", 0), "2026-12-22T07:00",
             WARN + " INDEX-AUTOMATIK: Seiten-Dokument von heute hat keine Links — tools/index_runde.py … --schreiben und ArtifactData set wiederholen (Skill betreiber-seite A0, Schritt 4)\n")

        # «unklar»: fehlende oder kaputte Dateien, kaputte Zeitangabe — zu jeder Uhrzeit, nie eine Entwarnung
        def unklar_fall(name, ledger, dok, jetzt="2026-12-22T05:00", argv=None):
            if ledger is None:
                if os.path.exists(pl):
                    os.unlink(pl)
            else:
                schreibe(pl, ledger)
            if dok is None:
                if os.path.exists(pd):
                    os.unlink(pd)
            else:
                schreibe(pd, dok)
            rc, out = lauf(*(argv if argv is not None else ["--jetzt", jetzt]))
            pruefe("unklar: " + name, (rc, out.startswith("INDEX-AUTOMATIK: unklar ("), out.count("\n"), "steht" in out or "noch nicht fällig" in out), (0, True, 1, False))

        gut_l, gut_d = _ledger(gestern, heute), _dok("2026-12-22", 10)
        unklar_fall("Ledger fehlt", None, gut_d)
        unklar_fall("Ledger leer", "", gut_d)
        unklar_fall("Ledger nur Kopfzeile", KOPF, gut_d)
        unklar_fall("Ledger mit einer unlesbaren Zeile neben guten (Regel aus tools/index_ausschluss.py)", gut_l + "22.12.2026\tcollections/x\tx\t\tangeboten\n", gut_d)
        unklar_fall("Seiten-Dokument fehlt (vor 06:30)", gut_l, None)
        unklar_fall("Seiten-Dokument fehlt (nach 06:30)", gut_l, None, jetzt="2026-12-22T09:00")
        unklar_fall("Seiten-Dokument ist kein JSON", gut_l, "{datum: ")
        unklar_fall("Seiten-Dokument ohne Feld datum", gut_l, json.dumps({"links": [1]}))
        unklar_fall("Seiten-Dokument mit Datum in falscher Form", gut_l, json.dumps({"datum": "22.12.2026", "links": [1]}))
        unklar_fall("Seiten-Dokument ohne Liste links", gut_l, json.dumps({"datum": "2026-12-22"}))
        unklar_fall("Seiten-Dokument ist eine Liste statt eines Objekts", gut_l, json.dumps([1, 2]))
        unklar_fall("Zeitangabe nicht lesbar", gut_l, gut_d, jetzt="morgen früh")
        unklar_fall("Zeitangabe mit unmöglicher Uhrzeit", gut_l, gut_d, jetzt="2026-12-22T25:00")
        unklar_fall("unbekanntes Argument", gut_l, gut_d, argv=["--schreiben"])

        # Uhrzeit: Parameter, Umgebung, Vorrang, ohne Angabe = jetzt in UTC
        schreibe(pl, _ledger(gestern))
        schreibe(pd, _dok("2026-12-21", 10))
        pruefe("Uhrzeit aus der Umgebung INDEX_AUTOMATIK_JETZT", lauf(jetzt_env="2026-12-22T08:15"), (0, WARNZEILE_KEINE % "08:15"))
        pruefe("Umgebung verlangt ASCII (PYTHONIOENCODING): die Warnzeile kommt trotzdem in UTF-8, Exit 0", lauf("--jetzt", "2026-12-22T08:15", kodierung="ascii"), (0, WARNZEILE_KEINE % "08:15"))
        pruefe("Uhrzeit als --jetzt=… geschrieben", lauf("--jetzt=2026-12-22T08:20"), (0, WARNZEILE_KEINE % "08:20"))
        pruefe("der Parameter gewinnt gegen die Umgebung", lauf("--jetzt", "2026-12-22T05:00", jetzt_env="2026-12-22T08:15"),
               (0, "INDEX-AUTOMATIK: heute noch nicht fällig (letzte Liste 2026-12-21, 10 Adressen)\n"))
        for _versuch in range(2):
            jetzt = dt.datetime.now(dt.timezone.utc)
            h = jetzt.date().isoformat()
            schreibe(pl, _ledger(("2020-01-15", 3, "angeboten"), (h, 6, "angeboten (Index-Runde heute)")))    # der zweite Block trägt das ECHTE heutige Datum
            schreibe(pd, _dok(h, 6))
            schreibe(pq, _quittung((h, "Index-Runde", "5")))
            ortszeit = "LXT12" if jetzt.hour < 12 else "LXT-12"      # POSIX-TZ: 12 h hinter bzw. vor UTC → die Ortszeit zeigt gestern bzw. morgen
            ergebnis = lauf(tz=ortszeit)
            if dt.datetime.now(dt.timezone.utc).date().isoformat() == h:
                break
        pruefe("ohne Zeitangabe: jetzt in UTC (Ortszeit des Prozesses um 12 h verschoben)", ergebnis, (0, "INDEX-AUTOMATIK: Liste von heute steht (6 Adressen)\n"))

        # Kopie an einem anderen Pfad: ohne Umlenkung sucht sie die Dateien neben SICH; ohne die Regeln daneben ist sie «unklar»
        schreibe(pl, gut_l)
        schreibe(pd, gut_d)
        rc, out = lauf("--jetzt", "2026-12-22T07:00", repo_env=None)
        pruefe("Kopie ohne INDEX_RUNDE_REPO: «unklar» mit dem Pfad neben der Kopie (nicht das echte Repo)", (rc, out.startswith("INDEX-AUTOMATIK: unklar ("), os.path.join(kopie_baum, LEDGER) in out), (0, True, True))
        rc, out = lauf("--jetzt", "2026-12-22T07:00", repo_env="")
        pruefe("leeres INDEX_RUNDE_REPO zählt wie nicht gesetzt", (rc, os.path.join(kopie_baum, LEDGER) in out), (0, True))
        allein = os.path.join(t, "ohne_regeln", "automation", "index_automatik_wache.py")
        os.makedirs(os.path.dirname(allein))
        shutil.copyfile(os.path.abspath(__file__), allein)
        rc, out = lauf("--jetzt", "2026-12-22T07:00", skript=allein)
        pruefe("Kopie ohne tools/index_ausschluss.py daneben: «unklar (Regeln … nicht ladbar …)»", (rc, out.startswith("INDEX-AUTOMATIK: unklar (Regeln tools/index_ausschluss.py nicht ladbar"), out.count("\n")), (0, True, 1))
        pruefe("die zwei Dateien sind nach allen Läufen unverändert (nur gelesen)", (open(pl, encoding="utf-8").read(), open(pd, encoding="utf-8").read()), (gut_l, gut_d))

    if fehler:
        print("FEHLER (%d von %d Fällen):\n  %s" % (len(fehler), faelle[0], "\n  ".join(fehler)))
        return 1
    print("ALLES OK (%d Fälle)" % faelle[0])
    return 0


MARKE = "\n# ==== AB HIER NUR SELBSTTEST UND MUTATIONSPROBE"
MUTATIONEN = [   # (Name, Muster, Ersatz) — das Muster muss genau 1× im Programmcode über der Marke stehen
    ("fällig erst nach 06:30 (die Grenze selbst gilt als «noch nicht»)", "if (jetzt.hour, jetzt.minute) < FAELLIG:", "if (jetzt.hour, jetzt.minute) <= FAELLIG:"),
    ("fällig schon um 06:29", "FAELLIG = (6, 30)", "FAELLIG = (6, 29)"),
    ("nur die Stunde zählt", "if (jetzt.hour, jetzt.minute) < FAELLIG:", "if jetzt.hour < FAELLIG[0]:"),
    ("nur die Minute zählt", "if (jetzt.hour, jetzt.minute) < FAELLIG:", "if jetzt.minute < FAELLIG[1]:"),
    ("nie fällig (immer «noch nicht»)", "if (jetzt.hour, jetzt.minute) < FAELLIG:", "if True:"),
    ("«steht» auch mit altem Dokument", "    if n_heute and dok_tag == heute:\n", "    if n_heute:\n"),
    ("«steht» auch ohne Ledger-Zeile von heute", "    if n_heute and dok_tag == heute:\n", "    if dok_tag == heute:\n"),
    ("altes Dokument bei Ledger-Zeilen wird nicht gemeldet", "    if n_heute:\n        return", "    if False:\n        return"),
    ("Dokument von heute ohne Ledger-Zeile wird nicht gemeldet", "    if dok_tag == heute:\n        return", "    if False:\n        return"),
    ("leere Liste «steht»", "        if dok_links < 1:\n", "        if dok_links < 0:\n"),
    ("die Zahl im Ledger wird verschwiegen", 'zusatz = "" if n_heute == dok_links else " · heute im Ledger angeboten: %d" % n_heute', 'zusatz = ""'),
    ("«steht» nennt die Zahl des Ledgers statt der Seite", 'return "%s: Liste von heute steht (%d Adressen%s)" % (NAME, dok_links, zusatz)', 'return "%s: Liste von heute steht (%d Adressen%s)" % (NAME, n_heute, zusatz)'),
    ("jede Zeile von heute zählt als angeboten (auch Kandidat/Nachmessung)", "        if regeln.ist_angeboten(regeln.status_a(sp)):\n", "        if True:\n"),
    ("Zeilen statt Adressen gezählt (Doppel zählt zweimal)", "aus.setdefault(t, set()).add(regeln.norm(sp[1]) or sp[1].strip())", "aus.setdefault(t, []).append(sp[1])"),
    ("Adressen ohne Pfadform gezählt (andere Schreibweise zählt doppelt)", "aus.setdefault(t, set()).add(regeln.norm(sp[1]) or sp[1].strip())", "aus.setdefault(t, set()).add(sp[1].strip())"),
    ("letzte Liste: auch ein Zukunftsdatum", "frueher = [t for t in angeboten if t <= heute]", "frueher = list(angeboten)"),
    ("letzte Liste: die älteste", "max(frueher).isoformat(), len(angeboten[max(frueher)])", "min(frueher).isoformat(), len(angeboten[min(frueher)])"),
    ("Warnzeile nennt nicht die Uhrzeit des Laufs", "% (WARN, NAME, jetzt.hour, jetzt.minute))", "% (WARN, NAME, FAELLIG[0], FAELLIG[1]))"),
    ("fehlendes Ledger gilt als «nichts angeboten»", "    except regeln.Abbruch as e:\n        raise Unklar(str(e))\n", "    except regeln.Abbruch as e:\n        zeilen = []\n"),
    ("fehlendes Seiten-Dokument gilt als uraltes Dokument", '        raise Unklar("Seiten-Dokument %s fehlt oder ist nicht lesbar (%s: %s)" % (DOKUMENT, type(e).__name__, pfad))', "        return dt.date(1970, 1, 1), 0"),
    ("Dokument ohne gültiges Datum gilt als uralt", '        raise Unklar("Seiten-Dokument %s ohne gültiges Feld «datum» (JJJJ-MM-TT)" % DOKUMENT)', "        t = dt.date(1970, 1, 1)"),
    ("Dokument ohne Liste links gilt als eine Adresse", '        raise Unklar("Seiten-Dokument %s ohne Liste «links»" % DOKUMENT)', "        return t, 1"),
    ("kaputte Zeitangabe fällt still auf jetzt zurück", '        raise Unklar("Zeitangabe «%s» nicht lesbar, erwartet JJJJ-MM-TTTHH:MM in UTC" % text)', "        return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)"),
    ("fehlende Regeln: eigene Notlösung statt «unklar»", '        raise Unklar("Regeln %s nicht ladbar (%s) — neben diesem Skript erwartet: %s" % (REGELN, type(e).__name__, pfad))', "        modul = None"),
    ("die Umgebung INDEX_AUTOMATIK_JETZT wird nicht gelesen", '            jetzt_text = os.environ.get("INDEX_AUTOMATIK_JETZT") or None', "            jetzt_text = None"),
    ("die Umgebung gewinnt gegen den Parameter", '        if jetzt_text is None:\n            jetzt_text = os.environ.get("INDEX_AUTOMATIK_JETZT") or None',
     '        if True:\n            jetzt_text = os.environ.get("INDEX_AUTOMATIK_JETZT") or jetzt_text'),
    ("--jetzt wird nicht gelesen", "        jetzt_text = a[1]\n", "        jetzt_text = None\n"),
    ("ohne Zeitangabe: Ortszeit statt UTC", "jetzt = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) if jetzt_text is None", "jetzt = dt.datetime.now() if jetzt_text is None"),
    ("Repo fest verdrahtet (Umlenkung wird ignoriert)", 'REPO = os.environ.get("INDEX_RUNDE_REPO") or BAUM', 'REPO = "/home/user/aban-news-landing"'),
    ("leeres INDEX_RUNDE_REPO wird wörtlich genommen", 'REPO = os.environ.get("INDEX_RUNDE_REPO") or BAUM', 'REPO = os.environ.get("INDEX_RUNDE_REPO", BAUM)'),
    ("⚠️ endet mit Exit 1 (der Keepalive hängte seine Ersatzzeile an)", "    print(zeile(jetzt_text=jetzt_text))\n    return 0\n", "    z = zeile(jetzt_text=jetzt_text)\n    print(z)\n    return 1 if z.startswith(WARN) else 0\n"),
    ("«unklar» endet mit Exit 3", "    print(zeile(jetzt_text=jetzt_text))\n    return 0\n", "    z = zeile(jetzt_text=jetzt_text)\n    print(z)\n    return 3 if 'unklar' in z else 0\n"),
    ("unbekanntes Argument wird übergangen", '    elif a:\n        print("%s: unklar (unbekanntes Argument', '    elif False:\n        print("%s: unklar (unbekanntes Argument'),
    ("Ausgabe in der Kodierung der Umgebung (ASCII macht aus der Warnung einen Absturz)", "    ausgabe_utf8()\n    a = list(sys.argv[1:]", "    a = list(sys.argv[1:]"),
    ("WARN ohne Variationsselektor", 'WARN = "\\u26a0\\ufe0f"', 'WARN = "\\u26a0"'),
    ("«steht» ohne Quittung der Seite (Befund 21.12.)", "        if not bestaetigt:\n            return", "        if False:\n            return"),
    ("Quittung eines anderen Tages zählt", "if len(sp) >= 3 and sp[0] == datum.isoformat() and sp[1] == runde and", "if len(sp) >= 3 and sp[1] == runde and"),
    ("Quittung einer anderen Runde zählt", "if len(sp) >= 3 and sp[0] == datum.isoformat() and sp[1] == runde and", "if len(sp) >= 3 and sp[0] == datum.isoformat() and"),
    ("Quittung ohne Version zählt", 'and re.fullmatch(r"[1-9]\\d*", sp[2]):', "and True:"),
    ("fehlende Quittungsdatei gilt als bestätigt", "    except (OSError, UnicodeDecodeError):\n        return False\n", "    except (OSError, UnicodeDecodeError):\n        return True\n"),
    ("die Quittung wird nicht gelesen (immer bestätigt)", "jetzt, quittiert(repo or REPO, dok_tag, dok_runde), dok_runde)", "jetzt, True, dok_runde)"),
    ("Dokument alt: wieder «ArtifactData set nachholen» (legte die Liste von gestern auf die Seite)", "— tools/index_runde.py … --schreiben wiederholen, dann ArtifactData set und --quittung ", "— ArtifactData set nachholen "),
]


def mutation():
    """Mutationsprobe: je Eintrag ein Baum an einem anderen Pfad (diese Wache mit EINER ausgebauten Schutzbedingung + die unveränderten Regeln);
    der Selbsttest des Mutanten muss fallen. Die unveränderte Kopie muss bestehen, sonst zählt kein «erkannt». Schreibt nur in einen Wegwerf-Ordner."""
    if os.environ.get("INDEX_AUTOMATIK_MUTATION"):
        print("MUTATIONSPROBE ABGELEHNT: verschachtelter Aufruf — nichts gestartet")
        return 2
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    if quelle.count(MARKE) != 1:
        print("MUTATIONSPROBE ROT: die Marke zwischen Programm und Selbsttest steht nicht genau 1× in der Datei")
        return 1
    programm, rest = quelle.split(MARKE)
    erkannt, ueber = 0, []
    env = dict(os.environ, INDEX_AUTOMATIK_MUTATION="1")
    for k in ("INDEX_RUNDE_REPO", "INDEX_AUTOMATIK_JETZT"):
        env.pop(k, None)

    def baum_mit(td, name, text):
        skript = os.path.join(td, name, "automation", "index_automatik_wache.py")
        os.makedirs(os.path.dirname(skript))
        os.makedirs(os.path.join(td, name, "tools"))
        shutil.copyfile(os.path.join(BAUM, REGELN), os.path.join(td, name, REGELN))
        shutil.copyfile(os.path.join(BAUM, "tools", "index_runde.py"), os.path.join(td, name, "tools", "index_runde.py"))
        open(skript, "w", encoding="utf-8").write(text)
        return skript

    def selbsttest_von(pfad):
        try:
            return subprocess.run([sys.executable, pfad, "--selbsttest"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, timeout=300).returncode
        except subprocess.TimeoutExpired:
            return 124

    with tempfile.TemporaryDirectory(prefix="index_automatik_mut_") as td:
        if selbsttest_von(baum_mit(td, "kontrolle", quelle)) != 0:
            print("KONTROLLE ROT: die unveränderte Kopie an einem anderen Pfad besteht den Selbsttest nicht — Probe wertlos")
            return 1
        for i, (name, alt, neu) in enumerate(MUTATIONEN, 1):
            if programm.count(alt) != 1:
                ueber.append("%s: Muster steht %d× im Programmcode (muss genau 1× stehen)" % (name, programm.count(alt)))
                continue
            mutiert = programm.replace(alt, neu) + MARKE + rest
            try:
                compile(mutiert, "<mutant>", "exec")
            except SyntaxError as e:
                ueber.append("%s: Mutant ist kein gültiges Python (%s)" % (name, e.msg))
                continue
            if selbsttest_von(baum_mit(td, "mutant_%02d" % i, mutiert)) != 0:
                erkannt += 1
                print("  ✓ erkannt: %s" % name)
            else:
                ueber.append("%s (Selbsttest blieb grün)" % name)
                print("  ✗ ÜBERLEBT: %s" % name)
    print("MUTATIONSPROBE: %d von %d erkannt · unveränderte Kopie an anderem Pfad grün" % (erkannt, len(MUTATIONEN)))
    if ueber:
        print("ÜBERLEBT:\n  " + "\n  ".join(ueber))
    return 1 if ueber else 0


if __name__ == "__main__":
    sys.exit(main())
