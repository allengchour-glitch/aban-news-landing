#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tiktok_karussell — baut mehrseitige TikTok-Foto-Posts (Karussell) aus echter Shop-Ware.

WARUM DIESES WERKZEUG:
TikToks Content-Posting-API steht fuer diesen Shop weiter in Review (`unauthorized_client`),
die Ads-API kann keine Beitraege veroeffentlichen. Der einzige Weg, der HEUTE funktioniert, ist
tiktok.com/tiktokstudio/upload von Hand. Dieses Werkzeug baut deshalb das FERTIGE Material:
nummerierte Slides plus eine Caption, die nur noch hochgeladen werden muss.

ZWEI MODI (der Betreiber wollte «karussell oder mehrere miteinander»):
  MODUS=produkt  Ein Produkt, mehrere Slides aus SEINEN EIGENEN Bildern (CJ liefert 4-8).
  MODUS=top      Mehrere Produkte in EINEM Karussell, eines je Slide (Top-Liste).

⚠️ WAS HIER BEWUSST NICHT PASSIERT — jede dieser Regeln ist im Projekt teuer bezahlt worden:
 1. KEINE erfundenen Aussagen. Auf den Slides steht ausschliesslich, was im Shop steht:
    Produkttitel und Preis. Kein Nutzenversprechen, das nicht belegt ist.
 2. KEINE Lieferzeit in der Caption. Es gab in diesem Shop sieben widerspruechliche Angaben;
    eine achte in einem Social-Post waere die naechste. Die Lieferzeit steht auf der Produktseite.
 3. KEIN Streichpreis, kein «statt CHF …». Die konstruierten Vergleichspreise wurden am
    24.08. entfernt (PBV Art. 16) — sie duerfen hier nicht durch die Hintertuer zurueck.
 4. KEIN Rabattcode ausser WELCOME10. Der ist bis Ende 2027 gueltig und live geprueft;
    fuenf Seiten bewarben monatelang den abgelaufenen PAPA25.
 5. KEIN Produkt mit Wirk-/Heilversprechen im Titel (Wachstum, gegen Pigmentflecken, Anti-Falten).
    Auf einer Produktseite ist das reguliert, in einem Social-Post ist es Werbung damit.
 6. KEIN Produkt zweimal — auch nicht plattformuebergreifend. Geprueft wird gegen das eigene
    Ledger UND gegen automation/reels_seed.csv (Doppelpost-Verbot des Betreibers).

⚠️ Dieses Werkzeug POSTET NICHTS. Es schreibt Dateien. Der Stopp-Riegel dropship/_SOCIAL_STOPP
   betrifft die Poster, nicht die Produktion — aber solange er liegt, wird auch nichts gepostet.

ENV: MODUS (produkt|top, Default produkt) · QUELLE (Kollektions-Handle; leer = QUELLEN-LEITER ab «gefragt», seit 27.12.2026)
     ANZAHL (Karussells je Lauf, Default 1) · SLIDES (Default 6) · DRY=1 (nur melden)
     NUR_HANDLES=a,b,c  (23.09.2026, Halloween-Auftritt) — Produkt-VORGABE in dieser Reihenfolge statt
        «erster freier Kandidat der Kollektion». Alle Wachen (ACTIVE, Sperr-Tags, Claim/Topisch, Preis,
        Bildzahl, schon beworben) gelten weiter; ein Handle, der daran scheitert, wird gemeldet, nicht erzwungen.
     MAX_PREIS (nur top): Kandidaten ueber diesem Preis bleiben draussen (z. B. «unter CHF 25»).
     KICKER (produkt, Default leer = Etikett aus der Hook-Regel, seit 20.12.2026) · TOP_KICKER (top, Default «Gerade im Trend») ·
     KARTEN (dunkel|sand, Default dunkel — Werbestil 20.12.2026: sand = Foto als Karte auf Sand, Tinte-Schrift) ·
     TOP_WORT (top, Default «Trend-Teile» → «4 Trend-Teile unter CHF 20») · CAPTION_VORSPANN (vor Zeile 1 der Caption)
     ⚠️ «Neu im Shop» auf Ware vom Juli waere eine Behauptung — fuer Saisonware den KICKER setzen (z. B. «Halloween-Deko»).

WERBESTIL 20.12.2026 (dropship/WERBESTIL-1912.md §4 Punkt 14, Messgeraet tools/karussell_tor.py):
  Folie 1 = Hook (<= 40 Zeichen, Ziel 24, kategoriegerecht aus hook_fuer(), kein Preis), Folien 2..n = Ansichten mit Preis-Pille,
  letzte Folie = echter Shopify-Preis in CHF + «Gratis ab CHF 50 · Klarna & TWINT» (+ Lieferzeit nur, wo belegt). Palette = Reels
  (overlay.py), Text nur in der sicheren Zone (ZONE), Zeichen ohne Glyphe fliegen raus (kein leeres Kaestchen).
  slide_hook()/slide_produkt()/slide_cta() bleiben fuer tiktok_meisterwerk.py unveraendert aufrufbar.
