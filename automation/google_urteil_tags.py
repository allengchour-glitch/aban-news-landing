#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""google_urteil_tags.py — Googles eigene Urteile «kein Ziel mehr» → die vorhandenen Sperr-Tags (08.12.2026).

BRÜCKE zwischen zwei Werkzeugen, die bisher nichts voneinander wussten:
  google_feedback_wache.py         MISST täglich die Diagnosen der App «Google & YouTube» → dropship/_google_feedback_stand.json (setzt nichts)
  google_sperrtags_durchsetzen.py  nimmt jeden ACTIVE-Träger eines Sperr-Tags aus dem Google-Kanal (EIN Ort für das Entpublizieren)
Es fehlte der Schritt «Urteil → Tag». Dieses Werkzeug setzt NUR das Tag (tagsAdd, genau ein Tag — nie andere Tags, nie Status, nie Veröffentlichung)
und nimmt NICHTS selbst aus dem Kanal. Die Ware bleibt im Onlineshop kaufbar (Hausregel merchant_issue_fix.py:8-11).

WAS «ziel_leer» BELEGT — und was NICHT (gelesen, nicht geraten; Datei:Zeile, Stand 08.12.2026):
  BELEGT    google_feedback_wache.py:52       ZIEL_LEER = « in []»: die Meldung der App trägt eine LEERE Zielliste («… in [] [CH]»)
  BELEGT    google_feedback_wache.py:528-530  je Meldung einer Blocker-Klasse klassen[k] += 1, trägt sie « in []», auch ziel_leer[k] += 1 (MELDUNGEN, nicht Produkte)
  BELEGT    google_feedback_wache.py:531-533  handles[k] bekommt je Meldung EIN Handle, höchstens HANDLES_MAX (:40, 300): kürzer als klassen[k] = abgeschnitten, LÄNGER = unmöglich (widersprüchlich)
  BELEGT    google_feedback_wache.py:545-548  vollstaendig = (seiten < SEITEN_MAX); «stand» = UTC-Zeit im Format %Y-%m-%dT%H:%MZ (:547)
  BELEGT    google_feedback_wache.py:143-157  einordnen() trennt Shopping-Ads-only, Ausland, «Personalized advertising», Demand Gen und «… under review» VOR klassen ab
  UNBELEGT  google_feedback_wache.py:49-51    «Bedeutung unbelegt → nur zählen, nicht umdeuten»; Journal 08.10. (GEDAECHTNIS-JOURNAL.md:3569-3573): «Was [] bei Google
            bedeutet, ist nirgends dokumentiert»; dropship/GOOGLE-FEEDBACK.md:27: ausser bei «Inappropriate image» weiter UNBELEGT (Wahrheit = Merchant Center)
  GEGENBEISPIELE mit derselben leeren Liste: «Personalized advertising: … in [] [CH]» (nur Targeting, Journal 08.10.) und «Inappropriate image in []» (Demand Gen,
            google_feedback_wache.py:53-58, Journal 14.10.): «[]» allein beweist also NICHT «alle Ziele gesperrt».
  DARUM trägt die Tabelle URTEIL_TAG die Entscheidung, nicht die leere Liste: nur Googles eigene Richtlinienklassen (Erwachsenen-Inhalt, Drogen), die die Hausregel
  «aus dem Google-Kanal, Shop bleibt» ohnehin trifft (merchant_issue_fix.py:3-6, 27-32; Präzedenz Journal 29.11. «merchant fix»). ziel_leer ist ein zusätzliches TOR (es
  verengt nur), und die Wirkung ist umkehrbar (--zurueck).

TORE (fail-closed: Grund auf die Konsole, Exit 3, NICHTS im Shop oder Ledger geschrieben): Stand-Datei fehlt/kaputt · «vollstaendig» nicht true · «stand» fehlt/unlesbar/älter als 36 h/in
der Zukunft · handles[Klasse] kürzer (abgeschnitten) ODER länger (widersprüchlich) als klassen[Klasse] · ziel_leer[Klasse] grösser als klassen[Klasse] · Handle-Format ungültig ·
Stand widersprüchlich · mehr als 30 Urteile in einem Lauf (Deckel, GUT_MAX hebt ihn an) · Ledger oder Gedächtnis unlesbar · kein Shop-Token · google_feedback_wache.py nicht ladbar ·
Shopify beim Lesen nicht erreichbar. UNZUGEORDNET (Klasse weder in der Tabelle noch in BEKANNT_HARMLOS, oder nur teilweise «in []») wird gezählt und gemeldet, nie geschrieben.

LIVE-PRÜFUNG VOR DEM TAGGEN (Prüferbefund 08.12.2026): der Stand ist bis 36 h alt (plus der Takt des Aufsehers). Darum liest ablauf() je Handle auch product.feedback (nur lesen, ~5 Punkte) und
ordnet jedes Urteil ein — mit DERSELBEN Auslegung wie die Wache (google_feedback_wache.einordnen/klasse/ZIEL_LEER, nur die App «Google & YouTube»):
  live bestätigt   die Meldung der Klasse steht noch immer « in []» am Produkt                          → wird getaggt
  Meldung weg      Produkt IM Kanal, aber Google nennt die Klasse nicht mehr mit « in []»                → wird NICHT getaggt (Urteil aufgehoben, oder das Handle gehört einem anderen Produkt)
  nicht prüfbar    Produkt NICHT im Kanal: product.feedback ist dann leer (GEMESSEN 08.12.: zwei Träger)  → wird getaggt (Urteil nur aus dem Stand), in Trockenlauf und Schlusszeile getrennt gezählt
GEDÄCHTNIS (Prüferbefund 08.12.2026): Googles Urteile leben nur im jüngsten Stand; verlässt ein Produkt den Kanal, verschwindet sein Urteil beim nächsten Scan — und mit ihm der Grund, es zu sperren.
Darum merkt sich das Werkzeug jedes Urteil, das es in einem Stand sieht (dropship/_google_urteile_gesehen.tsv, nur anhängen, nur mit SCHARF), bis es erledigt ist (getaggt, schon getaggt, Meldung weg,
Produkt fehlt, oder per --zurueck zurückgenommen); offene Vormerkungen bis 14 Tage alt werden zum aktuellen Stand dazugenommen. Die Vormerkung entsteht VOR dem ersten Shopify-Zugriff
(Write-ahead: auch ein Lauf, der Shopify nicht lesen kann, hinterlässt die Urteile). Ohne Gedächtnis bliebe ein Urteil nur dann erhalten, wenn ein Lauf es zufällig vor dem nächsten Wache-Scan sah.

AUFRUF
  python3 automation/google_urteil_tags.py               Trockenlauf (Vorgabe): liest Stand + Gedächtnis + Shop, schreibt NICHTS (auch kein Ledger, kein Gedächtnis)
  SCHARF=1 python3 automation/google_urteil_tags.py      merkt die Urteile vor, setzt je Urteil das Tag (nur wenn es fehlt und das Urteil nicht aufgehoben ist), liest zurück,
                                                         schreibt dropship/_google_urteil_tags.tsv und schliesst die Vormerkung
  SCHARF=1 python3 automation/google_urteil_tags.py --zurueck   entfernt NUR Tags, die das Ledger als «getaggt» führt (ohne SCHARF: Trockenlauf); schliesst offene Vormerkungen dieser Tags
  python3 automation/google_urteil_tags.py --selbsttest  Attrappen + Mutationsprobe, ohne Netz, schreibt nichts
