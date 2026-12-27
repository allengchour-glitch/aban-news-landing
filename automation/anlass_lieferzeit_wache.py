#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""anlass_lieferzeit_wache.py — Anlass-Kollektionen zeigen oben nur Ware, die rechtzeitig ankommt (12.10.2026).

ANLASS (GEMESSEN 12.10.2026, 19 Tage vor Halloween): Die Kollektion «Halloween» (224 aktive: 92 CJ, 132 Schweizer Lager)
war nach «neueste zuerst» sortiert. Weil der CJ-Grind gerade Halloween-Suchaufträge abarbeitet, waren die **ersten 16 von
16 Artikeln CJ-Direktversand** — Lieferzusage 10–20 Werktage (+3 Bearbeitung) = nach Halloween. Die 132 Kostüme ab
Schweizer Lager (1–2 Werktage, DPD) lagen darunter, obwohl der Kollektionstext «Last-Minute? Kostüme ab Schweizer Lager»
verspricht. ChatGPT schickte 14 Besucher auf genau diese Seite (90 T, 0 Warenkörbe).

REGEL (Tabelle data/anlass_kollektionen.json):
  rechtzeitig(Quelle) = heute + Lieferwerktage(Quelle) ≤ Anlass-Datum   (schnell = Schweizer Lager 7 WT — vorsichtige Annahme, Kasse sagt höchstens 4 WT zu; langsam = 12 WT)
  Ist die LANGSAME Ware nicht mehr rechtzeitig, die schnelle aber schon:
    → Kollektion auf MANUAL, Reihenfolge = schnelle aktive Ware (in bisheriger Ordnung) · langsame aktive · Rest.
    → täglich neu (Neuimporte landen bei MANUAL hinten; neue Lager-Ware rückt so nach oben).
  Nach dem Anlass → frühere Sortierung zurück (Ledger dropship/_anlass_sort.tsv).
  Schnell = Tag «ch-lager»/«schweiz-versand» oder SKU «fortura-…» UND Versandprofil «CH-Lager» (1. Variante).
  Alles andere gilt als langsam (vorsichtig).
  13.10.2026: Die Kasse rechnet nach dem VERSANDPROFIL, nicht nach dem Tag. GEMESSEN: in den obersten 24 der Halloween-
  Seite lagen 16 Artikel mit Lager-Tag im «General profile» → Kasse 28.10.–11.11. (nach Halloween). Deshalb zählt
  ein Artikel nur als schnell, wenn auch sein Profil «CH-Lager» ist. Schnell = 4 WT (Kasse: P1D + 1–2 WT, 12-Uhr-Schluss; bis 13.10. 17:00 P3D → 6 WT)
  → Wache rechtzeitig bis Mo 26.10. (Kasse: Di 27.10. vor 12 Uhr); ab 27.10. meldet sie «auch Schweizer Lager zu spät».
Nichts wird gelöscht oder gedraftet — nur die Reihenfolge.

13.10.2026 abends (Kauf-Strecke Klasse 3, Richter): Die CJ-Halloween-Ware zeigte «Lieferung 28. Okt – 11. Nov» ohne ein Wort
zu Halloween, und die Wache meldete «alles rechtzeitig bis 29.10.», weil sie nach der KALIBRIERTEN Ankunft (12 WT) fragte,
nicht nach dem, was Seite und Kasse ANZEIGEN (bis 21 WT). Jetzt:
  (a) Umsortieren ab hinweis_ab = erster Tag, an dem heute + zusage_langsam_max (21 WT) nach dem Anlass liegt — also sobald
      die Kasse für Direktversand ein Datum nach dem Anlass zeigen KANN (Halloween: seit Fr 02.10.), nicht erst ab dem Kipptag.
  (c/d) Hinweis auf der Produktseite: Block «lux_anlass_hinweis» in templates/product.json liest das Shop-Metafeld
      luxe.anlass_hinweis (JSON), das NUR diese Wache schreibt (ausserhalb aller Fenster gelöscht → Hinweis aus):
        vor dem Kipptag  «Lieferung vor Halloween (Sa, 31. Okt.) nicht garantiert»
        ab dem Kipptag   «Kommt erst nach Halloween (Sa, 31. Okt.) an»
        Kipptag = erster Tag mit heute + langsam (12 WT, Kalibrierung) > Anlass → Halloween Do 15.10.
        Link «Rechtzeitig: Halloween ab Schweizer Lager →» nur bis schnell_bis (letzter Tag mit + schnell 4 WT ≤ Anlass →
        Mo 26.10.) und nur auf eine Kollektion, deren obersten 12 aktiven Artikel ALLE im Profil «CH-Lager» liegen.
      Der Block zeigt NIE etwas auf Ware mit Tag «profil-ch-lager» (die Kasse rechnet dort kurz).
  Wächter: prüft per Admin-API, dass der Block in der LIVE-Datei steht und das Metafeld dem Soll entspricht
  (Stand dropship/_anlass_hinweis.json, Zeile «ANLASS-HINWEIS: …»).
  (e) kostueme-ch-lager: Die Regel verknüpfte «peruecke»/«kostuem-hut» mit ODER und liess CJ-Perücken hinein (Platz 1 =
      CJ-Perücke aus Asien). Regel jetzt mit «kostuem-ch-zubehoer» statt dieser beiden; das Zeichen setzt/entfernt diese
      Wache täglich auf Ware mit ch-lager UND (peruecke ODER kostuem-hut) — fängt auch neue Fortura-Importe.

08.12.2026 NACHBESSERUNG NACH DER PRÜFUNG (Workflow wf_4cb29a16-89e: 3 unabhängige Prüfer; Arbeitsliste dropship/automation-verbessern-0812/ANLASS-PRUEFUNG-0812.md,
Bau-Bericht dropship/automation-verbessern-0812/ANLASS-BAU-0812.md):

  KASSEN-REGEL (kassen_fenster / kassen_letzter_bestelltag). QUELLE: Live-Theme templates/product.json, Block «lux_delivery» (Marken LUX-KASSENDATUM + LX-FEIERTAGE-0312;
  dieselbe Rechnung in templates/cart.json). Gemessen/geeicht an den Kassen-Messungen 10./13.10., der Kasse am 02.12. (Feiertage zählen nicht) und der Produktseite am
  08.12. 11:15 Schweizer Zeit («10.–11. Dez.»). Gegenprobe: test_anlass_kasse.py --live führt die ECHTE Liquid-Rechnung (Ruby-Liquid) über 2'496 Zeitpunkte aus — 0 Abweichungen.
    Ware im Profil «CH-Lager» (Tag profil-ch-lager): Bearbeitung 1 Werktag (deliveryPromiseSettings P1D) + Transit 1–2 Werktage (= Gesamt 2–3, versand_transit_regel.json);
    Bestellschluss 12 Uhr Schweizer Zeit (ab 12 Uhr sowie am Sa und So zählt der nächste Werktag); gezählt werden Mo–Fr ohne 25.12. und 1.1.
    Beispiele: Mo 21.12. vor 12 Uhr → 23.–24.12.; Di 22.12. 10 Uhr → 24.–28.12.; Di 22.12. 16 Uhr → 28.–29.12. (Sa/So-Bestellungen rechnen wie Mo-Morgen).
  schnell_bis = min(Zusage des Lieferanten, Kassen-Tag): eine Zusage geht nie weiter auf eine Seite, als die Kasse sie trägt. Der DATUMSTEXT (Band, Satz) nennt «(CH)»/«in der
  Schweiz» (Liechtenstein: der CH-Lager-Tarif braucht dorthin 14–44 Tage), den Bestellschluss «12 Uhr» (so bleibt er wahr, auch wenn die Wache nach dem Stichtag verspätet umstellt)
  und «laut Kasse»; das Datum kommt aus der Funktion text_felder(), nie aus der Config. Fehlt die Wahrheit der Kasse (Rechnung im Live-Theme geändert), meldet die Wache einen Befund.

  FREIGABE JE ZUSAGE: data/anlass_kollektionen.json → schnell_bis_zusage[Anlass-Datum] = {"bis", "frei", "quelle"}. Eine Zusage wirkt NUR mit "frei": true (Vorgabe false: sie bleibt
  dokumentiert, steuert aber weder Datum noch Endspurt noch Sortierung). Das Feld setzt NUR die Sitzung, und erst wenn (1) der Lieferant die Frist schriftlich auch für das Bestellverfahren
  bestätigt hat, das wirklich genutzt wird (Fortura: XML-Datei im Ordner ORDERS, nicht nur Mail) UND (2) die Kasse das Datum stützt — Punkt 2 sichert der Code selbst über min(…, Kassen-Tag).
  Das Tor dropship/_fortura_probe_ok.json (erste echte Zustellung) schaltet das Datum ODER-verknüpft mit der Zusage ein: datum_freigegeben = Zusage frei ODER Tor. Ein offenes Tor zeigt also auch bei einer
  vorhandenen, NICHT freigegebenen Zusage das vorsichtige Datum der Kalibrierung (7 WT: bis Di 15.12., laut Kasse bis 18.12. — das Datum bleibt wahr); eine freigegebene Zusage trägt es bis Mo 21.12.
  Das Datum in der Hinweisbox der Produktseite braucht zusätzlich das Top-Level-Feld «hinweisbox_datum»: ihr Liquid-Text kann «(CH)» und «12 Uhr» nicht tragen (Theme-Datei, nicht Teil dieser Wache) —
  bis dahin zeigt sie nie ein Datum.
  BEDINGUNG FÜR frei: true (3, zusätzlich zu (1) und (2)): Kasse (Checkout, z. B. tools/kaufweg_handy.mjs --produkt <Handle eines CH-Lager-Produkts>) für ein CH-Lager-Produkt am Vormittag des letzten Bestelltags
  messen — vor 12 Uhr Schweizer Zeit, am Werktag der Freigabe oder dem Werktag davor — und mit kassen_fenster(Tag, Stunde) vergleichen (Beispiel Mo 14.12. 10 Uhr: «Mi., 16. Dez – Do., 17. Dez»). Der tägliche
  Vergleich Seite gegen Kasse (dropship/_seite_kasse_fenster.json) genügt NICHT: er rechnet mit derselben Regel und ist kein unabhängiger Beleg; test_anlass_kasse.py --live beweist nur, dass die Nachbildung dem
  Liquid der Seiten gleicht, nicht, dass der Checkout dasselbe zeigt. Abschlusskontrolle am Vormittag des 21.12. (Erwartung «Mi., 23. Dez – Do., 24. Dez»): weicht die Kasse ab, frei auf false und --band laufen lassen.

  UMSTELLUNG NACH DEM STICHTAG: Der Aufseher startet die Wache nur alle > 24 h (+ ca. 50 min je Tag). Darum steht der Bestellschluss im Text, und für die Sitzung gibt es den
  Zeitgenau-Modus «--band» (nur Band + Satz + Übersetzung, keine Sortierung, kein Metafeld): sie ruft ihn am Stichtag nach 12 Uhr Schweizer Zeit auf (Endspurt endet am letzten
  Bestelltag um 12 Uhr). Simulation ohne Schreiben: --jetzt=2026-12-21T12:05 — NUR mit --band (sonst Exit 2: der Tageslauf würde simulierte Stände in dropship/_anlass_hinweis.json und
  dropship/ANLASS-LIEFERZEIT.md schreiben, die die Ampel liest) und nie mit SCHARF=1; eine simulierte Uhrzeit schreibt in main() ausserdem nie diese beiden Dateien (Parameter «simuliert»).
  SCHLOSS: --band nimmt dasselbe Schloss wie der Aufseher (LOCK_DATEI = /tmp/lock_anlass_lieferzeit.lock, flock nicht blockierend): ist es belegt, meldet --band das in Klartext und beendet mit Exit 0,
  damit es nie mit einem Aufseher-Lauf überlappt. Der Tageslauf (main) nimmt es NICHT — der Aufseher hält es schon um den Aufruf.
  FRANZÖSISCH: Nach jedem Schreiben des deutschen Band-Textes registriert die Wache die französische Fassung aus der Config (text_fr / text_datum_fr / danach_fr) mit frischem Digest
  und liest sie zurück (outdated-Übersetzungen werden ausgeliefert!); den alten FR-Stand merkt sie im Ledger (gelesen VOR dem Schreiben des deutschen Textes — so geht er auch bei textabhängigen
  Übersetzungs-Schlüsseln nicht verloren) und stellt ihn mit dem deutschen Alt-Stand zurück.
  «danach» ist ein Text (Config «danach»), gilt auch ohne Ledger-«vorher» und fehlt es oder ist es leer, ist das ein Befund — nie ein stiller Rückfall auf den Alt-Stand.
  Nach dem Anlass gilt ein fehlender Band-Block als erledigt (Rückbau durch die Erinnerung am 25.12.).
  REIHENFOLGE UND AUSGABE: Band + Satz laufen im Tageslauf ZUERST (vor der teuren Sortierung; die Aufseher-Läufe vom 05.12. und 07.12. liefen ins 20-Minuten-Limit). Die Zeile
  «ANLASS-DATUM: AN/AUS …» sagt, ob ein Datum auf Band/Satz steht (AN nur IM Endspurt; danach AUS «Endspurt vorbei»). Die FR-Fassung des SATZES pflegt die Wache NICHT: sie ist Teil der Gesamt-Übersetzung
  der Kollektionsbeschreibung, ein frischer Digest würde deren Veralterung verdecken — der FR-Satz bleibt datumlos und damit wahr.
  KASSEN-WÄCHTER: steht ein Datum auf einer Seite, prüft jeder Lauf die Rechnung in ALLEN Live-Dateien, die ein Lieferdatum zeigen (KASSEN_DATEIEN: die drei Produktvorlagen und der Warenkorb), Meldung mit Dateiname.
  Die Datumsfelder (text_felder) werden nur mit Freigabe berechnet: ohne Freigabe steht kein Datum, und ein unberechenbares Datum darf den datumlosen Text und den «danach»-Wechsel nicht blockieren.
  SELBSTTEST: enthält den TAGESLAUF (test_anlass_lauf.py: main()/--band/cli() gegen einen Stub-Shop, Tor zu/offen/Zusage frei × 08.12.–26.12.); fehlt das Modul oder stürzt es ab, ist er rot —
  der Aufseher startet SCHARF nur nach grünem Selbsttest.

  python3 automation/anlass_lieferzeit_wache.py               # Trockenlauf (Standard)
  SCHARF=1 python3 automation/anlass_lieferzeit_wache.py      # umsortieren + zurücklesen
  python3 automation/anlass_lieferzeit_wache.py --selbsttest
  python3 automation/anlass_lieferzeit_wache.py --hinweis   # nur Hinweis-Soll + Theme-/Metafeld-Prüfung (Trockenlauf)
  python3 automation/anlass_lieferzeit_wache.py --band      # NUR Band + Satz + FR abgleichen (Zeitgenau-Modus der Sitzung; SCHARF=1 schreibt; unter dem Schloss des Aufsehers)
  python3 automation/anlass_lieferzeit_wache.py --band --jetzt=2026-12-21T12:05   # Simulation (NUR mit --band, nie mit SCHARF=1): tut so, als wäre es dann (Schweizer Zeit)
