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
  BELEGT    google_feedback_wache.py:531-533  handles[k] bekommt je Meldung ein Handle, höchstens HANDLES_MAX (:40, 300): kürzer als klassen[k] = abgeschnitten
  BELEGT    google_feedback_wache.py:545-548  vollstaendig = (seiten < SEITEN_MAX); «stand» = UTC-Zeit im Format %Y-%m-%dT%H:%MZ (:547)
  BELEGT    google_feedback_wache.py:143-157  einordnen() trennt Shopping-Ads-only, Ausland, «Personalized advertising», Demand Gen und «… under review» VOR klassen ab
  UNBELEGT  google_feedback_wache.py:49-51    «Bedeutung unbelegt → nur zählen, nicht umdeuten»; Journal 08.10. (GEDAECHTNIS-JOURNAL.md:3569-3573): «Was [] bei Google
            bedeutet, ist nirgends dokumentiert»; dropship/GOOGLE-FEEDBACK.md:27: ausser bei «Inappropriate image» weiter UNBELEGT (Wahrheit = Merchant Center)
  GEGENBEISPIELE mit derselben leeren Liste: «Personalized advertising: … in [] [CH]» (nur Targeting, Journal 08.10.) und «Inappropriate image in []» (Demand Gen,
            google_feedback_wache.py:53-58, Journal 14.10.): «[]» allein beweist also NICHT «alle Ziele gesperrt».
  DARUM trägt die Tabelle URTEIL_TAG die Entscheidung, nicht die leere Liste: nur Googles eigene Richtlinienklassen (Erwachsenen-Inhalt, Drogen), die die Hausregel
  «aus dem Google-Kanal, Shop bleibt» ohnehin trifft (merchant_issue_fix.py:3-6, 27-32; Präzedenz Journal 29.11. «merchant fix»). ziel_leer ist ein zusätzliches TOR (es
  verengt nur), und die Wirkung ist umkehrbar (--zurueck).

TORE (fail-closed: Grund auf die Konsole, Exit 3, NICHTS geschrieben): Stand-Datei fehlt/kaputt · «vollstaendig» nicht true · «stand» fehlt/unlesbar/älter als 36 h/in
der Zukunft · handles[Klasse] kürzer als klassen[Klasse] · Handle-Format ungültig · Stand widersprüchlich · mehr als 30 Urteile in einem Lauf (Deckel, GUT_MAX hebt ihn an) ·
Ledger unlesbar · kein Shop-Token · Shopify beim Lesen nicht erreichbar. UNZUGEORDNET (Klasse weder in der Tabelle noch in BEKANNT_HARMLOS, oder nur teilweise «in []») wird gezählt und gemeldet, nie geschrieben.

AUFRUF
  python3 automation/google_urteil_tags.py               Trockenlauf (Vorgabe): liest Stand + Shop, schreibt NICHTS (auch kein Ledger)
  SCHARF=1 python3 automation/google_urteil_tags.py      setzt je Urteil das Tag (nur wenn es fehlt), liest zurück, schreibt dropship/_google_urteil_tags.tsv
  SCHARF=1 python3 automation/google_urteil_tags.py --zurueck   entfernt NUR Tags, die das Ledger als «getaggt» führt (ohne SCHARF: Trockenlauf)
  python3 automation/google_urteil_tags.py --selbsttest  Attrappen + Mutationsprobe, ohne Netz, schreibt nichts
