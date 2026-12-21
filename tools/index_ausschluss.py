#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""index_ausschluss.py — Ausschlussliste einer Index-Runde bauen und eine Auswahl dagegen prüfen (21.12.2026).

WARUM: Der Betreiber beantragt je Tag ~10 Adressen von Hand in der Search Console (keine Schnittstelle). Eine Adresse, die in den letzten
14 Tagen schon auf seiner Liste stand oder die er je beantragt hat, darf nicht wieder auf die Liste — sonst verbrennt die Automatik
(Betreiber 21.12. «index in 24 h automatisieren»; Workflow .claude/workflows/index-runde.js, Skill betreiber-seite Abschnitt A0) seine
Tagesquote mit Wiederholungen. Bis 21.12. baute die Sitzung diese Liste von Hand; dieses Werkzeug baut sie mechanisch und prüft die
fertige Auswahl dagegen. Es liest nur die zwei Ledger und schreibt nur die Datei hinter --aus.

    python3 tools/index_ausschluss.py --datum JJJJ-MM-TT --aus DATEI [--tage 14]     Liste bauen (ohne --datum: heutiges UTC-Datum)
    python3 tools/index_ausschluss.py --pruefen AUSWAHL.json --liste AUSSCHLUSS.tsv  Auswahl gegen die Liste prüfen
    python3 tools/index_ausschluss.py --selbsttest                                   Fälle auf einer Kopie an einem anderen Pfad (kein Netz)
    python3 tools/index_ausschluss.py --mutation                                     jede Schutzbedingung einzeln ausgebaut: der Selbsttest muss fallen

BAUEN — zwei Quellen:
  A  dropship/_gsc_index_angefragt.tsv (datum, seite, google_stand, chatgpt…, status): jede Zeile, deren Status mit «angeboten» beginnt
     (Gross/Klein egal) und deren Datum im Fenster [datum − tage … datum] liegt, beide Grenzen eingeschlossen. «Kandidat (Reserve …)»,
     «Nachmessung …», «geprüft … (vorher angeboten)» zählen NICHT, Zeilen mit Zukunftsdatum auch nicht.
  B  dropship/_index_beantragt.tsv (datum, url, wer, status): JEDE Datenzeile, egal wie alt und mit welchem Status.
  Jede Zeile eines Ledgers ist eine Datenzeile (Datum JJJJ-MM-TT, Adresse nicht leer), eine Leerzeile oder die Kopfzeile (erste nicht leere
  Zeile, erste Spalte «datum»). Jede ANDERE Zeile (kein Tabulator, Datum «19.12.2026», leere Adresse, zweite Kopfzeile) bricht den Bau ab
  (Exit 2, Meldung mit Zeilennummern) — still übergangen fehlte ihre Adresse in der Liste.
  Jede Adresse wird auf den Pfad ohne führenden Schrägstrich gebracht: Schema und Host (luxestyle.ch, www.luxestyle.ch) weg, Query und
  Fragment weg, Prozent-Kodierung dekodiert («%F0%9F%8E%81-…» = «🎁-…»), Schrägstriche am Rand weg. Ausgabe je Zeile «pfad<TAB>grund», sortiert, ohne Kopfzeile; grund = «angeboten JJJJ-MM-TT»
  bzw. «beantragt JJJJ-MM-TT» (jeweils das jüngste Datum); jeder Pfad nur einmal, «angeboten» gewinnt. Ein Eintrag, der kein Pfad der
  Form (collections|products|blogs|pages)/… ist, wird unverändert mitgeschrieben und als «Form unklar» gezählt.
  Geschrieben wird atomar (Temp-Datei im Zielordner + os.replace). Auf stdout EINE Zeile:
      AUSSCHLUSS: N Pfade (A angeboten seit JJJJ-MM-TT, B nur beantragt[; davon u Form unklar]) → DATEI
  FAIL-CLOSED: fehlt ein Ledger, ist es leer, hat es keine einzige Datenzeile oder auch nur eine unlesbare Zeile → Exit 2 mit Meldung
  (stderr), es wird KEINE Datei geschrieben — eine leere oder halbe Ausschlussliste böte alte Adressen wieder an.

PRÜFEN — liest top10 und reserve aus AUSWAHL.json (Feld url; Format im Kopf von tools/index_runde.py) und bringt jede Adresse auf dieselbe Pfadform:
  Pfad steht in der Liste (top10 oder reserve)   «IM AUSSCHLUSS: pfad (grund)»             Exit 1
  Adresse doppelt (top10 und reserve zusammen)   «DOPPELT: pfad»                           Exit 1
  Datei fehlt/kaputt, top10 leer, Liste leer     «AUSSCHLUSS-PRÜFUNG: unklar (…)»          Exit 2
  sonst                                          «AUSSCHLUSS-PRÜFUNG: ok (n Adressen)»     Exit 0   (n = top10 + reserve)

Mit INDEX_RUNDE_REPO=<ordner> lässt sich das Repo umlenken (wie tools/index_runde.py; der Selbsttest nutzt es).
"""
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote

REPO = os.environ.get("INDEX_RUNDE_REPO") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER_A = os.path.join("dropship", "_gsc_index_angefragt.tsv")
LEDGER_B = os.path.join("dropship", "_index_beantragt.tsv")
TAGE = 14
HOST = re.compile(r"^(?:(?:https?:)?//)?(?:www\.)?luxestyle\.ch(?=[/?#]|$)", re.I)
PFADFORM = re.compile(r"^(?:collections|products|blogs|pages)/\S")


class Abbruch(Exception):
    """Fail-closed: mit dieser Meldung endet der Lauf mit Exit 2, ohne etwas zu schreiben."""


def norm(adresse):
    """Adresse → Pfad ohne führenden Schrägstrich (Fragment, Query, Schema und Host weg, Prozent-Kodierung dekodiert, Schrägstriche am Rand weg).
    Rein, ohne Datei. Dekodiert wird, damit «%F0%9F%8E%81-…», «%f0%9f%8e%81-…» und «🎁-…» (so liefert die Admin-API den Handle) EIN Pfad sind."""
    s = str(adresse or "").strip()
    s = s.split("#", 1)[0]
    s = s.split("?", 1)[0]
    s = unquote(s)
    s = HOST.sub("", s, count=1)
    return s.strip("/")


def tag(text):
    """«JJJJ-MM-TT» → date, alles andere → None (auch 2026-02-30 und die Kopfzeile «datum»)."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(text or "").strip()):
        return None
    try:
        return dt.date.fromisoformat(str(text).strip())
    except ValueError:
        return None


def datenzeilen(pfad, name):
    """Liest ein Ledger → [(tag, spalten)]. Datenzeile = erste Spalte ist ein Datum JJJJ-MM-TT und die zweite ist nicht leer. Übergangen werden nur
    Leerzeilen (auch nur aus Leerraum) und die Kopfzeile (die erste nicht leere Zeile, wenn ihre erste Spalte «datum» heisst). Fail-closed: Datei
    fehlt, ist nicht lesbar, leer, ohne Datenzeile — oder trägt AUCH NUR EINE andere Zeile (kein Tabulator, Datum «19.12.2026» oder «2026/12/19»,
    leere Adresse, zweite Kopfzeile) → Abbruch mit den Zeilennummern. Still übergangen fehlte ihre Adresse in der Liste, und --pruefen sagte «ok»."""
    try:
        with open(pfad, encoding="utf-8") as f:
            roh = f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise Abbruch("Ledger %s fehlt oder ist nicht lesbar (%s: %s)" % (name, type(e).__name__, pfad))
    if not roh.strip():
        raise Abbruch("Ledger %s ist leer (%s)" % (name, pfad))
    zeilen, unlesbar = [], []
    for nr, z in enumerate(roh.split("\n"), 1):
        z = z.rstrip("\r")
        if not z.strip():
            continue
        sp = z.split("\t")
        if not zeilen and not unlesbar and sp[0].strip().lower() == "datum":
            continue                                    # die Kopfzeile: nur als erste nicht leere Zeile
        t = tag(sp[0])
        if t and len(sp) >= 2 and sp[1].strip():
            zeilen.append((t, sp))
        else:
            unlesbar.append((nr, z))
    if unlesbar:
        raise Abbruch("Ledger %s: %d unlesbare Zeile%s (Zeile %s; die erste: «%s») — erwartet «JJJJ-MM-TT<Tab>Adresse<Tab>…»; erst reparieren (%s)"
                      % (name, len(unlesbar), "" if len(unlesbar) == 1 else "n", ", ".join(str(n) for n, _ in unlesbar[:8]) + (" …" if len(unlesbar) > 8 else ""),
                         unlesbar[0][1][:60], pfad))
    if not zeilen:
        raise Abbruch("Ledger %s hat keine einzige Datenzeile (%s)" % (name, pfad))
    return zeilen


