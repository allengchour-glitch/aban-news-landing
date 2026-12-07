#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kollektionstexte_1207.py — Kaufberatung + SEO-Titel/-Meta für dünne Kollektionen als ZUFALLSVERSUCH (07.12.2026, Betreiber «push mehr verkäufe» / «weiter»).

ANLASS (GEMESSEN 07.12. ~16:25 UTC, `dropship/VERKAUFS-PUSH-0712.md`, Nachtrag): von 1'549 veröffentlichten Kollektionen mit ≥ 15 Produkten tragen 1'270 weniger als
80 Wörter Text. ChatGPT-Sitzungen je Kollektion in 60 Tagen: 0.16 (< 80 Wörter) · 0.58 (80–199) · 1.81 (≥ 200); Warenkorb-Quote 3.3 % · 7.5 % · 12.2 %. ABER: die langen Texte
stehen auf den wichtigsten Seiten (Auswahlverzerrung) — ob Text Besuche BRINGT, ist offen. Darum KEIN Massenlauf, sondern ein Versuch:
  · Auswahl: 507 geeignete dünne Kollektionen (≥ 20 Produkte, < 80 Wörter, sichere Warengruppen), getrennt nach «besucht (60 T)» und «nicht besucht»,
    mit festem Zufallskern (seed 1207) 200 gezogen, je zur Hälfte BEHANDELT und KONTROLLE; nach dem Ausschluss riskanter Warengruppen (VOR dem ersten Schreiben, beidseitig)
    bleiben BEHANDELT 80 und KONTROLLE 86. Zuteilung: dropship/kollektionstexte-1207/zuteilung.json.
  · Die Kontrolle bleibt bis zur Messung (~21.12.) unberührt und bekommt DANACH den Text (kein Entzug).
  · Messung: Sitzungen/Warenkörbe je Kollektion, ChatGPT und alle Quellen, 21 Tage vor gegen 21 Tage nach dem Schreiben, behandelt gegen Kontrolle (`--messen`).

WAS ES TUT: je behandelter Kollektion EIN Abschnitt Kaufberatung (H2, Stichpunkte, 1–3 H3-Fragen) wird hinter den vorhandenen Einleitungstext gesetzt; SEO-Titel (≤ 60 Zeichen)
und -Meta (≤ 155) werden neu geschrieben (beide Felder, SEOInput ersetzt). NICHT ANGEFASST (Byte für Byte): alles ab dem ersten Schutzblock — Vertrauenszeile «🚚 Lieferzeit …»,
<!--gd2-->, «<h2>Häufige Fragen</h2>», «<!-- ls-verwandt -->» (Regeln der anderen Schreiber, siehe elektronik_seo_0512.py / kollektion_versprechen_s3.py).
Texte schreibt die Sitzung (Agenten + Prüfer), NICHT Groq/Kimi. Fakten nur aus den ACTIVE-Titeln und -Tags der Kollektion (Belegpflicht, Abschnitt BELEG).

TORE (jedes verwirft den Text, `--pruefen`): nur h2/h3/p/ul/li/strong/em/a, ausgeglichen · genau ein H2, 1–3 H3 · 120–260 Wörter · du-Form, kein ß, kein «!», keine Emojis ·
keine Hype-/Qualitätswörter · keine Zusagen (Preis, Lieferung, Rückgabe, Rabatt, Lager, Schweiz/Swiss) · keine Heil-/Gesundheits-/Sicherheits-/Prüfzeichen-Aussagen · keine Marken ·
BELEG: Material-/Merkmalswörter (Leder, Silber, wasserdicht, Bluetooth …) nur, wenn sie in ≥ 2 ACTIVE-Titeln oder -Tags der Kollektion stehen · höchstens 3 Links, nur auf
veröffentlichte Kollektionen mit ≥ 15 Produkten (nicht auf sich selbst) · SEO-Titel endet auf « | LuxeStyle», SEO-Meta endet auf den festen Satz «Versandfrei CH ab CHF 50 nach Rabatt.».

Ledger (Altwerte, nie überschrieben): dropship/kollektionstexte-1207/vorher.json · Texte: dropship/kollektionstexte-1207/texte/<handle>.json · Pakete (Mitglieder-Daten der Schreiber):
dropship/kollektionstexte-1207/pakete/<handle>.json.

  python3 automation/kollektionstexte_1207.py --selbsttest          # Kanarienvögel je Tor, Mutationsprobe, ohne Netz
  python3 automation/kollektionstexte_1207.py --pruefen [pfad|dir]  # alle Tore gegen die Pakete, ohne Netz (Exit 1 bei Fund)
  python3 automation/kollektionstexte_1207.py --duplikate [dir]     # 5-Wort-Folgen gleich in zwei Texten
  python3 automation/kollektionstexte_1207.py                       # Trockenlauf: liest live, zeigt, schreibt nichts
  SCHARF=1 python3 automation/kollektionstexte_1207.py              # schreibt (nur Gruppe «behandelt»), liest zurück, Ledger, IndexNow-Liste
  SCHARF=1 python3 automation/kollektionstexte_1207.py --zurueck    # alles auf die Altwerte
  python3 automation/kollektionstexte_1207.py --wache               # täglich lesend: Abschnitt da, Schutzblöcke heil
  python3 automation/kollektionstexte_1207.py --messen              # Vorher/Nachher behandelt gegen Kontrolle (ShopifyQL)