Umgebung: GUT_MAX hebt den Deckel (30 Urteile je Lauf) an; nur für Proben: GUT_STAND, GUT_LEDGER lenken auf andere Pfade. Exit: 0 ok · 2 Schreib-/Rücklesefehler (Handle genannt) · 3 verweigert.
Letzte Zeile jedes Urteils-Laufs: «GOOGLE-URTEILE: <n> Urteile ohne Ziel · <m> getaggt|würde taggen · <k> schon getaggt · <i> noch im Kanal · <u> unzugeordnet · Stand <Zeit>».
"""
import ast
import contextlib
import copy
import datetime
import faulthandler
import http.client
import importlib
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


def waehle(stand, jetzt):
    """Rein (kein Netz, keine Datei). Wählt aus dem Stand die Urteile ohne Ziel.
    → {'urteile': [(handle, klasse, tag)], 'unzugeordnet': [(klasse, n, hinweis)], 'benannte_ziele': [(klasse, n)], 'stand': Text, 'alter_h': Zahl} oder Verweigerung."""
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
            if z == 0:
                benannte.append((klasse, n))
            else:
                unzugeordnet.append((klasse, n, f"gemischt: nur {z} von {n} Meldungen tragen «in []», die Handles sind nicht zuordenbar, nichts getaggt"))
            continue
        liste = handles.get(klasse)
        if not isinstance(liste, list):
            raise Verweigerung(f"handles[{klasse!r}] fehlt oder ist keine Liste")
        if len(liste) < n:
            raise Verweigerung(f"handles[{klasse!r}] abgeschnitten: {len(liste)} Handles für {n} Meldungen (HANDLES_MAX der Wache) — das Urteil ist nicht vollständig bekannt")
        for h in liste:
            if not handle_gueltig(h):
                raise Verweigerung(f"Handle ungültig in handles[{klasse!r}]: {h!r}")
        for h in dict.fromkeys(liste):
            urteile.append((h, klasse, tag))
    if len(urteile) > MAX_URTEILE:
        raise Verweigerung(f"{len(urteile)} Urteile ohne Ziel in einem Stand (Deckel {MAX_URTEILE}) — ein Massenereignis ist kein Automatismus: erst die Ursache klären "
                           f"(Bildtausch? Googles Einstufung?), dann mit GUT_MAX={len(urteile)} bewusst freigeben")
    return {"urteile": urteile, "unzugeordnet": unzugeordnet, "benannte_ziele": benannte, "stand": stand_text, "alter_h": alter.total_seconds() / 3600}


def schlusszeile(n, m, k, i, u, stand_text, scharf):
    """Die feste Schlusszeile, die der Aufseher abgreift."""
    wort = "getaggt" if scharf else "würde taggen"
    return f"GOOGLE-URTEILE: {n} Urteile ohne Ziel · {m} {wort} · {k} schon getaggt · {i} noch im Kanal · {u} unzugeordnet · Stand {stand_text}"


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
Q_LESEN_HANDLE = "query($h:String!,$p:ID!){productByHandle(handle:$h){id handle status tags publishedOnPublication(publicationId:$p)}}"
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


def _produkt(p):
    """Antwort-Objekt → {'id','handle','status','tags','im_kanal'} oder None (Produkt fehlt). Unerwartete Form → ShopFehler (nie still «fehlt»)."""
    if p is None:
        return None
    if (not isinstance(p, dict) or not all(k in p for k in ("id", "handle", "status", "tags", "publishedOnPublication"))
            or not isinstance(p["tags"], list) or not isinstance(p["publishedOnPublication"], bool)):
        raise ShopFehler(f"unerwartete Produkt-Antwort: {str(p)[:200]}")
    return {"id": p["id"], "handle": p["handle"], "status": p["status"], "tags": [str(t) for t in p["tags"]], "im_kanal": p["publishedOnPublication"]}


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
        return _produkt(d["data"]["productByHandle"])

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


# ── Ablauf ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def ablauf(urteile, shop, ledger=None, scharf=False, ausgabe=sag):
    """Live lesen, dann (nur mit scharf) schreiben. urteile: [(handle, klasse, tag)]. → {'n','taggen','schon','fehlt','fehler','im_kanal'}.
    Ein ShopFehler beim LESEN steigt auf (dann ist noch nichts geschrieben); Schreib-/Rücklesefehler stehen in erg['fehler'] (Exit 2)."""
    if scharf and ledger is None:
        raise ValueError("scharf ohne Ledger")
    live = {}
    for handle, _klasse, _tag in urteile:
        if handle not in live:
            live[handle] = shop.lies_handle(handle)
    kanal_vorher = {h: (1 if p and p["im_kanal"] else 0) for h, p in live.items()}
    tags_nun = {p["id"]: {t.lower() for t in p["tags"]} for p in live.values() if p}
    erg = {"n": len(urteile), "taggen": 0, "schon": 0, "fehlt": 0, "fehler": []}
    for handle, klasse, tag in urteile:
        p = live[handle]
        if p is None:
            aktion = "fehlt"
        elif tag.lower() in tags_nun[p["id"]]:
            aktion = "schon"
        else:
            aktion = "taggen"
        info = f"{handle} | {klasse} → {tag}"
        if aktion == "fehlt":
            erg["fehlt"] += 1
            ausgabe(f"  ⚠️ FEHLT im Shop  {info}")
            if scharf and ledger.letzte_aktion(handle, tag) != "fehlt":
                ledger.anhaengen(handle, "-", klasse, tag, "fehlt", 0)
            continue
        lage = f"{p['status']} | im Kanal: {'ja' if kanal_vorher[handle] else 'nein'}"
        if aktion == "schon":
            erg["schon"] += 1
            ausgabe(f"  schon getaggt     {info} | {lage}")
            if scharf and ledger.letzte_aktion(handle, tag) not in ("getaggt", "schon"):
                ledger.anhaengen(handle, p["id"], klasse, tag, "schon", kanal_vorher[handle])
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
            erg["taggen"] += 1
            ausgabe(f"  getaggt           {info} | {lage}")
            continue
        tags_nun[p["id"]].add(tag.lower())
        erg["taggen"] += 1
        ausgabe(f"  würde taggen      {info} | {lage}")
    erg["im_kanal"] = sum(1 for p in live.values() if p and p["im_kanal"])
    return erg


def zurueck_lauf(ledger, shop, scharf=False, ausgabe=sag):
    """Rückweg: entfernt NUR Tags, die das Ledger als «getaggt» führt (und noch nicht als «zurueck»). Nimmt das Tag weg, aber nichts in den Kanal zurück."""
    erg = {"eigene": 0, "entfernt": 0, "schon_weg": 0, "fehlt": 0, "fehler": []}
    for (handle, tag), (pid, klasse) in sorted(ledger.eigene().items()):
        erg["eigene"] += 1
        p = shop.lies_id(pid)
        info = f"{handle} | {klasse} → {tag}"
        if p is None:
            erg["fehlt"] += 1
            ausgabe(f"  ⚠️ FEHLT im Shop  {info}")
            if scharf and ledger.letzte_aktion(handle, tag) != "fehlt":
                ledger.anhaengen(handle, pid, klasse, tag, "fehlt", 0)
            continue
        hat = tag.lower() in {t.lower() for t in p["tags"]}
        kanal = 1 if p["im_kanal"] else 0
        if not hat:
            erg["schon_weg"] += 1
            ausgabe(f"  Tag schon weg     {info}")
            if scharf:
                ledger.anhaengen(handle, pid, klasse, tag, "zurueck", kanal)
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
            erg["entfernt"] += 1
            ausgabe(f"  entfernt          {info}")
            continue
        erg["entfernt"] += 1
        ausgabe(f"  würde entfernen   {info}")
    return erg


# ── Aufruf ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def main_urteile(scharf):
    stand = stand_laden(STAND_PFAD)
    plan = waehle(stand, jetzt_utc())
    ledger = Ledger(LEDGER_PFAD).lesen() if scharf else None
    shop = neuer_shop()
    modus = "SCHARF (setzt Tags)" if scharf else "TROCKENLAUF (SCHARF=1 schreibt)"
    sag(f"GOOGLE-URTEILE · {modus} · Stand {plan['stand']} ({plan['alter_h']:.1f} h alt, Grenze {STAND_ALTER_MAX_H} h) · {stand.get('gescannt', '?')} Produkte gescannt, vollständig")
    for klasse, n, hinweis in plan["unzugeordnet"]:
        sag(f"  ⚠️ UNZUGEORDNET «{klasse}»: {n} Meldung(en) — weder in der Tabelle noch «bekannt harmlos»{(' (' + hinweis + ')') if hinweis else ''}; nichts getaggt, Entscheid nötig")
    for klasse, n in plan["benannte_ziele"]:
        sag(f"  Info: «{klasse}» {n} Meldung(en) mit benannten Zielen statt « in []» — nicht genommen")
    erg = ablauf(plan["urteile"], shop, ledger, scharf)
    if erg["im_kanal"]:
        sag(f"  → {erg['im_kanal']} Träger stehen noch im Google-Kanal: sie nimmt google_sperrtags_durchsetzen.py (Aufseher, Takt 4 h) heraus — dieses Werkzeug nie")
    sag(schlusszeile(erg["n"], erg["taggen"], erg["schon"], erg["im_kanal"], len(plan["unzugeordnet"]), plan["stand"], scharf))
    return exitcode(erg)


def main_zurueck(scharf):
    ledger = Ledger(LEDGER_PFAD).lesen()
    shop = neuer_shop()
    sag(f"GOOGLE-URTEILE · RÜCKWEG · {'SCHARF (entfernt Tags)' if scharf else 'TROCKENLAUF (SCHARF=1 schreibt)'} · Ledger {LEDGER_PFAD} ({len(ledger.zeilen)} Zeilen)")
    erg = zurueck_lauf(ledger, shop, scharf)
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


def vier_produkte(tags=("dropship", "neu"), im_kanal=(True, False, False, True)):
    return [{"id": f"gid://shopify/Product/{100 + i}", "handle": h, "status": "ACTIVE", "tags": list(tags), "im_kanal": im_kanal[i]} for i, h in enumerate(ECHTE_HANDLES)]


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
    s = nur_klasse("Restricted adult content", 3)
    del s["handles"]["Restricted adult content"]
    c.wirft("E7 handles ohne die Klasse", lambda: m.waehle(s, jetzt), V, ("handles",))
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
    s = echter_stand()
    s["klassen"]["Restricted adult content"] = "drei"
    c.wirft("E9 klassen-Wert keine Zahl", lambda: m.waehle(s, jetzt), V, ("keine Zahl",))
    s = echter_stand()
    s["ziel_leer"]["Restricted adult content"] = "3"
    c.wirft("E9 ziel_leer-Wert keine Zahl", lambda: m.waehle(s, jetzt), V, ("keine Zahl",))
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
    c.gleich("F1c Trockenlauf-Ausgabe: jede Zeile nennt Handle, Klasse, Tag, Aktion und Kanalstatus", [("würde taggen" in z, "google-gesperrt-adult" in z, "im Kanal:" in z) for z in zeilen], [(True, True, True)] * 4)
    c.gleich("F1c Kanalstatus je Handle (ja, nein, nein, ja)", [z.rsplit("im Kanal: ", 1)[1] for z in zeilen], ["ja", "nein", "nein", "ja"])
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
    # F9: scharf ohne Ledger ist ein Programmierfehler
    c.wirft("F9 scharf ohne Ledger", lambda: m.ablauf(urteile, AttrappeShop(m, vier_produkte()), None, scharf=True, ausgabe=keine), ValueError, ("Ledger",))
    # F10: verschiedene Tags am selben Produkt
    led8 = m.Ledger(None)
    shop8 = AttrappeShop(m, vier_produkte()[:1])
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
    f = m.schlusszeile(4, 4, 0, 2, 0, "2026-12-07T13:47Z", False)
    c.gleich("U2 Schlusszeile Trockenlauf (festes Format)", f, "GOOGLE-URTEILE: 4 Urteile ohne Ziel · 4 würde taggen · 0 schon getaggt · 2 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z")
    f = m.schlusszeile(4, 3, 1, 0, 2, "2026-12-07T13:47Z", True)
    c.gleich("U2 Schlusszeile scharf (festes Format)", f, "GOOGLE-URTEILE: 4 Urteile ohne Ziel · 3 getaggt · 1 schon getaggt · 0 noch im Kanal · 2 unzugeordnet · Stand 2026-12-07T13:47Z")
    muster = re.compile(r"GOOGLE-URTEILE: [0-9]+ Urteile ohne Ziel · [0-9]+ (?:getaggt|würde taggen) · [0-9]+ schon getaggt · [0-9]+ noch im Kanal · [0-9]+ unzugeordnet · Stand [0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z")
    c.wahr("U2 beide Fassungen passen auf das Muster, das der Aufseher abgreift", muster.fullmatch(m.schlusszeile(1, 1, 0, 0, 0, "2026-12-07T13:47Z", True)) and muster.fullmatch(m.schlusszeile(0, 0, 0, 0, 0, "2026-12-07T13:47Z", False)))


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
            return {"data": {"productByHandle": {"id": "gid://shopify/Product/1", "handle": v["h"], "status": "ACTIVE", "tags": ["a", "B"], "publishedOnPublication": True}}}
        if "product(id" in q:
            return {"data": {"product": {"id": v["id"], "handle": "x", "status": "DRAFT", "tags": [], "publishedOnPublication": False}}}
        if "tagsAdd" in q:
            return {"data": {"tagsAdd": {"node": {"id": v["id"]}, "userErrors": [] if v["id"] != "gid://shopify/Product/FEHLER" else [{"field": ["id"], "message": "Probe-Fehler"}]}}}
        if "tagsRemove" in q:
            return {"data": {"tagsRemove": {"node": {"id": v["id"]}, "userErrors": []}}}
        raise AssertionError("unerwartete Anfrage: " + q[:60])
    with patcht(m, gql=fake):
        s = m.Shop()
        c.gleich("S1 lies_handle: Produkt", s.lies_handle("probe-1"), {"id": "gid://shopify/Product/1", "handle": "probe-1", "status": "ACTIVE", "tags": ["a", "B"], "im_kanal": True})
        c.gleich("S1 lies_handle fragt nach der Google-Publikation (publishedOnPublication)", (aufrufe[-1][1], "publishedOnPublication(publicationId:$p)" in aufrufe[-1][0]),
                 ({"h": "probe-1", "p": "gid://shopify/Publication/302872297857"}, True))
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


def gruppe_aufrufe(m, c):
    """main() des echten Moduls gegen eine Attrappe: Reihenfolge der Ausgabe, Exit-Codes, letzte Zeile, kein Schreiben im Trockenlauf."""
    with wegwerf_verzeichnis() as td:
        stand_pfad, ledger_pfad = os.path.join(td, "stand.json"), os.path.join(td, "ledger.tsv")
        with open(stand_pfad, "w", encoding="utf-8") as f:
            json.dump(echter_stand(), f)

        def lauf(argv, scharf, shop, stand_datei=stand_pfad):
            puffer = io.StringIO()
            alt = os.environ.get("SCHARF")
            if scharf:
                os.environ["SCHARF"] = "1"
            else:
                os.environ.pop("SCHARF", None)
            try:
                with patcht(m, STAND_PFAD=stand_datei, LEDGER_PFAD=ledger_pfad, neuer_shop=lambda: shop, jetzt_utc=lambda: JETZT_T), contextlib.redirect_stdout(puffer):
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
        c.gleich("N0 keine Urteile: Exit 0, nichts gelesen, nichts geschrieben, kein Ledger angelegt", (rc, shop.lese, shop.schreib, os.path.exists(ledger_pfad)), (0, [], [], False))
        c.gleich("N0 keine Urteile: Schlusszeile mit Nullen", z[-1], "GOOGLE-URTEILE: 0 Urteile ohne Ziel · 0 getaggt · 0 schon getaggt · 0 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z")
        shop = AttrappeShop(m, vier_produkte())
        rc, z = lauf([], False, shop)
        c.gleich("N1 Trockenlauf: Exit 0, nichts geschrieben, kein Ledger angelegt", (rc, shop.schreib, os.path.exists(ledger_pfad)), (0, [], False))
        c.gleich("N1 Trockenlauf: die LETZTE Zeile ist die Schlusszeile im festen Format",
                 z[-1], "GOOGLE-URTEILE: 4 Urteile ohne Ziel · 4 würde taggen · 0 schon getaggt · 2 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z")
        c.wahr("N1 Trockenlauf: Kopfzeile nennt TROCKENLAUF und das Alter des Stands", z[0].startswith("GOOGLE-URTEILE · TROCKENLAUF") and "11.2 h alt" in z[0])
        c.wahr("N1 Trockenlauf: nur die Schlusszeile beginnt mit «GOOGLE-URTEILE: »", sum(1 for x in z if x.startswith("GOOGLE-URTEILE: ")) == 1)
        shop = AttrappeShop(m, vier_produkte())
        rc, z = lauf([], True, shop)
        c.gleich("N2 scharf: Exit 0, vier tagsAdd, Ledger mit vier Zeilen", (rc, len(shop.schreib), len(open(ledger_pfad, encoding="utf-8").read().splitlines())), (0, 4, 4))
        c.gleich("N2 scharf: Schlusszeile «4 getaggt»", z[-1], "GOOGLE-URTEILE: 4 Urteile ohne Ziel · 4 getaggt · 0 schon getaggt · 2 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z")
        rc, z = lauf([], True, shop)
        c.gleich("N3 zweiter scharfer Lauf: Exit 0, nichts erneut geschrieben, Ledger unverändert", (rc, len(shop.schreib), len(open(ledger_pfad, encoding="utf-8").read().splitlines())), (0, 4, 4))
        c.gleich("N3 zweiter Lauf: «4 schon getaggt»", z[-1], "GOOGLE-URTEILE: 4 Urteile ohne Ziel · 0 getaggt · 4 schon getaggt · 2 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z")
        rc, z = lauf(["--zurueck"], False, shop)
        c.gleich("N4 Rückweg ohne SCHARF: Trockenlauf (Exit 0, keine neue Schreibabfrage)", (rc, len(shop.schreib)), (0, 4))
        c.wahr("N4 Rückweg: eigene Schlusszeile", z[-1].startswith("GOOGLE-URTEILE-ZURUECK: 4 eigene Tags laut Ledger · 4 würde entfernen"))
        rc, z = lauf(["--zurueck"], True, shop)
        c.gleich("N5 Rückweg scharf: Exit 0, vier tagsRemove", (rc, [s[0] for s in shop.schreib].count("tagsRemove")), (0, 4))
        c.wahr("N5 Rückweg: Schlusszeile «4 entfernt»", z[-1].startswith("GOOGLE-URTEILE-ZURUECK: 4 eigene Tags laut Ledger · 4 entfernt"))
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
        rc, z = lauf([], True, AttrappeShop(m, vier_produkte(), vergisst=True))
        c.wahr("N10 Rücklesen negativ: Exit 2, die letzte Zeile ist trotzdem die Schlusszeile, davor steht das Handle",
               rc == 2 and z[-1].startswith("GOOGLE-URTEILE: 4 Urteile ohne Ziel · 0 getaggt") and any("RÜCKLESEN NEGATIV" in x and ECHTE_HANDLES[0] in x for x in z))
        # kein Token: das ECHTE neuer_shop() verweigert (Exit 3), bevor irgendetwas gelesen oder geschrieben wird
        alt_env = os.environ.pop("SHOPIFY_ADMIN_TOKEN", None)
        try:
            puffer = io.StringIO()
            with patcht(m, STAND_PFAD=stand_pfad, LEDGER_PFAD=ledger_pfad, TOKEN_DATEI=os.path.join(td, "kein-token.txt"), jetzt_utc=lambda: JETZT_T), contextlib.redirect_stdout(puffer):
                rc = m.main([])
        finally:
            if alt_env is not None:
                os.environ["SHOPIFY_ADMIN_TOKEN"] = alt_env
        zeilen = puffer.getvalue().rstrip("\n").splitlines()
        c.gleich("N13 kein Token: Exit 3, genau eine Zeile (der Grund), kein Shopify-Zugriff", (rc, len(zeilen), zeilen[-1].startswith("⛔ GOOGLE-URTEILE VERWEIGERT: kein Shop-Token")), (3, 1, True))
        # Tabellenklasse mit benannten Zielen: Info-Zeile, nichts genommen, Exit 0
        benannt = stand_mit(lambda x: x["ziel_leer"].pop("Restricted adult content"))
        pfad4 = os.path.join(td, "benannt.json")
        with open(pfad4, "w", encoding="utf-8") as f:
            json.dump(benannt, f)
        shop = AttrappeShop(m, vier_produkte())
        rc, z = lauf([], False, shop, stand_datei=pfad4)
        c.gleich("N14 Meldungen mit benannten Zielen: Exit 0, nur das «Adult-oriented»-Urteil, Info-Zeile statt Urteil", (rc, shop.lese, any(x.lstrip().startswith("Info: «Restricted adult content» 3 Meldung(en)") for x in z)),
                 (0, [ECHTE_HANDLES[3]], True))
        # Shopify beim Lesen nicht erreichbar → Exit 3 vor jedem Schreiben
        class Taub(AttrappeShop):
            def lies_handle(self, handle):
                raise m.ShopFehler("Probe: Verbindung abgelehnt")
        taub = Taub(m, vier_produkte())
        rc, z = lauf([], True, taub)
        c.gleich("N11 Shopify beim Lesen nicht erreichbar: Exit 3 mit Grund, kein Schreiben", (rc, taub.schreib, "Probe: Verbindung abgelehnt" in z[-1]), (3, [], True))
        # unzugeordnete Klasse → in der Schlusszeile, ⚠️-Zeile davor, kein Schreiben dafür
        s = stand_mit(lambda x: (x["klassen"].update({"Guns and Parts": 3}), x["handles"].update({"Guns and Parts": ["g-1", "g-2", "g-3"]}), x["ziel_leer"].update({"Guns and Parts": 3})))
        pfad3 = os.path.join(td, "unbekannt.json")
        with open(pfad3, "w", encoding="utf-8") as f:
            json.dump(s, f)
        shop = AttrappeShop(m, vier_produkte())
        rc, z = lauf([], False, shop, stand_datei=pfad3)
        c.gleich("N12 unbekannte Klasse: Exit 0, Zahl in der Schlusszeile, Namen in einer ⚠️-Zeile, nichts dafür geschrieben/gelesen", (rc, z[-1].split(" · ")[4], any(x.lstrip().startswith("⚠️ UNZUGEORDNET «Guns and Parts»") for x in z), "g-1" in shop.lese),
                 (0, "1 unzugeordnet", True, False))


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
        c.wahr("V2 Takt: nur wenn das Log älter als 21600 s ist", '-gt 21600' in block)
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

    def produkt(i, tags):
        return {"id": f"gid://shopify/Product/{100 + i}", "handle": ECHTE_HANDLES[i], "status": "ACTIVE", "tags": tags, "publishedOnPublication": i in (0, 3)}

    def ok(daten):
        return (200, json.dumps({"data": daten}))
    lesen = [ok({"productByHandle": produkt(i, ["dropship"])}) for i in range(4)]
    schreiben = []
    for i in range(4):
        schreiben.append(ok({"tagsAdd": {"node": {"id": f"gid://shopify/Product/{100 + i}"}, "userErrors": []}}))
        schreiben.append(ok({"product": produkt(i, ["dropship", "google-gesperrt-adult"])}))
    schluss = "GOOGLE-URTEILE: 4 Urteile ohne Ziel · {} · 0 schon getaggt · 2 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z"
    with wegwerf_verzeichnis() as td:
        stand, ledger = os.path.join(td, "stand.json"), os.path.join(td, "ledger.tsv")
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
                with patcht(m, API_URL=url, _ssl_kontext=lambda: None, lies_token=lambda: token, STAND_PFAD=stand, LEDGER_PFAD=ledger, jetzt_utc=lambda: JETZT_T,
                            time=FalscheZeit()), contextlib.redirect_stdout(puffer):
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
        c.gleich("K3 Schlusszeile «4 schon getaggt»", z[-1], "GOOGLE-URTEILE: 4 Urteile ohne Ziel · 0 getaggt · 4 schon getaggt · 2 noch im Kanal · 0 unzugeordnet · Stand 2026-12-07T13:47Z")
        # Shopify lehnt das Tag ab (userErrors) UND das Rücklesen zeigt es nicht: Exit 2 mit Handle, nichts im Ledger
        os.remove(ledger)
        abgelehnt = lesen[:1] + [ok({"tagsAdd": {"node": None, "userErrors": [{"field": ["id"], "message": "Probe-Ablehnung"}]}}), ok({"product": produkt(0, ["dropship"])})]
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

    def lauf(td, name, skript, ticks=1, alt_s=7 * 3600, kurz=None):
        wurzel = os.path.join(td, name)
        os.makedirs(os.path.join(wurzel, "automation"))
        os.makedirs(os.path.join(wurzel, "marken"))
        os.makedirs(os.path.join(wurzel, "dropship"))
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
                    f"g.STAND_PFAD = {stand!r}; g.LEDGER_PFAD = {os.path.join(wurzel, 'dropship', 'led.tsv')!r}\n"
                    "g.jetzt_utc = lambda: g.datetime.datetime(2026, 12, 8, 2, 0)\n"
                    "sys.exit(g.main([]))\n")
        rc, a, log = lauf(td, "token", echtes_skript)
        w = warnung(a)
        c.gleich("B6 echtes Skript ohne Token-Datei: eine ⚠️-Zeile mit dem Grund «kein Shop-Token», der Aufseher läuft weiter", (len(w), len(w) == 1 and "VERWEIGERT: kein Shop-Token" in w[0], a[-1], rc),
                 (1, True, "[ENDE]", 0))
        c.wahr("B6 nichts geschrieben: weder Ledger noch Schlusszeile", not os.path.exists(os.path.join(td, "token", "dropship", "led.tsv")) and not any(z.startswith("GOOGLE-URTEILE: ") for z in a))


def faelle(m):
    """Alle Kanarienvögel gegen EIN Modul (das echte oder einen Mutanten). → (Zahl der Prüfungen, Befunde)."""
    c = Pruefer()
    for gruppe in (gruppe_auswahl, gruppe_ausschluss, gruppe_unzugeordnet, gruppe_tore, gruppe_ablauf, gruppe_zurueck, gruppe_zurueck_fehler, gruppe_ledger, gruppe_umgebung,
                   gruppe_http, gruppe_transport, gruppe_shop, gruppe_durchsetzer, gruppe_kreuz):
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
]


def mutationsprobe():
    """Jede Schutzbedingung wird im Programmkopf einer KOPIE gebrochen; der Selbsttest der Kopie MUSS fallen. → (erkannt, Fehlerliste)."""
    kopf = kopf_quelle()
    erkannt, fehler = 0, []
    for name, alt, neu in MUTANTEN:
        n = kopf.count(alt)
        if n != 1:
            fehler.append(f"Mutant «{name}»: Muster steht {n}× im Programmkopf (muss genau 1× stehen)")
            continue
        try:
            m = lade_kopf(kopf.replace(alt, neu, 1))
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
    try:
        n1, f1 = faelle(echt)
        n2, f2 = echt_faelle(echt)
        # Kontrolle: der Programmkopf allein (ungeändert) besteht dieselben Kanarienvögel — sonst zählt kein «erkannt»
        _n3, f3 = faelle(lade_kopf(kopf_quelle(), "kontrolle"))
        erkannt, fm = mutationsprobe()
    finally:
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