"""
import contextlib, datetime as dt, json, os, re, shutil, sys, tempfile, time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "automation"))
from werbetest_sperre import gesperrt  # noqa: E402  jeder Schreiber fragt selbst (13.10.)
TABELLE = os.path.join(REPO, "data", "anlass_kollektionen.json")
LEDGER = os.path.join(REPO, "dropship", "_anlass_sort.tsv")
BERICHT = os.path.join(REPO, "dropship", "ANLASS-LIEFERZEIT.md")
SCHARF = os.environ.get("SCHARF") == "1"
STAND_HINWEIS = os.path.join(REPO, "dropship", "_anlass_hinweis.json")
LEDGER_ZUBEHOER = os.path.join(REPO, "dropship", "_kostuem_ch_zubehoer.tsv")
# 26.11.2026: Live-Theme statt fester ID (Theme-Wechsel 21.11. machte die feste ID des alten Themes blind). Fail-closed:
# ohne ermittelbares MAIN-Theme ist THEME None → jede Theme-Abfrage scheitert, statt ein falsches Theme zu lesen/schreiben.
try:
    from main_theme import gid as _main_theme_gid
    THEME = _main_theme_gid()
except Exception:  # noqa: BLE001
    THEME = None
BLOCK_MARKE = "LUX-ANLASS-HINWEIS"
META_NS, META_KEY = "luxe", "anlass_hinweis"
MARKE_PROFIL = "profil-ch-lager"
ZUBEHOER_TAG = "kostuem-ch-zubehoer"
ZUBEHOER_QUELLE = ("peruecke", "kostuem-hut")
# 14.10.2026: keine Kostüme, obwohl Gruppe/Importer sie so markiert: Wintermützen/Beanies (Weihnacht nur MIT Mütze — sonst fiele
# «Kostüm Nikolaus» heraus). Fanartikel (Länder-Caps/-Shirts, Megafon) verlieren «kostuem-ch-front» (front_abgleich).
KEIN_KOSTUEM_RE = re.compile(r"\bwinterm(ü|ue)tze|\bbeanie\b|\bstrickm(ü|ue)tze", re.I)
FRONT_TAG, FAN_TAG = "kostuem-ch-front", "fanartikel"
LEDGER_FRONT = os.path.join(REPO, "dropship", "_kostuem_ch_front_fan.tsv")
WOCHENTAG = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
MONAT = ["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sept.", "Okt.", "Nov.", "Dez."]
WOCHENTAG_FR = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]          # wie die Hinweisbox-Kette LX-FR-ANLASS-0312
MONAT_FR = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]

# ---- KASSEN-REGEL (08.12.2026) — Nachbildung der Rechnung, die Produktseite und Warenkorb im Live-Theme führen (Quelle siehe Kopf) -------------------------
KASSE_SCHLUSS = 12                 # Bestellschluss, volle Stunde Schweizer Zeit; ab dann (und am Sa/So) zählt der nächste Werktag
KASSE_BEARBEITUNG = 1              # Werktage — deliveryPromiseSettings.processingTime P1D (Admin-API, gemessen 08.12.2026)
KASSE_TRANSIT = (4, 19)            # 27.12.2026 (vorher 1–2): Werktage Transit im Profil «CH-Lager», Zone Schweiz (Liquid: lx_tmin/lx_tmax; Gesamt 5–20 = versand_transit_regel.json)
KASSE_FEIERTAGE = ("12-25", "01-01")   # Monat-Tag; die Kasse zählt sie nicht (gemessen 02.12.2026)
KASSE_SUCHLAUF = 35                # Obergrenze der Schleife im Liquid (1..35 Tage)
# Zeilenstücke der Live-Liquid-Rechnung, auf die die Nachbildung baut; fehlt eines im Live-Theme, hat jemand die Kasse umgestellt → Befund statt falschem Datum.
KASSEN_REGEL_TEILE = (
    "{%- assign lx_tmin = 4 -%}{%- assign lx_tmax = 19 -%}",
    "{%- assign lx_von = 1 | plus: lx_tmin -%}",
    "{%- if lx_h >= 12 or lx_w == 0 or lx_w == 6 -%}{%- assign lx_von = lx_von | plus: 1 -%}{%- endif -%}",
    "{%- assign lx_bis = lx_von | plus: lx_tmax | minus: lx_tmin -%}",
    "{%- assign lx_t = lx_h | times: -3600 | plus: 43200 | plus: now_s -%}",
    "{%- for lx_i in (1..35) -%}",
    "{%- unless lx_wt == 0 or lx_wt == 6 or lx_tagid == '12-25' or lx_tagid == '01-01' -%}",
)
# Die Live-Dateien, in denen die Kasse ein Lieferdatum nach DIESER Rechnung zeigt (Prüfer 08.12.2026, 7 von 7 Zeilenstücken gemessen): die drei Produktvorlagen (Rechenkern byte-gleich, product.json trägt ihn
# zusätzlich in einer Geschenkkarten-Hülle) und der Warenkorb. Der Text «laut Kasse» meint alle vier — eine Abweichung in einer davon darf nicht unbemerkt bleiben (z. B. durch druck_lieferzeit_0612.py).
KASSEN_DATEIEN = ("templates/product.json", "templates/product.lxszene.json", "templates/product.viele-varianten.json", "templates/cart.json")


def ist_kassen_werktag(d):
    """Mo–Fr und kein Feiertag der Kasse (25.12., 1.1.)."""
    return d.weekday() < 5 and d.strftime("%m-%d") not in KASSE_FEIERTAGE


def kassen_fenster(tag, stunde, transit=None):
    """Das Lieferfenster (von, bis), das Produktseite und Kasse für Ware im Profil «CH-Lager» zeigen, wenn am Kalendertag `tag` zur Stunde `stunde` (0–23, Schweizer Zeit)
    bestellt wird. Gleiche Rechnung wie der Liquid-Block «lux_delivery»: von = (1 + Bearbeitung + transit_min)-ter Werktag nach dem Bestelltag (+1 ab Bestellschluss und am Sa/So),
    bis = von + (transit_max − transit_min) Werktage; der Bestelltag selbst zählt nie."""
    tmin, tmax = transit or KASSE_TRANSIT
    von = KASSE_BEARBEITUNG + tmin
    if stunde >= KASSE_SCHLUSS or tag.weekday() >= 5:
        von += 1
    bis = von + tmax - tmin
    n, d, f, t = 0, tag, None, None
    for _ in range(KASSE_SUCHLAUF):
        d += dt.timedelta(days=1)
        if ist_kassen_werktag(d):
            n += 1
            if n == von:
                f = d
            if n == bis:
                t = d
                break
    if f is None or t is None:
        raise ValueError(f"Kassen-Fenster für {tag} {stunde} Uhr nicht berechenbar")
    return f, t


def kassen_letzter_bestelltag(lieferdatum, transit=None):
    """Letzter Werktag, an dem eine Bestellung VOR dem Bestellschluss (12 Uhr) laut Kasse noch bis zum Lieferdatum ankommt (Ende des Fensters ≤ Lieferdatum).
    Beispiel: Lieferdatum Do 24.12.2026 → Mo 21.12. (Mi 23.–Do 24.12.); schon Di 22.12. 10 Uhr zeigt die Kasse 24.–28.12."""
    d = lieferdatum
    for _ in range(60):
        if ist_kassen_werktag(d):
            try:
                if kassen_fenster(d, KASSE_SCHLUSS - 1, transit)[1] <= lieferdatum:
                    return d
            except ValueError:
                pass
        d -= dt.timedelta(days=1)
    raise ValueError(f"kein letzter Bestelltag für {lieferdatum} gefunden")


def letzter_werktag_bis(d):
    """d selbst, wenn Werktag der Kasse, sonst der Werktag davor (Sa/So/Feiertag → vorsichtig zurück; so nennt kein Text einen Bestelltag, an dem die Kasse nicht annimmt)."""
    for _ in range(10):
        if ist_kassen_werktag(d):
            return d
        d -= dt.timedelta(days=1)
    raise ValueError(f"kein Werktag vor {d}")


def jetzt_ch():
    """Aktuelle Schweizer Zeit (Datum + Uhrzeit, ohne Zeitzone). zoneinfo; fehlt die Zeitzonen-Datenbank, gilt die EU-Sommerzeitregel von Hand."""
    u = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime.now(ZoneInfo("Europe/Zurich")).replace(tzinfo=None)
    except Exception:  # noqa: BLE001
        return u + dt.timedelta(hours=2 if sommerzeit_utc(u) else 1)


def sommerzeit_utc(u):
    """EU-Regel: Sommerzeit von letztem So im März 01:00 UTC bis letztem So im Oktober 01:00 UTC."""
    def letzter_sonntag(jahr, monat):
        d = dt.datetime(jahr, monat, 31 if monat in (3, 10) else 30, 1, 0)
        while d.weekday() != 6:
            d -= dt.timedelta(days=1)
        return d
    return letzter_sonntag(u.year, 3) <= u < letzter_sonntag(u.year, 10)


def datum_text_fr(d):
    return f"{WOCHENTAG_FR[d.weekday()]} {d.day} {MONAT_FR[d.month - 1]}"


def text_felder(fen, datum):
    """Die Felder für alle Datumstexte (Band, Satz) — DE und FR — GERECHNET aus der Kassen-Regel, nie aus der Config:
    schnell_bis_text = letzter Bestelltag (Werktag), schluss_text = Bestellschluss, kassen_bis_text = Ende des Kassen-Fensters für eine Bestellung kurz vor dem Schluss.
    Liegt dieses Ende nach dem Anlass, gibt es KEINEN Text (ValueError → Befund): der Text würde etwas versprechen, das die Kasse nicht zeigt."""
    tag = letzter_werktag_bis(fen["schnell_bis"])
    _, bis = kassen_fenster(tag, KASSE_SCHLUSS - 1)
    if bis > datum:
        raise ValueError(f"Kasse zeigt für eine Bestellung am {tag} vor {KASSE_SCHLUSS} Uhr {bis} — nach dem Anlass {datum}")
    return {"schnell_bis_text": datum_text(tag), "schluss_text": f"{KASSE_SCHLUSS} Uhr",
            "kassen_bis_text": f"{bis.day}. {MONAT[bis.month - 1]}",
            "schnell_bis_text_fr": datum_text_fr(tag), "schluss_text_fr": f"{KASSE_SCHLUSS} h",
            "kassen_bis_text_fr": f"{bis.day} {MONAT_FR[bis.month - 1]}"}


def plus_werktage(tag, n):
    d = tag
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def erster_tag_zu_spaet(datum, wt):
    """Erster Kalendertag d, an dem plus_werktage(d, wt) > datum (ab hier ist eine Zusage von wt Werktagen zu spät)."""
    d = datum - dt.timedelta(days=wt * 2 + 14)
    while plus_werktage(d, wt) <= datum:
        d += dt.timedelta(days=1)
    return d


def datum_text(d):
    return f"{WOCHENTAG[d.weekday()]}, {d.day}. {MONAT[d.month - 1]}"


def hinweis_fenster(datum, wt, fest=None):
    """→ dict mit ab / kipptag / schnell_bis (date) für einen Anlass, aus der Kalibrierung in data/anlass_kollektionen.json.
    fest (08.12.2026): FREIGEGEBENE schriftliche Zusage des Lieferanten (z. B. Fortura: «22.12. bestellt – 24.12. geliefert»; zusage_bis() gibt sie nur mit «frei»: true heraus)
    als letzter Bestelltag der schnellen Ware; ersetzt NUR schnell_bis (ab/kipptag gehören der langsamen Ware und bleiben), gilt nur als echtes Datum VOR dem Anlass — alles andere
    wird ignoriert (dann rechnet die Kalibrierung wie bisher, die vorsichtigere Fassung). Die Zusage geht nie weiter, als die Kasse sie trägt:
    schnell_bis = min(Zusage, kassen_letzter_bestelltag(Anlass)). Mit gültiger Zusage trägt das Ergebnis zusätzlich den Schlüssel schnell_bis_fest=True; ohne Zusage bleibt es bei den
    drei Schlüsseln."""
    f = {"ab": erster_tag_zu_spaet(datum, wt["zusage_langsam_max"]),
         "kipptag": erster_tag_zu_spaet(datum, wt["langsam"]),
         "schnell_bis": erster_tag_zu_spaet(datum, wt["schnell"]) - dt.timedelta(days=1)}
    if isinstance(fest, dt.date) and not isinstance(fest, dt.datetime) and fest < datum:
        f["schnell_bis"], f["schnell_bis_fest"] = min(fest, kassen_letzter_bestelltag(datum)), True
    return f


ZUSAGE_FENSTER_TAGE = 60   # «bis» muss in den 60 Tagen VOR dem Anlass liegen — sonst ist es ein Tippfehler (z. B. falsches Jahr), kein Datum


def zusage_bis(tab, datum):
    """→ (date | None, Befundtext | None): letzter Bestelltag der schnellen Ware laut FREIGEGEBENER Lieferanten-Zusage für den Anlass mit diesem Datum
    (data/anlass_kollektionen.json → «schnell_bis_zusage»: {"JJJJ-MM-TT des Anlasses": {"bis": "JJJJ-MM-TT", "frei": true|false, "quelle": "…"}}).
    Keine Zusage → (None, None). «frei» ist Vorgabe false: die Zusage bleibt dokumentiert, wirkt aber nicht (kein Befund). Ein kaputter Eintrag (kein Objekt, kein/ungültiges «bis»,
    «bis» nicht in den 60 Tagen vor dem Anlass) → (None, Befundtext), auch wenn «frei» noch false ist (Tippfehler früh finden): die Wache rechnet dann vorsichtig wie bisher UND meldet ihn.
    Eine abgelaufene, aber plausible Zusage (bis < heute) ist kein Befund — sie läuft einfach aus."""
    alle = tab.get("schnell_bis_zusage")
    if alle is None:
        return None, None
    if not isinstance(alle, dict):
        return None, "schnell_bis_zusage ist kein Objekt ({JJJJ-MM-TT des Anlasses: {bis, frei, quelle}})"
    z = alle.get(datum.isoformat())
    if z is None:
        return None, None
    name = f"schnell_bis_zusage[{datum.isoformat()}]"
    if not isinstance(z, dict):
        return None, f"{name} ist kein Objekt ({{bis, frei, quelle}})"
    try:
        d = dt.date.fromisoformat(str(z["bis"]))
    except (KeyError, TypeError, ValueError):
        return None, f"{name} hat kein gültiges «bis» (JJJJ-MM-TT)"
    if d >= datum:
        return None, f"{name}: «bis» {d} liegt nicht vor dem Anlass {datum}"
    if d < datum - dt.timedelta(days=ZUSAGE_FENSTER_TAGE):
        return None, f"{name}: «bis» {d} liegt mehr als {ZUSAGE_FENSTER_TAGE} Tage vor dem Anlass {datum} (Tippfehler?)"
    if z.get("frei") is not True:
        return None, None
    return d, None


def zusagen_auswerten(tab):
    """→ ({JJJJ-MM-TT des Anlasses: date | None}, [Befunde]) für ALLE Anlass-Daten der Tabelle, ein Befund je Eintrag genau EINMAL (die Tabelle führt dasselbe Datum bei vielen
    Anlass-Zeilen); dazu Einträge in schnell_bis_zusage, die zu keinem Anlass passen (Tippfehler im Schlüssel)."""
    fest, befunde = {}, []
    for a in tab["anlaesse"]:
        iso = a["datum"]
        if iso in fest:
            continue
        d, fehler = zusage_bis(tab, dt.date.fromisoformat(iso))
        fest[iso] = d
        if fehler and fehler not in befunde:
            befunde.append(fehler)
    alle = tab.get("schnell_bis_zusage")
    if isinstance(alle, dict):
        for k in alle:
            if k not in fest:
                befunde.append(f"schnell_bis_zusage[{k}] passt zu keinem Anlass der Tabelle")
    return fest, befunde


def zusage_info(tab, datum):
    """Eine Berichtszeile zur Zusage dieses Anlasses (oder None): ob sie wartet, wirkt, und wie weit die Kasse sie trägt."""
    z = (tab.get("schnell_bis_zusage") or {}).get(datum.isoformat()) if isinstance(tab.get("schnell_bis_zusage"), dict) else None
    if not isinstance(z, dict):
        return None
    try:
        bis = dt.date.fromisoformat(str(z["bis"]))
        kasse = kassen_letzter_bestelltag(datum)
    except (KeyError, TypeError, ValueError):
        return None
    wirkt = z.get("frei") is True
    return (f"Zusage bis {bis} {'WIRKT (frei)' if wirkt else 'wartet auf Freigabe (frei: false)'} · Kasse trägt höchstens bis {kasse} {KASSE_SCHLUSS} Uhr"
            f"{' → gilt ' + str(min(bis, kasse)) if wirkt else ''}")


def hinweis_eintrag(a, datum, f, link, link_texte=None, mit=False):
    """Ein Eintrag im Metafeld (Liquid vergleicht Zahlen JJJJMMTT, Texte sind fertig formatiert).
    29.11.2026 (Gegenprobe): mit_datum — ohne Freigabe zeigt die Box weder «Rechtzeitig» noch ein Datum, nur «Am schnellsten … Lieferdatum zeigt die Kasse»;
    link_text = Anzeigename des Ziels aus tab["link_texte"]. 08.12.2026: schnell_bis_text nennt den letzten BESTELLTAG (Werktag), nie einen Sonntag."""
    z = lambda d: d.strftime("%Y%m%d")  # noqa: E731
    return {"tag": a["hinweis_tag"], "anlass": a["anlass"], "datum": z(datum), "datum_text": datum_text(datum),
            "ab": z(f["ab"]), "kipptag": z(f["kipptag"]), "schnell_bis": z(f["schnell_bis"]),
            "schnell_bis_text": datum_text(letzter_werktag_bis(f["schnell_bis"])), "link": f"/collections/{link}" if link else "",
            "link_text": (link_texte or {}).get(link, "") if link else "", "mit_datum": bool(mit)}


def top_schnell(prods, n=12):
    """(alle obersten n aktiven schnell?, Zahl schnell unter den obersten n aktiven)."""
    akt = [p for p in prods if p[1]][:n]
    k = sum(1 for p in akt if p[2])
    return (len(akt) > 0 and k == len(akt)), k


def schnell(tags, sku):
    t = set(tags or [])
    return bool({"ch-lager", "schweiz-versand"} & t) or (sku or "").lower().startswith("fortura")


PROFIL_SCHNELL = "CH-Lager"


def schnell_profil(tags, sku, profil):
    """Schnell nur, wenn Tag/SKU UND Versandprofil der 1. Variante «CH-Lager» sagen (die Kasse folgt dem Profil)."""
    return schnell(tags, sku) and (profil or "") == PROFIL_SCHNELL


# 14.10.2026 (MEHR-KAEUFER S2a): GEMESSEN — oben auf /collections/halloween standen 0 ganze Kostüme in den Top 24
# (abgeschnittene Hand, Horrorpuppe, blutiges Herz, Theaterblut …), obwohl 57 ganze Kostüme ab Schweizer Lager da waren
# (erstes auf Platz 37). Innerhalb der schnellen Ware gilt für Kollektionen mit «kostuem_zuerst» ein zweiter Schlüssel:
#   0 ganzes Kostüm (Titel «Kostüm» UND Auswahl Grösse) · 1 Kostüm in Einheitsgrösse · 2 Zubehör · 3 Deko/Blut/Spielzeug.
# Klasse 3 nach Typ und Titel, NIE nach dem Tag «kostuem-accessoire» (den tragen auch Hand, Herz und Puppe).
# In Klasse 0 abwechselnd Kinder/Damen/Herren/Unisex (sonst 11 von 12 Hexe/Vampirin, Simulation 14.10.).
KOSTUEM_RE = re.compile(r"kost(ü|ue)m", re.I)
GROESSE_OPT = {"grösse", "größe", "groesse", "grosse", "size"}
DEKO_TYP = {"Partydeko & Ballone", "Spielzeug & Spiele"}
DEKO_RE = re.compile(r"\bblut|abgeschnitten|kreiss(ä|ae)ge|horrorpuppe|schl(ä|ae)ger|theaterblut|\bleiche\b|\bsarg\b", re.I)
GRUPPEN = ("kinderkostuem", "damenkostuem", "herrenkostuem", "unisexkostuem")


def kostuem_klasse(titel, typ, optionen, tags=()):
    """→ (Klasse 0–3, Gruppe für die Mischung in Klasse 0)."""
    t = titel or ""
    gruppe = next((g for g in GRUPPEN if g in set(tags or ())), "andere")
    if KOSTUEM_RE.search(t):
        return (0 if {(o or "").strip().lower() for o in optionen or []} & GROESSE_OPT else 1), gruppe
    if (typ or "") in DEKO_TYP or DEKO_RE.search(t):
        return 3, gruppe
    return 2, gruppe


def gemischt(produkte):
    """Klasse-0-Kostüme reihum nach Gruppe (Reihenfolge innerhalb der Gruppe bleibt)."""
    toepfe, reihe = {}, []
    for p in produkte:
        g = p[4][1]
        if g not in toepfe:
            toepfe[g] = []
            reihe.append(g)
        toepfe[g].append(p)
    out = []
    while any(toepfe.values()):
        for g in reihe:
            if toepfe[g]:
                out.append(toepfe[g].pop(0))
    return out


def kaufbar_von(p):
    """6. Tupelfeld = kaufbar (Bestand > 0 oder nicht getrackt). Fehlt das Feld (alte Aufrufer, Tests), gilt die Ware als kaufbar."""
    return p[5] if len(p) > 5 else True


def ziel_reihenfolge(produkte, kostuem_zuerst=False):
    """produkte: [(id, aktiv, schnell[, titel, (klasse, gruppe)[, kaufbar]])] in aktueller Ordnung → stabile Aufteilung:
    kaufbar+schnell · kaufbar+langsam · ausverkauft (schnell vor langsam) · inaktiv. kostuem_zuerst: schnelle kaufbare aktive zusätzlich
    nach kostuem_klasse (stabil).
    21.10.2026 (Spähtrupp wf_3b017e9f, GEMESSEN): nach der Fortura-Bestandsumstellung vom 20.10. standen in /collections/halloween 11 von 24,
    in kostueme-ch-lager 11 von 24 und in blitzversand-schweiz 10 von 24 Produkten auf «Momentan ausverkauft» — die Sortierung kannte nur
    Typ/Lager, nie Kaufbarkeit; auf Platz 1 und 2 zwei ausverkaufte Hexen-Kostüme. Ausverkauftes bleibt sichtbar, steht aber hinten."""
    aktiv = [p for p in produkte if p[1]]
    gut = [p for p in aktiv if kaufbar_von(p)]
    aus = [p for p in aktiv if not kaufbar_von(p)]
    a = [p for p in gut if p[2]]
    if kostuem_zuerst:
        a = sorted(a, key=lambda p: p[4][0] if len(p) > 4 else 2)
        k0 = [p for p in a if len(p) > 4 and p[4][0] == 0]
        a = gemischt(k0) + [p for p in a if not (len(p) > 4 and p[4][0] == 0)]
    b = [p for p in gut if not p[2]]
    c = [p for p in aus if p[2]] + [p for p in aus if not p[2]]
    d = [p for p in produkte if not p[1]]
    return sofort_zuerst(a + b + c + d)


def sofort_zuerst(produkte):
    """15.12.2026 (Verkaufs-Hebel-Recherche wf_7b8715b0): die Geschenkkarte (Tag geschenkkarte, Feld [6]) kommt per E-Mail am Wunschtag und ist damit als
    einziges Produkt IMMER rechtzeitig — sie stand in weihnachten-2026 auf Platz 8 hinter CJ-Deko. Aktive Sofort-Produkte zuerst, sonst stabil."""
    s = [p for p in produkte if p[1] and len(p) > 6 and p[6]]
    return [p[0] for p in s + [p for p in produkte if p not in s]]


def kaufbar_reihenfolge(produkte):
    """Nur die Kaufbarkeit, sonst stabil: kaufbare aktive · ausverkaufte aktive · Entwürfe. Für dauerhaft gepflegte MANUAL-Kollektionen
    (Tabelle: kaufbar_dauerhaft), deren Reihenfolge sonst nicht angetastet wird (blitzversand-schweiz, Startseiten-Reihe)."""
    gut = [p[0] for p in produkte if p[1] and kaufbar_von(p)]
    aus = [p[0] for p in produkte if p[1] and not kaufbar_von(p)]
    return gut + aus + [p[0] for p in produkte if not p[1]]


def lade(gql, handle):
    c = gql('query($h:String!){ collectionByHandle(handle:$h){ id title sortOrder } }', {"h": handle}).get("collectionByHandle")
    if not c:
        return None, []
    out, cur = [], None
    while True:
        d = gql('query($id:ID!,$c:String){ collection(id:$id){ products(first:250, after:$c, sortKey:COLLECTION_DEFAULT){ '
                'pageInfo{hasNextPage endCursor} nodes{ id title status tags productType totalInventory tracksInventory options{ name } '
                'variants(first:1){ nodes{ sku deliveryProfile{ name } } } } } } }',
                {"id": c["id"], "c": cur})
        pg = d["collection"]["products"]
        for p in pg["nodes"]:
            v0 = (p["variants"]["nodes"] or [{}])[0] or {}
            sku = v0.get("sku") or ""
            prof = (v0.get("deliveryProfile") or {}).get("name")
            kaufbar = (not p.get("tracksInventory")) or (p.get("totalInventory") or 0) > 0
            out.append((p["id"], p["status"] == "ACTIVE", schnell_profil(p["tags"], sku, prof), p["title"],
                        kostuem_klasse(p["title"], p.get("productType"), [o["name"] for o in p.get("options") or []], p["tags"]),
                        kaufbar, "geschenkkarte" in (p["tags"] or [])))   # 15.12.2026: [6] sofort = kommt per E-Mail, rechtzeitig zu jedem Anlass
        if not pg["pageInfo"]["hasNextPage"]:
            return c, out
        cur = pg["pageInfo"]["endCursor"]


def ledger_alt(handle):
    if not os.path.exists(LEDGER):
        return None
    alt = None
    for z in open(LEDGER, encoding="utf-8"):
        t = z.rstrip("\n").split("\t")
        if len(t) >= 3 and t[0] == handle and t[1] == "vorher":
            alt = t[2]
        if len(t) >= 3 and t[0] == handle and t[1] == "zurueck":
            alt = None
    return alt


KOPF = 600   # 21.10.2026: bei grossen Kollektionen (kostueme-ch-lager 1'673, blitzversand-schweiz 2'942) nur die vordersten Plätze bewegen — Job-Last, und hinten sieht niemand nach


def umsortieren(gql, c, ziel, alt_sort, kopf=KOPF):
    if c["sortOrder"] != "MANUAL":
        r = gql('mutation($i:CollectionInput!){ collectionUpdate(input:$i){ userErrors{ message } } }',
                {"i": {"id": c["id"], "sortOrder": "MANUAL"}})
        if (r.get("collectionUpdate") or {}).get("userErrors"):
            return f"Sortierung nicht umgestellt: {r['collectionUpdate']['userErrors']}"
        with open(LEDGER, "a", encoding="utf-8") as f:
            f.write(f"{c['handle'] if 'handle' in c else ''}\tvorher\t{alt_sort}\t{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}\n")
    moves = [{"id": pid, "newPosition": str(i)} for i, pid in enumerate(ziel[:kopf])]
    for k in range(0, len(moves), 250):
        r = gql('mutation($id:ID!,$m:[MoveInput!]!){ collectionReorderProducts(id:$id, moves:$m){ job{ id done } userErrors{ message } } }',
                {"id": c["id"], "m": moves[k:k + 250]})
        rr = r.get("collectionReorderProducts") or {}
        if rr.get("userErrors"):
            return f"Umsortieren abgelehnt: {rr['userErrors']}"
        job = (rr.get("job") or {}).get("id")
        for _ in range(30):
            if not job:
                break
            j = gql('query($id:ID!){ job(id:$id){ done } }', {"id": job}).get("job") or {}
            if j.get("done"):
                break
            time.sleep(2)
    return None


def _gql():
    try:
        from kaufwille_zeile import gql   # wartet bei Drosselung statt aufzugeben
    except Exception:  # pragma: no cover
        from seo_autopilot import gql
    return gql


def shop_id(gql):
    return gql("{ shop { id } }")["shop"]["id"]


def metafeld_lesen(gql):
    m = gql('{ shop { metafield(namespace:"%s", key:"%s"){ value updatedAt } } }' % (META_NS, META_KEY))["shop"]["metafield"]
    if not m:
        return None, None
    try:
        return json.loads(m["value"]), m["updatedAt"]
    except Exception:
        return {"_kaputt": m["value"][:80]}, m["updatedAt"]


def metafeld_schreiben(gql, wert):
    """wert None → löschen (Hinweis aus). Sonst JSON setzen. → Fehlertext oder None."""
    sid = shop_id(gql)
    if wert is None:
        r = gql('mutation($m:[MetafieldIdentifierInput!]!){ metafieldsDelete(metafields:$m){ deletedMetafields{ key } '
                'userErrors{ message } } }', {"m": [{"ownerId": sid, "namespace": META_NS, "key": META_KEY}]})
        e = (r.get("metafieldsDelete") or {}).get("userErrors")
        return f"Löschen abgelehnt: {e}" if e else None
    r = gql('mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){ metafields{ key } userErrors{ message } } }',
            {"m": [{"ownerId": sid, "namespace": META_NS, "key": META_KEY, "type": "json",
                    "value": json.dumps(wert, ensure_ascii=False)}]})
    e = (r.get("metafieldsSet") or {}).get("userErrors")
    return f"Setzen abgelehnt: {e}" if e else None


def block_im_theme(gql):
    """True/False: steht der Hinweis-Block (Marke + Metafeld-Zugriff) in der LIVE-Datei templates/product.json?"""
    t = gql('query($id:ID!){ theme(id:$id){ role files(filenames:["templates/product.json"], first:1){ nodes{ '
            'body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }', {"id": THEME})["theme"]
    nodes = (t or {}).get("files", {}).get("nodes") or []
    if not nodes:
        return False
    c = nodes[0]["body"]["content"]
    return BLOCK_MARKE in c and f"metafields.{META_NS}.{META_KEY}" in c and MARKE_PROFIL in c


def zubehoer_abgleich(gql):
    """Zeichen «kostuem-ch-zubehoer» = ch-lager UND (peruecke ODER kostuem-hut). Hängt an der Regel von kostueme-ch-lager
    (statt der beiden Lieferanten-übergreifenden Tags). Setzt/entfernt nur mit SCHARF. → (gesetzt, entfernt, soll, ist)."""
    soll, ist, cur = set(), set(), None
    q = " OR ".join(f"tag:'{t}'" for t in ZUBEHOER_QUELLE + (ZUBEHOER_TAG,))
    while True:
        d = gql('query($c:String,$q:String!){ products(first:250, after:$c, query:$q){ pageInfo{ hasNextPage endCursor } '
                'nodes{ id tags title } } }', {"c": cur, "q": q})["products"]
        for p in d["nodes"]:
            t = set(p["tags"])
            # 14.10.2026: «kostuem-hut» steht auf der ganzen Fortura-Gruppe «Hüte/Kopfbedeckung», auch auf Wintermützen
            # (GEMESSEN: «Wintermütze für Kinder leuchtende LED Weihnachten» auf Platz 3 von kostueme-ch-lager).
            if "ch-lager" in t and t & set(ZUBEHOER_QUELLE) and not KEIN_KOSTUEM_RE.search(p.get("title") or ""):
                soll.add(p["id"])
            if ZUBEHOER_TAG in t:
                ist.add(p["id"])
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    add, weg = sorted(soll - ist), sorted(ist - soll)
    add, weg = [x for x in add if not gesperrt(x)], [x for x in weg if not gesperrt(x)]   # Werbetest-Sperre (13.10.)
    n_add = n_weg = 0
    if SCHARF:
        for ids, mut, art in ((weg, "tagsRemove", "weg"), (add, "tagsAdd", "neu")):
            for i in range(0, len(ids), 20):
                teil = ids[i:i + 20]
                q2 = "mutation{" + " ".join(f'a{j}:{mut}(id:"{x}",tags:["{ZUBEHOER_TAG}"]){{userErrors{{message}}}}'
                                           for j, x in enumerate(teil)) + "}"
                r = gql(q2)
                with open(LEDGER_ZUBEHOER, "a", encoding="utf-8") as f:
                    for j, x in enumerate(teil):
                        if not (r.get(f"a{j}") or {}).get("userErrors", ["?"]):
                            f.write(f"{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}\t{art}\t{x}\n")
                            if art == "neu":
                                n_add += 1
                            else:
                                n_weg += 1
    return n_add, n_weg, len(soll), len(ist)


# ---- 14.10.2026 (MEHR-KAEUFER S2 b/c): Band + Kollektionssatz im Endspurt, danach zurück -------------------------------
# GEMESSEN 14.10.: keiner der 5 Bandtexte hatte einen Link; «halloween» hatte einen Last-Minute-Satz ohne Datum,
# «kostueme-ch-lager» gar keinen. Ein DATUM («bis Mo, 26. Okt. bestellt …») steht erst drin, wenn die erste echte
# Fortura-Bestellung zugestellt ist (Tor dropship/_fortura_probe_ok.json) — vorher nur «Lieferdatum in der Kasse».
LEDGER_BAND = os.path.join(REPO, "dropship", "_anlass_band.tsv")
LEDGER_SATZ = os.path.join(REPO, "dropship", "_anlass_satz.tsv")
PROBE_TOR = os.path.join(REPO, "dropship", "_fortura_probe_ok.json")
BAND_DATEI = "sections/header-group.json"


def endspurt(fen, heute, stunde=None):
    """Heute im Fenster [Hinweis ab, schnell_bis]? Mit `stunde` (Schweizer Zeit) endet es am letzten Bestelltag um den Bestellschluss (12 Uhr) — der Text nennt genau diese Uhrzeit;
    ohne `stunde` zählt der ganze Tag (Altverhalten, Aufseher-Lauf zu beliebiger Zeit)."""
    if not (fen["ab"] <= heute <= fen["schnell_bis"]):
        return False
    if stunde is not None and heute == fen["schnell_bis"] and stunde >= KASSE_SCHLUSS:
        return False
    return True


def mit_datum():
    """Das Tor: erste echte Fortura-Zustellung belegt → dropship/_fortura_probe_ok.json {"ok": true}. Es schaltet das Datum auch dort ein, wo eine Zusage vorhanden, aber nicht freigegeben ist (datum_freigegeben)."""
    try:
        return bool(json.load(open(PROBE_TOR, encoding="utf-8")).get("ok"))
    except Exception:
        return False


def datum_freigegeben(fen):
    """Darf ein Datum auf Band/Satz stehen? JA mit einer freigegebenen Zusage (das Fenster trägt schnell_bis_fest, siehe zusage_bis) ODER mit dem offenen Tor — ODER-verknüpft: ein offenes Tor schaltet
    das vorsichtige Datum (Kalibrierung, laut Kasse bis 18.12.) auch bei vorhandener, nicht freigegebener Zusage ein. Sonst NEIN."""
    return bool(fen.get("schnell_bis_fest")) or mit_datum()


def text_soll(cfg, eintrag):
    """cfg: {"text": …, "text_datum": … {schnell_bis_text} {schluss_text} {kassen_bis_text} …} → fertiger Text. Datum nur, wenn eintrag["datum_frei"] (datum_freigegeben). Absichtlich STRENG:
    fehlt die Freigabe-Angabe im eintrag (z. B. der leere eintrag des Rückbaus nach dem Anlass), ist das ein KeyError — ein Text wird nur gebaut, wenn die Wache weiss, ob ein Datum stehen darf."""
    return cfg["text_datum"].format(**eintrag) if eintrag["datum_frei"] and cfg.get("text_datum") else cfg["text"]


def text_soll_fr(cfg, eintrag):
    """Die französische Fassung zu text_soll(): None, wenn die Config keine führt (dann pflegt die Wache keine Übersetzung für diesen Block)."""
    if eintrag["datum_frei"] and cfg.get("text_datum_fr"):
        return cfg["text_datum_fr"].format(**eintrag)
    return cfg.get("text_fr")


def fr_link(link):
    """Deutscher Pfad → französischer Pfad der Landeseite (/collections/x → /fr/collections/x)."""
    return ("/fr" + link) if isinstance(link, str) and link.startswith("/") and not link.startswith("/fr/") else (link or "")


def theme_datei(gql, name):
    t = gql('query($id:ID!){ theme(id:$id){ files(filenames:["%s"], first:1){ nodes{ body{ ... on OnlineStoreThemeFileBodyText{ '
            'content } } } } } }' % name, {"id": THEME})["theme"]
    return t["files"]["nodes"][0]["body"]["content"]


def json_teile(c):
    k = c.find("{", c.find("*/")) if c.lstrip().startswith("/*") else c.find("{")
    return c[:k], json.loads(c[k:])


def ledger_offen(pfad, schluessel):
    """Letzte «vorher»-Zeile für schluessel ohne spätere «zurueck»-Zeile → [Felder…] oder None."""
    offen = None
    if os.path.exists(pfad):
        for z in open(pfad, encoding="utf-8"):
            t = z.rstrip("\n").split("\t")
            if len(t) >= 3 and t[1] == schluessel:
                offen = t[3:] if t[2] == "vorher" else (None if t[2] == "zurueck" else offen)
    return offen


def ledger_zeile(pfad, schluessel, art, *felder):
    with open(pfad, "a", encoding="utf-8") as f:
        f.write("\t".join([f"{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}", schluessel, art,
                           *[str(x).replace("\t", " ").replace("\n", " ") for x in felder]]) + "\n")


def danach_modus(cfg):
    """→ (modus, text, link) zu cfg["danach"]: «alt» (die Config führt KEIN «danach» → der gemerkte Alt-Stand aus dem Ledger kommt zurück, Altverhalten), «text» (danach.text + danach.link
    gelten nach dem Endspurt), «fehler» («danach» steht in der Config, ist aber leer/kein Objekt/ohne Text — KEIN stiller Rückfall auf den Alt-Stand, die Wache meldet einen Befund)."""
    if "danach" not in cfg:
        return "alt", None, None
    d = cfg["danach"]
    if isinstance(d, dict) and isinstance(d.get("text"), str) and d["text"].strip() and isinstance(d.get("link", ""), str):
        return "text", d["text"], d.get("link", "")
    return "fehler", None, None


def band_soll(cfg, eintrag, im_endspurt, offen):
    """→ (text, link) oder None (nichts zu setzen). Im Endspurt der Soll-Text (Datum nur mit Freigabe, eintrag["datum_frei"]); danach (08.12.2026) der Text «danach» aus der Config — auch OHNE
    gemerkten Alt-Stand im Ledger; nur wenn die Config kein «danach» führt, kommt der Alt-Stand aus dem Ledger zurück (ohne ihn gibt es nichts zurückzusetzen). Ein kaputtes «danach» setzt NICHTS."""
    if im_endspurt:
        return (text_soll(cfg, eintrag), cfg["link"])
    modus, text, link = danach_modus(cfg)
    if modus == "text":
        return (text, link)
    if modus == "alt" and offen is not None:
        return (offen[0], offen[1] if len(offen) > 1 else "")
    return None


def fr_soll(cfg, eintrag, im_endspurt, offen_fr):
    """→ ((text_fr, link_fr) | None, Problemtext | None): die französische Fassung, die zum deutschen Soll gehört. None = der Block führt keine FR-Fassung in der Config (kein «text_fr»)
    oder es gibt nichts zu setzen; Problemtext = FR wäre nötig, fehlt aber in der Config («danach_fr»). GRENZE: gab es vor dem Endspurt KEINE französische Fassung, wird beim Zurückstellen auf den
    Alt-Stand auch keine entfernt (translationsRemove ist nicht gebaut) — für den Weihnachts-Block unerheblich: er hat «danach» und eine Alt-Übersetzung."""
    if not cfg.get("text_fr"):
        return None, None
    if im_endspurt:
        return (text_soll_fr(cfg, eintrag), fr_link(cfg["link"])), None
    modus, text, link = danach_modus(cfg)
    if modus == "text":
        d = cfg.get("danach_fr")
        if isinstance(d, dict) and isinstance(d.get("text"), str) and d["text"].strip():
            return (d["text"], d.get("link") or fr_link(link)), None
        return None, "«danach_fr» fehlt in der Config — /fr zeigte sonst weiter den Endspurt-Text"
    if modus == "alt" and offen_fr is not None:
        return (offen_fr[0], offen_fr[1] if len(offen_fr) > 1 else ""), None
    return None, None


FR_VERSUCHE = 6
FR_Q = ('query($i:ID!){ translatableResource(resourceId:$i){ translatableContent{ key value digest } '
        'translations(locale:"fr"){ key value outdated } } }')
FR_M = ('mutation($i:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$i, translations:$t){ userErrors{ message field } } }')


def fr_rid():
    """Übersetzungs-Ressource der Kopfleiste des LIVE-Themes (nie eine feste Theme-Zahl; ohne ermittelbares Theme Fehler = fail-closed)."""
    if not THEME:
        raise RuntimeError("kein Live-Theme ermittelbar")
    return f"gid://shopify/OnlineStoreThemeSectionGroup/header-group?theme_id={THEME.rsplit('/', 1)[-1]}"


def _fr_eins(inhalt, teil):
    c = [x for x in inhalt if teil in x["key"]]
    return c[0] if len(c) == 1 else None


def fr_alt_lesen(gql, block):
    """Der französische Stand von Text und Link des Blocks, wie /fr ihn JETZT ausliefert (auch eine veraltete Übersetzung wird ausgeliefert) → (Text, Link) oder None (keine Übersetzung da).
    Gelesen VOR dem Schreiben des deutschen Textes: trägt der Übersetzungs-Schlüssel einen Hash des Quelltextes (so beschreibt es fr_banner_0312.py), liegt die alte Übersetzung nach dem Schreiben unter dem
    alten, verwaisten Schlüssel — fr_abgleich fände sie dann unter dem neuen Schlüssel nicht mehr (Prüfer 08.12.2026, Mangel 5), und der Rückbau ohne «danach» hätte keinen FR-Alt-Stand."""
    r = gql(FR_Q, {"i": fr_rid()})["translatableResource"]
    ct, cl = _fr_eins(r["translatableContent"], f".{block}.text:"), _fr_eins(r["translatableContent"], f".{block}.link:")
    have = {t["key"]: t for t in r["translations"]}
    alt_t = have.get(ct["key"]) if ct else None
    if not (alt_t and alt_t["value"]):
        return None
    alt_l = have.get(cl["key"]) if cl else None
    return alt_t["value"], (alt_l or {}).get("value", "")


def fr_abgleich(gql, block, de, soll_fr, schl, im_end, offen_fr):
    """Stellt die FR-Übersetzung von Text + Link des Blocks auf soll_fr = (Text, Link), NACHDEM der deutsche Stand `de` = (Text, Link) im Theme steht. → (ok, info).
    Warum nötig: die Übersetzung hängt am Digest des deutschen Textes; ändert er sich, wird sie «outdated» — und trotzdem ausgeliefert (gemessen am Footer). Darum frischer Digest je Lauf
    (idempotent: steht FR schon richtig und nicht veraltet, passiert nichts), Rücklesen nach dem Registrieren. Im Endspurt merkt das Ledger (Schlüssel «…:fr») den alten FR-Stand,
    beim Verlassen des Endspurts wird er geschlossen («zurueck»); ohne «danach» stellt die Wache den alten FR-Stand mit dem deutschen Alt-Stand zurück. Den alten Stand liest band_abgleich VOR dem
    Schreiben des deutschen Textes (fr_alt_lesen); die Suche unter dem Schlüssel des neuen Textes ist hier nur der Rückfall für den Fall, dass der deutsche Text schon stand."""
    rid = fr_rid()
    ct = cl = None
    tr = []
    for _ in range(FR_VERSUCHE):
        r = gql(FR_Q, {"i": rid})["translatableResource"]
        inh, tr = r["translatableContent"], r["translations"]
        ct, cl = _fr_eins(inh, f".{block}.text:"), _fr_eins(inh, f".{block}.link:")
        if ct and (ct["value"] or "").strip() == de[0].strip() and (not de[1] or (cl and (cl["value"] or "").strip() == de[1].strip())):
            break
        time.sleep(3)
    else:
        return False, ("kein Übersetzungs-Schlüssel für den Text des Blocks" if ct is None
                       else "die Übersetzungs-Quelle zeigt den neuen deutschen Text noch nicht")
    have = {t["key"]: t for t in tr}
    plan = []
    for c, wert in ((ct, soll_fr[0]), (cl, soll_fr[1])):
        if c is None or not wert:
            continue
        t = have.get(c["key"])
        if t and t["value"] == wert and not t["outdated"]:
            continue
        plan.append((c, wert))
    if not plan:
        if SCHARF and not im_end and offen_fr is not None:
            ledger_zeile(LEDGER_BAND, schl + ":fr", "zurueck", *soll_fr)
        return True, "FR steht"
    if not SCHARF:
        return False, "FR ≠ Soll — SCHARF=1 registriert"
    if im_end and offen_fr is None:
        alt_t = have.get(ct["key"])
        alt_l = have.get(cl["key"]) if cl else None
        if alt_t and alt_t["value"]:
            ledger_zeile(LEDGER_BAND, schl + ":fr", "vorher", alt_t["value"], (alt_l or {}).get("value", ""))
    rr = (gql(FR_M, {"i": rid, "t": [{"locale": "fr", "key": c["key"], "value": wert, "translatableContentDigest": c["digest"]}
                                      for c, wert in plan]}).get("translationsRegister") or {})
    if rr.get("userErrors"):
        return False, f"nicht registriert: {rr['userErrors']}"
    for _ in range(FR_VERSUCHE):
        time.sleep(2.5)
        have2 = {t["key"]: t for t in gql(FR_Q, {"i": rid})["translatableResource"]["translations"]}
        if all(have2.get(c["key"], {}).get("value") == wert and not have2[c["key"]]["outdated"] for c, wert in plan):
            if not im_end and offen_fr is not None:
                ledger_zeile(LEDGER_BAND, schl + ":fr", "zurueck", *soll_fr)
            return True, "FR registriert"
    return False, "FR: Rücklesen bestätigt nicht"


SICHERUNG_DIR = "/tmp"


def band_schreiben(gql, kopf, j, block, soll):
    """Schreibt Text + Link des Blocks in sections/header-group.json (Rest der Datei unverändert) und liest zurück. → (ok, Fehlertext)."""
    sec = next(x for x in j["sections"].values() if x.get("type") == "header-announcements")
    st = sec["blocks"][block].setdefault("settings", {})
    st["text"], st["link"] = soll
    r = gql('mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){ themeFilesUpsert(themeId:$id, files:$files){ '
            'upsertedThemeFiles{ filename } userErrors{ field message } } }',
            {"id": THEME, "files": [{"filename": BAND_DATEI, "body": {"type": "TEXT",
                                                                     "value": kopf + json.dumps(j, ensure_ascii=False, indent=2) + "\n"}}]})
    if (r.get("themeFilesUpsert") or {}).get("userErrors"):
        return False, f"Band nicht geschrieben: {r['themeFilesUpsert']['userErrors']}"
    for _ in range(8):
        time.sleep(3)
        _, j2 = json_teile(theme_datei(gql, BAND_DATEI))
        s2 = next(x for x in j2["sections"].values() if x.get("type") == "header-announcements")["blocks"][block]["settings"]
        if (s2.get("text", ""), s2.get("link", "")) == soll:
            return True, ""
    return False, "Band: Rücklesen bestätigt nicht"


def band_abgleich(gql, a, fen, eintrag, heute, stunde=None):
    """→ (ok, info). Im Endspurt Soll-Text+Link im Block (Datum nur mit Freigabe), danach der Text «danach» der Config (auch ohne Ledger), ohne «danach» in der Config der alte Stand aus
    dem Ledger; dazu die französische Fassung (fr_abgleich). Nach dem Anlass gilt ein fehlender Block als erledigt (Rückbau durch die Erinnerung); ein leeres/fehlendes «danach» ist ein Befund."""
    cfg = a.get("band")
    if not cfg:
        return True, "kein Band"
    datum = dt.date.fromisoformat(a["datum"])
    c = theme_datei(gql, BAND_DATEI)
    kopf, j = json_teile(c)
    sec = next((x for x in j["sections"].values() if x.get("type") == "header-announcements"), None)
    blk = (sec or {}).get("blocks", {}).get(cfg["block"])
    if not blk:
        if heute > datum:
            return True, "Block nach dem Anlass entfernt — erledigt"
        return False, f"Block {cfg['block']} fehlt in {BAND_DATEI}"
    im_end = endspurt(fen, heute, stunde)
    probleme = []
    if danach_modus(cfg)[0] == "fehler":
        probleme.append("«danach» fehlt oder ist leer/ungültig (Config band.danach: {text, link}) — kein Rückfall auf den Alt-Stand")
    st = blk.setdefault("settings", {})
    ist = (st.get("text", ""), st.get("link", ""))
    schl = f"{a['handle']}:{cfg['block']}"
    offen = ledger_offen(LEDGER_BAND, schl)
    soll = band_soll(cfg, eintrag, im_end, offen)
    ok = True
    if soll is None:
        info = "Band nicht im Endspurt"
    elif ist == soll:
        info = "Band gesetzt" if im_end else ("Band «danach» steht" if offen is None else "Band zurückgesetzt")
        if SCHARF and not im_end and offen is not None:
            ledger_zeile(LEDGER_BAND, schl, "zurueck", *soll)
    elif not SCHARF:
        ok = False
        info = (f"Band ≠ Soll ({ist[0][:40]}…) — SCHARF=1 setzt" if im_end
                else "Band nach dem Endspurt noch nicht «danach»/zurück — SCHARF=1 setzt")
    else:
        if im_end and offen is None:
            if cfg.get("text_fr") and ledger_offen(LEDGER_BAND, schl + ":fr") is None:
                fr_alt = fr_alt_lesen(gql, cfg["block"])          # den französischen Alt-Stand VOR dem deutschen Schreiben merken (textabhängige Schlüssel, Mangel 5)
                if fr_alt:
                    ledger_zeile(LEDGER_BAND, schl + ":fr", "vorher", *fr_alt)
            ledger_zeile(LEDGER_BAND, schl, "vorher", *ist)
        try:
            open(os.path.join(SICHERUNG_DIR, f"header-group.vor-anlass.{int(time.time())}.json"), "w", encoding="utf-8").write(c)
        except OSError:
            pass
        ok, fehler = band_schreiben(gql, kopf, j, cfg["block"], soll)
        info = fehler or ("Band gesetzt (neu)" if im_end else "Band zurückgesetzt")
        if ok and not im_end and offen is not None:
            ledger_zeile(LEDGER_BAND, schl, "zurueck", *soll)
    if ok and soll is not None:
        offen_fr = ledger_offen(LEDGER_BAND, schl + ":fr")
        sfr, fr_problem = fr_soll(cfg, eintrag, im_end, offen_fr)
        if fr_problem:
            probleme.append(fr_problem)
        if sfr is not None:
            fr_ok, fr_info = fr_abgleich(gql, cfg["block"], soll, sfr, schl, im_end, offen_fr)
            if not fr_ok:
                ok = False
            if not fr_ok or fr_info != "FR steht":
                info += f" · FR: {fr_info}"
    if probleme:
        ok = False
        info += " · " + " · ".join(probleme)
    return ok, info


SATZ_RE = lambda tag: re.compile(r'<p data-lux-anlass="%s">.*?</p>' % re.escape(tag), re.S)  # noqa: E731


def satz_abgleich(gql, a, fen, eintrag, heute, stunde=None):
    """→ [(handle, ok, info)]. Markierter Absatz <p data-lux-anlass="…"> in den Kollektionen aus a["satz"]. Der Soll-Absatz wird NUR im Endspurt gebildet (08.12.2026: nach dem Anlass
    ruft main() mit leerem eintrag auf — der Datumstext brauchte seine Felder und stürzte bei offenem Tor mit KeyError ab, der Satz blieb dann stehen)."""
    cfg = a.get("satz")
    if not cfg:
        return []
    im_end = endspurt(fen, heute, stunde)
    out = []
    for h in cfg["kollektionen"]:
        c = gql('query($h:String!){ collectionByHandle(handle:$h){ id descriptionHtml } }', {"h": h}).get("collectionByHandle")
        if not c:
            out.append((h, False, "Kollektion fehlt")); continue
        alt = c["descriptionHtml"] or ""
        rx = SATZ_RE(a["hinweis_tag"])
        schl = f"{h}:satz"
        if im_end:
            soll_p = f'<p data-lux-anlass="{a["hinweis_tag"]}">{text_soll(cfg, eintrag)}</p>'
            if soll_p in alt:
                out.append((h, True, "Satz steht")); continue
            if rx.search(alt):
                neu = rx.sub(lambda m: soll_p, alt, count=1)
            else:
                ersetzt = re.search(cfg.get("ersetzt", r"$^"), alt, re.S) if cfg.get("ersetzt") else None
                if ersetzt:
                    if SCHARF and ledger_offen(LEDGER_SATZ, schl) is None:
                        ledger_zeile(LEDGER_SATZ, schl, "vorher", ersetzt.group(0))
                    neu = alt[:ersetzt.start()] + soll_p + alt[ersetzt.end():]
                else:
                    m = re.search(r"</p>", alt)
                    neu = (alt[:m.end()] + soll_p + alt[m.end():]) if m else soll_p + alt
                    if SCHARF and ledger_offen(LEDGER_SATZ, schl) is None:
                        ledger_zeile(LEDGER_SATZ, schl, "vorher", "")
        else:
            if not rx.search(alt):
                out.append((h, True, "kein Satz (nicht im Endspurt)")); continue
            offen = ledger_offen(LEDGER_SATZ, schl)
            neu = rx.sub(lambda m: (offen[0] if offen else ""), alt, count=1)
        if not SCHARF:
            out.append((h, False, "Satz ≠ Soll — SCHARF=1 schreibt")); continue
        r = gql('mutation($i:CollectionInput!){ collectionUpdate(input:$i){ collection{ descriptionHtml } userErrors{ message } } }',
                {"i": {"id": c["id"], "descriptionHtml": neu}})
        e = (r.get("collectionUpdate") or {}).get("userErrors")
        back = ((r.get("collectionUpdate") or {}).get("collection") or {}).get("descriptionHtml") or ""
        if e:
            out.append((h, False, f"nicht geschrieben: {e}")); continue
        if im_end:
            ok = soll_p in back or (text_soll(cfg, eintrag) in back)
            out.append((h, ok, "Satz gesetzt" if ok else "Satz: Rücklesen findet ihn nicht (Attribut entfernt?)"))
        else:
            ledger_zeile(LEDGER_SATZ, schl, "zurueck", "")
            out.append((h, not rx.search(back), "Satz entfernt"))
    return out


def kostueme_oben(prods, n=12):
    """Zahl ganzer Kostüme (Klasse 0) unter den obersten n aktiven."""
    return sum(1 for p in [p for p in prods if p[1]][:n] if len(p) > 4 and p[4][0] == 0 and kaufbar_von(p))


def ausverkauft_oben(prods, n=24):
    """Zahl ausverkaufter aktiver Produkte unter den obersten n aktiven (Wächter: > AUSVERKAUFT_OBEN_MAX ist ein Befund)."""
    return sum(1 for p in [p for p in prods if p[1]][:n] if not kaufbar_von(p))


AUSVERKAUFT_OBEN_MAX = 3


def front_abgleich(gql):
    """Fanartikel und Wintermützen tragen kein «kostuem-ch-front» (Kollektion «Kostüme ab Schweizer Lager»). Nur mit SCHARF.
    → (gefunden, entfernt)."""
    ids, cur = [], None
    while True:
        d = gql('query($c:String,$q:String!){ products(first:250, after:$c, query:$q){ pageInfo{ hasNextPage endCursor } '
                'nodes{ id title tags } } }', {"c": cur, "q": f"tag:'{FRONT_TAG}'"})["products"]
        ids += [(p["id"], p["title"]) for p in d["nodes"]
                if FAN_TAG in p["tags"] or KEIN_KOSTUEM_RE.search(p["title"] or "")]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    n = 0
    if SCHARF:
        frei = [x for x in ids if not gesperrt(x[0])]
        for i in range(0, len(frei), 20):
            teil = frei[i:i + 20]
            r = gql("mutation{" + " ".join(f'a{j}:tagsRemove(id:"{x[0]}",tags:["{FRONT_TAG}"]){{userErrors{{message}}}}'
                                          for j, x in enumerate(teil)) + "}")
            with open(LEDGER_FRONT, "a", encoding="utf-8") as f:
                for j, x in enumerate(teil):
                    if not (r.get(f"a{j}") or {}).get("userErrors", ["?"]):
                        f.write(f"{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}\tweg {FRONT_TAG}\t{x[0]}\t{x[1]}\n")
                        n += 1
    return len(ids), n


def ist_schnell_zu_spaet(heute, fen, frist_schnell, datum):
    """True, wenn auch die schnelle Ware (Schweizer Lager) nicht mehr rechtzeitig kommt. 08.12.2026: mit Lieferanten-Zusage (fen["schnell_bis_fest"]) zählt ihr Datum
    (heute nach dem letzten Bestelltag), sonst die Kalibrierung (heute + schnell WT liegt nach dem Anlass)."""
    return (heute > fen["schnell_bis"]) if fen.get("schnell_bis_fest") else (frist_schnell > datum)


def band_satz_lauf(gql, a, fen, eintrag, heute, stunde, befunde, zeilen, rueckbau=False):
    """Band + Satz (+FR) eines Anlasses abgleichen; Befunde/Zeilen werden angehängt. Jeder Fehler (auch ein KeyError aus dem Textbau) wird zum Befund statt zum Absturz des Laufs."""
    try:
        ok_b, info_b = band_abgleich(gql, a, fen, eintrag, heute, stunde)
        if not ok_b:
            befunde.append(f"{a['handle']}: {info_b}")
        if not rueckbau:
            zeilen.append(f"| {a['handle']} | {a['datum']} | Band: {info_b} | — |")
        for h_s, ok_s, info_s in satz_abgleich(gql, a, fen, eintrag, heute, stunde):
            if not ok_s:
                befunde.append(f"{h_s}: {info_s}")
            if not rueckbau:
                zeilen.append(f"| {h_s} | {a['datum']} | Satz: {info_s} | — |")
    except Exception as e:  # noqa: BLE001
        befunde.append(f"{a['handle']}: {'Band/Satz-Rückbau' if rueckbau else 'Band/Satz'} gescheitert: {e}"[:200])


def text_eintrag(a, datum, fen, tab, link=""):
    """Der Eintrag, aus dem Band und Satz ihre Texte bauen: das Metafeld-Objekt (Hinweis) + die Datumsfelder aus der Kassen-Regel + datum_frei. Die Datumsfelder werden NUR mit Freigabe berechnet
    (Prüfer 08.12.2026, Mangel 9): ohne Freigabe steht kein Datum, und ein unberechenbares Datum darf den datumlosen Text und den «danach»-Wechsel nicht blockieren. Mit Freigabe wirft text_felder ein
    ValueError, wenn die Kasse für den letzten Bestelltag ein Datum nach dem Anlass zeigt (dann gibt es keinen Datumstext)."""
    frei = datum_freigegeben(fen)
    mit_hb = frei and bool(tab.get("hinweisbox_datum"))
    e = hinweis_eintrag(a, datum, fen, link, tab.get("link_texte"), mit_hb)
    if frei:
        e.update(text_felder(fen, datum))
    e["datum_frei"] = frei
    return e


def band_durchlauf(gql, tab, fest_map, heute, stunde, befunde, zeilen, datum_an, datum_vorbei=None):
    """Band + Satz (+FR) ALLER Anlässe, die eines führen — einmal je (Kollektion, Block, Hinweis-Tag). Gemeinsam für main() (ZUERST, vor der teuren Sortierung: die Aufseher-Läufe vom 05.12. und
    07.12. liefen ins 20-Minuten-Limit; die Umstellung zum Stichtag darf nicht an der Sortierung hängen) und main_band() (--band). → Zahl der geprüften Anlässe.
    datum_an: Anlässe, auf deren Seiten JETZT ein Datum steht — also nur IM Endspurt (Prüfer 08.12.2026, Mangel 6: nach dem Endspurt steht auf Band und Satz kein Datum mehr, und der Kassen-Wächter
    läuft nur, solange eins steht). datum_vorbei (optional): Anlässe mit Freigabe, deren Endspurt vorbei ist (nur für die Ausgabezeile)."""
    wt = tab["lieferung_werktage"]
    gesehen, n = set(), 0
    for a in tab["anlaesse"]:
        if not (a.get("band") or a.get("satz")):
            continue
        schluessel = (a["handle"], (a.get("band") or {}).get("block"), a.get("hinweis_tag"))
        if schluessel in gesehen:
            continue
        gesehen.add(schluessel)
        datum = dt.date.fromisoformat(a["datum"])
        fen = hinweis_fenster(datum, wt, fest_map[a["datum"]])
        n += 1
        if heute > datum:                                    # 14.10.: Band/Satz spätestens jetzt zurück
            if datum_vorbei is not None and datum_freigegeben(fen):
                datum_vorbei.append(f"{a['handle']}: Anlass vorbei")
            band_satz_lauf(gql, a, fen, {}, heute, stunde, befunde, zeilen, rueckbau=True)
        elif heute >= fen["ab"]:
            try:
                eintrag = text_eintrag(a, datum, fen, tab)
            except Exception as e:  # noqa: BLE001
                befunde.append(f"{a['handle']}: Datumstext nicht berechenbar: {e}"[:200])
                continue
            if eintrag["datum_frei"]:
                text = f"{a['handle']} bis {eintrag['schnell_bis_text']}, {eintrag['schluss_text']} (" + ("Zusage frei" if fen.get("schnell_bis_fest") else "Tor offen") + ")"
                if endspurt(fen, heute, stunde):
                    datum_an.append(text)
                elif datum_vorbei is not None:
                    datum_vorbei.append(f"{a['handle']}: Endspurt vorbei, letzter Bestelltag {eintrag['schnell_bis_text']}, {eintrag['schluss_text']}")
            band_satz_lauf(gql, a, fen, eintrag, heute, stunde, befunde, zeilen)
        else:
            zeilen.append(f"| {a['handle']} | {a['datum']} | noch nicht im Fenster (ab {fen['ab']}) | — |")
    return n


def kassen_regel_fehlt(gql, dateien=None):
    """Zeilenstücke der Kassen-Rechnung (KASSEN_REGEL_TEILE), die in einer der Live-Dateien (KASSEN_DATEIEN: drei Produktvorlagen + Warenkorb) NICHT mehr stehen — dann stimmt die Nachbildung dort nicht mehr.
    → [(Datei, Zeilenstück)]; ein Zeilenstück None heisst: die Datei gibt es im Live-Theme nicht. Alle Dateien werden geprüft (nicht nur die erste mit Abweichung); ein Lesefehler (Netz) wirft."""
    fehlt = []
    for d in (KASSEN_DATEIEN if dateien is None else dateien):
        try:
            c = theme_datei(gql, d)
        except IndexError:                                   # keine Datei dieses Namens im Live-Theme
            fehlt.append((d, None))
            continue
        fehlt += [(d, t) for t in KASSEN_REGEL_TEILE if t not in c]
    return fehlt


def kassen_regel_befund(gql):
    """Befundtext zur Kassen-Rechnung in allen Live-Dateien (mit Dateinamen) oder None, wenn überall alle Zeilenstücke stehen. Gemeinsam für main() und main_band()."""
    try:
        fehlt = kassen_regel_fehlt(gql)
    except Exception as e:  # noqa: BLE001
        return f"Kassen-Rechnung nicht prüfbar: {e}"[:160]
    if not fehlt:
        return None
    je_datei = {}
    for d, t in fehlt:
        je_datei.setdefault(d, []).append(t)
    teile = [f"{d} (Datei fehlt)" if None in ts else f"{d} ({len(ts)} von {len(KASSEN_REGEL_TEILE)} Zeilenstücken fehlen)" for d, ts in je_datei.items()]
    bsp = next((t for _, t in fehlt if t), None)
    return ("Kassen-Rechnung im Live-Theme weicht von der Nachbildung ab: " + "; ".join(teile) + (f", z. B. «{bsp[:60]}…»" if bsp else "")
            + " — Datumstexte prüfen (kassen_fenster), erst dann Freigabe lassen")


def datum_stand_zeile(an, vorbei=()):
    """Die Ausgabezeile «ANLASS-DATUM: …»: AN, solange ein Datum auf Band/Satz steht (nur im Endspurt); sonst AUS — mit dem Grund «Endspurt vorbei» (vorbei), sonst «keine Freigabe»."""
    if an:
        return "ANLASS-DATUM: AN — " + "; ".join(an)
    if vorbei:
        return "ANLASS-DATUM: AUS (" + "; ".join(vorbei) + ") — Band und Satz ohne Datum"
    return "ANLASS-DATUM: AUS (keine freigegebene Zusage, Tor zu) — Band und Satz ohne Datum"


def main(nur_hinweis=False, gql=None, tab=None, jetzt=None, simuliert=None):
    """Der Tageslauf. jetzt: erfundene Uhrzeit (Schweizer Zeit) — NUR für Simulation und Tests. simuliert (Vorgabe: True, sobald `jetzt` übergeben wird): schreibt dann weder STAND_HINWEIS
    (dropship/_anlass_hinweis.json) noch BERICHT (dropship/ANLASS-LIEFERZEIT.md) — beide füttern die Ampel und dürfen nie simulierte Stände tragen (Prüfer 08.12.2026, Mangel 1). Nur der Selbsttest
    übergibt simuliert=False, und dann mit umgebogenen Pfaden (Wegwerf-Ordner)."""
    gql = gql or _gql()
    if tab is None:
        tab = json.load(open(TABELLE, encoding="utf-8"))
    wt = tab["lieferung_werktage"]
    simuliert = (jetzt is not None) if simuliert is None else simuliert
    jetzt = jetzt or jetzt_ch()
    heute, stunde = jetzt.date(), jetzt.hour
    zeilen, zahl = [], {"umsortiert": 0, "schon_richtig": 0, "rechtzeitig": 0, "zurueck": 0, "zu_spaet_alles": 0, "fehlt": 0}
    hinweise, cache, befunde_anlass, datum_an, datum_vorbei = {}, {}, [], [], []
    fest_map, zusage_befunde = zusagen_auswerten(tab)         # ein Befund je Eintrag genau einmal (08.12.2026)
    befunde_anlass.extend(zusage_befunde)
    zusage_gemeldet = set()
    if not nur_hinweis:
        band_durchlauf(gql, tab, fest_map, heute, stunde, befunde_anlass, zeilen, datum_an, datum_vorbei)   # ZUERST: vor der Sortierung, die das Zeitlimit des Aufsehers reissen kann

    def laden(h):
        if h not in cache:
            cache[h] = lade(gql, h)
        return cache[h]

    for a in tab["anlaesse"]:
        datum = dt.date.fromisoformat(a["datum"])
        frist_schnell = plus_werktage(heute, wt["schnell"])
        fest = fest_map[a["datum"]]
        if a["datum"] not in zusage_gemeldet:
            zusage_gemeldet.add(a["datum"])
            zi = zusage_info(tab, datum)
            if zi:
                zeilen.append(f"| {a['handle']} | {a['datum']} | {zi} | — |")
        fen = hinweis_fenster(datum, wt, fest)
        schnell_zu_spaet = ist_schnell_zu_spaet(heute, fen, frist_schnell, datum)
        c, prods = laden(a["handle"])
        if not c:
            zahl["fehlt"] += 1; zeilen.append(f"| {a['handle']} | — | Kollektion fehlt | — |"); continue
        c["handle"] = a["handle"]
        n_akt = sum(1 for p in prods if p[1]); n_schnell = sum(1 for p in prods if p[1] and p[2])
        oben_langsam = sum(1 for p in prods[:12] if p[1] and not p[2])
        if heute > datum:
            alt = ledger_alt(a["handle"])
            if alt and c["sortOrder"] == "MANUAL" and not nur_hinweis:
                if SCHARF:
                    gql('mutation($i:CollectionInput!){ collectionUpdate(input:$i){ userErrors{ message } } }',
                        {"i": {"id": c["id"], "sortOrder": alt}})
                    with open(LEDGER, "a", encoding="utf-8") as f:
                        f.write(f"{a['handle']}\tzurueck\t{alt}\t{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}\n")
                zahl["zurueck"] += 1
                zeilen.append(f"| {a['handle']} | {a['datum']} vorbei | Sortierung zurück auf {alt}{'' if SCHARF else ' (TROCKEN)'} | — |")
            continue
        if heute < fen["ab"]:
            # Seite + Kasse zeigen für Direktversand noch ein Datum VOR dem Anlass → nichts zu tun
            zahl["rechtzeitig"] += 1
            zeilen.append(f"| {a['handle']} | {a['datum']} | alles rechtzeitig (Kassen-Zusage Direktversand bis "
                          f"{plus_werktage(heute, wt['zusage_langsam_max'])}; Hinweis/Sortierung ab {fen['ab']}) | {c['sortOrder']} |")
            continue
        if not nur_hinweis:
            if schnell_zu_spaet:
                zahl["zu_spaet_alles"] += 1
                ziel = sofort_zuerst(prods)   # 15.12.2026: nach dem Lager-Bestellschluss bleibt nur die Geschenkkarte rechtzeitig → nach oben
                if [p[0] for p in prods][:KOPF] != ziel[:KOPF]:
                    fehler = umsortieren(gql, c, ziel, c["sortOrder"]) if SCHARF else None
                    zeilen.append(f"| {a['handle']} | {a['datum']} | auch Schweizer Lager zu spät — "
                                  f"{'⚠️ ' + fehler if fehler else 'Geschenkkarte (per E-Mail) nach oben'}{'' if SCHARF else ' (TROCKEN)'} | {c['sortOrder']} |")
                else:
                    zeilen.append(f"| {a['handle']} | {a['datum']} | auch Schweizer Lager zu spät — nichts umgestellt | {c['sortOrder']} |")
            else:
                ziel = ziel_reihenfolge(prods, a.get("kostuem_zuerst", False))
                if [p[0] for p in prods][:KOPF] == ziel[:KOPF] and c["sortOrder"] == "MANUAL":
                    zahl["schon_richtig"] += 1
                    zeilen.append(f"| {a['handle']} | {a['datum']} | schon richtig ({n_schnell} Lager-Artikel im Profil «CH-Lager» oben) | MANUAL |")
                else:
                    fehler = umsortieren(gql, c, ziel, c["sortOrder"]) if SCHARF else None
                    if fehler:
                        zeilen.append(f"| {a['handle']} | {a['datum']} | ⚠️ {fehler} | {c['sortOrder']} |"); continue
                    nach = ""
                    if SCHARF:
                        time.sleep(3)
                        cache.pop(a["handle"], None)
                        _, neu = laden(a["handle"])
                        nach = f" · zurückgelesen: oben 12 = {top_schnell(neu)[1]} Lager-Artikel im Profil"
                    zahl["umsortiert"] += 1
                    zeilen.append(f"| {a['handle']} | {a['datum']} | Kasse zeigt Direktversand bis "
                                  f"{plus_werktage(heute, wt['zusage_langsam_max'])} → Lager-Ware (Profil «CH-Lager») nach oben "
                                  f"({n_schnell} von {n_akt} aktiven; vorher oben 12: {oben_langsam} langsam){nach}"
                                  f"{'' if SCHARF else ' (TROCKEN)'} | {c['sortOrder']} → MANUAL |")
        # 21.10.2026: Wächter «ausverkauft ganz oben» — nach dem Sortieren (SCHARF: zurückgelesen, sonst simuliert) dürfen höchstens
        # AUSVERKAUFT_OBEN_MAX der obersten 24 Produkte ausverkauft sein (sonst Befund; hebt sich selbst auf, wenn Bestand nachkommt).
        if not nur_hinweis and heute >= fen["ab"] and heute <= datum:
            try:
                if SCHARF:
                    cache.pop(a["handle"], None)
                    _, jetzt_p = laden(a["handle"])
                else:
                    by_id = {p[0]: p for p in prods}
                    jetzt_p = [by_id[i] for i in ziel_reihenfolge(prods, a.get("kostuem_zuerst", False))]
                n_aus = ausverkauft_oben(jetzt_p)
                n_kauf = sum(1 for p in jetzt_p if p[1] and kaufbar_von(p))
                if n_aus > AUSVERKAUFT_OBEN_MAX and n_kauf >= 24:
                    befunde_anlass.append(f"{a['handle']}: {n_aus} ausverkaufte Produkte unter den obersten 24 (Soll ≤ {AUSVERKAUFT_OBEN_MAX}) trotz {n_kauf} kaufbaren")
                zeilen.append(f"| {a['handle']} | {a['datum']} | ausverkauft unter den obersten 24: {n_aus} (kaufbar insgesamt {n_kauf}) | — |")
            except Exception as e:  # pragma: no cover
                befunde_anlass.append(f"{a['handle']}: Ausverkauft-Prüfung gescheitert: {e}"[:200])
        if a.get("kostuem_zuerst") and endspurt(fen, heute) and not nur_hinweis:
            cache.pop(a["handle"], None) if SCHARF else None
            _, aktuell = laden(a["handle"])
            n_k = kostueme_oben(aktuell) if SCHARF else kostueme_oben([next(p for p in prods if p[0] == i) for i in
                                                                       ziel_reihenfolge(prods, True)])
            if n_k < 8:
                befunde_anlass.append(f"{a['handle']}: nur {n_k} ganze Kostüme in den obersten 12 (Soll ≥ 8)")
            zeilen.append(f"| {a['handle']} | {a['datum']} | ganze Kostüme oben 12: {n_k} | — |")
        # Hinweis für die Produktseite (einmal je Tag; erste Anlass-Zeile gewinnt)
        tag = a.get("hinweis_tag")
        if tag and tag not in hinweise:
            link = ""
            if heute <= fen["schnell_bis"]:
                for k in a.get("link_kandidaten") or []:
                    if not SCHARF and k == a["handle"] and not nur_hinweis:
                        # Trockenlauf: die Kollektion wäre nach dem Umsortieren oben schnell, wenn es genug schnelle gibt
                        ok = n_schnell >= 12
                    else:
                        _, kp = laden(k)
                        ok = top_schnell(kp)[0]
                    if ok:
                        link = k
                        break
            hinweise[tag] = hinweis_eintrag(a, datum, fen, link, tab.get("link_texte"), datum_freigegeben(fen) and bool(tab.get("hinweisbox_datum")))
            zeilen.append(f"| {a['handle']} | {a['datum']} | Hinweis auf Tag «{tag}» (ohne {MARKE_PROFIL}): "
                          f"{'«kommt erst nach» ' if heute >= fen['kipptag'] else '«nicht garantiert» '}(Kipptag {fen['kipptag']}, "
                          f"schnell bis {fen['schnell_bis']}) · Link {('/collections/' + link) if link else '— (keine Kollektion oben schnell)'} | — |")

    # ---- 21.10.2026: dauerhaft gepflegte MANUAL-Kollektionen (z. B. Startseiten-Reihe blitzversand-schweiz): Ausverkauftes nach hinten, sonst nichts
    if not nur_hinweis:
        for h in tab.get("kaufbar_dauerhaft") or []:
            try:
                c2, p2 = laden(h)
                if not c2:
                    zeilen.append(f"| {h} | dauerhaft | Kollektion fehlt | — |"); continue
                if c2["sortOrder"] != "MANUAL":
                    zeilen.append(f"| {h} | dauerhaft | Sortierung {c2['sortOrder']} (nicht MANUAL) — nicht angefasst | {c2['sortOrder']} |"); continue
                c2["handle"] = h
                ziel2 = kaufbar_reihenfolge(p2)
                if [p[0] for p in p2][:KOPF] == ziel2[:KOPF]:
                    zeilen.append(f"| {h} | dauerhaft | kaufbare Ware schon vorn (ausverkauft oben 24: {ausverkauft_oben(p2)}) | MANUAL |")
                    continue
                fehler2 = umsortieren(gql, c2, ziel2, "MANUAL") if SCHARF else None
                if fehler2:
                    zeilen.append(f"| {h} | dauerhaft | ⚠️ {fehler2} | MANUAL |"); continue
                n_vor = ausverkauft_oben(p2)
                if SCHARF:
                    time.sleep(3)
                    cache.pop(h, None)
                    _, p2n = laden(h)
                    n_nach = ausverkauft_oben(p2n)
                else:
                    n_nach = ausverkauft_oben([next(p for p in p2 if p[0] == i) for i in ziel2])
                zahl["umsortiert"] += 1
                zeilen.append(f"| {h} | dauerhaft | Ausverkauftes nach hinten: oben 24 vorher {n_vor} → nachher {n_nach}{'' if SCHARF else ' (TROCKEN)'} | MANUAL |")
                if n_nach > AUSVERKAUFT_OBEN_MAX and sum(1 for p in p2 if p[1] and kaufbar_von(p)) >= 24:
                    befunde_anlass.append(f"{h}: {n_nach} ausverkaufte Produkte unter den obersten 24 nach dem Sortieren")
            except Exception as e:  # pragma: no cover
                befunde_anlass.append(f"{h}: kaufbar-Sortierung gescheitert: {e}"[:200])

    # ---- Metafeld (Soll) + Wächter (Theme-Block, Metafeld aktuell)
    soll = {"stand": heute.isoformat(), "quelle": "automation/anlass_lieferzeit_wache.py",
            "hinweise": list(hinweise.values())} if hinweise else None
    ist, ist_upd = metafeld_lesen(gql)
    vergleich = lambda x: [h for h in (x or {}).get("hinweise", [])]  # noqa: E731
    mf_fehler = None
    if vergleich(ist) != vergleich(soll) or (soll is None) != (ist is None):
        if SCHARF:
            mf_fehler = metafeld_schreiben(gql, soll)
            ist, ist_upd = metafeld_lesen(gql)
    mf_aktuell = vergleich(ist) == vergleich(soll) and (soll is None) == (ist is None)
    im_theme = block_im_theme(gql)
    befunde = list(befunde_anlass)
    if hinweise and not im_theme:
        befunde.append("Hinweis-Block fehlt in der Live-Datei templates/product.json (Marke LUX-ANLASS-HINWEIS)")
    if datum_an and not nur_hinweis:      # 08.12.2026: ein Datum steht auf einer Seite → die Kassen-Rechnung in ALLEN Live-Dateien (Produktvorlagen + Warenkorb) muss noch die sein, die diese Wache nachbildet
        kassen_befund = kassen_regel_befund(gql)
        if kassen_befund:
            befunde.append(kassen_befund)
    if not mf_aktuell:
        befunde.append(f"Metafeld {META_NS}.{META_KEY} nicht aktuell" + (f" ({mf_fehler})" if mf_fehler else "")
                       + ("" if SCHARF else " — SCHARF=1 schreibt es"))
    zub = fan = None
    if not nur_hinweis:
        try:
            zub = zubehoer_abgleich(gql)
        except Exception as e:  # pragma: no cover
            befunde.append(f"Zubehör-Zeichen nicht abgeglichen: {e}"[:160])
        try:
            fan = front_abgleich(gql)
            if fan[0] - fan[1] > 0:
                befunde.append(f"{fan[0] - fan[1]} Fanartikel/Wintermützen tragen noch «{FRONT_TAG}»" + ("" if SCHARF else " — SCHARF=1 entfernt"))
        except Exception as e:  # pragma: no cover
            befunde.append(f"Fanartikel-Abgleich gescheitert: {e}"[:160])
    stand = {"stand": f"{dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}", "scharf": SCHARF, "hinweise": list(hinweise.values()),
             "metafeld_aktuell": mf_aktuell, "metafeld_updated": ist_upd, "block_im_theme": im_theme, "befunde": befunde,
             "zubehoer": dict(zip(("gesetzt", "entfernt", "soll", "ist_vorher"), zub)) if zub else None,
             "fanartikel_front": dict(zip(("gefunden", "entfernt"), fan)) if fan else None}
    if (SCHARF or nur_hinweis) and not simuliert:
        json.dump(stand, open(STAND_HINWEIS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not nur_hinweis and not simuliert:
        with open(BERICHT, "w", encoding="utf-8") as f:
            f.write(f"# Anlass-Kollektionen: rechtzeitige Ware oben — Stand {dt.datetime.utcnow():%Y-%m-%dT%H:%MZ}\n\n"
                    f"Regel: `automation/anlass_lieferzeit_wache.py`, Tabelle `data/anlass_kollektionen.json` (Schweizer Lager "
                    f"{wt['schnell']} WT, Direktversand {wt['langsam']} WT kalibriert, Kassen-Zusage bis {wt['zusage_langsam_max']} WT). "
                    f"Schnell = Profil «CH-Lager». Geändert wird nur die Reihenfolge, dazu das Metafeld für den Hinweis.\n\n"
                    "| Kollektion | Anlass | Ergebnis | Sortierung |\n|---|---|---|---|\n" + "\n".join(zeilen) + "\n\n"
                    f"Hinweis-Metafeld `{META_NS}.{META_KEY}`: {'aktuell' if mf_aktuell else '⚠️ NICHT aktuell'} · Block im Theme: "
                    f"{'ja' if im_theme else 'NEIN'}" + (f" · Zubehör-Zeichen: +{zub[0]} −{zub[1]} (Soll {zub[2]})" if zub else "")
                    + ("\n\n⚠️ " + "\n⚠️ ".join(befunde) if befunde else "") + "\n")
    print(f"ANLASS-LIEFERZEIT: umsortiert {zahl['umsortiert']} · schon richtig {zahl['schon_richtig']} · alles rechtzeitig "
          f"{zahl['rechtzeitig']} · zurück {zahl['zurueck']} · fehlt {zahl['fehlt']}{'' if SCHARF else ' (TROCKEN)'} → dropship/ANLASS-LIEFERZEIT.md")
    print(f"ANLASS-HINWEIS: {len(hinweise)} aktiv ({', '.join(h['tag'] + (' → ' + h['link'] if h['link'] else ' ohne Link') for h in hinweise.values()) or '—'})"
          f" · Metafeld {'aktuell' if mf_aktuell else 'NICHT aktuell'} · Block im Theme {'ja' if im_theme else 'NEIN'}"
          + (f" · Zubehör-Zeichen +{zub[0]} −{zub[1]} (Soll {zub[2]})" if zub else ""))
    print(datum_stand_zeile(datum_an, datum_vorbei))
    for b in befunde:
        print(f"⚠️ ANLASS-HINWEIS: {b}")
    return 0 if not befunde else 1


def main_band(gql=None, tab=None, jetzt=None):
    """ZEITGENAU-MODUS (--band, 08.12.2026): nur Band + Satz (+ französische Übersetzung) abgleichen — keine Sortierung, kein Metafeld, kein Zubehör. Die Sitzung ruft ihn am Stichtag
    (nach dem Bestellschluss, 12 Uhr Schweizer Zeit) auf, statt auf den Aufseher zu warten, der die Wache nur alle > 24 h (+ ca. 50 min je Tag) startet. SCHARF=1 schreibt, sonst Trockenlauf."""
    gql = gql or _gql()
    if tab is None:
        tab = json.load(open(TABELLE, encoding="utf-8"))
    jetzt = jetzt or jetzt_ch()
    heute, stunde = jetzt.date(), jetzt.hour
    fest_map, befunde = zusagen_auswerten(tab)
    befunde = list(befunde)
    zeilen, datum_an, datum_vorbei = [], [], []
    n = band_durchlauf(gql, tab, fest_map, heute, stunde, befunde, zeilen, datum_an, datum_vorbei)
    if datum_an:
        kassen_befund = kassen_regel_befund(gql)
        if kassen_befund:
            befunde.append(kassen_befund)
    print(f"ANLASS-BAND: {n} Anlass/Anlässe geprüft · jetzt {jetzt:%Y-%m-%d %H:%M} (Schweizer Zeit){'' if SCHARF else ' (TROCKEN)'}")
    for z in zeilen:
        print("  " + z)
    print(datum_stand_zeile(datum_an, datum_vorbei))
    for b in befunde:
        print(f"⚠️ ANLASS-BAND: {b}")
    return 0 if not befunde else 1


def _lade_kaufbar():
    """Selbsttest-Helfer: lade() gegen eine falsche gql — liefert die Kaufbar-Flags der vier Bestandsfälle."""
    def gql_falsch(q, v=None):
        if "collectionByHandle" in q:
            return {"collectionByHandle": {"id": "C1", "title": "T", "sortOrder": "MANUAL"}}
        fall = [(False, 0), (True, 0), (True, 5), (True, None)]
        nodes = [{"id": f"p{i}", "title": f"t{i}", "status": "ACTIVE", "tags": [], "productType": "", "options": [],
                  "tracksInventory": tr, "totalInventory": inv, "variants": {"nodes": [{"sku": "x", "deliveryProfile": {"name": "CH-Lager"}}]}}
                 for i, (tr, inv) in enumerate(fall)]
        return {"collection": {"products": {"pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": nodes}}}
    _, prods = lade(gql_falsch, "x")
    return [p[5] for p in prods]


@contextlib.contextmanager
def _tor(inhalt=None):
    """Selbsttest-Helfer: ein Wegwerf-Tor statt dropship/_fortura_probe_ok.json (die echte Datei wird nie gelesen oder geschrieben). inhalt None → Datei fehlt (Tor zu)."""
    global PROBE_TOR
    ordner = tempfile.mkdtemp(prefix="anlass_tor_")
    pfad = os.path.join(ordner, "tor.json")
    if inhalt is not None:
        open(pfad, "w", encoding="utf-8").write(inhalt)
    gemerkt, PROBE_TOR = PROBE_TOR, pfad
    try:
        yield pfad
    finally:
        PROBE_TOR = gemerkt
        shutil.rmtree(ordner, ignore_errors=True)


def _tor_proben():
    """datum_freigegeben() unter allen Torzuständen → (zu: ohne/mit Zusage, offen, ok:false, kaputte Datei)."""
    fest = {"schnell_bis_fest": True}
    with _tor():
        zu = (datum_freigegeben({}), datum_freigegeben(fest))
    with _tor('{"ok": true}'):
        offen = (datum_freigegeben({}), datum_freigegeben(fest))
    with _tor('{"ok": false}'):
        falsch = datum_freigegeben({})
    with _tor('{kaputt'):
        kaputt = datum_freigegeben({})
    return zu, offen, falsch, kaputt


def _config_lint_gegenprobe():
    """Der Config-Lint hat Zähne: er schlägt an, wenn (a) das Weihnachts-Band nur «(CH)» statt «in der Schweiz» sagt (Mangel 8), (b) die FR-Fassung kein «en Suisse» trägt, (c) der Datumstext 96 statt
    höchstens 95 Zeichen lang ist, (d) «laut Kasse» fehlt → (True, True, True, True)."""
    basis = json.load(open(TABELLE, encoding="utf-8"))

    def schlaegt_an(aendere, stichwort):
        t = json.loads(json.dumps(basis))
        aendere(next(a for a in t["anlaesse"] if a["handle"] == "weihnachten-2026" and a.get("band"))["band"])
        return any(stichwort in p for p in _config_lint(t))
    alt_de = "🎄 Ab Schweizer Lager (CH): bis {schnell_bis_text}, {schluss_text} bestellt – laut Kasse bis {kassen_bis_text} bei dir"
    return (schlaegt_an(lambda b: b.update(text_datum=alt_de), "in der Schweiz"),
            schlaegt_an(lambda b: b.update(text_datum_fr=b["text_datum_fr"].replace("en Suisse", "(CH)")), "en Suisse"),
            schlaegt_an(lambda b: b.update(text_datum=b["text_datum"].replace(", laut Kasse", " – laut Kasse")), "Zeichen"),
            schlaegt_an(lambda b: b.update(text_datum=b["text_datum"].replace("laut Kasse", "angeblich")), "laut Kasse"))


def _text_eintrag_probe():
    """text_eintrag() mit einem Fenster, dessen letzter Bestelltag (Di 22.12.) die Kasse erst nach dem Anlass ankommen lässt (kassen_fenster → 28.12.): ohne Freigabe (Tor zu, keine Zusage) kein Fehler und keine
    Datumsfelder; mit offenem Tor wirft text_felder → ((datum_frei, Datumsfeld da), wirft)."""
    a, X = {"hinweis_tag": "t", "anlass": "A"}, dt.date(2026, 12, 24)
    fen = {"ab": dt.date(2026, 11, 26), "kipptag": dt.date(2026, 12, 9), "schnell_bis": dt.date(2026, 12, 22)}
    with _tor():
        try:
            e = text_eintrag(a, X, fen, {})
            zu = (e["datum_frei"], "schluss_text" in e)
        except Exception as ex:  # noqa: BLE001
            zu = ("Ausnahme", type(ex).__name__)
    with _tor('{"ok": true}'):
        wirft = _wirft(lambda: text_eintrag(a, X, fen, {}))
    return zu, wirft


def _jetzt_ch_stimmt():
    u = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    soll = u + dt.timedelta(hours=2 if sommerzeit_utc(u) else 1)
    return abs((jetzt_ch() - soll).total_seconds()) < 120


def _wirft(fn, art=ValueError):
    try:
        fn()
    except art:
        return True
    except Exception:  # noqa: BLE001
        return False
    return False


def _bestelltag_invariante():
    """Für 200 Lieferdaten: der «letzte Bestelltag» ist ein Werktag, sein Fenster (11 Uhr) endet ≤ Lieferdatum, und der nächste Werktag davor/danach nicht (Obergrenze)."""
    start = dt.date(2026, 11, 1)
    for i in range(200):
        x = start + dt.timedelta(days=i)
        try:
            t = kassen_letzter_bestelltag(x)
        except ValueError:
            return f"{x}: kein Ergebnis"
        if not ist_kassen_werktag(t) or kassen_fenster(t, KASSE_SCHLUSS - 1)[1] > x:
            return f"{x}: {t} trägt nicht"
        n = t + dt.timedelta(days=1)
        while not ist_kassen_werktag(n):
            n += dt.timedelta(days=1)
        if kassen_fenster(n, KASSE_SCHLUSS - 1)[1] <= x:
            return f"{x}: {t} ist nicht der letzte (auch {n} trägt)"
    return True


def _transit_regel_ch_lager():
    z = json.load(open(os.path.join(REPO, "automation", "data", "versand_transit_regel.json"), encoding="utf-8"))["profile_zonen"]["CH-Lager"]["CH"]
    return (z["min_tage"], z["max_tage"])


def _config_lint(tab=None):
    """Prüft die AUSGELIEFERTE Tabelle (data/anlass_kollektionen.json; `tab`: eine andere, nur für die Gegenprobe) → [Probleme]. Datumstexte tragen Schweiz-Bezug, Bestellschluss und «laut Kasse»,
    alle Felder lassen sich füllen, das Weihnachts-Band führt Französisch und ein «danach» und sagt «in der Schweiz» / «en Suisse» wie der Satz, jede Zusage trägt das Feld «frei» (true/false).
    Der ZUSTAND von «frei» wird bewusst nicht geprüft — das entscheidet die Sitzung."""
    tab = tab if tab is not None else json.load(open(TABELLE, encoding="utf-8"))
    probleme = []
    X = dt.date(2026, 12, 24)
    beispiel = dict(text_felder(hinweis_fenster(X, tab["lieferung_werktage"]), X), datum_frei=True)
    for a in tab["anlaesse"]:
        for art in ("band", "satz"):
            cfg = a.get(art)
            if not cfg:
                continue
            n = f"{a['handle']}.{art}"
            for k in ("text", "text_datum"):
                t = cfg.get(k)
                if not isinstance(t, str) or not t.strip():
                    probleme.append(f"{n}: «{k}» fehlt oder ist leer")
                elif "ß" in t:
                    probleme.append(f"{n}: «{k}» enthält ß (Schweizer Schreibweise)")
            td = cfg.get("text_datum") or ""
            for pflicht in ("{schnell_bis_text}", "{schluss_text}", "{kassen_bis_text}", "laut Kasse"):
                if pflicht not in td:
                    probleme.append(f"{n}: «text_datum» ohne «{pflicht}»")
            if "(CH)" not in td and "in der Schweiz" not in td:
                probleme.append(f"{n}: «text_datum» ohne Schweiz-Bezug «(CH)»/«in der Schweiz» (Liechtenstein)")
            if a["handle"] == "weihnachten-2026" and "in der Schweiz" not in td:      # 08.12.2026 Mangel 8: «(CH)» allein schliesst Liechtenstein schwächer aus als der Satz
                probleme.append(f"{n}: «text_datum» nennt nicht «in der Schweiz» (Band und Satz sagen dasselbe; «(CH)» allein schliesst Liechtenstein schwächer aus)")
            try:
                fertig = td.format(**beispiel)
                grenze = 95 if (a["handle"] == "weihnachten-2026" and art == "band") else 110
                if art == "band" and len(fertig) > grenze:
                    probleme.append(f"{n}: «text_datum» fertig {len(fertig)} Zeichen (> {grenze})")
            except Exception as e:  # noqa: BLE001
                probleme.append(f"{n}: «text_datum» lässt sich nicht füllen: {type(e).__name__} {e}")
    w = next((a for a in tab["anlaesse"] if a["handle"] == "weihnachten-2026" and a.get("band")), None)
    if not w:
        probleme.append("weihnachten-2026: Band fehlt in der Tabelle")
    else:
        b = w["band"]
        for k in ("text_fr", "text_datum_fr"):
            if not isinstance(b.get(k), str) or not b[k].strip():
                probleme.append(f"weihnachten-2026.band: «{k}» fehlt oder ist leer")
        tdf = b.get("text_datum_fr") or ""
        for pflicht in ("{schnell_bis_text_fr}", "{schluss_text_fr}", "{kassen_bis_text_fr}"):
            if pflicht not in tdf:
                probleme.append(f"weihnachten-2026.band: «text_datum_fr» ohne «{pflicht}»")
        if "(CH)" not in tdf and "en Suisse" not in tdf:
            probleme.append("weihnachten-2026.band: «text_datum_fr» ohne Schweiz-Bezug")
        if "en Suisse" not in tdf:                                                  # 08.12.2026 Mangel 8: FR-Gegenstück zu «in der Schweiz»
            probleme.append("weihnachten-2026.band: «text_datum_fr» nennt nicht «en Suisse» (Gegenstück zu «in der Schweiz»)")
        try:
            tdf.format(**beispiel)
        except Exception as e:  # noqa: BLE001
            probleme.append(f"weihnachten-2026.band: «text_datum_fr» lässt sich nicht füllen: {type(e).__name__} {e}")
        if danach_modus(b)[0] != "text":
            probleme.append("weihnachten-2026.band: «danach» fehlt oder ist leer (sonst fiele die Leiste auf den Alt-Text zurück)")
        if "Plüsch & Spielzeug" not in str(b.get("text")):
            probleme.append("weihnachten-2026.band: «text» nennt nicht «Plüsch & Spielzeug» — das Linkziel /collections/spielzeug-ch-lager führt nur Plüsch und Spielzeug, nicht «Geschenke»")
        d_fr = b.get("danach_fr")
        if not (isinstance(d_fr, dict) and isinstance(d_fr.get("text"), str) and d_fr["text"].strip()):
            probleme.append("weihnachten-2026.band: «danach_fr» fehlt oder ist leer")
        if any("ß" in str(b.get(k, "")) for k in ("text_fr", "text_datum_fr")):
            probleme.append("weihnachten-2026.band: FR-Text enthält ß")
    z = tab.get("schnell_bis_zusage")
    if not isinstance(z, dict):
        probleme.append("schnell_bis_zusage ist kein Objekt")
    else:
        for iso, eintrag in z.items():
            if not isinstance(eintrag, dict) or not isinstance(eintrag.get("frei"), bool):
                probleme.append(f"schnell_bis_zusage[{iso}]: Feld «frei» (true/false) fehlt")
    if not isinstance(tab.get("hinweisbox_datum"), bool):
        probleme.append("Top-Level-Feld «hinweisbox_datum» (true/false) fehlt")
    return probleme


def _neue_pruefungen():
    """Die Prüfungen zur Nachbesserung vom 08.12.2026 (Befunde 1–13 der Prüfer), als (ist, soll, name)-Liste für selbsttest()."""
    D = dt.date
    X = D(2026, 12, 24)
    WT7 = {"schnell": 7, "langsam": 12, "zusage_langsam_max": 21}
    F_FEST = hinweis_fenster(X, WT7, D(2026, 12, 22))           # freigegebene Zusage 22.12. → durch die Kasse auf Mo 21.12. gedeckelt
    F_ALT = hinweis_fenster(X, WT7)                              # ohne Zusage: vorsichtige Kalibrierung, Di 15.12.
    zu, offen, falsch, kaputt = _tor_proben()
    zusage = lambda frei, bis="2026-12-22", extra=None: {"schnell_bis_zusage": {"2026-12-24": dict({"bis": bis, "frei": frei}, **(extra or {}))}}  # noqa: E731
    fertig = lambda cfg, e: text_soll(cfg, e)  # noqa: E731
    cfg = {"text": "T ohne Datum", "text_datum": "T bis {schnell_bis_text}", "link": "/c", "text_fr": "F ohne", "text_datum_fr": "F bis {schnell_bis_text_fr}"}
    mit_danach = dict(cfg, danach={"text": "DANACH", "link": "/d"}, danach_fr={"text": "APRES", "link": "/fr/d"})
    ein_zu, ein_auf = {"schnell_bis_text": "Di, 22. Dez.", "schnell_bis_text_fr": "mar. 22 déc.", "datum_frei": False}, {"schnell_bis_text": "Di, 22. Dez.", "schnell_bis_text_fr": "mar. 22 déc.", "datum_frei": True}
    p = [
        # ---- 1) KASSEN-REGEL: Orakel (Prüfer-Messungen + Produktseite live 08.12.2026 11:15) — der Beweis gegen das ECHTE Liquid: test_anlass_kasse.py --live
        (kassen_fenster(D(2026, 12, 22), 10), (D(2026, 12, 24), D(2026, 12, 28)), "Kasse: Di 22.12. 10 Uhr → 24.–28.12. (25.12. zählt nicht)"),
        (kassen_fenster(D(2026, 12, 22), 16), (D(2026, 12, 28), D(2026, 12, 29)), "Kasse: Di 22.12. 16 Uhr → 28.–29.12."),
        (kassen_fenster(D(2026, 12, 21), 11), (D(2026, 12, 23), D(2026, 12, 24)), "Kasse: Mo 21.12. vor 12 Uhr → 23.–24.12."),
        (kassen_fenster(D(2026, 12, 21), 12), (D(2026, 12, 24), D(2026, 12, 28)), "Kasse: Mo 21.12. ab 12 Uhr → 24.–28.12. (Bestellschluss 12 Uhr)"),
        (kassen_fenster(D(2026, 12, 8), 11), (D(2026, 12, 10), D(2026, 12, 11)), "Kasse: Di 08.12. 11 Uhr → 10.–11.12. (Produktseite live gemessen 08.12.2026 11:15 Schweizer Zeit)"),
        (kassen_fenster(D(2026, 12, 8), 12), (D(2026, 12, 11), D(2026, 12, 14)), "Kasse: Di 08.12. ab 12 Uhr → 11.–14.12. (das Wochenende zählt nicht)"),
        (kassen_fenster(D(2026, 12, 19), 9), kassen_fenster(D(2026, 12, 21), 9), "Kasse: Sa-Bestellung rechnet wie Mo-Morgen"),
        (kassen_fenster(D(2026, 12, 20), 9), kassen_fenster(D(2026, 12, 21), 9), "Kasse: So-Bestellung rechnet wie Mo-Morgen"),
        (kassen_fenster(D(2026, 12, 18), 13), kassen_fenster(D(2026, 12, 21), 9), "Kasse: Fr nach 12 Uhr rechnet wie Mo-Morgen"),
        (kassen_fenster(D(2026, 12, 23), 10), (D(2026, 12, 28), D(2026, 12, 29)), "Kasse: Weihnachten zählt nicht (Mi 23.12. 10 Uhr → 28.–29.12.)"),
        (kassen_fenster(D(2026, 12, 30), 10), (D(2027, 1, 4), D(2027, 1, 5)), "Kasse: Neujahr zählt nicht (Mi 30.12. 10 Uhr → 4.–5.1.)"),
        (kassen_fenster(D(2026, 12, 21), 11)[1] <= X < kassen_fenster(D(2026, 12, 21), 12)[1], True, "Bestellschluss: 11:59 noch am 24.12., 12:00 schon danach"),
        (kassen_letzter_bestelltag(X), D(2026, 12, 21), "letzter Bestelltag für Do 24.12.: Mo 21.12. (vor 12 Uhr)"),
        (kassen_letzter_bestelltag(D(2026, 10, 31)), D(2026, 10, 27), "letzter Bestelltag für Sa 31.10.: Di 27.10."),
        (kassen_letzter_bestelltag(D(2026, 12, 28)), D(2026, 12, 22), "letzter Bestelltag für Mo 28.12.: Di 22.12. (Weihnachten zählt nicht)"),
        (_bestelltag_invariante(), True, "letzter Bestelltag: 200 Lieferdaten — Werktag, trägt, und der nächste Werktag trägt nicht mehr"),
        ((KASSE_BEARBEITUNG + _TRANSIT_ECHT[0], KASSE_BEARBEITUNG + _TRANSIT_ECHT[1]), _transit_regel_ch_lager(), "Kassen-Konstanten = Gesamt-Zusage CH-Lager (versand_transit_regel.json)"),
        (letzter_werktag_bis(D(2026, 12, 20)), D(2026, 12, 18), "letzter Werktag bis So 20.12. = Fr 18.12."),
        (letzter_werktag_bis(D(2026, 12, 25)), D(2026, 12, 24), "letzter Werktag bis Fr 25.12. (Feiertag) = Do 24.12."),
        # ---- 1) schnell_bis = min(Zusage, Kassen-Tag)
        (F_FEST["schnell_bis"], D(2026, 12, 21), "Zusage 22.12. (frei) wird auf den Kassen-Tag Mo 21.12. gedeckelt"),
        (hinweis_fenster(X, WT7, D(2026, 12, 18))["schnell_bis"], D(2026, 12, 18), "Zusage früher als die Kasse (18.12.) gilt unverändert"),
        (hinweis_fenster(X, WT7, D(2026, 12, 21))["schnell_bis"], D(2026, 12, 21), "Zusage = Kassen-Tag (21.12.) gilt"),
        (F_ALT["schnell_bis"], D(2026, 12, 15), "ohne Zusage bleibt die vorsichtige Kalibrierung (Di 15.12.)"),
        # ---- 1+2) der Datumstext: Felder aus der Funktion, nie aus der Config
        (text_felder(F_FEST, X), {"schnell_bis_text": "Mo, 21. Dez.", "schluss_text": "12 Uhr", "kassen_bis_text": "24. Dez.",
                                  "schnell_bis_text_fr": "lun. 21 déc.", "schluss_text_fr": "12 h", "kassen_bis_text_fr": "24 déc."},
         "text_felder mit Zusage: bis Mo 21. Dez., 12 Uhr · Kasse bis 24. Dez. (DE + FR)"),
        ((text_felder(F_ALT, X)["schnell_bis_text"], text_felder(F_ALT, X)["kassen_bis_text"]), ("Di, 15. Dez.", "18. Dez."), "text_felder ohne Zusage: Di 15. Dez. · Kasse bis 18. Dez."),
        (text_felder({"schnell_bis": D(2026, 12, 20)}, X)["schnell_bis_text"], "Fr, 18. Dez.", "text_felder: Sonntag als letzter Tag → Freitag (ein Bestelltag ist immer ein Werktag)"),
        (_wirft(lambda: text_felder({"schnell_bis": D(2026, 12, 22)}, X)), True, "text_felder: zeigt die Kasse nach dem Anlass, gibt es keinen Datumstext (ValueError)"),
        (hinweis_eintrag({"hinweis_tag": "t", "anlass": "A"}, X, {"ab": D(2026, 11, 26), "kipptag": D(2026, 12, 9), "schnell_bis": D(2026, 12, 20)}, "", None, False)["schnell_bis_text"],
         "Fr, 18. Dez.", "Hinweis-Eintrag nennt als letzten Bestelltag nie einen Sonntag"),
        (hinweis_eintrag({"hinweis_tag": "t", "anlass": "A"}, X, F_FEST, "", None, False)["schnell_bis"], "20261221", "Hinweis-Eintrag: schnell_bis (Zahl) = Kassen-Tag"),
        # ---- 4) Freigabe je Zusage: nur frei=true wirkt
        (zusage_bis(zusage(True), X), (D(2026, 12, 22), None), "zusage_bis: gültig + frei=true → wirkt"),
        (zusage_bis(zusage(False), X), (None, None), "zusage_bis: frei=false → wirkt nicht (und kein Befund)"),
        (zusage_bis({"schnell_bis_zusage": {"2026-12-24": {"bis": "2026-12-22"}}}, X), (None, None), "zusage_bis: «frei» fehlt → wirkt nicht"),
        (zusage_bis(zusage("true"), X), (None, None), "zusage_bis: frei als Text «true» → wirkt nicht (nur der Wahrheitswert true gilt)"),
        (zusage_bis(zusage(1), X), (None, None), "zusage_bis: frei = 1 → wirkt nicht"),
        (zusage_bis({}, X), (None, None), "zusage_bis: keine Zusage = kein Fehler"),
        (zusage_bis({"schnell_bis_zusage": {"2026-12-25": {"bis": "2026-12-22", "frei": True}}}, X), (None, None), "zusage_bis: Eintrag eines anderen Anlasses zählt nicht"),
        (hinweis_fenster(X, WT7, zusage_bis(zusage(False), X)[0])["schnell_bis"], D(2026, 12, 15), "frei=false: Fenster bleibt bei der Kalibrierung (Di 15.12.)"),
        (hinweis_fenster(X, WT7, zusage_bis(zusage(True), X)[0])["schnell_bis"], D(2026, 12, 21), "frei=true: Fenster bis Mo 21.12."),
        (datum_freigegeben({"schnell_bis_fest": True}), True, "datum_freigegeben: freigegebene Zusage ohne Tor → ja"),
        (zu, (False, True), "datum_freigegeben: Tor zu → nein, nur mit freigegebener Zusage ja"),
        (offen, (True, True), "datum_freigegeben: Tor offen (ok:true) → ja, auch ohne freigegebene Zusage (Tor ODER Zusage)"),
        (falsch, False, "datum_freigegeben: Tor ok:false → nein"),
        (kaputt, False, "datum_freigegeben: kaputte Tor-Datei → nein"),
        # ---- 10) zusage_bis: Plausibilität, Typen, ein Befund je Eintrag
        (zusage_bis(zusage(True, "kaputt"), X)[1] is not None, True, "zusage_bis: ungültiges Datum → Befundtext"),
        (zusage_bis(zusage(False, "kaputt"), X)[1] is not None, True, "zusage_bis: ungültiges Datum → Befundtext, auch solange frei=false (Tippfehler früh finden)"),
        (zusage_bis({"schnell_bis_zusage": {"2026-12-24": {"frei": True}}}, X)[1] is not None, True, "zusage_bis: Eintrag ohne «bis» → Befundtext"),
        (zusage_bis(zusage(True, "2026-12-24"), X), (None, "schnell_bis_zusage[2026-12-24]: «bis» 2026-12-24 liegt nicht vor dem Anlass 2026-12-24"), "zusage_bis: «bis» = Anlasstag → Befund"),
        (zusage_bis(zusage(True, "2025-12-22"), X)[1] is not None, True, "zusage_bis: Datum im Vorjahr → Befund (Tippfehler), nie «Lager zu spät» ohne Warnung"),
        (zusage_bis(zusage(True, "2026-10-01"), X)[1] is not None, True, "zusage_bis: mehr als 60 Tage vor dem Anlass → Befund"),
        (zusage_bis(zusage(True, "2026-11-30"), X), (D(2026, 11, 30), None), "zusage_bis: abgelaufene, aber plausible Zusage ist kein Befund"),
        ("kein Objekt" in (zusage_bis({"schnell_bis_zusage": {"2026-12-24": "2026-12-22"}}, X)[1] or ""), True, "zusage_bis: Eintrag als Text statt Objekt → Befund «kein Objekt» statt AttributeError"),
        ("kein Objekt" in (zusage_bis({"schnell_bis_zusage": "x"}, X)[1] or ""), True, "zusage_bis: schnell_bis_zusage als Text → Befund statt Absturz"),
        ("kein Objekt" in (zusage_bis({"schnell_bis_zusage": ["x"]}, X)[1] or ""), True, "zusage_bis: schnell_bis_zusage als Liste → Befund statt Absturz"),
        (len(zusagen_auswerten({"anlaesse": [{"datum": "2026-12-24"}] * 13, "schnell_bis_zusage": {"2026-12-24": {"bis": "2025-12-22", "frei": True}}})[1]), 1,
         "zusagen_auswerten: 13 Anlass-Zeilen mit demselben Datum → EIN Befund"),
        (len(zusagen_auswerten({"anlaesse": [{"datum": "2026-12-24"}], "schnell_bis_zusage": {"2026-12-25": {"bis": "2026-12-22", "frei": True}}})[1]), 1,
         "zusagen_auswerten: Zusage-Schlüssel ohne Anlass → Befund"),
        (zusagen_auswerten({"anlaesse": [{"datum": "2026-12-24"}], "schnell_bis_zusage": {"2026-12-24": {"bis": "2026-12-22", "frei": True}}}),
         ({"2026-12-24": D(2026, 12, 22)}, []), "zusagen_auswerten: gültige freigegebene Zusage, kein Befund"),
        (zusage_info(zusage(False), X).startswith("Zusage bis 2026-12-22 wartet auf Freigabe"), True, "zusage_info: wartet auf Freigabe"),
        (zusage_info(zusage(True), X).endswith("gilt 2026-12-21"), True, "zusage_info: wirkt, gilt bis Mo 21.12. (gedeckelt)"),
        # ---- 5) Uhrzeit und Pünktlichkeit
        (endspurt(F_FEST, D(2026, 12, 21), 11), True, "Endspurt: Mo 21.12. 11 Uhr noch drin"),
        (endspurt(F_FEST, D(2026, 12, 21), 12), False, "Endspurt: Mo 21.12. ab 12 Uhr vorbei (Bestellschluss = Uhrzeit im Text)"),
        (endspurt(F_FEST, D(2026, 12, 20), 23), True, "Endspurt: Tag davor, 23 Uhr, noch drin"),
        (endspurt(F_FEST, D(2026, 12, 22), 0), False, "Endspurt: Di 22.12. vorbei"),
        (endspurt(F_FEST, D(2026, 12, 21)), True, "Endspurt ohne Uhrzeit: ganzer letzter Tag (Altverhalten)"),
        (endspurt(F_FEST, D(2026, 11, 25), 10), False, "Endspurt: vor dem Hinweis-Beginn nein"),
        (sommerzeit_utc(dt.datetime(2026, 3, 29, 0, 59)), False, "Sommerzeit: So 29.03.2026 00:59 UTC noch Winterzeit"),
        (sommerzeit_utc(dt.datetime(2026, 3, 29, 1, 0)), True, "Sommerzeit: ab 29.03.2026 01:00 UTC"),
        (sommerzeit_utc(dt.datetime(2026, 10, 25, 0, 59)), True, "Sommerzeit: 25.10.2026 00:59 UTC noch Sommerzeit"),
        (sommerzeit_utc(dt.datetime(2026, 10, 25, 1, 0)), False, "Sommerzeit: ab 25.10.2026 01:00 UTC Winterzeit"),
        (sommerzeit_utc(dt.datetime(2026, 12, 8, 10, 0)), False, "Sommerzeit: 08.12. = Winterzeit (Schweizer Zeit = UTC+1)"),
        (type(jetzt_ch()).__name__, "datetime", "jetzt_ch liefert eine Uhrzeit"),
        (_jetzt_ch_stimmt(), True, "jetzt_ch = UTC + 1 h (Winter) bzw. + 2 h (Sommer) — zoneinfo und die Sommerzeitregel von Hand stimmen überein"),
        (endspurt(F_FEST, D(2026, 11, 26), 10), True, "Endspurt: der erste Tag (Hinweis ab, 26.11.) zählt schon"),
        # ---- 6/7/8) Text und danach
        (fertig(cfg, ein_zu), "T ohne Datum", "text_soll: ohne Freigabe kein Datum"),
        (fertig(cfg, ein_auf), "T bis Di, 22. Dez.", "text_soll: mit Freigabe das Datum"),
        (text_soll_fr(cfg, ein_zu), "F ohne", "text_soll_fr: ohne Freigabe kein Datum"),
        (text_soll_fr(cfg, ein_auf), "F bis mar. 22 déc.", "text_soll_fr: mit Freigabe das Datum"),
        (text_soll_fr({"text": "T", "link": "/c"}, ein_auf), None, "text_soll_fr: keine FR-Fassung in der Config → None (keine Pflege)"),
        (band_soll(cfg, ein_zu, True, None), ("T ohne Datum", "/c"), "band_soll: Endspurt ohne Freigabe → Text ohne Datum"),
        (band_soll(cfg, ein_auf, True, None), ("T bis Di, 22. Dez.", "/c"), "band_soll: Endspurt mit Freigabe → Datumstext"),
        (band_soll(mit_danach, ein_zu, False, ("ALT", "/alt")), ("DANACH", "/d"), "band_soll: danach mit «danach» → danach (nie der Alt-Text)"),
        (band_soll(mit_danach, ein_zu, False, None), ("DANACH", "/d"), "band_soll: danach OHNE Ledger-«vorher» wirkt trotzdem (Befund 8)"),
        (band_soll(cfg, ein_zu, False, ("ALT", "/alt")), ("ALT", "/alt"), "band_soll: ohne «danach» in der Config kommt der Alt-Stand zurück (Halloween-Verhalten)"),
        (band_soll(cfg, ein_zu, False, None), None, "band_soll: ohne «danach» und ohne Alt-Stand nichts zu setzen"),
        (band_soll(dict(cfg, danach={}), ein_zu, False, ("ALT", "/alt")), None, "band_soll: LEERES «danach» setzt nichts — kein stiller Rückfall auf den Alt-Text"),
        (band_soll(dict(cfg, danach={"text": "  "}), ein_zu, False, ("ALT", "/alt")), None, "band_soll: «danach» nur aus Leerraum → nichts"),
        (band_soll(dict(cfg, danach=None), ein_zu, False, ("ALT", "/alt")), None, "band_soll: «danach»: null → nichts"),
        ((danach_modus(cfg)[0], danach_modus(mit_danach)[0], danach_modus(dict(cfg, danach={}))[0], danach_modus(dict(cfg, danach="x"))[0]), ("alt", "text", "fehler", "fehler"),
         "danach_modus: alt / text / fehler (leer) / fehler (kein Objekt)"),
        (fr_link("/collections/x"), "/fr/collections/x", "fr_link: /collections/x → /fr/collections/x"),
        (fr_link("/fr/collections/x"), "/fr/collections/x", "fr_link: schon französisch → unverändert"),
        (fr_link(""), "", "fr_link: leer bleibt leer"),
        (fr_soll({"text": "T", "link": "/c"}, ein_zu, True, None), (None, None), "fr_soll: Block ohne text_fr → keine Pflege"),
        (fr_soll(cfg, ein_auf, True, None), (("F bis mar. 22 déc.", "/fr/c"), None), "fr_soll: Endspurt mit Freigabe → FR-Datumstext, FR-Link"),
        (fr_soll(cfg, ein_zu, True, None), (("F ohne", "/fr/c"), None), "fr_soll: Endspurt ohne Freigabe → FR ohne Datum"),
        (fr_soll(mit_danach, ein_zu, False, None), (("APRES", "/fr/d"), None), "fr_soll: danach → danach_fr"),
        (fr_soll(dict(cfg, danach={"text": "D", "link": "/d"}), ein_zu, False, None)[1] is not None, True, "fr_soll: «danach» ohne «danach_fr» → Problem (sonst bliebe /fr beim Endspurt-Text)"),
        (fr_soll(cfg, ein_zu, False, ["ALT FR", "/fr/alt"]), (("ALT FR", "/fr/alt"), None), "fr_soll: ohne «danach» → alter FR-Stand aus dem Ledger"),
        (fr_soll(cfg, ein_zu, False, None), (None, None), "fr_soll: nichts zu setzen"),
        (datum_text_fr(D(2026, 12, 21)), "lun. 21 déc.", "datum_text_fr: Montag 21. Dezember"),
        # ---- FEINSCHLIFF 08.12. nachmittags (11 niedrige Mängel der Prüfung wf_04afdb25-1ac)
        # Mangel 10: der Sommerzeit-Rückfall in Jahren, in denen der 31.3. / 31.10. ein Sonntag ist (der Mutant «30 statt 31» überlebte, weil nur 2026 geprüft wurde)
        (sommerzeit_utc(dt.datetime(2027, 10, 31, 0, 59)), True, "Sommerzeit: So 31.10.2027 (31.10. = Sonntag) 00:59 UTC noch Sommerzeit"),
        (sommerzeit_utc(dt.datetime(2027, 10, 31, 1, 0)), False, "Sommerzeit: ab So 31.10.2027 01:00 UTC Winterzeit"),
        (sommerzeit_utc(dt.datetime(2027, 3, 28, 0, 59)), False, "Sommerzeit: So 28.03.2027 (letzter Sonntag im März) 00:59 UTC noch Winterzeit"),
        (sommerzeit_utc(dt.datetime(2027, 3, 28, 1, 0)), True, "Sommerzeit: ab So 28.03.2027 01:00 UTC"),
        (sommerzeit_utc(dt.datetime(2024, 3, 31, 0, 59)), False, "Sommerzeit: So 31.03.2024 (31.3. = Sonntag) 00:59 UTC noch Winterzeit"),
        (sommerzeit_utc(dt.datetime(2024, 3, 31, 1, 0)), True, "Sommerzeit: ab So 31.03.2024 01:00 UTC"),
        # Mangel 6: die Ausgabezeile ANLASS-DATUM (AN nur im Endspurt, danach AUS mit dem Grund «Endspurt vorbei»)
        (datum_stand_zeile(["w bis Mo, 21. Dez., 12 Uhr (Zusage frei)"]), "ANLASS-DATUM: AN — w bis Mo, 21. Dez., 12 Uhr (Zusage frei)", "datum_stand_zeile: Datum steht → AN"),
        (datum_stand_zeile([]), "ANLASS-DATUM: AUS (keine freigegebene Zusage, Tor zu) — Band und Satz ohne Datum", "datum_stand_zeile: nichts → AUS, Grund «keine Freigabe»"),
        (datum_stand_zeile([], ["w: Endspurt vorbei"]), "ANLASS-DATUM: AUS (w: Endspurt vorbei) — Band und Satz ohne Datum", "datum_stand_zeile: Freigabe da, Endspurt vorbei → AUS mit diesem Grund (nicht «keine Freigabe»)"),
        # Mangel 9: die Datumsfelder werden nur mit Freigabe berechnet — ein unberechenbares Datum blockiert ohne Freigabe nichts
        (_text_eintrag_probe(), ((False, False), True), "text_eintrag: ohne Freigabe weder Fehler noch Datumsfelder; mit Freigabe wirft die unberechenbare Kasse (letzter Bestelltag 22.12. → Kasse nach dem Anlass)"),
        # Mangel 4/7: die Kopf-Doku trägt die Bedingung für frei:true, die ODER-Verknüpfung von Tor und Zusage und die Regel für --jetzt
        (all(x in (__doc__ or "") for x in ("BEDINGUNG FÜR frei: true", "kaufweg_handy", "am Vormittag des letzten Bestelltags", "Zusage frei ODER Tor", "NUR mit --band", "LOCK_DATEI")), True,
         "Kopf-Doku: Bedingung für frei:true (Kasse messen), Tor ODER Zusage, --jetzt nur mit --band, Schloss"),
        ("Altfälle ohne Zusage" in (__doc__ or ""), False, "Kopf-Doku: der falsche Satz «Tor nur für Altfälle ohne Zusage» steht nicht mehr drin"),
        (_config_lint_gegenprobe(), (True, True, True, True), "Config-Lint hat Zähne: nur «(CH)» statt «in der Schweiz», FR ohne «en Suisse», 96 Zeichen, fehlendes «laut Kasse» schlagen an"),
        (_config_lint(), [], "Config: Datumstexte mit (CH)/Schweiz, Bestellschluss, «laut Kasse»; Weihnachts-Band mit FR + danach + «in der Schweiz»/«en Suisse»; jede Zusage trägt «frei»"),
    ]
    return p


_TRANSIT_ECHT = KASSE_TRANSIT


def selbsttest():
    """Die Orakel stammen von der Kasse vom 08.12.2026 (Transit 1–2) und prüfen die RECHNUNG; die heutigen Konstanten prüft der Abgleich mit der Regeldatei."""
    global KASSE_TRANSIT
    KASSE_TRANSIT = (1, 2)
    try:
        return _selbsttest()
    finally:
        KASSE_TRANSIT = _TRANSIT_ECHT


def _selbsttest():
    f = 0
    mo = dt.date(2026, 10, 12)  # Montag
    WT7 = {"schnell": 7, "langsam": 12, "zusage_langsam_max": 21}   # Kalibrierung vom 29.11.2026 (vorsichtige Annahme, kein Messwert)
    pruef = [
        (plus_werktage(mo, 2), dt.date(2026, 10, 14), "2 WT ab Mo = Mi"),
        (plus_werktage(mo, 5), dt.date(2026, 10, 19), "5 WT ab Mo = nächster Mo"),
        (plus_werktage(mo, 23) > dt.date(2026, 10, 31), True, "Direktversand ab 12.10. zu spät für Halloween"),
        (plus_werktage(mo, 2) <= dt.date(2026, 10, 31), True, "Lager ab 12.10. rechtzeitig"),
        (plus_werktage(dt.date(2026, 11, 1), 23) <= dt.date(2026, 12, 24), True, "Direktversand ab 01.11. rechtzeitig für Weihnachten"),
        (schnell(["ch-lager"], "x"), True, "Tag ch-lager"), (schnell([], "fortura-CK1"), True, "SKU fortura"),
        (schnell(["cj-real"], "CJ-123"), False, "CJ langsam"), (schnell([], ""), False, "unbekannt = langsam"),
        (schnell_profil(["ch-lager"], "x", "CH-Lager"), True, "ch-lager-Tag + Profil CH-Lager = schnell"),
        (schnell_profil(["ch-lager"], "x", "General profile"), False, "ch-lager-Tag, General profile → langsam"),
        (schnell_profil([], "fortura-CK1", "General profile"), False, "fortura-SKU, General profile → langsam"),
        (schnell_profil(["ch-lager"], "x", None), False, "ch-lager-Tag, Profil unbekannt → langsam"),
        (schnell_profil(["cj-real"], "CJ-123", "CH-Lager"), False, "Profil CH-Lager ohne Lager-Tag/SKU → langsam"),
        (plus_werktage(dt.date(2026, 10, 26), 4) <= dt.date(2026, 10, 31), True, "Lager 4 WT ab Mo 26.10. rechtzeitig (Fr 30.10.)"),
        (plus_werktage(dt.date(2026, 10, 27), 4) > dt.date(2026, 10, 31), True, "Lager 4 WT ab Di 27.10. zu spät (Mo 02.11.)"),
        (plus_werktage(dt.date(2026, 10, 15), 12) > dt.date(2026, 10, 31), True, "Direktversand 12 WT ab Do 15.10. zu spät → umsortieren"),
        (ziel_reihenfolge([("a", True, False), ("b", True, True), ("c", False, True), ("d", True, True)]), ["b", "d", "a", "c"], "stabil"),
        # 21.10.2026: Kaufbarkeit vor Typ/Lager
        (ziel_reihenfolge([("aus1", True, True, "", (0, "x"), False), ("ok1", True, True, "", (0, "x"), True),
                           ("aus2", True, False, "", (0, "x"), False), ("ok2", True, False, "", (0, "x"), True)], True),
         ["ok1", "ok2", "aus1", "aus2"], "ausverkaufte Kostüme hinter alle kaufbaren (schnell vor langsam)"),
        (ziel_reihenfolge([("aus", True, True, "", (0, "x"), False), ("ok", True, False, "", (3, "x"), True)], True), ["ok", "aus"],
         "kaufbare Deko vor ausverkauftem ganzem Kostüm"),
        (ziel_reihenfolge([("i", False, True, "", (0, "x"), True), ("aus", True, True, "", (0, "x"), False)]), ["aus", "i"],
         "Entwurf bleibt ganz hinten, auch hinter Ausverkauftem"),
        (ziel_reihenfolge([("a", True, True), ("b", True, False)]), ["a", "b"], "ohne Kaufbar-Feld gilt kaufbar (alte Aufrufer)"),
        (ziel_reihenfolge([("s", True, True, "", (0, "x"), True, False), ("g", True, False, "", (3, "x"), True, True)]), ["g", "s"],
         "Geschenkkarte (sofort) vor schneller Lager-Ware"),
        (sofort_zuerst([("a", True, False, "", (3, "x"), True, False), ("gi", False, False, "", (3, "x"), True, True),
                        ("g", True, False, "", (3, "x"), True, True)]), ["g", "a", "gi"], "sofort_zuerst: nur aktive Geschenkkarte nach oben, sonst stabil"),
        (kaufbar_reihenfolge([("aus", True, True, "", (0, "x"), False), ("ok", True, False, "", (0, "x"), True),
                              ("ent", False, True, "", (0, "x"), True), ("ok2", True, True, "", (0, "x"), True)]),
         ["ok", "ok2", "aus", "ent"], "kaufbar_reihenfolge: stabil, Ausverkauftes hinter Kaufbarem, Entwurf zuletzt"),
        (kaufbar_reihenfolge([("a", True, True), ("b", True, False)]), ["a", "b"], "kaufbar_reihenfolge ohne Feld: unverändert"),
        (_lade_kaufbar(), [True, False, True, False], "lade(): getrackt+0 = ausverkauft, ungetrackt+0 = kaufbar, getrackt+5 = kaufbar, None = ausverkauft"),
        (ausverkauft_oben([("a", True, True, "", (0, "x"), False), ("b", True, True, "", (0, "x"), True), ("i", False, True, "", (0, "x"), False)]),
         1, "Entwurf zählt nicht als ausverkauft oben"),
        (kostueme_oben([("a", True, True, "", (0, "x"), False), ("b", True, True, "", (0, "x"), True)]), 1, "ausverkauftes Kostüm zählt nicht als Kostüm oben"),
        # 14.10.2026 S2a: Kostüm-Klassen + Mischung
        (kostuem_klasse("Kostüm Sternenhexe", "Kostüm", ["Grösse"], ["damenkostuem"]), (0, "damenkostuem"), "Kostüm + Grösse = 0"),
        (kostuem_klasse("Kostüm Hexe schwarz", "Kostüm", ["Title"], []), (1, "andere"), "Kostüm Einheitsgrösse = 1"),
        (kostuem_klasse("Kinderkostüm Falbala", "", ["Title"], ["kinderkostuem"])[0], 1, "Kinderkostüm ohne Grösse = 1"),
        (kostuem_klasse("Blutige abgeschnittene Hand", "Partydeko & Ballone", ["Title"], ["kostuem-accessoire"])[0], 3,
         "Hand (Tag kostuem-accessoire!) = Deko 3"),
        (kostuem_klasse("Horrorpuppe", "Spielzeug & Spiele", ["Title"], [])[0], 3, "Horrorpuppe = 3"),
        (kostuem_klasse("Kanister Theaterblut 2 Liter", "Schminke", ["Title"], [])[0], 3, "Theaterblut = 3"),
        (kostuem_klasse("Hexenbesen gekrümmt", "Kostüm-Zubehör", ["Title"], [])[0], 2, "Hexenbesen = Zubehör 2"),
        (kostuem_klasse("Blumenkranz Hippie", "Kostüm-Zubehör", ["Title"], [])[0], 2, "Blumenkranz ≠ Blut (Wortanfang)"),
        (kostuem_klasse("Plüsch-Overall Kostüm Einhorn", "Spielzeug & Spiele", ["Grösse"], [])[0], 0, "Kostüm vor Spielzeug-Typ"),
        (kostuem_klasse("Kostüm Vampirin mit Blut", "Kostüm", ["Size"], [])[0], 0, "Kostüm vor Blut-Wort"),
        (ziel_reihenfolge([("hand", True, True, "", (3, "andere")), ("k1", True, True, "", (0, "damenkostuem")),
                           ("cj", True, False, "", (0, "andere")), ("k2", True, True, "", (0, "damenkostuem")),
                           ("hut", True, True, "", (2, "andere")), ("k3", True, True, "", (0, "kinderkostuem")),
                           ("eg", True, True, "", (1, "andere"))], True),
         ["k1", "k3", "k2", "eg", "hut", "hand", "cj"], "Kostüme gemischt vor Einheitsgrösse vor Zubehör vor Deko, CJ danach"),
        (ziel_reihenfolge([("a", True, False, "", (0, "x")), ("b", True, True, "", (3, "x"))]), ["b", "a"],
         "ohne kostuem_zuerst unverändert"),
        (bool(KEIN_KOSTUEM_RE.search("Wintermütze für Kinder leuchtende LED Weihnachten")), True, "Wintermütze kein Kostüm-Zubehör"),
        (bool(KEIN_KOSTUEM_RE.search("Mütze Nikolaus · Weihnachtsmann")), False, "Nikolausmütze bleibt Kostüm-Zubehör"),
        (bool(KEIN_KOSTUEM_RE.search("Hexenhut mit Schleier")), False, "Hexenhut bleibt"),
        (endspurt({"ab": dt.date(2026, 10, 2), "schnell_bis": dt.date(2026, 10, 26)}, dt.date(2026, 10, 26)), True, "Endspurt bis 26.10."),
        (endspurt({"ab": dt.date(2026, 10, 2), "schnell_bis": dt.date(2026, 10, 26)}, dt.date(2026, 10, 27)), False, "ab 27.10. kein Endspurt"),
        (bool(SATZ_RE("halloween").search('<p>a</p><p data-lux-anlass="halloween">x <a href="/y">y</a></p>')), True, "Satz-Marke gefunden"),
        (SATZ_RE("halloween").sub("", '<p>a</p><p data-lux-anlass="halloween">x</p><p>b</p>'), "<p>a</p><p>b</p>", "Satz entfernt sauber"),
        # 13.10. Kauf-Strecke Klasse 3: Fenster aus der Kalibrierung (schnell 4, langsam 12, Kassen-Zusage 21 WT)
        (hinweis_fenster(dt.date(2026, 10, 31), {"schnell": 4, "langsam": 12, "zusage_langsam_max": 21}),
         {"ab": dt.date(2026, 10, 2), "kipptag": dt.date(2026, 10, 15), "schnell_bis": dt.date(2026, 10, 26)},
         "Halloween: Hinweis ab Fr 02.10., Kipptag Do 15.10., Lager bis Mo 26.10."),
        (plus_werktage(dt.date(2026, 10, 14), 12) <= dt.date(2026, 10, 31), True, "Mi 14.10. + 12 WT = Fr 30.10. noch rechtzeitig"),
        (datum_text(dt.date(2026, 10, 31)), "Sa, 31. Okt.", "Datumstext"),
        (hinweis_fenster(dt.date(2026, 12, 24), {"schnell": 4, "langsam": 12, "zusage_langsam_max": 21})["kipptag"],
         dt.date(2026, 12, 9), "Weihnachten: Kipptag Mi 09.12."),
        (top_schnell([("a", True, True), ("x", False, False), ("b", True, True)]), (True, 2), "oben schnell (Entwurf zählt nicht)"),
        (top_schnell([("a", True, True), ("b", True, False)]), (False, 1), "oben ein langsamer → kein Link"),
        (top_schnell([]), (False, 0), "leere Kollektion → kein Link"),
        (hinweis_eintrag({"hinweis_tag": "halloween", "anlass": "Halloween"}, dt.date(2026, 10, 31),
                         hinweis_fenster(dt.date(2026, 10, 31), {"schnell": 4, "langsam": 12, "zusage_langsam_max": 21}),
                         "halloween")["kipptag"], "20261015", "Metafeld: Kipptag als Zahl JJJJMMTT"),
        # 08.12.2026 Lieferanten-Zusage (Fortura: «22.12. bestellt – 24.12. geliefert»)
        (hinweis_fenster(dt.date(2026, 12, 24), WT7)["schnell_bis"], dt.date(2026, 12, 15), "Weihnachten ohne Zusage: Lager bis Di 15.12. (7 WT, vorsichtige Annahme)"),
        (sorted(hinweis_fenster(dt.date(2026, 12, 24), WT7)), ["ab", "kipptag", "schnell_bis"], "ohne Zusage genau drei Schlüssel (kein schnell_bis_fest)"),
        (hinweis_fenster(dt.date(2026, 12, 24), WT7, dt.date(2026, 12, 22))["schnell_bis"], dt.date(2026, 12, 21), "mit Zusage 22.12.: Lager bis Mo 21.12. (min(Zusage, Kassen-Tag): die Kasse trägt den 22.12. nicht)"),
        ({k: v for k, v in hinweis_fenster(dt.date(2026, 12, 24), WT7, dt.date(2026, 12, 22)).items() if k not in ("schnell_bis", "schnell_bis_fest")},
         {k: v for k, v in hinweis_fenster(dt.date(2026, 12, 24), WT7).items() if k != "schnell_bis"}, "Zusage ändert ab und kipptag nicht (die gehören der langsamen Ware)"),
        (hinweis_fenster(dt.date(2026, 12, 24), WT7, dt.date(2026, 12, 22)).get("schnell_bis_fest"), True, "mit Zusage trägt das Fenster schnell_bis_fest"),
        (hinweis_fenster(dt.date(2026, 12, 24), WT7, dt.date(2026, 12, 24))["schnell_bis"], dt.date(2026, 12, 15), "Zusage am Anlasstag selbst wird ignoriert"),
        (hinweis_fenster(dt.date(2026, 12, 24), WT7, dt.date(2026, 12, 30))["schnell_bis"], dt.date(2026, 12, 15), "Zusage NACH dem Anlass wird ignoriert"),
        (hinweis_fenster(dt.date(2026, 12, 24), WT7, "2026-12-22")["schnell_bis"], dt.date(2026, 12, 15), "Zusage als Text (kein Datum) wird ignoriert"),
        (hinweis_fenster(dt.date(2026, 12, 24), WT7, dt.datetime(2026, 12, 22, 9, 0))["schnell_bis"], dt.date(2026, 12, 15), "Zusage als datetime wird ignoriert"),
        (hinweis_fenster(dt.date(2026, 12, 24), WT7, None).get("schnell_bis_fest"), None, "ohne Zusage kein schnell_bis_fest"),
        (zusage_bis({"schnell_bis_zusage": {"2026-12-24": {"bis": "2026-12-22", "frei": True, "quelle": "x"}}}, dt.date(2026, 12, 24)), (dt.date(2026, 12, 22), None), "zusage_bis: gültiger, FREIGEGEBENER Eintrag"),
        (zusage_bis({}, dt.date(2026, 12, 24)), (None, None), "zusage_bis: keine Zusage = kein Fehler"),
        (zusage_bis({"schnell_bis_zusage": {"2026-12-25": {"bis": "2026-12-22"}}}, dt.date(2026, 12, 24)), (None, None), "zusage_bis: Eintrag eines anderen Anlasses zählt nicht"),
        (zusage_bis({"schnell_bis_zusage": {"2026-12-24": {"bis": "kaputt"}}}, dt.date(2026, 12, 24))[0], None, "zusage_bis: ungültiges Datum → keine Zusage"),
        (zusage_bis({"schnell_bis_zusage": {"2026-12-24": {"bis": "kaputt"}}}, dt.date(2026, 12, 24))[1] is not None, True, "zusage_bis: ungültiges Datum → Befundtext"),
        (zusage_bis({"schnell_bis_zusage": {"2026-12-24": {}}}, dt.date(2026, 12, 24))[1] is not None, True, "zusage_bis: Eintrag ohne «bis» → Befundtext"),
        (zusage_bis({"schnell_bis_zusage": {"2026-12-24": {"bis": "2026-12-24"}}}, dt.date(2026, 12, 24))[0], None, "zusage_bis: «bis» = Anlasstag → keine Zusage"),
        (zusage_bis({"schnell_bis_zusage": {"2026-12-24": {"bis": "2026-12-24"}}}, dt.date(2026, 12, 24))[1] is not None, True, "zusage_bis: «bis» = Anlasstag → Befundtext"),
        (endspurt(hinweis_fenster(dt.date(2026, 12, 24), WT7, dt.date(2026, 12, 22)), dt.date(2026, 12, 21)), True, "Endspurt mit Zusage: Mo 21.12. noch drin (ganzer Tag, ohne Uhrzeit)"),
        (endspurt(hinweis_fenster(dt.date(2026, 12, 24), WT7, dt.date(2026, 12, 22)), dt.date(2026, 12, 22)), False, "Endspurt mit Zusage: Di 22.12. vorbei (die Kasse trägt den 22.12. nicht)"),
        (endspurt(hinweis_fenster(dt.date(2026, 12, 24), WT7), dt.date(2026, 12, 16)), False, "Endspurt ohne Zusage: Mi 16.12. vorbei (Altverhalten)"),
        (ist_schnell_zu_spaet(dt.date(2026, 12, 21), hinweis_fenster(dt.date(2026, 12, 24), WT7, dt.date(2026, 12, 22)), plus_werktage(dt.date(2026, 12, 21), 7), dt.date(2026, 12, 24)),
         False, "zu spät? mit Zusage: Mo 21.12. noch rechtzeitig (die 7-WT-Rechnung allein würde «zu spät» sagen)"),
        (ist_schnell_zu_spaet(dt.date(2026, 12, 22), hinweis_fenster(dt.date(2026, 12, 24), WT7, dt.date(2026, 12, 22)), plus_werktage(dt.date(2026, 12, 22), 7), dt.date(2026, 12, 24)),
         True, "zu spät? mit Zusage: Di 22.12. zu spät (Kassen-Tag war Mo 21.12.)"),
        (ist_schnell_zu_spaet(dt.date(2026, 12, 15), hinweis_fenster(dt.date(2026, 12, 24), WT7), plus_werktage(dt.date(2026, 12, 15), 7), dt.date(2026, 12, 24)),
         False, "zu spät? ohne Zusage: Di 15.12. noch rechtzeitig (Altverhalten)"),
        (ist_schnell_zu_spaet(dt.date(2026, 12, 16), hinweis_fenster(dt.date(2026, 12, 24), WT7), plus_werktage(dt.date(2026, 12, 16), 7), dt.date(2026, 12, 24)),
         True, "zu spät? ohne Zusage: Mi 16.12. zu spät (Altverhalten)"),
    ]
    pruef += _neue_pruefungen()
    for ist, soll, name in pruef:
        ok = ist == soll
        f += not ok
        print(f"  {'OK  ' if ok else 'FEHL'} {name} → {ist}")
    # 08.12.2026 (Befund 7): der TAGESLAUF — main()/band_abgleich/satz_abgleich/FR gegen einen Stub-Shop (kein Netz, alle Ausgabedateien in einem Wegwerf-Ordner), Tor zu/offen/Zusage frei
    # × Stichtage 08.12.–26.12., plus die vier Verdrahtungs-Mutanten der Prüfer. Fehlt das Testmodul oder stürzt es ab, ist der Selbsttest ROT (fail-closed: der Aufseher startet SCHARF nur bei grünem Selbsttest).
    try:
        import test_anlass_lauf
        n_lauf, fehler_lauf = test_anlass_lauf.laufe(sys.modules[__name__])
    except Exception as e:  # noqa: BLE001
        n_lauf, fehler_lauf = 0, [f"Tageslauf-Test nicht ausführbar: {type(e).__name__}: {e}"]
    for z in fehler_lauf:
        print(f"  FEHL Tageslauf: {z}")
    f += len(fehler_lauf)
    print(f"  Tageslauf-Prüfungen: {n_lauf} ({len(fehler_lauf)} rot)")
    print("SELBSTTEST", "OK" if not f else f"FEHLER ({f})")
    return 0 if not f else 1


def _jetzt_aus_argv(argv):
    """--jetzt=JJJJ-MM-TTTHH:MM (Simulation, Schweizer Zeit) → datetime | None. Beendet mit Exit 2 (und Klartext), wenn --jetzt (1) mit SCHARF=1 verlangt wird — eine erfundene Uhrzeit darf nie in den Shop
    schreiben — oder (2) ohne --band: der Tageslauf würde simulierte Stände in dropship/_anlass_hinweis.json und dropship/ANLASS-LIEFERZEIT.md schreiben, die die Ampel liest (Prüfer 08.12.2026, Mangel 1)."""
    for x in argv:
        if x.startswith("--jetzt="):
            if SCHARF:
                print("ABBRUCH: --jetzt (Simulation) niemals mit SCHARF=1 — eine erfundene Uhrzeit darf nichts in den Shop schreiben")
                sys.exit(2)
            if "--band" not in argv:
                print("ABBRUCH: --jetzt (Simulation) gilt nur zusammen mit --band (z. B. --band --jetzt=2026-12-21T12:05) — der Tageslauf würde sonst simulierte Stände in "
                      "dropship/_anlass_hinweis.json und dropship/ANLASS-LIEFERZEIT.md schreiben, und beide füttern die Ampel")
                sys.exit(2)
            try:
                return dt.datetime.fromisoformat(x.split("=", 1)[1])
            except ValueError:
                print("ABBRUCH: --jetzt erwartet JJJJ-MM-TTTHH:MM (z. B. 2026-12-21T12:05)")
                sys.exit(2)
    return None


LOCK_DATEI = "/tmp/lock_anlass_lieferzeit.lock"    # dasselbe Schloss wie der Aufseher (fixer_keepalive.sh: «exec 9>/tmp/lock_anlass_lieferzeit.lock; flock -n 9 || exit 0»)


def schloss_nehmen():
    """Nicht blockierendes flock auf LOCK_DATEI → die offene Datei (sie HÄLT das Schloss; close() gibt es frei) oder None, wenn es belegt ist (ein Aufseher-Lauf oder ein anderer --band-Lauf arbeitet
    gerade). Kann die Datei nicht geöffnet oder gesperrt werden (OSError ausser «belegt»), wirft das OSError — nie stillschweigend ohne Schloss weiterarbeiten."""
    import fcntl
    f = open(LOCK_DATEI, "a")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        f.close()
        return None
    except BaseException:
        f.close()
        raise
    return f


def cli(argv, gql=None, tab=None):
    """Die Befehlszeile (08.12.2026 aus __main__ ausgelagert, damit der Selbsttest die Verdrahtung prüft) → Rückgabecode. --selbsttest · --band [--jetzt=…] (Zeitgenau-Modus, unter dem Schloss des
    Aufsehers; belegt → Klartext + Exit 0) · --hinweis · sonst der Tageslauf (ohne Schloss: den hält der Aufseher schon um den Aufruf). Beendet mit sys.exit(2), wenn --jetzt falsch verwendet wird.
    gql/tab: nur für den Selbsttest (Stub-Shop)."""
    if "--selbsttest" in argv:
        return selbsttest()
    jetzt = _jetzt_aus_argv(argv)
    if "--band" in argv:
        try:
            sperre = schloss_nehmen()
        except OSError as e:
            print(f"ANLASS-BAND: Schloss {LOCK_DATEI} nicht nutzbar ({type(e).__name__}: {e}) — nichts getan")
            return 1
        if sperre is None:
            print(f"ANLASS-BAND: Schloss {LOCK_DATEI} belegt — ein Aufseher-Lauf der Wache (oder ein anderer --band-Lauf) arbeitet gerade und stellt Band und Satz selbst um. "
                  "Nichts getan; in ein paar Minuten erneut starten.")
            return 0
        try:
            return main_band(gql=gql, tab=tab, jetzt=jetzt)
        finally:
            sperre.close()
    return main(nur_hinweis="--hinweis" in argv, gql=gql, tab=tab, jetzt=jetzt)


if __name__ == "__main__":
    sys.exit(cli(sys.argv[1:]))