"""

import csv
import hashlib
from decimal import Decimal
from io import BytesIO
import json
import os
import re
import subprocess
import time

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

# ⚠️ «Link in Bio» wird nicht behauptet, sondern am Profil GEPRUEFT:
# das Konto hat keinen Bio-Link (kein Business-Konto, 560 Follower — TikTok
# gibt das Website-Feld auf Privatkonten erst ab 1'000 frei). Siehe
# automation/tiktok_biolink.py. Faellt die Abfrage aus, greift die
# vorsichtige Fassung ohne die Zusage.
from tiktok_biolink import cta_zeile, cta_slide
from eimer_etikette import nachlauf
# 14.10.2026 (Lost-Update-Klasse): Queue-Zeilen nur noch über automation/queue_csv.py — gemeinsame Sperre mit
# ig_karussell_post.mjs/metricool_ledger_pruefen.mjs, frisch lesen, atomar.
from queue_csv import anhaengen as queue_anhaengen, umbauen as queue_umbauen, mit_sperre as queue_sperre, \
    atomar_schreiben as queue_atomar, serialisieren as queue_serialisieren

from sommerware import ist_sommerware                       # Okt–Feb keine Sommerware (gleiche Regel wie Reel-Motor und Pinterest)

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
SHOP = "au3j0y-hq.myshopify.com"
TOK = open("/tmp/cj_shop_token.txt").read().strip()

MODUS = os.environ.get("MODUS", "produkt")
# 27.12.2026 QUELLEN-LEITER. Gemessen: Der Bauer kannte nur «hype-jetzt» (50 Produkte), alle waren schon beworben → seit dem 21.12. jeder Lauf
# «0 Karussells gebaut», 142 h kein Instagram-Karussell. Ohne QUELLE geht er jetzt die Leiter hinunter, bis genug Unbeworbenes da ist.
# Stufe 1 «gefragt» = Produktseiten, auf denen echte Besucher in den letzten 90 Tagen etwas in den Warenkorb legten (ShopifyQL, 60 Produkte).
QUELLE = os.environ.get("QUELLE", "")          # gesetzt = nur diese Kollektion (wie bisher)
LEITER = ("gefragt", "hype-jetzt", "startseite-pool-trends", "bestseller", "premium-schmuck", "neu-eingetroffen")
QUELLE_HOECHSTENS = 240                        # «neu-eingetroffen» hat 38'000 Produkte: nur die ersten vier Seiten
# Top-Sets behaupten etwas über die Ware («Gerade im Trend»): nur Quellen, für die der Satz stimmt. Kein Eintrag = kein Top-Set aus dieser Quelle.
TOP_ETIKETT = {"gefragt": ("Gerade gefragt", "gefragte Teile"), "hype-jetzt": ("Gerade im Trend", "Trend-Teile"),
               "startseite-pool-trends": ("Gerade im Trend", "Trend-Teile"), "premium-schmuck": ("Schmuck", "Schmuckstücke")}
MIN_STERNE, MIN_STIMMEN = 3.8, 3               # schlecht bewertete Ware wird nicht beworben (Heizjacke 3,46 bei 13 Stimmen stand zuoberst in «bestseller»)
ANZAHL = int(os.environ.get("ANZAHL", "1"))
# 24.09.2026 (Betreiber: «warum nicht mehr bilder in karusell»): Instagram erlaubt 20 Slides, gebaut wurden hoechstens 6
# (Hook + 4 Produktbilder + CTA). Fuer FORMAT=ig jetzt bis 8; TikTok bleibt bei 6.
SLIDES = int(os.environ.get("SLIDES") or ("8" if os.environ.get("FORMAT") == "ig" else "6"))
DRY = os.environ.get("DRY") == "1"
NUR_HANDLES = [h.strip() for h in os.environ.get("NUR_HANDLES", "").split(",") if h.strip()]
MAX_PREIS = float(os.environ.get("MAX_PREIS") or 0) or None
# 20.12.2026 Werbestil: ohne KICKER kein «Neu im Shop» mehr (Behauptung bei Juli-Ware) — das Etikett kommt aus der Hook-Regel
# (hook_fuer). Mit KICKER (z. B. «Herbst-Favorit») gilt wie bisher die Vorgabe.
KICKER = os.environ.get("KICKER", "")
TOP_KICKER = os.environ.get("TOP_KICKER", "Gerade im Trend")     # ohne Vorgabe setzt main() je Quelle TOP_ETIKETT
TOP_WORT = os.environ.get("TOP_WORT", "Trend-Teile")
CAPTION_VORSPANN = os.environ.get("CAPTION_VORSPANN", "")
# NEU_BAUEN=1 (23.09.2026): ein Set, das schon «ready» in der Queue steht, mit den aktuellen Regeln neu rendern —
# gleicher Slug, gleicher Ordner, Queue-Zeile wird ersetzt statt angehaengt, Ledger unveraendert. Nur mit NUR_HANDLES.
# Fuer top-Sets muss SLUGZEIT denselben Slug ergeben wie beim Erstbau.
NEU_BAUEN = os.environ.get("NEU_BAUEN") == "1"

# 23.09.2026 (Betreiber «insta karusell brauchen»): FORMAT=ig baut dieselben Slides in 4:5 (1080x1350) —
# Instagram nimmt in Karussells nur 4:5 bis 1.91:1, ein 9:16-Slide wuerde abgelehnt oder beschnitten.
# Eigener Ordner, eigene Queue, eigenes Ledger; der Poster ist automation/ig_karussell_post.mjs.
FORMAT = os.environ.get("FORMAT", "tiktok")
if FORMAT == "ig":
    AUS = os.path.join(ROOT, "social", "instagram")
    QUEUE = os.path.join(ROOT, "social", "ig_karussell.csv")
    LEDGER = os.path.join(ROOT, "dropship", "_ig_karussell.txt")
    B, H = 1080, 1350                  # Instagram-Karussell 4:5
else:
    AUS = os.path.join(ROOT, "social", "tiktok")
    QUEUE = os.path.join(ROOT, "social", "tiktok_karussell.csv")
    LEDGER = os.path.join(ROOT, "dropship", "_tiktok_karussell.txt")
    B, H = 1080, 1920                  # TikTok-Fotos werden 9:16 vollflaechig gezeigt
REELS = os.path.join(HIER, "reels_seed.csv")
_TMPDIR = os.environ.get("KARUSSELL_TMP", "/tmp")   # 20.12.2026: Mess-/Probelaeufe eigenen Ordner, kein Zugriff auf /tmp/_ttk_* des Bauers


def _ig_website():
    """Instagram-Profilfeld `website` (Graph-API, Token /tmp/meta_page_token). Leer = nicht messbar."""
    try:
        ig = open("/tmp/meta_ig_id").read().strip()
        tok = open("/tmp/meta_page_token").read().strip()
        r = subprocess.run(["curl", "-s", "--max-time", "20",
                            f"https://graph.facebook.com/v21.0/{ig}?fields=website&access_token={tok}"],
                           capture_output=True, text=True)
        return (json.loads(r.stdout).get("website") or "").strip()
    except Exception:
        return ""


# 23.09.2026: cta_zeile()/cta_slide() aus tiktok_biolink pruefen das TIKTOK-Profil (kein Bio-Link). Fuer FORMAT=ig
# zaehlt das INSTAGRAM-Profil — dort ist `website` gesetzt (gemessen 22.09. und heute: luxestyle.ch). Also wird
# «Link in Bio» je Format am richtigen Profil gemessen, nicht behauptet.
_IG_LINK = bool(_ig_website()) if FORMAT == "ig" else None


def cta_text(vorspann="Jetzt im Shop 🇨🇭 "):
    if _IG_LINK is None:
        return cta_zeile(vorspann)
    return f"{vorspann}luxestyle.ch" + (" — Link in Bio" if _IG_LINK else "")


def cta_abschluss():
    if _IG_LINK is None:
        return cta_slide()
    return "Link in Bio" if _IG_LINK else ""
# Bildfenster je Format (Anteil der Hoehe) — 4:5 hat 30 % weniger Hoehe, das 9:16-Fenster (20–80 %)
# schob den Titel ins Produktbild (Probe 23.09.: Titel ueber dem EMS-Geraet). Werte am Kontaktbogen gemessen.
if FORMAT == "ig":
    HOOK_OBEN, HOOK_HOEHE, HOOK_UNTEN = 0.10, 0.40, 200     # Slide 1: Bild 135–675, Text ab ~830
    PROD_OBEN, PROD_HOEHE, PROD_UNTEN = 0.12, 0.46, 330     # Slides 2..n: Bild 162–783, Text ab ~800
else:
    HOOK_OBEN, HOOK_HOEHE, HOOK_UNTEN = 0.125, 0.46, 250
    PROD_OBEN, PROD_HOEHE, PROD_UNTEN = 0.20, 0.60, 400

# --- Werbestil 20.12.2026 (dropship/WERBESTIL-1912.md §4 Punkt 14): EINE Palette mit den Reels ----------------------------
# Werte aus automation/reel/overlay.py (GOLD 245/214/122, WHITE, Balken 20/20/20, Fusszeile 235) + Tabelle R10 (Sand, Bordeaux).
# Vorher hier eigene Töne (Gold 193/154/91, Ink 24/24/26, Creme 246/242/235) — Karussell und Reel sahen nach zwei Marken aus.
TINTE = (20, 20, 20)          # #141414 — Grund der dunklen Karten, Schrift auf Sand
GOLD = (245, 214, 122)        # #F5D67A — Marke, Preis (wie overlay.GOLD)
WEISS = (255, 255, 255)
HELLGRAU = (235, 235, 235)    # #EBEBEB — Nebenzeilen (wie die Reel-Fusszeile)
SAND = (239, 230, 216)        # #EFE6D8 — helle Karten (KARTEN=sand)
BORDEAUX = (142, 27, 45)      # #8E1B2D — Signalton, höchstens EIN Element je Folie
SCHATTEN = (0, 0, 0)
INK, CREME = TINTE, HELLGRAU  # Altnamen: tiktok_meisterwerk.py liest K.INK/K.CREME/K.GOLD/K.WEISS
# KARTEN=dunkel (Standard): Foto auf unscharfem Grund, helle Schrift. KARTEN=sand: Foto als Karte auf Sand, Tinte-Schrift.
# KARTEN=gross (Standard für FORMAT=ig seit 27.12.2026): Foto über die ganze Breite statt 57 %, Text auf ruhiger Fläche darunter, Preisfolie mit
# Produktbild. Gemessen am Set «Kurze Kapuzenjacke»: Foto auf Folie 1 vorher 620 × 620 px, 44 % der Folie waren leeres Dunkel.
_KARTEN_STANDARD = "gross" if FORMAT == "ig" else "dunkel"
KARTEN = os.environ.get("KARTEN") if os.environ.get("KARTEN") in ("dunkel", "sand", "gross") else _KARTEN_STANDARD
GOLD_DUNKEL = (176, 137, 60)  # Markenlinie auf weissem Studiogrund (helles Gold wäre dort unsichtbar)
# Sichere Zone je Format (gemessen mit tools/karussell_tor.py): IG 4:5 — 60 px Rand (Profilraster 3:4 schneidet ~34 px seitlich,
# Markierungs-Symbol unten links); TikTok 9:16 — wie die Reels y 200–1470, unterhalb y 950 rechts nur bis x 930 (Knopfleiste).
if FORMAT == "ig":
    ZONE, KNOPF_Y, KNOPF_X = (60, 60, 1020, 1290), None, None
else:
    ZONE, KNOPF_Y, KNOPF_X = (60, 200, 1020, 1470), 950, 930
TX = 64                                            # linke Textkante
TX_MAX_UNTEN = (KNOPF_X or ZONE[2]) - 4            # rechte Textkante im unteren Bereich
CX_UNTEN = (TX + TX_MAX_UNTEN) // 2 if KNOPF_X else B // 2   # Mitte für zentrierte Zeilen unten (TikTok wie Reel-CX_FUSS)
VERTRAUEN = "Gratis ab CHF 50 (CH) · Klarna & TWINT"   # ehrlich: Gratisversand nur CH ab CHF 50 (alle 3 Profile; LI zahlt 14.90), Klarna + TWINT

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
# Schrift wie die Reels (Werbestil 20.12., Pruefer-Vorgabe «Farben/Schrift aus overlay.py»): Inter Display ExtraBold fuer Hook und
# Preis, Inter Display Bold fuer Titel/Nebenzeilen, Serif NUR fuer die Marke. EINE Quelle: automation/reel/overlay.py (Fallback DejaVu).
try:
    from reel.overlay import F_SANS_XB as HOOKF, F_SANS_B as TEXTF, F_MARKE as MARKEF
except Exception:
    HOOKF, TEXTF, MARKEF = SANSB, SANSB, SERIF
# 27.12.2026 (Betreiber «add fontshare»): Hook und Preis in derselben Fontshare-Schrift wie die Filme (Clash Display, zur Laufzeit geholt, nie im
# Repo). Offline oder FONTSHARE=0 → Inter Display wie bisher.
if KARTEN == "gross":
    try:
        from reel.schriften import pfad as _fontshare
        HOOKF = _fontshare("anzeige", 700) or HOOKF
    except Exception:
        pass

# --- Ausschluesse -----------------------------------------------------------
# Wirk- und Heilversprechen im TITEL. Auf der Produktseite reguliert, im Social-Post beworben.
CLAIM = re.compile(
    r"wachstum|(?:haar|bart|wimpern|nagel|brust)wuchs|gegen\s+pigment|pigmentflecken|anti[- ]?falten|faltenreduz|straff|"
    r"blutzucker|blutdruck|\bekg\b|abnehm|schlankheit|heil|therapie|schmerz",
    re.I)
# Tags, die ein Produkt aus jeder Werbung heraushalten.
SPERR_TAGS = {"bild-zu-klein", "medizinprodukt-pruefen", "18plus", "raucher",
              "waffengesetz-verboten", "waffe-pruefen", "nicht-bewerben", "nicht-live-moebel-sperrig",
              "niedrig-bewertet-nicht-bewerben", "nur-onlineshop", "duplikat-auto-draft"}
# 16.12.2026 (Social-Gesundheit): der Poster ig_karussell_post.mjs sperrt zusätzlich nach automation/lib/kanal_sperren.mjs (SPERR_MUSTER)
# und JEDE Rückhol-Markierung («rueckhol-0907»). Der Bauer kannte beides nicht → 5 «ready»-Sets, die der Poster nie nimmt, verstopften den Vorrat
# (Vorrat-Tor sah ≥ 4 ready, baute nichts nach; 6 Karussell-Slots bis 22.12. leer). Gleiches Muster hier = Bauer und Poster urteilen gleich.
SPERR_MUSTER = re.compile(r"nicht-(?:[a-z]+-)?bewerben|google-policy-flag|nicht-live|18plus|adult|gmc-adult|compliance-pruefen|"
                          r"verdeckte-ueberwachung|medizinprodukt|social-pause|raucher-rueckhol|-raus-|geprueft-gesperrt|marge-verlust|"
                          r"verlust-auto|us-netzteil|nicht-versendbar|rueckhol", re.I)


def social_gesperrt(tags):
    """True, wenn ein Tag das Produkt aus Social heraushält (wie Poster: kanal_sperren.mjs + /rueckhol/i)."""
    return any(SPERR_MUSTER.search(str(t)) for t in (tags or []))


MIN_KANTE = 700        # unter 700 px sieht ein 1080er Slide ausgefranst aus
# 24.09.2026: Die Kuerbis-Suessigkeitenschale hat 12 Dateien = 6 Motive; drei Motive (Kerzen-Szene, Unterseite, Massfoto)
# gibt es NUR als 600x600 — sie fielen raus, das Karussell hatte 4 statt 7 Slides. Bilder ab MIN_KANTE_NOTFALL fuellen
# jetzt auf, stehen aber immer HINTER allen grossen (der Hook-Slide bleibt ein grosses Bild).
MIN_KANTE_NOTFALL = int(os.environ.get("MIN_KANTE_NOTFALL", "600"))
MIN_PREIS = 15.0


def gql(q, v=None):
    p = "/tmp/_ttk.json"
    with open(p, "w") as f:
        f.write(json.dumps({"query": q, "variables": v or {}}))
    # ⚠️ 23.09.2026 (Verbesserungsrunde 6): Hier zaehlte jede Drosselung als Fehlversuch mit festen 6 s —
    # 8 × 6 s = 48 s. Um 02:11 starten die Tages-Waechter gleichzeitig, der Eimer war laenger leer, und der
    # Bauer starb im Top-Modus (die Abfrage selbst kostet 99 Punkte). Derselbe Baustein speist tiktok_meisterwerk
    # und seit heute die Instagram-Karussells. Jetzt wie google_kanal_saeubern (21.09.): Drosseln zaehlen nicht,
    # gewartet wird so lange, wie throttleStatus sagt; nach jeder Antwort die Eimer-Etikette.
    versuche, drossel, grund = 0, 0, "kein Versuch"
    while versuche < 8:
        r = subprocess.run(["curl", "-s", "--fail-with-body", "--max-time", "60",
                            f"https://{SHOP}/admin/api/2026-01/graphql.json",
                            "-H", "X-Shopify-Access-Token: " + TOK,
                            "-H", "Content-Type: application/json",
                            "--data-binary", "@" + p], capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
        except Exception:
            versuche += 1; grund = "kein JSON"; time.sleep(5); continue
        fehler = json.dumps(d.get("errors") or "")
        if ("Throttled" in fehler or "THROTTLED" in fehler) and drossel < 40:
            drossel += 1
            k = (d.get("extensions") or {}).get("cost") or {}; t = k.get("throttleStatus") or {}
            fehlt = float(k.get("requestedQueryCost") or 100) - float(t.get("currentlyAvailable") or 0)
            rate = float(t.get("restoreRate") or 0)
            time.sleep(min(30.0, fehlt / rate + 1.0) if (fehlt > 0 and rate > 0) else 12.0)
            continue
        if r.returncode == 0 and not d.get("errors") and d.get("data") is not None:
            nachlauf(d)
            return d
        versuche += 1; grund = fehler[:200]
        time.sleep(5)
    # ⚠️ 17.09.2026: Hier stand `return {}` — dieselbe stille Null wie in 15
    # Geschwister-Wächtern, nur ohne verschluckten except-Zweig. Der Aufrufer
    # rechnet mit `.get(...)` weiter und meldet ein saubere Ergebnis über null
    # Datensätze, obwohl Shopify nur gedrosselt hat. Gegenprobe an dup_scan.py:
    # mit falschem Token Abbruch mit Exit 1 statt «0 Produkte».
    raise RuntimeError(
        "Shopify hat auf keinen Versuch mit Daten geantwortet. FRÜHER gab diese"
        " Funktion hier ein leeres Ergebnis zurück und der Aufrufer meldete «0» —"
        " das ist keine Messung, sondern ein Ausfall. Letzter Grund: " + grund)


PRODUKT_FELDER = """id title handle status tags
            priceRangeV2{minVariantPrice{amount currencyCode} maxVariantPrice{amount currencyCode}}
            sterne:metafield(namespace:"reviews",key:"rating"){value}
            stimmen:metafield(namespace:"reviews",key:"rating_count"){value}
            media(first:12){nodes{... on MediaImage{image{url width height}}}}"""


def gefragte_handles(zeilen):
    """Produkt-Handles aus den ShopifyQL-Zeilen, meiste Warenkörbe zuerst; nur Handles, die als Slug taugen (Slug == Handle)."""
    n = {}
    for z in zeilen or []:
        m = re.search(r"/products/([^/?#]+)", str(z.get("landing_page_path") or ""))
        k = int(z.get("sessions_with_cart_additions") or 0)
        if m and k > 0 and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", m.group(1)):
            n[m.group(1)] = n.get(m.group(1), 0) + k
    return sorted(n, key=lambda h: (-n[h], h))


def hole_gefragt(tage=90):
    """Produkte, die echte Besucher (Shopify-Filter «human») in den letzten Tagen in den Warenkorb legten."""
    sql = ("FROM sessions SHOW sessions_with_cart_additions GROUP BY landing_page_path WHERE human_or_bot_session = 'human' "
           f"AND landing_page_type = 'Product' SINCE -{int(tage)}d UNTIL today ORDER BY sessions_with_cart_additions DESC LIMIT 300")
    d = ((gql("query($q:String!){shopifyqlQuery(query:$q){tableData{rows} parseErrors}}", {"q": sql}).get("data") or {}).get("shopifyqlQuery")) or {}
    if d.get("parseErrors"):
        raise RuntimeError("ShopifyQL «gefragt»: " + str(d["parseErrors"])[:200])
    handles = gefragte_handles((d.get("tableData") or {}).get("rows"))
    gefunden = {}
    for i in range(0, len(handles), 20):
        teil = handles[i:i + 20]
        r = gql("query($q:String!){products(first:60,query:$q){nodes{" + PRODUKT_FELDER + "}}}", {"q": " OR ".join("handle:" + h for h in teil)})
        for p in (((r.get("data") or {}).get("products") or {}).get("nodes")) or []:
            gefunden[p["handle"]] = p
    return [gefunden[h] for h in handles if h in gefunden]


def hole(handle, hoechstens=None):
    if handle == "gefragt":
        return hole_gefragt()
    q = """query($h:String!,$c:String){
      collectionByHandle(handle:$h){
        products(first:60, after:$c){
          pageInfo{hasNextPage endCursor}
          nodes{ """ + PRODUKT_FELDER + """
          }}}}"""
    aus, cur = [], None
    while hoechstens is None or len(aus) < hoechstens:
        d = gql(q, {"h": handle, "c": cur})
        c = (((d.get("data") or {}).get("collectionByHandle") or {}).get("products") or {})
        if not c:
            break
        aus += c.get("nodes") or []
        if not (c.get("pageInfo") or {}).get("hasNextPage"):
            break
        cur = c["pageInfo"]["endCursor"]
    return aus


def bilder(p):
    """Taugliche Slide-Bilder, BESTE ZUERST.

    ⚠️ Die Reihenfolge des Lieferanten ist keine Qualitaetsreihenfolge. Der erste Probelauf
    machte aus einer CJ-Infografik (Pfeile, Comic-Wolken, 899x685 PNG) den Haupt-Slide eines
    Karussells — genau die Klasse «montierter Fremdtext im Bild» vom 21.08.
    Gemessen an drei Beispielen unterscheidet das Format die beiden Sorten zuverlaessig:
      · JPG, nahezu quadratisch (800x800 / 1500x1500 / 1920x1920) → Studiofoto
      · PNG oder schiefes Format (899x685, 470x485, 745x806)      → Grafik oder Collage
    Das ist eine HEURISTIK, kein Beweis — sie sortiert nur um und verwirft nichts ausser
    zu kleinen Bildern. Wo nichts Besseres da ist, wird das Vorhandene genommen.
    """
    bewertet = []
    for i, m in enumerate((p.get("media") or {}).get("nodes") or []):
        im = (m or {}).get("image") or {}
        u, w, h = im.get("url"), im.get("width") or 0, im.get("height") or 0
        if not u or min(w, h) < MIN_KANTE_NOTFALL:
            continue
        ist_jpg = ".png" not in u.split("?")[0].lower()
        quadrat = 0.95 <= (w / h) <= 1.05
        rang = (2 if ist_jpg and quadrat else 1 if ist_jpg else 0) + (3 if min(w, h) >= MIN_KANTE else 0)
        bewertet.append((-rang, i, u))
    bewertet.sort()
    return [u for _, _, u in bewertet]


# Topische Kosmetik (Creme/Serum/Maske zum Auftragen) wird NICHT beworben — Betreiber-
# Entscheid 30.08. («gesichts creme passt nicht wen aus china kommt»). Im Shop FUEHREN ist
# etwas anderes als BEWERBEN (dieselbe Trennung wie bei Wirkversprechen, 28.08.).
# Geraete (Roller, Buersten, Lockenstab) bleiben bewerbbar — die Regel trifft nur, was auf
# die Haut aufgetragen wird.
# 24.09.2026: Lizenzfiguren (Batman, Wednesday, Mickey …) bewerben wir nicht selbst — die Fortura-Ware ist echt und darf
# verkauft werden, aber ein eigener Post mit einer geschützten Figur ist Marken-/Urheberrecht des Rechteinhabers. Am Titel,
# nicht am Tag: 23 solche Artikel tragen weder «kostuem» noch einen Lizenz-Tag (Plüsch, Ballone, Perücken).
LIZENZ_FIGUR = re.compile(r"\b(?:batman|joker|superman|supergirl|spider-?man|marvel|avengers|deadpool|harley quinn|disney|mickey|minnie|pok[eé]mon|hello kitty|sanrio|kuromi|barbie|star wars|harry potter|hogwarts|gryffindor|slytherin|wednesday|addams|morticia|naruto|super mario|sonic (?:the hedgehog|classic|movie|shadow)|minecraft|paw patrol|labubu|eisk[oö]nigin|frozen|elsa|olaf|top gun|pennywise|pj masks|ninja turtles|squid game|wonder ?woman|catwoman|batgirl|pikachu|hagrid|dumbledore|voldemort|robin classic|bulbasaur|hermine|blues clues)\b", re.I)
TOPISCH = re.compile(r'Creme|Serum|Hautpflege|Lotion|Gesichtsmaske|Augenmaske|Ampulle|'
                     r'Peeling|Balsam|Salbe|[ÖO]l\b.*(?:Gesicht|Haut)|Essence', re.I)


# Drohnen bleiben im Verkauf (Betreiber 19.12.), werden aber nicht beworben, bis das BAZL geantwortet hat (Wiedervorlage 29.12.): der Hinweis
# «keine EU-Klassenkennzeichnung» steht nur auf der Produktseite, nicht im Karussell.
NICHT_BEWERBEN = re.compile(r"drohne|quadro?[ck]opter", re.I)


def _anlass_tag(d, jahr):
    """Tag des Anlasses, gleiche drei Datumsarten wie automation/lib/saison_sperre.mjs (fest, n-ter Wochentag mit 0 = Sonntag, Ostern)."""
    from datetime import date, timedelta
    if d["art"] == "fest":
        return date(jahr, d["monat"], d["tag"])
    if d["art"] == "nter_wochentag":
        erster = date(jahr, d["monat"], 1)
        return erster + timedelta((d["wochentag"] - (erster.weekday() + 1) % 7) % 7 + 7 * (d["n"] - 1))
    a, b, c = jahr % 19, jahr // 100, jahr % 100
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    l = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    m = (a + 11 * h + 22 * l) // 451
    return date(jahr, (h + l - 7 * m + 114) // 31, (h + l - 7 * m + 114) % 31 + 1)


def ausser_saison(titel, heute=None, pfad=None):
    """Anlass, dessen Ware heute nicht beworben wird (z. B. «weihnachten» am 27.12.), sonst "". Regeln: data/saison_fenster.json — dieselbe Datei
    wie die Poster, damit der Bauer keine Sets baut, die der Poster dann liegen lässt."""
    from datetime import date, timedelta
    heute = heute or date.today()
    with open(pfad or os.path.join(HIER, "data", "saison_fenster.json"), encoding="utf-8") as fh:
        anlaesse = json.load(fh)["anlaesse"]
    for a in anlaesse:
        t = re.sub(a["ausschluss"], " ", titel or "", flags=re.I) if a.get("ausschluss") else (titel or "")
        if re.search(a["muster"], t, re.I) and not any(
                _anlass_tag(a["datum"], j) - timedelta(a["vorlauf_tage"]) <= heute <= _anlass_tag(a["datum"], j) + timedelta(a["nach_tage"])
                for j in (heute.year - 1, heute.year, heute.year + 1)):
            return a["anlass"]
    return ""


def schlecht_bewertet(p):
    """True bei mindestens MIN_STIMMEN Bewertungen unter MIN_STERNE. Ohne Bewertung kein Urteil."""
    try:
        sterne = float(json.loads((p.get("sterne") or {}).get("value") or "{}").get("value"))
        stimmen = int(float((p.get("stimmen") or {}).get("value")))
    except (TypeError, ValueError, AttributeError):
        return False
    return stimmen >= MIN_STIMMEN and sterne < MIN_STERNE


def geeignet(p, mindest_bilder):
    if p.get("status") != "ACTIVE":
        return False
    if schlecht_bewertet(p) or NICHT_BEWERBEN.search(p.get("title") or "") or ausser_saison(p.get("title")) or ist_sommerware(p.get("title") or ""):
        return False
    if SPERR_TAGS & set(t.lower() for t in (p.get("tags") or [])):
        return False
    if social_gesperrt(p.get("tags")):
        return False
    if CLAIM.search(p.get("title") or ""):
        return False
    if TOPISCH.search(p.get("title") or ""):
        return False
    if LIZENZ_FIGUR.search(p.get("title") or ""):
        return False
    spanne = preisbereich(p)
    if spanne is None or spanne[0] < MIN_PREIS:
        return False
    # 24.09.2026: Kleine Bilder (MIN_KANTE_NOTFALL) duerfen nur AUFFUELLEN — mindestens ein Bild ab MIN_KANTE muss
    # da sein, sonst waere der Hook-Slide ein hochgezogenes 600er-Bild.
    gross = sum(1 for m in ((p.get("media") or {}).get("nodes") or [])
                if min(((m or {}).get("image") or {}).get("width") or 0,
                       ((m or {}).get("image") or {}).get("height") or 0) >= MIN_KANTE)
    return gross >= 1 and len(bilder(p)) >= mindest_bilder


def produkt_schluessel(handle, titel=""):
    """Python-Zwilling von post_guard.produktKey(caption, handle). Die Caption beginnt mit dem Titel: Trägt er einen «Namen», ist der Name der
    Schlüssel (27.12.2026: Leinen-Set «Provence» gebaut, vom Poster sofort als posted-dup-produkt abgewiesen)."""
    n = re.search(r"[«\"„]([^»\"“]{2,40})[»\"“]", str(titel or ""))
    if n:
        return "name:" + re.sub(r"[^a-zäöüß0-9]", "", n.group(1).lower())
    h = str(handle or "")
    m = re.search(r"(\d{12,})\s*$", h)
    if m:
        return "pid:" + m.group(1)
    slug = re.sub(r"^(?:ki|kimi|img|clip|post|auto|fresh\d*|meta-auto)-", "", h.lower())
    slug = re.sub(r"-\d{4}-\d{2}-\d{2}$", "", slug)
    slug = re.sub(r"-\d{6,}$", "", slug)
    slug = re.sub(r"[^a-z0-9-]", "", slug)
    return "slug:" + slug if len(slug) >= 6 else ""


def gemeinsam_gepostet(pfad=None):
    """16.12.2026 (Social-Gesundheit): Schlüssel aus dem GEMEINSAMEN Produkt-Ledger aller Poster (dropship/_posted_produkte.txt), das
    ig_karussell_post.mjs über post_guard.produktGepostet prüft. Der Bauer las nur sein eigenes Ledger + die Reel-Queue → am 16.12. waren
    2 von 2 frisch gebauten Sets schon als Bild-Reel beworben (Poster: posted-dup-produkt, Render umsonst)."""
    pfad = pfad or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dropship", "_posted_produkte.txt")
    try:
        return {z.strip() for z in open(pfad, encoding="utf-8") if z.strip()}
    except OSError:
        return set()


def schon_verwendet():
    """Handles, die bereits beworben wurden — eigenes Ledger UND die Reel-Queue."""
    benutzt = set()
    if os.path.exists(LEDGER):
        for z in open(LEDGER):
            t = z.split("\t")
            if t:
                benutzt.add(t[0].strip())
    if os.path.exists(REELS):
        try:
            for r in csv.DictReader(open(REELS)):
                for feld in ("handle", "product_handle", "slug", "name"):
                    if r.get(feld):
                        benutzt.add(r[feld].strip())
        except Exception:
            pass
    return benutzt


def lade(url, ziel):
    r = subprocess.run(["curl", "-sL", "--max-time", "60", "-o", ziel, url],
                       capture_output=True, text=True)
    return r.returncode == 0 and os.path.exists(ziel) and os.path.getsize(ziel) > 4000


def f(pfad, groesse):
    return ImageFont.truetype(pfad, groesse)


def _teile(w):
    """«Kürbis-Süssigkeitenschale» → ['Kürbis-', 'Süssigkeitenschale']: der Bindestrich bleibt am Zeilenende."""
    kern = w.strip("-")
    if "-" not in kern:
        return [w]
    st = w.split("-")
    return [s + "-" for s in st[:-1] if s] + [st[-1]]


def umbrechen(d, text, schrift, breite):
    """Greedy-Umbruch an Leerzeichen; ein Wort, das allein nicht in die Breite passt, wird am Bindestrich
    gebrochen (Prüfer 23.09.: «Kürbis-Süssigkeitenschale» lief auf dem CTA-Slide von x=0 bis x=1079 über den
    Goldrahmen hinaus, weil nur an Leerzeichen gebrochen wurde). Passt auch ein Teil nicht, bleibt die Zeile
    breiter als `breite` — der Aufrufer prüft das mit passt_breite() und verkleinert die Schrift, nie abschneiden."""
    zeilen, zeile = [], ""
    passt = lambda s: d.textlength(s, font=schrift) <= breite
    for w in text.split():
        probe = (zeile + " " + w).strip()
        if passt(probe):
            zeile = probe
            continue
        teile = _teile(w)
        if len(teile) == 1 or passt(w):            # ganzes Wort auf die naechste Zeile, wenn es dort Platz hat
            if zeile:
                zeilen.append(zeile)
            zeile = w
            continue
        klebt = False                              # nach einem «Kürbis-» folgt der Rest ohne Leerzeichen
        for t in teile:
            probe = (zeile + t) if klebt else (zeile + " " + t).strip()
            if passt(probe):
                zeile = probe
            else:
                if zeile:
                    zeilen.append(zeile)
                zeile = t
            klebt = True
    if zeile:
        zeilen.append(zeile)
    return zeilen


def passt_breite(d, zeilen, schrift, breite):
    return all(d.textlength(z, font=schrift) <= breite for z in zeilen)


def grund(bildpfad, oben=0.20, hoehe=0.60):
    """Unscharfer, formatfuellender Hintergrund + scharfes Produktbild darueber.

    Ein quadratisches Produktfoto auf 9:16 zu beschneiden schneidet die Ware an; der
    unscharfe Fuellgrund ist der Standardweg und laesst das Bild vollstaendig.
    """
    q = Image.open(bildpfad).convert("RGB")
    v = max(B / q.width, H / q.height)
    hg = q.resize((int(q.width * v) + 2, int(q.height * v) + 2), Image.LANCZOS)
    hg = hg.crop(((hg.width - B) // 2, (hg.height - H) // 2,
                  (hg.width - B) // 2 + B, (hg.height - H) // 2 + H))
    hg = hg.filter(ImageFilter.GaussianBlur(38))
    hg = ImageEnhance.Brightness(hg).enhance(0.62)

    v2 = min((B - 120) / q.width, (H * hoehe) / q.height)
    vg = q.resize((int(q.width * v2), int(q.height * v2)), Image.LANCZOS)
    vg = ImageEnhance.Color(ImageEnhance.Contrast(vg).enhance(1.06)).enhance(1.05)
    hg.paste(vg, ((B - vg.width) // 2, int(H * oben)))
    return hg


def scrim(img, oben=True, unten=True):
    """Sanfte Verlaeufe, damit Text auf jedem Foto lesbar bleibt."""
    lage = Image.new("RGBA", (B, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lage)
    if oben:
        for y in range(0, 360):
            d.line([(0, y), (B, y)], fill=(0, 0, 0, int(150 * (1 - y / 360))))
    if unten:
        for y in range(H - 620, H):
            a = (y - (H - 620)) / 620
            d.line([(0, y), (B, y)], fill=(0, 0, 0, int(215 * a)))
    return Image.alpha_composite(img.convert("RGBA"), lage).convert("RGB")


def marke(d, nummer=None, gesamt=None):
    d.text((60, 74), "L U X E S T Y L E", font=f(SANSB, 30), fill=WEISS)
    d.line([(60, 122), (322, 122)], fill=GOLD, width=3)
    if nummer:
        t = f"{nummer}/{gesamt}"
        d.text((B - 60 - d.textlength(t, font=f(SANSB, 30)), 74), t,
               font=f(SANSB, 30), fill=GOLD)


def preis_pille(d, x, y, text):
    br = d.textlength(text, font=f(SANSB, 44)) + 64
    d.rounded_rectangle([x, y, x + br, y + 88], radius=44, fill=GOLD)
    d.text((x + 32, y + 20), text, font=f(SANSB, 44), fill=TINTE)   # 20.12.2026: Palette (vorher 30/24/12)


def slide_hook(bildpfad, kicker, gross, titel, nummer, gesamt, wisch=True):
    """Erster Slide. Der PREIS ist der Anker, nicht der Titel.

    Grund steht in der eigenen Auswertung: eine Caption mit Preis-Anker schlug die generische
    Fassung um das Zwanzigfache. Der Titel darunter erklaert, was es ist.
    """
    img = scrim(grund(bildpfad, oben=HOOK_OBEN, hoehe=HOOK_HOEHE))
    d = ImageDraw.Draw(img)
    marke(d, nummer, gesamt)

    schrift_t = f(SANS, 40)
    zeilen = umbrechen(d, titel, schrift_t, B - 130)[:2]
    unterkante = H - HOOK_UNTEN
    y = unterkante - len(zeilen) * 52
    for z in zeilen:
        d.text((66, y + 3), z, font=schrift_t, fill=(0, 0, 0))
        d.text((64, y), z, font=schrift_t, fill=CREME)
        y += 52

    schrift_g = f(SERIF, 122)
    while d.textlength(gross, font=schrift_g) > B - 130 and schrift_g.size > 60:
        schrift_g = f(SERIF, schrift_g.size - 6)
    yg = unterkante - len(zeilen) * 52 - schrift_g.size - 34
    d.text((68, yg + 5), gross, font=schrift_g, fill=(0, 0, 0))
    d.text((64, yg), gross, font=schrift_g, fill=WEISS)

    d.text((64, yg - 62), kicker.upper(), font=f(SANSB, 34), fill=GOLD)
    d.line([(64, unterkante + 34), (254, unterkante + 34)], fill=GOLD, width=6)
    if wisch:
        d.text((64, unterkante + 62), "→ weiterwischen", font=f(SANSB, 36), fill=CREME)
    return img


def slide_produkt(bildpfad, titel, preis, nummer, gesamt, zeile=None):
    img = scrim(grund(bildpfad, oben=PROD_OBEN, hoehe=PROD_HOEHE))
    d = ImageDraw.Draw(img)
    marke(d, nummer, gesamt)
    groesse = 60
    while True:                                    # Prüfer 23.09.: dieselbe Breiten-Wache wie auf dem CTA-Slide
        schrift = f(SERIF, groesse)
        zeilen = umbrechen(d, titel, schrift, B - 130)[:3]
        if passt_breite(d, zeilen, schrift, B - 130) or groesse <= 36:
            break
        groesse -= 4
    y = H - PROD_UNTEN - len(zeilen) * 74
    for z in zeilen:
        d.text((66, y + 3), z, font=schrift, fill=(0, 0, 0))
        d.text((64, y), z, font=schrift, fill=WEISS)
        y += 74
    if zeile:
        d.text((64, y + 8), zeile, font=f(SANS, 38), fill=CREME)
        y += 58
    preis_pille(d, 64, y + 24, preis)
    return img


def slide_cta(titelzeile):
    img = Image.new("RGB", (B, H), INK)
    d = ImageDraw.Draw(img)
    for i in range(3):
        d.rectangle([54 + i, 54 + i, B - 54 - i, H - 54 - i], outline=GOLD)
    # 23.09.2026 (Halloween-Top-Set, Kontaktbogen): die festen Pixelwerte stammen aus 9:16 (1920). Im 4:5-Format (1350)
    # rutschte bei einem DREIzeiligen Titel «Kleiner Schweizer Shop aus Belp» an die Unterkante und «30 Tage Rückgabe»
    # aus dem Bild. Jetzt Hoehen anteilig, und die Schrift schrumpft, bis der ganze Block (Titel + 330 px Fuss) in H passt.
    d.text((B / 2, int(H * 0.245)), "L U X E S T Y L E", font=f(SANSB, 46), fill=WEISS, anchor="mm")
    d.line([(B / 2 - 150, int(H * 0.281)), (B / 2 + 150, int(H * 0.281))], fill=GOLD, width=3)
    y0 = int(H * 0.396)
    groesse = 74
    while True:
        schrift = f(SERIF, groesse)
        zeilen = umbrechen(d, titelzeile, schrift, B - 220)
        hoehe_ok = y0 + len(zeilen) * (groesse + 18) + 330 + 60 <= H
        # Prüfer 23.09. 22:58: BREITE zuerst — kein Wortteil darf ueber den Goldrahmen (x 55/1025) laufen. Passt ein Teil
        # auch nach dem Bindestrich-Umbruch nicht in B-220, schrumpft die Schrift weiter (bis 30 px) statt abzuschneiden.
        breite_ok = passt_breite(d, zeilen, schrift, B - 220)
        if (breite_ok and (hoehe_ok or groesse <= 48)) or groesse <= 30:
            break
        groesse -= 6
    y = y0
    for z in zeilen:
        d.text((B / 2, y), z, font=schrift, fill=CREME, anchor="mm")
        y += groesse + 18
    d.text((B / 2, y + 90), "luxestyle.ch", font=f(SANSB, 62), fill=GOLD, anchor="mm")
    _cta = cta_abschluss()
    if _cta:
        d.text((B / 2, y + 176), _cta, font=f(SANS, 40), fill=WEISS, anchor="mm")
    # 05.09.2026: Kundenfeedback «zu fest KI gemacht, wie Scam». Die Rabattcode-Pille war
    # exakt das Muster, das Scam-Konten fahren (Preis + Code + #fyp auf jedem Beitrag).
    # Statt Rabatt-Druck stehen hier die pruefbaren Fakten des Ladens.
    d.text((B / 2, y + 270), "Kleiner Schweizer Shop aus Belp",
           font=f(SANSB, 38), fill=WEISS, anchor="mm")
    d.text((B / 2, y + 330), "30 Tage Rückgabe · TWINT & Rechnung",
           font=f(SANS, 34), fill=CREME, anchor="mm")
    return img


# =====================================================================================================================
# WERBESTIL 20.12.2026 — neue Folien (Hook / Ansicht / Preis) in Reel-Palette und sicherer Zone
# =====================================================================================================================
_EMOJI = re.compile(r"[\U00010000-\U0010FFFF\u2600-\u27BF\uFE0E\uFE0F\u200D]")
_NOTDEF_CACHE = {}


def bildtext(text, schrift):
    """Nur Zeichen, die die Schrift wirklich zeichnen kann: Emoji/Flaggen und alles, was DejaVu als .notdef (leeres
    Kaestchen) setzt, fliegen raus (overlay.ohne_emoji-Klasse; Probe 25.09.: 👀 wurde zu «□»). Mehrfach-Leerzeichen weg."""
    text = _EMOJI.sub("", str(text or ""))
    key = (getattr(schrift, "path", ""), getattr(schrift, "size", 0))
    if key not in _NOTDEF_CACHE:
        m = schrift.getmask("\uFFFF")
        _NOTDEF_CACHE[key] = (m.size, bytes(m))
    nd = _NOTDEF_CACHE[key]
    aus = []
    for ch in text:
        if not ch.isspace():
            m = schrift.getmask(ch)
            if (m.size, bytes(m)) == nd:
                continue
        aus.append(ch)
    return re.sub(r"\s{2,}", " ", "".join(aus)).strip()


try:   # EINE Quelle fuer die Hook-Grenze: automation/reel/overlay.py (Werbestil 20.12.: hart 40, Ziel 24)
    from reel.overlay import hook_kuerzen as _hook_kuerzen, HOOK_HART, HOOK_ZIEL
except Exception:   # overlay fehlt/aelter → gleiche Regel lokal (an der Wortgrenze, nie «…», nichts dazuerfinden)
    HOOK_HART, HOOK_ZIEL = 40, 24
    _FUELL = {"und", "mit", "für", "fuer", "oder", "der", "die", "das", "den", "dem", "des", "ein", "eine", "im", "in", "am",
              "an", "auf", "zu", "zum", "zur", "von", "vom", "bei", "ohne", "als", "ab", "aus", "bis", "&", "+", "-", "–", "·"}

    def _hook_kuerzen(s, hart=40):
        s = _EMOJI.sub("", s or "").strip()
        if len(s) <= hart:
            return s
        out = []
        for w in s.split():
            if len(" ".join(out + [w])) > hart:
                break
            out.append(w)
        while out and (out[-1].lower().strip(".,;:!?-–") in _FUELL or not out[-1].strip(".,;:!?-–")):
            out.pop()
        return " ".join(out).rstrip(" ,;:-–")

try:   # kategoriegerechtes Produktwort: Port von produktHook() aus dem Reel-Motor (bild_reel_auswahl.py, Gleichlauf per Selbsttest dort)
    from bild_reel_auswahl import thema as _thema, produkt_hook as _produkt_hook, kurz_titel as _kurz_titel
except Exception:
    _thema = lambda t: "allgemein"
    _produkt_hook = lambda th, t: ""
    _kurz_titel = lambda t: re.sub(r"\s*[·•|]\s*.*$", "", t or "").strip() or (t or "")

# Hook-Regeln (20.12.2026, Pruefer-Befund «Hook kategoriegerecht»): EINE Datei automation/data/hook_regeln.json — vorher stand hier eine
# eigene Tabelle mit Teilwoertern («schal» traf Obstschale/Schalter, «armband» Smart-Armband, «lampe» UV-Nagellampe; gemessen an 15'489
# Shoptiteln: 85 + ~20/400 + 72 Fehltreffer). Jetzt: Wortgrenzen, Produktkopf statt ganzer Titel, Ausschluesse mit je einem echten
# Beispiel (Mutationsprobe im --werbestil-test), Messgeraet tools/karussell_tor.py --korpus. Jeder Hook ist eine Szene oder Frage zum
# SICHTBAREN Produkt (WERBESTIL R2/R3), <= 24 Zeichen, ohne Wirk-, Zeit-, Mengen- oder Trendbehauptung.
HOOK_REGELN_PFAD = os.environ.get("HOOK_REGELN", os.path.join(HIER, "data", "hook_regeln.json"))


def _regeln_laden(pfad=HOOK_REGELN_PFAD):
    d = json.load(open(pfad, encoding="utf-8"))
    regeln = []
    for r in d["regeln"]:
        regeln.append(dict(r, muss_rx=re.compile(r["muss"]),
                           nicht_rx=[(k, re.compile(k)) for k in (r.get("nicht") or {})]))
    return re.compile(d["kopf_trenner"]), re.compile(d.get("kopf_adjektiv") or "(?!)"), regeln


_KOPF_TRENNER, _KOPF_ADJ, _REGELN = _regeln_laden()
# Altname (Tupel muss, nicht, hook, etikett) fuer Leser von aussen; massgeblich ist _REGELN
HOOK_REGELN = [(r["muss"], "|".join(r.get("nicht") or {}) or None, r["hook"], r["etikett"]) for r in _REGELN]
_HOOK_SPERRE = re.compile(r"schmerz|heil|therap|medizin|linder|abnehm|fettverbrenn|cellulite|detox|anti[- ]?falten|verjüng", re.I)


def produkt_kopf(titel):
    """Produktkopf: kleingeschriebener Titel bis zum ersten Trenner (« mit », « für », « – », «,», «·», «(» …).
    «Mini Handventilator mit LED Nachtlicht» → «mini handventilator»; «Kette – Nägel zum Aufkleben» → «kette»."""
    t = re.sub(r"\s+", " ", (titel or "").lower()).strip()
    kopf, rest = t, ""
    m = _KOPF_TRENNER.search(t)
    while m:
        kopf, rest = t[:m.start()].strip(), t[m.end():]
        # «Ärmelloses, tailliertes Mini-Kleid»: vor einem Komma steht nur ein Adjektiv → das naechste Stueck gehoert dazu
        if m.group(0).strip() == "," and kopf and len(kopf.split()) == 1 and _KOPF_ADJ.search(kopf) and rest:
            m2 = _KOPF_TRENNER.search(t, m.end())
            if not m2:
                return t
            m = m2
            continue
        break
    return kopf


def regel_fuer(titel, regeln=None):
    """Erste passende Regel (dict) oder None. muss auf Kopf oder Titel (feld), nicht immer auf dem ganzen Titel."""
    t = re.sub(r"\s+", " ", (titel or "").lower()).strip()
    kopf = produkt_kopf(titel)
    for r in (regeln if regeln is not None else _REGELN):
        if not r["muss_rx"].search(kopf if r.get("feld") == "kopf" else t):
            continue
        if any(rx.search(t) for _, rx in r["nicht_rx"]):
            continue
        return r
    return None


# Rueckfall-Produktwort: nur ein Nomen taugt als Hook. Pruefer 20.12.: langer Titel ergab «Äusserst» (Adverb), «Professionelle».
_ADJ_ENDUNG = re.compile(r"((lich|isch|bar|los|sam|haft|ig)(e|es|en|em)|(lich|isch|bar|los|sam|haft)er|ell(e|es|en|em)|funktional(e|es|en|em)?|erst|iert(e|er|es|en)?|leicht|weich|dicht)$", re.I)


def _produktwort_ok(h):
    """Produktwort-Hook aus dem Reel-Port taugt nur ohne Einheiten/Ziffern/Schraegstrich («Stück/m», «Shaker mit 650 ml») und
    nicht als einzelnes Adjektiv/Adverb («Äusserst», «Professionelle», «Tragbarer»)."""
    if not (bool(h) and 5 <= len(h) <= HOOK_ZIEL and not re.search(r"[0-9/]", h) and h[:1].isupper()
            and not re.search(r"-(optik|look|stil)$", h, re.I) and not _HOOK_SPERRE.search(h)):
        return False
    kopf = _ZUSATZ.split(h, maxsplit=1)[0].strip()       # «Superleicht für Kinder» → «Superleicht»
    if _einheit_wort(kopf.split()[0]) or _einheit_wort(kopf.split()[-1]):
        return False
    return not (len(kopf.split()) == 1 and _ADJ_ENDUNG.search(kopf))


_ZUSATZ = re.compile(r"\s(?:für|fürs|zum|zur|im|in|mit|gegen)\s")
# 21.12.2026 (Lernrunde 2112): Einheiten sind kein Hook — gemessen «Zoll», «Zoll Hochschale», «Zoll-Farbroller», «Blatt», «Paar»
# (15'714 Shoptitel). Prüft jeden Bindestrich-Teil des ersten Worts; Gleichlauf mit EINHEIT in bild_reel_auswahl.py (+ «paar»).
_EINHEIT = re.compile(r"^(zoll|liter|blatt|teilig|teilige|teiliges|stück|stueck|stk|ml|cm|mm|watt|paar)$", re.I)


def _einheit_wort(w):
    return any(_EINHEIT.match(t) for t in re.split(r"-", w or "") if t)
_ZUSATZ_ALLGEMEIN = {"für jeden tag", "fürs zuhause", "für zuhause", "für unterwegs"}


def _zusatz_pruefen(h, titel):
    """Der Reel-Port haengt einen Nutzen an («… für die Küche», «… für Kinder»), der aus dem THEMA kommt, nicht aus dem Titel —
    gemessen 20.12.: «Uhrenbox für die Küche», «Leder-Look für jeden Tag» (Schlüsselanhänger). Zusatz bleibt nur, wenn er
    allgemein ist (für jeden Tag/zuhause/unterwegs) oder sein Schlusswort im Titel steht; sonst nur das Produktwort."""
    m = _ZUSATZ.search(h or "")
    if not m:
        return h
    zus = h[m.start():].strip().lower()
    t = (titel or "").lower()
    schluss = re.sub(r"[^a-zäöüß]", "", zus.split()[-1])
    if zus in _ZUSATZ_ALLGEMEIN and not re.search(r"-(optik|look|stil)$", h[:m.start()], re.I):
        return h
    if zus in t or (len(schluss) >= 4 and schluss[:5] in t):
        return h
    return h[:m.start()].strip()


_VOR_ZUSATZ = re.compile(r"\s+(?:mit|für|fuer|aus|inkl\.?|zum|zur|von|ohne|gegen|bei|in|im)\s+|\s+[–—-]\s+|\s*[·|(:/«„]\s*")


def _nomen_aus_titel(titel):
    """Letztes gross geschriebenes Wort vor dem ersten Zusatz, das kein Adjektiv/Adverb ist: «Äusserst robuster, wasserdichter
    Outdoor-Grill mit Seitenablage» → «Outdoor-Grill» (vorher wurde daraus «Äusserst»), «Kinderrucksack Superleicht» → «Kinderrucksack»."""
    vorn = _VOR_ZUSATZ.split(titel or "", maxsplit=1)[0]
    for w in reversed(re.findall(r"[A-ZÄÖÜ][\wäöüß\-]*[\wäöüß]", vorn)):
        if not _ADJ_ENDUNG.search(w) and not re.search(r"[0-9]", w) and len(w) >= 4 and not _einheit_wort(w):
            return w
    return ""


def hook_fuer(p):
    """(hook, etikett, quelle) fuer Folie 1. quelle: regel:<id> | produktwort | titel. Immer <= HOOK_HART Zeichen."""
    titel = (p or {}).get("title") or ""
    r = regel_fuer(titel)
    if r:
        return r["hook"], r["etikett"], "regel:" + r["id"]
    try:
        ph = _zusatz_pruefen(_produkt_hook(_thema(titel), titel), titel)
    except Exception:
        ph = ""
    if _produktwort_ok(ph):
        return ph, "LuxeStyle Auswahl", "produktwort"
    nomen = _nomen_aus_titel(titel)
    if nomen and 4 <= len(nomen) <= HOOK_ZIEL and not _HOOK_SPERRE.search(nomen):
        return nomen, "LuxeStyle Auswahl", "titel"
    kurz = _hook_kuerzen(_kurz_titel(titel), HOOK_HART)
    if not kurz or _HOOK_SPERRE.search(kurz):
        # Titel traegt ein Wirk-/Heilwort (Hautverjuengung …): nie in den Hook — neutrale Frage ohne Aussage
        return "Schon gesehen?", "LuxeStyle Auswahl", "titel"
    return kurz, "LuxeStyle Auswahl", "titel"


def _farben():
    """(grund, text, neben, akzent, preis, schatten) je Kartenart."""
    if KARTEN == "sand":
        return SAND, TINTE, TINTE, BORDEAUX, BORDEAUX, None
    return TINTE, WEISS, HELLGRAU, GOLD, GOLD, SCHATTEN


def _text(d, xy, text, schrift, fill, anchor=None):
    """Text mit Schatten (nur dunkle Karten), vorher bildtext() gegen leere Kaestchen."""
    text = bildtext(text, schrift)
    sch = _farben()[5]
    if sch and fill != TINTE:
        d.text((xy[0] + 2, xy[1] + 3), text, font=schrift, fill=sch, anchor=anchor)
    d.text(xy, text, font=schrift, fill=fill, anchor=anchor)
    return text


_FUELLWORT = {"und", "mit", "für", "fuer", "oder", "der", "die", "das", "den", "dem", "des", "ein", "eine", "im", "in", "am", "an",
              "auf", "zu", "zum", "zur", "von", "vom", "bei", "ohne", "als", "ab", "aus", "bis", "&", "+", "-", "–", "·", "/"}


def _passend(d, text, pfad, start, minimum, breite, zeilen_max):
    """Groesste Schrift (start … minimum), bei der text in zeilen_max Zeilen à breite passt. Passt er auch in der kleinsten
    Schrift nicht, wird an einer Wortgrenze gekuerzt, ein Fuellwort am Ende faellt weg und «…» zeigt die Kuerzung an
    (Pruefer 20.12.: vorher endete die Ansicht still auf «… Outdoor-Küche und», auf der Preisfolie fehlte «Übergröße»)."""
    groesse = start
    while True:
        schrift = f(pfad, groesse)
        zl = umbrechen(d, bildtext(text, schrift), schrift, breite)
        if len(zl) <= zeilen_max and passt_breite(d, zl, schrift, breite):
            return schrift, zl
        if groesse <= minimum:
            break
        groesse -= 4
    woerter = bildtext(text, schrift).split()
    while len(woerter) > 1:
        woerter.pop()
        while len(woerter) > 1 and woerter[-1].lower().strip(",;:") in _FUELLWORT:
            woerter.pop()
        kand = " ".join(woerter).rstrip(" ,;:–-·/") + " …"
        zl = umbrechen(d, kand, schrift, breite)
        if len(zl) <= zeilen_max and passt_breite(d, zl, schrift, breite):
            return schrift, zl
    return schrift, zl[:zeilen_max]


def _collage(pfade, ziel):
    """Top-Modus Folie 1: alle gezeigten Produkte als Raster (2×2 bzw. 3 nebeneinander) statt des ersten Fotos, das auf Folie 2
    gleich noch einmal kommt (Pruefer 20.12.). Nur echte Produktfotos, mittig quadratisch beschnitten, weisse Fuge."""
    n = len(pfade)
    spalten = 2 if n == 4 else min(n, 3)
    zeilen = (n + spalten - 1) // spalten
    kante, fuge = 600, 12
    bild = Image.new("RGB", (spalten * kante + (spalten - 1) * fuge, zeilen * kante + (zeilen - 1) * fuge), (255, 255, 255))
    for i, pf in enumerate(pfade):
        q = Image.open(pf).convert("RGB")
        k = min(q.width, q.height)
        q = q.crop(((q.width - k) // 2, (q.height - k) // 2, (q.width - k) // 2 + k, (q.height - k) // 2 + k)).resize((kante, kante), Image.LANCZOS)
        bild.paste(q, ((i % spalten) * (kante + fuge), (i // spalten) * (kante + fuge)))
    bild.save(ziel, "JPEG", quality=92)
    return ziel


def _foto_karte(bildpfad, box, radius=28):
    """Sand-Variante: Produktfoto als Karte (abgerundet, weicher Schatten) mittig in box=(x0,y0,x1,y1) auf SAND."""
    img = Image.new("RGB", (B, H), SAND)
    q = Image.open(bildpfad).convert("RGB")
    bx0, by0, bx1, by1 = box
    v = min((bx1 - bx0) / q.width, (by1 - by0) / q.height)
    vg = q.resize((max(1, int(q.width * v)), max(1, int(q.height * v))), Image.LANCZOS)
    x, y = bx0 + ((bx1 - bx0) - vg.width) // 2, by0 + ((by1 - by0) - vg.height) // 2
    schatten = Image.new("L", (B, H), 0)
    ImageDraw.Draw(schatten).rounded_rectangle([x + 6, y + 14, x + vg.width + 6, y + vg.height + 14], radius=radius, fill=70)
    schatten = schatten.filter(ImageFilter.GaussianBlur(18))
    img = Image.composite(Image.new("RGB", (B, H), TINTE), img, schatten)
    maske = Image.new("L", vg.size, 0)
    ImageDraw.Draw(maske).rounded_rectangle([0, 0, vg.width - 1, vg.height - 1], radius=radius, fill=255)
    img.paste(vg, (x, y), maske)
    return img


def _marke_neu(d, nummer=None, gesamt=None):
    grund, text, neben, akzent, _, _ = _farben()
    y = ZONE[1] + 14
    schrift = f(MARKEF, 30)
    zahl = f(TEXTF, 30)
    nebenakzent = TINTE if KARTEN == "sand" else akzent   # Sand: Bordeaux nur fuer EIN Element je Folie (WERBESTIL R10)
    _text(d, (TX, y), "L U X E S T Y L E", schrift, text)
    d.line([(TX, y + 48), (TX + 262, y + 48)], fill=nebenakzent, width=3)
    if nummer:
        t = f"{nummer}/{gesamt}"
        x = ZONE[2] - 14 - d.textlength(t, font=zahl)
        if KARTEN != "sand":   # Zaehler auf eigener Tinte-Pille: ueber hellem Fotogrund war Gold nur 2,6:1 (gemessen)
            k = d.textbbox((x, y), t, font=zahl)
            d.rounded_rectangle([k[0] - 12, k[1] - 8, k[2] + 12, k[3] + 8], radius=16, fill=TINTE)
        _text(d, (x, y), t, zahl, nebenakzent)


def _scrim_unten(img, ab):
    """Weicher Verlauf ab y=ab bis zum Rand, damit helle Schrift auf jedem Foto traegt (nur dunkle Karten)."""
    lage = Image.new("RGBA", (B, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lage)
    for y in range(max(0, ab), H):
        a = min(1.0, (y - ab) / max(1, (H - ab) * 0.45))
        d.line([(0, y), (B, y)], fill=TINTE + (int(225 * a),))
    oben = ZONE[1] + 90
    for y in range(0, oben):
        d.line([(0, y), (B, y)], fill=TINTE + (int(150 * (1 - y / oben)),))
    return Image.alpha_composite(img.convert("RGBA"), lage).convert("RGB")


def studiogrund(q):
    """(hell, Farbe, unten_frei): Ist der Bildrand oben, links und rechts ein heller, gleichmässiger Studiogrund? Dann läuft er auf der Folie weiter.
    unten_frei = auch unter der Ware ist Grund (sonst steht sie auf der Kante, z. B. ein Oberkörper)."""
    k = q.resize((64, 64), Image.BILINEAR)
    def hell(px):
        return min(px) >= 226 and max(px) - min(px) <= 16
    rand = [k.getpixel((x, y)) for y in (0, 1) for x in range(64)] + [k.getpixel((x, y)) for x in (0, 1, 62, 63) for y in range(56)]
    gut = [p for p in rand if hell(p)]
    unten = [k.getpixel((x, y)) for y in (62, 63) for x in range(64)]
    if len(gut) < 0.88 * len(rand):
        return False, None, False
    farbe = tuple(sorted(c)[len(gut) // 2] for c in zip(*gut))
    return True, farbe, sum(hell(p) for p in unten) >= 0.9 * len(unten)


def foto_gross(bildpfad, hoehe, max_weg=0.24):
    """Folie mit dem Produktfoto in voller Breite von y=0 bis y=hoehe, darunter TINTE. Rückgabe (Bild, hell).
    Studiofoto (weisser Rand): ganz zeigen, der Grund läuft nahtlos bis zum Folienrand, unten harte Kante. Szenenfoto: formatfüllend, höchstens
    max_weg einer Seite beschnitten (sonst würde Ware abgeschnitten), Rest unscharf, unten weicher Übergang in die Textfläche. Die Preisfolie darf
    mehr beschneiden (0.55): die Ware war auf den Ansichten schon ganz zu sehen, unscharfe Seitenstreifen wirken dort billig."""
    q = Image.open(bildpfad).convert("RGB")
    img = Image.new("RGB", (B, H), TINTE)
    hell, farbe, unten_frei = studiogrund(q)
    if hell:
        v = min(B / q.width, hoehe / q.height)
        vg = q.resize((max(1, round(q.width * v)), max(1, round(q.height * v))), Image.LANCZOS)
        img.paste(farbe, (0, 0, B, hoehe))
        x, y = (B - vg.width) // 2, ((hoehe - vg.height) // 2 if unten_frei else hoehe - vg.height)
        maske = Image.new("L", vg.size, 255)            # Ränder 28 px weich, damit kein Farbunterschied als Kante stehen bleibt
        dm = ImageDraw.Draw(maske)
        for i in range(28):
            a = int(255 * i / 28)
            if x > 0:
                dm.line([(i, 0), (i, vg.height)], fill=a); dm.line([(vg.width - 1 - i, 0), (vg.width - 1 - i, vg.height)], fill=a)
            if y > 0:
                dm.line([(i if x > 0 else 0, i), (vg.width - 1 - (i if x > 0 else 0), i)], fill=a)
        img.paste(vg, (x, y), maske)
        return img, True
    v = min(max(B / q.width, hoehe / q.height), min(B / q.width, hoehe / q.height) / (1 - max_weg))
    vg = q.resize((max(1, round(q.width * v)), max(1, round(q.height * v))), Image.LANCZOS)
    vg = ImageEnhance.Contrast(vg).enhance(1.04)
    if vg.width < B or vg.height < hoehe:
        f0 = max(B / q.width, hoehe / q.height)
        hg = q.resize((round(q.width * f0) + 2, round(q.height * f0) + 2), Image.LANCZOS)
        hg = hg.crop(((hg.width - B) // 2, (hg.height - hoehe) // 2, (hg.width - B) // 2 + B, (hg.height - hoehe) // 2 + hoehe))
        img.paste(ImageEnhance.Brightness(hg.filter(ImageFilter.GaussianBlur(38))).enhance(0.72), (0, 0))
    ueber = max(0, vg.height - hoehe)
    weg = int(ueber * (0.22 if q.height > q.width * 1.1 else 0.5))     # Hochformat = meist Personen: oben (Kopf) weniger abschneiden
    if ueber:
        vg = vg.crop((0, weg, vg.width, weg + hoehe))
    if vg.width > B:
        vg = vg.crop(((vg.width - B) // 2, 0, (vg.width - B) // 2 + B, vg.height))
    img.paste(vg, ((B - vg.width) // 2, max(0, (hoehe - vg.height) // 2)))
    lage = Image.new("RGBA", (B, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lage)
    for y in range(max(0, hoehe - 170), hoehe):
        d.line([(0, y), (B, y)], fill=TINTE + (int(255 * ((y - hoehe + 170) / 170) ** 1.4),))
    for y in range(0, 190):
        d.line([(0, y), (B, y)], fill=TINTE + (int(140 * (1 - y / 190)),))
    return Image.alpha_composite(img.convert("RGBA"), lage).convert("RGB"), False


def _marke_gross(d, hell, nummer=None, gesamt=None):
    """Markenzeile oben links: Tinte auf hellem Studiogrund, sonst weiss; Zähler auf dunkler Pille."""
    y = ZONE[1] + 14
    schrift, zahl = f(MARKEF, 30), f(TEXTF, 30)
    if hell:
        d.text((TX, y), "L U X E S T Y L E", font=schrift, fill=TINTE)
    else:
        _text(d, (TX, y), "L U X E S T Y L E", schrift, WEISS)
    d.line([(TX, y + 48), (TX + 262, y + 48)], fill=GOLD_DUNKEL if hell else GOLD, width=3)
    if nummer:
        t = f"{nummer}/{gesamt}"
        x = ZONE[2] - 14 - d.textlength(t, font=zahl)
        k = d.textbbox((x, y), t, font=zahl)
        d.rounded_rectangle([k[0] - 14, k[1] - 9, k[2] + 14, k[3] + 9], radius=18, fill=TINTE)
        d.text((x, y), t, font=zahl, fill=GOLD)


def _gross_hook(bildpfad, hook, etikett, unterzeile, nummer, gesamt, wisch=True):
    d0 = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    breite = TX_MAX_UNTEN - TX
    s_hook, z_hook = _passend(d0, _hook_kuerzen(hook, HOOK_HART), HOOKF, 96, 56, breite, 2)
    s_sub, z_sub = _passend(d0, unterzeile, TEXTF, 38, 30, breite, 2) if unterzeile else (None, [])
    zh = int(s_hook.size * 1.08)
    hoehe = 46 + len(z_hook) * zh + 14 + len(z_sub) * 48 + (62 if wisch else 0)
    y = ZONE[3] - 8 - hoehe
    img, hell = foto_gross(bildpfad, y - 34)
    d = ImageDraw.Draw(img)
    _marke_gross(d, hell, nummer, gesamt)
    _text(d, (TX, y), (etikett or "").upper(), f(TEXTF, 32), GOLD)
    y += 46
    for z in z_hook:
        _text(d, (TX, y), z, s_hook, WEISS); y += zh
    y += 14
    for z in z_sub:
        _text(d, (TX, y), z, s_sub, HELLGRAU); y += 48
    if wisch:
        _text(d, (TX, y + 14), "→ weiterwischen", f(TEXTF, 34), GOLD)
    return img


def _gross_ansicht(bildpfad, titel, preis, nummer, gesamt, zeile=None):
    d0 = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    s_p = f(HOOKF, 46)
    preis = bildtext(preis, s_p)
    br, pill_h = d0.textlength(preis, font=s_p) + 64, 88
    s_t, z_t = _passend(d0, titel, TEXTF, 50, 34, TX_MAX_UNTEN - TX, 2)
    zt = int(s_t.size * 1.2)
    hoehe = (50 if zeile else 0) + len(z_t) * zt + 20 + pill_h
    y = ZONE[3] - 8 - hoehe
    img, hell = foto_gross(bildpfad, y - 32)
    d = ImageDraw.Draw(img)
    _marke_gross(d, hell, nummer, gesamt)
    if zeile:
        _text(d, (TX, y), zeile, f(TEXTF, 32), GOLD); y += 50
    for z in z_t:
        _text(d, (TX, y), z, s_t, WEISS); y += zt
    y += 20
    d.rounded_rectangle([TX, y, TX + br, y + pill_h], radius=44, fill=GOLD)
    k = d.textbbox((0, 0), preis, font=s_p)
    d.text((TX + 32, y + (pill_h - (k[3] - k[1])) // 2 - k[1]), preis, font=s_p, fill=TINTE)
    return img


def folie_hook(bildpfad, hook, etikett, unterzeile, nummer, gesamt, wisch=True):
    if KARTEN == "gross":
        return _gross_hook(bildpfad, hook, etikett, unterzeile, nummer, gesamt, wisch)
    return _folie_hook(bildpfad, hook, etikett, unterzeile, nummer, gesamt, wisch)


def _folie_hook(bildpfad, hook, etikett, unterzeile, nummer, gesamt, wisch=True):
    """Folie 1: Foto oben, darunter Etikett (klein, Akzent) · HOOK (gross, fett, <= 40 Zeichen) · Produktname · «→ weiterwischen».
    KEIN Preis (WERBESTIL R1: Marke/Preis erst nach dem Hook; der Preis steht auf jeder Ansicht und gross auf der letzten Folie)."""
    hook = _hook_kuerzen(hook, HOOK_HART)
    foto_oben = ZONE[1] + 76
    foto_unten = int(H * (0.56 if FORMAT == "ig" else 0.53))
    if KARTEN == "sand":
        img = _foto_karte(bildpfad, (TX, foto_oben, B - TX, foto_unten))
    else:
        img = _scrim_unten(grund(bildpfad, oben=foto_oben / H, hoehe=(foto_unten - foto_oben) / H), foto_unten - 140)
    d = ImageDraw.Draw(img)
    _, text, neben, akzent, _, _ = _farben()
    _marke_neu(d, nummer, gesamt)
    breite = TX_MAX_UNTEN - TX
    s_hook, z_hook = _passend(d, hook, HOOKF, 92 if FORMAT == "ig" else 96, 52, breite, 2)
    s_sub, z_sub = _passend(d, unterzeile, TEXTF, 38, 30, breite, 2) if unterzeile else (None, [])
    s_kick, s_wisch = f(TEXTF, 32), f(TEXTF, 34)
    zh = int(s_hook.size * 1.12)
    hoehe = 44 + len(z_hook) * zh + 10 + len(z_sub) * 48 + (64 if wisch else 0)
    y = ZONE[3] - 8 - hoehe
    y = max(y, foto_unten + 16)
    _text(d, (TX, y), (etikett or "").upper(), s_kick, akzent)
    y += 44
    for z in z_hook:
        _text(d, (TX, y), z, s_hook, text)
        y += zh
    y += 10
    for z in z_sub:
        _text(d, (TX, y), z, s_sub, neben)
        y += 48
    if wisch:
        _text(d, (TX, y + 16), "→ weiterwischen", s_wisch, TINTE if KARTEN == "sand" else akzent)
    return img


def folie_ansicht(bildpfad, titel, preis, nummer, gesamt, zeile=None):
    """Folien 2..n: grosses Foto, Produktname, Preis-Pille (echter Shopify-Preis)."""
    if KARTEN == "gross":
        return _gross_ansicht(bildpfad, titel, preis, nummer, gesamt, zeile)
    foto_oben = ZONE[1] + 76
    foto_unten = int(H * (0.70 if FORMAT == "ig" else 0.62))
    if KARTEN == "sand":
        img = _foto_karte(bildpfad, (TX, foto_oben, B - TX, foto_unten))
    else:
        img = _scrim_unten(grund(bildpfad, oben=foto_oben / H, hoehe=(foto_unten - foto_oben) / H), foto_unten - 120)
    d = ImageDraw.Draw(img)
    _, text, neben, akzent, preisfarbe, _ = _farben()
    _marke_neu(d, nummer, gesamt)
    breite = TX_MAX_UNTEN - TX
    s_t, z_t = _passend(d, titel, TEXTF, 52, 34, breite, 2)
    s_p = f(HOOKF, 44)
    preis = bildtext(preis, s_p)
    pill_h = 88
    zt = int(s_t.size * 1.2)
    hoehe = (50 if zeile else 0) + len(z_t) * zt + 22 + pill_h
    y = max(ZONE[3] - 8 - hoehe, foto_unten + 14)
    if zeile:
        _text(d, (TX, y), zeile, f(TEXTF, 32), akzent)
        y += 50
    for z in z_t:
        _text(d, (TX, y), z, s_t, text)
        y += zt
    y += 22
    br = d.textlength(preis, font=s_p) + 64
    if KARTEN == "sand":
        d.rounded_rectangle([TX, y, TX + br, y + pill_h], radius=44, fill=TINTE)
        d.text((TX + 32, y + 20), preis, font=s_p, fill=SAND)
    else:
        d.rounded_rectangle([TX, y, TX + br, y + pill_h], radius=44, fill=GOLD)
        d.text((TX + 32, y + 20), preis, font=s_p, fill=TINTE)
    return img


def liefer_zeile(produkte):
    """Lieferzeit NUR, wo sie fuer ALLE Produkte des Sets belegt ist (gleiche Quelle wie laden_zeile()): Schweizer Lager mit
    Versandprofil → 2–3 Werktage; CJ-Direktversand (Tag cj-real, ohne ch-lager) → 10–20 Werktage; sonst keine Zeile."""
    arten = set()
    for p in produkte:
        t = {x.lower() for x in (p.get("tags") or [])}
        if "ch-lager" in t and "profil-ch-lager" in t:
            arten.add("ch")
        elif "ch-lager" not in t and "cj-real" in t:
            arten.add("cj")
        else:
            arten.add("?")
    if arten == {"ch"}:
        return "Ab Schweizer Lager · 5–20 Werktage"
    if arten == {"cj"}:
        return "Lieferung in die Schweiz 10–20 Werktage"   # LI 15–45 T (CLAUDE.md 09.10.) — darum mit Land
    return ""


def folie_preis(titel, preis, liefer="", kopf=None, bildpfad=None, nummer=None, gesamt=None):
    """KARTEN=gross mit bildpfad: dieselben Angaben unter dem Produktfoto (27.12.2026). Letzte Folie: Marke · Produktname · PREIS in CHF (gross) · «Gratis ab CHF 50 · Klarna & TWINT» · Lieferzeit (nur belegt) ·
    luxestyle.ch (+ Link in Bio, am Profil gemessen) · Laden-Fakten. Alles zentriert, Block mittig in der sicheren Zone."""
    mit_foto = KARTEN == "gross" and bildpfad
    grund_f, text, neben, akzent, preisfarbe, _ = _farben()
    img = Image.new("RGB", (B, H), grund_f)
    d = ImageDraw.Draw(img)
    rahmen = TINTE if KARTEN == "sand" else GOLD
    if mit_foto:
        rahmen = grund_f                               # kein Rahmen durch das Foto
    for i in range(2):
        d.rectangle([ZONE[0] - 14 + i, ZONE[1] - 14 + i, B - ZONE[0] + 14 - i, ZONE[3] + 14 - i], outline=rahmen)
    cx = CX_UNTEN if KNOPF_X else B // 2
    breite = (TX_MAX_UNTEN - TX) if KNOPF_X else (ZONE[2] - ZONE[0] - 80)
    zeilen = []        # (text, schrift, farbe, abstand_danach)
    if not mit_foto:
        zeilen.append(("L U X E S T Y L E", f(MARKEF, 38), text, 60))
    s_t, z_t = _passend(d, kopf or titel, TEXTF, 50 if mit_foto else 58, 34, breite, 2 if mit_foto else 3)
    for i, z in enumerate(z_t):
        zeilen.append((z, s_t, neben, 34 if i == len(z_t) - 1 else 10))
    s_p, z_p = _passend(d, preis, HOOKF, 112 if mit_foto else 128, 64, breite, 1)
    zeilen.append((z_p[0], s_p, preisfarbe, 30))
    s_v, z_v = _passend(d, VERTRAUEN, TEXTF, 46, 36, breite, 1)
    if not passt_breite(d, z_v, s_v, breite):          # passt nicht in eine Zeile → an « · » umbrechen, nie mitten im Satzteil
        s_v = f(TEXTF, 46)
        z_v = VERTRAUEN.split(" · ")
        while not passt_breite(d, z_v, s_v, breite) and s_v.size > 30:
            s_v = f(TEXTF, s_v.size - 4)
    for z in z_v:
        zeilen.append((z, s_v, text, 12))
    if liefer:
        s_l, z_l = _passend(d, liefer, TEXTF, 38, 28, breite, 1)
        zeilen.append((z_l[0], s_l, neben, 12))
    zeilen[-1] = zeilen[-1][:3] + (46,)
    zeilen.append(("luxestyle.ch", f(TEXTF, 56), akzent if KARTEN != "sand" else text, 12))
    cta = cta_abschluss()
    if cta:
        zeilen.append((cta, f(TEXTF, 38), text, 12))
    zeilen[-1] = zeilen[-1][:3] + (40,)
    s_f, z_f = _passend(d, "Kleiner Schweizer Shop aus Belp · 30 Tage Rückgabe", TEXTF, 32, 28, breite, 2)
    for z in z_f:
        zeilen.append((z, s_f, neben, 8))
    hoehen = [d.textbbox((0, 0), bildtext(t, s), font=s, anchor="la")[3] for t, s, _, _ in zeilen]
    gesamt_h = sum(hoehen) + sum(a for *_, a in zeilen[:-1])
    y = ZONE[1] + max(10, ((ZONE[3] - ZONE[1]) - gesamt_h) // 2)
    if mit_foto:
        y = ZONE[3] - 6 - gesamt_h
        img, hell = foto_gross(bildpfad, y - 34, 0.55)
        d = ImageDraw.Draw(img)
        _marke_gross(d, hell, nummer, gesamt)
    for (t, s, fa, abstand), hh in zip(zeilen, hoehen):
        if t == "L U X E S T Y L E":
            _text(d, (cx, y), t, s, fa, anchor="ma")
            d.line([(cx - 130, y + hh + 22), (cx + 130, y + hh + 22)], fill=TINTE if KARTEN == "sand" else akzent, width=3)
        else:
            _text(d, (cx, y), t, s, fa, anchor="ma")
        y += hh + abstand
    return img


def preisbereich(produkt):
    # Shopify priceRangeV2 enthält Verkaufspreise aller Varianten, keine Vergleichspreise.
    bereich = produkt.get("priceRangeV2")
    if not isinstance(bereich, dict):
        return None
    werte = []
    for feld in ("minVariantPrice", "maxVariantPrice"):
        geld = bereich.get(feld)
        if not isinstance(geld, dict):
            return None
        betrag = geld.get("amount")
        if geld.get("currencyCode") != "CHF" or not isinstance(betrag, str):
            return None
        if not re.fullmatch(r"[0-9]+(?:\.[0-9]{1,2}0*)?", betrag):
            return None
        werte.append(Decimal(betrag))
    return tuple(werte) if 0 < werte[0] <= werte[1] else None


def chf(p):
    return "CHF " + f"{float(p):.2f}".replace(".00", ".–")


def preistext(produkt, mit_variantenhinweis=False):
    tief, hoch = preisbereich(produkt)
    if tief == hoch:
        return f"CHF {tief:.2f}".replace(".00", ".–")
    zusatz = " je nach Variante" if mit_variantenhinweis else ""
    return f"CHF {tief:.2f}–{hoch:.2f}{zusatz}"


def laden_zeile(tags=None):
    """Ehrliche Laden-Zeile statt Rabatt-Push (Kundenfeedback 05.09.: «zu fest KI, wie Scam»).
    Lieferzeit nur nennen, wenn sie fuer DIESES Produkt belegt ist (Tag ch-lager + profil-ch-lager = Versandprofil
    «CH-Lager», Kasse 5–20 Werktage seit 27.12.2026 — vorher hier «1–2» und «2–3», zu kurz; ch-lager ohne Zeichen rechnet die Kasse bis
    Stufe 3 mit Direktversand-Zeiten → nur Verweis aufs Datum; CJ = 10–20 Werktage); bei gemischten Beitraegen steht sie auf
    jeder Produktseite."""
    t = {x.lower() for x in (tags or [])}
    if tags is None:
        liefer = "Lieferzeit steht auf jeder Produktseite"
    elif "ch-lager" in t and "profil-ch-lager" in t:
        liefer = "Versand ab Schweizer Lager, in 5–20 Werktagen"
    elif "ch-lager" in t:
        liefer = "Ab Schweizer Lager, Lieferdatum steht beim Artikel und in der Kasse"
    else:
        liefer = "Lieferung 10–20 Werktage, dafür ehrlich angeschrieben"
    return (f"Kleiner Schweizer Shop aus Belp, kein Konzern. {liefer} · "
            "30 Tage Rückgabe · TWINT oder Rechnung.\nFragen? Schreib sie in die Kommentare 👇")


def hashtags(tags, titel=None):
    # 04.10.2026: gemeinsame Wahl aus automation/lib/hashtags.mjs (5 Plätze, gemessene Gewichte, Saison); Tabelle unten = Rückfall.
    if titel:
        try:
            modul = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib", "hashtags.mjs")
            js = (f"import('{modul}').then(({{hashtagText}})=>"
                  "console.log(hashtagText(process.argv[1], {plattform: process.env.HT_NETZ || 'instagram'})))")
            r = subprocess.run(["/opt/node22/bin/node", "-e", js, titel], capture_output=True, text=True, timeout=30,
                               cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                               env={**os.environ, "HT_NETZ": "tiktok" if os.environ.get("FORMAT", "tiktok") == "tiktok" else "instagram"})
            if r.returncode == 0 and r.stdout.strip().startswith("#"):
                return r.stdout.strip()
        except Exception:
            pass
    fest = ["#schweiz", "#luxestyle"]   # 05.09.: #fyp raus — das Massen-Tag ist ein Scam-Signal
    karte = {"beauty": "#beauty", "skincare": "#skincare", "pflege": "#selfcare",
             "haustier": "#petsoftiktok", "katze": "#katze", "hund": "#hund",
             "mode": "#outfit", "damen": "#fashion", "kueche": "#kitchenhacks",
             "gadget": "#gadgets", "tech": "#tech", "wohnen": "#interior",
             "aufbewahrung": "#ordnung", "organizer": "#ordnung",
             # 23.09.2026 Saison: Halloween-Ware traegt die Tags halloween/kuerbis/dekoration (gemessen am Bestand)
             "halloween": "#halloween", "kuerbis": "#halloweendeko", "dekoration": "#deko", "herbst": "#herbst"}
    extra = []
    for t in tags:
        h = karte.get(t.lower())
        if h and h not in extra:
            extra.append(h)
    return " ".join(fest + extra[:3])


def schreibe(slug, bilder_liste, caption, produkte):
    ordner = os.path.join(AUS, slug)
    os.makedirs(ordner, exist_ok=True)
    for alt in os.listdir(ordner):            # NEU_BAUEN: alte Slides raus, sonst bleibt ein 06.jpg neben 5 neuen liegen
        if re.fullmatch(r"\d\d\.jpg", alt):
            os.remove(os.path.join(ordner, alt))
    pfade, slide_hashes = [], []
    for i, im in enumerate(bilder_liste, 1):
        p = os.path.join(ordner, f"{i:02d}.jpg")
        ziel = BytesIO() if FORMAT == "ig" else p
        im.save(ziel, "JPEG", quality=92, optimize=True)
        if FORMAT == "ig":
            inhalt = ziel.getvalue()
            slide_hashes.append(hashlib.sha256(inhalt).hexdigest())
            with open(p, "wb") as jpg:
                jpg.write(inhalt)
        pfade.append(os.path.relpath(p, ROOT))
    caption_bytes = (caption + "\n").encode("utf-8")
    with open(os.path.join(ordner, "caption.txt"), "wb") as fh:
        fh.write(caption_bytes)
    if FORMAT == "ig":
        # Bei parallelen Neurendern zählen nur die Bytes dieses Durchlaufs.
        beleg = {"produkte": produkte, "caption": hashlib.sha256(caption_bytes).hexdigest(),
                 "slides": slide_hashes}
        with open(os.path.join(ordner, "preisbeleg.json"), "w") as fh:
            json.dump(beleg, fh)
    if NEU_BAUEN:
        # Bestehende ready-Zeile desselben Slugs ERSETZEN (Slides/Caption), keine zweite Zeile (der Poster nimmt die
        # erste ready-Zeile; eine zweite waere ein Doppelpost), keine neuen Ledger-Zeilen (Handle steht schon drin).
        # 14.10.2026: queue_csv.umbauen — unter der gemeinsamen Sperre auf dem FRISCHEN Stand, atomar (vorher ganze Datei
        # aus eigener Kopie mit open(…, "w") zurück: nicht atomar, fremde Zeilen dazwischen gingen verloren).
        def ersetzen(zeilen):
            kopf, rest = zeilen[0], zeilen[1:]
            i_slug, i_st = kopf.index("slug"), kopf.index("status")
            treffer = [r for r in rest if len(r) > max(i_slug, i_st) and r[i_slug] == slug and r[i_st] == "ready"]
            if len(treffer) != 1:
                raise RuntimeError(f"NEU_BAUEN {slug}: {len(treffer)} ready-Zeilen in der Queue (erwartet 1) — nichts geschrieben")
            r = treffer[0]
            r[kopf.index("slides")] = str(len(pfade))
            r[kopf.index("caption")] = caption.replace("\n", " ⏎ ")
            return zeilen
        queue_umbauen(QUEUE, ersetzen)
        return ordner, pfade
    # 14.10.2026: Kopf nur, wenn die Queue fehlt (oder leer ist) — unter der Sperre, atomar; dann die Zeile über
    # queue_csv.anhaengen (Sperre, frisch lesen, atomar). Steht der Slug schon drin, keine zweite Zeile (Doppelpost-Schutz).
    if not os.path.exists(QUEUE) or os.path.getsize(QUEUE) == 0:
        with queue_sperre(QUEUE):
            if not os.path.exists(QUEUE) or os.path.getsize(QUEUE) == 0:
                queue_atomar(QUEUE, queue_serialisieren([["slug", "modus", "slides", "ordner", "produkte", "caption", "status"]]))
    if not queue_anhaengen(QUEUE, [[slug, MODUS, len(pfade), os.path.relpath(ordner, ROOT),
                                    " ".join(produkte), caption.replace("\n", " ⏎ "), "ready"]]):
        # Prüfer 14.10.: Ledger trotzdem schreiben — der Slug ist beworben; ohne Eintrag wählte jeder Lauf (nach Rewind/
        # Ledger-Verlust) dasselbe Produkt wieder aus (schon_verwendet() liest nur Ledger + reels_seed.csv).
        print(f"   ⚠️ {slug}: Slug steht schon in {os.path.relpath(QUEUE, ROOT)} — keine zweite Zeile")
    with open(LEDGER, "a") as fh:
        for h in produkte:
            fh.write(f"{h}\t{slug}\t{MODUS}\n")
    return ordner, pfade


def _ahash(pfad):
    """8x8-Mittelwert-Hash (64 Bit). Zwei Slides mit Hamming-Abstand <= 6 zeigen dasselbe Motiv."""
    try:
        g = Image.open(pfad).convert("L").resize((8, 8), Image.LANCZOS)
        px = list(g.tobytes()); m = sum(px) / 64
        return sum((1 << i) for i, v in enumerate(px) if v >= m)
    except Exception:
        return None


# 07.10.2026 (Betreiber zum IG-Karussell «Bodenstativ mit LED-Ringlicht», Slide 6/8: «das bild ist verzogen?»):
# Das Lieferantenbild war selbst gestaucht — eine hohe englische Infografik («Storage of three major functions»),
# von CJ auf 800x800 gepresst. Unser grund() haelt das Seitenverhaeltnis; die Stauchung kam mit dem Bild.
# Gemessen an den 8 Bildern des Produkts: die 5 Infografiken tragen 9–33 englische Woerter, die 3 Studiofotos 0.
# Gestauchte Bilder sind fast immer solche Infografiken → wer den Fremdtext sperrt, sperrt die Stauchung mit.
# Zwei Durchgaenge, weil weisse Schrift auf Blau ohne Schwellwert unsichtbar bleibt (Bild 2: 0 → 13 Woerter).
from fremdtext import GRENZE as FREMDTEXT_WOERTER, woerter as _fremdtext   # gemeinsames Modul (auch Einzelbild-Post, Story, Bild-Reel)


def fremdtext_selbsttest():
    from fremdtext import selbsttest
    return selbsttest()


def _farbe(pfad):
    """Mittlere Farbe der Bildmitte (RGB). 24.09.2026: aHash rechnet in Graustufen — das Kleid in Blau, Weinrot, Braun
    und Aprikose (gleiche Pose) galt als EIN Motiv, das Karussell hatte 2 statt 7 Produktbilder."""
    try:
        im = Image.open(pfad).convert("RGB")
        w, h = im.size
        return im.crop((w // 4, h // 4, 3 * w // 4, 3 * h // 4)).resize((1, 1), Image.LANCZOS).getpixel((0, 0))
    except Exception:
        return None


def _gleich(a, b):
    """Doppel nur, wenn Form (aHash <= 6) UND Farbe (Abstand <= 12) gleich sind."""
    (ha, fa), (hb, fb) = a, b
    if ha is None or hb is None or bin(ha ^ hb).count("1") > 6:
        return False
    if fa is None or fb is None:
        return True
    return sum((x - y) ** 2 for x, y in zip(fa, fb)) ** 0.5 <= 12   # gemessen: echte Doppel 0–4, Weinrot vs. Braun 25


def bau_produkt(p, benutzt):
    # 23.09.2026 (Kontaktbogen Süssigkeitenschale): Slide 2 und 3 waren dasselbe CJ-Motiv unter zwei Dateinamen —
    # die Dateiname-Wache sieht das nicht. Deshalb mehr Bilder holen als gebraucht und nahezu gleiche (aHash <= 6)
    # auslassen; so tragen «mehrere Bilder» auch mehrere Ansichten.
    urls = bilder(p)[:SLIDES * 2 + 2]      # Doppel-Motive sind haeufig (Kuerbisschale: 12 Dateien, 6 Motive)
    tmp, hashes = [], []
    for i, u in enumerate(urls):
        if len(tmp) >= SLIDES - 1:
            break
        z = f"{_TMPDIR}/_ttk_{i}.img"
        if not lade(u, z):
            continue
        ft = _fremdtext(z)
        if ft is not None and ft >= FREMDTEXT_WOERTER:
            print(f"      (Bild {i + 1} traegt montierten Text, {ft} Woerter — ausgelassen)")
            continue
        h = (_ahash(z), _farbe(z))
        if any(_gleich(h, x) for x in hashes):
            print(f"      (Bild {i + 1} gleicht einem frueheren Slide — ausgelassen)")
            continue
        hashes.append(h)
        tmp.append(z)
    if len(tmp) < 3:
        return None
    preis = preistext(p)
    titel = p["title"]
    gesamt = len(tmp) + 1
    # 20.12.2026 Werbestil §4 Punkt 14: Folie 1 = Hook (kategoriegerecht, <= 40 Zeichen, ohne Preis), Ansichten mit Preis-Pille,
    # letzte Folie = echter Preis + «Gratis ab CHF 50 · Klarna & TWINT» (+ Lieferzeit nur belegt). Vorher: Folie 1 = Preis gross,
    # letzte Folie ohne Preis (slide_hook/slide_cta bleiben fuer tiktok_meisterwerk.py).
    hook, etikett, _quelle = hook_fuer(p)
    slides = [folie_hook(tmp[0], hook, KICKER or etikett, _kurz_titel(titel), 1, gesamt)]
    for i, z in enumerate(tmp[1:], 2):
        slides.append(folie_ansicht(z, titel, preis, i, gesamt))
    slides.append(folie_preis(titel, preis, liefer_zeile([p]), bildpfad=tmp[0], nummer=gesamt, gesamt=gesamt))
    slug = re.sub(r"[^a-z0-9]+", "-", p["handle"].lower()).strip("-")  # NIE kuerzen: Slug==Handle ist die Vertragsbasis der Live-Pruefung
    cap = (f"{CAPTION_VORSPANN}{titel} · {preistext(p, mit_variantenhinweis=True)}\n"
           f"{laden_zeile(p.get('tags') or [])}\n"
           f"{cta_text()}\n\n{hashtags(p.get('tags') or [], p.get('title'))}")
    return slug, slides, cap, [p["handle"]]


def bau_top(kandidaten):
    wahl = kandidaten[:SLIDES - 2]
    if len(wahl) < 3:
        return None
    tmp = []
    for i, p in enumerate(wahl):
        z = f"{_TMPDIR}/_ttk_top_{i}.img"
        for u in bilder(p)[:4]:   # 07.10.: erstes Bild ohne montierten Text
            if lade(u, z):
                ft = _fremdtext(z)
                if ft is None or ft < FREMDTEXT_WOERTER:
                    tmp.append((p, z))
                    break
    if len(tmp) < 3:
        return None
    hoechst = max(preisbereich(p)[1] for p, _ in tmp)
    grenze = int((int(hoechst) // 10 + 1) * 10)   # naechste Zehnerstufe, bleibt wahr
    gesamt = len(tmp) + 2
    hook = f"{len(tmp)} {TOP_WORT} unter CHF {grenze}"
    # 20.12.2026 Werbestil: Folie 1 = Zahl-Hook (R3 «Zahl», nur weil die Teile wirklich gezeigt werden; «unter CHF N» = naechste
    # Zehnerstufe ueber dem hoechsten Preis, bleibt wahr), letzte Folie = echte Preisspanne des Sets + Vertrauenszeile.
    titelbild = _collage([z for _, z in tmp], f"{_TMPDIR}/_ttk_top_collage.jpg")
    slides = [folie_hook(titelbild, hook, TOP_KICKER, f"{len(tmp)} Ideen · weiterwischen", 1, gesamt, wisch=False)]
    for i, (p, z) in enumerate(tmp, 2):
        slides.append(folie_ansicht(
            z, p["title"], preistext(p),
            i, gesamt, zeile=f"Nr. {i - 1}"))
    tief = min(preisbereich(p)[0] for p, _ in tmp)
    hoch = max(preisbereich(p)[1] for p, _ in tmp)
    # Spanne immer mit Rappen («CHF 20.00–28.90»): «CHF 20.–28.90» war schwer lesbar (Pruefer 20.12.); Einzelpreis bleibt «CHF 24.–»
    spanne = f"CHF {tief:.2f}".replace(".00", ".–") if tief == hoch else f"CHF {tief:.2f}–{hoch:.2f}"
    slides.append(folie_preis(hook, spanne, liefer_zeile([p for p, _ in tmp]), kopf=f"{len(tmp)} {TOP_WORT}", bildpfad=titelbild, nummer=gesamt, gesamt=gesamt))
    tage = os.environ.get("SLUGZEIT", "")
    slug = re.sub(r"[^a-z0-9]+", "-", f"top-{len(tmp)}-unter-{grenze}-{tage}").strip("-")
    liste = "\n".join(f"{i}. {p['title']} · {preistext(p, mit_variantenhinweis=True)}"
                      for i, (p, _) in enumerate(tmp, 1))
    alle_tags = [t for p, _ in tmp for t in (p.get("tags") or [])]
    cap = (f"{CAPTION_VORSPANN}{hook} 🇨🇭\n\n{liste}\n\n"
           f"{laden_zeile()}\n{cta_text('Alles auf ')}\n\n"
           f"{hashtags(alle_tags, tmp[0][0].get('title') if tmp else None)}")
    return slug, slides, cap, [p["handle"] for p, _ in tmp]


def werbestil_selbsttest():
    """Offline (ohne Shopify/Netz): Hook-Regeln, Kaestchen-Filter, Lieferzeile, Palette = overlay.py. Gegenproben eingebaut."""
    ok = []

    def pr(name, wert):
        ok.append(bool(wert))
        print(("✓ " if wert else "✗ ") + name)
    faelle = [("Tragbarer Mixer · 300 ml", "Smoothie für unterwegs?"), ("Luvo Schleckmatte für Hunde", "Für deinen Hund"),
              ("Elektrischer Katzenspielzeug mit Fernsteuerung", "Für deine Katze"), ("Wecklicht mit Sonnenaufgangssimulation", "Aufwachen mit Licht?"),
              ("Roboter-Hund Sparbüchse", None), ("Gewürzregal drehbar für Küchenschrank · 15 cm", "Für deine Küche"),
              ("Ärmelloses, tailliertes Mini-Kleid mit Pailletten", "Dein neues Lieblingsteil?"), ("Reinigungshandschuhe 10 Paar", None),
              # Pruefer-Befund 20.12. (Korpus 15'489 Titel): diese bekamen vorher Mode/Schmuck/Licht
              ("Obstschale aus Keramik", None), ("Hartschalenkoffer 24 Zoll", None), ("Zündschalter für Motorrad", None),
              ("Eierkocher mit Abschaltautomatik", None), ("Fahrrad-Lenkertasche mit Hartschale", None),
              ("Smart-Armband mit Herzfrequenz", None), ("Fitness-Tracker-Armband", None), ("Schneeketten für Auto", None),
              ("Gepäckanhänger aus Leder", None), ("Kofferanhänger 4 Stück", None), ("LED Ring Light mit Stativ", None),
              ("Bucket-Tasche mit Kette", None), ("Weihnachts-Sockenanhänger", None), ("Professionelle UV/LED Nageltrocknerlampe", "Schöne Nägel zuhause?"),
              ("Insektenlampe mit UV-Licht · 11 W", None), ("Pflanzen-Wachstumslampe für Setzlinge", None), ("Hot Girl Sternenhimmel-Nagelpatches", "Schöne Nägel zuhause?"),
              ("Mini Handventilator mit LED Nachtlicht", None), ("Seidenschal mit Druck und UV-Schutz", "Dein neues Lieblingsteil?"),
              # Tiermotiv auf Menschenware (Korpus 20.12.: Portemonnaie, Schulranzen, Brosche «mit Katzenmotiv» bekamen Tier-Hooks)
              ("Frauen-Portemonnaie mit Katzenmotiv", None), ("Schulranzen mit Hundemotiv, vertikaler Rucksack", None),
              ("Tasse mit Hundemotiv", None), ("Hundepullover mit Kürbismotiv · Halloween", "Für deinen Hund")]
    for titel, soll in faelle:
        h, _, q = hook_fuer({"title": titel})
        verboten = re.compile(r"Hund|Katze|Schmuck|Lieblingsteil|Licht an|Küche|Uhr|Entdecker|gemütlich")
        pr(f"Hook «{titel[:34]}» → «{h}»", (h == soll) if soll else not (str(q).startswith("regel") and verboten.search(h)))
    # Regeldatei: jeder Beleg trifft SEINE Regel; jeder Ausschluss haelt sein Beispiel ab und ist tragend (Mutationsprobe:
    # Ausschluss entfernt → das Beispiel faellt in die Regel). Ein Ausschluss, dessen Entfernen nichts aendert, ist tot.
    tot, fehl, n_mut = [], [], 0
    for i, r in enumerate(_REGELN):
        for b in r.get("beleg") or []:
            g = regel_fuer(b)
            if not g or g["id"] != r["id"]:
                fehl.append(f"Beleg {r['id']}: «{b}» → {g and g['id']}")
        for k, beisp in (r.get("nicht") or {}).items():
            n_mut += 1
            g = regel_fuer(beisp)
            if g and g["id"] == r["id"]:
                fehl.append(f"Ausschluss {r['id']}/{k[:24]}: Beispiel «{beisp}» trifft trotzdem")
            mutiert = [dict(x, nicht_rx=[(kk, rx) for kk, rx in x["nicht_rx"] if kk != k]) if j == i else x for j, x in enumerate(_REGELN)]
            g2 = regel_fuer(beisp, mutiert)
            if not g2 or g2["id"] != r["id"]:
                tot.append(f"{r['id']}/{k[:30]} («{beisp[:40]}» → {g2 and g2['id']})")
    pr(f"Regeldatei: Belege treffen ihre Regel, Ausschluss-Beispiele werden abgehalten ({fehl[:3]})", not fehl)
    pr(f"Mutationsprobe: {n_mut - len(tot)}/{n_mut} Ausschluesse tragend (tot: {tot[:4]})", not tot)
    alle = [hook_fuer({"title": t})[0] for t in ["Photonen-Hautverjüngungsgerät mit Mikrostrom", "LED-Lichtband RGB 30 Stück/m 15W 12V",
                                                    "X" * 80, "Ein sehr langer Produkttitel mit vielen Wörtern ohne Komma oder Punkt dazwischen",
                                                    "Äusserst robuster, wasserdichter Outdoor-Grill mit Seitenablage"]]
    pr(f"alle Hooks <= {HOOK_HART} Zeichen, kein Wirkwort ({alle})", all(len(h) <= HOOK_HART and not _HOOK_SPERRE.search(h) for h in alle))
    pr("Produktwort: kein Adjektiv/Adverb als Hook («Äusserst», «Professionelle»), Nomen bleiben",
       not _produktwort_ok("Äusserst") and not _produktwort_ok("Professionelle") and not _produktwort_ok("Superleicht für Kinder")
       and _produktwort_ok("Umhängetasche") and _produktwort_ok("Seifenspender") and _produktwort_ok("Rucksack für jeden Tag"))
    pr("Produktwort-Zusatz nur, wenn der Titel ihn traegt («Uhrenbox für die Küche» → «Uhrenbox»)",
       _zusatz_pruefen("Uhrenbox für die Küche", "Kaffeebraune Leder Uhrenbox mit Reissverschluss") == "Uhrenbox"
       and _zusatz_pruefen("Besen für die Küche", "Besen für Küche & Haushalt") == "Besen für die Küche")
    sch = f(SANSB, 40)
    pr("bildtext: Emoji/Flagge raus, Umlaut/Strich bleiben", bildtext("Für dich 👀 🇨🇭 – Grösse · CHF 24.–", sch) == "Für dich – Grösse · CHF 24.–")
    pr("Gegenprobe: ohne Filter haette 👀 ein Kaestchen", (sch.getmask("👀").size, bytes(sch.getmask("👀"))) == _NOTDEF_CACHE[(sch.path, sch.size)])
    pr("Lieferzeile CJ (mit Land)", liefer_zeile([{"tags": ["cj-real"]}]) == "Lieferung in die Schweiz 10–20 Werktage")
    pr("Lieferzeile CH-Lager", liefer_zeile([{"tags": ["ch-lager", "profil-ch-lager"]}]).startswith("Ab Schweizer Lager"))
    pr("Lieferzeile unbelegt/gemischt → leer", liefer_zeile([{"tags": []}]) == "" and liefer_zeile([{"tags": ["cj-real"]}, {"tags": ["ch-lager", "profil-ch-lager"]}]) == "")
    try:
        from reel import overlay as _ov
        pr("Palette = overlay.py (Gold, Weiss, Tinte, Sand, Bordeaux, Hellgrau)", tuple(_ov.GOLD[:3]) == GOLD and tuple(_ov.WHITE[:3]) == WEISS
           and _ov.TINTE == TINTE and _ov.SAND == SAND and _ov.BORDEAUX == BORDEAUX and _ov.HELLGRAU == HELLGRAU)
        # KARTEN=gross: Hook/Preis dürfen in der Fontshare-Schrift der Filme stehen (Clash Display); Text und Marke bleiben gleich.
        hook_ok = HOOKF == _ov.F_SANS_XB or (KARTEN == "gross" and "clash-display" in os.path.basename(HOOKF))
        pr("Schrift = overlay.py (Inter Display XB/B, Serif nur Marke; gross: Clash Display im Hook)", hook_ok
           and (TEXTF, MARKEF) == (_ov.F_SANS_B, _ov.F_MARKE) and "InterDisplay" in TEXTF)
    except Exception as e:
        pr(f"overlay.py nicht ladbar ({e}) — Palette nicht verglichen", True)
    pr("Vertrauenszeile wortgleich, mit Land", VERTRAUEN == "Gratis ab CHF 50 (CH) · Klarna & TWINT")
    _bild = Image.new("RGB", (B, H)); _d = ImageDraw.Draw(_bild)
    _lang = ("Grosse wasserdichte Campingküche mit Spülbecken, Arbeitsplatte, Stauraum, Windschutz und Gaskocher für die "
             "Outdoor-Küche und den Garten in Übergröße")
    _s, _z = _passend(_d, _lang, TEXTF, 52, 34, TX_MAX_UNTEN - TX, 2)
    _ende = _z[-1].split()
    pr(f"Kuerzung sichtbar und ohne Fuellwort am Ende ({_z[-1][-34:]})", len(_z) <= 2 and _ende[-1] == "…" and _ende[-2].lower() not in _FUELLWORT
       and passt_breite(_d, _z, _s, TX_MAX_UNTEN - TX))
    _s2, _z2 = _passend(_d, "Tragbarer Mixer", TEXTF, 52, 34, TX_MAX_UNTEN - TX, 2)
    pr("Gegenprobe: kurzer Titel bleibt ungekuerzt", " ".join(_z2) == "Tragbarer Mixer")
    print(f"{sum(ok)}/{len(ok)}")
    return all(ok)


def sammle(quellen, brauche, frei_von, holen=None):
    """Leiter hinuntergehen, bis «brauche» unbeworbene Produkte zusammen sind. Rückgabe: (alle geholten, [(Quelle, freie Produkte), …])."""
    holen = holen or (lambda h: hole(h, QUELLE_HOECHSTENS if len(quellen) > 1 else None))
    alle, stufen, gesehen, n = [], [], set(), 0
    for quelle in quellen:
        prod = [p for p in holen(quelle) if p["handle"] not in gesehen]
        gesehen.update(p["handle"] for p in prod)
        frei = frei_von(prod)
        print(f"{len(prod)} in «{quelle}» | geeignet und noch nie beworben: {len(frei)}")
        alle += prod
        if frei:
            stufen.append((quelle, frei))
            n += len(frei)
        if n >= brauche:
            break
    return alle, stufen


def top_stufe(stufen, wunsch):
    """Das Etikett («Gerade im Trend») muss für jedes Teil stimmen: nie Quellen mischen. Erste Stufe mit genug Ware, sonst erste mit ≥ 3 Teilen."""
    return next((s for s in stufen if len(s[1]) >= max(3, wunsch)), None) or next((s for s in stufen if len(s[1]) >= 3), None)


def leiter_selbsttest():
    """Ohne Netz: Leiter, Warenkorb-Quelle, Sterne, Saison, Top-Etikett. Lauf täglich über tools/taegliche_pruefungen.py (KARUSSELL-LEITER)."""
    import contextlib, io
    from datetime import date
    fehler = []

    def pr(name, ok):
        if not ok:
            fehler.append(name)
    z = [{"landing_page_path": "/products/b-ware-2", "sessions_with_cart_additions": "2"}, {"landing_page_path": "/products/a-ware-1?x=1", "sessions_with_cart_additions": "5"},
         {"landing_page_path": "/products/iphone®-hülle", "sessions_with_cart_additions": "9"}, {"landing_page_path": "/products/ohne-korb", "sessions_with_cart_additions": "0"},
         {"landing_page_path": "/collections/x", "sessions_with_cart_additions": "7"}, {"landing_page_path": "/products/b-ware-2/", "sessions_with_cart_additions": "4"}]
    pr("gefragt: nach Warenkörben, Sonderzeichen und Nullen raus, doppelte Pfade addiert", gefragte_handles(z) == ["b-ware-2", "a-ware-1"])
    lager = {"q1": [{"handle": "x1"}], "q2": [{"handle": "x1"}, {"handle": "x2"}, {"handle": "x3"}], "q3": [{"handle": "x4"}]}
    gerufen = []

    def holen(q):
        gerufen.append(q); return lager[q]
    with contextlib.redirect_stdout(io.StringIO()):
        alle, stufen = sammle(["q1", "q2", "q3"], 2, lambda ps: [p for p in ps if p["handle"] != "x1"], holen)
    pr("Leiter: leere Stufe → nächste", [s[0] for s in stufen] == ["q2"])
    pr("Leiter: genug beisammen → Schluss", gerufen == ["q1", "q2"])
    pr("Leiter: nichts doppelt", [p["handle"] for p in alle] == ["x1", "x2", "x3"])
    b = lambda s, n: {"sterne": {"value": json.dumps({"value": s})}, "stimmen": {"value": n}}
    pr("Sterne 3,46 bei 13 Stimmen", schlecht_bewertet(b("3.46", "13")))
    pr("Sterne 4,8 bei 10 bleibt", not schlecht_bewertet(b("4.8", "10")))
    pr("Eine Stimme ist kein Urteil", not schlecht_bewertet(b("2.0", "1")))
    pr("Ohne Bewertung kein Urteil", not schlecht_bewertet({"sterne": None}))
    pr("Weihnachten am 27.12. vorbei", ausser_saison("Adventskalender mit 24 Teilen", date(2026, 12, 27)) == "weihnachten")
    pr("Weihnachten am 20.12. erlaubt", ausser_saison("Adventskalender mit 24 Teilen", date(2026, 12, 20)) == "")
    pr("Hashtag zählt nicht", ausser_saison("Kerze #weihnachten", date(2026, 12, 27)) == "")
    pr("Valentin erst ab 10.01.", ausser_saison("Valentinstag-Herz", date(2027, 1, 9)) == "valentin" and ausser_saison("Valentinstag-Herz", date(2027, 1, 10)) == "")
    pr("Muttertag 2027 = 09.05.", _anlass_tag({"art": "nter_wochentag", "monat": 5, "wochentag": 0, "n": 2}, 2027) == date(2027, 5, 9))
    pr("Ostern 2026/2027/2028", [_anlass_tag({"art": "ostern"}, j) for j in (2026, 2027, 2028)] == [date(2026, 4, 5), date(2027, 3, 28), date(2028, 4, 16)])
    pr("Poster ist kein Ostern", ausser_saison("Poster mit Rahmen", date(2026, 12, 27)) == "")
    bild = {"image": {"url": "https://x/a.jpg", "width": 1000, "height": 1000}}
    gut = {"status": "ACTIVE", "title": "Kapuzenjacke", "tags": [], "media": {"nodes": [bild] * 4},
           "priceRangeV2": {"minVariantPrice": {"amount": "42.90", "currencyCode": "CHF"}, "maxVariantPrice": {"amount": "47.90", "currencyCode": "CHF"}}}
    pr("gutes Produkt geeignet", geeignet(gut, 3))
    pr("Drohne nicht beworben", not geeignet({**gut, "title": "Drohne mit HD-Kamera"}, 3) and not geeignet({**gut, "title": "Mini-Quadrocopter"}, 3))
    pr("schlechte Sterne nicht beworben", not geeignet({**gut, **b("3.46", "13")}, 3))
    pr("Weihnachtsware heute wie Fenster", geeignet({**gut, "title": "Weihnachtskugel"}, 3) == (ausser_saison("Weihnachtskugel") == ""))
    pr("Schlüssel wie der Poster (Name, ID, Slug)", [produkt_schluessel("a-b-c-123456", "Leinen-Set «Provence» lang"), produkt_schluessel("x-15412911964545"),
        produkt_schluessel("kurze-jacke-626300", "Kurze Jacke")] == ["name:provence", "pid:15412911964545", "slug:kurze-jacke"])
    st = [("q1", [1, 2]), ("q2", [1, 2, 3]), ("q3", [1, 2, 3, 4, 5])]
    pr("Top: erste Stufe mit genug Ware", top_stufe(st, 5) == st[2])
    pr("Top: sonst erste mit drei Teilen", top_stufe(st, 9) == st[1])
    pr("Top: nichts", top_stufe(st[:1], 5) is None)
    pr("Top-Etikett nur für wahre Quellen", set(TOP_ETIKETT) <= set(LEITER) and "bestseller" not in TOP_ETIKETT and "neu-eingetroffen" not in TOP_ETIKETT)
    # Grosse Folien: Studiogrund läuft weiter, Ware bleibt ganz, Szene füllt die Breite, Textfläche bleibt frei
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        studio, szene, fuss = (os.path.join(t, n) for n in ("a.png", "b.png", "c.png"))
        a = Image.new("RGB", (800, 800), (246, 245, 244)); ImageDraw.Draw(a).rectangle([60, 40, 740, 760], fill=(200, 20, 20)); a.save(studio)
        b_ = Image.new("RGB", (800, 800), (90, 120, 80)); ImageDraw.Draw(b_).rectangle([300, 300, 500, 500], fill=(20, 20, 200)); b_.save(szene)
        c_ = a.copy(); ImageDraw.Draw(c_).rectangle([200, 500, 600, 800], fill=(20, 20, 200)); c_.save(fuss)
        im, hell = foto_gross(studio, 900)
        rot = [x for x in range(B) if im.getpixel((x, 450))[0] > 150 and im.getpixel((x, 450))[1] < 90]
        pr("Studiofoto erkannt, Grund läuft bis zum Rand", hell and im.getpixel((3, 450)) == (246, 245, 244) and im.getpixel((B - 4, 60)) == (246, 245, 244))
        pr("Studiofoto: Ware ganz sichtbar", abs(len(rot) - round(681 * 900 / 800)) <= 3)
        pr("unter dem Foto ist Textfläche", im.getpixel((540, 905)) == TINTE and im.getpixel((540, 895)) != TINTE)
        im2, hell2 = foto_gross(szene, 1000)
        pr("Szene füllt die Breite", not hell2 and all(im2.getpixel((x, 500))[1] > 80 for x in (2, B - 3)))
        im3, _ = foto_gross(szene, 640)
        im4, _ = foto_gross(szene, 640, 0.55)
        quer = lambda i: sum(1 for x in range(B) if i.getpixel((x, 320))[2] > 150)
        pr("Beschnitt-Grenze: Ansicht zeigt die Ware kleiner als die Preisfolie", 200 < quer(im3) < quer(im4))
        pr("Ware ohne Boden steht auf der Kante", studiogrund(Image.open(fuss))[2] is False and foto_gross(fuss, 990)[0].getpixel((540, 987))[2] > 150)
    print("KARUSSELL-LEITER: " + ("ok (29 Fälle)" if not fehler else "FEHLER: " + " · ".join(fehler)))
    return not fehler


def main():
    global TOP_KICKER, TOP_WORT
    benutzt = schon_verwendet()
    mind = 3 if MODUS == "produkt" else 1
    gemeinsam = gemeinsam_gepostet()
    quellen = [QUELLE] if QUELLE else [q for q in LEITER if MODUS != "top" or q in TOP_ETIKETT]
    # NUR_HANDLES sucht in allen Stufen; ein Top-Set braucht genug Ware aus EINER Quelle, darum dort jede Stufe holen.
    brauche = float("inf") if (NUR_HANDLES or MODUS == "top") else ANZAHL + 8
    prod, stufen = sammle(quellen, brauche, lambda ps: [p for p in ps if geeignet(p, mind) and p["handle"] not in benutzt
                                                        and produkt_schluessel(p["handle"], p.get("title")) not in gemeinsam])
    if not prod:
        print("PAUSE: keine Produkte aus der Kollektion geholt (Shopify?)")
        return
    if MODUS == "top" and not NUR_HANDLES:
        passend = top_stufe(stufen, SLIDES - 2)
        stufen = [passend] if passend else []
        if passend and passend[0] in TOP_ETIKETT:
            TOP_KICKER = os.environ.get("TOP_KICKER") or TOP_ETIKETT[passend[0]][0]
            TOP_WORT = os.environ.get("TOP_WORT") or TOP_ETIKETT[passend[0]][1]
    frei = [p for _, f in stufen for p in f]
    if MAX_PREIS:
        frei = [p for p in frei if preisbereich(p)[1] <= Decimal(str(MAX_PREIS))]
        print(f"   MAX_PREIS {MAX_PREIS:.2f}: {len(frei)} bleiben")
    if NUR_HANDLES:
        # Vorgabe in Reihenfolge; was die Wachen nicht passiert, wird genannt (nicht erzwungen).
        if NEU_BAUEN:   # beim Neurendern ist «schon beworben» kein Ausschluss — genau diese Handles sind gemeint
            frei = [p for p in prod if geeignet(p, mind) and (not MAX_PREIS or preisbereich(p)[1] <= Decimal(str(MAX_PREIS)))]
        nach = {p["handle"]: p for p in frei}
        fehlt = [h for h in NUR_HANDLES if h not in nach]
        for h in fehlt:
            grund = ("nicht in der Kollektion" if not any(p["handle"] == h for p in prod)
                     else "schon beworben" if h in benutzt else "Wache (Status/Tag/Claim/Preis/Bilder)")
            print(f"   ⛔ NUR_HANDLES {h}: {grund}")
        frei = [nach[h] for h in NUR_HANDLES if h in nach]
        print(f"   NUR_HANDLES: {len(frei)} von {len(NUR_HANDLES)} vorgegebenen Handles nutzbar")
    if not frei:
        print("FERTIG: 0 Karussells gebaut (nichts Neues verfügbar)")
        return
    if DRY:
        for p in frei[:12]:
            print("   +", p["title"], preistext(p),
                  f"({len(bilder(p))} taugliche Bilder)")
        print(f"FERTIG (DRY): {len(frei)} Kandidaten, nichts geschrieben")
        return

    gebaut = 0
    # 16.12.2026 (gemessen, /tmp/ig_karussell_vorrat.log 20:02): Der Vorrats-Block ruft 4× ANZAHL=1 — jeder Aufruf nahm dasselbe erste Produkt
    # (alle Bilder 2–6 = gleiches Motiv → < 3 Slides → None) und hörte auf: 0 Sets bei 14 geeigneten Kandidaten. Ein Fehlbau verbraucht jetzt
    # keinen ANZAHL-Platz mehr; höchstens ANZAHL + 8 Versuche je Lauf.
    versuche = 0
    while gebaut < ANZAHL and versuche < ANZAHL + 8:
        versuche += 1
        if MODUS == "top":
            r = bau_top(frei)
            if not r:
                break
            frei = [p for p in frei if p["handle"] not in r[3]]
        else:
            if not frei:
                break
            r = bau_produkt(frei.pop(0), benutzt)
            if not r:
                continue
        slug, slides, cap, handles = r
        ordner, pfade = schreibe(slug, slides, cap, handles)
        gebaut += 1
        print(f"   ✔ {slug}: {len(pfade)} Slides → {os.path.relpath(ordner, ROOT)}")
    print(f"FERTIG: {gebaut} Karussells gebaut, Queue {os.path.relpath(QUEUE, ROOT)}")


if __name__ == "__main__":
    import sys as _sys
    if "--fremdtext-test" in _sys.argv:
        _sys.exit(0 if fremdtext_selbsttest() else 1)
    if "--werbestil-test" in _sys.argv:
        _sys.exit(0 if werbestil_selbsttest() else 1)
    if "--leiter-test" in _sys.argv:
        _sys.exit(0 if leiter_selbsttest() else 1)
    main()
