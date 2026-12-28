#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tabellen_vorziehen_2112.py — Inhalt, den das Live-Theme in der Produktbeschreibung verschluckt, vor den Detailblock ziehen (21.12.2026).

ANLASS: Codex R510/R511 (dropship/codex-social/antwort/CODEX-LUXESTYLE-20261221.md, «Offen · Grössentabelle verschwindet im Theme»):
bei «Trail» stand die Grössentabelle IN <div class="ls-produktdetails">. Das Live-Theme nimmt diesen Block zur LAUFZEIT aus der
Beschreibung (custom-liquid «lux_beschreibung») und zeigt in «lux_spezifikationen» nur die <li>-Zeilen mit </strong>; Tabelle und
Grössenhinweis fehlten für Kundinnen (das JSON-LD zeigte sie noch). Codex hat nur Trail von Hand behoben.

THEME-BEDINGUNG (MAIN 214565814663, Vorlagen product / product.lxszene / product.viele-varianten, gelesen 21.12. 17:30 UTC; KEINE Bedingung
nach Tag, Typ oder Kategorie): nacheinander wird aus product.description ausgeschnitten
  1 '<h4>Details</h4>' bis zum ERSTEN '</ul>' danach (gedacht für die Fortura-Liste)
  2 '<h4>Warum bei LuxeStyle kaufen?</h4>' bis zum ersten '</ul>'   3 '<p class="ls-liefer"' … '</p>'
  4 '<div style="background:#f7faf7' … '</div>'                       5 '<p>Gratis-Versand ab CHF 50 ·' … '</p>'
  6–8 '<div class="ls-produktdetails|ls-feed-details|gmc-details">' bis zum ERSTEN '</div>' danach