Umgebung: GUT_MAX hebt den Deckel (30 Urteile je Lauf) an; nur für Proben: GUT_STAND, GUT_LEDGER, GUT_GEDAECHTNIS lenken auf andere Pfade. Exit: 0 ok · 2 Schreib-/Rücklesefehler (Handle genannt) · 3 verweigert.
Letzte Zeile jedes Urteils-Laufs: «GOOGLE-URTEILE: <n> Urteile ohne Ziel · <m> getaggt|würde taggen · <k> schon getaggt · <i> noch im Kanal · <u> unzugeordnet · Stand <Zeit> ·
live bestätigt <a> · nicht prüfbar <b> · Meldung weg <w> · aus dem Gedächtnis <g>» (die ersten sechs Felder und ihre Reihenfolge sind der Vertrag mit dem Aufseher).
"""
import ast
import contextlib
import copy
import datetime
import faulthandler
import http.client
import importlib
import inspect
import io
import json
import os
import re
import ssl
import sys
import tempfile
import time
import types
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
if HIER not in sys.path:
    sys.path.insert(0, HIER)
from eimer_etikette import nachlauf  # noqa: E402  (Eimer-Etikette nach jeder Antwort, wie im Durchsetzer)

SHOP_NAME = "au3j0y-hq.myshopify.com"
API_URL = f"https://{SHOP_NAME}/admin/api/2026-01/graphql.json"
CA_BUNDLE = "/root/.ccr/ca-bundle.crt"
TOKEN_DATEI = "/tmp/cj_shop_token.txt"
GOOGLE = "gid://shopify/Publication/302872297857"
STAND_ALTER_MAX_H = 36
STAND_FORMAT = "%Y-%m-%dT%H:%MZ"
STAND_MUSTER = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z")
ZUKUNFT_TOLERANZ_MIN = 10
AKTIONEN = ("getaggt", "schon", "fehlt", "zurueck")
EXIT_RUECKLESEN = 2
EXIT_VERWEIGERT = 3
NETZ_VERSUCHE = 3
DROSSEL_MAX = 8
DROSSEL_WARTE_MAX_S = 30.0


def _max_urteile():
    roh = os.environ.get("GUT_MAX", "")
    return int(roh) if roh.isdigit() and int(roh) > 0 else 30


MAX_URTEILE = _max_urteile()   # Deckel je Lauf: ein Massenereignis ist kein Automatismus; GUT_MAX hebt ihn bewusst an


def repo_wurzel():
    """Wie google_sperrliste._repo(): $REPO, Lage der Datei, Arbeitsverzeichnis, fester Pfad — gültig nur mit dropship/ UND automation/."""
    for k in (os.environ.get("REPO"), os.path.dirname(HIER), os.getcwd(), "/home/user/aban-news-landing"):
        if k and os.path.isdir(os.path.join(k, "dropship")) and os.path.isdir(os.path.join(k, "automation")):
            return k
    return os.path.dirname(HIER)


STAND_PFAD = os.environ.get("GUT_STAND") or os.path.join(repo_wurzel(), "dropship", "_google_feedback_stand.json")
LEDGER_PFAD = os.environ.get("GUT_LEDGER") or os.path.join(repo_wurzel(), "dropship", "_google_urteil_tags.tsv")
GEDAECHTNIS_PFAD = os.environ.get("GUT_GEDAECHTNIS") or os.path.join(repo_wurzel(), "dropship", "_google_urteile_gesehen.tsv")
GEDAECHTNIS_TAGE = 14        # so lange gilt eine OFFENE Vormerkung (Urteil aus einem früheren Stand); danach braucht es ein frisches Urteil im Stand
GOOGLE_APP = "Google & YouTube"   # nur die Meldungen dieser App zählt die Wache (google_feedback_wache.main: «if app != "Google & YouTube"»)


class Verweigerung(Exception):
    """Fail-closed: das Werkzeug schreibt NICHTS (Exit 3); die Meldung nennt den Grund."""


class ShopFehler(Exception):
    """Shopify nicht les-/schreibbar; die Meldung nennt den Grund (nie «Shopify antwortet nicht» ohne Grund, Lehre 17.09.2026)."""


# ── Tabelle: Googles Klasse (EXAKT in Googles Schreibweise) → Tag ───────────────────────────────────────────────────────
# Nur Googles eigene Richtlinienklassen. NIE: «Personalized advertising: …» (merchant_issue_fix.RICHTLINIE kennt sie, hier bewusst nicht: nur Targeting),
# Bildklassen, Wartezustände, Demand-Gen-Klassen — sie stehen in BEKANNT_HARMLOS. Wer diese Tabelle ändert, ändert auch den Selbsttest (er hält sie fest).
URTEIL_TAG = {
    "Restricted adult content": "google-gesperrt-adult",
    "Adult-oriented content": "google-gesperrt-adult",
    "Illegal drugs": "google-gesperrt-cbd",
}
TAGS_ERLAUBT = frozenset(URTEIL_TAG.values())

# Klassen, die im Stand stehen können und KEIN Richtlinienurteil sind. Alles, was weder hier noch in der Tabelle steht, wird UNZUGEORDNET gemeldet.
BEKANNT_HARMLOS = {
    "Image processing or experiencing delays": "Bildklasse: Google verarbeitet das Bild noch (vorübergehend), kein Richtlinienurteil",
    "Promotional overlay on image": "Bildklasse (Text/Overlay im Bild): zuständig google_overlay_bereinigen.py / google_bild_tausch.py, kein Richtlinienurteil",
    "Unable to show image": "Bildklasse (Abruf): zuständig google_bild_abruf.py, kein Richtlinienurteil",
    "Image not processed": "Bildklasse (Verarbeitung, Warteschlange bei Google), kein Richtlinienurteil",
    "Image too small": "Bildklasse: laut google_sperrliste.py:82-84 nur Warnung für Shopping Ads, kein Ausschlussgrund",
    "Item pending processing": "Wartezustand: Google verarbeitet den Artikel noch, kein Urteil",
    "Product page unavailable": "Seitenfehler (404 bei Google), keine Richtlinie: Reparatur über die Onlineshop-Publikation (dropship/GOOGLE-FEEDBACK.md)",
    "Image under review": "Prüf-Warteschlange bei Google (google_feedback_wache.WARTET), kein Urteil",
    "Title under review": "Prüf-Warteschlange bei Google (google_feedback_wache.WARTET), kein Urteil",
    "Inappropriate image": "Demand-Gen-Bildregel (google_feedback_wache.DEMAND_GEN_KLASSEN), kein Gratis-Eintrag-Urteil",
}
PERSONALISIERT = re.compile(r"^\s*Personalized advertising:", re.I)   # = google_feedback_wache.NUR_PERSONALISIERT (:48)
HANDLE_ERLAUBT = re.compile(r"[^\s\x00-\x1f\x7f/\\?#%&\"'<>:;,]+")


def harmlos_grund(klasse):
    """Begründung, wenn die Klasse bekannt harmlos ist (kein Richtlinienurteil, nie ein Sperr-Tag); sonst ''."""
    if klasse in BEKANNT_HARMLOS:
        return BEKANNT_HARMLOS[klasse]
    if PERSONALISIERT.match(klasse):
        return "nur Targeting personalisierter Werbung (google_feedback_wache.NUR_PERSONALISIERT): Gratis-Einträge nicht betroffen"
    return ""  # UNBEKANNT


def aehnlich(klasse):
    """Hinweis, wenn eine UNBEKANNTE Klasse nur in Gross-/Kleinschreibung von einem Tabelleneintrag abweicht (die Tabelle bleibt exakt)."""
    for k in URTEIL_TAG:
        if klasse != k and klasse.casefold() == k.casefold():
            return f"Schreibweise weicht von «{k}» ab (Gross-/Kleinschreibung): die Tabelle ist bewusst exakt, nichts getaggt"
    return ""


def handle_gueltig(h):
    """Shopify-Handle: Zeichenkette, 1–255 Zeichen, klein geschrieben, ohne Leer-/Steuerzeichen und URL-Sonderzeichen (Tab/Zeilenumbruch zerrissen das TSV-Ledger)."""
    return (isinstance(h, str)
            and 0 < len(h) <= 255
            and h == h.lower()
            and HANDLE_ERLAUBT.fullmatch(h) is not None)


def jetzt_utc():
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


def stand_laden(pfad):
    """Liest die Stand-Datei. Fehlt sie oder ist sie kaputt → Verweigerung mit dem Grund."""
    if not os.path.isfile(pfad):
        raise Verweigerung(f"Stand-Datei fehlt: {pfad}")
    try:
        with open(pfad, encoding="utf-8") as f:
            stand = json.load(f)
    except (OSError, ValueError) as e:
        raise Verweigerung(f"Stand-Datei unlesbar ({type(e).__name__}): {pfad}: {e}")
    if not isinstance(stand, dict):
        raise Verweigerung(f"Stand-Datei ist kein JSON-Objekt: {pfad}")
    return stand


def stand_zeit(stand, jetzt):
    """Prüft das Feld «stand» (UTC, Format JJJJ-MM-TTThh:mmZ exakt) → (Text, Alter). Verweigerung bei fehlend/Format/zu alt/Zukunft."""
    roh = stand.get("stand")
    if not isinstance(roh, str) or not STAND_MUSTER.fullmatch(roh):
        raise Verweigerung(f"Feld «stand» fehlt oder ist nicht im Format JJJJ-MM-TTThh:mmZ (UTC): {roh!r}")
    try:
        z = datetime.datetime.strptime(roh, STAND_FORMAT)
    except ValueError as e:
        raise Verweigerung(f"Feld «stand» ist kein gültiger Zeitpunkt ({roh!r}): {e}")
    alter = jetzt - z
    if alter > datetime.timedelta(hours=STAND_ALTER_MAX_H):
        raise Verweigerung(f"Stand {roh} ist {alter.total_seconds() / 3600:.1f} h alt, älter als {STAND_ALTER_MAX_H} h — google_feedback_wache.py hat nicht frisch gemessen")
    if alter < -datetime.timedelta(minutes=ZUKUNFT_TOLERANZ_MIN):
        raise Verweigerung(f"Stand {roh} liegt in der Zukunft (Uhr oder Datei falsch)")
    return roh, alter


def pruefe_stand(stand, jetzt):
    """Die Tore, die für den ganzen Stand gelten. → (stand-Text, Alter) oder Verweigerung."""
    for feld in ("klassen", "handles", "ziel_leer"):
        if not isinstance(stand.get(feld), dict):
            raise Verweigerung(f"Feld «{feld}» fehlt oder ist kein Objekt")
    if stand.get("vollstaendig") is not True:
        raise Verweigerung(f"Stand unvollständig: «vollstaendig» ist {stand.get('vollstaendig')!r}, nicht true (Scan-Deckel erreicht) — ein Teilstand kennt nicht alle Urteile")
    return stand_zeit(stand, jetzt)


def waehle(stand, jetzt, offen=()):
    """Rein (kein Netz, keine Datei). Wählt aus dem Stand die Urteile ohne Ziel — dazu die noch OFFENEN Vormerkungen früherer Stände (Gedächtnis.offen(), höchstens GEDAECHTNIS_TAGE alt).
    → {'urteile': [(handle, klasse, tag)], 'stand_urteile': [(handle, klasse)] (nur die des aktuellen Stands), 'gedaechtnis_urteile': [(handle, klasse)] (nur aus dem Gedächtnis),
       'verworfen': [(handle, klasse, grund)], 'unzugeordnet': [(klasse, n, hinweis)], 'benannte_ziele': [(klasse, n)], 'stand': Text, 'alter_h': Zahl} oder Verweigerung."""
    stand_text, alter = pruefe_stand(stand, jetzt)
    klassen, handles, ziel = stand["klassen"], stand["handles"], stand["ziel_leer"]
    for klasse, n in klassen.items():
        if not isinstance(n, int) or isinstance(n, bool) or n < 0:
            raise Verweigerung(f"klassen[{klasse!r}] ist keine Zahl: {n!r}")
    for t in URTEIL_TAG:
        if t not in klassen and (t in ziel or t in handles):
            raise Verweigerung(f"Stand widersprüchlich: «{t}» steht in ziel_leer/handles, aber nicht in klassen")
    urteile, unzugeordnet, benannte = [], [], []
    for klasse, n in klassen.items():
        tag = URTEIL_TAG.get(klasse)
        if tag is None:
            if not harmlos_grund(klasse):
                unzugeordnet.append((klasse, n, aehnlich(klasse)))
            continue
        z = ziel.get(klasse, 0)
        if not isinstance(z, int) or isinstance(z, bool) or z < 0:
            raise Verweigerung(f"ziel_leer[{klasse!r}] ist keine Zahl: {z!r}")
        if z != n:  # TOR «ziel_leer»: ALLE Meldungen der Klasse müssen « in []» tragen, sonst sind die Handles nicht zuordenbar
            if z > n:   # die Wache zählt « in []» je Meldung (google_feedback_wache:528-530), also nie mehr Meldungen mit Ziel «[]» als Meldungen überhaupt
                raise Verweigerung(f"Stand widersprüchlich: ziel_leer[{klasse!r}] = {z} ist grösser als klassen[{klasse!r}] = {n} — die Wache zählt « in []» je Meldung, "
                                   f"mehr als Meldungen kann es nicht geben (Stand von Hand verändert?)")
            if z == 0:
                benannte.append((klasse, n))
            else:
                unzugeordnet.append((klasse, n, f"gemischt: nur {z} von {n} Meldungen tragen «in []», die Handles sind nicht zuordenbar, nichts getaggt"))
            continue
        liste = handles.get(klasse)
        if not isinstance(liste, list):
            raise Verweigerung(f"handles[{klasse!r}] fehlt oder ist keine Liste")
        # TOR «Handle-Zahl»: die Wache hängt je Meldung genau EIN Handle an (bis HANDLES_MAX, google_feedback_wache:531-533) — also len(handles) == klassen, in BEIDE Richtungen
        if len(liste) < n:
            raise Verweigerung(f"handles[{klasse!r}] abgeschnitten: {len(liste)} Handles für {n} Meldungen (HANDLES_MAX der Wache) — das Urteil ist nicht vollständig bekannt")
        if len(liste) > n:
            raise Verweigerung(f"Stand widersprüchlich: handles[{klasse!r}] nennt {len(liste)} Handles für {n} Meldungen — die Wache hängt je Meldung genau ein Handle an, "
                               f"mehr Handles als Meldungen kann sie nicht liefern (Stand von Hand verändert?); die überzähligen wären nie als Urteil gezählt worden")
        for h in liste:
            if not handle_gueltig(h):
                raise Verweigerung(f"Handle ungültig in handles[{klasse!r}]: {h!r}")
        for h in dict.fromkeys(liste):
            urteile.append((h, klasse, tag))
    stand_urteile = [(h, k) for h, k, _t in urteile]
    gesehen = set(stand_urteile)
    aus_gedaechtnis, verworfen = [], []
    for e in offen:   # offene Vormerkungen früherer Stände: dasselbe Urteil nie doppelt, nur Klassen der heutigen Tabelle, nur innerhalb des Fensters
        try:
            z_e = datetime.datetime.strptime(e["stand"], STAND_FORMAT)
        except ValueError as ex:
            raise Verweigerung(f"Gedächtnis: Stand {e['stand']!r} von {e['handle']!r} ist kein gültiger Zeitpunkt: {ex}")
        alter_e = jetzt - z_e
        if alter_e < -datetime.timedelta(minutes=ZUKUNFT_TOLERANZ_MIN):
            raise Verweigerung(f"Gedächtnis: Stand {e['stand']} von {e['handle']!r} liegt in der Zukunft (Uhr oder Datei falsch)")
        if alter_e > datetime.timedelta(days=GEDAECHTNIS_TAGE):
            continue   # verfallen: ein so altes Urteil ohne frische Meldung zu taggen wäre geraten
        tag_e = URTEIL_TAG.get(e["klasse"])
        if tag_e is None:
            verworfen.append((e["handle"], e["klasse"], "die Klasse steht nicht (mehr) in der Tabelle"))
            continue
        if not handle_gueltig(e["handle"]):
            raise Verweigerung(f"Gedächtnis: Handle ungültig: {e['handle']!r}")
        if (e["handle"], e["klasse"]) in gesehen:
            continue
        gesehen.add((e["handle"], e["klasse"]))
        aus_gedaechtnis.append((e["handle"], e["klasse"]))
        urteile.append((e["handle"], e["klasse"], tag_e))
    if len(urteile) > MAX_URTEILE:
        raise Verweigerung(f"{len(urteile)} Urteile ohne Ziel in einem Stand (Deckel {MAX_URTEILE}) — ein Massenereignis ist kein Automatismus: erst die Ursache klären "
                           f"(Bildtausch? Googles Einstufung?), dann mit GUT_MAX={len(urteile)} bewusst freigeben")
    return {"urteile": urteile, "stand_urteile": stand_urteile, "gedaechtnis_urteile": aus_gedaechtnis, "verworfen": verworfen, "unzugeordnet": unzugeordnet,
            "benannte_ziele": benannte, "stand": stand_text, "alter_h": alter.total_seconds() / 3600}


LAGE_TEXT = {
    "bestaetigt": "live bestätigt",
    "nicht_pruefbar": "nicht prüfbar (Produkt nicht im Kanal, Urteil nur aus dem Stand)",
    "weg": "Meldung weg (Produkt im Kanal, Google nennt die Klasse nicht mehr mit « in []»)",
}


def wache():
    """google_feedback_wache als Modul: EINE Quelle dafür, was eine Meldung bedeutet (einordnen/klasse/ZIEL_LEER). Die Wache hat den Stand geschrieben, also liest sie auch die
    Live-Meldung wieder — eine eigene Kopie würde beim ersten Umbau dort still auseinanderlaufen. Fehlt sie oder eine ihrer Funktionen: Verweigerung (nichts geschrieben)."""
    try:
        w = importlib.import_module("google_feedback_wache")
    except Exception as e:  # noqa: BLE001 — jeder Importfehler heisst: nicht prüfbar
        raise Verweigerung(f"google_feedback_wache.py nicht ladbar ({type(e).__name__}: {e}) — ohne sie ist das Urteil nicht live prüfbar")
    fehlend = [n for n in ("einordnen", "klasse", "ZIEL_LEER") if not hasattr(w, n)]
    if fehlend:
        raise Verweigerung(f"google_feedback_wache.py hat {', '.join(fehlend)} nicht mehr — das Urteil ist nicht live prüfbar (Werkzeug an die Wache anpassen)")
    return w


def urteil_lage(p, klasse):
    """Rein. Wie steht Googles Urteil «<klasse> in []» JETZT an diesem Produkt (p = Antwort von Shop.lies_handle, mit 'meldungen' und 'im_kanal')?
    'bestaetigt'      eine Meldung der App «Google & YouTube» wird von der Wache als Blocker dieser Klasse mit leerer Zielliste gelesen (egal ob das Produkt im Kanal steht)
    'weg'             keine solche Meldung, das Produkt steht aber im Kanal: Google würde sie zeigen → das Urteil ist aufgehoben (oder das Handle gehört einem anderen Produkt)
    'nicht_pruefbar'  keine solche Meldung und das Produkt steht nicht im Kanal: ohne Kanal gibt es kein product.feedback (GEMESSEN 08.12.2026) → nur der Stand belegt das Urteil"""
    w = wache()
    for txt in p["meldungen"]:
        if w.einordnen(txt) == "blocker" and w.klasse(txt) == klasse and w.ZIEL_LEER.search(txt):
            return "bestaetigt"
    return "weg" if p["im_kanal"] else "nicht_pruefbar"


def schlusszeile(n, m, k, i, u, stand_text, scharf, bestaetigt, nicht_pruefbar, weg, gedaechtnis):
    """Die feste Schlusszeile, die der Aufseher abgreift. Die ersten sechs Felder und ihre Reihenfolge sind der Vertrag mit dem Aufseher (sein grep ' · 0 unzugeordnet · ');
    die vier Zahlen dahinter sind die Live-Einordnung (urteil_lage) und die Zahl der Urteile, die nur noch das Gedächtnis kannte."""
    wort = "getaggt" if scharf else "würde taggen"
    return (f"GOOGLE-URTEILE: {n} Urteile ohne Ziel · {m} {wort} · {k} schon getaggt · {i} noch im Kanal · {u} unzugeordnet · Stand {stand_text}"
            f" · live bestätigt {bestaetigt} · nicht prüfbar {nicht_pruefbar} · Meldung weg {weg} · aus dem Gedächtnis {gedaechtnis}")


def sag(text):
    print(text, flush=True)


def verweigert(grund):
    sag(f"⛔ GOOGLE-URTEILE VERWEIGERT: {grund} — schreibe NICHTS (Exit {EXIT_VERWEIGERT})")
    return EXIT_VERWEIGERT


def exitcode(erg):
    return EXIT_RUECKLESEN if erg["fehler"] else 0


def scharf_aus_umgebung(umgebung):
    """Nur «SCHARF=1» schreibt; jeder andere Wert und das Fehlen heissen Trockenlauf."""
    return umgebung.get("SCHARF") == "1"


# ── Shopify: EINE Stelle, vier Methoden ─────────────────────────────────────────────────────────────────────────────────
# Gewählt statt shop_gql.py (hat THROTTLED-Wartezeit, aber keine Eimer-Etikette und liest das Token beim Import ohne Grund) und statt gql() des Durchsetzers
# (hat beides, schluckt aber den Grund: google_sperrtags_durchsetzen.py:54-56 «except Exception: sleep», :62 «ABBRUCH» ohne Grund): eigene gql() mit beidem UND Grund.
# Nur diese Abfrage liest product.feedback (die Live-Prüfung des Urteils, urteil_lage): ~5 Punkte je Handle, nur lesen. Das Rücklesen nach dem Schreiben (Q_LESEN_ID) braucht es nicht.
Q_LESEN_HANDLE = ("query($h:String!,$p:ID!){productByHandle(handle:$h){id handle status tags publishedOnPublication(publicationId:$p) "
                  "feedback{details{app{title} messages{message}}}}}")
Q_LESEN_ID = "query($id:ID!,$p:ID!){product(id:$id){id handle status tags publishedOnPublication(publicationId:$p)}}"
M_TAG_HINZU = "mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){node{id} userErrors{field message}}}"
M_TAG_WEG = "mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){node{id} userErrors{field message}}}"
TOKEN_FORM = re.compile(r"[A-Za-z0-9_\-]{16,200}")


def lies_token():
    """Token aus SHOPIFY_ADMIN_TOKEN oder /tmp/cj_shop_token.txt (wie google_feedback_wache.py:39). Fehlt es → Verweigerung. Der Wert wird nie ausgegeben."""
    t = (os.environ.get("SHOPIFY_ADMIN_TOKEN") or "").strip()
    quelle = "SHOPIFY_ADMIN_TOKEN"
    if not t:
        quelle = TOKEN_DATEI
        if not os.path.isfile(TOKEN_DATEI):
            raise Verweigerung(f"kein Shop-Token: {TOKEN_DATEI} fehlt und SHOPIFY_ADMIN_TOKEN ist nicht gesetzt (shop_token_refresh.sh erneuert es)")
        with open(TOKEN_DATEI, encoding="utf-8") as f:
            t = f.read().strip()
    if not TOKEN_FORM.fullmatch(t):
        raise Verweigerung(f"Shop-Token aus {quelle} ist leer oder hat ein unerwartetes Format (der Wert wird nicht ausgegeben)")
    return t


def _ssl_kontext():
    if os.path.isfile(CA_BUNDLE):
        return ssl.create_default_context(cafile=CA_BUNDLE)
    return ssl.create_default_context()


def _post(nutzlast, token):
    """Ein HTTP-POST an die Admin-API → (Status, Text). Ein HTTP-Fehlerstatus kommt als Zahl zurück; Netzfehler (OSError) wirft."""
    req = urllib.request.Request(API_URL, data=nutzlast, method="POST",
                                 headers={"X-Shopify-Access-Token": token, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60, context=_ssl_kontext()) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def _warte_aus_kosten(d):
    """Wartezeit nach THROTTLED aus throttleStatus (Shopify nennt sie selbst); ohne Angabe 10 s."""
    k = (d.get("extensions") or {}).get("cost") or {}
    t = k.get("throttleStatus") or {}
    frei, rate, kosten = t.get("currentlyAvailable"), t.get("restoreRate"), k.get("requestedQueryCost")
    zahlen = all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (frei, rate))
    if zahlen and rate > 0:
        fehlt = max(float(kosten) if isinstance(kosten, (int, float)) and not isinstance(kosten, bool) else 0.0, 100.0) - frei
        if fehlt > 0:
            return max(2.0, min(DROSSEL_WARTE_MAX_S, fehlt / rate + 1.0))
    return 10.0


def _auswerten(status, text):
    """Rein: (art, daten, grund, warte_s). art: 'ok' | 'gedrosselt' | 'wiederholen' | 'fatal'."""
    if status == 429:
        return "gedrosselt", None, "HTTP 429", 10.0
    if status is None:
        return "wiederholen", None, f"Netzfehler: {str(text)[:200]}", 5.0
    if status >= 500:
        return "wiederholen", None, f"HTTP {status}: {str(text)[:200]}", 5.0
    if status != 200:
        return "fatal", None, f"HTTP {status}: {str(text)[:200]}", 0.0
    try:
        d = json.loads(text)
    except ValueError as e:
        return "wiederholen", None, f"Antwort ist kein JSON ({e}): {str(text)[:200]}", 5.0
    if not isinstance(d, dict):
        return "fatal", None, f"Antwort ist kein Objekt: {str(text)[:200]}", 0.0
    fehler = d.get("errors")
    if fehler and "THROTTLED" in json.dumps(fehler).upper():
        return "gedrosselt", d, "THROTTLED", _warte_aus_kosten(d)
    if fehler:
        return "fatal", d, "GraphQL-Fehler: " + json.dumps(fehler, ensure_ascii=False)[:300], 0.0
    if not isinstance(d.get("data"), dict):
        return "fatal", d, f"Antwort ohne data: {str(text)[:200]}", 0.0
    return "ok", d, "", 0.0


def gql(q, v=None):
    """Eine GraphQL-Anfrage, bei JEDEM Fehler mit Grund. THROTTLED → so lange warten, wie Shopify es nennt, und wiederholen (höchstens DROSSEL_MAX×);
    Netz-/5xx-/JSON-Fehler → höchstens NETZ_VERSUCHE; Antworten mit «errors» → ShopFehler (kein Raten, kein Weitermachen). Antworten laufen durch die Eimer-Etikette."""
    token = lies_token()
    nutzlast = json.dumps({"query": q, "variables": v or {}}).encode("utf-8")
    netz = drossel = 0
    while True:
        try:
            status, text = _post(nutzlast, token)
        except (OSError, http.client.HTTPException) as e:
            status, text = None, f"{type(e).__name__}: {e}"
        art, d, grund, warte = _auswerten(status, text)
        if d is not None and art in ("ok", "fatal"):
            nachlauf(d)
        if art == "ok":
            return d
        if art == "fatal":
            raise ShopFehler(grund)
        if art == "gedrosselt":
            drossel += 1
            if drossel > DROSSEL_MAX:
                raise ShopFehler(f"dauerhaft gedrosselt ({DROSSEL_MAX}x gewartet): {grund}")
        else:
            netz += 1
            if netz >= NETZ_VERSUCHE:
                raise ShopFehler(f"Shopify nach {netz} Versuchen ohne brauchbare Antwort — letzter Grund: {grund}")
            sag(f"  ⚠️ Shopify-Anfrage fehlgeschlagen ({grund[:160]}) — Wiederholung {netz}/{NETZ_VERSUCHE - 1}")
        time.sleep(warte)


def _meldungen(feedback):
    """product.feedback → die Meldungstexte der App «Google & YouTube» (nur diese zählt die Wache; andere Apps wie «Shop» schreiben eigene Meldungen). null/leer = [].
    Eine Form, die nicht zur API passt, ist ein ShopFehler — nie still «keine Meldung»: das hiesse «Urteil aufgehoben» und würde das Taggen verhindern."""
    if feedback is None:
        return []
    if not isinstance(feedback, dict) or not isinstance(feedback.get("details"), list):
        raise ShopFehler(f"unerwartete Feedback-Antwort: {str(feedback)[:200]}")
    texte = []
    for d in feedback["details"]:
        if not isinstance(d, dict) or not isinstance(d.get("app"), (dict, type(None))) or not isinstance(d.get("messages"), (list, type(None))):
            raise ShopFehler(f"unerwartete Feedback-Antwort: {str(d)[:200]}")
        for msg in d.get("messages") or []:
            if not isinstance(msg, dict) or not isinstance(msg.get("message"), str):
                raise ShopFehler(f"unerwartete Feedback-Antwort: {str(msg)[:200]}")
            if (d.get("app") or {}).get("title") == GOOGLE_APP:
                texte.append(msg["message"])
    return texte


def _produkt(p, mit_urteil=False):
    """Antwort-Objekt → {'id','handle','status','tags','im_kanal'} (mit_urteil: dazu 'meldungen', siehe _meldungen) oder None (Produkt fehlt).
    Unerwartete Form → ShopFehler (nie still «fehlt»)."""
    if p is None:
        return None
    if (not isinstance(p, dict) or not all(k in p for k in ("id", "handle", "status", "tags", "publishedOnPublication"))
            or not isinstance(p["tags"], list) or not isinstance(p["publishedOnPublication"], bool)):
        raise ShopFehler(f"unerwartete Produkt-Antwort: {str(p)[:200]}")
    erg = {"id": p["id"], "handle": p["handle"], "status": p["status"], "tags": [str(t) for t in p["tags"]], "im_kanal": p["publishedOnPublication"]}
    if mit_urteil:
        if "feedback" not in p:
            raise ShopFehler(f"unerwartete Produkt-Antwort (ohne feedback): {str(p)[:200]}")
        erg["meldungen"] = _meldungen(p["feedback"])
    return erg


def _tag_schreiben(mutation, feld, pid, tag):
    """tagsAdd/tagsRemove mit GENAU einem Tag aus der Tabelle; userErrors → ShopFehler."""
    if tag not in TAGS_ERLAUBT:
        raise ValueError(f"Tag «{tag}» steht nicht in URTEIL_TAG — dieses Werkzeug schreibt nur Tabellen-Tags")
    d = gql(mutation, {"id": pid, "t": [tag]})
    r = d["data"].get(feld)
    if not isinstance(r, dict):
        raise ShopFehler(f"{feld} ohne Antwort-Objekt: {str(d['data'])[:200]}")
    if r.get("userErrors"):
        raise ShopFehler(f"{feld} userErrors: {json.dumps(r['userErrors'], ensure_ascii=False)[:300]}")


class Shop:
    """Die EINZIGE Stelle dieses Werkzeugs, die Shopify anspricht: vier Methoden. Sie nimmt nichts aus einem Kanal und ändert weder Status noch andere Tags."""

    def lies_handle(self, handle):
        d = gql(Q_LESEN_HANDLE, {"h": handle, "p": GOOGLE})
        if "productByHandle" not in d["data"]:
            raise ShopFehler("Antwort ohne productByHandle")
        return _produkt(d["data"]["productByHandle"], mit_urteil=True)

    def lies_id(self, pid):
        d = gql(Q_LESEN_ID, {"id": pid, "p": GOOGLE})
        if "product" not in d["data"]:
            raise ShopFehler("Antwort ohne product")
        return _produkt(d["data"]["product"])

    def tag_hinzu(self, pid, tag):
        _tag_schreiben(M_TAG_HINZU, "tagsAdd", pid, tag)

    def tag_weg(self, pid, tag):
        _tag_schreiben(M_TAG_WEG, "tagsRemove", pid, tag)


def neuer_shop():
    lies_token()  # fehlt das Token, wird hier verweigert, bevor irgendetwas gelesen wird
    return Shop()


# ── Ledger: nur anhängen ────────────────────────────────────────────────────────────────────────────────────────────────
ZEIT_MUSTER = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")


def ledger_zeile(roh):
    """Eine Ledger-Zeile → dict oder None (kaputt). Spalten: Zeit UTC, Handle, Produkt-ID, Klasse, Tag, Aktion, im_Kanal_vorher (0/1)."""
    t = roh.split("\t")
    if len(t) != 7 or not ZEIT_MUSTER.fullmatch(t[0]) or t[5] not in AKTIONEN or t[6] not in ("0", "1") or not all(t[1:5]):
        return None
    return {"zeit": t[0], "handle": t[1], "pid": t[2], "klasse": t[3], "tag": t[4], "aktion": t[5], "kanal": int(t[6])}


class Ledger:
    """dropship/_google_urteil_tags.tsv — nur anhängen. pfad=None: nur im Speicher (Proben)."""

    def __init__(self, pfad=None):
        self.pfad = pfad
        self.zeilen = []

    def lesen(self):
        self.zeilen = []
        if not self.pfad or not os.path.isfile(self.pfad):
            return self
        with open(self.pfad, encoding="utf-8") as f:
            for nr, roh in enumerate(f, 1):
                roh = roh.rstrip("\n")
                if not roh.strip():
                    continue
                z = ledger_zeile(roh)
                if z is None:
                    raise Verweigerung(f"Ledger {self.pfad} Zeile {nr} unlesbar: {roh[:100]!r}")
                self.zeilen.append(z)
        return self

    def letzte_aktion(self, handle, tag):
        for z in reversed(self.zeilen):
            if z["handle"] == handle and z["tag"] == tag:
                return z["aktion"]
        return None

    def eigene(self):
        """{(handle, tag): (pid, klasse)} — Tags, die dieses Werkzeug gesetzt und noch nicht zurückgenommen hat (die jüngste Zeile getaggt/zurueck entscheidet)."""
        eigen = {}
        for z in self.zeilen:
            schluessel = (z["handle"], z["tag"])
            if z["aktion"] == "getaggt":
                eigen[schluessel] = (z["pid"], z["klasse"])
            elif z["aktion"] == "zurueck":
                eigen.pop(schluessel, None)
        return eigen

    def anhaengen(self, handle, pid, klasse, tag, aktion, im_kanal):
        felder = [time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), handle, pid, klasse, tag, aktion, "1" if im_kanal else "0"]
        if any(("\t" in f or "\n" in f) for f in felder) or aktion not in AKTIONEN or not all(felder[1:5]):
            raise ValueError(f"Ledger-Zeile ungültig: {felder!r}")
        if self.pfad:
            with open(self.pfad, "a", encoding="utf-8") as f:
                f.write("\t".join(felder) + "\n")
        self.zeilen.append(ledger_zeile("\t".join(felder)))


# ── Gedächtnis: welche Urteile wurden in welchem Stand gesehen, und sind sie erledigt? ──────────────────────────────────────
GEDAECHTNIS_ZUSTAENDE = ("gesehen", "erledigt")


def gedaechtnis_zeile(roh):
    """Eine Gedächtnis-Zeile → dict oder None (kaputt). Spalten: Zeit UTC, Stand (Text des Wache-Stands), Handle, Klasse, Zustand (gesehen|erledigt)."""
    t = roh.split("\t")
    if (len(t) != 5 or not ZEIT_MUSTER.fullmatch(t[0]) or not STAND_MUSTER.fullmatch(t[1]) or not handle_gueltig(t[2]) or not t[3].strip()
            or t[3] != t[3].strip() or t[4] not in GEDAECHTNIS_ZUSTAENDE):
        return None
    return {"zeit": t[0], "stand": t[1], "handle": t[2], "klasse": t[3], "zustand": t[4]}


class Gedaechtnis:
    """dropship/_google_urteile_gesehen.tsv — nur anhängen. pfad=None: nur im Speicher (Proben).
    Ein EINTRAG ist (Handle, Klasse, Stand): «dieses Urteil stand in diesem Stand». Zustand = der der LETZTEN Zeile des Eintrags: gesehen (offen) oder erledigt.
    vormerken() schreibt «gesehen» (einmal je Eintrag), erledigen() schreibt «erledigt» für alle offenen Einträge eines Urteils. Ein erledigter Eintrag taggt nie wieder von selbst:
    nur ein NEUES Urteil in einem späteren Stand öffnet einen neuen Eintrag (so wirkt --zurueck, ohne dass das Gedächtnis das Tag zurückholt)."""

    def __init__(self, pfad=None):
        self.pfad = pfad
        self.zeilen = []

    def lesen(self):
        self.zeilen = []
        if not self.pfad or not os.path.isfile(self.pfad):
            return self
        with open(self.pfad, encoding="utf-8") as f:
            for nr, roh in enumerate(f, 1):
                roh = roh.rstrip("\n")
                if not roh.strip():
                    continue
                z = gedaechtnis_zeile(roh)
                if z is None:
                    raise Verweigerung(f"Gedächtnis {self.pfad} Zeile {nr} unlesbar: {roh[:100]!r}")
                self.zeilen.append(z)
        return self

    def offen(self):
        """Die offenen Einträge (jüngster Zustand «gesehen»), in der Reihenfolge ihres ersten Auftretens."""
        letzte = {}
        for z in self.zeilen:
            letzte[(z["handle"], z["klasse"], z["stand"])] = z
        return [z for z in letzte.values() if z["zustand"] == "gesehen"]

    def _anhaengen(self, zustand, stand, handle, klasse):
        felder = [time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), stand, handle, klasse, zustand]
        if gedaechtnis_zeile("\t".join(felder)) is None:
            raise ValueError(f"Gedächtnis-Zeile ungültig: {felder!r}")
        if self.pfad:
            with open(self.pfad, "a", encoding="utf-8") as f:
                f.write("\t".join(felder) + "\n")
        self.zeilen.append(gedaechtnis_zeile("\t".join(felder)))

    def vormerken(self, urteile, stand):
        """urteile: [(handle, klasse)] des Stands `stand` (Text). Schreibt «gesehen» für jedes, das in DIESEM Stand noch nicht eingetragen ist (egal in welchem Zustand). → Zahl neuer Zeilen."""
        vorhanden = {(z["handle"], z["klasse"], z["stand"]) for z in self.zeilen}
        neu = 0
        for handle, klasse in urteile:
            if (handle, klasse, stand) not in vorhanden:
                self._anhaengen("gesehen", stand, handle, klasse)
                vorhanden.add((handle, klasse, stand))
                neu += 1
        return neu

    def erledigen(self, handle, klasse):
        """Schliesst ALLE offenen Einträge dieses Urteils (jeden Stand). → Zahl geschriebener Zeilen."""
        n = 0
        for z in self.offen():
            if z["handle"] == handle and z["klasse"] == klasse:
                self._anhaengen("erledigt", z["stand"], handle, klasse)
                n += 1
        return n

    def erledigen_tag(self, handle, tag):
        """Rückweg: schliesst alle offenen Einträge dieses Handles, deren Klasse auf `tag` führt (die Tabelle von heute). → Zahl geschriebener Zeilen."""
        n = 0
        for z in self.offen():
            if z["handle"] == handle and URTEIL_TAG.get(z["klasse"]) == tag:
                self._anhaengen("erledigt", z["stand"], handle, z["klasse"])
                n += 1
        return n


# ── Ablauf ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def ablauf(urteile, shop, ledger=None, scharf=False, ausgabe=sag, gedaechtnis=None):
    """Live lesen, dann (nur mit scharf) schreiben. urteile: [(handle, klasse, tag)].
    → {'n','taggen','schon','fehlt','fehler','im_kanal','bestaetigt','nicht_pruefbar','weg'}.
    Jedes Urteil wird LIVE eingeordnet (urteil_lage, aus dem ersten Lesen — vor dem ersten Schreiben): ein Träger IM Kanal, dessen Meldung Google nicht mehr nennt («weg»), wird NICHT getaggt.
    Ein ShopFehler beim LESEN steigt auf (dann ist noch nichts geschrieben); Schreib-/Rücklesefehler stehen in erg['fehler'] (Exit 2).
    gedaechtnis (nur mit scharf): jedes erledigte Urteil (getaggt, schon getaggt, Meldung weg, Produkt fehlt) schliesst seine Vormerkung; ein Fehler lässt sie offen (nächster Lauf versucht es wieder)."""
    if scharf and ledger is None:
        raise ValueError("scharf ohne Ledger")
    live = {}
    for handle, _klasse, _tag in urteile:
        if handle not in live:
            live[handle] = shop.lies_handle(handle)
    lagen = {}
    for handle, klasse, _tag in urteile:
        if live[handle] is not None and (handle, klasse) not in lagen:
            lagen[(handle, klasse)] = urteil_lage(live[handle], klasse)
    kanal_vorher = {h: (1 if p and p["im_kanal"] else 0) for h, p in live.items()}
    tags_nun = {p["id"]: {t.lower() for t in p["tags"]} for p in live.values() if p}
    erg = {"n": len(urteile), "taggen": 0, "schon": 0, "fehlt": 0, "fehler": [], "bestaetigt": 0, "nicht_pruefbar": 0, "weg": 0}

    def erledigt(handle, klasse):
        if scharf and gedaechtnis is not None:
            gedaechtnis.erledigen(handle, klasse)
    for handle, klasse, tag in urteile:
        p = live[handle]
        lage = lagen.get((handle, klasse))
        if p is None:
            aktion = "fehlt"
        elif tag.lower() in tags_nun[p["id"]]:
            aktion = "schon"
        elif lage == "weg":
            aktion = "weg"
        else:
            aktion = "taggen"
        info = f"{handle} | {klasse} → {tag}"
        if aktion == "fehlt":
            erg["fehlt"] += 1
            ausgabe(f"  ⚠️ FEHLT im Shop  {info}")
            if scharf and ledger.letzte_aktion(handle, tag) != "fehlt":
                ledger.anhaengen(handle, "-", klasse, tag, "fehlt", 0)
            erledigt(handle, klasse)
            continue
        erg[lage] += 1
        zustand = f"{p['status']} | im Kanal: {'ja' if kanal_vorher[handle] else 'nein'} | Urteil: {LAGE_TEXT[lage]}"
        if aktion == "schon":
            erg["schon"] += 1
            ausgabe(f"  schon getaggt     {info} | {zustand}")
            if scharf and ledger.letzte_aktion(handle, tag) not in ("getaggt", "schon"):
                ledger.anhaengen(handle, p["id"], klasse, tag, "schon", kanal_vorher[handle])
            erledigt(handle, klasse)
            continue
        if aktion == "weg":
            ausgabe(f"  NICHT getaggt     {info} | {zustand} — Urteil vermutlich aufgehoben, nichts zu sperren")
            erledigt(handle, klasse)
            continue
        if aktion == "taggen" and scharf:
            grund = ""
            try:
                shop.tag_hinzu(p["id"], tag)
            except (ShopFehler, Verweigerung) as e:
                grund = str(e)
            try:
                nach = shop.lies_id(p["id"])
            except (ShopFehler, Verweigerung) as e:
                nach = None
                grund += f" · Rücklesen: {e}"
            if nach is None or tag.lower() not in {t.lower() for t in nach["tags"]}:
                erg["fehler"].append(handle)
                ausgabe(f"  ⚠️ RÜCKLESEN NEGATIV {handle}: Tag {tag} ist nach tagsAdd nicht am Produkt{(' — ' + grund) if grund else ''} (Exit {EXIT_RUECKLESEN})")
                continue
            if grund:
                ausgabe(f"  ⚠️ {handle}: tagsAdd meldete einen Fehler ({grund}), das Tag steht aber am Produkt — gilt als getaggt")
            tags_nun[p["id"]].add(tag.lower())
            p["tags"], p["im_kanal"] = nach["tags"], nach["im_kanal"]
            ledger.anhaengen(handle, p["id"], klasse, tag, "getaggt", kanal_vorher[handle])
            erledigt(handle, klasse)
            erg["taggen"] += 1
            ausgabe(f"  getaggt           {info} | {zustand}")
            continue
        tags_nun[p["id"]].add(tag.lower())
        erg["taggen"] += 1
        ausgabe(f"  würde taggen      {info} | {zustand}")
    erg["im_kanal"] = sum(1 for p in live.values() if p and p["im_kanal"])
    return erg


def zurueck_lauf(ledger, shop, scharf=False, ausgabe=sag, gedaechtnis=None):
    """Rückweg: entfernt NUR Tags, die das Ledger als «getaggt» führt (und noch nicht als «zurueck»). Nimmt das Tag weg, aber nichts in den Kanal zurück.
    gedaechtnis (nur mit scharf): schliesst die offenen Vormerkungen dieses Handles und Tags, damit das Gedächtnis ein zurückgenommenes Tag nicht beim nächsten Lauf wieder setzt."""
    erg = {"eigene": 0, "entfernt": 0, "schon_weg": 0, "fehlt": 0, "fehler": []}

    def erledigt(handle, tag):
        if scharf and gedaechtnis is not None:
            gedaechtnis.erledigen_tag(handle, tag)
    for (handle, tag), (pid, klasse) in sorted(ledger.eigene().items()):
        erg["eigene"] += 1
        p = shop.lies_id(pid)
        info = f"{handle} | {klasse} → {tag}"
        if p is None:
            erg["fehlt"] += 1
            ausgabe(f"  ⚠️ FEHLT im Shop  {info}")
            if scharf and ledger.letzte_aktion(handle, tag) != "fehlt":
                ledger.anhaengen(handle, pid, klasse, tag, "fehlt", 0)
            erledigt(handle, tag)
            continue
        hat = tag.lower() in {t.lower() for t in p["tags"]}
        kanal = 1 if p["im_kanal"] else 0
        if not hat:
            erg["schon_weg"] += 1
            ausgabe(f"  Tag schon weg     {info}")
            if scharf:
                ledger.anhaengen(handle, pid, klasse, tag, "zurueck", kanal)
            erledigt(handle, tag)
            continue
        if hat and scharf:
            grund = ""
            try:
                shop.tag_weg(pid, tag)
            except (ShopFehler, Verweigerung) as e:
                grund = str(e)
            try:
                nach = shop.lies_id(pid)
            except (ShopFehler, Verweigerung) as e:
                nach = None
                grund += f" · Rücklesen: {e}"
            if nach is None or tag.lower() in {t.lower() for t in nach["tags"]}:
                erg["fehler"].append(handle)
                ausgabe(f"  ⚠️ RÜCKLESEN NEGATIV {handle}: Tag {tag} ist nach tagsRemove noch am Produkt{(' — ' + grund) if grund else ''} (Exit {EXIT_RUECKLESEN})")
                continue
            ledger.anhaengen(handle, pid, klasse, tag, "zurueck", kanal)
            erledigt(handle, tag)
            erg["entfernt"] += 1
            ausgabe(f"  entfernt          {info}")
            continue
        erg["entfernt"] += 1
        ausgabe(f"  würde entfernen   {info}")
    return erg


# ── Aufruf ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def main_urteile(scharf):
    stand = stand_laden(STAND_PFAD)
    ledger = Ledger(LEDGER_PFAD).lesen() if scharf else None
    gedaechtnis = Gedaechtnis(GEDAECHTNIS_PFAD).lesen()   # gelesen wird immer (der Trockenlauf zeigt, was das Gedächtnis dazugäbe); geschrieben nur mit SCHARF
    plan = waehle(stand, jetzt_utc(), gedaechtnis.offen())
    shop = neuer_shop()
    if scharf:
        # VORMERKEN vor dem ersten Shop-Zugriff: kann Shopify jetzt nicht gelesen werden (Exit 3) oder stirbt der Lauf, kennt der nächste Lauf die Urteile trotzdem, auch wenn die Wache
        # den Stand inzwischen überschrieben hat. Das ist die einzige Schreibstelle vor dem Lesen — kein Shop, kein Ledger; verweigert der Lauf VOR hier (Stand, Token), steht nichts im Gedächtnis.
        gedaechtnis.vormerken(plan["stand_urteile"], plan["stand"])
    modus = "SCHARF (setzt Tags)" if scharf else "TROCKENLAUF (SCHARF=1 schreibt)"
    sag(f"GOOGLE-URTEILE · {modus} · Stand {plan['stand']} ({plan['alter_h']:.1f} h alt, Grenze {STAND_ALTER_MAX_H} h) · {stand.get('gescannt', '?')} Produkte gescannt, vollständig")
    for klasse, n, hinweis in plan["unzugeordnet"]:
        sag(f"  ⚠️ UNZUGEORDNET «{klasse}»: {n} Meldung(en) — weder in der Tabelle noch «bekannt harmlos»{(' (' + hinweis + ')') if hinweis else ''}; nichts getaggt, Entscheid nötig")
    for klasse, n in plan["benannte_ziele"]:
        sag(f"  Info: «{klasse}» {n} Meldung(en) mit benannten Zielen statt « in []» — nicht genommen")
    if plan["gedaechtnis_urteile"]:
        sag(f"  Gedächtnis: {len(plan['gedaechtnis_urteile'])} Urteil(e) aus früheren Ständen noch offen, im Stand {plan['stand']} nicht mehr genannt: "
            + ", ".join(f"{h} ({k})" for h, k in plan["gedaechtnis_urteile"]))
    for h, k, grund in plan["verworfen"]:
        sag(f"  Info: Gedächtnis-Eintrag {h} | {k} verworfen — {grund}")
    erg = ablauf(plan["urteile"], shop, ledger, scharf, gedaechtnis=gedaechtnis if scharf else None)
    if erg["im_kanal"]:
        sag(f"  → {erg['im_kanal']} Träger stehen noch im Google-Kanal: sie nimmt google_sperrtags_durchsetzen.py (Aufseher, Takt 4 h) heraus — dieses Werkzeug nie")
    sag(schlusszeile(erg["n"], erg["taggen"], erg["schon"], erg["im_kanal"], len(plan["unzugeordnet"]), plan["stand"], scharf,
                     erg["bestaetigt"], erg["nicht_pruefbar"], erg["weg"], len(plan["gedaechtnis_urteile"])))
    return exitcode(erg)


def main_zurueck(scharf):
    ledger = Ledger(LEDGER_PFAD).lesen()
    gedaechtnis = Gedaechtnis(GEDAECHTNIS_PFAD).lesen()
    shop = neuer_shop()
    sag(f"GOOGLE-URTEILE · RÜCKWEG · {'SCHARF (entfernt Tags)' if scharf else 'TROCKENLAUF (SCHARF=1 schreibt)'} · Ledger {LEDGER_PFAD} ({len(ledger.zeilen)} Zeilen)")
    erg = zurueck_lauf(ledger, shop, scharf, gedaechtnis=gedaechtnis)
    sag(f"GOOGLE-URTEILE-ZURUECK: {erg['eigene']} eigene Tags laut Ledger · {erg['entfernt']} {'entfernt' if scharf else 'würde entfernen'} · {erg['schon_weg']} schon weg · "
        f"{erg['fehlt']} Produkt fehlt · {len(erg['fehler'])} Fehler")
    return exitcode(erg)


# ==== SELBSTTEST (ab hier wird nichts mutiert) ====
def kopf_quelle():
    """Der Programmkopf: alles VOR der Marke (nur er wird in der Mutationsprobe verändert; Marke bewusst auseinandergeschrieben)."""
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()
    marke = "# ==== SELBST" + "TEST (ab hier wird nichts mutiert) ===="
    i = quelle.index(marke)
    return quelle[:i]


def lade_kopf(text, name="mutant"):
    m = types.ModuleType(name)
    m.__file__ = os.path.abspath(__file__)
    exec(compile(text, name, "exec"), m.__dict__)
    return m


def wegwerf_verzeichnis():
    """Wegwerf-Verzeichnis für die Proben, im Arbeitsspeicher (/dev/shm), wenn es das gibt. GEMESSEN 08.12.2026: auf dem Wirts-Dateisystem (ext4 mit «discard») kostet
    jedes Löschen 0,05–0,15 s — 57 Läufe × 4 Verzeichnisse machten aus 2 s Rechenzeit 42 s Wanduhr (und die Wache des Selbsttests steht bei 60 s). Ohne /dev/shm: das übliche Verzeichnis."""
    basis = "/dev/shm" if os.path.isdir("/dev/shm") and os.access("/dev/shm", os.W_OK | os.X_OK) else None
    return tempfile.TemporaryDirectory(dir=basis, prefix="gut-probe-")


class Pruefer:
    def __init__(self):
        self.n = 0
        self.fehler = []

    def gleich(self, name, ist, soll):
        self.n += 1
        if ist != soll:
            self.fehler.append(f"{name}: {ist!r} ≠ {soll!r}")

    def wahr(self, name, bedingung):
        self.gleich(name, bool(bedingung), True)

    def aus(self, name, f, soll):
        """Wertet f() aus und vergleicht mit soll; eine Ausnahme ist ein Befund DIESER Prüfung (die Gruppe läuft weiter)."""
        self.n += 1
        try:
            ist = f()
        except Exception as e:  # noqa: BLE001 — im Test ist jede Ausnahme ein Befund
            self.fehler.append(f"{name}: Ausnahme {type(e).__name__}: {e}")
            return None
        if ist != soll:
            self.fehler.append(f"{name}: {ist!r} ≠ {soll!r}")
        return ist

    def wirft(self, name, f, ausnahme, enthaelt=()):
        """Muss mit `ausnahme` (und einem Grund, der alle `enthaelt` nennt) enden; gibt den Grund zurück."""
        self.n += 1
        try:
            f()
        except ausnahme as e:
            text = str(e)
            if not text.strip():
                self.fehler.append(f"{name}: Ausnahme ohne Grund")
            for w in enthaelt:
                if w not in text:
                    self.fehler.append(f"{name}: der Grund nennt «{w}» nicht: {text[:140]!r}")
            return text
        except Exception as e:  # noqa: BLE001 — im Test ist jede andere Ausnahme ein Befund
            self.fehler.append(f"{name}: falsche Ausnahme {type(e).__name__}: {e}")
            return None
        self.fehler.append(f"{name}: hat NICHT verweigert")
        return None


@contextlib.contextmanager
def patcht(m, **ersatz):
    alt = {k: getattr(m, k) for k in ersatz}
    for k, v in ersatz.items():
        setattr(m, k, v)
    try:
        yield
    finally:
        for k, v in alt.items():
            setattr(m, k, v)


class FalscheZeit:
    """time-Ersatz: sleep merkt sich nur (schläft nie); alles andere wie das echte Modul."""
    _echt = time   # das echte Modul, zur Definitionszeit gegriffen: patcht ein Test das Modul SELBST (time=FalscheZeit()), überdeckt der Name «time» sonst diese Ausweichstelle (Rekursion)

    def __init__(self):
        self.geschlafen = []

    def sleep(self, s):
        self.geschlafen.append(s)

    def __getattr__(self, name):
        return getattr(FalscheZeit._echt, name)


class AttrappeShop:
    """Hat NUR die vier Methoden der echten Hülle Shop; jeder andere Zugriff wirft AttributeError (dieses Werkzeug nimmt NICHTS aus dem Kanal)."""

    def __init__(self, m, produkte, vergisst=False, schreibfehler=None):
        self.m = m
        self.p = {x["handle"]: copy.deepcopy(x) for x in produkte}
        self.vergisst, self.schreibfehler = vergisst, schreibfehler
        self.schreib, self.lese = [], []

    def lies_handle(self, handle):
        self.lese.append(handle)
        p = self.p.get(handle)
        return copy.deepcopy(p) if p else None

    def lies_id(self, pid):
        for p in self.p.values():
            if p["id"] == pid:
                return copy.deepcopy(p)
        return None

    def _produkt(self, pid):
        return next(p for p in self.p.values() if p["id"] == pid)

    def tag_hinzu(self, pid, tag):
        self.schreib.append(("tagsAdd", pid, tag))
        if self.schreibfehler == "vorher":
            raise self.m.ShopFehler("tagsAdd userErrors: [{'message': 'Attrappe'}]")
        if not self.vergisst:
            self._produkt(pid)["tags"].append(tag)
        if self.schreibfehler == "antwort-verloren":
            raise self.m.ShopFehler("Verbindung: Antwort verloren")

    def tag_weg(self, pid, tag):
        self.schreib.append(("tagsRemove", pid, tag))
        if not self.vergisst:
            p = self._produkt(pid)
            p["tags"] = [t for t in p["tags"] if t.lower() != tag.lower()]


JETZT_T = datetime.datetime(2026, 12, 8, 1, 0)
ECHTE_HANDLES = ["bauch-und-busen-shaper-294336", "auto-sticker-mit-30-japanischen-motiven-cf48d9", "massageol-fur-intimpflege-44-6-g-865216",
                 "porenreiniger-mit-vakuum-saugfunktion-5236f9"]
PERSONAL_KLASSEN = ["Personalized advertising: personal hardships", "Personalized advertising: legal restrictions",
                    "Personalized advertising: Sexual interests", "Personalized advertising: Identity and belief"]
BILD_KLASSEN = ["Image processing or experiencing delays", "Promotional overlay on image", "Unable to show image", "Image not processed",
                "Image too small", "Product page unavailable"]
WARTE_KLASSEN = ["Item pending processing", "Image under review", "Title under review"]
DEMAND_KLASSEN = ["Inappropriate image"]


def echter_stand():
    """Der Stand vom 07.12.2026 13:47Z im Speicher nachgebaut (die echte Datei wird nie gelesen)."""
    return {
        "stand": "2026-12-07T13:47Z", "gescannt": 58935, "seiten": 236, "vollstaendig": True, "blocker": 33,
        "klassen": {"Image processing or experiencing delays": 24, "Restricted adult content": 3, "Promotional overlay on image": 2,
                    "Adult-oriented content": 1, "Item pending processing": 1, "Unable to show image": 1, "Image not processed": 1},
        "handles": {"Promotional overlay on image": ["wiederaufladbare-led-gesichtsmaske-309696", "rucksack-manner-56-75l-mit-anti-diebstahl-und-600300"],
                    "Image processing or experiencing delays": [f"bildhandle-{i}" for i in range(24)],
                    "Restricted adult content": ECHTE_HANDLES[:3], "Adult-oriented content": [ECHTE_HANDLES[3]],
                    "Item pending processing": ["ultraschall-beauty-instrument-silberweiss-pink-d7abfd"],
                    "Unable to show image": ["ps4-pro-aufkleber-fur-die-konsole-331520"], "Image not processed": ["armband-mit-kristall-und-perle-925760"]},
        "ziel_leer": {"Restricted adult content": 3, "Adult-oriented content": 1},
        "nur_personalisiert": {k: 3 for k in PERSONAL_KLASSEN}, "handles_personalisiert": {k: ["persona-1", "persona-2", "persona-3"] for k in PERSONAL_KLASSEN},
        "wartet": {"Image under review": 30, "Title under review": 2},
        "handles_wartet": {"Image under review": [f"warte-{i}" for i in range(30)], "Title under review": ["titel-1", "titel-2"]},
        "nur_demand_gen": {"Inappropriate image": 302}, "handles_demand_gen": {"Inappropriate image": [f"dg-{i}" for i in range(302)]},
    }


def nur_klasse(klasse, n=2, mit_ziel=True):
    """Ein Stand, in dem NUR diese Klasse steht — möglichst verlockend (in klassen, handles UND ziel_leer)."""
    s = echter_stand()
    s["klassen"] = {klasse: n}
    s["handles"] = {klasse: [f"probe-{i}" for i in range(n)]}
    s["ziel_leer"] = {klasse: n} if mit_ziel else {}
    return s


def stand_mit(f):
    s = copy.deepcopy(echter_stand())
    f(s)
    return s


LIVE_MELDUNG = {   # Googles Wortlaut, wie product.feedback ihn live lieferte (GEMESSEN 08.12.2026 ~03:00 UTC an den echten Handles)
    "Restricted adult content": "Restricted adult content in [] [CH,LI].",
    "Adult-oriented content": "Adult-oriented content in [] [CH,LI].",
    "Illegal drugs": "Illegal drugs in [] [CH,LI].",
}
SHAPER_MELDUNGEN = ["Inappropriate image in [] [CH,LI].", "Over capacity for Shopping ads (in CSS program) in [Shopping_ads] [CH].",
                    "Personalized advertising: Sexual interests in [] [CH,LI].", LIVE_MELDUNG["Restricted adult content"]]
LIVE_STANDARD = [SHAPER_MELDUNGEN, [], [], [LIVE_MELDUNG["Adult-oriented content"]]]   # Shaper und Porenreiniger im Kanal MIT Meldung, Sticker und Massageöl ausserhalb: product.feedback null


def vier_produkte(tags=("dropship", "neu"), im_kanal=(True, False, False, True), meldungen=None):
    meld = LIVE_STANDARD if meldungen is None else meldungen
    return [{"id": f"gid://shopify/Product/{100 + i}", "handle": h, "status": "ACTIVE", "tags": list(tags), "im_kanal": im_kanal[i], "meldungen": list(meld[i])}
            for i, h in enumerate(ECHTE_HANDLES)]


def gruppe_auswahl(m, c):
    plan = m.waehle(echter_stand(), JETZT_T)
    c.gleich("A1 die vier echten Fälle: Handles", [u[0] for u in plan["urteile"]], ECHTE_HANDLES)
    c.gleich("A1 Klassen", [u[1] for u in plan["urteile"]], ["Restricted adult content"] * 3 + ["Adult-oriented content"])
    c.gleich("A1 Tags", [u[2] for u in plan["urteile"]], ["google-gesperrt-adult"] * 4)
    c.gleich("A1 nichts unzugeordnet, keine benannten Ziele", (plan["unzugeordnet"], plan["benannte_ziele"]), ([], []))
    c.gleich("A1 Stand-Text aus dem Stand", plan["stand"], "2026-12-07T13:47Z")
    c.wahr("A1 Alter in Stunden gerechnet (11.2 h)", abs(plan["alter_h"] - 11.2) < 0.05)
    c.gleich("A1 Tabelle genau diese drei Klassen (wer sie ändert, ändert den Test)", dict(m.URTEIL_TAG),
             {"Restricted adult content": "google-gesperrt-adult", "Adult-oriented content": "google-gesperrt-adult", "Illegal drugs": "google-gesperrt-cbd"})
    s = nur_klasse("Illegal drugs", 2)
    c.gleich("A2 Illegal drugs → google-gesperrt-cbd", [(u[0], u[2]) for u in m.waehle(s, JETZT_T)["urteile"]], [("probe-0", "google-gesperrt-cbd"), ("probe-1", "google-gesperrt-cbd")])
    s = nur_klasse("Restricted adult content", 3)
    s["handles"]["Restricted adult content"] = ["a-1", "a-1", "b-2"]
    c.gleich("A3 dasselbe Handle zweimal (zwei Länder) zählt einmal", [u[0] for u in m.waehle(s, JETZT_T)["urteile"]], ["a-1", "b-2"])
    s = stand_mit(lambda x: (x["klassen"].update({"Illegal drugs": 1}), x["handles"].update({"Illegal drugs": ["drogen-1"]}), x["ziel_leer"].update({"Illegal drugs": 1})))
    c.gleich("A4 gemischter Stand: alle drei Klassen nebeneinander", [(u[0], u[2]) for u in m.waehle(s, JETZT_T)["urteile"]][-1], ("drogen-1", "google-gesperrt-cbd"))


def gruppe_ausschluss(m, c):
    """Jede Ausschluss-Gruppe bekommt ihren Kanarienvogel: die Klasse steht verlockend in klassen+handles+ziel_leer und darf NICHTS ergeben (und nichts melden: bekannt harmlos)."""
    for gruppe, klassen in (("nur personalisiert", PERSONAL_KLASSEN), ("Bildklasse", BILD_KLASSEN), ("Wartezustand", WARTE_KLASSEN), ("Demand Gen", DEMAND_KLASSEN)):
        for k in klassen:
            plan = m.waehle(nur_klasse(k, 3), JETZT_T)
            c.gleich(f"C {gruppe} «{k}»: nichts genommen", plan["urteile"], [])
            c.gleich(f"C {gruppe} «{k}»: bekannt harmlos, also nicht unzugeordnet", plan["unzugeordnet"], [])
    # Beinahe-Treffer: «bekannt harmlos» gilt EXAKT (und «Personalized advertising:» mit Doppelpunkt am Anfang). Alles andere ist UNBEKANNT und muss als UNZUGEORDNET warnen —
    # nie still als harmlos verschwinden (ein Teilstring- oder «image»-Treffer würde eine neue Richtlinienklasse verschlucken).
    for warum, name in (("Zusatz nach Doppelpunkt", "Image under review: adult"), ("Kleinschreibung", "image under review"), ("Leerzeichen am Ende", "Image under review "),
                        ("Mehrzahl", "Unable to show images"), ("Teilstück einer Bildklasse", "Promotional overlay"), ("Teilstück eines Wartezustands", "Item pending"),
                        ("Demand-Gen-Klasse mit Zusatz", "Inappropriate image: weapons"), ("Teilstück «Image processing»", "Image processing"),
                        ("Seitenfehler mit Zusatz", "Product page unavailable in Search"), ("andere Schreibweise «Personalised»", "Personalised advertising: Sexual interests"),
                        ("«Personalized advertising» ohne Doppelpunkt", "Personalized advertising"), ("«Personalized» nicht am Anfang", "Not Personalized advertising: x"),
                        ("neue Bildklasse mit «image» im Namen", "Adult image detected"), ("neue Klasse mit «image» in Grossschreibung", "IMAGE policy violation")):
        plan = m.waehle(nur_klasse(name, 3), JETZT_T)
        c.gleich(f"C Beinahe-Treffer ({warum}) «{name}»: nichts genommen, genau 1 als UNZUGEORDNET gemeldet (nicht still harmlos)", (plan["urteile"], len(plan["unzugeordnet"])), ([], 1))
    s = echter_stand()
    s["klassen"], s["handles"], s["ziel_leer"] = {}, {}, {}
    c.gleich("C die getrennten Töpfe (nur_personalisiert, wartet, nur_demand_gen) werden nie gelesen", m.waehle(s, JETZT_T)["urteile"], [])
    c.gleich("C die Tabelle enthält keine Personalized-Klasse (merchant_issue_fix.RICHTLINIE hat zwei, bewusst nicht übernommen)",
             [k for k in m.URTEIL_TAG if m.PERSONALISIERT.match(k)], [])
    c.gleich("C keine Tabellenklasse ist zugleich «bekannt harmlos»", [k for k in m.URTEIL_TAG if m.harmlos_grund(k)], [])


def gruppe_unzugeordnet(m, c):
    plan = m.waehle(nur_klasse("Guns and Parts", 3), JETZT_T)
    c.gleich("D «Guns and Parts»: nichts genommen, 1 unzugeordnet", (plan["urteile"], [(k, n) for k, n, _h in plan["unzugeordnet"]]), ([], [("Guns and Parts", 3)]))
    for name in ("restricted adult content", "RESTRICTED ADULT CONTENT", "Restricted Adult Content"):
        plan = m.waehle(nur_klasse(name, 2), JETZT_T)
        c.gleich(f"D Schreibweise «{name}»: exakt statt normalisiert → nichts genommen, 1 unzugeordnet", (plan["urteile"], len(plan["unzugeordnet"])), ([], 1))
        c.wahr(f"D Schreibweise «{name}»: der Hinweis nennt die Tabellenklasse", plan["unzugeordnet"] and "Restricted adult content" in plan["unzugeordnet"][0][2])
    # «Namen EXAKT» (Kernregel der Tabelle): jede Abweichung ist eine UNBEKANNTE Klasse. Die Fälle fangen Matcher per Teilstring, Präfix, umgekehrtem Teilstring, strip() und Unicode-Glättung.
    feindlich = (("Leerzeichen am Ende", "Restricted adult content "), ("Leerzeichen am Anfang", " Restricted adult content"), ("Tab am Ende", "Restricted adult content\t"),
                 ("Zeilenumbruch am Ende", "Restricted adult content\n"), ("Punkt am Ende", "Restricted adult content."), ("geschütztes Leerzeichen (NBSP)", "Restricted adult content\u00a0"),
                 ("Nullbreiten-Leerzeichen", "Restricted adult content\u200b"), ("kyrillisches «с» statt «c»", "Restricted adult \u0441ontent"), ("doppeltes Leerzeichen", "Restricted  adult content"),
                 ("Unterklasse nach Doppelpunkt", "Restricted adult content: nudity"), ("andere Tabellenklasse mit Unterklasse", "Adult-oriented content: nudity"),
                 ("Verneinung davor und Wort danach", "Not Illegal drugs policy"), ("Oberklasse (Präfix)", "Illegal drugs and drug paraphernalia"), ("Teilstück «adult content»", "adult content"),
                 ("Teilstück «Illegal»", "Illegal"), ("Teilstück «Restricted»", "Restricted"), ("Unicode-Bindestrich statt «-»", "Adult\u2010oriented content"),
                 ("Grossschreibung nur des ersten Worts", "RESTRICTED adult content"))
    for warum, name in feindlich:
        plan = m.waehle(nur_klasse(name, 2), JETZT_T)
        c.gleich(f"D exakt, {warum}: nichts genommen, genau 1 unzugeordnet", (plan["urteile"], len(plan["unzugeordnet"])), ([], 1))
    plan = m.waehle(nur_klasse("Tobacco products", 2), JETZT_T)
    c.gleich("D «Tobacco products» (nicht in der Tabelle): unzugeordnet", ([u[0] for u in plan["urteile"]], plan["unzugeordnet"][0][:2]), ([], ("Tobacco products", 2)))
    s = nur_klasse("Restricted adult content", 3)
    s["ziel_leer"] = {"Restricted adult content": 2}
    plan = m.waehle(s, JETZT_T)
    c.gleich("D gemischt (2 von 3 «in []»): nichts genommen, als unzugeordnet gemeldet", (plan["urteile"], len(plan["unzugeordnet"]), plan["benannte_ziele"]), ([], 1, []))
    c.wahr("D gemischt: der Hinweis sagt «gemischt»", plan["unzugeordnet"] and "gemischt" in plan["unzugeordnet"][0][2])
    plan = m.waehle(nur_klasse("Restricted adult content", 5, mit_ziel=False), JETZT_T)
    c.gleich("D Tabellenklasse OHNE ziel_leer (benannte Ziele): nichts genommen, nur als Info", (plan["urteile"], plan["unzugeordnet"], plan["benannte_ziele"]),
             ([], [], [("Restricted adult content", 5)]))
    c.wahr("D die Urteile ohne Ziel kommen nur aus Klassen, die in der Tabelle stehen", all(u[1] in m.URTEIL_TAG for u in m.waehle(echter_stand(), JETZT_T)["urteile"]))


def gruppe_tore(m, c):
    V = m.Verweigerung
    jetzt = JETZT_T
    # Stand-Datei: fehlt / kaputt
    with wegwerf_verzeichnis() as td:
        c.wirft("E1 Datei fehlt", lambda: m.stand_laden(os.path.join(td, "gibt-es-nicht.json")), V, ("fehlt",))
        for name, inhalt in (("leer", ""), ("kein JSON", "{kaputt"), ("Liste statt Objekt", "[1, 2]"), ("abgeschnitten", '{"stand": "2026-12-07T13:47Z", "klassen": {')):
            pfad = os.path.join(td, "x.json")
            with open(pfad, "w", encoding="utf-8") as f:
                f.write(inhalt)
            c.wirft(f"E2 Datei kaputt ({name})", lambda: m.stand_laden(pfad), V, ("Stand-Datei",))
        pfad = os.path.join(td, "ok.json")
        with open(pfad, "w", encoding="utf-8") as f:
            json.dump(echter_stand(), f)
        c.gleich("E2 eine heile Datei wird gelesen", m.stand_laden(pfad)["stand"], "2026-12-07T13:47Z")
    # vollstaendig
    for name, wert in (("false", False), ("fehlt", "FEHLT"), ("null", None), ("Zahl 1", 1), ("Text «true»", "true"), ("Text «ja»", "ja")):
        s = echter_stand()
        if wert == "FEHLT":
            del s["vollstaendig"]
        else:
            s["vollstaendig"] = wert
        c.wirft(f"E3 vollstaendig = {name}", lambda: m.waehle(s, jetzt), V, ("unvollständig",))
    # Pflichtfelder
    for feld in ("klassen", "handles", "ziel_leer"):
        s = echter_stand()
        s[feld] = [] if feld != "klassen" else "x"
        c.wirft(f"E3b Feld {feld} kein Objekt", lambda: m.waehle(s, jetzt), V, (feld,))
        s = echter_stand()
        del s[feld]
        c.wirft(f"E3b Feld {feld} fehlt", lambda: m.waehle(s, jetzt), V, (feld,))
    # stand: fehlt / Format / Datum
    for name, wert in (("fehlt", "FEHLT"), ("null", None), ("Zahl", 1234567), ("leer", ""), ("mit Sekunden", "2026-12-07T13:47:00Z"), ("ohne Z", "2026-12-07T13:47"),
                       ("Leerzeichen statt T", "2026-12-07 13:47Z"), ("einstellige Monatszahl", "2026-12-7T13:47Z"), ("Zeitzone statt Z", "2026-12-07T13:47+01:00"),
                       ("Zeilenumbruch am Ende", "2026-12-07T13:47Z\n"), ("unmögliches Datum", "2026-13-45T25:61Z"), ("Text", "gestern")):
        s = echter_stand()
        if wert == "FEHLT":
            del s["stand"]
        else:
            s["stand"] = wert
        c.wirft(f"E4 stand {name}", lambda: m.waehle(s, jetzt), V, ("stand",))
    # Alter: genau an der Grenze
    def mit_stand(t):
        s = echter_stand()
        s["stand"] = t.strftime("%Y-%m-%dT%H:%MZ")
        return s
    c.aus("E5 35 h 59 min alt: erlaubt", lambda: len(m.waehle(mit_stand(jetzt - datetime.timedelta(hours=35, minutes=59)), jetzt)["urteile"]), 4)
    c.aus("E5 genau 36 h alt: erlaubt («älter als 36 h» heisst darüber)", lambda: len(m.waehle(mit_stand(jetzt - datetime.timedelta(hours=36)), jetzt)["urteile"]), 4)
    c.wirft("E5 36 h 01 min alt: verweigert", lambda: m.waehle(mit_stand(jetzt - datetime.timedelta(hours=36, minutes=1)), jetzt), V, ("älter als 36 h",))
    c.wirft("E5 vier Tage alt: verweigert", lambda: m.waehle(mit_stand(jetzt - datetime.timedelta(days=4)), jetzt), V, ("h alt",))
    c.aus("E6 5 min in der Zukunft (Uhrenabweichung): erlaubt", lambda: len(m.waehle(mit_stand(jetzt + datetime.timedelta(minutes=5)), jetzt)["urteile"]), 4)
    c.wirft("E6 zwei Stunden in der Zukunft: verweigert", lambda: m.waehle(mit_stand(jetzt + datetime.timedelta(hours=2)), jetzt), V, ("Zukunft",))
    # abgeschnittene Liste
    s = nur_klasse("Restricted adult content", 5)
    s["handles"]["Restricted adult content"] = s["handles"]["Restricted adult content"][:4]
    c.wirft("E7 handles kürzer als klassen (4 von 5)", lambda: m.waehle(s, jetzt), V, ("abgeschnitten",))
    s = nur_klasse("Restricted adult content", 400)
    s["handles"]["Restricted adult content"] = [f"h-{i}" for i in range(300)]
    c.wirft("E7 HANDLES_MAX 300 erreicht (300 von 400)", lambda: m.waehle(s, jetzt), V, ("abgeschnitten",))
    # Die Gegenrichtung: MEHR Handles als Meldungen kann die Wache nicht liefern (ein Handle je Meldung) — ein Stand von Hand mit Überzahl taggt sonst nie gezählte Produkte
    for n_h, name in ((4, "ein Handle zu viel"), (5, "zwei Handles zu viel"), (30, "Vielfaches")):
        s = nur_klasse("Restricted adult content", 3)
        s["handles"]["Restricted adult content"] = [f"a-{i}" for i in range(n_h)]
        c.wirft(f"E7b {name} ({n_h} Handles für 3 Meldungen): verweigert, nichts getaggt", lambda: m.waehle(s, jetzt), V, ("widersprüchlich", "Handles", "mehr Handles als Meldungen"))
    s = nur_klasse("Restricted adult content", 3)
    s["handles"]["Restricted adult content"] = ["a-1", "a-1", "b-2", "b-3"]
    c.wirft("E7b vier Einträge mit Dublette für 3 Meldungen: auch verweigert (die Zahl der Einträge zählt, nicht die der verschiedenen Handles)", lambda: m.waehle(s, jetzt), V, ("widersprüchlich",))
    s = nur_klasse("Restricted adult content", 3)
    s["handles"]["Restricted adult content"] = ["a-1", "a-1", "b-2"]
    c.aus("E7b genau 3 Einträge (mit Dublette) für 3 Meldungen: erlaubt, 2 verschiedene Urteile", lambda: [u[0] for u in m.waehle(s, jetzt)["urteile"]], ["a-1", "b-2"])
    s = nur_klasse("Illegal drugs", 2)
    s["handles"]["Illegal drugs"] = ["d-1", "d-2", "d-3"]
    c.wirft("E7b Überzahl gilt für jede Tabellenklasse (hier «Illegal drugs»)", lambda: m.waehle(s, jetzt), V, ("widersprüchlich",))
    s = nur_klasse("Restricted adult content", 3)
    del s["handles"]["Restricted adult content"]
    c.wirft("E7 handles ohne die Klasse", lambda: m.waehle(s, jetzt), V, ("handles",))
    # ziel_leer grösser als klassen ist unmöglich (die Wache zählt « in []» je Meldung): kein «gemischt», sondern ein widersprüchlicher Stand
    for z, name in ((4, "um eins"), (7, "deutlich")):
        s = nur_klasse("Restricted adult content", 3)
        s["ziel_leer"]["Restricted adult content"] = z
        c.wirft(f"E7c ziel_leer {z} grösser als klassen 3 ({name}): verweigert, nichts getaggt", lambda: m.waehle(s, jetzt), V, ("ziel_leer", "grösser", "widersprüchlich"))
    s = nur_klasse("Restricted adult content", 3)
    s["ziel_leer"]["Restricted adult content"] = 2
    plan = m.waehle(s, jetzt)
    c.gleich("E7c Gegenprobe: 2 von 3 («gemischt») ist erlaubt und taggt nichts", (plan["urteile"], len(plan["unzugeordnet"])), ([], 1))
    # Handle-Format gilt für JEDES Handle der Liste, nicht nur für eines an einer Stelle
    for pos, liste in (("am Anfang", ["Ärmel", "gut-1", "gut-2"]), ("in der Mitte", ["gut-1", "Ärmel", "gut-2"]), ("am Ende", ["gut-1", "gut-2", "Ärmel"])):
        s = nur_klasse("Restricted adult content", 3)
        s["handles"]["Restricted adult content"] = liste
        c.wirft(f"E8b ungültiges Handle {pos} der Liste → verweigert", lambda: m.waehle(s, jetzt), V, ("Handle ungültig",))
    s = nur_klasse("Restricted adult content", 3)
    s["handles"]["Restricted adult content"] = "a,b,c"
    c.wirft("E7 handles-Eintrag keine Liste", lambda: m.waehle(s, jetzt), V, ("Liste",))
    # Deckel je Lauf: genau an der Grenze
    def viele(n):
        s2 = nur_klasse("Restricted adult content", n)
        s2["handles"]["Restricted adult content"] = [f"probe-{i}" for i in range(n)]
        return s2
    c.aus("E11 genau 30 Urteile: erlaubt", lambda: len(m.waehle(viele(30), jetzt)["urteile"]), 30)
    c.wirft("E11 31 Urteile: verweigert (Massenereignis, GUT_MAX nennen)", lambda: m.waehle(viele(31), jetzt), V, ("Deckel 30", "GUT_MAX"))
    # Handle-Format
    for name, h in (("leer", ""), ("Leerzeichen", "a b"), ("Grossbuchstaben", "Bauch-Shaper"), ("URL-Zeichen", "a/b"), ("GID", "gid://shopify/Product/1"), ("Tab", "a\tb"),
                    ("Zeilenumbruch", "a\nb"), ("Anführungszeichen", 'a"b'), ("null", None), ("Zahl", 12345), ("Liste", ["a"]), ("zu lang", "x" * 256), ("nur Leerzeichen", "  ")):
        s = nur_klasse("Restricted adult content", 2)
        s["handles"]["Restricted adult content"] = ["gut-1", h]
        c.wirft(f"E8 Handle ungültig: {name}", lambda: m.waehle(s, jetzt), V, ("Handle ungültig",))
    for h in ("bauch-und-busen-shaper-294336", "hardcase-iphone®-hulle-mit-magsafe®-selbst-gestalten", "a", "x" * 255):
        c.wahr(f"E8 Handle gültig: {h[:30]}", m.handle_gueltig(h))
    # Stand widersprüchlich
    s = echter_stand()
    del s["klassen"]["Restricted adult content"]
    c.wirft("E9 Tabellenklasse in ziel_leer/handles, aber nicht in klassen", lambda: m.waehle(s, jetzt), V, ("widersprüchlich",))
    # «widersprüchlich» gilt auch, wenn die Klasse nur in handles ODER nur in ziel_leer steht (nicht nur, wenn sie in beiden steht), und für jede der drei Tabellenklassen
    for klasse in ("Restricted adult content", "Adult-oriented content", "Illegal drugs"):
        s = echter_stand()
        s["klassen"].pop(klasse, None), s["ziel_leer"].pop(klasse, None), s["handles"].pop(klasse, None)
        s["handles"][klasse] = ["x-1"]
        c.wirft(f"E9b «{klasse}» nur in handles (nicht in klassen, nicht in ziel_leer)", lambda: m.waehle(s, jetzt), V, ("widersprüchlich",))
        s = echter_stand()
        s["klassen"].pop(klasse, None), s["ziel_leer"].pop(klasse, None), s["handles"].pop(klasse, None)
        s["ziel_leer"][klasse] = 1
        c.wirft(f"E9b «{klasse}» nur in ziel_leer (nicht in klassen, nicht in handles)", lambda: m.waehle(s, jetzt), V, ("widersprüchlich",))
    s = echter_stand()
    s["klassen"]["Restricted adult content"] = "drei"
    c.wirft("E9 klassen-Wert keine Zahl", lambda: m.waehle(s, jetzt), V, ("keine Zahl",))
    s = echter_stand()
    s["ziel_leer"]["Restricted adult content"] = "3"
    c.wirft("E9 ziel_leer-Wert keine Zahl", lambda: m.waehle(s, jetzt), V, ("keine Zahl",))
    # Zahlenwerte: True/False sind in Python «int» und dürfen nie als Anzahl durchgehen; negative und gebrochene Zahlen ebenso; 0 ist dagegen eine gültige Anzahl (Untergrenze)
    for name, wert in (("True", True), ("False", False), ("negativ", -1), ("gebrochen", 1.0), ("None", None), ("Liste", [1])):
        s = nur_klasse("Restricted adult content", 1)    # in der Stand-Lage wäre ein True als «1» durchgegangen und hätte probe-0 getaggt
        s["klassen"]["Restricted adult content"] = wert
        c.wirft(f"E9c klassen-Wert {name} (Tabellenklasse) → keine Zahl", lambda: m.waehle(s, jetzt), V, ("klassen[", "keine Zahl"))
        s = nur_klasse("Guns and Parts", 1)
        s["klassen"]["Guns and Parts"] = wert
        c.wirft(f"E9c klassen-Wert {name} (unbekannte Klasse, nur die Zahlenprüfung der Schleife) → keine Zahl", lambda: m.waehle(s, jetzt), V, ("klassen[", "keine Zahl"))
    for name, wert in (("True", True), ("False", False), ("negativ", -1), ("gebrochen", 1.0), ("None", None), ("Liste", [1])):
        s = nur_klasse("Restricted adult content", 1)
        s["ziel_leer"]["Restricted adult content"] = wert
        c.wirft(f"E9c ziel_leer-Wert {name} → keine Zahl", lambda: m.waehle(s, jetzt), V, ("ziel_leer[", "keine Zahl"))
    s = nur_klasse("Restricted adult content", 0)
    c.aus("E9c klassen-Wert 0 (und ziel_leer 0, handles leer) ist eine gültige Anzahl: keine Urteile, keine Verweigerung", lambda: m.waehle(s, jetzt)["urteile"], [])
    s = nur_klasse("Restricted adult content", 3, mit_ziel=False)
    s["ziel_leer"] = {"Restricted adult content": 0}
    plan = m.waehle(s, jetzt)
    c.gleich("E9c ziel_leer-Wert 0 (ausdrücklich eingetragen) ist gültig: benannte Ziele, nichts genommen", (plan["urteile"], plan["benannte_ziele"]), ([], [("Restricted adult content", 3)]))
    # Verweigerung: Exit 3 und Grund auf der Konsole
    puffer = io.StringIO()
    with contextlib.redirect_stdout(puffer):
        rc = m.verweigert("Probegrund")
    c.gleich("E10 verweigert(): Exit 3", rc, 3)
    c.gleich("E10 verweigert(): der Grund steht auf der Konsole", puffer.getvalue().strip(), "⛔ GOOGLE-URTEILE VERWEIGERT: Probegrund — schreibe NICHTS (Exit 3)")


def gruppe_ablauf(m, c):
    urteile = m.waehle(echter_stand(), JETZT_T)["urteile"]
    keine = lambda _t: None  # noqa: E731
    # F1: die Vorgabe ist der Trockenlauf
    shop = AttrappeShop(m, vier_produkte())
    try:
        erg, absturz = m.ablauf(urteile, shop, ausgabe=keine), ""
    except Exception as e:  # noqa: BLE001
        erg, absturz = {}, f"{type(e).__name__}: {e}"
    c.gleich("F1 die Vorgabe läuft ohne scharf und ohne Ledger fehlerfrei durch", absturz, "")
    c.gleich("F1 Vorgabe (kein scharf): keine Schreibabfrage", shop.schreib, [])
    c.gleich("F1 Trockenlauf: 4 Urteile, 4 würden getaggt, 2 im Kanal", tuple(erg.get(k) for k in ("n", "taggen", "schon", "fehlt", "im_kanal", "fehler")), (4, 4, 0, 0, 2, []))
    c.gleich("F1 live gelesen: alle vier Handles", shop.lese, ECHTE_HANDLES)
    led = m.Ledger(None)
    shop = AttrappeShop(m, vier_produkte())
    m.ablauf(urteile, shop, led, scharf=False, ausgabe=keine)
    c.gleich("F1b Trockenlauf mit Ledger: keine Schreibabfrage, kein Ledger-Eintrag", (shop.schreib, led.zeilen), ([], []))
    zeilen = []
    m.ablauf(urteile, AttrappeShop(m, vier_produkte()), ausgabe=zeilen.append)
    c.gleich("F1c Trockenlauf-Ausgabe: jede Zeile nennt Handle, Klasse, Tag, Aktion, Kanalstatus und Urteilslage", [("würde taggen" in z, "google-gesperrt-adult" in z, "im Kanal:" in z, "Urteil:" in z) for z in zeilen],
             [(True, True, True, True)] * 4)
    c.gleich("F1c Kanalstatus je Handle (ja, nein, nein, ja)", [re.search(r"im Kanal: (ja|nein)", z).group(1) for z in zeilen], ["ja", "nein", "nein", "ja"])
    c.gleich("F1c Urteilslage je Handle (live bestätigt, nicht prüfbar, nicht prüfbar, live bestätigt)", [re.search(r"Urteil: (live bestätigt|nicht prüfbar)", z).group(1) for z in zeilen],
             ["live bestätigt", "nicht prüfbar", "nicht prüfbar", "live bestätigt"])
    # F2: scharf
    led = m.Ledger(None)
    shop = AttrappeShop(m, vier_produkte())
    erg = m.ablauf(urteile, shop, led, scharf=True, ausgabe=keine)
    c.gleich("F2 scharf: genau vier tagsAdd mit GENAU dem einen Tag, sonst nichts", shop.schreib, [("tagsAdd", f"gid://shopify/Product/{100 + i}", "google-gesperrt-adult") for i in range(4)])
    c.gleich("F2 scharf: 4 getaggt, keine Fehler, 2 noch im Kanal (wir nehmen nichts heraus)", (erg["taggen"], erg["schon"], erg["fehlt"], erg["fehler"], erg["im_kanal"]), (4, 0, 0, [], 2))
    c.gleich("F2 Ledger: vier «getaggt»-Zeilen mit Handle, Produkt-ID, Klasse, Tag, Kanal vorher", [(z["handle"], z["pid"], z["klasse"], z["tag"], z["aktion"], z["kanal"]) for z in led.zeilen],
             [(ECHTE_HANDLES[i], f"gid://shopify/Product/{100 + i}", urteile[i][1], "google-gesperrt-adult", "getaggt", (1, 0, 0, 1)[i]) for i in range(4)])
    c.gleich("F2 am Produkt steht danach das Tag, sonst nichts verändert", sorted(shop.p[ECHTE_HANDLES[0]]["tags"]), ["dropship", "google-gesperrt-adult", "neu"])
    c.gleich("F2 Status und Kanal bleiben (nichts entpubliziert)", (shop.p[ECHTE_HANDLES[0]]["status"], shop.p[ECHTE_HANDLES[0]]["im_kanal"]), ("ACTIVE", True))
    # F3: Idempotenz
    erg = m.ablauf(urteile, shop, led, scharf=True, ausgabe=keine)
    c.gleich("F3 zweiter Lauf: kein einziges Tag wird erneut geschrieben", len(shop.schreib), 4)
    c.gleich("F3 zweiter Lauf: 4 schon getaggt, 0 neu, keine neuen Ledger-Zeilen", (erg["taggen"], erg["schon"], len(led.zeilen)), (0, 4, 4))
    led2 = m.Ledger(None)
    shop2 = AttrappeShop(m, vier_produkte(tags=("dropship", "Google-Gesperrt-Adult")))
    erg = m.ablauf(urteile, shop2, led2, scharf=True, ausgabe=keine)
    c.gleich("F3b Tag schon da (andere Gross-/Kleinschreibung): nicht erneut geschrieben", (shop2.schreib, erg["schon"], erg["taggen"]), ([], 4, 0))
    c.gleich("F3b schon-Zeilen einmalig im Ledger (Tag war nicht von uns)", [z["aktion"] for z in led2.zeilen], ["schon"] * 4)
    m.ablauf(urteile, shop2, led2, scharf=True, ausgabe=keine)
    c.gleich("F3b zweiter Lauf: keine weitere schon-Zeile (das Ledger wächst nicht von selbst)", len(led2.zeilen), 4)
    erg = m.ablauf(urteile, AttrappeShop(m, vier_produkte(tags=("dropship", "Google-Gesperrt-Adult"))), ausgabe=keine)
    c.gleich("F3c Trockenlauf: schon getaggt zählt als schon, nicht als würde taggen", (erg["schon"], erg["taggen"]), (4, 0))
    # F4: Produkt fehlt
    led3 = m.Ledger(None)
    shop3 = AttrappeShop(m, vier_produkte()[:3])
    zeilen = []
    erg = m.ablauf(urteile, shop3, led3, scharf=True, ausgabe=zeilen.append)
    c.gleich("F4 ein Produkt fehlt: Aktion fehlt, kein Schreiben dafür", (erg["fehlt"], erg["taggen"], len(shop3.schreib)), (1, 3, 3))
    c.wahr("F4 die Ausgabe nennt das fehlende Handle", any("FEHLT" in z and ECHTE_HANDLES[3] in z for z in zeilen))
    c.gleich("F4 Ledger: genau eine «fehlt»-Zeile für das fehlende Handle", [(z["handle"], z["aktion"], z["pid"]) for z in led3.zeilen if z["aktion"] == "fehlt"], [(ECHTE_HANDLES[3], "fehlt", "-")])
    m.ablauf(urteile, shop3, led3, scharf=True, ausgabe=keine)
    c.gleich("F4 zweiter Lauf: keine weitere fehlt-Zeile", len([z for z in led3.zeilen if z["aktion"] == "fehlt"]), 1)
    # F5: Rücklesen negativ
    led4 = m.Ledger(None)
    shop4 = AttrappeShop(m, vier_produkte(), vergisst=True)
    zeilen = []
    erg = m.ablauf(urteile, shop4, led4, scharf=True, ausgabe=zeilen.append)
    c.gleich("F5 Rücklesen negativ: alle vier Handles als Fehler, nichts als getaggt gezählt, kein Ledger-Eintrag", (erg["fehler"], erg["taggen"], led4.zeilen), (ECHTE_HANDLES, 0, []))
    c.gleich("F5 Exit 2 bei Rücklese-Fehler", m.exitcode(erg), 2)
    c.wahr("F5 die Ausgabe nennt das Handle", all(any(h in z and "RÜCKLESEN" in z for z in zeilen) for h in ECHTE_HANDLES))
    c.gleich("F5 Exit 0 ohne Fehler", m.exitcode({"fehler": []}), 0)
    # F6: Schreibfehler
    led5 = m.Ledger(None)
    shop5 = AttrappeShop(m, vier_produkte(), schreibfehler="vorher")
    erg = m.ablauf(urteile, shop5, led5, scharf=True, ausgabe=keine)
    c.gleich("F6 userErrors: kein Tag, Fehler, kein Ledger-Eintrag, Exit 2", (len(erg["fehler"]), led5.zeilen, m.exitcode(erg)), (4, [], 2))
    led6 = m.Ledger(None)
    shop6 = AttrappeShop(m, vier_produkte(), schreibfehler="antwort-verloren")
    erg = m.ablauf(urteile, shop6, led6, scharf=True, ausgabe=keine)
    c.gleich("F6 Antwort verloren, Tag aber gesetzt (Rücklesen belegt es): gilt als getaggt", (erg["taggen"], erg["fehler"], len(led6.zeilen)), (4, [], 4))
    # F6b: auch das Rücklesen selbst kann scheitern
    class RueckleseKaputt(AttrappeShop):
        def lies_id(self, pid):
            raise self.m.ShopFehler("Probe: Rücklesen nicht möglich")
    led9 = m.Ledger(None)
    shop9 = RueckleseKaputt(m, vier_produkte()[:1])
    zeilen = []
    erg = m.ablauf(urteile[:1], shop9, led9, scharf=True, ausgabe=zeilen.append)
    c.gleich("F6b Rücklesen wirft: Fehler (Exit 2) statt «getaggt», kein Ledger-Eintrag", (erg["fehler"], erg["taggen"], led9.zeilen), ([ECHTE_HANDLES[0]], 0, []))
    c.wahr("F6b die Ausgabe nennt den Grund des Rücklesens", any("Rücklesen nicht möglich" in z for z in zeilen))
    # F7: nur Tabellen-Tags, keine anderen Aufrufe
    c.gleich("F7 die Attrappe hat nur die vier Methoden der echten Hülle", sorted(n for n in dir(AttrappeShop) if not n.startswith("_") and n not in ("m",)), ["lies_handle", "lies_id", "tag_hinzu", "tag_weg"])
    c.gleich("F7 die echte Hülle hat genau diese vier öffentlichen Methoden (nichts, was einen Kanal berührt)", sorted(n for n in dir(m.Shop) if not n.startswith("_")), ["lies_handle", "lies_id", "tag_hinzu", "tag_weg"])
    c.gleich("F7 die Mutationstexte: nur tagsAdd und tagsRemove", sorted(n for n in dir(m) if n.startswith("M_")), ["M_TAG_HINZU", "M_TAG_WEG"])
    c.wahr("F7 kein Shopify-Text enthält publishable/Unpublish/productUpdate/status-Änderung",
           all(not re.search(r"publishable|ublish\(|productUpdate|productChangeStatus|productDelete", getattr(m, n)) for n in dir(m) if n[:2] in ("M_", "Q_")))
    # F8: zwei Klassen, dasselbe Handle, dasselbe Tag
    led7 = m.Ledger(None)
    shop7 = AttrappeShop(m, vier_produkte()[:1])
    doppelt = [(ECHTE_HANDLES[0], "Restricted adult content", "google-gesperrt-adult"), (ECHTE_HANDLES[0], "Adult-oriented content", "google-gesperrt-adult")]
    erg = m.ablauf(doppelt, shop7, led7, scharf=True, ausgabe=keine)
    c.gleich("F8 zwei Urteile, ein Tag: nur EIN tagsAdd, das zweite zählt als schon", (len(shop7.schreib), erg["taggen"], erg["schon"], erg["n"]), (1, 1, 1, 2))
    c.gleich("F8 im Trockenlauf ebenso (würde einmal taggen)", (lambda e: (e["taggen"], e["schon"]))(m.ablauf(doppelt, AttrappeShop(m, vier_produkte()[:1]), ausgabe=keine)), (1, 1))
    # F11: die Vorgabe «scharf=False» wirkt in JEDEM Zweig — auch wo schon ein Ledger übergeben ist: kein Ledger-Eintrag für «schon» und «fehlt», keine Schreibabfrage
    c.gleich("F11 Vorgabe scharf=False bei ablauf() und zurueck_lauf() (nicht True)", (inspect.signature(m.ablauf).parameters["scharf"].default, inspect.signature(m.zurueck_lauf).parameters["scharf"].default), (False, False))
    for name, mit_kw in (("ohne scharf-Argument (Vorgabe)", False), ("scharf=False ausdrücklich", True)):
        led11 = m.Ledger(None)
        prod = vier_produkte()[:2]
        prod[0]["tags"].append("google-gesperrt-adult")      # Urteil 0: Tag schon da → «schon»; Urteil 1: taggbar; Urteile 2, 3: Produkt fehlt → «fehlt»
        shop11 = AttrappeShop(m, prod)
        zeilen11 = []
        erg11 = m.ablauf(urteile, shop11, led11, scharf=False, ausgabe=zeilen11.append) if mit_kw else m.ablauf(urteile, shop11, led11, ausgabe=zeilen11.append)
        c.gleich(f"F11 Trockenlauf {name}: schon/fehlt/taggen gezählt, aber weder Schreibabfrage noch Ledger-Zeile", (erg11["schon"], erg11["fehlt"], erg11["taggen"], shop11.schreib, led11.zeilen), (1, 2, 1, [], []))
        c.wahr(f"F11 Trockenlauf {name}: die Ausgabe nennt «schon getaggt», «FEHLT» und «würde taggen»", any("schon getaggt" in z for z in zeilen11) and any("FEHLT" in z for z in zeilen11) and any("würde taggen" in z for z in zeilen11))
    # F9: scharf ohne Ledger ist ein Programmierfehler
    c.wirft("F9 scharf ohne Ledger", lambda: m.ablauf(urteile, AttrappeShop(m, vier_produkte()), None, scharf=True, ausgabe=keine), ValueError, ("Ledger",))
    # F10: verschiedene Tags am selben Produkt
    led8 = m.Ledger(None)
    shop8 = AttrappeShop(m, vier_produkte(meldungen=[[LIVE_MELDUNG["Restricted adult content"], LIVE_MELDUNG["Illegal drugs"]], [], [], []])[:1])
    zwei = [(ECHTE_HANDLES[0], "Restricted adult content", "google-gesperrt-adult"), (ECHTE_HANDLES[0], "Illegal drugs", "google-gesperrt-cbd")]
    m.ablauf(zwei, shop8, led8, scharf=True, ausgabe=keine)
    c.gleich("F10 zwei verschiedene Tags am selben Produkt: zwei tagsAdd, je ein Tag", [s[2] for s in shop8.schreib], ["google-gesperrt-adult", "google-gesperrt-cbd"])


def gruppe_zurueck(m, c):
    keine = lambda _t: None  # noqa: E731
    urteile = m.waehle(echter_stand(), JETZT_T)["urteile"]
    led = m.Ledger(None)
    shop = AttrappeShop(m, vier_produkte())
    m.ablauf(urteile[:3], shop, led, scharf=True, ausgabe=keine)         # drei getaggt (Ledger: getaggt)
    shop.p[ECHTE_HANDLES[3]]["tags"].append("google-gesperrt-adult")    # das vierte trug das Tag schon vorher (nicht von uns)
    m.ablauf(urteile[3:], shop, led, scharf=True, ausgabe=keine)         # Ledger: schon
    c.gleich("G1 Ausgangslage: Ledger führt 3 getaggt + 1 schon", sorted(z["aktion"] for z in led.zeilen), ["getaggt", "getaggt", "getaggt", "schon"])
    c.gleich("G1 eigene Tags laut Ledger: nur die drei getaggten", sorted(h for h, _t in led.eigene()), sorted(ECHTE_HANDLES[:3]))
    schreib0 = len(shop.schreib)
    erg = m.zurueck_lauf(led, shop, scharf=False, ausgabe=keine)
    c.gleich("G2 Rückweg ohne scharf: Trockenlauf, keine Schreibabfrage, 3 würden entfernt", (len(shop.schreib) - schreib0, erg["eigene"], erg["entfernt"], len(led.zeilen)), (0, 3, 3, 4))
    erg = m.zurueck_lauf(led, shop, scharf=True, ausgabe=keine)
    entfernt = [s for s in shop.schreib[schreib0:]]
    c.gleich("G3 Rückweg scharf: genau drei tagsRemove, nur für die Tags aus dem Ledger", sorted(s[1] for s in entfernt), sorted(f"gid://shopify/Product/{100 + i}" for i in range(3)))
    c.wahr("G3 nur tagsRemove, nur das eine Tag", all(s[0] == "tagsRemove" and s[2] == "google-gesperrt-adult" for s in entfernt))
    c.gleich("G3 das vorher schon vorhandene Tag (Ledger «schon») bleibt am Produkt", "google-gesperrt-adult" in shop.p[ECHTE_HANDLES[3]]["tags"], True)
    c.gleich("G3 die drei eigenen Tags sind weg", ["google-gesperrt-adult" in shop.p[h]["tags"] for h in ECHTE_HANDLES[:3]], [False, False, False])
    c.gleich("G3 Ledger: drei «zurueck»-Zeilen dazu", [z["aktion"] for z in led.zeilen[4:]], ["zurueck"] * 3)
    c.gleich("G3 Ergebnis", (erg["eigene"], erg["entfernt"], erg["fehler"]), (3, 3, []))
    erg = m.zurueck_lauf(led, shop, scharf=True, ausgabe=keine)
    c.gleich("G4 zweiter Rückweg: nichts mehr zu tun, keine weitere Abfrage", (erg["eigene"], len(shop.schreib) - schreib0 - 3), (0, 0))
    # Tag schon weg / Produkt fehlt
    led2 = m.Ledger(None)
    shop2 = AttrappeShop(m, vier_produkte()[:2])
    m.ablauf(urteile[:2], shop2, led2, scharf=True, ausgabe=keine)
    shop2.p[ECHTE_HANDLES[0]]["tags"].remove("google-gesperrt-adult")   # von Hand entfernt
    zeilen = []
    erg = m.zurueck_lauf(led2, shop2, scharf=True, ausgabe=zeilen.append)
    c.gleich("G5 Tag von Hand schon entfernt: kein tagsRemove dafür, «schon weg»", (erg["schon_weg"], erg["entfernt"], [s[0] for s in shop2.schreib].count("tagsRemove")), (1, 1, 1))
    erg = m.zurueck_lauf(m.Ledger(None), shop2, scharf=True, ausgabe=keine)
    c.gleich("G5 leeres Ledger: nichts zu tun", erg["eigene"], 0)
    led2b = m.Ledger(None)
    led2b.anhaengen(ECHTE_HANDLES[1], "gid://shopify/Product/101", "Restricted adult content", "google-gesperrt-adult", "getaggt", 0)
    del shop2.p[ECHTE_HANDLES[1]]
    zeilen = []
    erg = m.zurueck_lauf(led2b, shop2, scharf=True, ausgabe=zeilen.append)
    c.gleich("G5 Produkt fehlt: gemeldet, kein tagsRemove, Ledger bekommt «fehlt»", (erg["fehlt"], erg["entfernt"], [z["aktion"] for z in led2b.zeilen]), (1, 0, ["getaggt", "fehlt"]))
    c.wahr("G5 die Ausgabe nennt das fehlende Handle", any("FEHLT" in z and ECHTE_HANDLES[1] in z for z in zeilen))
    # G2b/G2c: der Rückweg OHNE scharf (Vorgabe, und ausdrücklich scharf=False) verändert in KEINEM Zweig Shop oder Ledger — auch nicht bei «Tag schon weg» und «Produkt fehlt»
    for name, mit_kw in (("ohne scharf-Argument (Vorgabe)", False), ("scharf=False ausdrücklich", True)):
        led5 = m.Ledger(None)
        shop5 = AttrappeShop(m, vier_produkte()[:3])
        m.ablauf(urteile[:3], shop5, led5, scharf=True, ausgabe=keine)                 # drei eigene Tags laut Ledger
        shop5.p[ECHTE_HANDLES[0]]["tags"].remove("google-gesperrt-adult")             # (a) Tag von Hand schon entfernt
        del shop5.p[ECHTE_HANDLES[1]]                                                  # (b) Produkt fehlt
        zeilen_vorher, schreib_vorher, zeilen5 = [dict(z) for z in led5.zeilen], len(shop5.schreib), []
        erg5 = m.zurueck_lauf(led5, shop5, scharf=False, ausgabe=zeilen5.append) if mit_kw else m.zurueck_lauf(led5, shop5, ausgabe=zeilen5.append)
        c.gleich(f"G2b Rückweg {name}: «schon weg» 1, «fehlt» 1, «würde entfernen» 1", (erg5["schon_weg"], erg5["fehlt"], erg5["entfernt"]), (1, 1, 1))
        c.gleich(f"G2b Rückweg {name}: Ledger und Shop unverändert (keine zurueck-, keine fehlt-Zeile, kein tagsRemove)", ([dict(z) for z in led5.zeilen], len(shop5.schreib)), (zeilen_vorher, schreib_vorher))
        c.wahr(f"G2b Rückweg {name}: die Ausgabe nennt alle drei Fälle", any("Tag schon weg" in z for z in zeilen5) and any("FEHLT" in z for z in zeilen5) and any("würde entfernen" in z for z in zeilen5))
    # Rücklesen negativ im Rückweg
    led3 = m.Ledger(None)
    shop3 = AttrappeShop(m, vier_produkte()[:1])
    m.ablauf(urteile[:1], shop3, led3, scharf=True, ausgabe=keine)
    shop3.vergisst = True
    erg = m.zurueck_lauf(led3, shop3, scharf=True, ausgabe=keine)
    c.gleich("G6 Rückweg: Tag nach tagsRemove noch da → Fehler (Exit 2), keine zurueck-Zeile", (erg["fehler"], m.exitcode(erg), [z["aktion"] for z in led3.zeilen]), ([ECHTE_HANDLES[0]], 2, ["getaggt"]))


def gruppe_zurueck_fehler(m, c):
    keine = lambda _t: None  # noqa: E731
    urteile = m.waehle(echter_stand(), JETZT_T)["urteile"]

    class EntfernenKaputt(AttrappeShop):
        def tag_weg(self, pid, tag):
            self.schreib.append(("tagsRemove", pid, tag))
            raise self.m.ShopFehler("Probe: tagsRemove abgelehnt")

    class RueckleseKaputt(AttrappeShop):
        def lies_id(self, pid):
            if self.schreib and self.schreib[-1][0] == "tagsRemove":
                raise self.m.ShopFehler("Probe: Rücklesen nicht möglich")
            return super().lies_id(pid)
    for klasse, name in ((EntfernenKaputt, "tagsRemove wirft"), (RueckleseKaputt, "Rücklesen wirft")):
        led = m.Ledger(None)
        shop = klasse(m, vier_produkte()[:1])
        m.ablauf(urteile[:1], shop, led, scharf=True, ausgabe=keine)
        zeilen = []
        erg = m.zurueck_lauf(led, shop, scharf=True, ausgabe=zeilen.append)
        c.gleich(f"G7 Rückweg, {name}: Fehler (Exit 2), keine zurueck-Zeile, Tag bleibt am Produkt", (erg["fehler"], erg["entfernt"], [z["aktion"] for z in led.zeilen], m.exitcode(erg)),
                 ([ECHTE_HANDLES[0]], 0, ["getaggt"], 2))
        c.wahr(f"G7 Rückweg, {name}: die Ausgabe nennt Handle und Grund", any(ECHTE_HANDLES[0] in z and "Probe:" in z for z in zeilen))


def gruppe_ledger(m, c):
    with wegwerf_verzeichnis() as td:
        pfad = os.path.join(td, "l.tsv")
        led = m.Ledger(pfad).lesen()
        c.gleich("L1 fehlende Datei: leeres Ledger", led.zeilen, [])
        led.anhaengen("probe-1", "gid://shopify/Product/1", "Restricted adult content", "google-gesperrt-adult", "getaggt", 1)
        led.anhaengen("probe-2", "-", "Restricted adult content", "google-gesperrt-adult", "fehlt", 0)
        roh = open(pfad, encoding="utf-8").read().splitlines()
        c.gleich("L1 zwei Zeilen angehängt", len(roh), 2)
        spalten = roh[0].split("\t")
        c.gleich("L1 sieben Spalten in der festen Reihenfolge", (len(spalten), spalten[1:]), (7, ["probe-1", "gid://shopify/Product/1", "Restricted adult content", "google-gesperrt-adult", "getaggt", "1"]))
        c.wahr("L1 Zeit UTC im Format JJJJ-MM-TTThh:mm:ssZ", m.ZEIT_MUSTER.fullmatch(spalten[0]))
        with open(pfad, "a", encoding="utf-8") as f:
            f.write("\n   \n")
        led2 = m.Ledger(pfad).lesen()
        c.gleich("L2 Leerzeilen im Ledger werden übergangen, nicht als kaputt gemeldet", len(led2.zeilen), 2)
        c.gleich("L2 neu gelesen: beide Zeilen, letzte Aktion je Paar", (len(led2.zeilen), led2.letzte_aktion("probe-1", "google-gesperrt-adult"), led2.letzte_aktion("gibt-es-nicht", "x")),
                 (2, "getaggt", None))
        led2.anhaengen("probe-3", "gid://shopify/Product/3", "Illegal drugs", "google-gesperrt-cbd", "schon", 0)
        c.gleich("L2 nur anhängen: die ersten beiden Zeilen sind unverändert", open(pfad, encoding="utf-8").read().splitlines()[:2], roh)
        c.wirft("L3 Aktion ausserhalb der Liste", lambda: led2.anhaengen("x", "gid://shopify/Product/9", "k", "t", "geloescht", 0), ValueError)
        c.wirft("L3 Tab im Feld", lambda: led2.anhaengen("a\tb", "gid://shopify/Product/9", "k", "t", "schon", 0), ValueError)
        for name, zeile in (("zu wenig Spalten", "2026-12-08T01:00:00Z\tx\ty\tz"), ("falsche Aktion", "2026-12-08T01:00:00Z\th\tp\tk\tt\tgeloescht\t0"),
                            ("falsches Kanalfeld", "2026-12-08T01:00:00Z\th\tp\tk\tt\tschon\t2"), ("falsche Zeit", "gestern\th\tp\tk\tt\tschon\t0"),
                            ("leeres Handle", "2026-12-08T01:00:00Z\t\tp\tk\tt\tschon\t0"), ("abgeschnitten", "2026-12-08T01:00:00Z\th\tp\tk")):
            kaputt = os.path.join(td, "kaputt.tsv")
            with open(kaputt, "w", encoding="utf-8") as f:
                f.write(roh[0] + "\n" + zeile + "\n")
            c.wirft(f"L4 kaputte Ledger-Zeile ({name}) → Verweigerung mit Zeilennummer", lambda: m.Ledger(kaputt).lesen(), m.Verweigerung, ("Zeile 2",))
    led = m.Ledger(None)
    for aktion in ("getaggt", "zurueck", "getaggt"):
        led.anhaengen("h", "gid://shopify/Product/1", "Restricted adult content", "google-gesperrt-adult", aktion, 0)
    c.gleich("L5 eigene(): getaggt → zurueck → getaggt = wieder eigen", list(led.eigene()), [("h", "google-gesperrt-adult")])
    led.anhaengen("h", "gid://shopify/Product/1", "Restricted adult content", "google-gesperrt-adult", "zurueck", 0)
    c.gleich("L5 eigene(): nach «zurueck» nicht mehr eigen", led.eigene(), {})
    led.anhaengen("h", "gid://shopify/Product/1", "Restricted adult content", "google-gesperrt-adult", "schon", 0)
    c.gleich("L5 eigene(): «schon» macht ein Tag nie zu unserem", led.eigene(), {})


def gruppe_umgebung(m, c):
    alt_max = os.environ.pop("GUT_MAX", None)
    try:
        c.gleich("U3 GUT_MAX nicht gesetzt: Deckel 30", m._max_urteile(), 30)
        for roh, soll in (("5", 5), ("300", 300), ("0", 30), ("abc", 30), ("-3", 30), ("", 30), ("12.5", 30)):
            os.environ["GUT_MAX"] = roh
            c.gleich(f"U3 GUT_MAX={roh!r}: Deckel {soll} (ungültige Werte gelten nie als «unbegrenzt»)", m._max_urteile(), soll)
    finally:
        os.environ.pop("GUT_MAX", None)
        if alt_max is not None:
            os.environ["GUT_MAX"] = alt_max
    with wegwerf_verzeichnis() as td:
        os.makedirs(os.path.join(td, "dropship")), os.makedirs(os.path.join(td, "automation"))
        alt_repo = os.environ.get("REPO")
        try:
            os.environ["REPO"] = td
            c.gleich("U4 repo_wurzel(): $REPO gewinnt, wenn dropship/ UND automation/ darin liegen", m.repo_wurzel(), td)
            os.environ["REPO"] = os.path.join(td, "gibt-es-nicht")
            c.wahr("U4 repo_wurzel(): ein ungültiges $REPO wird übergangen (nächster Kandidat mit dropship/ und automation/)", os.path.isdir(os.path.join(m.repo_wurzel(), "dropship")))
        finally:
            os.environ.pop("REPO", None)
            if alt_repo is not None:
                os.environ["REPO"] = alt_repo
    jetzt = m.jetzt_utc()
    c.wahr("U0 jetzt_utc(): naive UTC-Zeit, höchstens 5 s neben der Systemuhr", jetzt.tzinfo is None and abs((jetzt - datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)).total_seconds()) < 5)
    c.gleich("U1 SCHARF nicht gesetzt = Trockenlauf", m.scharf_aus_umgebung({}), False)
    c.gleich("U1 SCHARF=1 schreibt", m.scharf_aus_umgebung({"SCHARF": "1"}), True)
    for w in ("0", "", "true", "ja", "2", "yes", "1 "):
        c.gleich(f"U1 SCHARF={w!r} = Trockenlauf (nur «1» schreibt)", m.scharf_aus_umgebung({"SCHARF": w}), False)
    f = m.schlusszeile(4, 4, 0, 2, 0, "2026-12-07T13:47Z", False, 2, 2, 0, 0)
    c.gleich("U2 Schlusszeile Trockenlauf (festes Format)", f, "GOOGLE-URTEILE: 4 Urteile ohne Ziel · 4 würde taggen · 0 schon getaggt · 2 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z"
             " · live bestätigt 2 · nicht prüfbar 2 · Meldung weg 0 · aus dem Gedächtnis 0")
    f = m.schlusszeile(4, 3, 1, 0, 2, "2026-12-07T13:47Z", True, 1, 2, 1, 3)
    c.gleich("U2 Schlusszeile scharf (festes Format)", f, "GOOGLE-URTEILE: 4 Urteile ohne Ziel · 3 getaggt · 1 schon getaggt · 0 noch im Kanal · 2 unzugeordnet · Stand 2026-12-07T13:47Z"
             " · live bestätigt 1 · nicht prüfbar 2 · Meldung weg 1 · aus dem Gedächtnis 3")
    muster = re.compile(r"GOOGLE-URTEILE: [0-9]+ Urteile ohne Ziel · [0-9]+ (?:getaggt|würde taggen) · [0-9]+ schon getaggt · [0-9]+ noch im Kanal · [0-9]+ unzugeordnet · Stand [0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z"
                        r" · live bestätigt [0-9]+ · nicht prüfbar [0-9]+ · Meldung weg [0-9]+ · aus dem Gedächtnis [0-9]+")
    c.wahr("U2 beide Fassungen passen auf das Muster, das der Aufseher abgreift", muster.fullmatch(m.schlusszeile(1, 1, 0, 0, 0, "2026-12-07T13:47Z", True, 1, 0, 0, 0))
           and muster.fullmatch(m.schlusszeile(0, 0, 0, 0, 0, "2026-12-07T13:47Z", False, 0, 0, 0, 0)))
    c.wahr("U2 die ersten sechs Felder und ihre Reihenfolge bleiben der Vertrag mit dem Aufseher (grep ' · 0 unzugeordnet · ' und '^GOOGLE-URTEILE: ')",
           m.schlusszeile(4, 4, 0, 2, 0, "2026-12-07T13:47Z", False, 2, 2, 0, 0).startswith("GOOGLE-URTEILE: 4 Urteile ohne Ziel · 4 würde taggen · 0 schon getaggt · 2 noch im Kanal · 0 unzugeordnet · Stand ")
           and " · 0 unzugeordnet · " in m.schlusszeile(4, 4, 0, 2, 0, "2026-12-07T13:47Z", False, 2, 2, 0, 0))


_HTTP = {}


def http_server():
    """EIN lokaler HTTP-Server (127.0.0.1) für den ganzen Selbsttest — pro Mutant einen zu starten kostete 0,5 s (Abfragetakt von serve_forever)."""
    if "srv" not in _HTTP:
        import http.server
        import threading
        gesehen, antworten = [], []

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                laenge = int(self.headers.get("Content-Length") or 0)
                gesehen.append((self.path, self.headers.get("X-Shopify-Access-Token"), self.headers.get("Content-Type"), self.rfile.read(laenge)))
                status, text = antworten.pop(0)
                roh = text.encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Length", str(len(roh)))
                self.end_headers()
                self.wfile.write(roh)

            def log_message(self, *a):
                return None
        srv = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=lambda: srv.serve_forever(poll_interval=0.01), daemon=True).start()
        _HTTP.update(srv=srv, gesehen=gesehen, antworten=antworten)
    return _HTTP["srv"], _HTTP["gesehen"], _HTTP["antworten"]


def http_stop():
    if "srv" in _HTTP:
        _HTTP["srv"].shutdown()
        _HTTP["srv"].server_close()
        _HTTP.clear()


def gruppe_http(m, c):
    """_post() Ende zu Ende gegen den lokalen HTTP-Server (kein Shopify, kein Internet): Kopfzeile mit dem Token, Nutzlast, HTTP-Fehlerstatus als Zahl, Netzfehler als OSError."""
    srv, gesehen, antworten = http_server()
    del gesehen[:]
    with patcht(m, API_URL=f"http://127.0.0.1:{srv.server_address[1]}/admin/api/2026-01/graphql.json", _ssl_kontext=lambda: None):   # das CA-Bundle zu laden kostet ~25 ms je Aufruf
        antworten.extend([(200, '{"data": {"x": 1}}'), (401, "Unauthorized ä"), (503, "Wartung")])
        c.gleich("W1 _post: Status 200 und Text zurück", m._post(b'{"query": "q"}', "probe-token-0123456789abcdef"), (200, '{"data": {"x": 1}}'))
        c.gleich("W1 _post: Pfad, Token-Kopfzeile, Inhaltstyp und Nutzlast kommen an", gesehen[0] if gesehen else None,
                 ("/admin/api/2026-01/graphql.json", "probe-token-0123456789abcdef", "application/json", b'{"query": "q"}'))
        c.gleich("W2 _post: HTTP 401 kommt als Zahl samt Text zurück (keine Ausnahme, UTF-8 heil)", m._post(b"{}", "probe-token-0123456789abcdef"), (401, "Unauthorized ä"))
        c.gleich("W2 _post: HTTP 503 kommt als Zahl zurück", m._post(b"{}", "probe-token-0123456789abcdef")[0], 503)
    with patcht(m, API_URL="http://127.0.0.1:1/x"):
        c.wirft("W3 _post: Verbindung abgelehnt → OSError (gql() wiederholt und nennt den Grund)", lambda: m._post(b"{}", "probe-token-0123456789abcdef"), OSError)
    if m is sys.modules[__name__]:   # nur das echte Modul (kein Mutant zielt darauf; das Laden des CA-Bundles ist teuer)
        c.wahr("W4 _ssl_kontext() mit CA-Bundle der Umgebung (oder ohne, wenn es fehlt)", isinstance(m._ssl_kontext(), ssl.SSLContext))
        with patcht(m, CA_BUNDLE="/gibt/es/nicht.crt"):
            c.wahr("W4 _ssl_kontext() ohne CA-Datei fällt auf den Standardkontext zurück", isinstance(m._ssl_kontext(), ssl.SSLContext))


def gruppe_transport(m, c):
    """gql(): alles mit einer Attrappe für _post — THROTTLED, Netz-/5xx-/JSON-Fehler, Fehler mit Grund, Eimer-Etikette."""
    ok = json.dumps({"data": {"x": 1}, "extensions": {"cost": {"requestedQueryCost": 5, "throttleStatus": {"maximumAvailable": 2000, "currentlyAvailable": 1900, "restoreRate": 100}}}})
    gedrosselt = json.dumps({"errors": [{"message": "Throttled", "extensions": {"code": "THROTTLED"}}],
                             "extensions": {"cost": {"requestedQueryCost": 100, "throttleStatus": {"maximumAvailable": 2000, "currentlyAvailable": 20, "restoreRate": 100}}}})

    def lauf(antworten):
        liste = list(antworten)
        stand = {"post": 0}
        zeit, nach = FalscheZeit(), []

        def post(nutzlast, token):
            stand["post"] += 1
            if stand["post"] > 40:
                raise AssertionError("zu viele Anfragen (Endlosschleife?)")
            if not liste:
                raise AssertionError("keine Antwort mehr geplant")
            a = liste.pop(0)
            if isinstance(a, BaseException):
                raise a
            return a
        with patcht(m, _post=post, time=zeit, nachlauf=lambda d: nach.append(d), lies_token=lambda: "tok-probe-1234567890"), contextlib.redirect_stdout(io.StringIO()):
            try:
                d = m.gql("query{x}")
                fehler = None
            except m.ShopFehler as e:
                d, fehler = None, str(e)
            except AssertionError as e:
                d, fehler = None, "ASSERT " + str(e)
        return d, fehler, stand["post"], zeit.geschlafen, nach

    d, fehler, n, schlaf, nach = lauf([(200, gedrosselt), (200, ok)])
    c.gleich("T1 THROTTLED, dann ok: Daten kommen, genau ein Wiederholungsversuch", (d and d["data"], fehler, n), ({"x": 1}, None, 2))
    c.gleich("T1 die Wartezeit kommt aus throttleStatus (80 fehlende Punkte / 100 je s + 1 = 2 s, mindestens 2)", schlaf, [2.0])
    c.gleich("T1 die Eimer-Etikette sieht die gelieferte Antwort (und nur sie)", (len(nach), nach and nach[0] is d), (1, True))
    d, fehler, n, schlaf, nach = lauf([(200, ok)])
    c.gleich("T2 sofort ok: keine Wartezeit, Eimer-Etikette genau einmal", (n, schlaf, len(nach)), (1, [], 1))
    d, fehler, n, schlaf, nach = lauf([(500, "Internal"), (503, "x"), (200, ok)])
    c.gleich("T3 zwei 5xx, dann ok: wiederholt (je 5 s)", (d and d["data"], n, schlaf), ({"x": 1}, 3, [5.0, 5.0]))
    d, fehler, n, schlaf, nach = lauf([(500, "Internal Server Error"), (500, "a"), (502, "b")])
    c.wahr("T4 dreimal 5xx: ShopFehler mit Grund (HTTP-Code, Versuche)", fehler and "HTTP 502" in fehler and "3 Versuchen" in fehler)
    d, fehler, n, schlaf, nach = lauf([(200, json.dumps({"errors": [{"message": "Access denied for products"}]}))])
    c.gleich("T5 Fehler ohne THROTTLED: sofort ShopFehler mit dem Text von Shopify, keine Wiederholung", (n, schlaf, bool(fehler and "Access denied" in fehler and "GraphQL-Fehler" in fehler)), (1, [], True))
    d, fehler, n, schlaf, nach = lauf([(401, "Unauthorized")])
    c.gleich("T6 HTTP 401: sofort ShopFehler mit Code, keine Wiederholung", (n, bool(fehler and "HTTP 401" in fehler)), (1, True))
    d, fehler, n, schlaf, nach = lauf([(200, "das ist kein json"), (200, ok)])
    c.gleich("T7 kein JSON, dann ok: einmal wiederholt", (d and d["data"], n), ({"x": 1}, 2))
    d, fehler, n, schlaf, nach = lauf([ConnectionResetError("Verbindung zurückgesetzt"), (200, ok)])
    c.gleich("T8 Netzfehler, dann ok: einmal wiederholt", (d and d["data"], n, schlaf), ({"x": 1}, 2, [5.0]))
    d, fehler, n, schlaf, nach = lauf([ConnectionResetError("a"), ConnectionResetError("b"), TimeoutError("c")])
    c.wahr("T9 dreimal Netzfehler: ShopFehler mit dem Grund der letzten Antwort", fehler and "Netzfehler" in fehler and "TimeoutError" in fehler)
    d, fehler, n, schlaf, nach = lauf([(200, gedrosselt)] * 12)
    c.wahr("T10 dauerhaft gedrosselt: nach DROSSEL_MAX+1 Anfragen ShopFehler «dauerhaft gedrosselt»", fehler and "dauerhaft gedrosselt" in fehler and n == m.DROSSEL_MAX + 1)
    d, fehler, n, schlaf, nach = lauf([(200, json.dumps({"data": {"x": 1}, "errors": [{"message": "teilweise"}]}))])
    c.wahr("T11 data UND errors: kein Weitermachen (ShopFehler)", fehler and "teilweise" in fehler)
    d, fehler, n, schlaf, nach = lauf([(200, json.dumps({"extensions": {}}))])
    c.wahr("T12 Antwort ohne data: ShopFehler", fehler and "ohne data" in fehler)
    d, fehler, n, schlaf, nach = lauf([(429, "slow down"), (200, ok)])
    c.gleich("T13 HTTP 429 zählt als Drosselung (wartet, wiederholt)", (d and d["data"], schlaf), ({"x": 1}, [10.0]))
    ohne_kosten = json.dumps({"errors": [{"message": "Throttled", "extensions": {"code": "THROTTLED"}}]})
    d, fehler, n, schlaf, nach = lauf([(200, ohne_kosten), (200, ok)])
    c.gleich("T14 THROTTLED ohne Kostenangabe: 10 s Vorgabe, dann ok", (d and d["data"], schlaf), ({"x": 1}, [10.0]))
    d, fehler, n, schlaf, nach = lauf([(200, "[1, 2]")])
    c.wahr("T15 Antwort ist kein JSON-Objekt: ShopFehler «kein Objekt», keine Wiederholung", fehler and "kein Objekt" in fehler and n == 1)
    d, fehler, n, schlaf, nach = lauf([(200, json.dumps({"errors": [], "data": {"x": 1}}))])
    c.gleich("T16 leere errors-Liste ist kein Fehler", (d and d["data"], fehler), ({"x": 1}, None))
    # Token
    with wegwerf_verzeichnis() as td:
        alt_env = {k: os.environ.pop(k) for k in ("SHOPIFY_ADMIN_TOKEN",) if k in os.environ}
        try:
            with patcht(m, TOKEN_DATEI=os.path.join(td, "fehlt.txt")):
                c.wirft("K1 Token-Datei fehlt und keine Umgebungsvariable", lambda: m.lies_token(), m.Verweigerung, ("kein Shop-Token",))
            leer = os.path.join(td, "leer.txt")
            open(leer, "w").close()
            with patcht(m, TOKEN_DATEI=leer):
                c.wirft("K2 Token-Datei leer", lambda: m.lies_token(), m.Verweigerung, ("Token",))
            kaputt = os.path.join(td, "kaputt.txt")
            with open(kaputt, "w") as f:
                f.write("probe token mit leerzeichen\ndrin")
            with patcht(m, TOKEN_DATEI=kaputt):
                grund = c.wirft("K3 Token mit unerlaubten Zeichen", lambda: m.lies_token(), m.Verweigerung, ("Format",))
                c.wahr("K3 der Wert steht nicht im Grund", not grund or "leerzeichen" not in grund)
            gut = os.path.join(td, "gut.txt")
            with open(gut, "w") as f:
                f.write("probe-token-0123456789abcdef0123456789abcdef\n")
            with patcht(m, TOKEN_DATEI=gut):
                c.gleich("K4 gutes Token aus der Datei", m.lies_token(), "probe-token-0123456789abcdef0123456789abcdef")
            os.environ["SHOPIFY_ADMIN_TOKEN"] = "probe-token-umgebung-0123456789abcdef"
            with patcht(m, TOKEN_DATEI=os.path.join(td, "fehlt.txt")):
                c.gleich("K5 Umgebungsvariable gewinnt", m.lies_token(), "probe-token-umgebung-0123456789abcdef")
        finally:
            os.environ.pop("SHOPIFY_ADMIN_TOKEN", None)
            os.environ.update(alt_env)


def gruppe_shop(m, c):
    """Die echte Hülle Shop gegen eine Attrappe von gql(): Form der Abfragen, genau EIN Tag, userErrors, unerwartete Antworten."""
    aufrufe = []

    def fake(q, v=None):
        aufrufe.append((q, v))
        if "productByHandle" in q:
            if v["h"] == "weg":
                return {"data": {"productByHandle": None}}
            return {"data": {"productByHandle": {"id": "gid://shopify/Product/1", "handle": v["h"], "status": "ACTIVE", "tags": ["a", "B"], "publishedOnPublication": True,
                                                 "feedback": {"details": [{"app": {"title": "Shop"}, "messages": [{"message": "Dieses Produkt ist in Shop nicht auffindbar"}]},
                                                                          {"app": {"title": "Google & YouTube"}, "messages": [{"message": "Restricted adult content in [] [CH,LI]."},
                                                                                                                                {"message": "Over capacity for Shopping ads (in CSS program) in [Shopping_ads] [CH]."}]}]}}}}
        if "product(id" in q:
            return {"data": {"product": {"id": v["id"], "handle": "x", "status": "DRAFT", "tags": [], "publishedOnPublication": False}}}
        if "tagsAdd" in q:
            return {"data": {"tagsAdd": {"node": {"id": v["id"]}, "userErrors": [] if v["id"] != "gid://shopify/Product/FEHLER" else [{"field": ["id"], "message": "Probe-Fehler"}]}}}
        if "tagsRemove" in q:
            return {"data": {"tagsRemove": {"node": {"id": v["id"]}, "userErrors": []}}}
        raise AssertionError("unerwartete Anfrage: " + q[:60])
    with patcht(m, gql=fake):
        s = m.Shop()
        c.gleich("S1 lies_handle: Produkt samt den Meldungen NUR der App «Google & YouTube» (die App «Shop» zählt nie)", s.lies_handle("probe-1"),
                 {"id": "gid://shopify/Product/1", "handle": "probe-1", "status": "ACTIVE", "tags": ["a", "B"], "im_kanal": True,
                  "meldungen": ["Restricted adult content in [] [CH,LI].", "Over capacity for Shopping ads (in CSS program) in [Shopping_ads] [CH]."]})
        c.gleich("S1 lies_handle fragt nach der Google-Publikation (publishedOnPublication)", (aufrufe[-1][1], "publishedOnPublication(publicationId:$p)" in aufrufe[-1][0]),
                 ({"h": "probe-1", "p": "gid://shopify/Publication/302872297857"}, True))
        c.wahr("S1 lies_handle liest product.feedback mit App-Titel und Meldungstext (nur lesen)", "feedback{details{app{title} messages{message}}}" in aufrufe[-1][0])
        c.gleich("S1 lies_handle: fehlendes Produkt = None", s.lies_handle("weg"), None)
        c.gleich("S1 lies_id: Status und Kanal", (s.lies_id("gid://shopify/Product/7")["status"], s.lies_id("gid://shopify/Product/7")["im_kanal"]), ("DRAFT", False))
        aufrufe.clear()
        s.tag_hinzu("gid://shopify/Product/5", "google-gesperrt-adult")
        c.gleich("S2 tagsAdd: genau EIN Aufruf mit genau dem einen Tag", (len(aufrufe), aufrufe[0][1], "tagsAdd" in aufrufe[0][0]), (1, {"id": "gid://shopify/Product/5", "t": ["google-gesperrt-adult"]}, True))
        c.wahr("S2 tagsAdd ändert nichts anderes (kein productUpdate, keine Veröffentlichung, kein Status)", not re.search(r"productUpdate|ublish|status", aufrufe[0][0].replace("userErrors", "")))
        aufrufe.clear()
        s.tag_weg("gid://shopify/Product/5", "google-gesperrt-adult")
        c.gleich("S3 tagsRemove: genau EIN Aufruf mit genau dem einen Tag", (len(aufrufe), aufrufe[0][1], "tagsRemove" in aufrufe[0][0]), (1, {"id": "gid://shopify/Product/5", "t": ["google-gesperrt-adult"]}, True))
        c.wirft("S4 userErrors → ShopFehler mit dem Text", lambda: s.tag_hinzu("gid://shopify/Product/FEHLER", "google-gesperrt-adult"), m.ShopFehler, ("Probe-Fehler",))
        n_vorher = len(aufrufe)
        for tag in ("nicht-bewerben", "google-gesperrt-notlage", "", "google-gesperrt-adult,erotik"):
            c.wirft(f"S5 Tag {tag!r} steht nicht in der Tabelle → nie geschrieben", lambda: s.tag_hinzu("gid://shopify/Product/5", tag), ValueError, ("Tabelle",))
            c.wirft(f"S5 Tag {tag!r} wird auch nicht entfernt", lambda: s.tag_weg("gid://shopify/Product/5", tag), ValueError, ("Tabelle",))
        c.gleich("S5 dafür ging keine einzige Anfrage raus", len(aufrufe), n_vorher)
    for name, antwort in (("ohne tags", {"id": "1", "handle": "x", "status": "ACTIVE", "publishedOnPublication": True}),
                          ("Kanal null", {"id": "1", "handle": "x", "status": "ACTIVE", "tags": [], "publishedOnPublication": None}),
                          ("kein Objekt", "Text")):
        with patcht(m, gql=lambda q, v=None, a=antwort: {"data": {"productByHandle": a}}):
            c.wirft(f"S6 unerwartete Produkt-Antwort ({name}) → ShopFehler (nie still «fehlt»)", lambda: m.Shop().lies_handle("x"), m.ShopFehler, ("unerwartete",))
    with patcht(m, gql=lambda q, v=None: {"data": {}}):
        c.wirft("S6 Antwort ohne productByHandle → ShopFehler (nicht «fehlt»)", lambda: m.Shop().lies_handle("x"), m.ShopFehler, ("productByHandle",))
        c.wirft("S6 Antwort ohne product (lies_id) → ShopFehler (nicht «fehlt»)", lambda: m.Shop().lies_id("gid://shopify/Product/1"), m.ShopFehler, ("product",))
        c.wirft("S6 tagsAdd ohne Antwort-Objekt → ShopFehler", lambda: m.Shop().tag_hinzu("gid://shopify/Product/1", "google-gesperrt-adult"), m.ShopFehler, ("tagsAdd",))
        c.wirft("S6 tagsRemove ohne Antwort-Objekt → ShopFehler", lambda: m.Shop().tag_weg("gid://shopify/Product/1", "google-gesperrt-adult"), m.ShopFehler, ("tagsRemove",))
    with patcht(m, lies_token=lambda: "probe-token-0123456789abcdef"):
        c.wahr("S7 neuer_shop() gibt mit Token die Hülle zurück", isinstance(m.neuer_shop(), m.Shop))


def durchsetzer_modul():
    """google_sperrtags_durchsetzen.py als Modul laden (Token-Zeile ersetzt, damit der Import kein Token braucht; gql wird vom Test ersetzt)."""
    if "dm" not in _CACHE:
        pfad = os.path.join(HIER, "google_sperrtags_durchsetzen.py")
        quelle = open(pfad, encoding="utf-8").read()
        alt = 'TOK = open("/tmp/cj_shop_token.txt").read().strip()'
        d = types.ModuleType("durchsetzer_probe")
        d.__file__ = pfad
        exec(compile(quelle.replace(alt, 'TOK = "attrappe"', 1), pfad, "exec"), d.__dict__)
        _CACHE["dm"] = d
    return _CACHE["dm"]


_CACHE = {}


def gruppe_durchsetzer(m, c):
    """Belegt per Funktionsaufruf mit gestellten Daten: der Durchsetzer findet die Träger unserer Tags (suchtags, kandidaten, ausschluss_tag, tag_gesperrt)."""
    dm = durchsetzer_modul()
    shop_tags = ["bild-ok", "dropship", "google-gesperrt-adult", "kostuem-hut", "neu"]
    produkte = [{"id": "gid://shopify/Product/1", "handle": "a", "title": "A", "tags": ["x", "google-gesperrt-adult"]},
                {"id": "gid://shopify/Product/2", "handle": "b", "title": "B", "tags": ["x", "google-gesperrt-cbd"]},
                {"id": "gid://shopify/Product/3", "handle": "c", "title": "C", "tags": ["x", "hype-jetzt"]},
                {"id": "gid://shopify/Product/4", "handle": "d", "title": "D", "tags": ["Google-Gesperrt-Adult"]}]
    anfragen = []

    def fake(q, v=None):
        anfragen.append(q)
        if "productTags" in q:
            return {"data": {"productTags": {"pageInfo": {"hasNextPage": False, "endCursor": None}, "edges": [{"node": t} for t in shop_tags]}}}
        if "productsCount" in q:
            return {"data": {"productsCount": {"count": 0}}}
        if "products(first:100" in q:
            gesucht = {t.lower() for t in re.findall(r"tag:'([^']+)'", v["q"])}
            treffer = [p for p in produkte if gesucht & {t.lower() for t in p["tags"]}]
            return {"data": {"products": {"pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": treffer}}}
        raise AssertionError("unerwartete Anfrage an den Durchsetzer-Attrappe-gql: " + q[:60])
    alt_gql = dm.gql
    dm.gql = fake
    try:
        suche = dm.suchtags()
        for tag in sorted(set(m.URTEIL_TAG.values())):
            c.wahr(f"H1 suchtags() des Durchsetzers fragt nach «{tag}»", tag in suche)
        roh = dm.kandidaten()
        ks = [p for p in roh if dm.gs.ausschluss_tag(p["tags"])]
        c.gleich("H2 kandidaten(): findet die Träger beider Tabellen-Tags (und nur die, auch bei anderer Schreibweise)", sorted(p["handle"] for p in roh), ["a", "b", "d"])
        c.gleich("H2 jeder Treffer besteht den Filter gs.ausschluss_tag() (der Durchsetzer entpubliziert ihn)", sorted(p["handle"] for p in ks), ["a", "b", "d"])
    finally:
        dm.gql = alt_gql
    for tag in sorted(set(m.URTEIL_TAG.values())):
        c.wahr(f"H3 google_sperrliste.tag_gesperrt() sperrt «{tag}» für alle Publizierer", dm.gs.tag_gesperrt(["dropship", tag]))
        c.gleich(f"H3 google_sperrliste.ausschluss_tag() nennt «{tag}» als Grund", dm.gs.ausschluss_tag(["dropship", tag]), tag)
    c.gleich("H3 Gegenprobe: ohne Sperr-Tag weder tag_gesperrt noch ausschluss_tag", (dm.gs.tag_gesperrt(["dropship", "hype-jetzt"]), dm.gs.ausschluss_tag(["dropship", "hype-jetzt"])), (False, ""))
    c.gleich("H4 dieselbe Google-Publikation wie Durchsetzer und Sperrliste", (m.GOOGLE, m.GOOGLE == dm.GOOGLE, m.GOOGLE == dm.gs.GOOGLE_PUB), ("gid://shopify/Publication/302872297857", True, True))


def gruppe_kreuz(m, c):
    """Kreuzproben mit den ECHTEN Erzeugern: ändert jemand dort etwas, schlägt es hier an."""
    quelle_mif = open(os.path.join(HIER, "merchant_issue_fix.py"), encoding="utf-8").read()
    richtlinie = None
    for k in ast.parse(quelle_mif).body:
        if isinstance(k, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "RICHTLINIE" for t in k.targets):
            richtlinie = ast.literal_eval(k.value)
    c.wahr("X1 merchant_issue_fix.RICHTLINIE gelesen", isinstance(richtlinie, dict))
    if isinstance(richtlinie, dict):
        c.gleich("X1 gemeinsame Klassen tragen dasselbe Tag wie in merchant_issue_fix.RICHTLINIE", {k: (richtlinie[k], v) for k, v in m.URTEIL_TAG.items() if k in richtlinie and richtlinie[k] != v}, {})
        c.wahr("X1 «Restricted adult content» und «Illegal drugs» stehen in beiden", all(k in richtlinie for k in ("Restricted adult content", "Illegal drugs")))
    w = importlib.import_module("google_feedback_wache")
    c.gleich("X2 die Wartezustände der Wache sind alle bekannt harmlos", [k for k in w.WARTET if k not in m.BEKANNT_HARMLOS], [])
    c.gleich("X2 die Demand-Gen-Klassen der Wache sind alle bekannt harmlos", [k for k in w.DEMAND_GEN_KLASSEN if k not in m.BEKANNT_HARMLOS], [])
    c.gleich("X2 dasselbe Muster für «Personalized advertising:» wie die Wache", (m.PERSONALISIERT.pattern, m.PERSONALISIERT.flags), (w.NUR_PERSONALISIERT.pattern, w.NUR_PERSONALISIERT.flags))
    quelle_w = open(os.path.join(HIER, "google_feedback_wache.py"), encoding="utf-8").read()
    c.wahr("X3 die Wache schreibt «stand» im Format dieses Werkzeugs (strftime-Text im Quelltext der Wache)", f'strftime("{m.STAND_FORMAT}")' in quelle_w)
    c.wahr("X3 die Wache schreibt «vollstaendig» und «ziel_leer» in den Stand", '"vollstaendig": voll' in quelle_w and '"ziel_leer": ziel_leer' in quelle_w)
    c.wahr("X3 die Wache zählt ziel_leer am Text « in []»", w.ZIEL_LEER.search("Restricted adult content in [] [CH].") is not None and w.ZIEL_LEER.search("Restricted adult content in [Free_listings] [CH].") is None)
    c.gleich("X3 die Wache ordnet «Personalized advertising» und «Inappropriate image» VOR den Blockern ab", (w.einordnen("Personalized advertising: Sexual interests in [] [CH]."), w.einordnen("Inappropriate image in [] [CH].")),
             ("personalisiert", "demand_gen"))
    c.gleich("X3 «Restricted adult content in [] [CH]» bleibt ein Blocker mit Klasse = Tabellenschlüssel", (w.einordnen("Restricted adult content in [] [CH]."), w.klasse("Restricted adult content in [] [CH].")), ("blocker", "Restricted adult content"))
    c.gleich("X3 dito «Adult-oriented content» und «Illegal drugs» (Googles Schreibweise)", (w.klasse("Adult-oriented content in [] [CH]."), w.klasse("Illegal drugs in [] [CH].")), ("Adult-oriented content", "Illegal drugs"))
    # X4: die Live-Prüfung (urteil_lage) liest Googles Meldungstext mit den Funktionen der Wache — so, wie sie ihn beim Schreiben des Stands gelesen hat. Ändert jemand dort etwas, schlägt es hier an.
    live = [("Restricted adult content in [] [CH,LI].", "blocker", "Restricted adult content", True), ("Adult-oriented content in [] [CH,LI].", "blocker", "Adult-oriented content", True),
            ("Illegal drugs in [] [CH,LI].", "blocker", "Illegal drugs", True), ("Restricted adult content in [] [CH].", "blocker", "Restricted adult content", True),
            ("Restricted adult content in [].", "blocker", "Restricted adult content", True),
            ("Restricted adult content in [Free_listings,Shopping_ads] [CH].", "blocker", "Restricted adult content", False),
            ("Restricted adult content in [Shopping_ads] [CH].", "anzeigen", "Restricted adult content", False),
            ("Restricted adult content in [] [LI].", "ausland", "Restricted adult content", True),
            ("Over capacity for Shopping ads (in CSS program) in [Shopping_ads] [CH].", "anzeigen", "Over capacity for Shopping ads (in CSS program)", False),
            ("Personalized advertising: Sexual interests in [] [CH,LI].", "personalisiert", "Personalized advertising: Sexual interests", True),
            ("Inappropriate image in [] [CH,LI].", "demand_gen", "Inappropriate image", True)]
    c.gleich("X4 die Wache ordnet die echten Live-Texte ein (Art, Klasse, leere Zielliste), die urteil_lage() braucht", [(t, w.einordnen(t), w.klasse(t), bool(w.ZIEL_LEER.search(t))) for t, _a, _k, _z in live],
             [(t, a, k, z) for t, a, k, z in live])
    c.gleich("X4 dieselbe App wie die Wache: «Google & YouTube»", m.GOOGLE_APP, "Google & YouTube")
    c.wahr("X4 die Wache zählt nur Meldungen dieser App (Quelltext: «if app != «Google & YouTube»: … continue»)", 'if app != "Google & YouTube":' in quelle_w)
    c.wahr("X4 die Wache hängt je Meldung höchstens EIN Handle an, gedeckelt durch HANDLES_MAX (die Grundlage der Handle-Zahl-Tore, in beide Richtungen)",
           'if len(h) < HANDLES_MAX:\n                        h.append(n["handle"])' in quelle_w and quelle_w.count("klassen[k] = klassen.get(k, 0) + 1") == 1)


def gruppe_live(m, c):
    """Live-Prüfung des Urteils (Prüferbefund 08.12.2026): urteil_lage() ordnet jedes Urteil nach dem, was Google JETZT am Produkt meldet; ablauf() taggt kein aufgehobenes Urteil und zählt die drei Lagen getrennt."""
    keine = lambda _t: None  # noqa: E731
    RAC, AOC = "Restricted adult content", "Adult-oriented content"
    V = m.Verweigerung

    def prod(meldungen, im_kanal=True):
        return {"id": "gid://shopify/Product/9", "handle": "x", "status": "ACTIVE", "tags": [], "im_kanal": im_kanal, "meldungen": meldungen}
    lagen = (
        ("Meldung steht, Produkt im Kanal", prod([LIVE_MELDUNG[RAC]]), RAC, "bestaetigt"),
        ("Meldung steht, Produkt ausserhalb des Kanals (der Beleg zählt, nicht das Kanal-Flag)", prod([LIVE_MELDUNG[RAC]], False), RAC, "bestaetigt"),
        ("Meldung unter mehreren (Shaper: vier Meldungen, drei davon fremd)", prod(SHAPER_MELDUNGEN), RAC, "bestaetigt"),
        ("Meldung ohne Länderangabe zählt (wie in der Wache)", prod(["Restricted adult content in []."]), RAC, "bestaetigt"),
        ("«Adult-oriented content» live", prod([LIVE_MELDUNG[AOC]]), AOC, "bestaetigt"),
        ("«Illegal drugs» live", prod([LIVE_MELDUNG["Illegal drugs"]], False), "Illegal drugs", "bestaetigt"),
        ("keine Meldung, Produkt im Kanal: Google würde sie zeigen → weg", prod([]), RAC, "weg"),
        ("keine Meldung, Produkt ausserhalb des Kanals: nicht prüfbar", prod([], False), RAC, "nicht_pruefbar"),
        ("andere Tabellenklasse, im Kanal → weg", prod([LIVE_MELDUNG[AOC]]), RAC, "weg"),
        ("andere Tabellenklasse, ausserhalb → nicht prüfbar", prod([LIVE_MELDUNG[AOC]], False), RAC, "nicht_pruefbar"),
        ("nur fremde Meldungen (Bild, Personalisierung, Anzeigen), im Kanal → weg", prod([m_ for m_ in SHAPER_MELDUNGEN if m_ != LIVE_MELDUNG[RAC]]), RAC, "weg"),
        ("benannte Ziele statt « in []» → weg", prod(["Restricted adult content in [Free_listings,Shopping_ads] [CH]."]), RAC, "weg"),
        ("nur Anzeigen «[Shopping_ads]» → weg", prod(["Restricted adult content in [Shopping_ads] [CH]."]), RAC, "weg"),
        ("nur Ausland (LI): trifft die Schweiz nicht → weg", prod(["Restricted adult content in [] [LI]."]), RAC, "weg"),
        ("Unterklasse «Restricted adult content: nudity» ist nicht die Klasse → weg", prod(["Restricted adult content: nudity in [] [CH]."]), RAC, "weg"),
        ("Klasse nur als Teil einer längeren Klasse («Not Restricted …») → weg", prod(["Not Restricted adult content in [] [CH]."]), RAC, "weg"),
    )
    for name, p_, klasse, soll in lagen:
        c.aus(f"P1 urteil_lage: {name}", lambda: m.urteil_lage(p_, klasse), soll)
    urteile = m.waehle(echter_stand(), JETZT_T)["urteile"]
    # P2: die drei Lagen getrennt gezählt (Standardfall: Shaper und Porenreiniger im Kanal MIT Meldung, Sticker und Massageöl ausserhalb)
    erg = m.ablauf(urteile, AttrappeShop(m, vier_produkte()), m.Ledger(None), ausgabe=keine)
    c.gleich("P2 Standardfall: 4 würden getaggt, davon 2 live bestätigt und 2 nicht prüfbar, keines weg", (erg["taggen"], erg["bestaetigt"], erg["nicht_pruefbar"], erg["weg"]), (4, 2, 2, 0))
    # P3: der Kanarienvogel des Prüfers — das Urteil steht im Stand, live ist die Meldung weg, das Produkt steht im Kanal → NICHT taggen
    live_weg = vier_produkte(meldungen=[[], [], [], [LIVE_MELDUNG[AOC]]])
    zeilen = []
    erg = m.ablauf(urteile, AttrappeShop(m, live_weg), m.Ledger(None), ausgabe=zeilen.append)
    c.gleich("P3 Trockenlauf: der Shaper (im Kanal, Meldung weg) würde NICHT getaggt, die drei anderen schon", (erg["taggen"], erg["weg"], erg["bestaetigt"], erg["nicht_pruefbar"]), (3, 1, 1, 2))
    c.wahr("P3 die Ausgabe sagt für den Shaper «NICHT getaggt» und nennt die Lage «Meldung weg»", any(ECHTE_HANDLES[0] in z and "NICHT getaggt" in z and "Meldung weg" in z for z in zeilen))
    c.wahr("P3 die Zeilen der anderen drei sagen «würde taggen»", sum(1 for z in zeilen if "würde taggen" in z) == 3)
    shop = AttrappeShop(m, live_weg)
    led = m.Ledger(None)
    erg = m.ablauf(urteile, shop, led, scharf=True, ausgabe=keine)
    c.gleich("P3 scharf: genau drei tagsAdd, keines für den Shaper; im Ledger kein Shaper; am Shaper kein Tag", (sorted(s[1] for s in shop.schreib), [z["handle"] for z in led.zeilen], "google-gesperrt-adult" in shop.p[ECHTE_HANDLES[0]]["tags"]),
             (sorted(f"gid://shopify/Product/{100 + i}" for i in (1, 2, 3)), ECHTE_HANDLES[1:], False))
    c.gleich("P3 scharf: Exit 0 (ein aufgehobenes Urteil ist kein Fehler)", m.exitcode(erg), 0)
    # P4: Träger MIT Tag und aufgehobener Meldung: bleibt «schon getaggt» (nichts zu schreiben), wird aber als «Meldung weg» beobachtet (das Tag bleibt: Freigabe ist eine Entscheidung)
    alle_kanal = vier_produkte(tags=("dropship", "google-gesperrt-adult"), im_kanal=(True, True, True, True), meldungen=[[], [], [], []])
    shop = AttrappeShop(m, alle_kanal)
    erg = m.ablauf(urteile, shop, m.Ledger(None), ausgabe=keine)
    c.gleich("P4 alle vier tragen das Tag, Google nennt keine Meldung mehr: 4 schon getaggt, 4 Meldung weg, nichts zu schreiben", (erg["schon"], erg["weg"], erg["taggen"], shop.schreib), (4, 4, 0, []))
    # P5: fremde Klasse in der Live-Meldung: das Urteil «Restricted adult content» wird vom Beleg «Illegal drugs» nicht bestätigt
    shop = AttrappeShop(m, vier_produkte(meldungen=[[LIVE_MELDUNG["Illegal drugs"]], [], [], [LIVE_MELDUNG[AOC]]]))
    erg = m.ablauf(urteile[:1], shop, m.Ledger(None), scharf=False, ausgabe=keine)
    c.gleich("P5 am Shaper steht live nur «Illegal drugs»: sein Urteil «Restricted adult content» ist nicht bestätigt (weg), nichts zu taggen", (erg["weg"], erg["taggen"]), (1, 0))
    # P6: die Wache ist die Quelle der Auslegung — fehlt sie oder eine ihrer Funktionen, verweigert das Werkzeug VOR jedem Schreiben (nicht: «alles bestätigt» oder «alles weg»)

    class KeinImport:
        @staticmethod
        def import_module(name):
            raise ImportError("Probe: nicht da")

    class OhneFunktionen:
        @staticmethod
        def import_module(name):
            return types.SimpleNamespace(einordnen=lambda t: "blocker")
    with patcht(m, importlib=KeinImport):
        c.wirft("P6 Wache nicht ladbar → Verweigerung mit Grund", lambda: m.urteil_lage(prod([LIVE_MELDUNG[RAC]]), RAC), V, ("google_feedback_wache", "nicht ladbar", "Probe: nicht da"))
        shop = AttrappeShop(m, vier_produkte())
        c.wirft("P6 …ablauf() verweigert VOR dem ersten Schreiben", lambda: m.ablauf(urteile, shop, m.Ledger(None), scharf=True, ausgabe=keine), V, ("nicht ladbar",))
        c.gleich("P6 …es wurde nichts geschrieben", shop.schreib, [])
    with patcht(m, importlib=OhneFunktionen):
        c.wirft("P6 Wache ohne klasse()/ZIEL_LEER → Verweigerung, die beide nennt", lambda: m.urteil_lage(prod([LIVE_MELDUNG[RAC]]), RAC), V, ("klasse", "ZIEL_LEER", "nicht live prüfbar"))
    # P7: product.feedback → Meldungstexte der App «Google & YouTube»
    c.gleich("P7 _meldungen(None) (kein Feedback, z. B. ausserhalb des Kanals) → []", m._meldungen(None), [])
    c.gleich("P7 _meldungen: leere Details → []", m._meldungen({"details": []}), [])
    gemischt = {"details": [{"app": {"title": "Shop"}, "messages": [{"message": "a"}]}, {"app": {"title": "Google & YouTube"}, "messages": [{"message": "b"}, {"message": "c"}]},
                            {"app": None, "messages": [{"message": "d"}]}, {"app": {"title": "google & youtube"}, "messages": [{"message": "e"}]}]}
    c.gleich("P7 _meldungen: nur die App «Google & YouTube» (exakt), keine andere, keine ohne App", m._meldungen(gemischt), ["b", "c"])
    c.gleich("P7 _meldungen: messages null → leer, kein Fehler", m._meldungen({"details": [{"app": {"title": "Google & YouTube"}, "messages": None}]}), [])
    c.gleich("P7 die App-Titel-Konstante ist der der Wache", m.GOOGLE_APP, "Google & YouTube")
    for name, schlecht in (("details keine Liste", {"details": "x"}), ("details null", {"details": None}), ("feedback kein Objekt", ["x"]), ("Detail kein Objekt", {"details": ["x"]}),
                           ("messages keine Liste", {"details": [{"app": {"title": "Google & YouTube"}, "messages": "x"}]}),
                           ("Meldung kein Objekt", {"details": [{"app": {"title": "Google & YouTube"}, "messages": ["x"]}]}),
                           ("Meldungstext keine Zeichenkette", {"details": [{"app": {"title": "Google & YouTube"}, "messages": [{"message": 5}]}]}),
                           ("app falscher Typ", {"details": [{"app": "x", "messages": []}]})):
        c.wirft(f"P7 unerwartete Feedback-Form ({name}) → ShopFehler (nie still «keine Meldung»)", lambda: m._meldungen(schlecht), m.ShopFehler, ("unerwartete",))
    c.gleich("P8 die Lage-Texte gibt es genau für die drei Lagen, die urteil_lage() liefert (und ablauf() zählt)", sorted(m.LAGE_TEXT), ["bestaetigt", "nicht_pruefbar", "weg"])
    c.wahr("P7 nur die Lese-Abfrage nach dem Handle fragt feedback ab (das Rücklesen nach dem Schreiben nicht)", "feedback" in m.Q_LESEN_HANDLE and "feedback" not in m.Q_LESEN_ID)
    c.gleich("P7 _produkt(mit_urteil=False) trägt kein «meldungen»-Feld (das Rücklesen braucht keines)", "meldungen" in m._produkt({"id": "1", "handle": "x", "status": "ACTIVE", "tags": [], "publishedOnPublication": True}), False)
    c.wirft("P7 _produkt(mit_urteil=True) ohne feedback-Schlüssel → ShopFehler", lambda: m._produkt({"id": "1", "handle": "x", "status": "ACTIVE", "tags": [], "publishedOnPublication": True}, mit_urteil=True),
            m.ShopFehler, ("feedback",))


def gruppe_gedaechtnis(m, c):
    """Gedächtnis (Prüferbefund 08.12.2026): ein Urteil überlebt den Wache-Scan, der den Stand überschreibt, bis es erledigt ist; es taggt nichts, was erledigt oder zurückgenommen ist."""
    keine = lambda _t: None  # noqa: E731
    V = m.Verweigerung
    S1, S2, S3 = "2026-12-07T13:47Z", "2026-12-06T13:47Z", "2026-12-08T09:47Z"
    RAC, AOC, ILL = "Restricted adult content", "Adult-oriented content", "Illegal drugs"
    jetzt = JETZT_T
    # M1: Datei, Zustände, nur anhängen
    with wegwerf_verzeichnis() as td:
        pfad = os.path.join(td, "g.tsv")
        g = m.Gedaechtnis(pfad).lesen()
        c.gleich("M1 fehlende Datei: leer, nichts offen, keine Datei angelegt", (g.zeilen, g.offen(), os.path.exists(pfad)), ([], [], False))
        c.gleich("M1 vormerken: zwei neue Zeilen", g.vormerken([("h-1", RAC), ("h-2", AOC)], S1), 2)
        c.gleich("M1 vormerken: derselbe Stand noch einmal schreibt nichts", g.vormerken([("h-1", RAC), ("h-2", AOC)], S1), 0)
        c.gleich("M1 vormerken: ein anderer Stand schreibt eine neue Zeile", g.vormerken([("h-1", RAC)], S2), 1)
        roh = open(pfad, encoding="utf-8").read().splitlines()
        c.gleich("M1 drei Zeilen, fünf Spalten in fester Reihenfolge (Zeit, Stand, Handle, Klasse, Zustand)", (len(roh), len(roh[0].split("\t")), roh[0].split("\t")[1:]), (3, 5, [S1, "h-1", RAC, "gesehen"]))
        c.wahr("M1 die Zeit ist UTC im Format JJJJ-MM-TTThh:mm:ssZ", m.ZEIT_MUSTER.fullmatch(roh[0].split("\t")[0]))
        c.gleich("M1 offen(): drei Einträge in der Reihenfolge ihres ersten Auftretens", [(z["handle"], z["klasse"], z["stand"]) for z in g.offen()], [("h-1", RAC, S1), ("h-2", AOC, S1), ("h-1", RAC, S2)])
        c.gleich("M1 erledigen(): schliesst BEIDE Stände dieses Urteils (2 Zeilen), das andere Urteil bleibt offen", (g.erledigen("h-1", RAC), [(z["handle"], z["stand"]) for z in g.offen()]), (2, [("h-2", S1)]))
        c.gleich("M1 erledigen() eines Urteils ohne offenen Eintrag schreibt nichts", g.erledigen("h-1", RAC), 0)
        c.gleich("M1 nur anhängen: die ersten drei Zeilen sind unverändert", open(pfad, encoding="utf-8").read().splitlines()[:3], roh)
        neu = m.Gedaechtnis(pfad).lesen()
        c.gleich("M1 neu gelesen: derselbe Zustand (5 Zeilen, nur h-2 offen)", (len(neu.zeilen), [(z["handle"], z["stand"]) for z in neu.offen()]), (5, [("h-2", S1)]))
        c.gleich("M1 ein erledigter Eintrag öffnet sich nie von selbst: vormerken() desselben Stands schreibt nichts, egal in welchem Zustand", g.vormerken([("h-1", RAC)], S1), 0)
        c.gleich("M1 …ein NEUER Stand öffnet einen neuen Eintrag (das Urteil ist wieder da)", (g.vormerken([("h-1", RAC)], S3), [(z["handle"], z["stand"]) for z in g.offen()]), (1, [("h-2", S1), ("h-1", S3)]))
        with open(pfad, "a", encoding="utf-8") as f:
            f.write("\n   \n")
        c.gleich("M1 Leerzeilen werden übergangen, nicht als kaputt gemeldet", len(m.Gedaechtnis(pfad).lesen().zeilen), 6)
        c.wirft("M1 vormerken() mit Handle in Grossbuchstaben → ValueError (kein Eintrag ausser der Reihe)", lambda: g.vormerken([("H-1", RAC)], S1), ValueError)
        c.wirft("M1 vormerken() mit leerer Klasse → ValueError", lambda: g.vormerken([("h-9", "")], S1), ValueError)
        c.wirft("M1 vormerken() mit Stand ohne Format → ValueError", lambda: g.vormerken([("h-9", RAC)], "gestern"), ValueError)
        c.wirft("M1 _anhaengen() mit Zustand ausserhalb der Liste → ValueError", lambda: g._anhaengen("geloescht", S1, "h-9", RAC), ValueError)
        c.wirft("M1 _anhaengen() mit Tab in der Klasse → ValueError", lambda: g._anhaengen("gesehen", S1, "h-9", "a\tb"), ValueError)
        # M2: kaputte Zeilen
        gut = "\t".join(["2026-12-08T01:00:00Z", S1, "h-1", RAC, "gesehen"])
        kaputt = os.path.join(td, "kaputt.tsv")
        for name, zeile in (("zu wenige Spalten", "\t".join(["2026-12-08T01:00:00Z", S1, "h-1", RAC])), ("zu viele Spalten", gut + "\tx"),
                            ("Zustand ausserhalb der Liste", gut.replace("gesehen", "geloescht")), ("Zeit ohne Sekunden", gut.replace("2026-12-08T01:00:00Z", "2026-12-08T01:00Z")),
                            ("Stand mit Sekunden", gut.replace(S1, "2026-12-07T13:47:00Z")), ("Handle in Grossbuchstaben", gut.replace("h-1", "H-1")), ("leeres Handle", gut.replace("\th-1\t", "\t\t")),
                            ("leere Klasse", gut.replace(RAC, "")), ("Klasse mit Leerzeichen am Rand", gut.replace(RAC, " " + RAC)), ("Zeit kein Datum", gut.replace("2026-12-08T01:00:00Z", "gestern"))):
            with open(kaputt, "w", encoding="utf-8") as f:
                f.write(gut + "\n" + zeile + "\n")
            c.wirft(f"M2 kaputte Gedächtnis-Zeile ({name}) → Verweigerung mit Zeilennummer", lambda: m.Gedaechtnis(kaputt).lesen(), V, ("Zeile 2", "Gedächtnis"))
        with open(kaputt, "w", encoding="utf-8") as f:
            f.write(gut + "\n")
        c.gleich("M2 eine heile Zeile wird gelesen", [(z["handle"], z["klasse"], z["zustand"]) for z in m.Gedaechtnis(kaputt).lesen().zeilen], [("h-1", RAC, "gesehen")])
    # M3: waehle() mit Vormerkungen
    leer = stand_mit(lambda x: (x["klassen"].pop(RAC), x["klassen"].pop(AOC), x["handles"].pop(RAC), x["handles"].pop(AOC), x["ziel_leer"].clear()))

    def eintrag(h, k, stand):
        return {"zeit": "2026-12-07T14:00:00Z", "stand": stand, "handle": h, "klasse": k, "zustand": "gesehen"}

    def vor(delta):
        return (jetzt - delta).strftime(m.STAND_FORMAT)
    plan = m.waehle(leer, jetzt, [eintrag("m-1", RAC, S1), eintrag("m-2", AOC, S1), eintrag("m-3", ILL, S1)])
    c.gleich("M3 der Stand ist leer, das Gedächtnis liefert drei Urteile mit den Tags der heutigen Tabelle", (plan["urteile"], plan["stand_urteile"], plan["gedaechtnis_urteile"]),
             ([("m-1", RAC, "google-gesperrt-adult"), ("m-2", AOC, "google-gesperrt-adult"), ("m-3", ILL, "google-gesperrt-cbd")], [], [("m-1", RAC), ("m-2", AOC), ("m-3", ILL)]))
    plan = m.waehle(echter_stand(), jetzt, [eintrag(ECHTE_HANDLES[0], RAC, S2), eintrag("m-1", RAC, S2), eintrag(ECHTE_HANDLES[0], AOC, S2)])
    c.gleich("M3 zuerst die vier des Stands, dann das Gedächtnis; dasselbe Urteil (Handle UND Klasse) nie doppelt, dasselbe Handle mit anderer Klasse ist ein eigenes Urteil",
             [(u[0], u[1]) for u in plan["urteile"]], [(h, RAC) for h in ECHTE_HANDLES[:3]] + [(ECHTE_HANDLES[3], AOC), ("m-1", RAC), (ECHTE_HANDLES[0], AOC)])
    c.gleich("M3 stand_urteile = nur die vier des Stands; gedaechtnis_urteile = nur die zwei zusätzlichen", (len(plan["stand_urteile"]), plan["gedaechtnis_urteile"]), (4, [("m-1", RAC), (ECHTE_HANDLES[0], AOC)]))
    plan = m.waehle(leer, jetzt, [eintrag("m-1", RAC, S1), eintrag("m-1", RAC, S2), eintrag("m-1", AOC, S1)])
    c.gleich("M3 dasselbe Urteil aus ZWEI früheren Ständen kommt nur einmal; dasselbe Handle mit anderer Klasse ist ein eigenes Urteil", [(u[0], u[1]) for u in plan["urteile"]], [("m-1", RAC), ("m-1", AOC)])
    ohne = m.waehle(echter_stand(), jetzt)
    c.gleich("M3 ohne Vormerkungen (Vorgabe) wie bisher: vier Urteile, nichts aus dem Gedächtnis", (len(ohne["urteile"]), ohne["gedaechtnis_urteile"], ohne["verworfen"]), (4, [], []))
    tage = datetime.timedelta
    c.aus("M3 Fenster: 13 Tage alt zählt", lambda: [u[0] for u in m.waehle(leer, jetzt, [eintrag("m-1", RAC, vor(tage(days=13)))])["urteile"]], ["m-1"])
    c.aus("M3 Fenster: genau 14 Tage alt zählt (verfallen ist erst, was DARÜBER liegt)", lambda: [u[0] for u in m.waehle(leer, jetzt, [eintrag("m-1", RAC, vor(tage(days=14)))])["urteile"]], ["m-1"])
    c.aus("M3 Fenster: 14 Tage und 1 Minute alt ist verfallen (still übergangen, kein Fehler)", lambda: m.waehle(leer, jetzt, [eintrag("m-1", RAC, vor(tage(days=14, minutes=1)))])["urteile"], [])
    c.aus("M3 Fenster: 20 Tage alt ist verfallen", lambda: m.waehle(leer, jetzt, [eintrag("m-1", RAC, vor(tage(days=20)))])["urteile"], [])
    c.aus("M3 Zukunft: 5 Minuten (Uhrenabweichung) erlaubt", lambda: [u[0] for u in m.waehle(leer, jetzt, [eintrag("m-1", RAC, vor(-tage(minutes=5)))])["urteile"]], ["m-1"])
    c.wirft("M3 Zukunft: 2 Stunden → Verweigerung (Uhr oder Datei falsch)", lambda: m.waehle(leer, jetzt, [eintrag("m-1", RAC, vor(-tage(hours=2)))]), V, ("Gedächtnis", "Zukunft"))
    plan = m.waehle(leer, jetzt, [eintrag("m-1", "Personalized advertising: Sexual interests", S1)])
    c.gleich("M3 Klasse nicht (mehr) in der Tabelle: nichts genommen, als verworfen mit Grund gemeldet", (plan["urteile"], [(h, k) for h, k, _g in plan["verworfen"]], "Tabelle" in plan["verworfen"][0][2]),
             ([], [("m-1", "Personalized advertising: Sexual interests")], True))
    c.wirft("M3 Handle im Gedächtnis ungültig → Verweigerung", lambda: m.waehle(leer, jetzt, [eintrag("Gross-1", RAC, S1)]), V, ("Gedächtnis", "Handle ungültig"))
    c.wirft("M3 Stand im Gedächtnis kein Zeitpunkt → Verweigerung", lambda: m.waehle(leer, jetzt, [eintrag("m-1", RAC, "2026-13-45T25:61Z")]), V, ("Gedächtnis", "Zeitpunkt"))
    c.aus("M3 Deckel: 30 Urteile nur aus dem Gedächtnis erlaubt", lambda: len(m.waehle(leer, jetzt, [eintrag(f"m-{i}", RAC, S1) for i in range(30)])["urteile"]), 30)
    c.wirft("M3 Deckel: 31 Urteile aus dem Gedächtnis → verweigert (Massenereignis)", lambda: m.waehle(leer, jetzt, [eintrag(f"m-{i}", RAC, S1) for i in range(31)]), V, ("Deckel 30",))
    c.aus("M3 Deckel gilt für Stand UND Gedächtnis zusammen: 4 + 26 = 30 erlaubt", lambda: len(m.waehle(echter_stand(), jetzt, [eintrag(f"m-{i}", RAC, S1) for i in range(26)])["urteile"]), 30)
    c.wirft("M3 …4 + 27 = 31 → verweigert", lambda: m.waehle(echter_stand(), jetzt, [eintrag(f"m-{i}", RAC, S1) for i in range(27)]), V, ("Deckel 30",))
    c.wirft("M3 ein unvollständiger Stand verweigert auch mit offenen Vormerkungen (die Tore des Stands gelten zuerst)",
            lambda: m.waehle(stand_mit(lambda x: x.update({"vollstaendig": False})), jetzt, [eintrag("m-1", RAC, S1)]), V, ("unvollständig",))
    c.wirft("M3 ein zu alter Stand verweigert auch mit offenen Vormerkungen", lambda: m.waehle(stand_mit(lambda x: x.update({"stand": "2026-12-05T13:47Z"})), jetzt, [eintrag("m-1", RAC, S1)]), V, ("älter als 36 h",))
    # M4: Ende zu Ende auf Funktionsebene — der Stand wird überschrieben, bevor ein Lauf die Urteile taggen konnte
    g = m.Gedaechtnis(None)
    plan = m.waehle(echter_stand(), jetzt)
    g.vormerken(plan["stand_urteile"], plan["stand"])        # Lauf 1 sieht die vier Urteile und merkt sie vor … und scheitert dann vor dem Taggen (z. B. Shopify nicht erreichbar)
    jetzt2 = jetzt + datetime.timedelta(hours=13)
    leer2 = stand_mit(lambda x: (x["klassen"].pop(RAC), x["klassen"].pop(AOC), x["handles"].pop(RAC), x["handles"].pop(AOC), x["ziel_leer"].clear(), x.update({"stand": "2026-12-08T13:47Z"})))
    plan2 = m.waehle(leer2, jetzt2, g.offen())
    c.gleich("M4 der überschriebene Stand kennt die vier nicht mehr, das Gedächtnis schon: vier Urteile (alle aus dem Gedächtnis)", ([u[0] for u in plan2["urteile"]], plan2["stand_urteile"], len(plan2["gedaechtnis_urteile"])), (ECHTE_HANDLES, [], 4))
    shop, led = AttrappeShop(m, vier_produkte()), m.Ledger(None)
    erg = m.ablauf(plan2["urteile"], shop, led, scharf=True, ausgabe=keine, gedaechtnis=g)
    c.gleich("M4 alle vier getaggt (zwei live bestätigt, zwei nicht prüfbar) und die Vormerkungen erledigt", (erg["taggen"], erg["bestaetigt"], erg["nicht_pruefbar"], g.offen()), (4, 2, 2, []))
    c.gleich("M4 der nächste Lauf mit demselben leeren Stand: keine Urteile mehr (erledigt ist erledigt)", m.waehle(leer2, jetzt2, g.offen())["urteile"], [])
    # M4b: jeder Ausgang, der das Urteil ERLEDIGT, schliesst die Vormerkung; ein Fehler lässt sie offen; der Trockenlauf schliesst nichts
    urteile = plan["urteile"]

    def frisch():
        gg = m.Gedaechtnis(None)
        gg.vormerken(plan["stand_urteile"], plan["stand"])
        return gg
    prod_gemischt = vier_produkte(meldungen=[[], [], [], [LIVE_MELDUNG[AOC]]])     # 0: Meldung weg (im Kanal); 1: Tag schon da; 2: Produkt fehlt; 3: wird getaggt
    prod_gemischt[1]["tags"].append("google-gesperrt-adult")
    del prod_gemischt[2]
    gg = frisch()
    erg = m.ablauf(urteile, AttrappeShop(m, prod_gemischt), m.Ledger(None), scharf=True, ausgabe=keine, gedaechtnis=gg)
    c.gleich("M4b scharf: Meldung weg / schon getaggt / Produkt fehlt / getaggt → alle vier Vormerkungen erledigt", (erg["weg"], erg["schon"], erg["fehlt"], erg["taggen"], gg.offen()), (1, 1, 1, 1, []))
    gg = frisch()
    erg = m.ablauf(urteile, AttrappeShop(m, vier_produkte(), vergisst=True), m.Ledger(None), scharf=True, ausgabe=keine, gedaechtnis=gg)
    c.gleich("M4b Rücklesen negativ: die Vormerkungen bleiben OFFEN (der nächste Lauf versucht es wieder)", (len(erg["fehler"]), len(gg.offen())), (4, 4))
    gg = frisch()
    zeilen_vorher = len(gg.zeilen)
    m.ablauf(urteile, AttrappeShop(m, prod_gemischt), m.Ledger(None), scharf=False, ausgabe=keine, gedaechtnis=gg)
    c.gleich("M4b Trockenlauf (scharf=False) schliesst nichts, schreibt nichts ins Gedächtnis", (len(gg.zeilen), len(gg.offen())), (zeilen_vorher, 4))
    # M5: Rückweg und Gedächtnis — ein zurückgenommenes Tag wird nicht vom Gedächtnis zurückgeholt
    gr, led, shop = m.Gedaechtnis(None), m.Ledger(None), AttrappeShop(m, vier_produkte()[:1])
    m.ablauf(urteile[:1], shop, led, scharf=True, ausgabe=keine)
    gr.vormerken([(ECHTE_HANDLES[0], RAC), (ECHTE_HANDLES[0], ILL)], S1)            # zwei offene Vormerkungen am selben Handle: eine auf das Tag adult, eine auf das Tag cbd
    n_vorher = len(gr.zeilen)
    m.zurueck_lauf(led, shop, scharf=False, ausgabe=keine, gedaechtnis=gr)
    c.gleich("M5 Rückweg ohne scharf schliesst nichts", (len(gr.zeilen), len(gr.offen())), (n_vorher, 2))
    m.zurueck_lauf(led, shop, scharf=True, ausgabe=keine, gedaechtnis=gr)
    c.gleich("M5 Rückweg scharf: die Vormerkung dieses TAGS (adult) ist erledigt, die für ein anderes Tag (cbd) bleibt offen", [(z["handle"], z["klasse"]) for z in gr.offen()], [(ECHTE_HANDLES[0], ILL)])
    plan5 = m.waehle(leer, jetzt, gr.offen())
    c.gleich("M5 …und das zurückgenommene Tag kommt nicht über das Gedächtnis zurück (nur das cbd-Urteil bliebe)", [(u[0], u[1]) for u in plan5["urteile"]], [(ECHTE_HANDLES[0], ILL)])
    for name, aendere in (("Tag von Hand schon entfernt", lambda s: s.p[ECHTE_HANDLES[0]]["tags"].remove("google-gesperrt-adult")), ("Produkt fehlt", lambda s: s.p.pop(ECHTE_HANDLES[0]))):
        g6, led6, shop6 = m.Gedaechtnis(None), m.Ledger(None), AttrappeShop(m, vier_produkte()[:1])
        m.ablauf(urteile[:1], shop6, led6, scharf=True, ausgabe=keine)
        g6.vormerken([(ECHTE_HANDLES[0], RAC)], S1)
        aendere(shop6)
        m.zurueck_lauf(led6, shop6, scharf=False, ausgabe=keine, gedaechtnis=g6)
        c.gleich(f"M5 Rückweg ohne scharf, {name}: die Vormerkung bleibt offen (der Trockenlauf schliesst nichts)", len(g6.offen()), 1)
        m.zurueck_lauf(led6, shop6, scharf=True, ausgabe=keine, gedaechtnis=g6)
        c.gleich(f"M5 Rückweg scharf, {name}: die Vormerkung ist erledigt", g6.offen(), [])
    return None


def gruppe_aufrufe(m, c):
    """main() des echten Moduls gegen eine Attrappe: Reihenfolge der Ausgabe, Exit-Codes, letzte Zeile, kein Schreiben im Trockenlauf."""
    with wegwerf_verzeichnis() as td:
        stand_pfad, ledger_pfad, gedaechtnis_pfad = os.path.join(td, "stand.json"), os.path.join(td, "ledger.tsv"), os.path.join(td, "gedaechtnis.tsv")
        with open(stand_pfad, "w", encoding="utf-8") as f:
            json.dump(echter_stand(), f)

        def lauf(argv, scharf, shop, stand_datei=stand_pfad, ged=None):
            puffer = io.StringIO()
            alt = os.environ.get("SCHARF")
            if scharf:
                os.environ["SCHARF"] = "1"
            else:
                os.environ.pop("SCHARF", None)
            try:
                with patcht(m, STAND_PFAD=stand_datei, LEDGER_PFAD=ledger_pfad, GEDAECHTNIS_PFAD=ged or gedaechtnis_pfad, neuer_shop=lambda: shop, jetzt_utc=lambda: JETZT_T), \
                        contextlib.redirect_stdout(puffer):
                    rc = m.main(argv)
            finally:
                os.environ.pop("SCHARF", None)
                if alt is not None:
                    os.environ["SCHARF"] = alt
            return rc, puffer.getvalue().rstrip("\n").splitlines()
        leer = stand_mit(lambda x: (x["klassen"].pop("Restricted adult content"), x["klassen"].pop("Adult-oriented content"), x["handles"].pop("Restricted adult content"),
                                    x["handles"].pop("Adult-oriented content"), x["ziel_leer"].clear()))
        pfad0 = os.path.join(td, "leer.json")
        with open(pfad0, "w", encoding="utf-8") as f:
            json.dump(leer, f)
        shop = AttrappeShop(m, vier_produkte())
        rc, z = lauf([], True, shop, stand_datei=pfad0)
        c.gleich("N0 keine Urteile: Exit 0, nichts gelesen, nichts geschrieben, kein Ledger, kein Gedächtnis angelegt", (rc, shop.lese, shop.schreib, os.path.exists(ledger_pfad), os.path.exists(gedaechtnis_pfad)),
                 (0, [], [], False, False))
        c.gleich("N0 keine Urteile: Schlusszeile mit Nullen", z[-1], "GOOGLE-URTEILE: 0 Urteile ohne Ziel · 0 getaggt · 0 schon getaggt · 0 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z"
                 " · live bestätigt 0 · nicht prüfbar 0 · Meldung weg 0 · aus dem Gedächtnis 0")
        shop = AttrappeShop(m, vier_produkte())
        rc, z = lauf([], False, shop)
        c.gleich("N1 Trockenlauf: Exit 0, nichts geschrieben, weder Ledger noch Gedächtnis angelegt", (rc, shop.schreib, os.path.exists(ledger_pfad), os.path.exists(gedaechtnis_pfad)), (0, [], False, False))
        c.gleich("N1 Trockenlauf: die LETZTE Zeile ist die Schlusszeile im festen Format",
                 z[-1], "GOOGLE-URTEILE: 4 Urteile ohne Ziel · 4 würde taggen · 0 schon getaggt · 2 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z"
                 " · live bestätigt 2 · nicht prüfbar 2 · Meldung weg 0 · aus dem Gedächtnis 0")
        c.wahr("N1 Trockenlauf: Kopfzeile nennt TROCKENLAUF und das Alter des Stands", z[0].startswith("GOOGLE-URTEILE · TROCKENLAUF") and "11.2 h alt" in z[0])
        c.wahr("N1 Trockenlauf: nur die Schlusszeile beginnt mit «GOOGLE-URTEILE: »", sum(1 for x in z if x.startswith("GOOGLE-URTEILE: ")) == 1)
        shop = AttrappeShop(m, vier_produkte())
        rc, z = lauf([], True, shop)
        c.gleich("N2 scharf: Exit 0, vier tagsAdd, Ledger mit vier Zeilen", (rc, len(shop.schreib), len(open(ledger_pfad, encoding="utf-8").read().splitlines())), (0, 4, 4))
        c.gleich("N2 scharf: Schlusszeile «4 getaggt»", z[-1], "GOOGLE-URTEILE: 4 Urteile ohne Ziel · 4 getaggt · 0 schon getaggt · 2 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z"
                 " · live bestätigt 2 · nicht prüfbar 2 · Meldung weg 0 · aus dem Gedächtnis 0")
        ged = m.Gedaechtnis(gedaechtnis_pfad).lesen()
        c.gleich("N2 scharf: das Gedächtnis hat vier «gesehen» und vier «erledigt» (alles erledigt, nichts offen)", (sorted(z2["zustand"] for z2 in ged.zeilen), ged.offen()), (["erledigt"] * 4 + ["gesehen"] * 4, []))
        c.gleich("N2 scharf: das Gedächtnis trägt den Stand des Laufs und die vier Handles", sorted({(z2["stand"], z2["handle"]) for z2 in ged.zeilen}), sorted(("2026-12-07T13:47Z", h) for h in ECHTE_HANDLES))
        rc, z = lauf([], True, shop)
        c.gleich("N3 zweiter scharfer Lauf: Exit 0, nichts erneut geschrieben, Ledger unverändert", (rc, len(shop.schreib), len(open(ledger_pfad, encoding="utf-8").read().splitlines())), (0, 4, 4))
        c.gleich("N3 zweiter Lauf: «4 schon getaggt»", z[-1], "GOOGLE-URTEILE: 4 Urteile ohne Ziel · 0 getaggt · 4 schon getaggt · 2 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z"
                 " · live bestätigt 2 · nicht prüfbar 2 · Meldung weg 0 · aus dem Gedächtnis 0")
        c.gleich("N3 zweiter Lauf: das Gedächtnis wächst nicht (derselbe Stand ist schon eingetragen)", len(open(gedaechtnis_pfad, encoding="utf-8").read().splitlines()), 8)
        vorher = (open(ledger_pfad, "rb").read(), open(gedaechtnis_pfad, "rb").read())
        rc, z = lauf(["--zurueck"], False, shop)
        c.gleich("N4 Rückweg ohne SCHARF: Trockenlauf (Exit 0, keine neue Schreibabfrage)", (rc, len(shop.schreib)), (0, 4))
        c.gleich("N4 Rückweg ohne SCHARF: Ledger und Gedächtnis Byte für Byte unverändert", (open(ledger_pfad, "rb").read(), open(gedaechtnis_pfad, "rb").read()), vorher)
        c.wahr("N4 Rückweg: eigene Schlusszeile", z[-1].startswith("GOOGLE-URTEILE-ZURUECK: 4 eigene Tags laut Ledger · 4 würde entfernen"))
        rc, z = lauf(["--zurueck"], True, shop)
        c.gleich("N5 Rückweg scharf: Exit 0, vier tagsRemove", (rc, [s[0] for s in shop.schreib].count("tagsRemove")), (0, 4))
        c.wahr("N5 Rückweg: Schlusszeile «4 entfernt»", z[-1].startswith("GOOGLE-URTEILE-ZURUECK: 4 eigene Tags laut Ledger · 4 entfernt"))
        # N5b: der Rückweg OHNE SCHARF in allen drei Zweigen (würde entfernen / Tag schon weg / Produkt fehlt): Ledger und Gedächtnis bleiben Byte für Byte, keine Schreibabfrage
        with open(ledger_pfad, "w", encoding="utf-8") as f:
            for i in range(3):
                f.write("\t".join(["2026-12-08T01:00:00Z", ECHTE_HANDLES[i], f"gid://shopify/Product/{100 + i}", "Restricted adult content", "google-gesperrt-adult", "getaggt", "0"]) + "\n")
        drei = vier_produkte()[:2]
        drei[0]["tags"].append("google-gesperrt-adult")      # 0: Tag da → würde entfernen; 1: Tag schon weg; 2: Produkt fehlt
        shop = AttrappeShop(m, drei)
        vorher = (open(ledger_pfad, "rb").read(), open(gedaechtnis_pfad, "rb").read())
        rc, z = lauf(["--zurueck"], False, shop)
        c.gleich("N5b Rückweg ohne SCHARF (drei Zweige): Exit 0, keine Schreibabfrage, Ledger und Gedächtnis unverändert", (rc, shop.schreib, (open(ledger_pfad, "rb").read(), open(gedaechtnis_pfad, "rb").read())), (0, [], vorher))
        c.gleich("N5b Rückweg ohne SCHARF: die Schlusszeile zählt 1 würde entfernen · 1 schon weg · 1 Produkt fehlt", z[-1],
                 "GOOGLE-URTEILE-ZURUECK: 3 eigene Tags laut Ledger · 1 würde entfernen · 1 schon weg · 1 Produkt fehlt · 0 Fehler")
        ged_n5 = m.Gedaechtnis(gedaechtnis_pfad).lesen()
        ged_n5.vormerken([(ECHTE_HANDLES[0], "Restricted adult content")], "2026-12-06T13:47Z")      # eine OFFENE Vormerkung für das Tag, das der Rückweg gleich entfernt
        c.gleich("N5c vor dem scharfen Rückweg ist eine Vormerkung offen", len(m.Gedaechtnis(gedaechtnis_pfad).lesen().offen()), 1)
        rc, z = lauf(["--zurueck"], True, shop)
        c.gleich("N5b Rückweg scharf (drei Zweige): Exit 0, genau EIN tagsRemove, drei neue Ledger-Zeilen (zurueck, zurueck, fehlt)",
                 (rc, [s[0] for s in shop.schreib], [x.split("\t")[5] for x in open(ledger_pfad, encoding="utf-8").read().splitlines()[3:]]), (0, ["tagsRemove"], ["zurueck", "zurueck", "fehlt"]))
        c.gleich("N5c der scharfe Rückweg schliesst die offene Vormerkung (das Gedächtnis holt das zurückgenommene Tag nicht zurück)", len(m.Gedaechtnis(gedaechtnis_pfad).lesen().offen()), 0)
        # Verweigerungen: Exit 3, letzte Zeile = Grund, NICHTS geschrieben
        shop = AttrappeShop(m, vier_produkte())
        rc, z = lauf([], True, shop, stand_datei=os.path.join(td, "fehlt.json"))
        c.gleich("N6 Stand-Datei fehlt: Exit 3, nichts geschrieben", (rc, shop.schreib, shop.lese), (3, [], []))
        c.wahr("N6 die letzte Zeile nennt den Grund und beginnt mit ⛔", z[-1].startswith("⛔ GOOGLE-URTEILE VERWEIGERT: Stand-Datei fehlt") and not z[-1].startswith("GOOGLE-URTEILE: "))
        alt_stand = stand_mit(lambda s: s.update({"vollstaendig": False}))
        pfad2 = os.path.join(td, "teil.json")
        with open(pfad2, "w", encoding="utf-8") as f:
            json.dump(alt_stand, f)
        rc, z = lauf([], True, shop, stand_datei=pfad2)
        c.gleich("N7 Stand unvollständig: Exit 3, nichts gelesen, nichts geschrieben", (rc, shop.schreib, shop.lese), (3, [], []))
        with open(ledger_pfad, "a", encoding="utf-8") as f:
            f.write("kaputte zeile\n")
        rc, z = lauf([], True, AttrappeShop(m, vier_produkte()))
        c.wahr("N8 Ledger kaputt (scharf): Exit 3 mit Zeilennummer", rc == 3 and "unlesbar" in z[-1])
        rc, z = lauf(["--nonsens"], False, shop)
        c.wahr("N9 unbekannte Aufrufform: Exit 3 mit Hilfe", rc == 3 and "erlaubt" in z[-1])
        # Rücklesen negativ → Exit 2, Schlusszeile bleibt die letzte Zeile
        os.remove(ledger_pfad)
        os.remove(gedaechtnis_pfad)
        rc, z = lauf([], True, AttrappeShop(m, vier_produkte(), vergisst=True))
        c.wahr("N10 Rücklesen negativ: Exit 2, die letzte Zeile ist trotzdem die Schlusszeile, davor steht das Handle",
               rc == 2 and z[-1].startswith("GOOGLE-URTEILE: 4 Urteile ohne Ziel · 0 getaggt") and any("RÜCKLESEN NEGATIV" in x and ECHTE_HANDLES[0] in x for x in z))
        ged = m.Gedaechtnis(gedaechtnis_pfad).lesen()
        c.gleich("N10 Rücklesen negativ: die vier Vormerkungen bleiben OFFEN (nichts erledigt), der nächste Lauf versucht es wieder", ([z2["zustand"] for z2 in ged.zeilen], len(ged.offen())), (["gesehen"] * 4, 4))
        # kein Token: das ECHTE neuer_shop() verweigert (Exit 3), bevor irgendetwas gelesen oder geschrieben wird
        for scharf_, name in ((False, "Trockenlauf"), (True, "scharf")):
            alt_env = os.environ.pop("SHOPIFY_ADMIN_TOKEN", None)
            alt_scharf = os.environ.get("SCHARF")
            ged13, led13 = os.path.join(td, f"ged-n13-{name}.tsv"), os.path.join(td, f"led-n13-{name}.tsv")
            if scharf_:
                os.environ["SCHARF"] = "1"
            else:
                os.environ.pop("SCHARF", None)
            try:
                puffer = io.StringIO()
                with patcht(m, STAND_PFAD=stand_pfad, LEDGER_PFAD=led13, GEDAECHTNIS_PFAD=ged13, TOKEN_DATEI=os.path.join(td, "kein-token.txt"),
                            jetzt_utc=lambda: JETZT_T), contextlib.redirect_stdout(puffer):
                    rc = m.main([])
            finally:
                os.environ.pop("SCHARF", None)
                if alt_scharf is not None:
                    os.environ["SCHARF"] = alt_scharf
                if alt_env is not None:
                    os.environ["SHOPIFY_ADMIN_TOKEN"] = alt_env
            zeilen = puffer.getvalue().rstrip("\n").splitlines()
            c.gleich(f"N13 kein Token ({name}): Exit 3, genau eine Zeile (der Grund), kein Shopify-Zugriff", (rc, len(zeilen), zeilen[-1].startswith("⛔ GOOGLE-URTEILE VERWEIGERT: kein Shop-Token")), (3, 1, True))
            c.gleich(f"N13 kein Token ({name}): weder Ledger noch Gedächtnis angelegt (verweigert VOR dem Vormerken)", (os.path.exists(led13), os.path.exists(ged13)), (False, False))
        # Tabellenklasse mit benannten Zielen: Info-Zeile, nichts genommen, Exit 0
        benannt = stand_mit(lambda x: x["ziel_leer"].pop("Restricted adult content"))
        pfad4 = os.path.join(td, "benannt.json")
        with open(pfad4, "w", encoding="utf-8") as f:
            json.dump(benannt, f)
        shop = AttrappeShop(m, vier_produkte())
        rc, z = lauf([], False, shop, stand_datei=pfad4, ged=os.path.join(td, "ged-n14-gibt-es-nicht.tsv"))
        c.gleich("N14 Meldungen mit benannten Zielen: Exit 0, nur das «Adult-oriented»-Urteil, Info-Zeile statt Urteil", (rc, shop.lese, any(x.lstrip().startswith("Info: «Restricted adult content» 3 Meldung(en)") for x in z)),
                 (0, [ECHTE_HANDLES[3]], True))
        # Shopify beim Lesen nicht erreichbar → Exit 3 vor jedem Schreiben
        class Taub(AttrappeShop):
            def lies_handle(self, handle):
                raise m.ShopFehler("Probe: Verbindung abgelehnt")
        taub = Taub(m, vier_produkte())
        os.remove(gedaechtnis_pfad)
        rc, z = lauf([], True, taub)
        c.gleich("N11 Shopify beim Lesen nicht erreichbar: Exit 3 mit Grund, kein Schreiben", (rc, taub.schreib, "Probe: Verbindung abgelehnt" in z[-1]), (3, [], True))
        ged = m.Gedaechtnis(gedaechtnis_pfad).lesen()
        c.gleich("N11 …aber die Urteile sind VORGEMERKT (Write-ahead: ein inzwischen überschriebener Stand verliert sie nicht), offen, nichts im Ledger", (len(ged.offen()), os.path.exists(ledger_pfad)), (4, False))
        # unzugeordnete Klasse → in der Schlusszeile, ⚠️-Zeile davor, kein Schreiben dafür
        s = stand_mit(lambda x: (x["klassen"].update({"Guns and Parts": 3}), x["handles"].update({"Guns and Parts": ["g-1", "g-2", "g-3"]}), x["ziel_leer"].update({"Guns and Parts": 3})))
        pfad3 = os.path.join(td, "unbekannt.json")
        with open(pfad3, "w", encoding="utf-8") as f:
            json.dump(s, f)
        shop = AttrappeShop(m, vier_produkte())
        rc, z = lauf([], False, shop, stand_datei=pfad3)
        c.gleich("N12 unbekannte Klasse: Exit 0, Zahl in der Schlusszeile, Namen in einer ⚠️-Zeile, nichts dafür geschrieben/gelesen", (rc, z[-1].split(" · ")[4], any(x.lstrip().startswith("⚠️ UNZUGEORDNET «Guns and Parts»") for x in z), "g-1" in shop.lese),
                 (0, "1 unzugeordnet", True, False))
        # Gedächtnis kaputt → Exit 3 (mit und ohne SCHARF), nichts geschrieben, nichts gelesen
        kaputt = os.path.join(td, "ged-kaputt.tsv")
        with open(kaputt, "w", encoding="utf-8") as f:
            f.write("kaputte zeile\n")
        for scharf_, name in ((False, "Trockenlauf"), (True, "scharf")):
            shop = AttrappeShop(m, vier_produkte())
            rc, z = lauf([], scharf_, shop, ged=kaputt)
            c.gleich(f"N15 Gedächtnis kaputt ({name}): Exit 3 mit Zeilennummer, nichts gelesen, nichts geschrieben", (rc, "Gedächtnis" in z[-1] and "Zeile 1 unlesbar" in z[-1], shop.lese, shop.schreib), (3, True, [], []))
        shop = AttrappeShop(m, vier_produkte())
        rc, z = lauf(["--zurueck"], False, shop, ged=kaputt)
        c.gleich("N15 Gedächtnis kaputt (Rückweg): Exit 3 mit Zeilennummer, nichts gelesen, nichts geschrieben", (rc, "Gedächtnis" in z[-1] and "Zeile 1 unlesbar" in z[-1], shop.lese, shop.schreib), (3, True, [], []))
        # Der Stand wurde inzwischen überschrieben (leer), das Gedächtnis kennt zwei offene Urteile aus dem Vortag → sie werden trotzdem bearbeitet
        ged_pfad = os.path.join(td, "ged-vortag.tsv")
        with open(ged_pfad, "w", encoding="utf-8") as f:
            for h, k in ((ECHTE_HANDLES[1], "Restricted adult content"), (ECHTE_HANDLES[2], "Restricted adult content")):
                f.write("\t".join(["2026-12-07T13:50:00Z", "2026-12-07T13:47Z", h, k, "gesehen"]) + "\n")
        if True:
            shop = AttrappeShop(m, vier_produkte())
            rc, z = lauf([], False, shop, stand_datei=pfad0, ged=ged_pfad)
            c.gleich("N16 Trockenlauf mit überschriebenem Stand: die zwei Vormerkungen kommen aus dem Gedächtnis, Schlusszeile nennt sie, nichts geschrieben",
                     (rc, z[-1], shop.schreib, len(open(ged_pfad, encoding="utf-8").read().splitlines())),
                     (0, "GOOGLE-URTEILE: 2 Urteile ohne Ziel · 2 würde taggen · 0 schon getaggt · 0 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z"
                         " · live bestätigt 0 · nicht prüfbar 2 · Meldung weg 0 · aus dem Gedächtnis 2", [], 2))
            c.wahr("N16 die Ausgabe sagt, dass die Urteile aus früheren Ständen stammen und nennt die Handles", any(x.lstrip().startswith("Gedächtnis: 2 Urteil(e) aus früheren Ständen") and ECHTE_HANDLES[1] in x for x in z))
            shop = AttrappeShop(m, vier_produkte())
            rc, z = lauf([], True, shop, stand_datei=pfad0, ged=ged_pfad)
            c.gleich("N16 scharf: beide werden getaggt (Exit 0), die Vormerkungen sind danach erledigt", (rc, [s[1] for s in shop.schreib], len(m.Gedaechtnis(ged_pfad).lesen().offen())),
                     (0, ["gid://shopify/Product/101", "gid://shopify/Product/102"], 0))


def gruppe_verdrahtung(m, c):
    """Die Verdrahtung steht noch (nur das echte Modul): Aufseher-Block (Takt, Aufruf, touch VOR dem Lauf, Schlusszeile ins Tick-Protokoll), Syntax der Datei, Registrierung der Tagesprüfung."""
    import subprocess
    repo = m.repo_wurzel()
    pfad = os.path.join(repo, "automation", "fixer_keepalive.sh")
    quelle = open(pfad, encoding="utf-8").read()
    zeilen = quelle.split("\n")
    anf = [i for i, z in enumerate(zeilen) if z.startswith("  GUL=/tmp/google_urteil_tags.log")]
    c.gleich("V1 der Block steht genau einmal im Aufseher", len(anf), 1)
    if len(anf) == 1:
        ende = next(i for i in range(anf[0], len(zeilen)) if zeilen[i] == "  fi")
        block = "\n".join(zeilen[anf[0]:ende + 1])
        aufruf = '( cd "$REPO" && SCHARF=1 timeout 300 python3 automation/google_urteil_tags.py >> "$GUL" 2>&1 )'
        c.wahr("V2 der Aufruf: SCHARF=1, timeout 300, Log mit >> (nie >)", aufruf in block)
        c.wahr("V2 Takt: wenn das Log älter als 21600 s ist ...", '-gt 21600' in block)
        c.wahr("V2 ... ODER sofort, wenn die Wache einen neueren Stand geschrieben hat als das Log des letzten Laufs (Stand-Datei -nt Log)",
               'GUSTAND="$REPO/dropship/_google_feedback_stand.json"' in block and '[ "$GUSTAND" -nt "$GUL" ]' in block and '|| [ "$GUSTAND" -nt "$GUL" ]' in block)
        c.wahr("V2 touch VOR dem Lauf (kein Doppelstart)", 'touch "$GUL"' in block and block.index('touch "$GUL"') < block.index(aufruf))
        c.wahr("V2 die Schlusszeile kommt in den Tick-Bericht, Exit ≠ 0 / fehlende Schlusszeile / unzugeordnet als ⚠️-Zeile",
               'echo "$GUZ"' in block and "Lauf endete mit Exit" in block and " · 0 unzugeordnet · " in block)
        c.wahr("V2 ein fehlendes Skript meldet fehlt() einmal, statt den Aufseher abzubrechen", 'if ! fehlt "$REPO/automation/google_urteil_tags.py"; then' in block)
        a_gbr = quelle.index("GBR=/tmp/google_bild_ruecklese.log")
        a_block = quelle.index("  GUL=/tmp/google_urteil_tags.log")
        a_jury = quelle.index("# ── Jury-Kontingent")
        c.wahr("V3 der Block steht direkt NACH dem GOOGLE-BILDTAUSCH-Block und vor dem Jury-Kontingent", a_gbr < a_block < a_jury)
    rc = subprocess.run(["bash", "-n", pfad], capture_output=True, text=True, timeout=60)
    c.gleich("V4 bash -n automation/fixer_keepalive.sh", (rc.returncode, rc.stderr.strip()[:200]), (0, ""))
    reg = open(os.path.join(repo, "tools", "taegliche_pruefungen.py"), encoding="utf-8").read()
    c.wahr("V5 die Tagesprüfung GOOGLE-URTEILE-TEST ist in tools/taegliche_pruefungen.py registriert (genau einmal)",
           reg.count('("GOOGLE-URTEILE-TEST", ["python3", "automation/google_urteil_tags.py", "--selbsttest"], "exit", "--selbsttest")') == 1)
    if len(anf) == 1:
        # V6: der Block steht auf der Ebene der Aufseher-Schleife, also bei JEDEM Tick im Weg. Alles vor dem Block plus «done» muss gültiges bash sein; stünde der Block in einem
        # offenen if/for/case (nur zu bestimmten Zeiten erreichbar), wäre das «done» ein Syntaxfehler. Gegenprobe: mit einem offenen «if» davor muss bash -n scheitern.
        vorher = zeilen[:anf[0]]
        ok = subprocess.run(["bash", "-n"], input="\n".join(vorher) + "\ndone\n", capture_output=True, text=True, timeout=60)
        schief = subprocess.run(["bash", "-n"], input="\n".join(vorher + ["if true; then"]) + "\ndone\n", capture_output=True, text=True, timeout=60)
        c.gleich("V6 der Block steht auf der Schleifenebene des Aufsehers (davor + «done» ist gültiges bash)", (ok.returncode, ok.stderr.strip()[:160]), (0, ""))
        c.wahr("V6 Gegenprobe: mit einem offenen «if» vor dem Block scheitert dieselbe Prüfung (sie ist nicht blind)", schief.returncode != 0)
    # V8: keine Zugangsdaten-Attrappe als zusammenhängendes Literal (GitHub Push Protection blockte am 08.12.2026 einen Push wegen zweier Attrappen im Vorgänger-Selbsttest).
    # Die Muster sind aus Teilen gebaut, damit weder dieser Quelltext noch die Doku selbst trifft.
    zugang = re.compile("shp" + r"(?:at|ss|ca|pa)_[0-9a-fA-F]{32}|(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{20,}|(?<![A-Za-z0-9])gsk_[A-Za-z0-9]{20,}|AI" + r"za[0-9A-Za-z_-]{30,}")
    doku = os.path.join(repo, "dropship", "GOOGLE-URTEILE-0812.md")
    c.wahr("V8 die Doku dropship/GOOGLE-URTEILE-0812.md liegt im Repo", os.path.isfile(doku))
    doku_text = open(doku, encoding="utf-8").read() if os.path.isfile(doku) else ""
    c.wahr("V9 die Doku nennt die Schlusszeile samt Live-Feldern, die Lagen, das Gedächtnis und die Zeitkritik (Doku und Code laufen nicht auseinander)",
           all(t in doku_text for t in ("live bestätigt <a> · nicht prüfbar <b> · Meldung weg <w> · aus dem Gedächtnis <g>", "## Live-Prüfung vor dem Taggen", "## Gedächtnis", "_google_urteile_gesehen.tsv",
                                        "Zeitkritik", "GEDAECHTNIS_TAGE", "LÄNGER")))
    c.wahr("V9 die Doku nennt die Dauer des Gedächtnisses so, wie der Code sie hat", f"bis {m.GEDAECHTNIS_TAGE} Tage" in doku_text)
    for name, text in (("Skript", open(os.path.abspath(__file__), encoding="utf-8").read()),
                       ("Doku", open(doku, encoding="utf-8").read() if os.path.isfile(doku) else ""),
                       ("Aufseher-Block", "\n".join(zeilen[anf[0]:ende + 1]) if len(anf) == 1 else "")):
        c.gleich(f"V8 {name}: kein Zugangsdaten-Muster (shop-/sk-/gsk-/AIza-Form) als zusammenhängendes Literal", zugang.findall(text), [])


def gruppe_kette(m, c):
    """Die ganze Kette Ende zu Ende über ECHTES HTTP (Loopback, kein Shopify; nur das echte Modul): main() → echte Hülle Shop → gql() → _post() → lokaler Attrappen-Server.
    Belegt, was die Teilproben nur einzeln zeigen: erst ALLE Handles lesen, dann schreiben; genau ein tagsAdd je Produkt mit genau dem einen Tag; Token-Kopfzeile; Rücklesen aus der
    Antwort; Ledger; Exit 0 — und der Trockenlauf schickt nur Leseanfragen. Schlafen ist abgeschaltet (FalscheZeit), damit ein Fehler den Test nicht in Wartezeiten zieht."""
    srv, gesehen, antworten = http_server()
    try:
        kette_proben(m, c, srv, gesehen, antworten)
    finally:
        gesehen[:] = []    # der Server ist für den ganzen Selbsttest EINER: gruppe_http setzt eine leere Antwortschlange voraus, auch wenn diese Gruppe mittendrin abstürzt
        antworten[:] = []


def kette_proben(m, c, srv, gesehen, antworten):
    token = "probe-token-0123456789abcdef"
    url = f"http://127.0.0.1:{srv.server_address[1]}/admin/api/2026-01/graphql.json"

    def feedback(meldungen):
        return None if not meldungen else {"details": [{"app": {"title": "Shop"}, "messages": [{"message": "Dieses Produkt ist in Shop nicht auffindbar"}]},
                                                       {"app": {"title": "Google & YouTube"}, "messages": [{"message": t} for t in meldungen]}]}

    def produkt(i, tags, meldungen=None):
        """meldungen=None: die Standard-Lage (Shaper und Porenreiniger im Kanal MIT Meldung, die zwei anderen ausserhalb: feedback null); sonst die gegebenen Meldungen. Nur die LESE-Abfrage fragt feedback ab."""
        p = {"id": f"gid://shopify/Product/{100 + i}", "handle": ECHTE_HANDLES[i], "status": "ACTIVE", "tags": tags, "publishedOnPublication": i in (0, 3)}
        p["feedback"] = feedback(LIVE_STANDARD[i] if meldungen is None else meldungen)
        return p

    def ok(daten):
        return (200, json.dumps({"data": daten}))
    lesen = [ok({"productByHandle": produkt(i, ["dropship"])}) for i in range(4)]
    schreiben = []
    for i in range(4):
        schreiben.append(ok({"tagsAdd": {"node": {"id": f"gid://shopify/Product/{100 + i}"}, "userErrors": []}}))
        rueck = produkt(i, ["dropship", "google-gesperrt-adult"])
        del rueck["feedback"]     # das Rücklesen nach dem Schreiben fragt kein feedback ab (Q_LESEN_ID)
        schreiben.append(ok({"product": rueck}))
    schluss = "GOOGLE-URTEILE: 4 Urteile ohne Ziel · {} · 0 schon getaggt · 2 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z · live bestätigt 2 · nicht prüfbar 2 · Meldung weg 0 · aus dem Gedächtnis 0"
    with wegwerf_verzeichnis() as td:
        stand, ledger, gedaechtnis = os.path.join(td, "stand.json"), os.path.join(td, "ledger.tsv"), os.path.join(td, "gedaechtnis.tsv")
        with open(stand, "w", encoding="utf-8") as f:
            json.dump(echter_stand(), f)

        def lauf(scharf, queue):
            gesehen[:] = []
            antworten[:] = queue
            puffer = io.StringIO()
            alt = os.environ.get("SCHARF")
            if scharf:
                os.environ["SCHARF"] = "1"
            else:
                os.environ.pop("SCHARF", None)
            try:
                with patcht(m, API_URL=url, _ssl_kontext=lambda: None, lies_token=lambda: token, STAND_PFAD=stand, LEDGER_PFAD=ledger, GEDAECHTNIS_PFAD=gedaechtnis,
                            jetzt_utc=lambda: JETZT_T, time=FalscheZeit()), contextlib.redirect_stdout(puffer):
                    rc = m.main([])
            finally:
                os.environ.pop("SCHARF", None)
                if alt is not None:
                    os.environ["SCHARF"] = alt
            return rc, puffer.getvalue().rstrip("\n").splitlines(), [json.loads(g[3]) for g in gesehen]
        rc, z, anfragen = lauf(False, list(lesen))
        c.gleich("K1 Trockenlauf über HTTP: Exit 0, nur 4 Leseanfragen (productByHandle), keine Mutation, kein Ledger",
                 (rc, len(anfragen), all("productByHandle" in a["query"] and "mutation" not in a["query"] for a in anfragen), os.path.exists(ledger)), (0, 4, True, False))
        c.gleich("K1 Trockenlauf: Schlusszeile «4 würde taggen»", z[-1], schluss.format("4 würde taggen"))
        c.gleich("K1 die Leseanfragen tragen Handle und Google-Publikation", [a["variables"] for a in anfragen],
                 [{"h": h, "p": "gid://shopify/Publication/302872297857"} for h in ECHTE_HANDLES])
        rc, z, anfragen = lauf(True, lesen + schreiben)
        c.gleich("K2 scharf über HTTP: Exit 0, genau 12 Anfragen, die Antwortschlange ist leer (keine überzählige Anfrage)", (rc, len(anfragen), antworten), (0, 12, []))
        c.gleich("K2 Reihenfolge: erst alle vier Leseanfragen, dann je Produkt tagsAdd und Rücklesen (product)",
                 ["productByHandle"] * 4 + ["tagsAdd", "product(id"] * 4, [next(k for k in ("productByHandle", "tagsAdd", "product(id") if k in a["query"]) for a in anfragen])
        c.gleich("K2 jedes tagsAdd trägt genau die Produkt-ID und GENAU das eine Tag", [a["variables"] for a in anfragen[4::2]],
                 [{"id": f"gid://shopify/Product/{100 + i}", "t": ["google-gesperrt-adult"]} for i in range(4)])
        c.gleich("K2 alle Anfragen tragen das Token in der Kopfzeile", {g[1] for g in gesehen}, {token})
        c.wahr("K2 keine Anfrage verändert Status, Veröffentlichung oder fremde Tags",
               not any(re.search(r"publishable|ublish\(|productUpdate|productChangeStatus|productDelete|tagsRemove", a["query"]) for a in anfragen))
        c.gleich("K2 Ledger: vier «getaggt»-Zeilen, im Kanal vorher (1, 0, 0, 1)", [(z2["handle"], z2["aktion"], z2["kanal"]) for z2 in m.Ledger(ledger).lesen().zeilen],
                 [(ECHTE_HANDLES[i], "getaggt", (1, 0, 0, 1)[i]) for i in range(4)])
        c.gleich("K2 Schlusszeile «4 getaggt»", z[-1], schluss.format("4 getaggt"))
        # Zweiter scharfer Lauf: jetzt tragen die Produkte das Tag schon → nur Leseanfragen, kein tagsAdd
        schon = [ok({"productByHandle": produkt(i, ["dropship", "google-gesperrt-adult"])}) for i in range(4)]
        rc, z, anfragen = lauf(True, schon)
        c.gleich("K3 zweiter scharfer Lauf über HTTP: Exit 0, nur 4 Leseanfragen, Ledger unverändert (4 Zeilen)",
                 (rc, len(anfragen), any("mutation" in a["query"] for a in anfragen), len(m.Ledger(ledger).lesen().zeilen)), (0, 4, False, 4))
        c.gleich("K3 Schlusszeile «4 schon getaggt»", z[-1], "GOOGLE-URTEILE: 4 Urteile ohne Ziel · 0 getaggt · 4 schon getaggt · 2 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z"
                 " · live bestätigt 2 · nicht prüfbar 2 · Meldung weg 0 · aus dem Gedächtnis 0")
        # Shopify lehnt das Tag ab (userErrors) UND das Rücklesen zeigt es nicht: Exit 2 mit Handle, nichts im Ledger
        os.remove(ledger)
        rueck0 = produkt(0, ["dropship"])
        del rueck0["feedback"]
        abgelehnt = [ok({"productByHandle": produkt(0, ["dropship"], [LIVE_MELDUNG["Illegal drugs"]])}),
                     ok({"tagsAdd": {"node": None, "userErrors": [{"field": ["id"], "message": "Probe-Ablehnung"}]}}), ok({"product": rueck0})]
        stand1 = stand_mit(lambda x: (x["klassen"].pop("Restricted adult content"), x["handles"].pop("Restricted adult content"), x["klassen"].update({"Illegal drugs": 1}),
                                      x["handles"].update({"Illegal drugs": [ECHTE_HANDLES[0]]}), x["ziel_leer"].clear(), x["ziel_leer"].update({"Illegal drugs": 1}),
                                      x["klassen"].pop("Adult-oriented content"), x["handles"].pop("Adult-oriented content")))
        with open(stand, "w", encoding="utf-8") as f:
            json.dump(stand1, f)
        rc, z, anfragen = lauf(True, abgelehnt)
        c.gleich("K4 Shopify lehnt tagsAdd ab (userErrors) und das Rücklesen zeigt kein Tag: Exit 2, das Handle steht in der Ausgabe, kein Ledger",
                 (rc, any("RÜCKLESEN NEGATIV" in x and ECHTE_HANDLES[0] in x and "Probe-Ablehnung" in x for x in z), os.path.exists(ledger)), (2, True, False))
        c.wahr("K4 auch dann bleibt die Schlusszeile die letzte Zeile (Tag google-gesperrt-cbd für «Illegal drugs»)", z[-1].startswith("GOOGLE-URTEILE: 1 Urteile ohne Ziel · 0 getaggt"))
        c.gleich("K4 die Mutation trug das cbd-Tag der Tabelle", anfragen[1]["variables"]["t"], ["google-gesperrt-cbd"])


def gruppe_block(m, c):
    """VERHALTEN des Aufseher-Blocks (nur das echte Modul). Sein Text läuft VERBATIM unter bash gegen gestellte Skripte in einem Wegwerf-Repo; Log und Marken sind umgelenkt —
    das echte /tmp/google_urteil_tags.log, die Marken des Aufsehers und Shopify bleiben unberührt. Belegt: Takt, touch VOR dem Lauf, Schlusszeile im Bericht, JEDER Fehlerweg mit ⚠️ UND Grund,
    ein fehlendes Skript meldet fehlt() einmal, und der Aufseher läuft in allen Fällen weiter («[ENDE]» wird erreicht)."""
    import subprocess
    repo = m.repo_wurzel()
    quelle = open(os.path.join(repo, "automation", "fixer_keepalive.sh"), encoding="utf-8").read()
    zeilen = quelle.split("\n")
    anf = [i for i, z in enumerate(zeilen) if z.startswith("  GUL=/tmp/google_urteil_tags.log")]
    fehlt_def = re.search(r"^fehlt\(\) \{\n.*?^\}\n", quelle, re.S | re.M)
    c.wahr("B0 Block und fehlt() sind im Aufseher auffindbar", len(anf) == 1 and fehlt_def is not None)
    if len(anf) != 1 or fehlt_def is None:
        return
    block = "\n".join(zeilen[anf[0]:next(i for i in range(anf[0], len(zeilen)) if zeilen[i] == "  fi") + 1])
    schluss = "GOOGLE-URTEILE: 4 Urteile ohne Ziel · 4 getaggt · 0 schon getaggt · 2 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z"
    schluss_u = schluss.replace("· 0 unzugeordnet", "· 1 unzugeordnet")

    def py(*texte, rc=0, vorab=""):
        return vorab + "".join(f"print({t!r})\n" for t in texte) + (f"raise SystemExit({rc})\n" if rc else "")

    def lauf(td, name, skript, ticks=1, alt_s=7 * 3600, kurz=None, stand_alter_s=None):
        wurzel = os.path.join(td, name)
        os.makedirs(os.path.join(wurzel, "automation"))
        os.makedirs(os.path.join(wurzel, "marken"))
        os.makedirs(os.path.join(wurzel, "dropship"))
        if stand_alter_s is not None:      # die Stand-Datei der Wache, so alt wie angegeben (Auslöser «neuer Stand»)
            sp = os.path.join(wurzel, "dropship", "_google_feedback_stand.json")
            with open(sp, "w", encoding="utf-8"):
                pass
            ts = time.time() - stand_alter_s
            os.utime(sp, (ts, ts))
        if skript is not None:
            with open(os.path.join(wurzel, "automation", "google_urteil_tags.py"), "w", encoding="utf-8") as f:
                f.write(skript(wurzel) if callable(skript) else skript)
        log = os.path.join(wurzel, "g.log")
        with open(log, "w", encoding="utf-8"):
            pass
        t0 = time.time() - alt_s
        os.utime(log, (t0, t0))
        text = block.replace("GUL=/tmp/google_urteil_tags.log", f"GUL={log}", 1)
        if kurz:
            text = text.replace("timeout 300", f"timeout {kurz}", 1)
        fd = fehlt_def.group(0).replace("/tmp/_fehlt_", os.path.join(wurzel, "marken", "_fehlt_"))
        prog = f'REPO="{wurzel}"\n{fd}\n' + "".join(f'echo "[TICK]"\n{text}\n' for _ in range(ticks)) + 'echo "[ENDE]"\n'
        p = subprocess.run(["bash", "-c", prog], capture_output=True, text=True, timeout=60)
        return p.returncode, [z for z in p.stdout.splitlines() if z != "[TICK]"], log

    def warnung(a):
        return [z for z in a if z.startswith("⚠️ GOOGLE-URTEILE: ")]

    with wegwerf_verzeichnis() as td:
        rc, a, log = lauf(td, "ok", py(schluss))
        c.gleich("B1 alles gut: im Bericht steht genau die Schlusszeile (keine Warnung), der Aufseher läuft weiter", (rc, a), (0, [schluss, "[ENDE]"]))
        c.wahr("B1 das Log trägt die Ausgabe des Laufs", open(log, encoding="utf-8").read().startswith(schluss))
        rc, a, log = lauf(td, "doppel", py(schluss), ticks=2)
        c.gleich("B2 zwei Ticks hintereinander: nur EIN Lauf (touch VOR dem Lauf, das Log ist danach jung)", sum(1 for z in a if z.startswith("GOOGLE-URTEILE: ")), 1)
        rc, a, log = lauf(td, "jung", py("DARF NICHT LAUFEN", schluss), alt_s=6 * 3600 - 60)
        c.gleich("B3 Log 5 h 59 min alt: kein Lauf, nichts im Bericht, Log leer", (a, open(log, encoding="utf-8").read()), (["[ENDE]"], ""))
        rc, a, log = lauf(td, "alt", py(schluss), alt_s=6 * 3600 + 60)
        c.gleich("B3 Log 6 h 01 min alt: der Lauf kommt", sum(1 for z in a if z.startswith("GOOGLE-URTEILE: ")), 1)
        # Auslöser «neuer Stand»: ein Urteil lebt nur im jüngsten Stand, also läuft das Werkzeug sofort, wenn die Wache einen neueren geschrieben hat als das Log
        rc, a, log = lauf(td, "stand-neu", py(schluss), alt_s=3600, stand_alter_s=1800)
        c.gleich("B7 Log 1 h alt, Stand 30 min alt (also NEUER als das Log): der Lauf kommt sofort, ohne die 6 h abzuwarten", (sum(1 for z in a if z.startswith("GOOGLE-URTEILE: ")), a[-1]), (1, "[ENDE]"))
        rc, a, log = lauf(td, "stand-neu2", py(schluss), ticks=2, alt_s=3600, stand_alter_s=1800)
        c.gleich("B7 …und zwei Ticks hintereinander lösen nur EINEN Lauf aus (nach dem Lauf ist das Log jünger als der Stand)", sum(1 for z in a if z.startswith("GOOGLE-URTEILE: ")), 1)
        rc, a, log = lauf(td, "stand-alt", py("DARF NICHT LAUFEN", schluss), alt_s=3600, stand_alter_s=7200)
        c.gleich("B8 Log 1 h alt, Stand 2 h alt (also ÄLTER als das Log): kein Lauf, nichts im Bericht, Log leer", (a, open(log, encoding="utf-8").read()), (["[ENDE]"], ""))
        rc, a, log = lauf(td, "stand-alt-log-alt", py(schluss), alt_s=7 * 3600, stand_alter_s=10 * 3600)
        c.gleich("B9 Log 7 h alt, Stand 10 h alt: der 6-h-Takt löst den Lauf aus (auch ohne neuen Stand)", sum(1 for z in a if z.startswith("GOOGLE-URTEILE: ")), 1)
        faelle_grund = (
            ("Exit 3 (verweigert)", py("⛔ GOOGLE-URTEILE VERWEIGERT: Stand-Datei fehlt: x — schreibe NICHTS (Exit 3)", rc=3), None,
             ("Exit 3 ohne Schlusszeile", "VERWEIGERT: Stand-Datei fehlt")),
            ("Exit 2 (Rücklesen negativ)", py("  ⚠️ RÜCKLESEN NEGATIV probe-handle-1: Tag google-gesperrt-adult ist nach tagsAdd nicht am Produkt (Exit 2)",
                                              "  → 2 Träger stehen noch im Google-Kanal: sie nimmt google_sperrtags_durchsetzen.py heraus", schluss, rc=2), None,
             ("Exit 2", "RÜCKLESEN NEGATIV probe-handle-1")),
            ("Python-Absturz (Exit 1)", "raise RuntimeError('Probe-Absturz')\n", None, ("Exit 1 ohne Schlusszeile", "RuntimeError: Probe-Absturz")),
            ("Exit 0 ohne Schlusszeile", py("irgendein Text ohne Schlusszeile"), None, ("Exit 0 ohne Schlusszeile", "irgendein Text ohne Schlusszeile")),
            ("Exit 0 und still", "pass\n", None, ("Exit 0 ohne Schlusszeile",)),
            ("Zeitüberschreitung (Exit 124)", "import time\nprint('läuft')\ntime.sleep(5)\n", "0.5", ("Exit 124", "Zeitüberschreitung nach 300 s")),
            ("unzugeordnete Klasse", py("  ⚠️ UNZUGEORDNET «Guns and Parts»: 3 Meldung(en)", schluss_u), None, ("weder die Tabelle noch", "Entscheid nötig")),
        )
        for i, (name, skript, kurz, teile) in enumerate(faelle_grund):
            rc, a, log = lauf(td, f"f{i}", skript, kurz=kurz)
            w = warnung(a)
            c.gleich(f"B4 {name}: genau eine ⚠️-Zeile, der Aufseher läuft weiter", (len(w), a[-1], rc), (1, "[ENDE]", 0))
            c.wahr(f"B4 {name}: die Zeile nennt den Grund {teile} und das Log", len(w) == 1 and all(t in w[0] for t in teile) and log in w[0])
            if name.startswith("Exit 2"):
                c.wahr("B4 Exit 2: die Schlusszeile steht trotzdem im Bericht, der Grund ist das Handle (nicht die «noch im Kanal»-Zeile)",
                       schluss in a and "stehen noch im Google-Kanal" not in w[0] and "ohne Schlusszeile" not in w[0])
        rc, a, log = lauf(td, "fehlt", None, ticks=2)
        fehlt_zeilen = [z for z in a if "FEHLT:" in z]
        c.gleich("B5 Skript fehlt, zwei Ticks: fehlt() meldet EINMAL, keine ⚠️-GOOGLE-URTEILE-Zeile, der Aufseher läuft weiter", (len(fehlt_zeilen), warnung(a), a[-1], rc), (1, [], "[ENDE]", 0))
        c.wahr("B5 die Meldung nennt das fehlende Skript", len(fehlt_zeilen) == 1 and "google_urteil_tags.py" in fehlt_zeilen[0])

        def echtes_skript(wurzel):
            """Das ECHTE Modul, aber ohne Token-Datei, mit totem API-Port und festem Stand: muss verweigern, bevor irgendetwas gelesen wird (Exit 3, ein Grund, kein Shopify-Zugriff)."""
            stand = os.path.join(wurzel, "dropship", "_google_feedback_stand.json")
            with open(stand, "w", encoding="utf-8") as f:
                json.dump(echter_stand(), f)
            return ("import sys, os, importlib.util\nos.environ.pop('SHOPIFY_ADMIN_TOKEN', None)\n"
                    f"sys.path.insert(0, {HIER!r})\n"
                    f"spec = importlib.util.spec_from_file_location('gut_echt', {os.path.abspath(__file__)!r})\n"
                    "g = importlib.util.module_from_spec(spec); sys.modules['gut_echt'] = g; spec.loader.exec_module(g)\n"
                    f"g.TOKEN_DATEI = {os.path.join(wurzel, 'marken', 'kein-token.txt')!r}; g.API_URL = 'http://127.0.0.1:1/x'\n"
                    f"g.STAND_PFAD = {stand!r}; g.LEDGER_PFAD = {os.path.join(wurzel, 'dropship', 'led.tsv')!r}; g.GEDAECHTNIS_PFAD = {os.path.join(wurzel, 'dropship', 'ged.tsv')!r}\n"
                    "g.jetzt_utc = lambda: g.datetime.datetime(2026, 12, 8, 2, 0)\n"
                    "sys.exit(g.main([]))\n")
        rc, a, log = lauf(td, "token", echtes_skript)
        w = warnung(a)
        c.gleich("B6 echtes Skript ohne Token-Datei: eine ⚠️-Zeile mit dem Grund «kein Shop-Token», der Aufseher läuft weiter", (len(w), len(w) == 1 and "VERWEIGERT: kein Shop-Token" in w[0], a[-1], rc),
                 (1, True, "[ENDE]", 0))
        c.wahr("B6 nichts geschrieben: weder Ledger noch Gedächtnis noch Schlusszeile", not os.path.exists(os.path.join(td, "token", "dropship", "led.tsv"))
               and not os.path.exists(os.path.join(td, "token", "dropship", "ged.tsv")) and not any(z.startswith("GOOGLE-URTEILE: ") for z in a))


def faelle(m):
    """Alle Kanarienvögel gegen EIN Modul (das echte oder einen Mutanten). → (Zahl der Prüfungen, Befunde)."""
    c = Pruefer()
    for gruppe in (gruppe_auswahl, gruppe_ausschluss, gruppe_unzugeordnet, gruppe_tore, gruppe_ablauf, gruppe_zurueck, gruppe_zurueck_fehler, gruppe_ledger, gruppe_umgebung,
                   gruppe_http, gruppe_transport, gruppe_shop, gruppe_durchsetzer, gruppe_kreuz, gruppe_live, gruppe_gedaechtnis):
        try:
            gruppe(m, c)
        except Exception as e:  # noqa: BLE001 — eine abgestürzte Gruppe ist ein Befund (bei Mutanten: erkannt), kein Abbruch
            c.fehler.append(f"{gruppe.__name__} abgestürzt: {type(e).__name__}: {e}")
    return c.n, c.fehler


def echt_faelle(m):
    """Zusätzlich NUR für das echte Modul: main() Ende zu Ende und die Verdrahtung."""
    c = Pruefer()
    for gruppe in (gruppe_aufrufe, gruppe_kette, gruppe_verdrahtung, gruppe_block):
        try:
            gruppe(m, c)
        except Exception as e:  # noqa: BLE001
            c.fehler.append(f"{gruppe.__name__} abgestürzt: {type(e).__name__}: {e}")
    return c.n, c.fehler


def _ohne(zeile):
    return zeile + "\n"


MUTANTEN = [
    # (Name, Muster im Programmkopf — genau 1×, Ersatz)
    ("Tabelleneintrag «Restricted adult content» fehlt", _ohne('    "Restricted adult content": "google-gesperrt-adult",'), ""),
    ("Tabelleneintrag «Adult-oriented content» fehlt", _ohne('    "Adult-oriented content": "google-gesperrt-adult",'), ""),
    ("Tabelleneintrag «Illegal drugs» fehlt", _ohne('    "Illegal drugs": "google-gesperrt-cbd",'), ""),
    ("Tag von «Restricted adult content» falsch (cbd)", '"Restricted adult content": "google-gesperrt-adult"', '"Restricted adult content": "google-gesperrt-cbd"'),
    ("Tag von «Illegal drugs» unbekannt für den Durchsetzer", '"Illegal drugs": "google-gesperrt-cbd"', '"Illegal drugs": "google-gesperrt-drogen"'),
    ("Ausschluss-Gruppe nur personalisiert: «Sexual interests» in der Tabelle", "URTEIL_TAG = {\n", 'URTEIL_TAG = {\n    "Personalized advertising: Sexual interests": "google-gesperrt-adult",\n'),
    ("Ausschluss-Gruppe nur personalisiert: «personal hardships» in der Tabelle", "URTEIL_TAG = {\n", 'URTEIL_TAG = {\n    "Personalized advertising: personal hardships": "google-gesperrt-notlage",\n'),
    ("Ausschluss-Gruppe Bildklasse: «Image processing or experiencing delays» in der Tabelle", "URTEIL_TAG = {\n", 'URTEIL_TAG = {\n    "Image processing or experiencing delays": "google-gesperrt-adult",\n'),
    ("Ausschluss-Gruppe Bildklasse: «Promotional overlay on image» in der Tabelle", "URTEIL_TAG = {\n", 'URTEIL_TAG = {\n    "Promotional overlay on image": "google-gesperrt-adult",\n'),
    ("Ausschluss-Gruppe Wartezustand: «Item pending processing» in der Tabelle", "URTEIL_TAG = {\n", 'URTEIL_TAG = {\n    "Item pending processing": "google-gesperrt-adult",\n'),
    ("Ausschluss-Gruppe Wartezustand: «Image under review» in der Tabelle", "URTEIL_TAG = {\n", 'URTEIL_TAG = {\n    "Image under review": "google-gesperrt-adult",\n'),
    ("Ausschluss-Gruppe Demand Gen: «Inappropriate image» in der Tabelle", "URTEIL_TAG = {\n", 'URTEIL_TAG = {\n    "Inappropriate image": "google-gesperrt-adult",\n'),
    ("Klassenname normalisiert statt exakt", "tag = URTEIL_TAG.get(klasse)", "tag = {k.casefold(): v for k, v in URTEIL_TAG.items()}.get(klasse.casefold())"),
    ("Unbekanntes wird nicht gezählt", "unzugeordnet.append((klasse, n, aehnlich(klasse)))", "pass"),
    ("alles gilt als bekannt harmlos", 'return ""  # UNBEKANNT', 'return "alles harmlos"'),
    ("ziel_leer-Tor ausgebaut", "if z != n:  # TOR", "if False:  # TOR"),
    ("vollständig-Tor ausgebaut", 'if stand.get("vollstaendig") is not True:', "if False:"),
    ("vollständig-Tor nur auf Wahrheitswert (1 und «ja» gelten als wahr)", 'if stand.get("vollstaendig") is not True:', 'if not stand.get("vollstaendig"):'),
    ("Alterstor ausgebaut", "if alter > datetime.timedelta(hours=STAND_ALTER_MAX_H):", "if False:"),
    ("Altersgrenze 72 statt 36 h", "STAND_ALTER_MAX_H = 36", "STAND_ALTER_MAX_H = 72"),
    ("Alterstor an der Grenze (>= statt >)", "if alter > datetime.timedelta(hours=STAND_ALTER_MAX_H):", "if alter >= datetime.timedelta(hours=STAND_ALTER_MAX_H):"),
    ("Zukunftstor ausgebaut", "if alter < -datetime.timedelta(minutes=ZUKUNFT_TOLERANZ_MIN):", "if False:"),
    ("Zeitformat nicht exakt geprüft", "if not isinstance(roh, str) or not STAND_MUSTER.fullmatch(roh):", "if not isinstance(roh, str):"),
    ("Abgeschnitten-Tor ausgebaut", "if len(liste) < n:", "if False:"),
    ("Handle-Format: keine Prüfung der Liste", "if not handle_gueltig(h):", "if False:"),
    ("Handle-Format: Grossbuchstaben erlaubt", "            and h == h.lower()\n", ""),
    ("Handle-Format: Länge unbegrenzt", "and 0 < len(h) <= 255", "and 0 < len(h)"),
    ("Handle-Format: Zeichenprüfung entfernt", "\n            and HANDLE_ERLAUBT.fullmatch(h) is not None)", ")"),
    ("Handle-Format: Typprüfung entfernt", "return (isinstance(h, str)\n            and 0 < len(h)", "return (0 < len(h)"),
    ("Deckel je Lauf ausgebaut", "if len(urteile) > MAX_URTEILE:", "if False:"),
    ("Deckel 300 statt 30", 'else 30\n', 'else 300\n'),
    ("Handles werden nicht entdoppelt", "for h in dict.fromkeys(liste):", "for h in liste:"),
    ("widersprüchlicher Stand wird hingenommen", "if t not in klassen and (t in ziel or t in handles):", "if False:"),
    ("Trockenlauf ist nicht mehr die Vorgabe", "def ablauf(urteile, shop, ledger=None, scharf=False,", "def ablauf(urteile, shop, ledger=None, scharf=True,"),
    ("SCHARF: jeder Wert ausser «0» schreibt", 'return umgebung.get("SCHARF") == "1"', 'return umgebung.get("SCHARF") != "0"'),
    ("Schreiben auch im Trockenlauf", 'if aktion == "taggen" and scharf:', 'if aktion == "taggen":'),
    ("Idempotenz ausgebaut (Tag wird immer geschrieben)", 'elif tag.lower() in tags_nun[p["id"]]:', "elif False:"),
    ("Idempotenz ohne Gross-/Kleinschreibung", 'tags_nun = {p["id"]: {t.lower() for t in p["tags"]} for p in live.values() if p}', 'tags_nun = {p["id"]: {t for t in p["tags"]} for p in live.values() if p}'),
    ("Rücklesen ausgebaut", 'if nach is None or tag.lower() not in {t.lower() for t in nach["tags"]}:', "if False:"),
    ("schon-Zeile bei jedem Lauf (Ledger wächst)", 'if scharf and ledger.letzte_aktion(handle, tag) not in ("getaggt", "schon"):', "if scharf:"),
    ("Kanalstatus vorher immer 0", "kanal_vorher = {h: (1 if p and p[\"im_kanal\"] else 0) for h, p in live.items()}", "kanal_vorher = {h: 0 for h, p in live.items()}"),
    ("Eimer-Etikette ausgebaut", "            nachlauf(d)\n", "            pass\n"),
    ("THROTTLED wird nicht wiederholt", 'if fehler and "THROTTLED" in json.dumps(fehler).upper():', "if False:"),
    ("Fehler ohne Grund (Text von Shopify fehlt)", '"GraphQL-Fehler: " + json.dumps(fehler, ensure_ascii=False)[:300]', '"GraphQL-Fehler"'),
    ("tagsAdd mit einem zweiten Tag", '{"id": pid, "t": [tag]}', '{"id": pid, "t": [tag, "nicht-bewerben"]}'),
    ("Tag-Wache der Hülle ausgebaut (auch fremde Tags)", "if tag not in TAGS_ERLAUBT:", "if False:"),
    ("Rückweg entfernt auch fremde (schon vorhandene) Tags", 'if z["aktion"] == "getaggt":', 'if z["aktion"] in ("getaggt", "schon"):'),
    ("Rückweg: zurueck nimmt das Tag nicht aus dem Besitz", "eigen.pop(schluessel, None)", "pass"),
    ("Rückweg schreibt im Trockenlauf", "if hat and scharf:", "if hat:"),
    ("Rückweg ohne Rücklesen", 'if nach is None or tag.lower() in {t.lower() for t in nach["tags"]}:', "if False:"),
    ("Token-Kopfzeile falsch benannt", '"X-Shopify-Access-Token": token', '"X-Shopify-Token": token'),
    ("Verweigerung endet mit Exit 0", "EXIT_VERWEIGERT = 3", "EXIT_VERWEIGERT = 0"),
    ("Rücklesefehler endet mit Exit 0", "EXIT_RUECKLESEN = 2", "EXIT_RUECKLESEN = 0"),
    ("Schlusszeile im Trockenlauf sagt «getaggt»", 'wort = "getaggt" if scharf else "würde taggen"', 'wort = "getaggt"'),
    ("Ledger: Zeitformat nicht geprüft", "len(t) != 7 or not ZEIT_MUSTER.fullmatch(t[0]) or", "len(t) != 7 or"),
    ("Ledger: Aktion nicht geprüft", " or t[5] not in AKTIONEN", ""),
    # ── Nachtrag 08.12.2026 (Prüferbefunde 1–6): jede Lücke, die ein Prüfer als überlebenden Mutanten vorgeführt hat, ist hier ein Mutant, der FALLEN muss ──
    # Fund 1: Handle-Zahl in BEIDE Richtungen; Fund 5a: ziel_leer grösser als klassen
    ("Überzahl-Tor ausgebaut (mehr Handles als Meldungen werden getaggt)", "if len(liste) > n:", "if False:"),
    ("Überzahl-Tor toleriert ein Handle zu viel", "if len(liste) > n:", "if len(liste) > n + 1:"),
    ("Unterzahl-Tor toleriert ein Handle zu wenig", "if len(liste) < n:", "if len(liste) < n - 1:"),
    ("ziel_leer-Tor nur nach unten (z < n statt z != n)", "if z != n:  # TOR", "if z < n:  # TOR"),
    ("ziel_leer grösser als klassen wird nicht verweigert (nur «gemischt»)", "if z > n:   # die Wache zählt", "if False:   # die Wache zählt"),
    ("ziel_leer grösser als klassen: Grenze um eins zu grosszügig", "if z > n:   # die Wache zählt", "if z > n + 1:   # die Wache zählt"),
    # Fund 4: «Namen EXAKT»
    ("Klassenname per Teilstring (k in klasse)", "tag = URTEIL_TAG.get(klasse)", "tag = next((v for k, v in URTEIL_TAG.items() if k in klasse), None)"),
    ("Klassenname per Präfix (klasse.startswith(k))", "tag = URTEIL_TAG.get(klasse)", "tag = next((v for k, v in URTEIL_TAG.items() if klasse.startswith(k)), None)"),
    ("Klassenname per umgekehrtem Teilstring (klasse in k)", "tag = URTEIL_TAG.get(klasse)", "tag = next((v for k, v in URTEIL_TAG.items() if klasse in k), None)"),
    ("Klassenname mit strip()", "tag = URTEIL_TAG.get(klasse)", "tag = URTEIL_TAG.get(klasse.strip())"),
    # Fund 5b: «bekannt harmlos» ist exakt
    ("«bekannt harmlos» per Teilstring", "    if klasse in BEKANNT_HARMLOS:\n        return BEKANNT_HARMLOS[klasse]\n", "    if any(k in klasse for k in BEKANNT_HARMLOS):\n        return \"harmlos\"\n"),
    ("«bekannt harmlos»: jede Klasse mit «image» im Namen", "    if klasse in BEKANNT_HARMLOS:\n        return BEKANNT_HARMLOS[klasse]\n",
     "    if klasse in BEKANNT_HARMLOS:\n        return BEKANNT_HARMLOS[klasse]\n    if \"image\" in klasse.lower():\n        return \"Bildklasse\"\n"),
    ("«bekannt harmlos» ohne Beachtung der Gross-/Kleinschreibung", "    if klasse in BEKANNT_HARMLOS:\n        return BEKANNT_HARMLOS[klasse]\n",
     "    if klasse.casefold() in {k.casefold() for k in BEKANNT_HARMLOS}:\n        return \"harmlos\"\n"),
    ("«Personalized advertising» an beliebiger Stelle des Namens", "if PERSONALISIERT.match(klasse):", "if \"Personalized advertising\" in klasse:"),
    # Fund 5c: Handle-Format gilt für jedes Handle der Liste
    ("Handle-Format: nur das letzte Handle der Liste geprüft", "        for h in liste:\n            if not handle_gueltig(h):", "        for h in liste[-1:]:\n            if not handle_gueltig(h):"),
    ("Handle-Format: nur das erste Handle der Liste geprüft", "        for h in liste:\n            if not handle_gueltig(h):", "        for h in liste[:1]:\n            if not handle_gueltig(h):"),
    # Fund 5d: «widersprüchlich» auch bei nur einem der beiden Felder
    ("widersprüchlich nur, wenn die Klasse in handles UND ziel_leer steht", "if t not in klassen and (t in ziel or t in handles):", "if t not in klassen and (t in ziel and t in handles):"),
    ("widersprüchlich nur für handles (ziel_leer allein genügt nicht)", "if t not in klassen and (t in ziel or t in handles):", "if t not in klassen and (t in handles):"),
    ("widersprüchlich nur für ziel_leer (handles allein genügt nicht)", "if t not in klassen and (t in ziel or t in handles):", "if t not in klassen and (t in ziel):"),
    # Fund 5e: Zahlenwerte
    ("klassen-Wert: Typprüfung entfernt", "if not isinstance(n, int) or isinstance(n, bool) or n < 0:", "if isinstance(n, bool) or n < 0:"),
    ("klassen-Wert: True/False gelten als Zahl", "if not isinstance(n, int) or isinstance(n, bool) or n < 0:", "if not isinstance(n, int) or n < 0:"),
    ("klassen-Wert: Untergrenze entfernt", "if not isinstance(n, int) or isinstance(n, bool) or n < 0:", "if not isinstance(n, int) or isinstance(n, bool):"),
    ("klassen-Wert: 0 gilt als ungültig", "if not isinstance(n, int) or isinstance(n, bool) or n < 0:", "if not isinstance(n, int) or isinstance(n, bool) or n <= 0:"),
    ("ziel_leer-Wert: Typprüfung entfernt", "if not isinstance(z, int) or isinstance(z, bool) or z < 0:", "if isinstance(z, bool) or z < 0:"),
    ("ziel_leer-Wert: True/False gelten als Zahl", "if not isinstance(z, int) or isinstance(z, bool) or z < 0:", "if not isinstance(z, int) or z < 0:"),
    ("ziel_leer-Wert: Untergrenze entfernt", "if not isinstance(z, int) or isinstance(z, bool) or z < 0:", "if not isinstance(z, int) or isinstance(z, bool):"),
    ("ziel_leer-Wert: 0 gilt als ungültig", "if not isinstance(z, int) or isinstance(z, bool) or z < 0:", "if not isinstance(z, int) or isinstance(z, bool) or z <= 0:"),
    # Fund 3: Trockenlauf-Vorgaben und -Zweige
    ("Rückweg: Trockenlauf ist nicht mehr die Vorgabe", "def zurueck_lauf(ledger, shop, scharf=False, ausgabe=sag, gedaechtnis=None):", "def zurueck_lauf(ledger, shop, scharf=True, ausgabe=sag, gedaechtnis=None):"),
    ("Rückweg «Tag schon weg» schreibt auch im Trockenlauf ins Ledger", '            ausgabe(f"  Tag schon weg     {info}")\n            if scharf:\n', '            ausgabe(f"  Tag schon weg     {info}")\n            if True:\n'),
    ("Rückweg «Produkt fehlt» schreibt auch im Trockenlauf ins Ledger", '            if scharf and ledger.letzte_aktion(handle, tag) != "fehlt":\n                ledger.anhaengen(handle, pid, klasse, tag, "fehlt", 0)',
     '            if ledger.letzte_aktion(handle, tag) != "fehlt":\n                ledger.anhaengen(handle, pid, klasse, tag, "fehlt", 0)'),
    ("ablauf «Produkt fehlt» schreibt auch im Trockenlauf ins Ledger", '            if scharf and ledger.letzte_aktion(handle, tag) != "fehlt":\n                ledger.anhaengen(handle, "-", klasse, tag, "fehlt", 0)',
     '            if ledger is not None and ledger.letzte_aktion(handle, tag) != "fehlt":\n                ledger.anhaengen(handle, "-", klasse, tag, "fehlt", 0)'),
    ("ablauf «schon getaggt» schreibt auch im Trockenlauf ins Ledger", 'if scharf and ledger.letzte_aktion(handle, tag) not in ("getaggt", "schon"):', 'if ledger is not None and ledger.letzte_aktion(handle, tag) not in ("getaggt", "schon"):'),
    # Fund 6: Live-Prüfung des Urteils
    ("Live-Prüfung: alles gilt als bestätigt", '    return "weg" if p["im_kanal"] else "nicht_pruefbar"', '    return "bestaetigt"'),
    ("Live-Prüfung: ohne Meldung gilt auch ausserhalb des Kanals «weg»", '    return "weg" if p["im_kanal"] else "nicht_pruefbar"', '    return "weg"'),
    ("Live-Prüfung: ohne Meldung gilt auch im Kanal «nicht prüfbar»", '    return "weg" if p["im_kanal"] else "nicht_pruefbar"', '    return "nicht_pruefbar"'),
    ("Live-Prüfung: Klasse der Meldung nicht verglichen", 'if w.einordnen(txt) == "blocker" and w.klasse(txt) == klasse and w.ZIEL_LEER.search(txt):', 'if w.einordnen(txt) == "blocker" and w.ZIEL_LEER.search(txt):'),
    ("Live-Prüfung: Klasse nur als Teilstring der Meldung", 'if w.einordnen(txt) == "blocker" and w.klasse(txt) == klasse and w.ZIEL_LEER.search(txt):', 'if w.einordnen(txt) == "blocker" and klasse in txt and w.ZIEL_LEER.search(txt):'),
    ("Live-Prüfung: leere Zielliste nicht verlangt", 'if w.einordnen(txt) == "blocker" and w.klasse(txt) == klasse and w.ZIEL_LEER.search(txt):', 'if w.einordnen(txt) == "blocker" and w.klasse(txt) == klasse:'),
    ("Live-Prüfung: Einordnung der Wache nicht beachtet (Anzeigen, Ausland zählen mit)", 'if w.einordnen(txt) == "blocker" and w.klasse(txt) == klasse and w.ZIEL_LEER.search(txt):', 'if w.klasse(txt) == klasse and w.ZIEL_LEER.search(txt):'),
    ("Live-Prüfung: aufgehobenes Urteil wird trotzdem getaggt (Tor ausgebaut)", '        elif lage == "weg":\n            aktion = "weg"\n', '        elif False:\n            aktion = "weg"\n'),
    ("Live-Prüfung: die Lagen werden nicht gezählt", "        erg[lage] += 1\n", "        pass\n"),
    ("Live-Prüfung: Meldungen ALLER Apps zählen", '            if (d.get("app") or {}).get("title") == GOOGLE_APP:', "            if True:"),
    ("Live-Prüfung: App-Titel ohne Beachtung der Gross-/Kleinschreibung", '            if (d.get("app") or {}).get("title") == GOOGLE_APP:', '            if ((d.get("app") or {}).get("title") or "").lower() == GOOGLE_APP.lower():'),
    ("Live-Prüfung: die Abfrage liest kein feedback", '"feedback{details{app{title} messages{message}}}}}")', '"}}")'),
    ("Live-Prüfung: unerwartete Feedback-Form gilt still als «keine Meldung»", '        raise ShopFehler(f"unerwartete Feedback-Antwort: {str(feedback)[:200]}")', "        return []"),
    ("Live-Prüfung: Produkt-Antwort ohne feedback-Schlüssel wird hingenommen", 'if "feedback" not in p:', "if False:"),
    ("Live-Prüfung: fehlende Wache-Funktionen werden nicht gemeldet", 'fehlend = [n for n in ("einordnen", "klasse", "ZIEL_LEER") if not hasattr(w, n)]', "fehlend = []"),
    ("Schlusszeile ohne die Live-Zahlen", 'f" · live bestätigt {bestaetigt} · nicht prüfbar {nicht_pruefbar} · Meldung weg {weg} · aus dem Gedächtnis {gedaechtnis}")', '"")'),
    # Fund 2: Gedächtnis
    ("Gedächtnis wird nicht zum Stand dazugenommen", "for e in offen:   # offene Vormerkungen", "for e in ():   # offene Vormerkungen"),
    ("Gedächtnis-Fenster ausgebaut", "if alter_e > datetime.timedelta(days=GEDAECHTNIS_TAGE):", "if False:"),
    ("Gedächtnis-Fenster: Grenze >= statt >", "if alter_e > datetime.timedelta(days=GEDAECHTNIS_TAGE):", "if alter_e >= datetime.timedelta(days=GEDAECHTNIS_TAGE):"),
    ("Gedächtnis-Fenster 30 statt 14 Tage", "GEDAECHTNIS_TAGE = 14", "GEDAECHTNIS_TAGE = 30"),
    ("Gedächtnis-Fenster 7 statt 14 Tage", "GEDAECHTNIS_TAGE = 14", "GEDAECHTNIS_TAGE = 7"),
    ("Gedächtnis: Zukunftstor ausgebaut", "if alter_e < -datetime.timedelta(minutes=ZUKUNFT_TOLERANZ_MIN):", "if False:"),
    ("Gedächtnis: dasselbe Urteil aus Stand UND Gedächtnis kommt doppelt", 'if (e["handle"], e["klasse"]) in gesehen:', "if False:"),
    ("Gedächtnis: dasselbe Urteil aus zwei früheren Ständen kommt doppelt", '        gesehen.add((e["handle"], e["klasse"]))\n', "        pass\n"),
    ("Gedächtnis: Klasse ausserhalb der heutigen Tabelle wird nicht verworfen", "if tag_e is None:", "if False:"),
    ("Gedächtnis: Handle der Vormerkung nicht geprüft", 'if not handle_gueltig(e["handle"]):', "if False:"),
    ("Deckel zählt nur den Stand, nicht das Gedächtnis", "if len(urteile) > MAX_URTEILE:", "if len(stand_urteile) > MAX_URTEILE:"),
    ("vormerken() schreibt bei jedem Lauf neu", "if (handle, klasse, stand) not in vorhanden:", "if True:"),
    ("erledigen() schreibt nichts", '                self._anhaengen("erledigt", z["stand"], handle, klasse)\n', "                pass\n"),
    ("offen() zählt erledigte Einträge mit", 'return [z for z in letzte.values() if z["zustand"] == "gesehen"]', "return list(letzte.values())"),
    ("offen() nimmt die erste statt der letzten Zeile eines Eintrags", 'letzte[(z["handle"], z["klasse"], z["stand"])] = z', 'letzte.setdefault((z["handle"], z["klasse"], z["stand"]), z)'),
    ("Rückweg schliesst Vormerkungen ALLER Tags des Handles", 'if z["handle"] == handle and URTEIL_TAG.get(z["klasse"]) == tag:', 'if z["handle"] == handle:'),
    ("Gedächtnis-Zeile: Spaltenzahl nicht geprüft", "if (len(t) != 5 or ", "if ("),
    ("Gedächtnis-Zeile: Zeitformat nicht geprüft", "len(t) != 5 or not ZEIT_MUSTER.fullmatch(t[0]) or ", "len(t) != 5 or "),
    ("Gedächtnis-Zeile: Stand-Format nicht geprüft", "or not STAND_MUSTER.fullmatch(t[1]) or ", "or "),
    ("Gedächtnis-Zeile: Handle nicht geprüft", "or not handle_gueltig(t[2]) or ", "or "),
    ("Gedächtnis-Zeile: leere Klasse nicht geprüft", " or not t[3].strip()\n", "\n"),
    ("Gedächtnis-Zeile: Leerzeichen am Rand der Klasse nicht geprüft", "\n            or t[3] != t[3].strip() or t[4] not in GEDAECHTNIS_ZUSTAENDE):", "\n            or t[4] not in GEDAECHTNIS_ZUSTAENDE):"),
    ("Gedächtnis-Zeile: Zustand nicht geprüft", " or t[4] not in GEDAECHTNIS_ZUSTAENDE):", "):"),
    ("ablauf schliesst keine Vormerkung", "            gedaechtnis.erledigen(handle, klasse)\n", "            pass\n"),
    ("ablauf schliesst die Vormerkung auch im Trockenlauf", "        if scharf and gedaechtnis is not None:\n            gedaechtnis.erledigen(handle, klasse)", "        if gedaechtnis is not None:\n            gedaechtnis.erledigen(handle, klasse)"),
    ("ablauf: «Meldung weg» schliesst die Vormerkung nicht", '— Urteil vermutlich aufgehoben, nichts zu sperren")\n            erledigt(handle, klasse)\n', '— Urteil vermutlich aufgehoben, nichts zu sperren")\n'),
    ("ablauf: «schon getaggt» schliesst die Vormerkung nicht", 'ledger.anhaengen(handle, p["id"], klasse, tag, "schon", kanal_vorher[handle])\n            erledigt(handle, klasse)\n', 'ledger.anhaengen(handle, p["id"], klasse, tag, "schon", kanal_vorher[handle])\n'),
    ("ablauf: «Produkt fehlt» schliesst die Vormerkung nicht", 'ledger.anhaengen(handle, "-", klasse, tag, "fehlt", 0)\n            erledigt(handle, klasse)\n', 'ledger.anhaengen(handle, "-", klasse, tag, "fehlt", 0)\n'),
    ("ablauf: «getaggt» schliesst die Vormerkung nicht", 'ledger.anhaengen(handle, p["id"], klasse, tag, "getaggt", kanal_vorher[handle])\n            erledigt(handle, klasse)\n', 'ledger.anhaengen(handle, p["id"], klasse, tag, "getaggt", kanal_vorher[handle])\n'),
    ("ablauf: ein Rücklesefehler schliesst die Vormerkung trotzdem", "nach tagsAdd nicht am Produkt{(' — ' + grund) if grund else ''} (Exit {EXIT_RUECKLESEN})\")\n                continue",
     "nach tagsAdd nicht am Produkt{(' — ' + grund) if grund else ''} (Exit {EXIT_RUECKLESEN})\")\n                erledigt(handle, klasse)\n                continue"),
    ("Rückweg schliesst keine Vormerkung", "            gedaechtnis.erledigen_tag(handle, tag)", "            pass"),
    ("Rückweg schliesst die Vormerkung auch im Trockenlauf", "        if scharf and gedaechtnis is not None:\n            gedaechtnis.erledigen_tag(handle, tag)", "        if gedaechtnis is not None:\n            gedaechtnis.erledigen_tag(handle, tag)"),
    ("Rückweg «Tag schon weg» schliesst die Vormerkung nicht", 'ledger.anhaengen(handle, pid, klasse, tag, "zurueck", kanal)\n            erledigt(handle, tag)\n            continue\n        if hat and scharf:',
     'ledger.anhaengen(handle, pid, klasse, tag, "zurueck", kanal)\n            continue\n        if hat and scharf:'),
    ("Rückweg «Produkt fehlt» schliesst die Vormerkung nicht", 'ledger.anhaengen(handle, pid, klasse, tag, "fehlt", 0)\n            erledigt(handle, tag)\n            continue\n        hat = ',
     'ledger.anhaengen(handle, pid, klasse, tag, "fehlt", 0)\n            continue\n        hat = '),
    ("Rückweg: Entfernen schliesst die Vormerkung nicht", 'ledger.anhaengen(handle, pid, klasse, tag, "zurueck", kanal)\n            erledigt(handle, tag)\n            erg["entfernt"] += 1', 'ledger.anhaengen(handle, pid, klasse, tag, "zurueck", kanal)\n            erg["entfernt"] += 1'),
]


def abschirmen(m, td):
    """Lenkt die drei Dateipfade des Moduls m auf Wegwerf-Dateien in td. GEMESSEN 08.12.2026: ein Test, der main() mit SCHARF ruft und einen Pfad vergisst, hätte das ECHTE Gedächtnis
    beschrieben — der Selbsttest darf nie ins Repo schreiben, also gilt die Abschirmung für das echte Modul, die Kontrollkopie und jeden Mutanten, nicht die Sorgfalt des einzelnen Tests."""
    m.STAND_PFAD = os.path.join(td, "abgeschirmt-stand.json")
    m.LEDGER_PFAD = os.path.join(td, "abgeschirmt-ledger.tsv")
    m.GEDAECHTNIS_PFAD = os.path.join(td, "abgeschirmt-gedaechtnis.tsv")


def mutationsprobe(td):
    """Jede Schutzbedingung wird im Programmkopf einer KOPIE gebrochen; der Selbsttest der Kopie MUSS fallen. → (erkannt, Fehlerliste). td: Wegwerf-Verzeichnis für die Abschirmung."""
    kopf = kopf_quelle()
    erkannt, fehler = 0, []
    for name, alt, neu in MUTANTEN:
        n = kopf.count(alt)
        if n != 1:
            fehler.append(f"Mutant «{name}»: Muster steht {n}× im Programmkopf (muss genau 1× stehen)")
            continue
        try:
            m = lade_kopf(kopf.replace(alt, neu, 1))
            abschirmen(m, td)
        except Exception as e:  # noqa: BLE001
            fehler.append(f"Mutant «{name}» nicht ladbar: {type(e).__name__}: {e}")
            continue
        _n, befunde = faelle(m)
        if befunde:
            erkannt += 1
        else:
            fehler.append(f"Mutant «{name}» NICHT erkannt (alle Kanarienvögel blieben grün)")
    return erkannt, fehler


def selbsttest():
    faulthandler.dump_traceback_later(60, exit=True)   # Wache gegen eine hängende Probe (die Tagesprüfung hat 300 s)
    t0 = time.time()
    echt = sys.modules[__name__]
    pfade_alt = (echt.STAND_PFAD, echt.LEDGER_PFAD, echt.GEDAECHTNIS_PFAD)
    try:
        with wegwerf_verzeichnis() as td:
            abschirmen(echt, td)    # ab hier zeigen STAND_/LEDGER_/GEDAECHTNIS_PFAD des Werkzeugs auf Wegwerf-Dateien: auch ein vergessenes patcht() kann das Repo nicht berühren
            n1, f1 = faelle(echt)
            n2, f2 = echt_faelle(echt)
            # Kontrolle: der Programmkopf allein (ungeändert) besteht dieselben Kanarienvögel — sonst zählt kein «erkannt»
            kontrolle = lade_kopf(kopf_quelle(), "kontrolle")
            abschirmen(kontrolle, td)
            _n3, f3 = faelle(kontrolle)
            erkannt, fm = mutationsprobe(td)
    finally:
        echt.STAND_PFAD, echt.LEDGER_PFAD, echt.GEDAECHTNIS_PFAD = pfade_alt
        http_stop()
        faulthandler.cancel_dump_traceback_later()
    fehler = f1 + f2 + [f"Kontrolle (ungeänderter Kopf): {x}" for x in f3] + fm
    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler))
        return 1
    print(f"SELBSTTEST OK ({n1 + n2} Prüfungen, {erkannt} von {len(MUTANTEN)} Mutanten erkannt, {time.time() - t0:.1f} s)")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv == ["--selbsttest"]:
        return selbsttest()
    if argv not in ([], ["--zurueck"]):
        return verweigert(f"unbekannte Aufrufform {' '.join(argv)!r} — erlaubt: (ohne Argument) | --zurueck | --selbsttest")
    scharf = scharf_aus_umgebung(os.environ)
    try:
        return main_zurueck(scharf) if argv == ["--zurueck"] else main_urteile(scharf)
    except (Verweigerung, ShopFehler) as e:
        return verweigert(str(e))


if __name__ == "__main__":
    sys.exit(main())