def status_a(sp):
    """Status einer Zeile aus Ledger A: die 5. Spalte (so schreibt tools/index_runde.py). Hat eine von Hand geschriebene Zeile nur 3 oder 4
    Spalten, zählt die letzte — die Spalte «seite» (2.) ist nie der Status."""
    if len(sp) >= 5:
        return sp[4]
    return sp[-1] if len(sp) >= 3 else ""


def ist_angeboten(status):
    return status.strip().lower().startswith("angeboten")


def bauen(repo, datum, tage=TAGE):
    """→ (zeilen, zahl). zeilen = sortierte Liste (eintrag, grund); zahl = Zähler für die Zusammenfassung. Liest nur; Abbruch bei fehlendem/leerem Ledger."""
    a = datenzeilen(os.path.join(repo, LEDGER_A), LEDGER_A)
    b = datenzeilen(os.path.join(repo, LEDGER_B), LEDGER_B)
    seit = datum - dt.timedelta(days=tage)
    angeboten, beantragt, unklar = {}, {}, set()

    def eintrag(roh):
        p = norm(roh)
        if PFADFORM.match(p):
            return p
        unklar.add(roh.strip())
        return roh.strip()

    for t, sp in a:
        if seit <= t <= datum and ist_angeboten(status_a(sp)):
            e = eintrag(sp[1])
            angeboten[e] = max(angeboten.get(e, t), t)
    for t, sp in b:
        e = eintrag(sp[1])
        beantragt[e] = max(beantragt.get(e, t), t)
    alle = {e: "beantragt %s" % t.isoformat() for e, t in beantragt.items()}
    alle.update({e: "angeboten %s" % t.isoformat() for e, t in angeboten.items()})   # steht ein Pfad in beiden Quellen, gewinnt «angeboten»
    zahl = {"angeboten": len(angeboten), "beantragt": len(set(beantragt) - set(angeboten)), "unklar": len(unklar), "seit": seit.isoformat()}
    return sorted(alle.items()), zahl