Massgeblich ist das LETZTE Vorkommen des Markers (Liquid split…last = Ruby String#split, hintere Leerfelder fallen weg). lux_spezifikationen
holt aus 1 und 6–8 nur Stücke '<li>' mit '</strong>' als Tabellenzeile. Tabellen, Absätze und Listenpunkte ohne </strong> verschwinden.
Prüfsummen der beiden Blöcke (md5 von settings.custom_liquid) stehen in THEME_MD5; weichen sie ab, schreibt dieses Werkzeug nicht.

GEMESSEN 21.12. (Export 16:36, 67'386 Produkte, Messer-Lauf + dieses Werkzeug): 579 Produkte mit <table>, verschluckt 0 (229 liegen NACH dem
schliessenden </div> des Blocks und bleiben sichtbar). Echter Verlust nur bei 2 Produkten, beide Absätze: Armbanduhr 0ba651 (Regel 1 greift auf
eine Nicht-Fortura-Überschrift «Details» vor zwei Absätzen und schneidet bis ins </ul> des ls-produktdetails-Blocks), Keramiktasse 632400
(Absatz im ls-produktdetails-Block). Harmlos: 10 Fortura-Kostüme (Vertrauensliste), 71 gmc-Überschriften «Produktdetails».

REGEL (Plan B des Messers: Produkttext ändern, nicht das Theme — die Schnitte gelten für 34'082 Produkte, betroffen sind 2):
  · Fortura-Fehlgriff (Bereich aus Regel 1, '<h4>Details</h4>' steht NICHT direkt vor <ul>): genau diese Überschrift → '<h4>Weitere Details</h4>'.
  · sonst VORZIEHEN: die verschluckten <table>/<p> eines Bereichs (dazu eine Überschrift direkt vor einer Tabelle, ausser der allgemeinen
    Bereichsüberschrift) in Originalreihenfolge VOR den Marker des Bereichs setzen. Mit Tabelle als <div class="ls-masstabelle">…</div>
    <!--/ls-masstabelle--> (Lage und Marker wie automation/masstabelle_schreiben.py, OHNE dessen Standardfussnote); Zellen durch
    Zeilenumbrüche getrennt (sonst verkettet Shopifys JSON-LD die Zahlen, Codex R510). Ohne Tabelle nur die Absätze, ohne Hülle.
  · Nie automatisch («von Hand»): Listenpunkte ohne </strong>, freier Text, eine Tabelle bei schon vorhandener ls-masstabelle.
  · Jeder Plan wird vor dem Schreiben gegen den Nachbau geprüft: 0 Verlust danach, Spezifikationszeilen unverändert, jeder verschluckte Text
    sichtbar, jeder vorher sichtbare Text weiter sichtbar, übriger Text bytegleich (Diff = nur die verschobenen Bausteine bzw. die Überschrift).

MODI
  python3 automation/tabellen_vorziehen_2112.py                       Trockenlauf (Standard): Bestand aus dem Export, Kandidaten LIVE gelesen, Plan + Diff
  SCHARF=1 PROBE=5 python3 automation/tabellen_vorziehen_2112.py      Kanarie (höchstens 5); ohne PROBE alle; HANDLES=a,b grenzt auf Handles ein
  python3 automation/tabellen_vorziehen_2112.py --zurueck [datei]     Rückweg (Trockenlauf; mit SCHARF=1 schreibend) aus dropship/tabellen-2112/sicherung_<lauf>.jsonl —
                                                                      nur wo live noch unser Stand steht
  python3 automation/tabellen_vorziehen_2112.py --pruefen             Wächter (tools/taegliche_pruefungen.py «TABELLEN-SICHTBAR»): ⚠️ + Exit 2 bei Verlust in einem
                                                                      aktiven Produkt (auch Neuimporte) oder geändertem Theme-Block, Exit 3 = unklar; schreibt nie
  python3 automation/tabellen_vorziehen_2112.py --selbsttest          Köder + Gegenproben (kein Netz) und Mutationsprobe (Kopien an anderem Pfad)
Umgebung: TABELLEN_EXPORT=<jsonl mit descriptionHtml> (statt eigenem Bulk-Export), TABELLEN_EXPORT_ALTER_H (20), TABELLEN_ORDNER, TABELLEN_SPERRE.

SCHREIBWEG: Theme-Prüfsumme muss stimmen → Sperre /tmp/lock_produkttext.lock (EIN Schloss für alle Schreiber auf descriptionHtml) → live lesen → planen →
prüfen → Sicherung (fsync, VOR der Mutation) → productUpdate(product:{id, descriptionHtml}) — NIE ein seo-Feld (SEOInput ersetzt beide Felder, Codex R511) →
Antwort UND frischer Lesestand müssen dem Plan entsprechen. FR-Übersetzung wird nur gesichert, nie geschrieben (FR-Seiten stehen laut Codex auf noindex;
FR trägt den alten Aufbau weiter, die deutsche Änderung markiert sie als veraltet). gql über automation/kaufwille_zeile.gql (Eimer-Etikette).
"""
import difflib
import fcntl
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

ORDNER = os.environ.get("TABELLEN_ORDNER") or os.path.join(REPO, "dropship", "tabellen-2112")
EXPORT = "/tmp/tabellen_sichtbar_export.jsonl"
EXPORT_MAX_ALTER = float(os.environ.get("TABELLEN_EXPORT_ALTER_H", "20")) * 3600
SPERRE = os.environ.get("TABELLEN_SPERRE", "/tmp/lock_produkttext.lock")

THEME_VORLAGEN = ("templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json")
THEME_MD5 = {"lux_beschreibung": "154a0252eb965666019009b845ebc688", "lux_spezifikationen": "6e46cc7c9b9d65fb62f45b1a14ac0a75"}   # seit 28.12.2026 (theme_faktenblock_2812.py): Rahmen mit Tabelle oder «Deine Vorteile» wird neutral
VORLAGEN_SUFFIX = ("", "lxszene", "viele-varianten")   # templateSuffix der Produkte, für die der Nachbau gilt (leer/None = product.json)

DETAILS = "<h4>Details</h4>"
WARUM = "<h4>Warum bei LuxeStyle kaufen?</h4>"
NEUE_UEBERSCHRIFT = "<h4>Weitere Details</h4>"
KLASSEN = ("ls-produktdetails", "ls-feed-details", "gmc-details")
SCHNITTE = ([("details_h4", DETAILS, "</ul>"), ("warum", WARUM, "</ul>"), ("liefer", '<p class="ls-liefer"', "</p>"),
             ("trust", '<div style="background:#f7faf7', "</div>"), ("gratis", "<p>Gratis-Versand ab CHF 50 ·", "</p>")]
            + [(k, '<div class="%s">' % k, "</div>") for k in KLASSEN])
MARKER = {r: s for r, s, _ in SCHNITTE}
ABSICHT = ("liefer", "trust", "gratis")                 # was diese Schnitte nehmen, nimmt das Theme mit Absicht (Lieferzeile, Vertrauenskasten, Gratis-Zeile)
VERSAND_SCHLUESSEL = ("versand", "lieferzeit", "lieferung")
ECHT = ("tabelle", "absatz", "liste", "text")           # Gründe, die ein echter Verlust sind
BEREICHS_UEBERSCHRIFT = re.compile(r"(?i)^\s*(produkt\s*details|details|technische\s+daten|spezifikation(en)?|merkmale)\s*:?\s*$")
MASSTABELLE_AUF = '<div class="ls-masstabelle">'
MASSTABELLE_ZU = "</div><!--/ls-masstabelle-->"


# ── Nachbau des Live-Themes ─────────────────────────────────────────────────────────────────────────────────────────
def rsplit(s, pat):
    """Liquid split = Ruby String#split mit Zeichenkette: hintere Leerfelder fallen weg (vordere bleiben)."""
    teile = s.split(pat)
    while teile and teile[-1] == "":
        teile.pop()
    return teile


def _erstes(liste):
    return liste[0] if liste else ""


def _letztes(liste):
    return liste[-1] if liste else ""


def schnitt(d, start, ende):
    """Ein Schnitt aus lux_beschreibung: if d contains start → rest = split(start)|last, inner = split(rest, ende)|first, cut = start+inner+ende,
    remove_first: cut (= ERSTES Vorkommen von cut). → (Lage, Länge) des entfernten Stücks im aktuellen Text oder None."""
    if start not in d:
        return None
    rest = _letztes(rsplit(d, start))
    inner = _erstes(rsplit(rest, ende))
    cut = start + inner + ende
    p = d.find(cut)
    return (p, len(cut)) if p >= 0 else None


def rahmen_neutral(d):
    """LX-VORTEILE-2612 / LX-TABELLE-2812: Steht im (letzten) Rahmen ls-produktdetails eine Tabelle oder «Deine Vorteile», macht das Theme ALLE diese Rahmen neutral — nichts wird geschnitten."""
    m = '<div class="ls-produktdetails">'
    innen = _erstes(rsplit(_letztes(rsplit(d or "", m)), "</div>")) if m in (d or "") else ""
    return "Vorteile</h3>" in innen or "<table" in innen


def klassen_fuer(d):
    return tuple(k for k in KLASSEN if not (k == "ls-produktdetails" and rahmen_neutral(d)))


def schnitte_mit_lage(d):
    """Die acht Schnitte nacheinander, mit Buchführung, welches ORIGINAL-Zeichen welche Regel entfernt. → (sichtbarer Text, {index: regel})."""
    cur, idx, weg = d or "", list(range(len(d or ""))), {}
    fuer = klassen_fuer(d)
    for regel, start, ende in SCHNITTE:
        if regel in KLASSEN and regel not in fuer:
            continue
        s = schnitt(cur, start, ende)
        if s:
            p, n = s
            for k in idx[p:p + n]:
                weg[k] = regel
            cur, idx = cur[:p] + cur[p + n:], idx[:p] + idx[p + n:]
    return cur, weg


def lux_beschreibung(d):
    """Sichtbare Beschreibung nach den acht Schnitten (in der Reihenfolge des Themes)."""
    return schnitte_mit_lage(d)[0]


_STRIP_BLOECKE = re.compile(r"<script.*?</script>|<!--.*?-->|<style.*?</style>", re.S)   # Liquid strip_html (Gross-/Kleinschreibung wie Liquid)
_STRIP_TAGS = re.compile(r"<.*?>", re.S)


def strip_html(s):
    return _STRIP_TAGS.sub("", _STRIP_BLOECKE.sub("", s or ""))


def spezi_listen(d):
    """Der String «listen» aus lux_spezifikationen (aus dem ORIGINAL, nicht nacheinander)."""
    d = d or ""
    listen = ""
    if DETAILS in d:
        listen = _erstes(rsplit(_letztes(rsplit(d, DETAILS)), "</ul>"))
    for k in klassen_fuer(d):
        m = '<div class="%s">' % k
        if m in d:
            listen += _erstes(rsplit(_letztes(rsplit(d, m)), "</div>"))
    return listen


def _schluessel_norm(kdc):
    return (kdc.replace("größe", "grösse").replace("grössen", "grösse").replace("farben", "farbe").replace("design", "muster")
            .replace("materialien", "material").strip())


def spezi_zeilen(d):
    """Zeilen (Schlüssel, Wert), die lux_spezifikationen aus den Faktenlisten zeigt (ohne Optionsfilter; Optionen ändern wir nie)."""
    listen = spezi_listen(d)
    zeilen, gesehen = [], set()
    for it in (rsplit(listen, "<li>") if listen else []):
        if "</strong>" not in it:
            continue
        key = strip_html(_erstes(rsplit(it, "</strong>"))).replace(":", "").strip()
        val = strip_html(_erstes(rsplit(_letztes(rsplit(it, "</strong>")), "</li>"))).strip()
        kdc = key.lower()
        kn = _schluessel_norm(kdc)
        if kn in gesehen:
            val = ""
        else:
            gesehen.add(kn)
        if val and key and kdc not in VERSAND_SCHLUESSEL:
            zeilen.append((key, val))
    return zeilen


def _letztes_stueck_pos(d, marker):
    """(anfang, ende) des Stücks split(d, marker)|last in d, oder None ohne Marker (Ruby: Marker ganz am Ende trennen nicht)."""
    if marker not in d:
        return None
    ende = len(d)
    while ende >= len(marker) and d.startswith(marker, ende - len(marker)):
        ende -= len(marker)
    i = d.rfind(marker, 0, ende)
    return (i + len(marker) if i >= 0 else 0), ende


def spezi_bereiche(d):
    """[(regel, von, bis)] — Positionen der Stücke, aus denen lux_spezifikationen Zeilen holt."""
    out = []
    for regel, marker, ende in [("details_h4", DETAILS, "</ul>")] + [(k, '<div class="%s">' % k, "</div>") for k in klassen_fuer(d)]:
        pos = _letztes_stueck_pos(d, marker)
        if pos is None:
            continue
        a, e = pos
        j = d[a:e].find(ende)
        out.append((regel, a, a + (j if j >= 0 else e - a)))
    return out


# ── Bausteine und was das Theme davon zeigt ──────────────────────────────────────────────────────────────────────────
_RX_KOMMENTAR = re.compile(r"<!--.*?-->", re.S)
# Tag-Name muss enden (Leerraum, > oder /): «<li:einfache …>» (KI-Artefakt, gemessen 21.12. bei sicherheitsgurt-fur-hund-katze-528768) ist KEIN Listenpunkt
_RX_TABELLE = re.compile(r"<table(?=[\s>/]).*?</table\s*>", re.S | re.I)
_RX_LI = re.compile(r"<li(?=[\s>/])[^>]*>.*?</li\s*>", re.S | re.I)
_RX_P = re.compile(r"<p(?=[\s>/])[^>]*>.*?</p\s*>", re.S | re.I)
_RX_H = re.compile(r"<h([1-6])(?=[\s>/])[^>]*>.*?</h\1\s*>", re.S | re.I)
_RX_TAG = re.compile(r"<[^>]*>")


def _text(h):
    return re.sub(r"\s+", " ", html.unescape(strip_html(h)).replace("\xa0", " ")).strip()


def _kern(h):
    """Text ohne jeden Leerraum — für «steht das noch da?» (Zeilenumbrüche zwischen Zellen dürfen nichts ändern)."""
    return re.sub(r"\s+", "", _text(h))


def bausteine(d):
    """Tabellen, Listenpunkte, Absätze, Überschriften und freie Textstücke mit Lage (a, e) im Original — ohne Verschachtelung."""
    arbeit = _RX_KOMMENTAR.sub(lambda m: "\x01" * len(m.group(0)), d)
    out = []
    for rx, art in ((_RX_TABELLE, "table"), (_RX_LI, "li"), (_RX_P, "p"), (_RX_H, "h")):
        neu = []
        for m in rx.finditer(arbeit):
            out.append({"art": art, "a": m.start(), "e": m.end(), "html": d[m.start():m.end()]})
            neu.append((m.start(), m.end()))
        for a, e in neu:
            arbeit = arbeit[:a] + "\x01" * (e - a) + arbeit[e:]
    arbeit = _RX_TAG.sub(lambda m: "\x01" * len(m.group(0)), arbeit)
    for m in re.finditer(r"[^\x01]+", arbeit):
        if _text(m.group(0)):
            out.append({"art": "text", "a": m.start(), "e": m.end(), "html": d[m.start():m.end()]})
    out.sort(key=lambda b: b["a"])
    return out


def _in_warum_liste(d, pos):
    i = d.lower().rfind("<ul", 0, pos)
    if i < 0 or "</ul>" in d[i:pos].lower():
        return False
    return _RX_KOMMENTAR.sub("", d[:i]).rstrip().endswith(WARUM)


def _li_zeile(h):
    """(Schlüssel, Wert) wie lux_spezifikationen ihn aus diesem Listenpunkt bildet — nur bei '<li>' ohne Attribute (das Theme trennt an '<li>')."""
    if not h.startswith("<li>"):
        return None
    it = h[4:]
    if "</strong>" not in it:
        return None
    key = strip_html(_erstes(rsplit(it, "</strong>"))).replace(":", "").strip()
    val = strip_html(_erstes(rsplit(_letztes(rsplit(it, "</strong>")), "</li>"))).strip()
    return (key, val) if key and val else None


def _urteil(d, b, regel, bereiche):
    art = b["art"]
    if regel in ABSICHT:
        return "absicht"
    if art == "h":
        return "ueberschrift"
    if art == "li":
        if regel == "warum" or _in_warum_liste(d, b["a"]):
            return "vertrauensliste"
        if not _text(_RX_TABELLE.sub("", b["html"])):    # eine Tabelle im Listenpunkt ist ein eigener Baustein
            return "leer"
        z = _li_zeile(b["html"])
        if z and any(a <= b["a"] < e for _, a, e in bereiche):
            return "versandzeile" if z[0].lower() in VERSAND_SCHLUESSEL else "zeile"
        return "liste"
    if art == "table":
        return "tabelle"
    if art == "p":
        return "absatz" if _text(b["html"]) else "leer"
    return "text"


def analysiere(d):
    """→ {"verlust": [Baustein + regel, grund, zone], "harmlos": {grund: n}, "sichtbar": str, "zeilen": [(k, v)], "bausteine": [...]}"""
    d = d or ""
    if "\x01" in d:
        raise ValueError("Steuerzeichen \\x01 im Text — Bausteine nicht sicher trennbar")
    bl = bausteine(d)
    sichtbar, weg = schnitte_mit_lage(d)
    bereiche = spezi_bereiche(d)
    verlust, harmlos = [], {}
    for b in bl:
        regeln = [weg[k] for k in range(b["a"], b["e"]) if k in weg]     # ein Baustein, von dem auch nur ein Zeichen fehlt, gilt als verschluckt
        b["regel"] = regeln[0] if regeln else None
        if b["regel"] is None:
            b["grund"] = "sichtbar"
            continue
        b["grund"] = _urteil(d, b, b["regel"], bereiche)
        if b["grund"] in ECHT:
            b["zone"] = d.rfind(MARKER[b["regel"]], 0, b["a"])
            verlust.append(b)
        else:
            harmlos[b["grund"]] = harmlos.get(b["grund"], 0) + 1
    return {"verlust": verlust, "harmlos": harmlos, "sichtbar": sichtbar, "zeilen": spezi_zeilen(d), "bausteine": bl}


def hat_bereich(d):
    """Schneller Vorfilter: nur Texte mit einem Bereich, in dem echter Verlust möglich ist (1, 2, 6–8)."""
    return DETAILS in d or WARUM in d or any('<div class="%s">' % k in d for k in KLASSEN)


# ── Plan ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
_RX_ZELLE = re.compile(r"(<table\b[^>]*>|</?thead\b[^>]*>|</?tbody\b[^>]*>|</?tfoot\b[^>]*>|<tr\b[^>]*>|</tr\s*>|</t[dh]\s*>)(?!\n)", re.I)


def zellen_trennen(t):
    """Zeilenumbruch nach jedem Zellen-/Zeilenende (nicht nach </table>): Shopifys JSON-LD verkettet sonst «S» und «76» zu «S76»."""
    return _RX_ZELLE.sub(lambda m: m.group(1) + "\n", t)


def _direkt_vor_ul(d, pos):
    rest = _RX_KOMMENTAR.sub("", d[pos + len(DETAILS):]).lstrip()
    return rest[:3].lower() == "<ul"


def _anwenden(d, art, regel, zone, gruppe):
    """→ (neu, op, hindernis). Ein Schritt für EINEN verschluckenden Bereich."""
    if art == "umbenennen":
        if regel != "details_h4" or d[zone:zone + len(DETAILS)] != DETAILS:
            return None, None, "Überschrift «Details» nicht an der Stelle des Bereichs"
        return d[:zone] + NEUE_UEBERSCHRIFT + d[zone + len(DETAILS):], {"op": "umbenennen", "pos": zone}, None
    if any(v["grund"] in ("liste", "text") for v in gruppe):
        return None, None, "Listenpunkt ohne </strong> oder freier Text im Bereich"
    zieh = [v for v in gruppe if v["grund"] in ("tabelle", "absatz")]
    if not zieh:
        return None, None, "nichts zu verschieben"
    tabellen = [v for v in zieh if v["grund"] == "tabelle"]
    if tabellen and 'class="ls-masstabelle"' in d:
        return None, None, "ls-masstabelle schon vorhanden (masstabelle_schreiben.py ersetzt diesen Block) — Tabelle von Hand einordnen"
    if tabellen:   # Überschrift direkt vor einer Tabelle zieht mit (nicht die allgemeine Bereichsüberschrift)
        hs = [b for b in bausteine(d) if b["art"] == "h" and b["a"] > zone]
        for t in tabellen:
            for h in hs:
                if (h["e"] <= t["a"] and re.fullmatch(r"(?:\s|<!--.*?-->)*", d[h["e"]:t["a"]], re.S)
                        and not BEREICHS_UEBERSCHRIFT.match(_text(h["html"])) and all(x["a"] != h["a"] for x in zieh)):
                    zieh.append({**h, "grund": "ueberschrift"})
        zieh.sort(key=lambda b: b["a"])
    ohne = d
    for v in sorted(zieh, key=lambda b: -b["a"]):
        ohne = ohne[:v["a"]] + ohne[v["e"]:]
    if tabellen:
        einschub = MASSTABELLE_AUF + "\n" + "\n".join(zellen_trennen(v["html"]) if v["art"] == "table" else v["html"] for v in zieh) + "\n" + MASSTABELLE_ZU + "\n"
    else:
        einschub = "".join(v["html"] for v in zieh)
    op = {"op": "vorziehen", "pos": zone, "einschub": einschub, "bausteine": [{"art": v["art"], "a": v["a"], "e": v["e"], "html": v["html"]} for v in zieh]}
    return ohne[:zone] + einschub + ohne[zone:], op, None


def _ohne_verschobene(alt, op):
    ohne = alt
    for b in sorted(op["bausteine"], key=lambda x: -x["a"]):
        ohne = ohne[:b["a"]] + ohne[b["e"]:]
    return ohne


def pruefe_schritt(alt, neu, op):
    """Diff-Pflicht je Schritt: nur die verschobenen Bausteine (bzw. die eine Überschrift) unterscheiden alt und neu. → Fehlerliste."""
    f = []
    if op["op"] == "umbenennen":
        p = op["pos"]
        if not (alt[p:p + len(DETAILS)] == DETAILS and neu == alt[:p] + NEUE_UEBERSCHRIFT + alt[p + len(DETAILS):]):
            f.append("Umbenennung ändert mehr als die eine Überschrift")
        return f
    p, ein = op["pos"], op["einschub"]
    if neu[p:p + len(ein)] != ein:
        f.append("Einschub steht nicht vor dem Bereich")
    elif neu[:p] + neu[p + len(ein):] != _ohne_verschobene(alt, op):
        f.append("übriger Text nicht bytegleich")
    roh = "".join(b["html"] for b in op["bausteine"]).replace("\n", "")
    if ein.startswith(MASSTABELLE_AUF):
        if ein.replace("\n", "")[len(MASSTABELLE_AUF):-len(MASSTABELLE_ZU)] != roh:
            f.append("verschobene Bausteine verändert (ausser Zeilenumbrüchen)")
    elif ein != "".join(b["html"] for b in op["bausteine"]):
        f.append("verschobene Absätze verändert")
    return f


def pruefe_plan(alt, neu):
    """Gesamtprüfung gegen den Nachbau: 0 Verlust, gleiche Spezifikationszeilen, jeder verschluckte UND jeder sichtbare Text bleibt sichtbar."""
    f = []
    a0, a1 = analysiere(alt), analysiere(neu)
    if a1["verlust"]:
        f.append("Nachbau zeigt danach noch %d verschluckte Bausteine" % len(a1["verlust"]))
    if a1["zeilen"] != a0["zeilen"]:
        f.append("Spezifikationszeilen ändern sich: %s → %s" % (a0["zeilen"][:4], a1["zeilen"][:4]))
    s1 = _kern(a1["sichtbar"])
    for v in a0["verlust"]:
        if _kern(v["html"]) not in s1:
            f.append("verschluckter Text danach nicht sichtbar: %s" % _text(v["html"])[:60])
    for b in a0["bausteine"]:
        if b["grund"] == "sichtbar" and _kern(b["html"]) and _kern(b["html"]) not in s1:
            f.append("vorher sichtbarer Text danach weg: %s" % _text(b["html"])[:60])
    return f


def plane(d):
    """→ (neu | None, ops, grund). grund «ok», «kein Verlust» oder «von Hand: …» (dann neu = None)."""
    d = d or ""
    if not analysiere(d)["verlust"]:
        return None, [], "kein Verlust"
    neu, ops = d, []
    for _ in range(6):
        a = analysiere(neu)
        if not a["verlust"]:
            break
        v0 = a["verlust"][0]
        gruppe = [v for v in a["verlust"] if v["zone"] == v0["zone"] and v["regel"] == v0["regel"]]
        if v0["zone"] < 0:
            return None, ops, "von Hand: Marker des Bereichs nicht gefunden"
        if v0["regel"] == "details_h4":
            folge = ["vorziehen", "umbenennen"] if _direkt_vor_ul(neu, v0["zone"]) else ["umbenennen", "vorziehen"]
        else:
            folge = ["vorziehen"]
        gewaehlt, grund = None, ""
        for art in folge:
            versuch, op, hindernis = _anwenden(neu, art, v0["regel"], v0["zone"], gruppe)
            if versuch is None:
                grund = hindernis
                continue
            fehler = pruefe_schritt(neu, versuch, op) or [x for x in pruefe_plan(neu, versuch) if not x.startswith("Nachbau zeigt danach noch")]
            if not fehler:
                gewaehlt = (versuch, op)
                break
            grund = "; ".join(fehler)
        if not gewaehlt:
            return None, ops, "von Hand: " + grund
        neu = gewaehlt[0]
        ops.append(gewaehlt[1])
    fehler = pruefe_plan(d, neu)
    if fehler:
        return None, ops, "von Hand: " + "; ".join(fehler)
    return neu, ops, "ok"


def diff_text(alt, neu, n=2):
    """Lesbarer Diff (je Tag eine Zeile) — für den Trockenlauf."""
    z = lambda s: re.sub(r">\s*<", ">\n<", s).splitlines()
    return "\n".join(difflib.unified_diff(z(alt), z(neu), "alt", "neu", n=n, lineterm=""))


# ── Shopify ──────────────────────────────────────────────────────────────────────────────────────────────────────────
BULK_Q = ('{ products(query: "status:active") { edges { node { id handle status templateSuffix createdAt updatedAt onlineStoreUrl '
          'descriptionHtml } } } }')
Q_LIVE = "query($i:ID!){product(id:$i){id handle title status templateSuffix updatedAt onlineStoreUrl descriptionHtml}}"
Q_HANDLE = "query($q:String!){products(first:5,query:$q){nodes{id handle}}}"
Q_FR = 'query($r:ID!){translatableResource(resourceId:$r){translations(locale:"fr"){key value outdated updatedAt}}}'
M_UPDATE = ("mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id updatedAt descriptionHtml} "
            "userErrors{field message}}}")
Q_THEME = ("query($f:[String!]!){themes(first:1,roles:[MAIN]){nodes{id name files(filenames:$f){nodes{filename "
           "body{... on OnlineStoreThemeFileBodyText{content}}}}}}}")


def _gql():
    from kaufwille_zeile import gql   # Eimer-Etikette (nachlauf) steckt im Helfer
    return gql


def theme_bloecke(dateien):
    """dateien: {filename: content} → {filename: {block: md5}} (Kommentarkopf der JSON-Vorlage wird entfernt)."""
    out = {}
    for fn, c in dateien.items():
        j = json.loads(re.sub(r"^\s*/\*.*?\*/", "", c or "", count=1, flags=re.S))
        bl = (((j.get("sections") or {}).get("main") or {}).get("blocks") or {}).get("product-details", {}).get("blocks") or {}
        out[fn] = {k: hashlib.md5(((bl.get(k) or {}).get("settings") or {}).get("custom_liquid", "").encode()).hexdigest() if k in bl else None
                   for k in THEME_MD5}
    return out


def theme_urteil(bloecke):
    """→ (ok, text). ok nur, wenn ALLE drei Vorlagen da sind und beide Blöcke die erwartete Prüfsumme tragen."""
    fehlt = [v for v in THEME_VORLAGEN if v not in bloecke]
    if fehlt:
        return False, "Vorlage fehlt: " + ", ".join(fehlt)
    falsch = ["%s/%s %s" % (fn.split("/")[-1], k, (m or "fehlt")[:8]) for fn, b in sorted(bloecke.items()) for k, m in b.items() if m != THEME_MD5[k]]
    if falsch:
        return False, "Theme-Block geändert (%s) — Nachbau neu prüfen, bevor geschrieben wird" % "; ".join(falsch)
    return True, "Theme-Blöcke unverändert (lux_beschreibung/lux_spezifikationen in %d Vorlagen)" % len(THEME_VORLAGEN)


def theme_pruefen(gql=None):
    gql = gql or _gql()
    d = gql(Q_THEME, {"f": list(THEME_VORLAGEN)})
    n = d["themes"]["nodes"]
    if not n:
        return False, "kein MAIN-Theme gelesen"
    dateien = {x["filename"]: (x.get("body") or {}).get("content") or "" for x in n[0]["files"]["nodes"]}
    ok, text = theme_urteil(theme_bloecke(dateien))
    return ok, text + " · " + n[0]["id"].split("/")[-1]


def export_laden(gql=None, ziel=None, fremd=None, schlaf=time.sleep, laden=None):
    """→ (pfad, alter in s). TABELLEN_EXPORT (bzw. fremd) nimmt eine vorhandene Datei; sonst eigener Bulk-Export (aktive Produkte) nach ziel (Standard EXPORT),
    Cache TABELLEN_EXPORT_ALTER_H. gql/schlaf/laden sind austauschbar (Selbsttest ohne Netz)."""
    fremd = os.environ.get("TABELLEN_EXPORT") if fremd is None else fremd
    ziel = ziel or EXPORT
    if fremd:
        return fremd, time.time() - os.path.getmtime(fremd)
    if os.path.exists(ziel) and time.time() - os.path.getmtime(ziel) < EXPORT_MAX_ALTER:
        return ziel, time.time() - os.path.getmtime(ziel)
    if laden is None:
        from bulk_laden import bulk_laden as laden
    gql = gql or _gql()
    for _ in range(40):
        m = gql("mutation($q:String!){bulkOperationRunQuery(query:$q){bulkOperation{id} userErrors{message}}}", {"q": BULK_Q})
        ue = m["bulkOperationRunQuery"]["userErrors"]
        if not ue:
            break
        if re.search(r"(?i)in progress|already|bereits", str(ue)):
            schlaf(30)
            continue
        raise RuntimeError("Bulk-Start: %s" % ue)
    else:
        raise RuntimeError("Bulk: andere Abfrage läuft seit 20 min")
    bid = m["bulkOperationRunQuery"]["bulkOperation"]["id"]
    t0 = time.time()
    while time.time() - t0 < 1500:
        schlaf(10)
        b = gql("query($i:ID!){node(id:$i){... on BulkOperation{status objectCount url errorCode}}}", {"i": bid})["node"]
        if b["status"] == "COMPLETED":
            if not b.get("url"):
                raise RuntimeError("Bulk: leer (0 Objekte) — unplausibel")
            if not laden(b["url"], ziel):
                raise RuntimeError("Bulk-Download abgelehnt (Grund in der Zeile davor)")
            return ziel, 0.0
        if b["status"] in ("FAILED", "CANCELED", "EXPIRED"):
            raise RuntimeError("Bulk %s %s" % (b["status"], b.get("errorCode")))
    raise RuntimeError("Bulk: Zeitüberschreitung 25 min")


def bestand(zeilen):
    """zeilen: iterierbare JSON-Zeilen eines Exports → (zaehler, kandidaten[{id, handle}]). Rein (Selbsttest)."""
    z = {"produkte": 0, "aktiv_unbekannt": 0, "mit_tabelle": 0, "tabellen": 0, "tabellen_verschluckt": 0, "mit_bereich": 0, "andere_vorlage": 0}
    z_grund, kand = {}, []
    for roh in zeilen:
        try:
            p = json.loads(roh)
        except ValueError:
            continue
        if "__parentId" in p:
            continue
        if p.get("status") not in (None, "ACTIVE"):
            continue
        if (p.get("templateSuffix") or "") not in VORLAGEN_SUFFIX:
            z["andere_vorlage"] += 1
            continue
        z["produkte"] += 1
        z["aktiv_unbekannt"] += 1 if "status" not in p else 0
        d = p.get("descriptionHtml") or ""
        nt = len(re.findall(r"<table\b", d, re.I))
        z["tabellen"] += nt
        z["mit_tabelle"] += 1 if nt else 0
        if not hat_bereich(d):
            continue
        z["mit_bereich"] += 1
        try:
            a = analysiere(d)
        except ValueError:
            z_grund["unklar"] = z_grund.get("unklar", 0) + 1
            continue
        for v in a["verlust"]:
            z_grund[v["grund"]] = z_grund.get(v["grund"], 0) + 1
        for g, n in a["harmlos"].items():
            z_grund["harmlos:" + g] = z_grund.get("harmlos:" + g, 0) + n
        z["tabellen_verschluckt"] += sum(1 for v in a["verlust"] if v["grund"] == "tabelle")
        if a["verlust"]:
            kand.append({"id": p["id"], "handle": p.get("handle"), "gruende": sorted({v["grund"] for v in a["verlust"]})})
    z.update(z_grund)
    return z, kand


def live_lesen(gql, pid):
    return gql(Q_LIVE, {"i": pid})["product"]


def fr_lesen(gql, pid):
    try:
        tr = gql(Q_FR, {"r": pid})["translatableResource"]["translations"]
    except Exception as e:  # noqa: BLE001 — nur Sicherung, kein Schreibweg
        return {"fehler": str(e)[:120]}
    b = [t for t in tr if t["key"] == "body_html"]
    return {"value": b[0]["value"], "outdated": b[0]["outdated"], "updatedAt": b[0]["updatedAt"]} if b else {"value": None}


def _jsonl_anhaengen(pfad, obj):
    """Eine Zeile anhängen und auf die Platte zwingen (fsync) — die Sicherung steht, BEVOR die Mutation läuft."""
    with open(pfad, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def sperre_holen(pfad=None, warte_s=300):
    fh = open(pfad or SPERRE, "a+")
    t0 = time.time()
    while True:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fh
        except OSError:
            if time.time() - t0 >= warte_s:
                fh.close()
                return None
            time.sleep(5)


def schreib_eins(gql, p, ordner, lauf, jetzt=None):
    """Ein Produkt: planen → Sicherung (fsync) → productUpdate (nur descriptionHtml) → Antwort + frischer Lesestand. → Ergebniszeile."""
    pid, alt = p["id"], p.get("descriptionHtml") or ""
    neu, ops, grund = plane(alt)
    erg = {"lauf": lauf, "pid": pid, "handle": p.get("handle"), "zeit": jetzt or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if neu is None:
        return {**erg, "status": "nicht geschrieben", "grund": grund}
    _jsonl_anhaengen(os.path.join(ordner, "sicherung_%s.jsonl" % lauf),
                     {**erg, "updatedAt": p.get("updatedAt"), "alt": alt, "neu": neu, "ops": [{k: v for k, v in o.items() if k != "bausteine"} for o in ops],
                      "fr_body_html": fr_lesen(gql, pid)})
    r = gql(M_UPDATE, {"p": {"id": pid, "descriptionHtml": neu}})["productUpdate"]
    if r.get("userErrors"):
        return {**erg, "status": "Fehler", "grund": str(r["userErrors"])[:200]}
    antwort = (r.get("product") or {}).get("descriptionHtml")
    frisch = (live_lesen(gql, pid) or {}).get("descriptionHtml")
    if antwort == neu and frisch == neu:
        urteil = "bytegleich zurückgelesen"
    else:
        fehler = pruefe_plan(alt, frisch or "")
        urteil = ("von Shopify umgeformt, Nachbau ok" if not fehler else "ABWEICHUNG: " + "; ".join(fehler)[:200])
    fr = fr_lesen(gql, pid)
    return {**erg, "status": "geschrieben" if not urteil.startswith("ABWEICHUNG") else "Fehler", "grund": urteil,
            "ops": [o["op"] for o in ops], "updatedAt_neu": (r.get("product") or {}).get("updatedAt"),
            "fr_outdated_nach": fr.get("outdated"), "fr_vorhanden": fr.get("value") is not None}


def zurueck_eins(gql, zeile, scharf):
    """Rückweg für eine Sicherungszeile: nur wenn live noch UNSER Stand steht (sonst «von Hand»)."""
    p = live_lesen(gql, zeile["pid"])
    if not p:
        return "fehlt"
    live = p.get("descriptionHtml") or ""
    if live == zeile["alt"]:
        return "schon alt"
    if live != zeile["neu"]:
        return "seit dem Lauf geändert — von Hand"
    if not scharf:
        return "würde zurückgesetzt"
    r = gql(M_UPDATE, {"p": {"id": zeile["pid"], "descriptionHtml": zeile["alt"]}})["productUpdate"]
    if r.get("userErrors"):
        return "Fehler: %s" % str(r["userErrors"])[:120]
    return "zurückgesetzt" if (live_lesen(gql, zeile["pid"]) or {}).get("descriptionHtml") == zeile["alt"] else "zurückgesetzt, Rücklesen weicht ab"


# ── Modi ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def _jetzt():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _kandidaten(gql, handles=None, export=None):
    """handles (Standard: Umgebung HANDLES) grenzt ein — nur EXAKTE Handles (die Shopify-Suche «handle:x» liefert auch Ähnliche); export = fertige Datei statt
    export_laden() (Selbsttest)."""
    roh = os.environ.get("HANDLES", "") if handles is None else handles
    handles = [h.strip() for h in roh.split(",") if h.strip()]
    if handles:
        out = []
        for h in handles:
            n = [x for x in gql(Q_HANDLE, {"q": "handle:%s" % h})["products"]["nodes"] if x["handle"] == h]
            out += [{"id": x["id"], "handle": x["handle"], "gruende": []} for x in n]
        return {"quelle": "HANDLES"}, out
    pfad, alter = (export, time.time() - os.path.getmtime(export)) if export else export_laden(gql)
    with open(pfad, encoding="utf-8") as f:
        z, kand = bestand(f)
    z["quelle"] = "%s (%.1f h alt)" % (os.path.basename(pfad), alter / 3600)
    return z, kand


def lauf(scharf, probe, gql=None, ordner=None, sperre=None, sperre_warte=300, theme=None, handles=None, export=None):
    """Trockenlauf / SCHARF. gql, ordner, sperre, theme (Prüfsummen-Urteil), handles, export sind austauschbar (Selbsttest ohne Netz und ohne echte Ordner)."""
    gql = gql or _gql()
    ordner, theme = ordner or ORDNER, theme or theme_pruefen
    lauf_id = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    print("TABELLEN-VORZIEHEN %s · %s · %s" % (_jetzt(), "SCHARF" if scharf else "Trockenlauf", ("PROBE=%d" % probe) if probe else "alle"))
    ok, ttext = theme(gql)
    print("Theme:", ttext)
    if not ok and scharf:
        print("⛔ Theme-Block geändert — kein Schreiben (Nachbau zuerst gegen das neue Theme prüfen)")
        return 3
    z, kand = _kandidaten(gql, handles, export)
    print("Bestand:", json.dumps(z, ensure_ascii=False))
    print("Kandidaten mit Verlust (Export): %d" % len(kand))
    fh = None
    if scharf:
        os.makedirs(ordner, exist_ok=True)
        fh = sperre_holen(sperre, sperre_warte)
        if fh is None:
            print("⛔ Sperre %s %d s belegt — nichts geschrieben" % (sperre or SPERRE, sperre_warte))
            return 3
    geschrieben = 0
    try:
        for k in kand:
            if probe and geschrieben >= probe:
                print("PROBE=%d erreicht — Rest nicht angefasst" % probe)
                break
            p = live_lesen(gql, k["id"])
            if not p or p.get("status") != "ACTIVE":
                print("  –", k["handle"], "nicht aktiv/fehlt — übersprungen")
                continue
            alt = p.get("descriptionHtml") or ""
            neu, ops, grund = plane(alt)
            print("\n== %s (%s) · live %s · %s · %s" % (p["handle"], p["id"].split("/")[-1], p.get("updatedAt"), grund, [o["op"] for o in ops]))
            if neu is None:
                continue
            print(diff_text(alt, neu))
            if scharf:
                erg = schreib_eins(gql, p, ordner, lauf_id)
                _jsonl_anhaengen(os.path.join(ordner, "ergebnis_%s.jsonl" % lauf_id), erg)
                print("  →", erg["status"], "·", erg["grund"], "· FR veraltet danach:", erg.get("fr_outdated_nach"))
                geschrieben += 1 if erg["status"] == "geschrieben" else 0
            else:
                geschrieben += 1
    finally:
        if fh:
            fh.close()
    print("\n%s: %d Produkte%s" % ("GESCHRIEBEN" if scharf else "WÜRDE SCHREIBEN", geschrieben,
                                    (" · Sicherung %s/sicherung_%s.jsonl" % (ordner, lauf_id)) if scharf and geschrieben else ""))
    return 0


def zurueck(datei, scharf, gql=None, ordner=None, sperre=None, sperre_warte=300):
    ordner = ordner or ORDNER
    if not datei:
        alle = sorted(f for f in os.listdir(ordner) if f.startswith("sicherung_") and f.endswith(".jsonl")) if os.path.isdir(ordner) else []
        if not alle:
            print("keine Sicherung in", ordner)
            return 3
        datei = os.path.join(ordner, alle[-1])
    gql = gql or _gql()
    fh = sperre_holen(sperre, sperre_warte) if scharf else None
    if scharf and fh is None:
        print("⛔ Sperre belegt — nichts zurückgesetzt")
        return 3
    try:
        n = 0
        for roh in open(datei, encoding="utf-8"):
            zeile = json.loads(roh)
            print(zeile["handle"], "→", zurueck_eins(gql, zeile, scharf))
            n += 1
    finally:
        if fh:
            fh.close()
    print("RÜCKWEG %s: %d Zeilen aus %s" % ("SCHARF" if scharf else "Trockenlauf", n, datei))
    return 0


def wache_zeile(z, bestaetigt, theme_ok, ttext):
    """→ (exit, zeile). Rein (Selbsttest). bestaetigt = live bestätigte Kandidaten [{handle, gruende}]."""
    if not theme_ok:
        return 2, "⚠️ TABELLEN-SICHTBAR: %s" % ttext
    zahl = lambda g: sum(1 for k in bestaetigt if g in k["gruende"])
    teile = "Tabellen %d · Absätze %d · Listen %d · Text %d" % (zahl("tabelle"), zahl("absatz"), zahl("liste"), zahl("text"))
    basis = "Bestand %s, %d aktive geprüft, %d mit Bereich" % (z.get("quelle"), z.get("produkte", 0), z.get("mit_bereich", 0))
    if bestaetigt:
        bsp = ", ".join(k["handle"] for k in bestaetigt[:3])
        return 2, ("⚠️ TABELLEN-SICHTBAR: VERSCHLUCKT in %d aktiven Produkten (%s) — z. B. %s → Trockenlauf python3 automation/tabellen_vorziehen_2112.py, "
                   "dann SCHARF=1 PROBE=5 · %s" % (len(bestaetigt), teile, bsp, basis))
    harmlos = sum(v for k, v in z.items() if k.startswith("harmlos:"))
    return 0, "TABELLEN-SICHTBAR: ok · VERSCHLUCKT: %s · %d Tabellen in %d Produkten sichtbar · harmlos %d · %s · %s" % (
        teile, z.get("tabellen", 0), z.get("mit_tabelle", 0), harmlos, basis, ttext)


def pruefen(gql=None, theme=None, export=None):
    """Wächter (schreibt nie). gql/theme/export austauschbar (Selbsttest). Jeder Ausfall ist «unklar» (Exit 3), nie «ok»."""
    try:
        gql = gql or _gql()
        theme_ok, ttext = (theme or theme_pruefen)(gql)
        pfad, alter = (export, time.time() - os.path.getmtime(export)) if export else export_laden(gql)
        with open(pfad, encoding="utf-8") as f:
            z, kand = bestand(f)
        z["quelle"] = "%s (%.1f h alt)" % (os.path.basename(pfad), alter / 3600)
        if z["produkte"] < 1000:
            print("⚠️ TABELLEN-SICHTBAR: unklar (Export %s trägt nur %d Produkte — unplausibel)" % (pfad, z["produkte"]))
            return 3
        bestaetigt = []
        for k in kand[:60]:        # live bestätigen: der Export kann Stunden alt sein
            p = live_lesen(gql, k["id"])
            if p and p.get("status") == "ACTIVE" and (p.get("templateSuffix") or "") in VORLAGEN_SUFFIX:
                a = analysiere(p.get("descriptionHtml") or "")
                if a["verlust"]:
                    bestaetigt.append({"handle": p["handle"], "gruende": sorted({v["grund"] for v in a["verlust"]})})
    except Exception as e:  # noqa: BLE001 — ein Ausfall ist «unklar», nie «0»
        print("⚠️ TABELLEN-SICHTBAR: unklar (%s: %s)" % (type(e).__name__, str(e)[:140]))
        return 3
    rc, zeile = wache_zeile(z, bestaetigt, theme_ok, ttext)
    print(zeile)
    return rc


# ── Selbsttest + Mutationsprobe ──────────────────────────────────────────────────────────────────────────────────────
TROST = ('<div style="background:#f7faf7;border:1px solid #d9e7d9;">\n<strong>🛡️ Sorglos shoppen:</strong> ✅ Geprüfte Angaben · 🚚 Lieferung 10–20 Werktage.</div>'
         '<!-- ls-xsell-v1 --><p><strong>🛍️ Das könnte dir auch gefallen:</strong> <a href="/collections/x">X</a></p>')
# die zwei echten Fälle vom 21.12. (gekürzt, Aufbau bytegenau wie live)
UHR = ('<!-- ls-var-v1 --><!-- ls-text-v2 --><p>Diese Armbanduhr ist als Damenuhr gedacht.</p><h4>Details</h4><p>Das Uhrglas ist mineralverstärktes Glas. '
       'Die Uhr wiegt 82 g.</p><p>Trage sie deshalb nicht zum Schwimmen oder Duschen.</p><!-- /ls-text-v2 -->\n<div class="ls-feed-details">\n'
       '<h4>Produktdetails</h4>\n<ul>\n<li>\n<strong>Material:</strong> Metall</li>\n<li>\n<strong>Gewicht:</strong> ca. 82 g</li>\n</ul>\n</div>\n' + TROST)
TASSE = ('<p>Die helle Tasse trägt braune Schmetterlinge.</p><h3>Welches Motiv passt?</h3><ul>\n<li>\n<strong>Schmetterling · Weiss:</strong> heller Grund.</li>\n'
         '<li>\n<strong>Schwalbe:</strong> ockerbrauner Grund.</li>\n</ul><div class="ls-feed-details">\n<!--ls-produktdetails--><h4>Produktdetails</h4>\n'
         '<p>Für die Modellreihe ist ein Fassungsvermögen von 201–300 ml angegeben.</p>\n</div>' + TROST)
KOSTUEM = ('<p>Ghost Kostüm mit Maske.</p><h4>Details</h4><h4>Warum bei LuxeStyle kaufen?</h4><ul>\n<li>🇨🇭 <strong>Versand ab Schweizer Lager</strong> mit DPD</li>\n\n'
           '<li>↩️ 30 Tage Rückgaberecht</li>\n<li>💬 Schweizer Support: info@luxestyle.ch</li>\n</ul><!-- ls-xsell-v1 --><p>mehr</p>')
GMC = TROST + '\n<div class="gmc-details">\n<h3>Produktdetails</h3>\n<ul>\n<li>\n<strong>Grössen:</strong> S, M</li>\n<li>\n<strong>Material:</strong> Polyester</li>\n</ul>\n</div><p>x</p>'
TABELLE = '<table><thead><tr><th>Grösse</th><th>Bund</th></tr></thead><tbody><tr><td>S</td><td>76</td></tr><tr><td>M</td><td>80</td></tr></tbody></table>'
TRAIL_ALT = ('<p class="ls-liefer" style="x">📦 Lieferzeit</p>\n<p>Robuste Cargo-Hose.</p>\n<div class="ls-feed-details">\n<!--ls-produktdetails--><h4>Produktdetails</h4>\n'
             '<ul>\n<li>\n<strong>Grösse:</strong> S, M</li>\n</ul>\n<h4>Masse der Hose in cm</h4>\n' + TABELLE + '\n<p>Fällt 1–2 Nummern kleiner aus.</p>\n</div>\n<p>👉 Passt dazu</p>')


def selbsttest_kern():
    fehler, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            fehler.append("%s: %r ≠ %r" % (name, ist, soll))

    gr = lambda d: sorted({v["grund"] for v in analysiere(d)["verlust"]})
    # Ruby-split und Stücklage
    gleich("rsplit: Marker am Ende trennt nicht", rsplit("xMARK", "MARK"), ["x"])
    gleich("rsplit: vordere Leerfelder bleiben", rsplit("MARKx", "MARK"), ["", "x"])
    gleich("rsplit: nur Marker → leer", rsplit("MARKMARK", "MARK"), [])
    for d in ("aMARKbMARK", "xMARKabc", "abcMARKMARK", "MARK", "aMARKbMARKc"):
        a, e = _letztes_stueck_pos(d, "MARK")
        gleich("Stücklage %s" % d, d[a:e], _letztes(rsplit(d, "MARK")))
    # Nachbau: verschluckt / sichtbar
    a_tab = '<p>Text</p><div class="ls-feed-details"><h4>Produktdetails</h4><ul><li><strong>Material:</strong> Baumwolle</li></ul>' + TABELLE + '</div>'
    gleich("Tabelle IM Block → verschluckt (Köder)", gr(a_tab), ["tabelle"])
    gleich("Zeile aus dem Block bleibt Spezifikation", analysiere(a_tab)["zeilen"], [("Material", "Baumwolle")])
    gleich("Gegenprobe: Tabelle NACH dem geschlossenen Block → sichtbar", gr('<div class="ls-feed-details"><ul><li><strong>A:</strong> b</li></ul></div>' + TABELLE), [])
    gleich("Gegenprobe: Tabelle VOR dem Block (ls-masstabelle) → sichtbar",
           gr(MASSTABELLE_AUF + TABELLE + MASSTABELLE_ZU + '<div class="ls-feed-details"><ul><li><strong>A:</strong> b</li></ul></div>'), [])
    gleich("Gegenprobe: Klasse mit Zusatzattribut → Marker greift nicht", gr('<div class="ls-feed-details" data-x="1"><ul><li><strong>A:</strong> b</li></ul>' + TABELLE + '</div>'), [])
    gleich("Fortura-Liste mit Tabelle vor dem </ul> → verschluckt", gr("<h4>Details</h4>" + TABELLE + "<ul><li><strong>A:</strong> b</li></ul>"), ["tabelle"])
    gleich("Tabelle in verschachteltem div im Block (Block endet am inneren </div>) → verschluckt",
           gr('<div class="gmc-details"><ul><li><strong>A:</strong> b</li></ul><div class="x">' + TABELLE + '</div></div>'), ["tabelle"])
    gleich("echter Fall Armbanduhr → Absätze verschluckt", gr(UHR), ["absatz"])
    gleich("echter Fall Keramiktasse → Absatz verschluckt", gr(TASSE), ["absatz"])
    gleich("Fortura-Kostüm → harmlos (Vertrauensliste)", (gr(KOSTUEM), analysiere(KOSTUEM)["harmlos"].get("vertrauensliste")), ([], 3))
    gleich("gmc-Überschrift → harmlos", (gr(GMC), analysiere(GMC)["harmlos"].get("ueberschrift")), ([], 1))
    gleich("Listenpunkt ohne </strong> im Block → Verlust «liste»", gr('<div class="ls-feed-details"><ul><li>Material Baumwolle</li></ul></div>'), ["liste"])
    gleich("Listenpunkt mit Attribut (<li class>) → Verlust «liste» (das Theme trennt nur an '<li>')",
           gr('<div class="ls-feed-details"><ul><li class="x"><strong>A:</strong> b</li></ul></div>'), ["liste"])
    gleich("Listenpunkt «Versand:» → Absicht, kein Verlust", gr('<div class="ls-feed-details"><ul><li><strong>Versand:</strong> 10 Tage</li></ul></div>'), [])
    gleich("freier Text im Block → Verlust «text»", gr('<div class="ls-feed-details">Hallo <b>Welt</b></div>'), ["text"])
    gleich("leerer Absatz → kein Verlust", gr('<div class="ls-feed-details"><p> </p><ul><li><strong>A:</strong> b</li></ul></div>'), [])
    gleich("Absatz im Warum-Bereich → Verlust", gr("<h4>Warum bei LuxeStyle kaufen?</h4><p>Echter Text</p><ul><li>x</li></ul>"), ["absatz"])
    gleich("Lieferzeile/Vertrauenskasten → Absicht", gr('<p class="ls-liefer">📦 10–20</p><p>a</p>' + TROST), [])
    gleich("kaputter Tag «<li:einfache …>» ist kein Listenpunkt (kein Fehlalarm über den Block hinweg)",
           gr('<ul>\n<li>a</li>\n<li:einfache und befestigung></li:einfache>\n</ul>\n<div class="ls-feed-details"><ul><li><strong>A:</strong> b</li></ul></div>'), [])
    gleich("Kommentar mit <table> zählt nicht", gr('<div class="ls-feed-details"><!-- <table></table> --><ul><li><strong>A:</strong> b</li></ul></div>'), [])
    gleich("Steuerzeichen im Text → ValueError", _wirft(lambda: analysiere("a\x01b")), True)
    gleich("Lieferzeile am Textanfang gilt als verschluckt (Absicht), nicht als sichtbar",
           [b["grund"] for b in analysiere('<p class="ls-liefer" style="x">📦 10–20</p><p>Text</p>')["bausteine"]], ["absicht", "sichtbar"])
    gleich("Nachbau = Liquid: Theme-Schnitt entfernt das ERSTE Vorkommen von cut", lux_beschreibung("<p>Gratis-Versand ab CHF 50 · a</p>x<p>Gratis-Versand ab CHF 50 · a</p>"),
           "x<p>Gratis-Versand ab CHF 50 · a</p>")
    # 28.12.2026: Rahmen ls-produktdetails mit Tabelle oder «Deine Vorteile» wird im Theme neutral → nichts verschluckt
    pd = '<div class="ls-produktdetails">'
    gleich("Rahmen mit Tabelle → sichtbar, keine Spezifikationszeilen daraus", (gr("<p>a</p>" + pd + "<h4>Technische Daten</h4>" + TABELLE + "<h4>Lieferumfang</h4><ul><li>Kabel</li></ul></div>"),
           "Kabel" in lux_beschreibung(pd + TABELLE + "<ul><li>Kabel</li></ul></div>"), spezi_zeilen(pd + TABELLE + "<ul><li><strong>A:</strong> b</li></ul></div>")), ([], True, []))
    gleich("Rahmen mit «Deine Vorteile» → sichtbar", gr(pd + "<h3>Deine Vorteile</h3><ul><li>leicht</li></ul></div>"), [])
    gleich("Rahmen ohne beides → Liste ohne strong bleibt Verlust", gr(pd + "<h4>Produktdetails</h4><ul><li>leicht</li></ul></div>"), ["liste"])
    gleich("nur der LETZTE Rahmen entscheidet", gr(pd + TABELLE + "</div>" + pd + "<ul><li><strong>A:</strong> b</li></ul></div>"), [])
    gleich("neutral gilt nur für ls-produktdetails", gr(pd + TABELLE + '</div><div class="gmc-details"><p>Satz</p></div>'), ["absatz"])
    # Plan: echte Fälle exakt
    n_uhr, o_uhr, g_uhr = plane(UHR)
    gleich("Armbanduhr: Umbenennung, nur diese Stelle", (g_uhr, [o["op"] for o in o_uhr], n_uhr == UHR.replace("<h4>Details</h4>", NEUE_UEBERSCHRIFT, 1)), ("ok", ["umbenennen"], True))
    gleich("Armbanduhr nachher: 0 Verlust, Sätze sichtbar, Zeilen gleich",
           (gr(n_uhr), "nicht zum Schwimmen oder Duschen" in _text(analysiere(n_uhr)["sichtbar"]), analysiere(n_uhr)["zeilen"] == analysiere(UHR)["zeilen"]), ([], True, True))
    n_t, o_t, g_t = plane(TASSE)
    p_t = "<p>Für die Modellreihe ist ein Fassungsvermögen von 201–300 ml angegeben.</p>"
    gleich("Keramiktasse: Absatz vor den Block, sonst bytegleich",
           (g_t, [o["op"] for o in o_t], n_t == TASSE.replace(p_t, "", 1).replace('<div class="ls-feed-details">', p_t + '<div class="ls-feed-details">', 1)),
           ("ok", ["vorziehen"], True))
    gleich("Keramiktasse: keine ls-masstabelle-Hülle ohne Tabelle", "ls-masstabelle" in n_t, False)
    n_tr, o_tr, g_tr = plane(TRAIL_ALT)
    gleich("Tabelle: vorgezogen in ls-masstabelle, mit Überschrift und Hinweis", (g_tr, [o["op"] for o in o_tr]), ("ok", ["vorziehen"]))
    i_m, i_b = n_tr.find(MASSTABELLE_AUF), n_tr.find('<div class="ls-feed-details">')
    gleich("Tabelle: Hülle steht VOR dem Block und trägt Überschrift, Tabelle, Hinweis",
           (0 <= i_m < i_b, "Masse der Hose" in n_tr[i_m:i_b], "<table>" in n_tr[i_m:i_b], "kleiner aus" in n_tr[i_m:i_b], MASSTABELLE_ZU in n_tr[i_m:i_b]),
           (True, True, True, True, True))
    gleich("Tabelle: Zellen durch Zeilenumbruch getrennt (JSON-LD)", ("<td>S</td>\n<td>76</td>" in n_tr, "</tr>\n<tr>" in n_tr), (True, True))
    gleich("Tabelle: keine erfundene Fussnote (nur die eigenen Absätze)", ("Von Hand gemessen" in n_tr, n_tr.count("<p>")), (False, TRAIL_ALT.count("<p>")))
    gleich("Tabelle: allgemeine Überschrift «Produktdetails» bleibt im Block", n_tr[i_b:].count("Produktdetails"), 1)
    gleich("Tabelle nachher: 0 Verlust, Zeilen gleich", (gr(n_tr), analysiere(n_tr)["zeilen"]), ([], analysiere(TRAIL_ALT)["zeilen"]))
    gleich("Plan ist idempotent (zweiter Lauf: kein Verlust)", plane(n_tr)[2], "kein Verlust")
    gleich("ohne Verlust kein Plan", plane(GMC), (None, [], "kein Verlust"))
    # Schutz: nie automatisch
    gleich("Tabelle bei vorhandener ls-masstabelle → von Hand",
           plane(MASSTABELLE_AUF + "<p>a</p>" + MASSTABELLE_ZU + a_tab)[2].startswith("von Hand: ls-masstabelle"), True)
    gleich("Listenpunkt ohne strong → von Hand", plane('<div class="ls-feed-details"><ul><li>Material Baumwolle</li></ul></div>')[0], None)
    gleich("freier Text → von Hand", plane('<div class="ls-feed-details">Hallo</div>')[0], None)
    # Fortura-Liste MIT Tabelle davor: Vorziehen bewahrt die Spezifikationszeilen (Umbenennen würde sie in den Text holen)
    fort = "<p>a</p><h4>Details</h4>" + TABELLE + "<ul><li><strong>Marke:</strong> X</li></ul><p>z</p>"
    n_f, o_f, g_f = plane(fort)
    gleich("Fortura mit Tabelle: Umbenennen scheitert an den Zeilen, Vorziehen gewinnt", (g_f, [o["op"] for o in o_f], analysiere(n_f)["zeilen"]), ("ok", ["vorziehen"], [("Marke", "X")]))
    gleich("Fortura mit Tabelle: Hülle steht vor «Details»", n_f.find(MASSTABELLE_AUF) < n_f.find("<h4>Details</h4>"), True)
    # je Schutzbedingung ein Fall, in dem NUR sie entscheidet (Mutationsprobe 21.12.)
    zwei = '<div class="ls-feed-details"><ul><li><strong>A:</strong> b</li></ul></div><p>Mitte</p><div class="ls-feed-details"><p>Zweiter Block</p></div>'
    gleich("Theme nimmt das LETZTE Vorkommen des Markers", lux_beschreibung(zwei), '<div class="ls-feed-details"><ul><li><strong>A:</strong> b</li></ul></div><p>Mitte</p>')
    nach_trust = ('<div class="ls-feed-details"><ul><li><strong>A:</strong> b</li></ul><div style="background:#f7faf7">T</div>'
                  '<ul><li><strong>C:</strong> d</li></ul></div>')
    gleich("Zeile hinter einem inneren </div> zeigt lux_spezifikationen nicht → Verlust «liste»", gr(nach_trust), ["liste"])
    gleich("Bereich endet mitten in einer Tabelle → Tabelle verschluckt", gr("<h4>Details</h4><table><tr><td><ul><li>x</li></ul></td></tr></table><p>z</p>"), ["tabelle"])
    gleich("Listenpunkt, der nur eine Tabelle trägt, ist kein Listenverlust", gr("<h4>Details</h4><ul><li>" + TABELLE + "</li></ul>"), ["tabelle"])
    fort2 = "<p>a</p><h4>Details</h4><ul><li>" + TABELLE + "</li></ul><p>z</p>"
    gleich("echte Fortura-Liste (Überschrift direkt vor <ul>): Vorziehen vor Umbenennen", [o["op"] for o in plane(fort2)[1]], ["vorziehen"])
    gleich("Listenpunkt + Absatz im Bereich → von Hand mit Grund «Listenpunkt …» (kein halber Plan)",
           plane('<div class="ls-feed-details"><p>Satz</p><ul><li>ohne strong</li></ul></div>')[2].startswith("von Hand: Listenpunkt"), True)
    allg = '<p>a</p><div class="ls-feed-details">\n<h4>Produktdetails</h4>\n' + TABELLE + '\n</div><p>z</p>'
    n_a = plane(allg)[0] or ""
    gleich("allgemeine Überschrift «Produktdetails» zieht NICHT mit in die Masstabelle",
           (MASSTABELLE_AUF in n_a, "Produktdetails" in n_a[n_a.find(MASSTABELLE_AUF):n_a.find(MASSTABELLE_ZU)]), (True, False))
    # Diff-Prüfung schlägt bei untergeschobener Änderung an
    op_t = o_t[0]
    gleich("pruefe_schritt: unveränderter Plan ok", pruefe_schritt(TASSE, n_t, op_t), [])
    gleich("pruefe_schritt: eine Zusatzänderung fällt auf", bool(pruefe_schritt(TASSE, n_t.replace("helle Tasse", "dunkle Tasse"), op_t)), True)
    gleich("pruefe_schritt: eine Zusatzänderung HINTER dem Einschub fällt auf", bool(pruefe_schritt(TASSE, n_t.replace("Sorglos shoppen", "Sorgenfrei"), op_t)), True)
    gleich("pruefe_plan: Text weg fällt auf", bool(pruefe_plan(TASSE, n_t.replace("<h3>Welches Motiv passt?</h3>", ""))), True)
    gleich("pruefe_plan: Zeile weg fällt auf", bool(pruefe_plan(UHR, n_uhr.replace("<strong>Gewicht:</strong> ca. 82 g", "ca. 82 g"))), True)
    gleich("pruefe_schritt Umbenennen: Zusatzänderung fällt auf",
           bool(pruefe_schritt(UHR, n_uhr.replace("Damenuhr", "Herrenuhr"), o_uhr[0])), True)
    gleich("zellen_trennen: idempotent, </table> ohne Umbruch", (zellen_trennen(zellen_trennen(TABELLE)) == zellen_trennen(TABELLE), zellen_trennen(TABELLE).endswith("</table>")), (True, True))
    # Theme-Prüfsumme
    vorlage = lambda b, s: '/* kopf */{"sections":{"main":{"blocks":{"product-details":{"blocks":{"lux_beschreibung":{"settings":{"custom_liquid":%s}},"lux_spezifikationen":{"settings":{"custom_liquid":%s}}}}}}}}' % (json.dumps(b), json.dumps(s))
    echt = {k: v for k, v in THEME_MD5.items()}
    gleich("Theme: Kommentarkopf + Blöcke gelesen", theme_bloecke({"t": vorlage("x", "y")})["t"],
           {"lux_beschreibung": hashlib.md5(b"x").hexdigest(), "lux_spezifikationen": hashlib.md5(b"y").hexdigest()})
    alle_ok = {v: dict(echt) for v in THEME_VORLAGEN}
    gleich("Theme: alle drei Vorlagen mit Soll-Prüfsumme → ok", theme_urteil(alle_ok)[0], True)
    gleich("Theme: ein Block geändert → nicht ok", theme_urteil({**alle_ok, THEME_VORLAGEN[1]: {**echt, "lux_beschreibung": "0" * 32}})[0], False)
    gleich("Theme: Block fehlt → nicht ok", theme_urteil({**alle_ok, THEME_VORLAGEN[2]: {**echt, "lux_spezifikationen": None}})[0], False)
    gleich("Theme: Vorlage fehlt → nicht ok", theme_urteil({v: dict(echt) for v in THEME_VORLAGEN[:2]})[0], False)
    # Bestand (Export) und Wache-Zeile
    zeilen = [json.dumps(x) for x in (
        {"id": "gid://shopify/Product/1", "handle": "uhr", "status": "ACTIVE", "descriptionHtml": UHR},
        {"id": "gid://shopify/Product/2", "handle": "tasse", "status": "DRAFT", "descriptionHtml": TASSE},
        {"id": "gid://shopify/Product/3", "handle": "studio", "status": "ACTIVE", "templateSuffix": "luxe-studio", "descriptionHtml": TASSE},
        {"id": "gid://shopify/Product/4", "handle": "gmc", "status": "ACTIVE", "templateSuffix": None, "descriptionHtml": GMC + TABELLE},
        {"__parentId": "gid://shopify/Product/4", "id": "x"})] + ["kaputt"]
    zb, kb = bestand(zeilen)
    gleich("Bestand: nur aktive in den drei Vorlagen, Kandidat Armbanduhr", ([k["handle"] for k in kb], zb["produkte"], zb["andere_vorlage"], zb["mit_tabelle"]), (["uhr"], 2, 1, 1))
    rc0, l0 = wache_zeile({"quelle": "x", "produkte": 5000, "mit_bereich": 10, "tabellen": 3, "mit_tabelle": 2}, [], True, "Theme ok")
    gleich("Wache: nichts verschluckt → Exit 0, Zeile ohne ⚠️, nennt VERSCHLUCKT", (rc0, l0.startswith("TABELLEN-SICHTBAR: ok"), "VERSCHLUCKT: Tabellen 0 · Absätze 0" in l0), (0, True, True))
    rc1, l1 = wache_zeile({"quelle": "x", "produkte": 5000}, [{"handle": "a", "gruende": ["tabelle"]}], True, "Theme ok")
    gleich("Wache: Verlust → Exit 2, ⚠️-Zeile mit Handle", (rc1, l1.startswith("\u26a0\ufe0f TABELLEN-SICHTBAR:"), "Tabellen 1" in l1, " a " in l1 + " "), (2, True, True, True))
    rc2, l2 = wache_zeile({"quelle": "x", "produkte": 5000}, [], False, "Theme-Block geändert")
    gleich("Wache: Theme geändert → Exit 2 mit ⚠️", (rc2, l2.startswith("\u26a0\ufe0f TABELLEN-SICHTBAR: Theme-Block")), (2, True))
    # Schreibweg mit Attrappe (kein Netz, Wegwerf-Ordner): Sicherung VOR der Mutation, kein seo-Feld, Rücklesen, Rückweg nur bei unserem Stand
    with tempfile.TemporaryDirectory() as td:
        stand = {"html": TASSE, "updates": []}

        def attrappe(q, v=None):
            if q == M_UPDATE:
                sp = os.path.join(td, "sicherung_t.jsonl")
                sich = [json.loads(z) for z in open(sp, encoding="utf-8")] if os.path.exists(sp) else []
                stand["updates"].append({"felder": sorted(v["p"]), "sicherung_vorher": any(x.get("alt") == stand["html"] for x in sich)})
                stand["html"] = v["p"]["descriptionHtml"]
                return {"productUpdate": {"product": {"id": v["p"]["id"], "updatedAt": "t", "descriptionHtml": stand["html"]}, "userErrors": []}}
            if q == Q_LIVE:
                return {"product": {"id": v["i"], "handle": "tasse", "status": "ACTIVE", "descriptionHtml": stand["html"]}}
            if q == Q_FR:
                return {"translatableResource": {"translations": [{"key": "body_html", "value": "<p>fr</p>", "outdated": stand["html"] != TASSE, "updatedAt": "u"}]}}
            raise AssertionError("unerwartete Abfrage")
        erg = schreib_eins(attrappe, {"id": "gid://shopify/Product/9", "handle": "tasse", "descriptionHtml": TASSE}, td, "t", "jetzt")
        gleich("Schreiben: Status, bytegleich zurückgelesen", (erg["status"], erg["grund"]), ("geschrieben", "bytegleich zurückgelesen"))
        gleich("Schreiben: Sicherung stand VOR der Mutation auf der Platte", [u["sicherung_vorher"] for u in stand["updates"]], [True])
        gleich("Schreiben: Mutation trägt nur id + descriptionHtml (kein seo)", [u["felder"] for u in stand["updates"]], [["descriptionHtml", "id"]])
        gleich("Schreiben: FR nur gelesen (veraltet danach gemeldet)", (erg["fr_outdated_nach"], erg["fr_vorhanden"]), (True, True))
        sich = [json.loads(z) for z in open(os.path.join(td, "sicherung_t.jsonl"), encoding="utf-8")]
        gleich("Sicherung: alt, neu und FR-Stand", (sich[0]["alt"] == TASSE, sich[0]["neu"] == stand["html"], sich[0]["fr_body_html"]["value"]), (True, True, "<p>fr</p>"))
        gleich("Rückweg Trockenlauf schreibt nicht", (zurueck_eins(attrappe, sich[0], False), len(stand["updates"])), ("würde zurückgesetzt", 1))
        gleich("Rückweg SCHARF: nur bei unserem Stand", zurueck_eins(attrappe, sich[0], True), "zurückgesetzt")
        gleich("Rückweg: danach wieder der alte Text", stand["html"], TASSE)
        gleich("Rückweg: schon alt → nichts", zurueck_eins(attrappe, sich[0], True), "schon alt")
        stand["html"] = TASSE + "<p>fremd</p>"
        gleich("Rückweg: fremd geändert → von Hand, nichts geschrieben", (zurueck_eins(attrappe, sich[0], True), len(stand["updates"])), ("seit dem Lauf geändert — von Hand", 2))
        stand["html"] = GMC
        erg2 = schreib_eins(attrappe, {"id": "gid://shopify/Product/9", "handle": "gmc", "descriptionHtml": GMC}, td, "t2", "jetzt")
        gleich("Schreiben ohne Verlust: keine Mutation, keine Sicherung",
               (erg2["status"], len(stand["updates"]), os.path.exists(os.path.join(td, "sicherung_t2.jsonl"))), ("nicht geschrieben", 2, False))

        def abweichend(q, v=None):
            if q == M_UPDATE:
                return {"productUpdate": {"product": {"id": "x", "updatedAt": "t", "descriptionHtml": TASSE}, "userErrors": []}}
            if q == Q_LIVE:
                return {"product": {"id": "x", "handle": "tasse", "status": "ACTIVE", "descriptionHtml": TASSE}}
            return {"translatableResource": {"translations": []}}
        erg3 = schreib_eins(abweichend, {"id": "x", "handle": "tasse", "descriptionHtml": TASSE}, td, "t3", "jetzt")
        gleich("Rücklesen: Shop zeigt alten Stand → Fehler, nicht «geschrieben»", (erg3["status"], erg3["grund"].startswith("ABWEICHUNG")), ("Fehler", True))

        def antwort_gut_lesen_alt(q, v=None):    # die Antwort der Mutation zeigt den Plan, der frische Lesestand den alten Text
            if q == M_UPDATE:
                return {"productUpdate": {"product": {"id": "x", "updatedAt": "t", "descriptionHtml": v["p"]["descriptionHtml"]}, "userErrors": []}}
            if q == Q_LIVE:
                return {"product": {"id": "x", "handle": "tasse", "status": "ACTIVE", "descriptionHtml": TASSE}}
            return {"translatableResource": {"translations": []}}
        erg4 = schreib_eins(antwort_gut_lesen_alt, {"id": "x", "handle": "tasse", "descriptionHtml": TASSE}, td, "t4", "jetzt")
        gleich("Rücklesen: zählt der FRISCHE Lesestand, nicht die Antwort der Mutation", erg4["status"], "Fehler")
    # Schreiblauf, Rückweg, Wache, HANDLES und Bulk-Export mit Attrappen (kein Netz, Wegwerf-Ordner und -Sperre; Prüfer 21.12.: diese Schutzbedingungen waren
    # ohne Test — 10 Mutanten überlebten). Jede Bedingung hat einen Fall, in dem NUR sie entscheidet, und eine Gegenprobe.
    import contextlib
    import io

    def leise(f, *a, **k):
        puffer = io.StringIO()
        with contextlib.redirect_stdout(puffer):
            rc = f(*a, **k)
        return rc, puffer.getvalue()

    with tempfile.TemporaryDirectory() as td2:
        def export_datei(name, eintraege, fuell=0):
            pfad = os.path.join(td2, name)
            with open(pfad, "w", encoding="utf-8") as f:
                for i in range(fuell):
                    f.write(json.dumps({"id": "gid://shopify/Product/%d" % (500000 + i), "handle": "f%d" % i, "status": "ACTIVE", "descriptionHtml": "<p>x</p>"}) + "\n")
                for e in eintraege:
                    f.write(json.dumps(e) + "\n")
            return pfad

        def laden_attrappe(produkte):
            """Attrappen-gql über {gid: {handle, status, html}} (live); zählt die Mutationen."""
            st = {"mut": []}

            def gql(q, v=None):
                if q == Q_LIVE:
                    p = produkte.get(v["i"])
                    return {"product": None if p is None else {"id": v["i"], "handle": p["handle"], "title": "t", "status": p["status"], "templateSuffix": None,
                                                               "updatedAt": "u", "onlineStoreUrl": None, "descriptionHtml": p["html"]}}
                if q == M_UPDATE:
                    st["mut"].append(v["p"]["id"])
                    produkte[v["p"]["id"]]["html"] = v["p"]["descriptionHtml"]
                    return {"productUpdate": {"product": {"id": v["p"]["id"], "updatedAt": "t", "descriptionHtml": v["p"]["descriptionHtml"]}, "userErrors": []}}
                if q == Q_FR:
                    return {"translatableResource": {"translations": []}}
                if q == Q_HANDLE:
                    h = v["q"].split(":", 1)[1]
                    return {"products": {"nodes": [{"id": g, "handle": p["handle"]} for g, p in produkte.items() if p["handle"].startswith(h)]}}
                raise AssertionError("unerwartete Abfrage: %s" % q[:50])
            return gql, st

        G1, G2, G3 = ("gid://shopify/Product/%d" % i for i in (1, 2, 3))

        def shop():
            return {G1: {"handle": "uhr", "status": "ACTIVE", "html": UHR}, G2: {"handle": "tasse", "status": "ACTIVE", "html": TASSE},
                    G3: {"handle": "tasse-entwurf", "status": "DRAFT", "html": TASSE}}       # im Export noch aktiv, live inzwischen Entwurf
        ex = export_datei("ex.jsonl", [{"id": g, "handle": p["handle"], "status": "ACTIVE", "descriptionHtml": p["html"]} for g, p in shop().items()])
        sp = os.path.join(td2, "sperre.lock")
        th_ok, th_neu = (lambda g: (True, "Theme ok (Attrappe)")), (lambda g: (False, "Theme-Block geändert (Attrappe)"))
        lauf_k = dict(sperre=sp, sperre_warte=0, handles="", export=ex)
        g, st = laden_attrappe(shop())
        rc, _ = leise(lauf, True, 0, gql=g, ordner=os.path.join(td2, "o1"), theme=th_neu, **lauf_k)
        gleich("lauf SCHARF, Theme-Block geändert: Exit 3, keine Mutation, kein Ordner", (rc, st["mut"], os.path.exists(os.path.join(td2, "o1"))), (3, [], False))
        g, st = laden_attrappe(shop())
        rc, _ = leise(lauf, False, 0, gql=g, ordner=os.path.join(td2, "o1t"), theme=th_neu, **lauf_k)
        gleich("lauf Trockenlauf, Theme-Block geändert: Exit 0 (liest nur), keine Mutation", (rc, st["mut"]), (0, []))
        g, st = laden_attrappe(shop())
        rc, _ = leise(lauf, True, 1, gql=g, ordner=os.path.join(td2, "o2"), theme=th_ok, **lauf_k)
        gleich("lauf SCHARF PROBE=1: genau eine Mutation", (rc, st["mut"]), (0, [G1]))
        prod3 = shop()
        g3, st3 = laden_attrappe(prod3)
        o3 = os.path.join(td2, "o3")
        rc, aus3 = leise(lauf, True, 0, gql=g3, ordner=o3, theme=th_ok, **lauf_k)
        gleich("lauf SCHARF: aktive geschrieben, live-Entwurf nie (Gegenprobe PROBE)", (rc, sorted(st3["mut"])), (0, [G1, G2]))
        halter = open(sp, "a+")
        fcntl.flock(halter, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            g, st = laden_attrappe(shop())
            rc, aus = leise(lauf, True, 0, gql=g, ordner=os.path.join(td2, "o4"), theme=th_ok, **lauf_k)
            gleich("lauf SCHARF bei belegter Sperre: Exit 3, keine Mutation", (rc, st["mut"], "Sperre" in aus), (3, [], True))
            sich3 = [os.path.join(o3, f) for f in sorted(os.listdir(o3)) if f.startswith("sicherung_")]
            n3 = len(st3["mut"])
            rc, aus = leise(zurueck, sich3[0], True, gql=g3, ordner=o3, sperre=sp, sperre_warte=0)
            gleich("zurueck SCHARF bei belegter Sperre: Exit 3, nichts zurückgesetzt", (rc, len(st3["mut"]) - n3), (3, 0))
        finally:
            halter.close()
        rc, aus = leise(zurueck, sich3[0], True, gql=g3, ordner=o3, sperre=sp, sperre_warte=0)
        gleich("zurueck SCHARF bei freier Sperre: beide zurückgesetzt (Gegenprobe)", (rc, len(st3["mut"]) - n3, prod3[G1]["html"] == UHR, prod3[G2]["html"] == TASSE), (0, 2, True, True))
        # Wache: Mindestgrösse, Theme-Ergebnis bis in die Zeile, Ausfall = unklar
        ex_gross = export_datei("gross.jsonl", [{"id": G1, "handle": "uhr", "status": "ACTIVE", "descriptionHtml": UHR}], fuell=1000)
        ex_sauber = export_datei("sauber.jsonl", [], fuell=1000)
        ex_klein = export_datei("klein.jsonl", [{"id": G1, "handle": "uhr", "status": "ACTIVE", "descriptionHtml": UHR}], fuell=5)
        g5, st5 = laden_attrappe(shop())
        gleich("pruefen: Verlust live bestätigt → Exit 2", leise(pruefen, gql=g5, theme=th_ok, export=ex_gross)[0], 2)
        rc, aus = leise(pruefen, gql=g5, theme=th_ok, export=ex_sauber)
        gleich("pruefen: nichts verschluckt, Theme ok → Exit 0 mit ok-Zeile", (rc, aus.strip().startswith("TABELLEN-SICHTBAR: ok")), (0, True))
        rc, aus = leise(pruefen, gql=g5, theme=th_neu, export=ex_sauber)
        gleich("pruefen: geändertes Theme kommt in der Wachzeile an → Exit 2 mit ⚠️", (rc, aus.strip().startswith("\u26a0\ufe0f TABELLEN-SICHTBAR: Theme-Block geändert")), (2, True))
        rc, aus = leise(pruefen, gql=g5, theme=th_ok, export=ex_klein)
        gleich("pruefen: Mini-Export (6 Produkte) → unklar, Exit 3", (rc, "unplausibel" in aus), (3, True))

        def ausfall(q, v=None):
            raise RuntimeError("Netz weg (Attrappe)")
        rc, aus = leise(pruefen, gql=ausfall, export=ex_sauber)
        gleich("pruefen: Ausfall (Theme nicht lesbar) → unklar, Exit 3, nie 0", (rc, "unklar" in aus), (3, True))
        gleich("pruefen schreibt nie", st5["mut"], [])
        # HANDLES: nur der exakte Handle (die Shopify-Suche «handle:abc» liefert auch abc-2)
        g6, _ = laden_attrappe({"gid://shopify/Product/7": {"handle": "abc", "status": "ACTIVE", "html": ""}, "gid://shopify/Product/8": {"handle": "abc-2", "status": "ACTIVE", "html": ""}})
        gleich("HANDLES: nur der exakte Handle", [k["handle"] for k in _kandidaten(g6, "abc")[1]], ["abc"])
        # Bulk-Export: COMPLETED ohne url (0 Objekte) wird abgelehnt, nichts geladen; mit url wird geladen (Gegenprobe)
        geladen = []

        def bulk(url):
            def gql(q, v=None):
                if "bulkOperationRunQuery" in q:
                    return {"bulkOperationRunQuery": {"bulkOperation": {"id": "gid://shopify/BulkOperation/1"}, "userErrors": []}}
                return {"node": {"status": "COMPLETED", "objectCount": "0" if url is None else "5", "url": url, "errorCode": None}}
            return gql
        ziel = os.path.join(td2, "bulk.jsonl")
        try:
            export_laden(bulk(None), ziel=ziel, fremd="", schlaf=lambda s: None, laden=lambda u, z: geladen.append(u) or True)
            leer_text = "kein Fehler"
        except RuntimeError as e:
            leer_text = str(e)
        gleich("Bulk-Export ohne url (0 Objekte) → Fehler «leer», nichts geladen", (leer_text.startswith("Bulk: leer"), geladen), (True, []))
        gleich("Bulk-Export mit url → geladen (Gegenprobe)",
               (export_laden(bulk("https://x/y.jsonl"), ziel=ziel, fremd="", schlaf=lambda s: None, laden=lambda u, z: geladen.append(u) or True), geladen),
               ((ziel, 0.0), ["https://x/y.jsonl"]))
    if fehler:
        print("SELBSTTEST FEHLER (%d von %d):\n  %s" % (len(fehler), n[0], "\n  ".join(fehler)))
        return 1
    print("SELBSTTEST OK (%d Prüfungen)" % n[0])
    return 0


def _wirft(f):
    try:
        f()
    except ValueError:
        return True
    return False


MUTATIONEN = [   # (Name, Muster, Ersatz) — das Muster muss genau 1× im Programmcode stehen (nicht in selbsttest_kern/mutation/MUTATIONEN)
    ("Ruby-split ohne Entfernen der hinteren Leerfelder", "    while teile and teile[-1] == \"\":\n        teile.pop()\n", ""),
    ("Schnitt nimmt das ERSTE statt des letzten Stücks", "    rest = _letztes(rsplit(d, start))\n", "    rest = rsplit(d, start)[1] if len(rsplit(d, start)) > 1 else \"\"\n"),
    ("Schnitt bis zum letzten statt zum ersten Ende", "    inner = _erstes(rsplit(rest, ende))\n", "    inner = ende.join(rsplit(rest, ende)[:-1]) if ende in rest else rest\n"),
    ("Absicht-Schnitte zählen als Verlust", "    if regel in ABSICHT:\n        return \"absicht\"\n", ""),
    ("Vertrauensliste wird Verlust", "        if regel == \"warum\" or _in_warum_liste(d, b[\"a\"]):\n            return \"vertrauensliste\"\n", ""),
    ("Listenpunkt nur mit Tabelle gilt als Liste", "        if not _text(_RX_TABELLE.sub(\"\", b[\"html\"])):", "        if False:"),
    ("Zeile ohne Prüfung des Spezifikationsbereichs", "        if z and any(a <= b[\"a\"] < e for _, a, e in bereiche):", "        if z:"),
    ("Listenpunkt mit Attribut gilt als Zeile", "    if not h.startswith(\"<li>\"):\n        return None\n", ""),
    ("Versandzeile wird Verlust", "            return \"versandzeile\" if z[0].lower() in VERSAND_SCHLUESSEL else \"zeile\"", "            return \"liste\""),
    ("Absatz ohne Textprüfung", "        return \"absatz\" if _text(b[\"html\"]) else \"leer\"", "        return \"absatz\""),
    ("Listenpunkt-Regel ohne Tag-Ende (<li:…> wird Listenpunkt)", '_RX_LI = re.compile(r"<li(?=[\\s>/])[^>]*>', '_RX_LI = re.compile(r"<li\\b[^>]*>'),
    ("Kommentare werden nicht ausgeblendet", "    arbeit = _RX_KOMMENTAR.sub(lambda m: \"\\x01\" * len(m.group(0)), d)\n", "    arbeit = d\n"),
    ("freie Textstücke werden nicht erfasst", "        if _text(m.group(0)):\n            out.append(", "        if False:\n            out.append("),
    ("Steuerzeichen-Sperre fehlt", "    if \"\\x01\" in d:\n        raise ValueError", "    if False:\n        raise ValueError"),
    ("Schnitt entfernt nicht das erste Vorkommen", "    p = d.find(cut)\n", "    p = d.rfind(cut)\n"),
    ("verschluckt nur, wenn ALLE Zeichen fehlen", "        b[\"regel\"] = regeln[0] if regeln else None", "        b[\"regel\"] = regeln[0] if len(regeln) == b[\"e\"] - b[\"a\"] else None"),
    ("Umbenennen auch direkt vor <ul> zuerst", "            folge = [\"vorziehen\", \"umbenennen\"] if _direkt_vor_ul(neu, v0[\"zone\"]) else [\"umbenennen\", \"vorziehen\"]",
     "            folge = [\"umbenennen\", \"vorziehen\"]"),
    ("Liste/Text werden doch verschoben", "    if any(v[\"grund\"] in (\"liste\", \"text\") for v in gruppe):\n        return None, None, \"Listenpunkt ohne </strong> oder freier Text im Bereich\"\n", ""),
    ("vorhandene ls-masstabelle wird ignoriert", "    if tabellen and 'class=\"ls-masstabelle\"' in d:", "    if False:"),
    ("allgemeine Bereichsüberschrift zieht mit", "                        and not BEREICHS_UEBERSCHRIFT.match(_text(h[\"html\"])) and", "                        and"),
    ("Tabelle ohne ls-masstabelle-Hülle", "    if tabellen:\n        einschub = MASSTABELLE_AUF", "    if False:\n        einschub = MASSTABELLE_AUF"),
    ("Zellen ohne Zeilenumbruch", "    return _RX_ZELLE.sub(lambda m: m.group(1) + \"\\n\", t)", "    return t"),
    ("Diff-Pflicht: übriger Text nicht geprüft", "    elif neu[:p] + neu[p + len(ein):] != _ohne_verschobene(alt, op):", "    elif False:"),
    ("Diff-Pflicht: Umbenennung nicht geprüft",
     "        if not (alt[p:p + len(DETAILS)] == DETAILS and neu == alt[:p] + NEUE_UEBERSCHRIFT + alt[p + len(DETAILS):]):", "        if False:"),
    ("Gesamtprüfung: Zeilen nicht verglichen", "    if a1[\"zeilen\"] != a0[\"zeilen\"]:", "    if False:"),
    ("Gesamtprüfung: vorher sichtbarer Text nicht geprüft",
     "        if b[\"grund\"] == \"sichtbar\" and _kern(b[\"html\"]) and _kern(b[\"html\"]) not in s1:", "        if False:"),
    ("Theme-Urteil prüft die Prüfsumme nicht", "for k, m in b.items() if m != THEME_MD5[k]]", "for k, m in b.items() if False]"),
    ("Theme-Urteil ohne Vorlagen-Vollständigkeit", "    if fehlt:\n        return False, \"Vorlage fehlt: \" + \", \".join(fehlt)\n", ""),
    ("Bestand nimmt Entwürfe mit", "        if p.get(\"status\") not in (None, \"ACTIVE\"):\n            continue\n", ""),
    ("Bestand nimmt fremde Vorlagen mit", "        if (p.get(\"templateSuffix\") or \"\") not in VORLAGEN_SUFFIX:", "        if False:"),
    ("Sicherung erst NACH der Mutation", "    _jsonl_anhaengen(os.path.join(ordner, \"sicherung_%s.jsonl\" % lauf),",
     "    _sicherung_spaeter = lambda: _jsonl_anhaengen(os.path.join(ordner, \"sicherung_%s.jsonl\" % lauf),"),
    ("Mutation schickt ein seo-Feld mit", "    r = gql(M_UPDATE, {\"p\": {\"id\": pid, \"descriptionHtml\": neu}})[\"productUpdate\"]",
     "    r = gql(M_UPDATE, {\"p\": {\"id\": pid, \"descriptionHtml\": neu, \"seo\": {\"description\": \"x\"}}})[\"productUpdate\"]"),
    ("Rücklesen glaubt der Antwort", "    if antwort == neu and frisch == neu:", "    if antwort == neu:"),
    ("Rückweg schreibt auch bei fremdem Stand", "    if live != zeile[\"neu\"]:\n        return \"seit dem Lauf geändert — von Hand\"\n", ""),
    ("Rückweg schreibt im Trockenlauf", "    if not scharf:\n        return \"würde zurückgesetzt\"\n", ""),
    ("Wache meldet Verlust ohne ⚠️", "        return 2, (\"⚠️ TABELLEN-SICHTBAR: VERSCHLUCKT", "        return 0, (\"TABELLEN-SICHTBAR: VERSCHLUCKT"),
    ("Wache übergeht geändertes Theme", "    if not theme_ok:\n        return 2, \"⚠️ TABELLEN-SICHTBAR: %s\" % ttext\n", ""),
    # Schreiblauf und Wache (Prüfer 21.12.: diese 10 überlebten, solange lauf/zurueck/pruefen/_kandidaten/export_laden ungetestet waren)
    ("lauf: Theme-Prüfsumme wird übergangen", "    if not ok and scharf:\n", "    if False:\n"),
    ("lauf: PROBE-Deckel wirkungslos", "            if probe and geschrieben >= probe:\n", "            if False:\n"),
    ("lauf: auch Nicht-ACTIVE werden geschrieben", "            if not p or p.get(\"status\") != \"ACTIVE\":\n", "            if not p:\n"),
    ("lauf: Sperre nicht geholt", "        fh = sperre_holen(sperre, sperre_warte)\n        if fh is None:", "        fh = open(os.devnull)\n        if fh is None:"),
    ("zurueck: Sperre nicht geholt", "    fh = sperre_holen(sperre, sperre_warte) if scharf else None\n", "    fh = None\n"),
    ("pruefen: Ausfall meldet 0 statt 3", "        print(\"⚠️ TABELLEN-SICHTBAR: unklar (%s: %s)\" % (type(e).__name__, str(e)[:140]))\n        return 3\n", "        return 0\n"),
    ("pruefen: Mini-Export gilt als ok", "        if z[\"produkte\"] < 1000:\n", "        if False:\n"),
    ("_kandidaten: Handle nicht exakt", "if x[\"handle\"] == h]", "if True]"),
    ("pruefen: Theme-Ergebnis ignoriert", "    rc, zeile = wache_zeile(z, bestaetigt, theme_ok, ttext)\n", "    rc, zeile = wache_zeile(z, bestaetigt, True, ttext)\n"),
    ("export_laden: 0-Objekt-Export akzeptiert", "            if not b.get(\"url\"):\n", "            if False:\n"),
]


def _bereiche_gesperrt(quelle):
    import ast
    anfang, summe = [], 0
    for z in quelle.split("\n"):
        anfang.append(summe)
        summe += len(z) + 1
    anfang.append(summe)
    gesperrt = []
    for k in ast.parse(quelle).body:
        von, bis = anfang[k.lineno - 1], anfang[k.end_lineno]
        if isinstance(k, ast.FunctionDef) and k.name in ("selbsttest_kern", "mutation", "selbsttest"):
            gesperrt.append((von, bis))
        elif isinstance(k, ast.Assign) and any(isinstance(t, ast.Name) and t.id in ("MUTATIONEN", "TROST", "UHR", "TASSE", "KOSTUEM", "GMC", "TABELLE", "TRAIL_ALT") for t in k.targets):
            gesperrt.append((von, bis))
    return gesperrt


def mutation():
    """Jede Schutzbedingung in einer KOPIE an einem anderen Pfad brechen; deren Selbsttest muss fallen. Die unveränderte Kopie muss bestehen."""
    if os.environ.get("TABELLEN_MUTATION_EBENE"):
        print("MUTATIONSPROBE ABGELEHNT: verschachtelter Aufruf")
        return 2
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    gesperrt = _bereiche_gesperrt(quelle)
    erkannt, ueber = 0, []
    with tempfile.TemporaryDirectory() as td:
        env = dict(os.environ, TABELLEN_MUTATION_EBENE="1", TABELLEN_ORDNER=os.path.join(td, "ordner"), TABELLEN_SPERRE=os.path.join(td, "sperre.lock"))
        for k in ("SCHARF", "PROBE", "HANDLES", "TABELLEN_EXPORT"):
            env.pop(k, None)

        def lauf_kopie(text, name):
            pfad = os.path.join(td, name)
            with open(pfad, "w", encoding="utf-8") as f:
                f.write(text)
            try:
                return subprocess.run([sys.executable, "-I", pfad, "--selbsttest-kern"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, timeout=120).returncode
            except subprocess.TimeoutExpired:
                return 124
        if lauf_kopie(quelle, "kontrolle.py") != 0:
            print("KONTROLLE ROT: die unveränderte Kopie an einem anderen Pfad besteht den Selbsttest nicht — Probe wertlos")
            return 1
        for name, alt, neu in MUTATIONEN:
            treffer = [m.start() for m in re.finditer(re.escape(alt), quelle) if not any(v < m.end() and m.start() < b for v, b in gesperrt)]
            if len(treffer) != 1:
                ueber.append("%s: Muster steht %d× im Programmcode (muss genau 1×)" % (name, len(treffer)))
                continue
            mut = quelle[:treffer[0]] + neu + quelle[treffer[0] + len(alt):]
            try:
                compile(mut, "<mutant>", "exec")
            except SyntaxError as e:
                ueber.append("%s: Mutant ist kein gültiger Python-Code (%s)" % (name, e.msg))
                continue
            if lauf_kopie(mut, "mutant.py") != 0:
                erkannt += 1
            else:
                ueber.append("%s (Selbsttest blieb grün)" % name)
        if os.path.exists(os.path.join(td, "ordner")) or os.path.exists(os.path.join(td, "sperre.lock")):
            ueber.append("Mutationsprobe hat Sicherungsordner oder Sperre angelegt, obwohl kein Test es soll")
    print("MUTATIONSPROBE: %d von %d erkannt · unveränderte Kopie an anderem Pfad grün" % (erkannt, len(MUTATIONEN)))
    if ueber:
        print("ÜBERLEBT:\n  " + "\n  ".join(ueber))
        return 1
    return 0


def selbsttest():
    rc = selbsttest_kern()
    return rc or mutation()


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selbsttest"]:
        sys.exit(selbsttest())
    if a == ["--selbsttest-kern"]:
        sys.exit(selbsttest_kern())
    if a == ["--mutation"]:
        sys.exit(mutation())
    if a == ["--pruefen"]:
        sys.exit(pruefen())
    if a[:1] == ["--zurueck"] and len(a) <= 2:
        sys.exit(zurueck(a[1] if len(a) == 2 else None, os.environ.get("SCHARF") == "1"))
    if a:
        print("Unbekanntes Argument — nichts gestartet.", file=sys.stderr)
        sys.exit(2)
    sys.exit(lauf(os.environ.get("SCHARF") == "1", int(os.environ.get("PROBE", "0") or 0)))