Letzte Zeile: «KOLL-TEXTE-1207: …».
"""
import collections
import datetime as dt
import glob
import json
import os
import re
import sys
import time
import urllib.request
from html.parser import HTMLParser

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
ORDNER = os.path.join(REPO, "dropship", "kollektionstexte-1207")
TEXTE = os.path.join(ORDNER, "texte")
PAKETE = os.environ.get("PAKETE") or os.path.join(ORDNER, "pakete")
ZUTEILUNG = os.path.join(ORDNER, "zuteilung.json")
LEDGER = os.path.join(ORDNER, "vorher.json")
STAND = os.path.join(REPO, "dropship", "_kollektionstexte_1207_stand.json")
SHOP = "au3j0y-hq.myshopify.com"
API = "2025-10"
GRATIS = "Versandfrei CH ab CHF 50 nach Rabatt."
MARKE = " | LuxeStyle"
SCHUTZ = ("<!--gd2-->", "<!-- ls-verwandt -->", "<!-- /ls-verwandt -->")
TAIL_RE = re.compile(r"<p>[^<]*🚚 Lieferzeit auf jeder Produktseite|<!--gd2-->|<h2[^>]*>\s*Häufige Fragen|<!--\s*ls-verwandt\s*-->")
FAQ_RE = re.compile(r"<h2[^>]*>\s*Häufige Fragen")

# ───────────────────────────── Tore ─────────────────────────────
ERLAUBT_TAGS = {"h2", "h3", "p", "ul", "li", "strong", "em", "a"}
SIE = re.compile(r"\b(Sie|Ihr|Ihre|Ihren|Ihrem|Ihrer|Ihres|Ihnen)\b")
EMOJI = re.compile("[\U0001F000-\U0001FFFF☀-➿⬀-⯿️]")
HYPE = re.compile(r"hochwertig|perfekt|ideal|optimal|einzigartig|Premium|sorgt für|garantiert|Bestseller|erstklassig|luxuriös|exklusiv|unschlagbar|revolutionär|traumhaft|"
                  r"atemberaubend|bezaubernd|ein Muss|must-have|Nr\.\s*1|beste[rnms]?\b|Top-?Qualität|Spitzenqualität|überzeugt|begeistert|angesagt|trendig|"
                  r"hype|viral|kuratiert|meistverkauft|beliebt(?:este|esten|er)?\b|Lieblingsstück|Highlight|Must", re.I)
ZUSAGEN = re.compile(r"\bCHF\b|\bFr\.|Rappen|Werktag|Rückgabe|Rückgaberecht|Lieferzeit|Lieferung|Versand|kostenlos|gratis|versandfrei|Rabatt|WELCOME|Garantie|Geld-zurück|"
                     r"\d+\s*(Artikel|Produkte|Modelle|Stück|Varianten)\b|Schweiz|Schweizer|\bSwiss|auf Lager|Lager\b|vorrätig|sofort lieferbar|Express|Bestell", re.I)
GESUNDHEIT = re.compile(r"Schmerz|Rücken|Gelenk|Durchblutung|Allergi|hypoallergen|ungiftig|schadstoff|gesund|Gesundheit|medizin|therap|heil(?:t|en|ung|end)|lindert|linder|entzünd|Stress|"
                        r"Schlafqualität|Immun|haut(?:verträglich|freundlich)|antibakter|keimfrei|BPA|lebensmittel(?:echt|sicher)|food-?grade|\bCE\b|\bTÜV|zertifiziert|"
                        r"geprüft|getestet|\bDIN\b|\bEN\s?\d+|kindersicher|\bFDA|unbedenklich|sicher für|Sicherheitsstandard|Verletzung|Unfall|Schutz vor|schützt vor", re.I)
RISIKO = re.compile(r"Klinge|Messer|Cutter|Skalpell|Rasier|Waffe|Pistole|Gewehr|Pfeil|Bogen\b|Munition|Pfefferspray|Taser|Schlagring|Armbrust|Feuerzeug|Zigarette|Tabak|"
                    r"Alkohol|Cannabis|CBD|Vape|Erotik|Dessous|Sex|Waffen|taktisch|militär|Tarn|Kampf|Explosi|Brand(?:gefahr|schutz)|Atemschutz|Schutzmaske|Gasflasche|Brenner", re.I)
MARKEN = ("apple|iphone|ipad|samsung|huawei|xiaomi|sony|bose|jbl|nike|adidas|puma|reebok|new balance|converse|vans|skechers|gucci|prada|chanel|dior|versace|balenciaga|burberry|"
          "louis vuitton|hermes|hermès|fendi|armani|boss|lacoste|ralph lauren|tommy|calvin klein|levi|zara|h&m|uniqlo|ikea|dyson|lego|disney|marvel|pokemon|pokémon|hello kitty|"
          "star wars|harry potter|barbie|nintendo|playstation|xbox|rolex|omega|casio|seiko|swatch|tissot|pandora|swarovski|tiffany|cartier|bulgari|bvlgari|van cleef|thomas sabo|"
          "stanley|yeti|thermos|nespresso|tupperware|ray-?ban|oakley|north face|patagonia|timberland|ugg|birkenstock|crocs|hunkemöller|victoria|paula|essie|opi|l'oréal|loreal|nivea|"
          "garmin|fitbit|gopro|dji|canon|nikon|philips|bosch|siemens|miele|tefal|zwilling|wmf|fissler|victorinox|opinel|zippo|ferrari|porsche|bmw|mercedes|audi|vw|volkswagen|tesla")
MARKEN_RE = re.compile(r"(?<![a-zäöü])(?:" + MARKEN + r")(?![a-zäöü])", re.I)
# Material-/Merkmalswörter: nur mit Beleg (≥ 2 ACTIVE-Titel oder -Tags der Kollektion). Wortanfänge, deutsch (Komposita: «Edelstahlring» trifft «edelstahl»).
BELEG_WOERTER = [
    "leder", "kunstleder", "wildleder", "lederimitat", "pu-", "edelstahl", "stahl", "titan", "silber", "925", "sterling", "gold", "vergoldet", "roségold", "rosegold", "kupfer",
    "messing", "bronze", "zink", "legierung", "zirkonia", "zirkon", "strass", "kristall", "perle", "perlen", "muschel", "jade", "achat", "opal", "moissanit", "diamant", "baumwolle",
    "wolle", "kaschmir", "seide", "satin", "leinen", "samt", "fleece", "daunen", "polyester", "nylon", "canvas", "denim", "strick", "spitze", "mesh", "tüll", "filz", "plüsch",
    "holz", "bambus", "keramik", "porzellan", "glas", "silikon", "kunststoff", "acryl", "aluminium", "metall", "gummi", "neopren", "wasserdicht", "wasserabweisend", "wasserfest",
    "atmungsaktiv", "winddicht", "reflektierend", "gefüttert", "thermo", "led", "bluetooth", "usb", "akku", "batterie", "solar", "magnet", "gravur", "personalisiert",
    "verstellbar", "faltbar", "klappbar", "stapelbar", "rutschfest", "spülmaschine", "mikrowelle", "antihaft", "unisex", "kapuze", "reissverschluss", "knopf", "gürtel",
    "stretch", "elastisch", "gestrickt", "gewebt", "wattiert", "isoliert", "doppelwandig", "vakuum", "feuerfest", "hitzebeständig", "bpa", "gegossen", "gehärtet", "emailliert",
    "geschmiedet", "natur", "bio", "recycelt", "vegan", "handgemacht", "handgefertigt", "vintage", "retro", "boho", "minimalistisch", "oversize", "slim", "skinny", "high-waist",
]


class Pruefer(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.fehler, self.tags, self.links = [], [], collections.Counter(), []
        self.leer = {"br", "img", "hr"}

    def handle_starttag(self, tag, attrs):
        self.tags[tag] += 1
        if tag not in ERLAUBT_TAGS:
            self.fehler.append(f"Tag <{tag}> nicht erlaubt")
        if tag == "a":
            href = dict(attrs).get("href", "")
            self.links.append(href)
            extra = [k for k, _ in attrs if k != "href"]
            if extra:
                self.fehler.append(f"<a> mit Attribut {extra}")
        elif attrs:
            self.fehler.append(f"<{tag}> mit Attribut {[k for k, _ in attrs]}")
        if tag not in self.leer:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            self.fehler.append(f"</{tag}> passt nicht zu {self.stack[-1:]}")
        else:
            self.stack.pop()


def text(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).strip()


def woerter(html):
    return len(text(html).split())


def beleg_menge(paket):
    """Kleinbuchstaben-Text aller ACTIVE-Titel + Tags, getrennt je Titel, für die Zählung «in ≥ 2 Titeln»."""
    titel = [t.lower() for t in paket.get("mitglieder_titel", [])]
    tags = [re.sub(r"\s*\(\d+×\)$", "", t).lower() for t in paket.get("tags_haeufig", [])]
    return titel, tags


def beleg_fehler(txt, paket):
    titel, tags = beleg_menge(paket)
    low = txt.lower()
    fehl = []
    for w in BELEG_WOERTER:
        if re.search(r"(?<![a-zäöüß])" + re.escape(w), low):
            n = sum(1 for t in titel if re.search(r"(?<![a-zäöüß])" + re.escape(w), t)) + sum(1 for t in tags if re.search(r"(?<![a-zäöüß])" + re.escape(w), t))
            if n < 2:
                fehl.append(w)
    return fehl


def pruefe(t, paket, bekannte):
    """→ Liste von Fehlern (leer = alle Tore bestanden). t = {handle, abschnitt_html, seo_title, seo_meta}; bekannte = {handle: n} der veröffentlichten Kollektionen."""
    f = []
    h = (t.get("handle") or "").strip()
    html = (t.get("abschnitt_html") or "").strip()
    st, sm = (t.get("seo_title") or "").strip(), (t.get("seo_meta") or "").strip()
    if not h or not html or not st or not sm:
        return ["Feld fehlt (handle/abschnitt_html/seo_title/seo_meta)"]
    p = Pruefer()
    p.feed(html)
    f += p.fehler
    if p.stack:
        f.append(f"offene Tags {p.stack}")
    if not html.startswith("<h2>"):
        f.append("beginnt nicht mit <h2>")
    if p.tags["h2"] != 1:
        f.append(f"{p.tags['h2']} H2 statt 1")
    if not 1 <= p.tags["h3"] <= 3:
        f.append(f"{p.tags['h3']} H3 statt 1–3")
    w = woerter(html)
    if not 120 <= w <= 260:
        f.append(f"{w} Wörter statt 120–260")
    gesamt = text(html) + " " + st + " " + sm.replace(GRATIS, "")
    for name, rx in (("Sie-Form", SIE), ("Hype-Wort", HYPE), ("Zusage/Land/Preis", ZUSAGEN), ("Gesundheit/Prüfzeichen", GESUNDHEIT), ("Marke", MARKEN_RE), ("Risikowort", RISIKO)):
        m = rx.search(gesamt)
        if m:
            f.append(f"{name}: «{m.group(0)}»")
    if "ß" in gesamt:
        f.append("enthält ß")
    if "!" in gesamt:
        f.append("enthält «!»")
    if EMOJI.search(gesamt):
        f.append("enthält Emoji")
    if len(p.links) > 3:
        f.append(f"{len(p.links)} Links statt höchstens 3")
    for href in p.links:
        m = re.match(r"^/collections/([a-z0-9\-]+)$", href)
        if not m:
            f.append(f"Link «{href}» nicht /collections/<handle>")
        elif m.group(1) == h:
            f.append("Link auf die eigene Kollektion")
        elif bekannte.get(m.group(1), 0) < 15:
            f.append(f"Link-Ziel «{m.group(1)}» unbekannt oder < 15 Produkte")
    if paket is not None:
        miss = beleg_fehler(gesamt, paket)
        if miss:
            f.append("ohne Beleg in ≥ 2 aktiven Titeln/Tags: " + ", ".join(miss))
    if len(st) > 60 or not st.endswith(MARKE):
        f.append(f"SEO-Titel {len(st)} Zeichen / Endung «{MARKE}» fehlt")
    if len(sm) > 155 or not sm.endswith(GRATIS) or len(sm) < 90:
        f.append(f"SEO-Meta {len(sm)} Zeichen (90–155) / Endung «{GRATIS}» fehlt")
    return f


# ───────────────────────────── Einsetzen ─────────────────────────────
def teile(html):
    m = TAIL_RE.search(html)
    i = m.start() if m else len(html)
    return html[:i], html[i:]


def einsetzen(alt, abschnitt):
    """Neuer descriptionHtml: Kopf unverändert + Abschnitt + Schwanz byte-gleich. Fail-closed."""
    marke = re.match(r"<h2>.*?</h2>", abschnitt).group(0)
    if marke in alt:
        return alt
    kopf, schwanz = teile(alt)
    sep = "" if kopf.endswith("\n") or not kopf else "\n"
    neu = kopf + sep + abschnitt + ("\n" if schwanz and not schwanz.startswith("\n") else "") + schwanz
    if not neu.endswith(schwanz) or not neu.startswith(kopf):
        raise ValueError("Kopf/Schwanz nicht byte-gleich")
    return neu


def schutz_verloren(vorher, jetzt):
    weg = [k for k in SCHUTZ if (jetzt or "").count(k) < (vorher or "").count(k)]
    if len(FAQ_RE.findall(jetzt or "")) < len(FAQ_RE.findall(vorher or "")):
        weg.append("FAQ")
    return weg


# ───────────────────────────── Shopify ─────────────────────────────
def gql(q, v=None):
    tok = open("/tmp/cj_shop_token.txt").read().strip()
    req = urllib.request.Request(f"https://{SHOP}/admin/api/{API}/graphql.json", data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
    grund = ""
    for a in range(6):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=90))
            if d.get("data") is not None and not d.get("errors"):
                ts = ((d.get("extensions") or {}).get("cost") or {}).get("throttleStatus") or {}
                if ts and ts.get("currentlyAvailable", 1000) < 300:     # Eimer-Etikette
                    time.sleep(3)
                return d["data"]
            grund = str((d.get("errors") or [{}])[0].get("message", "keine Daten"))[:160]
        except Exception as e:
            grund = f"{type(e).__name__}: {e}"[:160]
        time.sleep(3 + 3 * a)
    raise RuntimeError(f"Shopify antwortet nicht ({grund})")


Q = 'query($h:String!){ c:collectionByHandle(handle:$h){ id handle descriptionHtml seo{ title description } } }'
M = ('mutation($i:CollectionInput!){ collectionUpdate(input:$i){ collection{ id descriptionHtml seo{ title description } } '
     'userErrors{ field message } } }')


def norm(h):
    return re.sub(r">\s+<", "><", (h or "").strip())


def lade_texte(pfad=None):
    pfad = pfad or TEXTE
    dateien = [pfad] if os.path.isfile(pfad) else sorted(glob.glob(os.path.join(pfad, "*.json")))
    return [json.load(open(d, encoding="utf-8")) for d in dateien]


def lade_paket(h):
    p = os.path.join(PAKETE, f"{h}.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def bekannte_kollektionen():
    """{handle: Produktzahl} aus dem Paket-Verzeichnis (verwandte Kollektionen) + alle.json, falls vorhanden; sonst live."""
    pfad = os.path.join(ORDNER, "kollektionen_bekannt.json")
    if os.path.exists(pfad):
        return json.load(open(pfad, encoding="utf-8"))
    out, after = {}, None
    q = ('query($a:String){ collections(first:100, after:$a){ pageInfo{hasNextPage endCursor} nodes{ handle productsCount{count} '
         'pub: publishedOnPublication(publicationId:"gid://shopify/Publication/301970915713") } } }')
    for _ in range(30):
        d = gql(q, {"a": after})["collections"]
        for x in d["nodes"]:
            if x.get("pub"):
                out[x["handle"]] = x["productsCount"]["count"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        after = d["pageInfo"]["endCursor"]
    json.dump(out, open(pfad, "w", encoding="utf-8"), ensure_ascii=False)
    return out


def cmd_pruefen(pfad=None):
    texte = lade_texte(pfad)
    bek = bekannte_kollektionen()
    schlecht = 0
    for t in texte:
        fehler = pruefe(t, lade_paket(t.get("handle", "")), bek)
        if fehler:
            schlecht += 1
            print(f"✗ {t.get('handle')}: " + " | ".join(fehler))
        else:
            print(f"✓ {t.get('handle')} ({woerter(t['abschnitt_html'])} Wörter)")
    print(f"KOLL-TEXTE-1207 PRÜFEN: {len(texte)} Texte · {schlecht} mit Fund")
    return 1 if schlecht else 0


def cmd_duplikate(pfad=None):
    texte = lade_texte(pfad)
    folgen = collections.defaultdict(set)
    for t in texte:
        w = re.findall(r"[a-zäöü0-9]+", text(t["abschnitt_html"]).lower())
        for i in range(len(w) - 4):
            folgen[" ".join(w[i:i + 5])].add(t["handle"])
    paare = collections.Counter()
    for fo, hs in folgen.items():
        if len(hs) >= 2:
            for a in hs:
                for b in hs:
                    if a < b:
                        paare[(a, b)] += 1
    schlimm = [(p, n) for p, n in paare.most_common() if n >= 6]
    for (a, b), n in schlimm[:30]:
        print(f"⚠ {a} ↔ {b}: {n} gleiche 5-Wort-Folgen")
    print(f"KOLL-TEXTE-1207 DUPLIKATE: {len(texte)} Texte · {len(schlimm)} Paare mit ≥ 6 gleichen Folgen")
    return 1 if schlimm else 0


def cmd_anwenden(scharf, zurueck=False):
    zut = json.load(open(ZUTEILUNG, encoding="utf-8"))
    behandelt = set(zut["behandelt"])
    ledger = json.load(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else {}
    gemeldet, fehler, geschrieben = [], 0, 0
    if zurueck:
        for h, alt in sorted(ledger.items()):
            d = gql(Q, {"h": h})["c"]
            if not d:
                print(f"  ? {h}: Kollektion fehlt"); continue
            if not scharf:
                print(f"  (Trocken) {h}: würde auf Altwert zurück"); continue
            r = gql(M, {"i": {"id": d["id"], "descriptionHtml": alt["html"], "seo": {"title": alt["seo_title"], "description": alt["seo_meta"]}}})["collectionUpdate"]
            print(f"  {'⚠ ' + json.dumps(r['userErrors'])[:80] if r['userErrors'] else '✓ zurück'} {h}")
        return 0
    texte = [t for t in lade_texte() if t["handle"] in behandelt]
    bek = bekannte_kollektionen()
    print(f"START {dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%MZ}: {len(texte)} Texte (Gruppe behandelt) · {'SCHARF' if scharf else 'TROCKEN'}")
    for t in texte:
        h = t["handle"]
        bad = pruefe(t, lade_paket(h), bek)
        if bad:
            print(f"  ✗ {h}: Tor verletzt → übersprungen: {' | '.join(bad)[:200]}"); fehler += 1; continue
        d = gql(Q, {"h": h})["c"]
        if not d:
            print(f"  ✗ {h}: Kollektion fehlt"); fehler += 1; continue
        alt = d["descriptionHtml"] or ""
        try:
            neu = einsetzen(alt, t["abschnitt_html"].strip())
        except ValueError as e:
            print(f"  ✗ {h}: {e}"); fehler += 1; continue
        if neu == alt and (d["seo"] or {}).get("title") == t["seo_title"]:
            print(f"  = {h}: schon eingebaut"); continue
        if h not in ledger:
            ledger[h] = {"html": alt, "seo_title": (d["seo"] or {}).get("title"), "seo_meta": (d["seo"] or {}).get("description"), "zeit": f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%MZ}"}
        if not scharf:
            print(f"  (Trocken) {h}: {woerter(alt)} → {woerter(neu)} Wörter · SEO «{t['seo_title']}»"); continue
        os.makedirs(ORDNER, exist_ok=True)
        json.dump(ledger, open(LEDGER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        r = gql(M, {"i": {"id": d["id"], "descriptionHtml": neu, "seo": {"title": t["seo_title"], "description": t["seo_meta"]}}})["collectionUpdate"]
        if r["userErrors"]:
            print(f"  ✗ {h}: {json.dumps(r['userErrors'])[:120]}"); fehler += 1; continue
        zur = gql(Q, {"h": h})["c"]                                   # Rücklesen
        weg = schutz_verloren(alt, zur["descriptionHtml"])
        ok = norm(zur["descriptionHtml"]) == norm(neu) and (zur["seo"] or {}).get("title") == t["seo_title"] and (zur["seo"] or {}).get("description") == t["seo_meta"]
        if weg or not ok:
            print(f"  ✗ {h}: Rücklesen weicht ab (Schutz verloren: {weg}) → Altwert zurück")
            gql(M, {"i": {"id": d["id"], "descriptionHtml": alt, "seo": {"title": ledger[h]["seo_title"], "description": ledger[h]["seo_meta"]}}}); fehler += 1; continue
        geschrieben += 1; gemeldet.append(f"/collections/{h}")
        print(f"  ✓ {h}: {woerter(alt)} → {woerter(neu)} Wörter")
    if scharf:
        stand = {"zeit": f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%MZ}", "geschrieben": geschrieben, "fehler": fehler, "handles": sorted(ledger)}
        json.dump(stand, open(STAND, "w", encoding="utf-8"), ensure_ascii=False)
        if gemeldet:
            open(os.path.join(ORDNER, "indexnow_liste.txt"), "w").write("\n".join(gemeldet) + "\n")
    print(f"KOLL-TEXTE-1207: {geschrieben} geschrieben · {fehler} Fehler · {len(texte)} geprüft" + ("" if scharf else " (Trockenlauf)"))
    return 1 if fehler else 0


def cmd_wache():
    zut = json.load(open(ZUTEILUNG, encoding="utf-8"))
    ledger = json.load(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else {}
    if not ledger:
        print("KOLL-TEXTE-1207: noch nichts geschrieben"); return 0
    texte = {t["handle"]: t for t in lade_texte()}
    fehl, ok = [], 0
    for h in sorted(ledger):
        d = gql(Q, {"h": h})["c"]
        t = texte.get(h)
        if not d or not t:
            fehl.append(f"{h}: Kollektion/Text fehlt"); continue
        marke = re.match(r"<h2>.*?</h2>", t["abschnitt_html"]).group(0)
        n = (d["descriptionHtml"] or "").count(marke)
        weg = schutz_verloren(ledger[h]["html"], d["descriptionHtml"])
        if n != 1 or weg:
            fehl.append(f"{h}: Abschnitt {n}×" + (f", Schutz weg {weg}" if weg else ""))
        else:
            ok += 1
    kontrolle_beruehrt = [h for h in zut["kontrolle"] if h in ledger]
    if kontrolle_beruehrt:
        fehl.append(f"KONTROLLE verändert: {kontrolle_beruehrt[:5]}")
    print(f"KOLL-TEXTE-1207: {ok}/{len(ledger)} Abschnitte heil" + (" · ⚠️ " + "; ".join(fehl[:5]) if fehl else ""))
    return 1 if fehl else 0


def cmd_messen():
    zut = json.load(open(ZUTEILUNG, encoding="utf-8"))
    ledger = json.load(open(LEDGER, encoding="utf-8")) if os.path.exists(LEDGER) else {}
    if not ledger:
        print("noch nichts geschrieben"); return 0
    start = min(v["zeit"] for v in ledger.values())[:10]
    heute = dt.date.today()
    s0 = dt.date.fromisoformat(start)
    tage = (heute - s0).days
    if tage < 1:
        print("KOLL-TEXTE-1207 MESSEN: zu früh"); return 0
    def lese(bed, von, bis):
        q = (f"FROM sessions SHOW sessions, sessions_with_cart_additions GROUP BY landing_page_path WHERE human_or_bot_session = 'human' AND landing_page_type = 'Collection' {bed} "
             f"SINCE {von} UNTIL {bis} ORDER BY sessions DESC LIMIT 4000")
        d = gql('query($q:String!){shopifyqlQuery(query:$q){tableData{columns{name} rows} parseErrors}}', {"q": q})["shopifyqlQuery"]
        cols = [c["name"] for c in (d.get("tableData") or {}).get("columns") or []]
        out = {}
        for r in (d.get("tableData") or {}).get("rows") or []:
            x = dict(zip(cols, r)) if isinstance(r, list) else r
            m = re.match(r"^(?:/[a-z]{2})?/collections/([^/?]+)", x.get("landing_page_path") or "")
            if m:
                o = out.setdefault(m.group(1), [0, 0]); o[0] += int(float(x.get("sessions") or 0)); o[1] += int(float(x.get("sessions_with_cart_additions") or 0))
        return out
    fenster = min(tage, 21)
    vor_von, vor_bis = (s0 - dt.timedelta(days=fenster)).isoformat(), s0.isoformat()
    nach_von, nach_bis = s0.isoformat(), (s0 + dt.timedelta(days=fenster)).isoformat()
    print(f"Fenster: {fenster} Tage vor {start} gegen {fenster} Tage danach")
    for name, bed in (("alle Quellen", ""), ("ChatGPT", "AND utm_source = 'chatgpt.com'")):
        v, n = lese(bed, vor_von, vor_bis), lese(bed, nach_von, nach_bis)
        for gruppe in ("behandelt", "kontrolle"):
            hs = zut[gruppe]
            a = sum(v.get(h, [0, 0])[0] for h in hs); b = sum(n.get(h, [0, 0])[0] for h in hs)
            ca = sum(v.get(h, [0, 0])[1] for h in hs); cb = sum(n.get(h, [0, 0])[1] for h in hs)
            print(f"  {name:12s} {gruppe:10s} Sitzungen {a:4d} → {b:4d} · Warenkörbe {ca:3d} → {cb:3d}  ({len(hs)} Kollektionen)")
    return 0


# ───────────────────────────── Selbsttest ─────────────────────────────
GUT = {
    "handle": "testring", "seo_title": "Testringe kaufen: Edelstahl & Zirkonia" + MARKE,
    "seo_meta": "Testringe aus Edelstahl, mit Zirkonia oder schlicht: Grösse, Material und Stil im Überblick für Damen und Herren. " + GRATIS,
    "abschnitt_html": ("<h2>Testringe kaufen: worauf es ankommt</h2><ul>"
                       "<li><strong>Material:</strong> Edelstahl ist robust und rostet nicht schnell; Ringe mit Zirkonia wirken funkelnder, die Steine sind aber kleiner und können bei Stössen abbrechen.</li>"
                       "<li><strong>Grösse:</strong> Miss den Fingerumfang am Abend, wenn die Finger etwas dicker sind, und vergleiche ihn mit der Grössentabelle beim Artikel.</li>"
                       "<li><strong>Breite:</strong> Schmale Ringe sehen filigran aus, breite Ringe wirken kräftiger und sitzen fester am Finger.</li>"
                       "<li><strong>Kombinieren:</strong> Mehrere schlichte Ringe lassen sich gut zusammen an einer Hand tragen, wenn sie in Farbe und Breite zueinander passen.</li>"
                       "<li><strong>Pflege:</strong> Wische den Schmuck nach dem Tragen kurz trocken und bewahre ihn getrennt auf, damit nichts verkratzt.</li></ul>"
                       "<h3>Wie finde ich die richtige Ringgrösse?</h3><p>Lege einen Papierstreifen um den Finger, markiere die Überlappung und miss die Länge in Millimetern. "
                       "Diesen Wert gleichst du mit der Tabelle beim Ring ab. Bei Werten zwischen zwei Grössen wählst du die grössere, wenn der Ring breit ist. "
                       "Weitere Ideen findest du bei den <a href=\"/collections/schmuck\">Schmuck-Kollektionen</a>.</p>"),
}
PAKET_GUT = {"mitglieder_titel": ["Edelstahl Ring schlicht", "Ring mit Zirkonia Edelstahl", "Breiter Ring Titan", "Ring Set Zirkonia"], "tags_haeufig": ["ring (4×)", "damen (3×)"]}


def selbsttest():
    bek = {"schmuck": 500, "testring": 40}
    fehler = []

    def erwarte_ok(name, t, paket=PAKET_GUT):
        r = pruefe(t, paket, bek)
        if r:
            fehler.append(f"Gutfall «{name}» fällt durch: {r}")

    def erwarte_fund(name, t, stichwort, paket=PAKET_GUT):
        r = pruefe(t, paket, bek)
        if not any(stichwort in x for x in r):
            fehler.append(f"Kanarienvogel «{name}» NICHT erkannt (Stichwort «{stichwort}», Funde {r})")

    erwarte_ok("gut", GUT)

    def variante(**kw):
        t = dict(GUT); t.update(kw); return t

    def ersetze(alt, neu):
        return variante(abschnitt_html=GUT["abschnitt_html"].replace(alt, neu, 1))

    erwarte_fund("Sie-Form", ersetze("Miss den Fingerumfang", "Messen Sie den Fingerumfang bei Ihnen"), "Sie-Form")
    erwarte_fund("ß", ersetze("Edelstahl ist robust", "Edelstahl ist stark und groß"), "ß")
    erwarte_fund("Ausrufezeichen", ersetze("kurz trocken", "kurz trocken!"), "«!»")
    erwarte_fund("Emoji", ersetze("Pflege:", "Pflege 💎:"), "Emoji")
    erwarte_fund("Hype", ersetze("robust", "perfekt robust"), "Hype-Wort")
    erwarte_fund("Zusage Preis", ersetze("Pflege:", "Preis ab CHF 20:"), "Zusage")
    erwarte_fund("Zusage Land", ersetze("Pflege:", "Schweizer Pflege:"), "Zusage")
    erwarte_fund("Gesundheit", ersetze("Pflege:", "Hautverträglich und gesund:"), "Gesundheit")
    erwarte_fund("Prüfzeichen", ersetze("Pflege:", "Geprüft nach DIN:"), "Gesundheit")
    erwarte_fund("Marke", ersetze("Pflege:", "Wie bei Pandora:"), "Marke")
    erwarte_fund("Risikowort", ersetze("Pflege:", "Mit scharfer Klinge:"), "Risikowort")
    erwarte_fund("Beleg Leder", ersetze("Pflege:", "Leder-Armband dazu:"), "Beleg")
    erwarte_fund("Beleg wasserdicht", ersetze("Pflege:", "Wasserdicht:"), "Beleg")
    erwarte_fund("Tag", ersetze("<strong>Pflege:</strong>", "<span>Pflege:</span>"), "nicht erlaubt")
    erwarte_fund("Attribut", ersetze("<li><strong>Breite:", "<li class=\"x\"><strong>Breite:"), "Attribut")
    erwarte_fund("zwei H2", variante(abschnitt_html=GUT["abschnitt_html"] + "<h2>Noch ein H2</h2>"), "H2")
    erwarte_fund("kein h2 am Anfang", variante(abschnitt_html="<p>Einleitung.</p>" + GUT["abschnitt_html"]), "beginnt")
    erwarte_fund("zu kurz", variante(abschnitt_html="<h2>Kurz</h2><h3>F?</h3><p>Antwort.</p>"), "Wörter")
    erwarte_fund("Link eigene", ersetze("/collections/schmuck", "/collections/testring"), "eigene")
    erwarte_fund("Link unbekannt", ersetze("/collections/schmuck", "/collections/gibtsnicht"), "unbekannt")
    erwarte_fund("Link extern", ersetze("/collections/schmuck", "https://example.com"), "nicht /collections")
    erwarte_fund("SEO-Titel zu lang", variante(seo_title="T" * 70 + MARKE), "SEO-Titel")
    erwarte_fund("SEO-Titel ohne Marke", variante(seo_title="Testringe kaufen"), "SEO-Titel")
    erwarte_fund("SEO-Meta ohne Satz", variante(seo_meta="Testringe aus Edelstahl, mit Zirkonia oder schlicht: Grösse, Material und Stil im Überblick, für Damen und Herren zum Aussuchen."), "SEO-Meta")
    erwarte_fund("offenes Tag", variante(abschnitt_html=GUT["abschnitt_html"].replace("</ul>", "", 1)), "offene Tags")
    # Einsetzen: Schutzblöcke bleiben byte-gleich
    alt = "<p>Kopf.</p>\n<p>🚚 Lieferzeit auf jeder Produktseite · …</p><!--gd2-->\n<h2>Häufige Fragen</h2><p>x</p><!-- ls-verwandt --><p>l</p><!-- /ls-verwandt -->"
    neu = einsetzen(alt, GUT["abschnitt_html"])
    _, schwanz_alt = teile(alt)
    if not neu.endswith(schwanz_alt) or not neu.startswith("<p>Kopf.</p>") or schutz_verloren(alt, neu):
        fehler.append("einsetzen: Schutzblöcke nicht byte-gleich")
    if einsetzen(neu, GUT["abschnitt_html"]) != neu:
        fehler.append("einsetzen: zweiter Lauf nicht idempotent")
    ohne = einsetzen("<p>Nur Kopf.</p>", GUT["abschnitt_html"])
    if not ohne.startswith("<p>Nur Kopf.</p>") or GUT["abschnitt_html"] not in ohne:
        fehler.append("einsetzen: ohne Schutzblock")
    if not schutz_verloren(alt, alt.replace("<!--gd2-->", "")):
        fehler.append("schutz_verloren erkennt fehlendes gd2 nicht")
    if fehler:
        print("SELBSTTEST FEHLER:\n  " + "\n  ".join(fehler)); return 1
    print("SELBSTTEST OK (Gutfall + 26 Kanarienvögel + Einsetzen)")
    return 0


def main(argv):
    scharf = os.environ.get("SCHARF") == "1"
    a = argv[1:]
    if not a:
        return cmd_anwenden(scharf)
    if a[0] == "--selbsttest":
        return selbsttest()
    if a[0] == "--pruefen":
        return cmd_pruefen(a[1] if len(a) > 1 else None)
    if a[0] == "--duplikate":
        return cmd_duplikate(a[1] if len(a) > 1 else None)
    if a[0] == "--zurueck":
        return cmd_anwenden(scharf, zurueck=True)
    if a[0] == "--wache":
        return cmd_wache()
    if a[0] == "--messen":
        return cmd_messen()
    print(__doc__); return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