def schreibe_atomar(ziel, text):
    """Temp-Datei im Zielordner, dann os.replace: ein Leser sieht die alte oder die neue Liste, nie eine halbe."""
    ordner = os.path.dirname(os.path.abspath(ziel))
    os.makedirs(ordner, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=ordner, prefix=".index_ausschluss_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o644)
        os.replace(tmp, ziel)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def lauf_bauen(datum_text, ziel, tage_text, repo=None):
    try:
        if not ziel:
            raise Abbruch("--aus DATEI fehlt")
        if datum_text is None:
            datum = dt.datetime.now(dt.timezone.utc).date()
        else:
            datum = tag(datum_text)
            if datum is None:
                raise Abbruch("--datum «%s» ist kein Datum der Form JJJJ-MM-TT" % datum_text)
        try:
            tage = TAGE if tage_text is None else int(tage_text)
        except ValueError:
            raise Abbruch("--tage «%s» ist keine ganze Zahl" % tage_text)
        if tage < 0:
            raise Abbruch("--tage darf nicht negativ sein")
        zeilen, zahl = bauen(repo or REPO, datum, tage)
    except Abbruch as e:
        print("AUSSCHLUSS: ABBRUCH — %s — keine Datei geschrieben" % e, file=sys.stderr)
        return 2
    try:
        schreibe_atomar(ziel, "".join("%s\t%s\n" % z for z in zeilen))
    except OSError as e:
        print("AUSSCHLUSS: ABBRUCH — Zieldatei nicht schreibbar (%s: %s)" % (type(e).__name__, ziel), file=sys.stderr)
        return 2
    unklar = "; davon %d Form unklar" % zahl["unklar"] if zahl["unklar"] else ""
    print("AUSSCHLUSS: %d Pfade (%d angeboten seit %s, %d nur beantragt%s) → %s" % (len(zeilen), zahl["angeboten"], zahl["seit"], zahl["beantragt"], unklar, ziel))
    return 0


def lies_liste(pfad):
    """Ausschlussliste → {pfad: grund}. Fehlt sie oder trägt sie keinen einzigen Pfad → Abbruch (gegen eine leere Liste besteht jede Auswahl)."""
    try:
        with open(pfad, encoding="utf-8") as f:
            roh = f.read()
    except (OSError, UnicodeDecodeError, TypeError):
        raise Abbruch("Ausschlussliste fehlt oder ist nicht lesbar: %s" % pfad)
    liste = {}
    for z in roh.split("\n"):
        sp = z.rstrip("\r").split("\t")
        p = norm(sp[0])
        if p:
            liste.setdefault(p, sp[1].strip() if len(sp) > 1 and sp[1].strip() else "ohne Grund")
    if not liste:
        raise Abbruch("Ausschlussliste ist leer: %s" % pfad)
    return liste


def lies_auswahl(pfad):
    """AUSWAHL.json → (top10, reserve) als Listen von Pfaden. Datei fehlt/kaputt, top10 fehlt oder leer, Eintrag ohne Adresse → Abbruch."""
    try:
        with open(pfad, encoding="utf-8") as f:
            auswahl = json.load(f)
    except (OSError, UnicodeDecodeError, ValueError, TypeError):
        raise Abbruch("Auswahl fehlt oder ist kein lesbares JSON: %s" % pfad)
    if not isinstance(auswahl, dict) or not isinstance(auswahl.get("top10"), list) or not auswahl["top10"]:
        raise Abbruch("Auswahl ohne Einträge in top10: %s" % pfad)
    reserve = auswahl.get("reserve") or []
    if not isinstance(reserve, list):
        raise Abbruch("reserve ist keine Liste: %s" % pfad)

    def pfade(eintraege, feld):
        aus = []
        for i, e in enumerate(eintraege, 1):
            u = e.get("url") if isinstance(e, dict) else e
            p = norm(u) if isinstance(u, str) else ""
            if not p:
                raise Abbruch("%s[%d] hat keine Adresse (Feld url): %s" % (feld, i, pfad))
            aus.append(p)
        return aus
    return pfade(auswahl["top10"], "top10"), pfade(reserve, "reserve")


def pruefen(auswahl_pfad, liste_pfad):
    """→ (exit, zeilen). Rein bis auf das Lesen der zwei Dateien."""
    liste = lies_liste(liste_pfad)
    top, reserve = lies_auswahl(auswahl_pfad)
    befunde, gemeldet = [], set()
    for p in top + reserve:
        if p in liste and p not in gemeldet:
            gemeldet.add(p)
            befunde.append("IM AUSSCHLUSS: %s (%s)" % (p, liste[p]))
    gesehen, doppelt = set(), set()
    for p in [*top, *reserve]:          # auch top10 ↔ Reserve und Reserve ↔ Reserve: sonst verschenkt eine Doppel-Adresse einen Reserveplatz
        if p in gesehen and p not in doppelt:
            doppelt.add(p)
            befunde.append("DOPPELT: %s" % p)
        gesehen.add(p)
    if befunde:
        return 1, befunde + ["AUSSCHLUSS-PRÜFUNG: %d Befund(e) — Auswahl korrigieren, dann erneut prüfen" % len(befunde)]
    return 0, ["AUSSCHLUSS-PRÜFUNG: ok (%d Adressen)" % (len(top) + len(reserve))]


def lauf_pruefen(auswahl_pfad, liste_pfad):
    try:
        if not auswahl_pfad or not liste_pfad:
            raise Abbruch("--pruefen AUSWAHL.json und --liste AUSSCHLUSS.tsv gehören zusammen")
        code, zeilen = pruefen(auswahl_pfad, liste_pfad)
    except Abbruch as e:
        print("AUSSCHLUSS-PRÜFUNG: unklar (%s)" % e)
        return 2
    print("\n".join(zeilen))
    return code


def argumente(argv):
    """→ {option: wert}. Optionen mit Wert als «--name wert» oder «--name=wert»; Unbekanntes → Abbruch."""
    mit_wert, ohne_wert, aus, i = ("--datum", "--aus", "--tage", "--pruefen", "--liste"), ("--selbsttest", "--mutation"), {}, 0
    while i < len(argv):
        name, gleich, wert = argv[i].partition("=")
        if name in mit_wert and gleich:
            aus[name] = wert
            i += 1
        elif name in mit_wert:
            if i + 1 >= len(argv):
                raise Abbruch("%s braucht einen Wert" % name)
            aus[name] = argv[i + 1]
            i += 2
        elif argv[i] in ohne_wert:
            aus[argv[i]] = True
            i += 1
        else:
            raise Abbruch("unbekanntes Argument «%s»" % argv[i])
    return aus


def ausgabe_utf8():
    """Die Zeilen tragen «», → und Umlaute: stdout/stderr schreiben UTF-8, auch wenn die Umgebung ASCII verlangt (sonst bräche der Lauf NACH dem Schreiben ab)."""
    for strom in (sys.stdout, sys.stderr):
        try:
            strom.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    ausgabe_utf8()
    try:
        o = argumente(sys.argv[1:] if argv is None else argv)
    except Abbruch as e:
        print("AUSSCHLUSS: %s — Aufruf siehe Kopf von tools/index_ausschluss.py" % e, file=sys.stderr)
        return 2
    bau, pruef = ("--aus" in o or "--datum" in o or "--tage" in o), ("--pruefen" in o or "--liste" in o)
    if "--selbsttest" in o:
        return selbsttest()
    if "--mutation" in o:
        return mutation()
    if bau and pruef:
        print("AUSSCHLUSS: entweder bauen (--datum/--aus/--tage) oder prüfen (--pruefen/--liste), nicht beides", file=sys.stderr)
        return 2
    if pruef:
        return lauf_pruefen(o.get("--pruefen"), o.get("--liste"))
    if bau:
        return lauf_bauen(o.get("--datum"), o.get("--aus"), o.get("--tage"))
    print(__doc__)
    return 2


# ==== AB HIER NUR SELBSTTEST UND MUTATIONSPROBE (die Mutationsprobe verändert ausschliesslich den Programmcode ÜBER dieser Zeile) ====

KOPF_A = "datum\tseite\tgoogle_stand\tchatgpt_sitzungen_30t\tstatus\n"
KOPF_B = "datum\turl\twer\tstatus\n"
# Stichtag der Fälle: 2026-12-21, Fenster 14 Tage → seit 2026-12-07. Die Erwartungen unten stehen als feste Texte da, nicht als Rechnung.
LEDGER_A_TEST = KOPF_A + "".join(z + "\n" for z in [
    "2026-12-07\tcollections/grenze-drin\tDiscovered - currently not indexed\t\tangeboten (Index-Runde 9)",                       # genau 14 Tage: drin
    "2026-12-06\tcollections/grenze-draussen\tDiscovered - currently not indexed\t\tangeboten (Index-Runde 8)",                   # 15 Tage: draussen
    "2026-12-22\tcollections/zukunft\tURL is unknown to Google\t\tangeboten (Index-Runde 22.12.)",                                # Zukunft: draussen
    "2026-12-21\tcollections/heute\tURL is unknown to Google\t\tangeboten (Index-Runde 21.12.)",                                  # der Stichtag selbst: drin
    "2026-12-15\tcollections/nur-kandidat\tURL is unknown to Google\t\tKandidat (Reserve für die nächste Runde)",                 # Reserve: draussen
    "2026-12-15\tcollections/nur-nachmessung\tDiscovered - currently not indexed\t\tNachmessung nach Runde 11: weiter Discovered → wieder anbietbar",
    "2026-12-15\tcollections/vorher-angeboten\tSubmitted and indexed\t\tgeprüft 15.12. — indexiert, kein Antrag nötig (vorher angeboten)",   # «angeboten» nicht am Anfang
    "2026-12-16\tcollections/gross\tURL is unknown to Google\t\tAngeboten (Index-Runde 16)",                                      # grossgeschrieben: drin
    "2026-12-10\thttps://luxestyle.ch/collections/vier-formen\tURL is unknown to Google\t\tangeboten (Index-Runde 10)",            # vier Schreibweisen, EIN Pfad,
    "2026-12-12\tcollections/vier-formen/\tURL is unknown to Google\t\tangeboten (Index-Runde 12)",                               # jüngstes Datum = 12.12. (weder erste noch letzte Zeile)
    "2026-12-11\thttps://www.luxestyle.ch/collections/vier-formen\tURL is unknown to Google\t\tangeboten (Index-Runde 11)",
    "2026-12-09\t/collections/vier-formen?utm_source=x#abschnitt\tURL is unknown to Google\t\tangeboten (Index-Runde 9)",
    "2026-12-14\trizinus-ratgeber (Artikel)\tDiscovered - currently not indexed\t\tangeboten",                                    # kein Pfad: unverändert, «Form unklar»
    "2026-12-13\tcollections/vier-spalten\tURL is unknown to Google\tangeboten (von Hand, leere Spalte vergessen)",                # 4 Spalten: letzte = Status
    "2026-12-13\tcollections/sechs-spalten\tURL is unknown to Google\t\tangeboten (Index-Runde 13)\tNotiz dahinter",              # 6 Spalten: 5. = Status
    "2026-12-13\tcollections/sechs-kandidat\tURL is unknown to Google\t\tKandidat (Reserve)\tangeboten erst in der nächsten Runde",  # 6 Spalten, 5. = Kandidat: draussen
    "2026-12-13\tangeboten-ohne-status",                                                                                          # 2 Spalten: die Seite ist nie der Status
    "",                                                                                                                           # Leerzeile: wird übergangen
    "   \t ",                                                                                                                     # nur Leerraum: wird übergangen
    "2026-12-17\tcollections/%F0%9F%8E%81-geschenke\tURL is unknown to Google\t\tangeboten (Index-Runde 17)\r",                    # Prozent-Kodierung (gross) + CRLF
    "2026-12-18\thttps://luxestyle.ch/collections/%f0%9f%8e%81-geschenke\tURL is unknown to Google\t\tangeboten (Index-Runde 18)",  # dieselbe Seite, klein kodiert: EIN Pfad
])
LEDGER_B_TEST = KOPF_B + "".join(z + "\n" for z in [
    "2026-06-04\thttps://luxestyle.ch/collections/vor-200-tagen\tBetreiber (GSC «Indexierung beantragen»)\tindexiert 2026-06-05 (inspect_urls)",   # 200 Tage alt: drin
    "2026-12-18\thttps://luxestyle.ch/collections/grenze-drin\tBetreiber (Chat 18.12. «erledigt»)\tIndexierung beantragt (Index-Runde 9)",            # auch in A: «angeboten» gewinnt
    "2026-10-20\thttps://luxestyle.ch/collections/zweimal-beantragt\tBetreiber (GSC «Indexierung beantragen»)\tindexiert 2026-10-21",              # jüngstes Datum = 20.10.,
    "2026-10-13\thttps://luxestyle.ch/collections/zweimal-beantragt/\tvorgeschlagen (Sitzung)\tvorgeschlagen für 14.10. (unknown)",               # steht in der Datei NACH dem jüngeren
    "2026-10-19\thttps://luxestyle.ch/collections/nur-vorgeschlagen\tvorgeschlagen (Sitzung)\tvorgeschlagen für 20.10. (unknown)",                # jeder Status zählt
])
LISTE_SOLL = "".join(z + "\n" for z in [
    "collections/grenze-drin\tangeboten 2026-12-07",
    "collections/gross\tangeboten 2026-12-16",
    "collections/heute\tangeboten 2026-12-21",
    "collections/nur-vorgeschlagen\tbeantragt 2026-10-19",
    "collections/sechs-spalten\tangeboten 2026-12-13",
    "collections/vier-formen\tangeboten 2026-12-12",
    "collections/vier-spalten\tangeboten 2026-12-13",
    "collections/vor-200-tagen\tbeantragt 2026-06-04",
    "collections/zweimal-beantragt\tbeantragt 2026-10-20",
    "collections/\U0001F381-geschenke\tangeboten 2026-12-18",
    "rizinus-ratgeber (Artikel)\tangeboten 2026-12-14",
])


def selbsttest():
    """Alle Bau- und Prüf-Fälle laufen über eine KOPIE dieses Werkzeugs an einem anderen Pfad (Kindprozess), gegen eigene Ledger in einem
    Wegwerf-Ordner (INDEX_RUNDE_REPO). Kein Netz; im Repo wird nichts gelesen und nichts geschrieben."""
    faelle, fehler = [0], []

    def pruefe(name, ist, soll):
        faelle[0] += 1
        if ist != soll:
            fehler.append("%s: %r ≠ %r" % (name, ist, soll))

    # 1) Pfadform — je Schritt ein Fall, in dem NUR er entscheidet
    for name, roh, soll in [
            ("Schema und Host weg", "https://luxestyle.ch/collections/a", "collections/a"),
            ("http statt https", "http://luxestyle.ch/collections/a", "collections/a"),
            ("Host mit www", "https://www.luxestyle.ch/collections/a", "collections/a"),
            ("Host ohne Schema", "luxestyle.ch/collections/a", "collections/a"),
            ("Host gross geschrieben", "HTTPS://LuxeStyle.CH/collections/a", "collections/a"),
            ("Schrägstrich am Ende weg", "collections/a/", "collections/a"),
            ("führender Schrägstrich weg", "/collections/a", "collections/a"),
            ("Query weg", "collections/a?utm_source=x", "collections/a"),
            ("Fragment weg", "collections/a#abschnitt", "collections/a"),
            ("Fragment mit Fragezeichen dahinter", "collections/a#x?y", "collections/a"),
            ("Query direkt am Host", "https://luxestyle.ch?x=1", ""),
            ("fremder Host bleibt stehen", "https://luxestyle.ch.example.com/collections/a", "https://luxestyle.ch.example.com/collections/a"),
            ("Host nur am Anfang", "collections/luxestyle.ch/a", "collections/luxestyle.ch/a"),
            ("Leerraum am Rand", "  collections/a \n", "collections/a"),
            ("kein Pfad bleibt, wie er ist", "rizinus-ratgeber (Artikel)", "rizinus-ratgeber (Artikel)"),
            ("Prozent-Kodierung (gross) wird dekodiert", "collections/%F0%9F%8E%81-geschenke-bis-chf-30", "collections/\U0001F381-geschenke-bis-chf-30"),
            ("Prozent-Kodierung (klein) wird dekodiert", "https://luxestyle.ch/collections/%f0%9f%8e%81-geschenke-bis-chf-30/", "collections/\U0001F381-geschenke-bis-chf-30"),
            ("Klartext bleibt Klartext", "collections/\U0001F381-geschenke-bis-chf-30", "collections/\U0001F381-geschenke-bis-chf-30"),
            ("ein «+» bleibt ein «+» (kein Formular-Leerzeichen)", "collections/a+b", "collections/a+b"),
            ("leer", None, "")]:
        pruefe("norm: " + name, norm(roh), soll)
    pruefe("tag: nur JJJJ-MM-TT", [tag("2026-12-21"), tag("datum"), tag("21.12.2026"), tag("2026-02-30"), tag("20261221"), tag("")],
           [dt.date(2026, 12, 21), None, None, None, None, None])

    with tempfile.TemporaryDirectory(prefix="index_ausschluss_test_") as t:
        repo = os.path.join(t, "repo")
        os.makedirs(os.path.join(repo, "dropship"))
        pa, pb = os.path.join(repo, LEDGER_A), os.path.join(repo, LEDGER_B)
        kopie = os.path.join(t, "anderer_pfad", "werkzeug", "index_ausschluss.py")
        os.makedirs(os.path.dirname(kopie))
        shutil.copyfile(os.path.abspath(__file__), kopie)
        aus = os.path.join(t, "aus")
        os.makedirs(aus)

        def schreibe(pfad, text):
            with open(pfad, "w", encoding="utf-8", newline="") as f:      # newline="": ein «\r» im Testtext bleibt stehen (CRLF-Fall)
                f.write(text)

        def lies(pfad):
            with open(pfad, encoding="utf-8", newline="") as f:
                return f.read()

        def lauf(*argv, repo_env=repo, tz=None, kodierung=None):
            env = {k: v for k, v in os.environ.items() if k not in ("INDEX_RUNDE_REPO", "PYTHONIOENCODING")}
            if repo_env is not None:
                env["INDEX_RUNDE_REPO"] = repo_env
            if tz:
                env["TZ"] = tz
            if kodierung:
                env["PYTHONIOENCODING"] = kodierung
            p = subprocess.run([sys.executable, kopie] + list(argv), capture_output=True, env=env, cwd=t, timeout=120)
            return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")

        schreibe(pa, LEDGER_A_TEST)
        schreibe(pb, LEDGER_B_TEST)

        # 2) Bauen: Fenster, Status, Pfadform, Doppel, Quelle B, Zusammenfassung, atomar
        ziel = os.path.join(aus, "ausschluss.tsv")
        rc, out, err = lauf("--datum", "2026-12-21", "--aus", ziel)
        pruefe("bauen: Exit 0", rc, 0)
        ist = lies(ziel) if os.path.exists(ziel) else "(keine Datei)"
        pruefe("bauen: die Liste ist genau die erwartete (sortiert, ohne Kopfzeile, jeder Pfad einmal)", ist, LISTE_SOLL)
        pfade = [z.split("\t")[0] for z in ist.splitlines()]
        gruende = dict(z.split("\t", 1) for z in ist.splitlines() if "\t" in z)
        pruefe("Fenster: genau 14 Tage alt ist drin", "collections/grenze-drin" in pfade, True)
        pruefe("Fenster: 15 Tage alt ist draussen", "collections/grenze-draussen" in pfade, False)
        pruefe("Fenster: der Stichtag selbst ist drin", "collections/heute" in pfade, True)
        pruefe("Fenster: Zukunftsdatum ist draussen", "collections/zukunft" in pfade, False)
        pruefe("Status: «Kandidat (Reserve …)» ist draussen", "collections/nur-kandidat" in pfade, False)
        pruefe("Status: «Nachmessung … wieder anbietbar» ist draussen", "collections/nur-nachmessung" in pfade, False)
        pruefe("Status: «geprüft … (vorher angeboten)» ist draussen (das Wort steht nicht am Anfang)", "collections/vorher-angeboten" in pfade, False)
        pruefe("Status: «Angeboten» grossgeschrieben ist drin", "collections/gross" in pfade, True)
        pruefe("Pfadform: volle URL, www-URL, Schrägstrich am Ende und ?query#fragment ergeben EINEN Pfad", pfade.count("collections/vier-formen"), 1)
        pruefe("Doppel in A: das jüngste Datum (12.12., weder erste noch letzte Zeile)", gruende.get("collections/vier-formen"), "angeboten 2026-12-12")
        pruefe("Quelle B: vor 200 Tagen beantragt ist drin", gruende.get("collections/vor-200-tagen"), "beantragt 2026-06-04")
        pruefe("Quelle B: jeder Status zählt («vorgeschlagen»)", gruende.get("collections/nur-vorgeschlagen"), "beantragt 2026-10-19")
        pruefe("Doppel in B: das jüngste Datum", gruende.get("collections/zweimal-beantragt"), "beantragt 2026-10-20")
        pruefe("in A und B: «angeboten» gewinnt (auch wenn die Zeile in B jünger ist)", gruende.get("collections/grenze-drin"), "angeboten 2026-12-07")
        pruefe("Form unklar: unverändert mitgeschrieben", gruende.get("rizinus-ratgeber (Artikel)"), "angeboten 2026-12-14")
        pruefe("Spalten: 4-spaltige Zeile, Status in der letzten Spalte → drin", "collections/vier-spalten" in pfade, True)
        pruefe("Spalten: 6-spaltige Zeile, Status in der 5. Spalte → drin", "collections/sechs-spalten" in pfade, True)
        pruefe("Spalten: 6-spaltige Zeile mit «Kandidat» in der 5. Spalte → draussen (die Notiz dahinter zählt nicht)", "collections/sechs-kandidat" in pfade, False)
        pruefe("Spalten: 2-spaltige Zeile → draussen (die Seite ist nie der Status)", "angeboten-ohne-status" in pfade, False)
        pruefe("Leerzeile und Zeile nur aus Leerraum werden übergangen (Exit 0, kein Abbruch)", (rc, err), (0, ""))
        pruefe("Pfadform: Prozent-Kodierung gross/klein ergibt EINEN dekodierten Pfad mit dem jüngsten Datum", (pfade.count("collections/\U0001F381-geschenke"), gruende.get("collections/\U0001F381-geschenke")),
               (1, "angeboten 2026-12-18"))
        pruefe("Zusammenfassung: EINE Zeile mit Zahlen, Stichtag − 14 und Zieldatei", out,
               "AUSSCHLUSS: 11 Pfade (8 angeboten seit 2026-12-07, 3 nur beantragt; davon 1 Form unklar) → %s\n" % ziel)
        pruefe("atomar: im Zielordner liegt nur die Liste (keine Temp-Datei bleibt zurück)", sorted(os.listdir(aus)), ["ausschluss.tsv"])
        pruefe("zweiter Lauf ersetzt die Liste mit demselben Inhalt (idempotent)", (lauf("--datum", "2026-12-21", "--aus", ziel)[0], lies(ziel), sorted(os.listdir(aus))),
               (0, LISTE_SOLL, ["ausschluss.tsv"]))

        za = os.path.join(aus, "ascii.tsv")
        rc, out, err = lauf("--datum", "2026-12-21", "--aus", za, kodierung="ascii")
        pruefe("Umgebung verlangt ASCII (PYTHONIOENCODING): der Lauf endet trotzdem mit Exit 0 und der Zeile in UTF-8", (rc, out),
               (0, "AUSSCHLUSS: 11 Pfade (8 angeboten seit 2026-12-07, 3 nur beantragt; davon 1 Form unklar) → %s\n" % za))
        os.unlink(za)

        # 3) --tage und --datum
        z15 = os.path.join(aus, "tage15.tsv")
        rc, out, err = lauf("--datum", "2026-12-21", "--aus", z15, "--tage", "15")
        pruefe("--tage 15: die 15 Tage alte Zeile ist drin, Zusammenfassung nennt den 06.12.", (rc, "collections/grenze-draussen\tangeboten 2026-12-06\n" in lies(z15), "angeboten seit 2026-12-06" in out), (0, True, True))
        z0 = os.path.join(aus, "tage0.tsv")
        rc, out, err = lauf("--datum=2026-12-21", "--aus=" + z0, "--tage=0")
        pruefe("--tage 0 (Schreibweise --name=wert): aus A nur der Stichtag, B bleibt ganz", (rc, lies(z0)),
               (0, "collections/grenze-drin\tbeantragt 2026-12-18\ncollections/heute\tangeboten 2026-12-21\ncollections/nur-vorgeschlagen\tbeantragt 2026-10-19\n"
                   "collections/vor-200-tagen\tbeantragt 2026-06-04\ncollections/zweimal-beantragt\tbeantragt 2026-10-20\n"))
        zj = os.path.join(aus, "jahreswechsel.tsv")
        rc, out, err = lauf("--datum", "2027-01-04", "--aus", zj)
        pruefe("Jahreswechsel: Stichtag 04.01.2027 → Fenster ab 21.12.2026 (nur «heute» und «zukunft» aus A)", (rc, sorted(z.split("\t")[0] for z in lies(zj).splitlines() if "angeboten" in z), "seit 2026-12-21" in out),
               (0, ["collections/heute", "collections/zukunft"], True))
        for name, argv in [("--datum in falscher Form", ["--datum", "21.12.2026", "--aus", os.path.join(aus, "x1.tsv")]),
                           ("--datum mit unmöglichem Tag", ["--datum", "2026-02-30", "--aus", os.path.join(aus, "x2.tsv")]),
                           ("--tage keine Zahl", ["--datum", "2026-12-21", "--aus", os.path.join(aus, "x3.tsv"), "--tage", "viele"]),
                           ("--tage negativ", ["--datum", "2026-12-21", "--aus", os.path.join(aus, "x4.tsv"), "--tage", "-1"]),
                           ("--aus fehlt", ["--datum", "2026-12-21"]),
                           ("unbekanntes Argument", ["--datum", "2026-12-21", "--aus", os.path.join(aus, "x5.tsv"), "--schreiben"]),
                           ("bauen und prüfen gemischt", ["--datum", "2026-12-21", "--aus", os.path.join(aus, "x6.tsv"), "--liste", ziel])]:
            rc, out, err = lauf(*argv)
            pruefe("%s → Exit 2, nichts auf stdout, keine Datei" % name, (rc, out, [d for d in os.listdir(aus) if d.startswith("x")]), (2, "", []))

        # ohne --datum: das heutige UTC-Datum — auch wenn die Ortszeit des Prozesses schon/noch einen anderen Tag zeigt
        for _versuch in range(2):
            jetzt = dt.datetime.now(dt.timezone.utc)
            heute = jetzt.date()
            repo2 = os.path.join(t, "repo_heute")
            os.makedirs(os.path.join(repo2, "dropship"), exist_ok=True)
            schreibe(os.path.join(repo2, LEDGER_A), KOPF_A + "".join("%s\tcollections/%s\tx\t\tangeboten\n" % ((heute + dt.timedelta(days=d)).isoformat(), n)
                                                                    for d, n in [(0, "heute-utc"), (1, "morgen-utc"), (-14, "vor-14"), (-15, "vor-15")]))
            schreibe(os.path.join(repo2, LEDGER_B), KOPF_B + "2026-10-13\thttps://luxestyle.ch/collections/alt\tBetreiber\tindexiert\n")
            zh = os.path.join(aus, "heute.tsv")
            ortszeit = "LXT12" if jetzt.hour < 12 else "LXT-12"     # POSIX-TZ: 12 h hinter bzw. vor UTC → die Ortszeit zeigt gestern bzw. morgen
            rc, out, err = lauf("--aus", zh, repo_env=repo2, tz=ortszeit)
            if dt.datetime.now(dt.timezone.utc).date() == heute:     # kein Tageswechsel während des Falls
                break
        pruefe("ohne --datum: heutiges UTC-Datum (Ortszeit des Prozesses um 12 h verschoben)", (rc, sorted(z.split("\t")[0] for z in lies(zh).splitlines()), "seit %s" % (heute - dt.timedelta(days=14)).isoformat() in out),
               (0, ["collections/alt", "collections/heute-utc", "collections/vor-14"], True))

        # 4) Fail-closed: fehlendes, leeres, datenloses Ledger → Exit 2, keine Datei, eine vorhandene Liste bleibt unberührt
        schreibe(ziel, "ALTE LISTE\n")
        kaputt = [("Ledger A fehlt", pa, None), ("Ledger B fehlt", pb, None), ("Ledger A leer (0 Bytes)", pa, ""), ("Ledger B nur Leerraum", pb, " \n\n"),
                  ("Ledger A nur Kopfzeile", pa, KOPF_A), ("Ledger B nur Kopfzeile", pb, KOPF_B),
                  ("Ledger A ohne gültiges Datum", pa, KOPF_A + "gestern\tcollections/x\ty\t\tangeboten\n"), ("Ledger B mit leerer Adresse", pb, KOPF_B + "2026-10-13\t \tBetreiber\tindexiert\n"),
                  # EINE unlesbare Zeile neben lauter guten: früher still übergangen (die Adresse fehlte in der Liste, --pruefen sagte «ok») — jetzt Abbruch
                  ("Ledger A mit einer Zeile ohne Tabulator", pa, LEDGER_A_TEST + "collections/a-ohne-tab angeboten\n"),
                  ("Ledger A mit Datum TT.MM.JJJJ", pa, LEDGER_A_TEST + "19.12.2026\tcollections/a-kaputt-datum\tURL is unknown to Google\t\tangeboten (Runde)\n"),
                  ("Ledger A mit Datum JJJJ/MM/TT", pa, LEDGER_A_TEST + "2026/12/19\tcollections/a-kaputt-datum\tURL is unknown to Google\t\tangeboten (Runde)\n"),
                  ("Ledger A mit Zeile ohne Datum («irgendwann»)", pa, LEDGER_A_TEST + "irgendwann\tcollections/kein-datum\tURL is unknown to Google\t\tangeboten\n"),
                  ("Ledger A mit Datenzeile ohne Adresse neben guten Zeilen", pa, LEDGER_A_TEST + "2026-12-19\t\tURL is unknown to Google\t\tangeboten\n"),
                  ("Ledger A mit zweiter Kopfzeile mitten in der Datei", pa, LEDGER_A_TEST + KOPF_A),
                  ("Ledger B mit einer Zeile ohne Tabulator", pb, LEDGER_B_TEST + "https://luxestyle.ch/collections/b-ohne-tab\n"),
                  ("Ledger B mit Datum TT.MM.JJJJ", pb, LEDGER_B_TEST + "19.12.2026\thttps://luxestyle.ch/collections/b-kaputt-datum\tBetreiber\tindexiert\n"),
                  ("Ledger B mit Datenzeile ohne Adresse neben guten Zeilen", pb, LEDGER_B_TEST + "2026-10-13\t \tBetreiber\tindexiert\n")]
        for name, pfad, inhalt in kaputt:
            gut = lies(pfad)
            if inhalt is None:
                os.unlink(pfad)
            else:
                schreibe(pfad, inhalt)
            neu = os.path.join(t, "neu_" + str(faelle[0]), "ausschluss.tsv")
            rc1, out1, err1 = lauf("--datum", "2026-12-21", "--aus", neu)
            rc2, out2, err2 = lauf("--datum", "2026-12-21", "--aus", ziel)
            schreibe(pfad, gut)
            pruefe("%s → Exit 2 mit Meldung, keine Datei und kein Ordner entsteht" % name, (rc1, out1, "ABBRUCH" in err1 and "keine Datei geschrieben" in err1, os.path.exists(os.path.dirname(neu))), (2, "", True, False))
            pruefe("%s → eine vorhandene Liste bleibt unberührt, keine Temp-Datei" % name, (rc2, lies(ziel), [d for d in os.listdir(aus) if d.endswith(".tmp")]), (2, "ALTE LISTE\n", []))
        pruefe("nach den Fehlfällen baut derselbe Aufruf wieder die volle Liste", (lauf("--datum", "2026-12-21", "--aus", ziel)[0], lies(ziel)), (0, LISTE_SOLL))

        # die Meldung nennt die unlesbaren Zeilen (Nummer in der Datei, Kopf- und Leerzeilen mitgezählt) und den Anfang der ersten
        gut = lies(pa)
        schreibe(pa, KOPF_A + "2026-12-20\tcollections/gut-1\tx\t\tangeboten (R)\n\n19.12.2026\tcollections/kaputt-1\tx\t\tangeboten (R)\n"
                 "2026-12-20\tcollections/gut-2\tx\t\tangeboten (R)\nohne tab\n")
        rc, out, err = lauf("--datum", "2026-12-21", "--aus", os.path.join(t, "zeilen", "a.tsv"))
        schreibe(pa, gut)
        pruefe("unlesbare Zeilen: Exit 2, die Meldung nennt Ledger, Zahl, Zeilennummern 4 und 6 und den Anfang der ersten",
               (rc, out, LEDGER_A in err, "2 unlesbare Zeilen (Zeile 4, 6" in err, "«19.12.2026" in err, os.path.exists(os.path.join(t, "zeilen"))), (2, "", True, True, True, False))

        # 5) Kopie ohne Umlenkung: sie sucht die Ledger neben SICH (anderer Pfad), nicht im echten Repo
        rc, out, err = lauf("--datum", "2026-12-21", "--aus", os.path.join(t, "ohne_umlenkung", "a.tsv"), repo_env=None)
        pruefe("Kopie ohne INDEX_RUNDE_REPO: Exit 2, die Meldung nennt den Pfad neben der Kopie, nichts geschrieben",
               (rc, os.path.join(t, "anderer_pfad", LEDGER_A) in err, os.path.exists(os.path.join(t, "ohne_umlenkung"))), (2, True, False))
        rc, out, err = lauf("--datum", "2026-12-21", "--aus", os.path.join(t, "leere_umlenkung", "a.tsv"), repo_env="")
        pruefe("leeres INDEX_RUNDE_REPO zählt wie nicht gesetzt", (rc, os.path.join(t, "anderer_pfad", LEDGER_A) in err), (2, True))

        # 6) Prüfen
        def auswahl(name, top, reserve=None, roh=None):
            p = os.path.join(t, name)
            schreibe(p, roh if roh is not None else json.dumps({"top10": top, "reserve": reserve or [], "verworfen": []}, ensure_ascii=False))
            return p

        def e(pfad):
            return {"url": "https://luxestyle.ch/" + pfad, "link": "https://search.google.com/search-console/inspect?resource_id=x&id=y", "label": pfad}

        rc, out, err = lauf("--pruefen", auswahl("gut.json", [e("collections/neu-1"), e("blogs/ratgeber/neu-2")], [e("products/neu-3")]), "--liste", ziel)
        pruefe("prüfen: kein Treffer → Exit 0 und genau die ok-Zeile mit der Zahl der Adressen (top10 + reserve)", (rc, out), (0, "AUSSCHLUSS-PRÜFUNG: ok (3 Adressen)\n"))
        rc, out, err = lauf("--pruefen", auswahl("treffer.json", [e("collections/neu-1"), {"url": "https://www.luxestyle.ch/collections/vier-formen/?x=1#y"}]), "--liste", ziel)
        pruefe("prüfen: Treffer in top10 (andere Schreibweise derselben Adresse) → Exit 1 mit Pfad und Grund", (rc, out.splitlines()[:1]), (1, ["IM AUSSCHLUSS: collections/vier-formen (angeboten 2026-12-12)"]))
        rc, out, err = lauf("--pruefen", auswahl("treffer_reserve.json", [e("collections/neu-1")], [e("collections/vor-200-tagen")]), "--liste", ziel)
        pruefe("prüfen: Treffer NUR in der Reserve → Exit 1", (rc, out.splitlines()[:1]), (1, ["IM AUSSCHLUSS: collections/vor-200-tagen (beantragt 2026-06-04)"]))
        rc, out, err = lauf("--pruefen", auswahl("treffer_text.json", [e("collections/neu-1")], ["https://luxestyle.ch/collections/heute"]), "--liste", ziel)
        pruefe("prüfen: Reserve als blosse Adressen (Text statt Objekt) wird gelesen", (rc, out.splitlines()[:1]), (1, ["IM AUSSCHLUSS: collections/heute (angeboten 2026-12-21)"]))
        rc, out, err = lauf("--pruefen", auswahl("doppelt.json", [e("collections/neu-1"), e("collections/neu-2"), {"url": "http://www.luxestyle.ch/collections/neu-1/"}]), "--liste", ziel)
        pruefe("prüfen: doppelte Adresse in top10 (zwei Schreibweisen) → Exit 1 «DOPPELT»", (rc, out.splitlines()[:1]), (1, ["DOPPELT: collections/neu-1"]))
        rc, out, err = lauf("--pruefen", auswahl("unklar_form.json", [{"url": "rizinus-ratgeber (Artikel)"}]), "--liste", ziel)
        pruefe("prüfen: auch ein Eintrag «Form unklar» der Liste wird getroffen", (rc, out.splitlines()[:1]), (1, ["IM AUSSCHLUSS: rizinus-ratgeber (Artikel) (angeboten 2026-12-14)"]))
        rc, out, err = lauf("--pruefen", auswahl("doppelt_reserve.json", [e("collections/neu-1"), e("collections/neu-2")], [e("collections/neu-3"), {"url": "https://luxestyle.ch/collections/neu-1/"}]), "--liste", ziel)
        pruefe("prüfen: dieselbe Adresse in top10 UND in der Reserve → Exit 1 «DOPPELT» (sonst verschenkt sie einen Reserveplatz)", (rc, out.splitlines()[:1]), (1, ["DOPPELT: collections/neu-1"]))
        rc, out, err = lauf("--pruefen", auswahl("doppelt_nur_reserve.json", [e("collections/neu-1")], [e("collections/neu-3"), e("collections/neu-3")]), "--liste", ziel)
        pruefe("prüfen: dieselbe Adresse zweimal in der Reserve → Exit 1 «DOPPELT»", (rc, out.splitlines()[:1]), (1, ["DOPPELT: collections/neu-3"]))
        rc, out, err = lauf("--pruefen", auswahl("prozent.json", [e("collections/neu-1"), {"url": "https://luxestyle.ch/collections/%F0%9F%8E%81-geschenke"}]), "--liste", ziel)
        pruefe("prüfen: prozent-kodierte Adresse trifft den Eintrag der Liste (dekodierte Pfadform)", (rc, out.splitlines()[:1]), (1, ["IM AUSSCHLUSS: collections/\U0001F381-geschenke (angeboten 2026-12-18)"]))
        rc, out, err = lauf("--pruefen", auswahl("prozent_doppelt.json", [{"url": "https://luxestyle.ch/collections/%F0%9F%8E%81-neu"}, {"url": "https://luxestyle.ch/collections/\U0001F381-neu"}]), "--liste", ziel)
        pruefe("prüfen: Prozent-Kodierung und Klartext derselben Seite sind EINE Adresse → «DOPPELT»", (rc, out.splitlines()[:1]), (1, ["DOPPELT: collections/\U0001F381-neu"]))
        leer = os.path.join(t, "leer.tsv")
        schreibe(leer, "\n\n")
        gut = os.path.join(t, "gut.json")
        for name, argv in [("Auswahl fehlt", ["--pruefen", os.path.join(t, "gibt_es_nicht.json"), "--liste", ziel]),
                           ("Auswahl ist kein JSON", ["--pruefen", auswahl("kaputt.json", [], roh="{top10: ["), "--liste", ziel]),
                           ("Auswahl ohne top10", ["--pruefen", auswahl("ohne_top.json", [], roh='{"reserve": []}'), "--liste", ziel]),
                           ("top10 leer", ["--pruefen", auswahl("top_leer.json", []), "--liste", ziel]),
                           ("Eintrag ohne url", ["--pruefen", auswahl("ohne_url.json", [{"label": "x"}]), "--liste", ziel]),
                           ("Liste fehlt", ["--pruefen", gut, "--liste", os.path.join(t, "gibt_es_nicht.tsv")]),
                           ("Liste leer", ["--pruefen", gut, "--liste", leer]),
                           ("--liste fehlt", ["--pruefen", gut])]:
            rc, out, err = lauf(*argv)
            pruefe("prüfen: %s → Exit 2 «unklar», nie «ok»" % name, (rc, out.startswith("AUSSCHLUSS-PRÜFUNG: unklar ("), "ok (" in out), (2, True, False))

        # 7) Das Werkzeug liest die Ledger nur
        pruefe("die Ledger sind nach allen Läufen unverändert", (lies(pa), lies(pb)), (LEDGER_A_TEST, LEDGER_B_TEST))

    if fehler:
        print("FEHLER (%d von %d Fällen):\n  %s" % (len(fehler), faelle[0], "\n  ".join(fehler)))
        return 1
    print("ALLES OK (%d Fälle)" % faelle[0])
    return 0


MARKE = "\n# ==== AB HIER NUR SELBSTTEST UND MUTATIONSPROBE"
MUTATIONEN = [   # (Name, Muster, Ersatz) — das Muster muss genau 1× im Programmcode über der Marke stehen
    ("Fenster: genau 14 Tage alt fällt heraus", "if seit <= t <= datum and", "if seit < t <= datum and"),
    ("Fenster: keine untere Grenze (alles Alte zählt)", "if seit <= t <= datum and", "if t <= datum and"),
    ("Fenster: der Stichtag selbst fällt heraus", "if seit <= t <= datum and", "if seit <= t < datum and"),
    ("Fenster: Zukunftsdatum zählt", "if seit <= t <= datum and", "if seit <= t and"),
    ("--tage wird nicht benutzt (immer 14)", "seit = datum - dt.timedelta(days=tage)", "seit = datum - dt.timedelta(days=TAGE)"),
    ("Status: «angeboten» irgendwo im Text genügt", 'return status.strip().lower().startswith("angeboten")', 'return "angeboten" in status.strip().lower()'),
    ("Status: Gross/Klein wird unterschieden", 'return status.strip().lower().startswith("angeboten")', 'return status.strip().startswith("angeboten")'),
    ("Status: «Kandidat» zählt auch", 'return status.strip().lower().startswith("angeboten")', 'return status.strip().lower().startswith(("angeboten", "kandidat"))'),
    ("Status: jede Zeile im Fenster zählt", 'return status.strip().lower().startswith("angeboten")', "return True"),
    ("Spalten: immer die letzte Spalte", "    if len(sp) >= 5:\n        return sp[4]\n", "    if len(sp) >= 99:\n        return sp[4]\n"),
    ("Spalten: kurze Zeilen haben keinen Status", 'return sp[-1] if len(sp) >= 3 else ""', 'return ""'),
    ("Spalten: auch die Seite kann der Status sein", 'return sp[-1] if len(sp) >= 3 else ""', 'return sp[-1] if len(sp) >= 2 else ""'),
    ("Pfadform: Fragment bleibt", '    s = s.split("#", 1)[0]\n', ""),
    ("Pfadform: Query bleibt", '    s = s.split("?", 1)[0]\n', ""),
    ("Pfadform: Host bleibt", '    s = HOST.sub("", s, count=1)\n', ""),
    ("Pfadform: www-Host wird nicht erkannt", r"(?:www\.)?luxestyle\.ch", r"luxestyle\.ch"),
    ("Pfadform: Host ohne Schema wird nicht erkannt", r"^(?:(?:https?:)?//)?(?:www\.)?", r"^(?:https?:)//(?:www\.)?"),
    ("Pfadform: Host-Erkennung unterscheidet Gross/Klein", "(?=[/?#]|$)\", re.I)", "(?=[/?#]|$)\")"),
    ("Pfadform: Host endet nicht an der Grenze (luxestyle.ch.example.com)", "luxestyle\\.ch(?=[/?#]|$)", "luxestyle\\.ch"),
    ("Pfadform: Schrägstrich am Ende bleibt", '    return s.strip("/")\n', '    return s.lstrip("/")\n'),
    ("Pfadform: führender Schrägstrich bleibt", '    return s.strip("/")\n', '    return s.rstrip("/")\n'),
    ("Doppel in A: ältestes statt jüngstes Datum", "angeboten[e] = max(angeboten.get(e, t), t)", "angeboten[e] = min(angeboten.get(e, t), t)"),
    ("Doppel in A: die letzte Zeile gewinnt", "angeboten[e] = max(angeboten.get(e, t), t)", "angeboten[e] = t"),
    ("Doppel in B: ältestes statt jüngstes Datum", "beantragt[e] = max(beantragt.get(e, t), t)", "beantragt[e] = min(beantragt.get(e, t), t)"),
    ("Quelle B: nur das 14-Tage-Fenster", "    for t, sp in b:\n        e = eintrag(sp[1])\n", "    for t, sp in b:\n        if not seit <= t <= datum:\n            continue\n        e = eintrag(sp[1])\n"),
    ("Quelle B wird nicht gelesen", "    for t, sp in b:\n", "    for t, sp in []:\n"),
    ("in A und B: «beantragt» gewinnt", '    alle = {e: "beantragt %s" % t.isoformat() for e, t in beantragt.items()}\n    alle.update({e: "angeboten %s" % t.isoformat() for e, t in angeboten.items()})',
     '    alle = {e: "angeboten %s" % t.isoformat() for e, t in angeboten.items()}\n    alle.update({e: "beantragt %s" % t.isoformat() for e, t in beantragt.items()})'),
    ("Form unklar: der Eintrag wird nicht mitgeschrieben", "        unklar.add(roh.strip())\n        return roh.strip()\n", "        unklar.add(roh.strip())\n        return \"\"\n"),
    ("Form unklar: wird nicht gezählt", '"unklar": len(unklar),', '"unklar": 0,'),
    ("Form unklar: wird als Pfad zurechtgestutzt", "        unklar.add(roh.strip())\n        return roh.strip()\n", "        unklar.add(roh.strip())\n        return p.split(' ')[0]\n"),
    ("Fail-closed: fehlendes Ledger gilt als leer", '        raise Abbruch("Ledger %s fehlt oder ist nicht lesbar (%s: %s)" % (name, type(e).__name__, pfad))', "        return []"),
    ("Fail-closed: leeres Ledger läuft durch", '        raise Abbruch("Ledger %s ist leer (%s)" % (name, pfad))', "        return []"),
    ("Fail-closed: Ledger ohne Datenzeile läuft durch", '        raise Abbruch("Ledger %s hat keine einzige Datenzeile (%s)" % (name, pfad))', "        pass"),
    ("Datenzeile: leere Adresse zählt als Zeile", "if t and len(sp) >= 2 and sp[1].strip():", "if t and len(sp) >= 2:"),
    ("unlesbare Zeilen werden still übergangen (Befund 21.12.: Exit 0, die Adresse fehlte)", "    if unlesbar:\n        raise Abbruch(", "    if False:\n        raise Abbruch("),
    ("Leerzeilen gelten als unlesbar", "        if not z.strip():\n            continue\n", ""),
    ("jede Zeile mit «datum» vorn gilt als Kopfzeile (auch mitten in der Datei)", "        if not zeilen and not unlesbar and sp[0].strip().lower() == \"datum\":", "        if sp[0].strip().lower() == \"datum\":"),
    ("Meldung ohne Zeilennummern", '", ".join(str(n) for n, _ in unlesbar[:8])', '"?"'),
    ("Pfadform: Prozent-Kodierung bleibt", "    s = unquote(s)\n", ""),
    ("prüfen: Doppel nur innerhalb von top10 gesucht", "    for p in [*top, *reserve]:", "    for p in top:"),
    ("atomar: die Temp-Datei bleibt liegen", "        os.replace(tmp, ziel)\n", "        shutil.copyfile(tmp, ziel)\n"),
    ("Ausgabe in der Kodierung der Umgebung (ASCII bricht ab)", "    ausgabe_utf8()\n    try:\n        o = argumente(", "    try:\n        o = argumente("),
    ("ohne --datum: ein festes Datum", "datum = dt.datetime.now(dt.timezone.utc).date()", "datum = dt.date(2020, 1, 1)"),
    ("ohne --datum: Ortszeit statt UTC", "datum = dt.datetime.now(dt.timezone.utc).date()", "datum = dt.datetime.now().date()"),
    ("ungültiges --datum fällt still auf heute zurück", '                raise Abbruch("--datum «%s» ist kein Datum der Form JJJJ-MM-TT" % datum_text)', "                datum = dt.datetime.now(dt.timezone.utc).date()"),
    ("negatives --tage läuft durch", '            raise Abbruch("--tage darf nicht negativ sein")', "            pass"),
    ("Repo fest verdrahtet (Umlenkung wird ignoriert)", 'REPO = os.environ.get("INDEX_RUNDE_REPO") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))',
     'REPO = "/home/user/aban-news-landing"'),
    ("leeres INDEX_RUNDE_REPO wird wörtlich genommen", 'REPO = os.environ.get("INDEX_RUNDE_REPO") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))',
     'REPO = os.environ.get("INDEX_RUNDE_REPO", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))'),
    ("prüfen: die Reserve wird nicht geprüft", "    for p in top + reserve:\n", "    for p in top:\n"),
    ("prüfen: ein Treffer bleibt Exit 0", '        return 1, befunde + ["AUSSCHLUSS-PRÜFUNG:', '        return 0, befunde + ["AUSSCHLUSS-PRÜFUNG:'),
    ("prüfen: die ok-Zeile zählt die Reserve nicht mit", '"AUSSCHLUSS-PRÜFUNG: ok (%d Adressen)" % (len(top) + len(reserve))', '"AUSSCHLUSS-PRÜFUNG: ok (%d Adressen)" % len(top)'),
    ("prüfen: Doppel in top10 wird nicht erkannt", "        if p in gesehen and p not in doppelt:\n", "        if False:\n"),
    ("prüfen: Adressen der Auswahl werden nicht auf die Pfadform gebracht", '            p = norm(u) if isinstance(u, str) else ""', '            p = u if isinstance(u, str) else ""'),
    ("prüfen: leere Liste gilt als Liste", '        raise Abbruch("Ausschlussliste ist leer: %s" % pfad)', "        pass"),
    ("prüfen: fehlende Liste gilt als leer", '        raise Abbruch("Ausschlussliste fehlt oder ist nicht lesbar: %s" % pfad)', '        roh = "x\\ty\\n"'),
    ("prüfen: leeres top10 gilt als bestanden", 'not isinstance(auswahl.get("top10"), list) or not auswahl["top10"]:', 'not isinstance(auswahl.get("top10"), list):'),
    ("prüfen: Eintrag ohne Adresse wird übergangen", '                raise Abbruch("%s[%d] hat keine Adresse (Feld url): %s" % (feld, i, pfad))', "                continue"),
    ("prüfen: kaputte Datei endet mit Exit 1 statt 2", '        print("AUSSCHLUSS-PRÜFUNG: unklar (%s)" % e)\n        return 2\n', '        print("AUSSCHLUSS-PRÜFUNG: unklar (%s)" % e)\n        return 1\n'),
]


def mutation():
    """Mutationsprobe: je Eintrag eine Kopie an einem anderen Pfad, in der genau EINE Schutzbedingung ausgebaut ist; ihr Selbsttest muss fallen.
    Die unveränderte Kopie muss bestehen, sonst zählt kein «erkannt». Schreibt nur in einen Wegwerf-Ordner."""
    if os.environ.get("INDEX_AUSSCHLUSS_MUTATION"):
        print("MUTATIONSPROBE ABGELEHNT: verschachtelter Aufruf — nichts gestartet")
        return 2
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    if quelle.count(MARKE) != 1:
        print("MUTATIONSPROBE ROT: die Marke zwischen Programm und Selbsttest steht nicht genau 1× in der Datei")
        return 1
    programm, rest = quelle.split(MARKE)
    erkannt, ueber = 0, []
    env = dict(os.environ, INDEX_AUSSCHLUSS_MUTATION="1")
    env.pop("INDEX_RUNDE_REPO", None)

    def selbsttest_von(pfad):
        try:
            return subprocess.run([sys.executable, pfad, "--selbsttest"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, timeout=300).returncode
        except subprocess.TimeoutExpired:
            return 124

    with tempfile.TemporaryDirectory(prefix="index_ausschluss_mut_") as td:
        kontrolle = os.path.join(td, "kontrolle", "index_ausschluss.py")
        os.makedirs(os.path.dirname(kontrolle))
        open(kontrolle, "w", encoding="utf-8").write(quelle)
        if selbsttest_von(kontrolle) != 0:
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
            kopie = os.path.join(td, "mutant_%02d" % i, "index_ausschluss.py")
            os.makedirs(os.path.dirname(kopie))
            open(kopie, "w", encoding="utf-8").write(mutiert)
            if selbsttest_von(kopie) != 0:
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
