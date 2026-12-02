#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""interne_links.py — interne Verlinkung der Seiten mit Suchvolumen messen, ergänzen, zurücknehmen, bewachen (05.10.2026).

ANLASS: Semrush `domain_rank` ch 05.10.: 559 Begriffe in den Top 100, geschätzter Verkehr 0 — fast alles steht auf
Platz 11–100. Betreiber: «das geht mehr verbesserung mit semrush». Google wertet Seiten höher, auf die von Menü,
Startseite und anderen Seiten mit passendem Ankertext verlinkt wird. Gemessen 05.10. (--messen): von den 40 Kollektionen
mit dem höchsten Schweizer Suchvolumen hatten 20 höchstens 2 eingehende Links (10 nur den Menü-Eintrag), Kollektionstexte
verlinkten einander NIE; von 20 kaufbaren Produktseiten auf Platz 16–30 hatten 19 null Links. Nach dem ersten --scharf:
149 Blöcke, 192 Links, alle 40 Kollektionen ≥ 3, offen 16 Produkte ohne genug thematische Kollektionen.

WAS ES TUT
  --messen    Tabelle: eingehende Links je Zielseite (Hauptmenü, Footer, Startseite, Kollektionstexte, Ratgeber, Seiten).
              Ziele = Top-40-Kollektionen nach Suchvolumen (suchvolumen.fuer_kollektion) + Top-38-Ranking-URLs
              (dropship/semrush/luxestyle_ch_top30_*.csv). Schreibt nichts.
  --trocken   Plan (Standard): welche QUELL-Kollektion bekommt welchen Block «Passend dazu: …» (2–4 Links, Ankertext =
              Suchbegriff), damit jedes Ziel ≥ ZIEL_LINKS (3) eingehende Links hat; dazu Punkt (3): Unterkollektionen im
              Hauptmenü ohne Link zur Oberkategorie bekommen ihn im selben Block.
  --scharf    schreibt die Blöcke (collectionUpdate descriptionHtml, Altwert ins Ledger), liest jede live zurück.
  --zurueck   Rückweg: liest jede Kollektion aus dem Ledger FRISCH und entfernt nur den ls-verwandt-Block (alles andere
              bleibt, auch spätere Korrekturen anderer Schreiber). Liest live zurück, schreibt den Live-Stand vorher ins Ledger.
  --zurueck-voll  NOTFALL (ZURUECK_VOLL=1): schreibt den kompletten Ledger-Altwert zurück; überspringt Kollektionen, die
              seit dem Schnappschuss verändert wurden (ERZWINGEN=1 hebt das auf). Prüferbefund 05.10.: der Altwert hätte in
              3 Baby-Kollektionen «Gratis Versand ab CHF 45» statt 50 zurückgebracht.
  --pruefen   Wächter: jeder Link in einem ls-verwandt-Block muss auf eine veröffentlichte, gefüllte Kollektion bzw. ein
              aktives Produkt zeigen; eine Zeile «INTERNE-LINKS: …», ⚠️ bei Befund. Nie «0 Befund» bei Lesefehler.

REGELN (Hausregeln 05.10.)
  • Block ist mit <!-- ls-verwandt --> … <!-- /ls-verwandt --> markiert → ersetzbar, nie doppelt.
  • Keine Links auf Entwürfe, leere oder unveröffentlichte Kollektionen (resourcePublications Onlineshop + productsCount);
    Produkte nur ACTIVE mit onlineStoreUrl.
  • Keine Quelle, kein Ziel aus Hausregel-Klassen (Kostüm/Fasnacht/Halloween/Erotik/Tabak/Klingen/Waffen) oder POD/Editor.
  • Quell-Kollektionen nur thematisch verwandt: Menü-Eltern, Menü-Geschwister, Kollektionen des Produkts, gleiche Welt.
  • Ledger dropship/semrush/_interne_links_<datum>.tsv mit Altwert (JSON) → --zurueck (Block raus) / --zurueck-voll (Altwert).
  • Vor jedem Schreiben wird die Kollektion frisch gelesen (ein paralleler Schreiber darf nichts verlieren).

  python3 automation/interne_links.py --messen
  python3 automation/interne_links.py                 (= --trocken)
  python3 automation/interne_links.py --scharf
  python3 automation/interne_links.py --zurueck [datei]
  ZURUECK_VOLL=1 python3 automation/interne_links.py --zurueck-voll [datei]
  python3 automation/interne_links.py --pruefen
  python3 automation/interne_links.py --kanarien   (Welt- und Anker-Kanarienvögel, 05.10.)
  python3 automation/interne_links.py --waisen     (Waisen-Kollektionen, 13.10. — siehe unten)

WAISEN-KOLLEKTIONEN (--waisen, 13.10.2026, SEO-Sofort ON-M5)
  ANLASS: neue Kollektionen mit gemessener Nachfrage hatten KEINEN internen Link — gps-tracker (29 Anfragen, 71 Impressionen
  auf Produkten), futterautomaten, trinkbrunnen-katzen (88 Impressionen); das Verzeichnis /pages/alle-kategorien stand seit
  dem 10.10. still, weil kein Runner kategorien_verzeichnis.py rief. Google findet eine Seite ohne eingehenden Link nur über
  die Sitemap — und wertet sie entsprechend.
  ZIELE: jede im Onlineshop veröffentlichte Kollektion mit ≥ 3 AKTIVEN Produkten (productsCount zählt Entwürfe mit → je
  Kollektion `collection_id:… AND status:active`), ohne die Kuratier-Hilfen und Doppelgänger, die das Verzeichnis bewusst
  auslässt (kategorien_verzeichnis.ist_intern/entdoppeln/eindeutig — EINE Regel für beide; 02.12.: ist_intern ersetzt RAUS/RAUS_MUSTER und
  kennt nun auch die Startseiten-Pools, Mengenrabatt-Auswahlen, «Home page» und 18+/Heilversprechen-Kollektionen, eindeutig() legt
  gleichnamige Kollektionen zusammen, die das Verzeichnis ebenfalls nicht doppelt verlinkt).
  QUELLEN wie --messen: Hauptmenü, Footer (die einzigen Menüs, die das Theme rendert — gemessen 13.10. header-group/
  footer-group), Startseite, Texte veröffentlichter Kollektionen, veröffentlichte Ratgeber und Seiten — also auch
  /pages/alle-kategorien. Waise = kein einziger eingehender Link.
  AUSGABE: eine Zeile «WAISEN-KOLLEKTIONEN: n (Handles)» (n > 0 → der Aufseher meldet sie mit ⚠️) bzw.
  «WAISEN-KOLLEKTIONEN: 0 · …»; Stand in dropship/_waisen_kollektionen.json (für die Betreiber-Ampel). Lesefehler oder nicht
  lesbare Startseite → «WAISEN-KOLLEKTIONEN: unklar (…)», nie 0. Schreibt NICHTS im Shop. Läuft täglich im Aufseher direkt
  NACH kategorien_verzeichnis.py — eine neue Kollektion steht damit am Folgetag im Verzeichnis oder in der Ampel.
"""
import csv, datetime as dt, glob, html, json, os, re, sys, time, unicodedata, urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
from kaufwille_zeile import gql                     # Shopify Admin GraphQL mit Eimer-Etikette + Drossel-Geduld
from shop_kanal import im_onlineshop_liste
import suchvolumen

ORDNER = os.path.join(REPO, "dropship", "semrush")
HEUTE = dt.date.today().isoformat()
LEDGER = os.path.join(ORDNER, f"_interne_links_{HEUTE}.tsv")
ZIEL_LINKS = int(os.environ.get("ZIEL_LINKS", "3"))
MAX_LINKS_JE_BLOCK = 4
TOP_KOLL = int(os.environ.get("TOP_KOLL", "40"))
CACHE = os.environ.get("CACHE")                     # Ordner mit collections.json/menus.json/articles.json/pages.json (nur Entwicklung)

ANFANG, ENDE = "<!-- ls-verwandt -->", "<!-- /ls-verwandt -->"
BLOCK_RE = re.compile(re.escape(ANFANG) + r".*?" + re.escape(ENDE), re.S)
LINK_RE = re.compile(r"/(collections|products)/([^\s\"'?#<>)]+)")

# Hausregel-Klassen: nie Quelle, nie Ziel (Handle + Titel, normalisiert)
HAUSREGEL_RE = re.compile(r"kostuem|kostum|fasnacht|halloween|erotik|sexy|dessous|tabak|raucher|shisha|vape|e-zigarette|"
                          r"messer|klinge|waffe|airsoft|softair|smoke|kiffer|rauch|18\+")
POD_RE = re.compile(r"selbst-gestalten|(^|-)pod(-|$)|printful|editor|personalisier")
# nicht-thematische Sammel-Kollektionen: keine «Passend dazu»-Quelle
KEINE_ELTERN = {"bestseller"}                       # «Highlights» ist keine Oberkategorie
SAMMEL_RE = re.compile(r"geschenk|unter-chf|franken|mitbringsel|(^|-)neu(-|$)|neuheit|viral|trend|premium|bestseller|blitz|lager|sale|sets-bundles|sommer-2026|herbst-favoriten")
KEINE_QUELLE = {"all", "frontpage", "neu", "neu-eingetroffen", "hype-jetzt", "bestseller", "blitzversand-schweiz",
                "eu-lager-schnell", "unter-chf-25", "viral-hits", "luxestyle-premium", "sale", "premium-geschenke"}

# Welten für «thematisch verwandt» (Handle + Titel normalisiert; eine Kollektion kann in mehreren Welten liegen).
# 05.10. Nacharbeit (Prüferbefund Runde 2): die Muster hatten KEINE Wortgrenzen — «automaTISCHer» → tisch → wohnen (Fehl-Link
# Kinderwagen-Ventilator in aufbewahrung-sub), «kLEINEr Luftbefeuchter» → leine → tier, «reflekTIERender» → tier,
# «schreiBHilfe» → bh → damen. Deutsche Komposita enden mit dem Grundwort (halsKETTE, stehLAMPE, damenSCHUHE), Stämme stehen
# am Wortanfang (WOHNzimmer, KINDerwagen). Regel darum: ein Merkmal zählt nur am WORTANFANG (Stamm) oder am WORTENDE mit
# Flexion (-e/-en/-er/-es/-n/-s) — nie mitten im Wort.
# Ausnahme «tisch»: Adjektive auf -tisch (automaTISCHer, prakTISCHe, romanTISCHe) tragen die Flexion am Wortende wie ein
# Grundwort → Lookbehind-Liste der Adjektivstämme. Kanarienvögel: python3 automation/interne_links.py --kanarien
WELTEN = {
    "damen": r"damen|frauen|bluse|kleid|rock|roecke|tunika|leggings|shapewear|bikini|bademode|bh",
    "herren": r"herren|maenner|fur-ihn|fuer-ihn|hemd|polo|krawatte",
    "schuhe": r"schuh|sneaker|boots|stiefel|ballerina|pumps|heels|sandale|slipper|pantoffel|loafer",
    "schmuck": r"schmuck|ring(?!-?licht| licht)|(?<!lichter)kette|armband|ohrring|anhaenger|perlen|uhr",   # Lichterkette ≠ Kette, Ringlicht ≠ Ring
    "taschen": r"tasche(?!nlamp)|rucks(?:a|ae)ck|backpack|portemonnaie|wallet|koffer|kleinleder",            # Taschenlampe ≠ Tasche
    "accessoires": r"accessoire|muetze|schal(?!l)|guertel|handschuh|sonnenbrille|hut|cap(?!ri)|socken",
    "wohnen": r"wohn|deko|kissen|decke|vorhang|teppich|bettwaesche|lampe|leucht|beleucht|kerze|spiegel|regal|moebel|(?<!automa)(?<!prak)(?<!roman)(?<!fantas)(?<!elas)(?<!hek)(?<!drama)(?<!magne)(?<!akus)(?<!op)(?<!kri)(?<!exo)(?<!poli)(?<!synthe)(?<!aesthe)(?<!authen)(?<!chao)(?<!realis)(?<!plas)tisch|"
              r"stuhl|aufbewahr|organizer|ordnung|bad(?!minton)|dusch|waesche|wecker|vase|wand(?!er)|textil|vorhaeng|haengematt|aroma|"
              r"diffus|licht|heizdeck|kuschel|luftbefeuchter|luftreiniger|klimager|raumklima|heizluefter",
    "kueche": r"kuech|koch|back(?!pack)|kaffee|tee(?!n)|flasche|(?<!hunde)geschirr(?!e)|besteck|barware|trinken|grill",  # Hundegeschirr ≠ Geschirr
    "garten": r"garten|outdoor|balkon|camping|grill|pflanz|pool",
    "elektronik": r"elektronik|technik|gadget|usb|ladege|kabel|kopfhoerer|lautsprecher|audio|beamer|heimkino|projektor|"
                  r"smart|kamera|foto|drohne|konsole|gaming|nintendo|pc-|tastatur|maus|taschenlampe|adapter|computer|"
                  r"handy|phone|tablet|3d-druck|haushaltsgeraet|ventilator|wearable|wecker",
    "beauty": r"beauty|kosmetik|pflege|massage|nagel|naegel|manikuere|wimpern|parfum|parfuem|rasier|make-up|haar|ringlicht",
    "sport": r"sport|fitness|training|yoga|pilates|fahrrad|velo|wander|ski|schwimm|trinkflasche|hydration|ballett|tanz|"
             r"badminton|tennis|fussball|basketball|golf|klettern|bandage|gelenkstuetz",
    "tier": r"tier|hund|katz|haustier|kratz|vogel|aquarium|leine(?!n)|napf",                               # Leinen (Stoff) ≠ Leine
    "kinder": r"kind|baby|spielzeug|spiel|puzzle|bauklotz|bausteine|schul(?!ter)|kids|lern",               # Schulter ≠ Schule
    "party": r"party|ballon|hochzeit|geburtstag",
    "geschenke": r"geschenk|fuer-sie|fuer-ihn|weihnacht|advent|valentin|muttertag|unter30|unter-chf",
    "saison": r"weihnacht|advent|herbst|winter|sommer|ostern|erste-august|jacke|mantel|maentel",
    "hobby": r"malen|diamond|bastel|handarbeit|strick(?!jacke|pullover|kleid|muetze)|naeh(?!e\b)|sticker|aufkleber",
    "gesundheit": r"gesund|orthop|stuetz|bandage|wellness|schlaf(?!zimmer)|luftbefeuchter",
    "werkzeug": r"werkzeug|(?<!kaffee)(?<!wasch)(?<!spuel)(?<!naeh)maschine|bohr|schraub|ersatzteil",
    "homewear": r"pyjama|nachtwaesche|schlafanzug|loungewear|homewear|bademantel|morgenmantel|hausanzug",
    "buero": r"buero|schreib|papeterie|notizbuch|schreibwaren",
}
FLEXION = r"(?:e|en|er|es|n|s)?"


def welt_re(muster):
    """Merkmal am Wortanfang (Stamm, z. B. WOHNzimmer) ODER am Wortende mit Flexion (Grundwort, z. B. halsKETTEn) —
    nie mitten im Wort (automaTISCHer, kLEINEr, reflekTIERender, schreiBHilfe)."""
    return re.compile(r"\b(?:" + muster + r")|(?:" + muster + r")" + FLEXION + r"\b")


WELTEN_RE = {k: welt_re(v) for k, v in WELTEN.items()}

# Kanarienvögel (Text, muss enthalten, darf nicht enthalten) — Fehlfunde vom 05.10. und deutsche Komposita
WELT_KANARIEN = [
    ("Automatischer Schwenkventilator für Kinderwagen", {"elektronik", "kinder"}, {"wohnen"}),
    ("Kleiner Luftbefeuchter für Zuhause und Büro", {"gesundheit", "wohnen", "buero"}, {"tier"}),
    ("Reflektierender Rucksack mit grossem Volumen", {"taschen"}, {"tier"}),
    ("Schreibhilfe für Kinder", {"kinder", "buero"}, {"damen"}),
    ("Rucksäcke", {"taschen"}, set()),
    ("Halskette mit Anhänger", {"schmuck"}, set()),
    ("Stehlampe & Nachttischlampe", {"wohnen"}, set()),
    ("Damenschuhe", {"schuhe", "damen"}, set()),
    ("Taschenlampen & Stirnlampen", {"elektronik"}, {"taschen"}),
    ("Sport- & Wanderrucksäcke", {"sport", "taschen"}, {"wohnen"}),
    ("Lichterketten", {"wohnen"}, {"schmuck"}),
    ("Leinen, Geschirre & Tierkleidung", {"tier"}, {"kueche"}),
    ("Schulterfreies Kleid", {"damen"}, {"kinder"}),
    ("Jumpsuit Leinen", set(), {"tier"}),
    ("Kaffeemaschine", {"kueche"}, {"werkzeug"}),
    ("Weihnachts Pyjama-Sets für die ganze Familie", {"homewear", "saison", "geschenke"}, set()),
    ("Ballettschuhe aus Leder", {"schuhe", "sport"}, set()),
    ("Intelligentes Wecker-Armband mit Vibrationsalarm", {"elektronik", "wohnen"}, set()),
    ("Schlafzimmer-Deko", {"wohnen"}, {"gesundheit"}),
    ("Geschenke für Teenager", {"geschenke"}, {"kueche"}),
    ("Backpack", {"taschen"}, {"kueche"}),
    ("Ringlicht mit Stativ", {"beauty"}, {"schmuck"}),
    ("Strickjacke Damen", {"damen", "saison"}, {"hobby"}),
    ("Capri-Hose", set(), {"accessoires"}),
    ("Esstische & Stühle", {"wohnen"}, set()),
    ("Praktische Küchenhelfer", {"kueche"}, {"wohnen"}),
    ("Romantische Geschenke", {"geschenke"}, {"wohnen"}),
    ("Nachttisch-Organizer", {"wohnen"}, set()),
    ("Automatische Seifenspender", set(), {"wohnen"}),
    ("Armbanduhren Herren", {"schmuck", "herren"}, set()),
    ("Fussgelenkstütze", {"gesundheit", "sport"}, {"wohnen"}),
    ("Nähmaschinen", {"hobby"}, {"werkzeug"}),
    ("Waschmaschinen-Zubehör", set(), {"werkzeug"}),
    ("Winterjacken & Daunenjacken", {"saison"}, set()),
]


def kanarien():
    f = 0
    for text, muss, nie in WELT_KANARIEN:
        w = welten("", text)
        if not muss <= w or (w & nie):
            print("FEHLER", text, "→", sorted(w), "| muss", sorted(muss), "| nie", sorted(nie)); f += 1
    for begriff, titel, handle, erwartet in ANKER_KANARIEN:
        a = anker_fuer(begriff, titel, handle, produkt=True)
        if a != erwartet:
            print("FEHLER Anker", begriff, "→", a, "| erwartet", erwartet); f += 1
    print(f"Kanarienvögel {len(WELT_KANARIEN) + len(ANKER_KANARIEN)}, Fehler {f}")
    return f


# Anker-Kanarienvögel (Begriff, Produkttitel, Handle, erwarteter Ankertext) — «Baustelle Kinder» auf ein Bausteine-Set (05.10.)
ANKER_KANARIEN = [
    ("baustelle kinder", "Bausteine-Set Baufahrzeuge für Kinder", "bausteine-set-baufahrzeuge-fur-kinder-877120", "Bausteine-Set Baufahrzeuge für Kinder"),
    ("ballettschuhe", "Ballettschuhe aus Leder", "ballettschuhe-aus-leder-622800", "Ballettschuhe"),
    ("kinderwagen ventilator", "Automatischer Schwenkventilator für Kinderwagen", "automatischer-schwenkventilator-fur-kinderwag", "Kinderwagen Ventilator"),
    ("leuchtschuhe kinder", "Kinder-Schuhe mit LED-Licht", "kinder-schuhe-mit-led-licht-609000", "Kinder-Schuhe mit LED-Licht"),
    ("glitzerrock", "Rock mit Pailletten rosa", "rock-mit-pailletten-rosa-fgssck4741", "Rock mit Pailletten rosa"),
    ("armband vibration wecker", "Intelligentes Wecker-Armband mit Vibrationsalarm", "intelligentes-wecker-armband-mit-vibrationsala-620000", "Armband Vibration Wecker"),
    ("familien pyjama weihnachten", "Weihnachts Pyjama-Sets für die ganze Familie", "weihnachts-pyjama-sets-fur-die-ganze-familie-613100", "Familien Pyjama Weihnachten"),
]
KLEIN = {"und", "mit", "für", "fuer", "von", "im", "in", "der", "die", "das", "aus", "zu", "ab", "bis", "auf"}


# ---------------------------------------------------------------- Hilfen
def norm(s):
    s = (s or "").lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9\- ]+", " ", s)


def titel_rein(t):
    """Emoji/Symbole aus einem Kollektionstitel, für Ankertexte ohne Suchbegriff."""
    t = re.sub(r"[^\w\s&:,.\-/()'’]+", " ", (t or "").replace("ß", "ss"), flags=re.U)
    return re.sub(r"\s+", " ", t).strip(" :-·")


KUERZEL = {"pc", "3d", "led", "usb", "tv", "rc", "vr", "ai", "ki", "bbq", "dvd", "hdmi"}


def anker_aus_begriff(b):
    """«pullover damen» → «Pullover Damen» (deutsche Substantive gross; Füllwörter klein; ß → ss; PC/LED gross)."""
    w = []
    for i, x in enumerate(b.replace("ß", "ss").split()):
        w.append(x.upper() if x in KUERZEL else x if (x in KLEIN and i > 0) else (x[:1].upper() + x[1:]))
    return " ".join(w)


def anker_tauglich(begriff, titel, handle, produkt=False):
    """Suchbegriff nur als Ankertext, wenn JEDES seiner Wörter (≥ 3 Zeichen, grob gestemmt) im Titel/Handle vorkommt —
    «staubsauger» für «Haushaltsgeräte» oder «regale» für «Aufbewahrung» wäre ein irreführender Anker (05.10.).
    Nacharbeit 05.10.: für Produkte genügte EIN Wort → «Baustelle Kinder» stand dreimal auf einem Bausteine-Set (nur «kinder»
    passte). Jetzt alle Wörter auch bei Produkten; nur die &-Regel (halber Anker bei «Schmuck & Uhren») gilt für Kollektionen."""
    ziel = norm(titel) + " " + norm(handle)
    woerter = [w for w in norm(begriff).split() if len(w) >= 3]
    if not woerter:
        return False
    st = [re.sub(r"(en|er|es|e|n|s)$", "", w) for w in woerter]
    if not all(x in ziel for x in st):
        return False
    if not produkt and "&" in (titel or ""):               # «Schmuck & Uhren»: «Uhren» allein wäre ein halber Anker
        return all(any(x in norm(teil) for x in st) for teil in titel.split("&"))
    return True


def anker_fuer(begriff, titel, handle, produkt=False):
    if begriff and anker_tauglich(begriff, titel, handle, produkt=produkt):
        return anker_aus_begriff(begriff)
    return titel_rein(titel)


def hausregel(handle, titel):
    return bool(HAUSREGEL_RE.search(norm(handle) + " " + norm(titel)))


def pod(handle, titel):
    return bool(POD_RE.search(norm(handle) + " " + norm(titel)))


def welten(handle, titel):
    s = norm(handle) + " " + norm(titel)
    return {k for k, r in WELTEN_RE.items() if r.search(s)}


def links_in(html_text):
    """Set der verlinkten (art, handle) in einem HTML-Text (Handle dekodiert, ohne Pfad-Rest)."""
    raus = set()
    for art, h in LINK_RE.findall(html_text or ""):
        h = urllib.parse.unquote(h).split("/")[0].strip()
        if h:
            raus.add((art, h))
    return raus


# ---------------------------------------------------------------- Laden
def lade_alles():
    """Kollektionen, Menüs, Artikel, Seiten, Startseite — live (oder CACHE-Ordner)."""
    if CACHE:
        c = json.load(open(f"{CACHE}/collections.json"))
        m = json.load(open(f"{CACHE}/menus.json"))
        a = json.load(open(f"{CACHE}/articles.json"))
        p = json.load(open(f"{CACHE}/pages.json"))
    else:
        c, cur = [], None
        while True:
            d = gql('''query($c:String){ collections(first:100, after:$c){ pageInfo{hasNextPage endCursor}
              nodes{ id handle title descriptionHtml productsCount{count} seo{ title description }
                     resourcePublications(first:10){ nodes{ isPublished publication{ id name } } } } } }''',
                    {"c": cur})["collections"]
            for n in d["nodes"]:
                n["online"] = im_onlineshop_liste(n["resourcePublications"]["nodes"])
                n["n"] = n["productsCount"]["count"]
                del n["resourcePublications"], n["productsCount"]
                c.append(n)
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
        m = gql('{ menus(first:20){ nodes{ id handle title items{ title url type items{ title url type items{ title url type } } } } } }')["menus"]["nodes"]
        a, cur = [], None
        while True:
            d = gql('''query($c:String){ articles(first:100, after:$c){ pageInfo{hasNextPage endCursor}
              nodes{ id handle title isPublished body } } }''', {"c": cur})["articles"]
            a += d["nodes"]
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
        p, cur = [], None
        while True:
            d = gql('''query($c:String){ pages(first:100, after:$c){ pageInfo{hasNextPage endCursor}
              nodes{ id handle title isPublished body } } }''', {"c": cur})["pages"]
            p += d["nodes"]
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
    start = startseite_links()
    return c, m, a, p, start


def startseite_links():
    """Kollektions-Handles, die die Startseite (templates/index.json des Live-Themes) zeigt. None = nicht lesbar."""
    try:
        d = gql('{ themes(first:1, roles:[MAIN]){ nodes{ files(filenames:["templates/index.json"]){ nodes{ body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } } }')
        body = d["themes"]["nodes"][0]["files"]["nodes"][0]["body"]["content"]
    except Exception:
        return None
    raus = set()
    for h in re.findall(r'"collection"\s*:\s*"([^"]+)"', body):
        raus.add(("collections", urllib.parse.unquote(h)))
    raus |= links_in(body)
    return raus


def menue_baum(menus):
    """{(art, handle): {'eltern': (art,handle)|None, 'ebene': n}} aus dem Hauptmenü + Liste aller Menü-Links je Menü."""
    baum, je_menue = {}, {}

    def ziel(url):
        m = LINK_RE.search(url or "")
        return (m.group(1), urllib.parse.unquote(m.group(2)).split("/")[0]) if m else None

    def geh(items, eltern, ebene, handle):
        for it in items:
            z = ziel(it.get("url"))
            if z:
                je_menue.setdefault(handle, set()).add(z)
                if handle == "main-menu" and z not in baum:
                    baum[z] = {"eltern": eltern if eltern != z else None, "ebene": ebene, "titel": it["title"]}
            geh(it.get("items") or [], z if z else eltern, ebene + 1, handle)

    for m in menus:
        geh(m["items"], None, 0, m["handle"])
    return baum, je_menue


# ---------------------------------------------------------------- Ziele
def top_kollektionen(colls):
    rows = []
    for c in colls:
        if not c["online"] or c["n"] == 0 or hausregel(c["handle"], c["title"]) or pod(c["handle"], c["title"]):
            continue
        v, begriff = suchbegriff_fuer(c)
        if v > 0:
            rows.append((v, begriff, c))
    rows.sort(key=lambda r: (-r[0], r[2]["handle"]))
    return rows[:TOP_KOLL]


def suchbegriff_fuer(c):
    """(Volumen, Suchbegriff) mit dem meisten Volumen für eine Kollektion — Semrush-Ernte + SEO-Kollektions-Ledger."""
    kand = suchvolumen.suchbegriffe(c["title"]) + suchvolumen.suchbegriffe("handle:" + c["handle"])
    for name in sorted(glob.glob(os.path.join(ORDNER, "_seo_kollektion_ledger*.tsv"))):
        for z in csv.reader(open(name, encoding="utf-8"), delimiter="\t"):
            if len(z) > 2 and z[1] == c["handle"]:
                kand.append(z[2])
    best = max([(suchvolumen.volumen(b), b) for b in kand] or [(0, "")])
    return best


def top_rankings():
    """Top-38-Ranking-URLs (Platz ≤ 30) aus der Semrush-Ernte → [(begriff, position, volumen, art, handle)]."""
    raus = []
    for name in sorted(glob.glob(os.path.join(ORDNER, "luxestyle_ch_top30_*.csv"))):
        for z in csv.DictReader(open(name, encoding="utf-8"), delimiter=";"):
            m = LINK_RE.search(z.get("Url") or "")
            if m:
                raus.append((z["Keyword"].strip().lower(), int(z["Position"]), int(z["Search Volume"]), m.group(1), urllib.parse.unquote(m.group(2))))
    return raus


def produkte_lesen(handles):
    """Status, Onlineshop-URL, Titel und Kollektionen je Produkt-Handle (lebend)."""
    raus = {}
    for h in handles:
        d = gql('query($h:String!){ productByHandle(handle:$h){ id title status onlineStoreUrl tags productType collections(first:100){ nodes{ handle } } } }', {"h": h})["productByHandle"]
        raus[h] = d
    return raus


# ---------------------------------------------------------------- Messen
def eingehende(ziel, colls, arts, pages, je_menue, start, quelle_ausser=None):
    """Zählt Quell-DOKUMENTE je Art, die auf ziel=(art,handle) verlinken. Kollektionstexte: andere Kollektionen."""
    z = {"menue": int(ziel in je_menue.get("main-menu", set())), "footer": int(ziel in je_menue.get("footer", set())),
         "start": ("?" if start is None else int(ziel in start))}
    z["koll"] = sum(1 for c in colls if c["online"] and c["handle"] != ziel[1] and ziel in links_in(c["descriptionHtml"]))
    z["blog"] = sum(1 for a in arts if a["isPublished"] and ziel in links_in(a["body"]))
    z["seiten"] = sum(1 for p in pages if p["isPublished"] and ziel in links_in(p["body"]))
    z["total"] = sum(v for k, v in z.items() if k != "start" and isinstance(v, int)) + (z["start"] if isinstance(z["start"], int) else 0)
    return z


def ziele_sammeln(colls, arts, pages, je_menue, start):
    """Alle Zielseiten mit Begriff, Volumen, Status und eingehenden Links."""
    by_handle = {c["handle"]: c for c in colls}
    ziele = []
    for v, begriff, c in top_kollektionen(colls):
        ziele.append({"art": "collections", "handle": c["handle"], "titel": c["title"], "begriff": begriff, "vol": v,
                      "pos": None, "ok": True, "grund": "", "links": eingehende(("collections", c["handle"]), colls, arts, pages, je_menue, start)})
    rank = top_rankings()
    prod = produkte_lesen(sorted({h for _, _, _, art, h in rank if art == "products"}))
    for begriff, pos, vol, art, h in rank:
        if art == "collections":
            c = by_handle.get(h)
            if c and not (c["online"] and c["n"] > 0):            # 301 folgen (beleuchtung-lampen → sub-beleuchtung, 05.10.)
                r = gql('query($q:String!){ urlRedirects(first:1, query:$q){ nodes{ target } } }', {"q": f"path:/collections/{h}"})["urlRedirects"]["nodes"]
                m = LINK_RE.search((r or [{}])[0].get("target") or "")
                if m and m.group(1) == "collections" and by_handle.get(m.group(2)):
                    h = m.group(2); c = by_handle[h]; begriff = begriff + " (301)"
            ok = bool(c and c["online"] and c["n"] > 0 and not hausregel(h, c["title"]))
            titel = c["title"] if c else "(fehlt)"
            grund = "" if ok else ("fehlt" if not c else "nicht kaufbar/online" if not (c["online"] and c["n"]) else "Hausregel")
            kolls = []
        else:
            p = prod.get(h)
            titel = (p or {}).get("title") or "(fehlt)"
            if not p:
                ok, grund = False, "Produkt fehlt"
            elif p["status"] != "ACTIVE" or not p["onlineStoreUrl"]:
                ok, grund = False, f"Produkt {p['status']} / nicht im Onlineshop"
            elif hausregel(h, p["title"] + " " + (p.get("productType") or "") + " " + " ".join(p["tags"])) or pod(h, p["title"]) \
                    or any(t.lower() in ("pod", "printful", "selbst-gestalten") for t in p["tags"]):
                ok, grund = False, "Hausregel-Klasse"
            else:
                ok, grund = True, ""
            kolls = [n["handle"] for n in (p or {}).get("collections", {}).get("nodes", [])]
        if any(zz["handle"] == h and zz["art"] == art for zz in ziele):      # Begriff zur schon vorhandenen Zielseite
            continue
        ziele.append({"art": art, "handle": h, "titel": titel, "begriff": begriff, "vol": vol, "pos": pos, "ok": ok, "grund": grund,
                      "kolls": kolls, "links": eingehende((art, h), colls, arts, pages, je_menue, start)})
    return ziele


def tabelle(ziele):
    k = "| # | Ziel | Suchbegriff | Vol./Mt | Pos. | Menü | Footer | Start | Koll. | Blog | Seiten | **Σ** | Status |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|\n"
    for i, z in enumerate(ziele, 1):
        l = z["links"]
        k += (f"| {i} | /{z['art']}/{z['handle'][:45]} | {z['begriff']} | {z['vol']} | {z['pos'] or ''} | {l['menue']} | {l['footer']} | {l['start']} | "
              f"{l['koll']} | {l['blog']} | {l['seiten']} | **{l['total']}** | {'ok' if z['ok'] else z['grund']} |\n")
    return k


# ---------------------------------------------------------------- Planen
def plan_bauen(ziele, colls, baum):
    """→ {quell_handle: {'links': [(href, anker, ziel_key)], 'eltern': (href, anker)|None}}, offen, eltern_fehlt

    Quellen für eine ZIEL-Kollektion, in dieser Reihenfolge: Menü-Eltern, Menü-Geschwister, eigene Menü-Kinder,
    Kollektionen mit gemeinsamem Wortstamm (Titel/Handle), dann Welt-Verwandte, deren Welten in den Welten des Ziels
    liegen (Küchenhelfer {kueche, elektronik} ist KEINE Quelle für PC-Komponenten {elektronik} — gemessen 05.10.).
    Quellen für ein ZIEL-Produkt: seine Kollektionen (ohne Sammel-/Preis-Kollektionen), nur wenn sie eine Welt mit dem
    Produkttitel teilen (Fussgelenkstütze stand unter «Aufbewahrung» → keine Quelle, sondern Befund), kleinste zuerst."""
    by_handle = {c["handle"]: c for c in colls}

    def quelle_ok(h):
        c = by_handle.get(h)
        return bool(c and c["online"] and c["n"] > 0 and h not in KEINE_QUELLE and not hausregel(h, c["title"]) and not pod(h, c["title"]))

    def kinder(eltern_key):
        return [k[1] for k, v in baum.items() if v["eltern"] == eltern_key and k[0] == "collections"]

    def staemme(c):
        return {re.sub(r"(en|er|es|e|n|s)$", "", w) for w in norm(c["title"] + " " + c["handle"].replace("-", " ")).split()
                if len(w) >= 5 and w not in ("alle", "sub", "damen", "herren", "kinder", "premium", "zubehoer", "accessoires")}

    plan, offen = {}, []
    # Bestehende Blöcke einlesen: der Block wird als Ganzes ersetzt, also müssen seine Links in den neuen Plan
    # (sonst würde der zweite Lauf die Links des ersten löschen — gemessen 05.10. im Trockenlauf nach dem Schreiben).
    A_RE = re.compile(r'<a href="([^"]+)">(.*?)</a>')
    for c in colls:
        m = BLOCK_RE.search(c["descriptionHtml"] or "")
        if not m:
            continue
        e = plan.setdefault(c["handle"], {"links": [], "eltern": None})
        teil_p = re.search(r'<p class="ls-verwandt">.*?</p>', m.group(0), re.S)
        teil_e = re.search(r'<p class="ls-verwandt-eltern">.*?</p>', m.group(0), re.S)
        for href, txt in A_RE.findall(teil_p.group(0) if teil_p else ""):
            mm = LINK_RE.search(href)
            if mm:
                e["links"].append((href, html.unescape(txt), (mm.group(1), urllib.parse.unquote(mm.group(2)))))
        for href, txt in A_RE.findall(teil_e.group(0) if teil_e else ""):
            e["eltern"] = (href, html.unescape(txt))

    def gib(quelle, href, anker, key):
        q = plan.setdefault(quelle, {"links": [], "eltern": None})
        if any(x[2] == key for x in q["links"]):
            return True
        if len(q["links"]) >= MAX_LINKS_JE_BLOCK:
            return False
        q["links"].append((href, anker, key))
        return True

    for z in sorted([z for z in ziele if z["ok"] and z["links"]["total"] < ZIEL_LINKS], key=lambda z: -z["vol"]):
        key = (z["art"], z["handle"])
        schon = {c["handle"] for c in colls if c["online"] and c["handle"] != z["handle"] and key in links_in(c["descriptionHtml"])}
        bedarf = ZIEL_LINKS - z["links"]["total"]
        anker = anker_fuer(z["begriff"], z["titel"], z["handle"], produkt=(z["art"] == "products"))
        href = f"/{z['art']}/{z['handle']}"
        kand = []
        if z["art"] == "collections":
            el = (baum.get(key) or {}).get("eltern")
            zc = by_handle[z["handle"]]
            st, w = staemme(zc), welten(z["handle"], z["titel"])

            def nah(h):          # Geschwister mit gemeinsamer Welt zuerst (Küche → Vorhänge war ein blosses Menü-Geschwister)
                c = by_handle.get(h, {})
                return (-len(w & welten(h, c.get("title", ""))), -c.get("n", 0))
            if el and el[0] == "collections":
                kand.append(el[1])
                kand += sorted(kinder(el), key=nah)
            kand += sorted(kinder(key), key=nah)
            # Wortstamm nur bei gemeinsamer Welt: «Geschirr» (Hunde) ≠ «Geschirr & Servieren» (Hausregel 16d, Komposita)
            wort = [c for c in colls if c["handle"] != z["handle"] and quelle_ok(c["handle"]) and (st & staemme(c))
                    and (w & welten(c["handle"], c["title"]))]
            kand += [c["handle"] for c in sorted(wort, key=lambda c: -c["n"])]
            welt = [c for c in colls if c["handle"] != z["handle"] and quelle_ok(c["handle"]) and w
                    and welten(c["handle"], c["title"]) and welten(c["handle"], c["title"]) <= w]
            kand += [c["handle"] for c in sorted(welt, key=lambda c: -c["n"])]
        else:
            wp = welten("", z["titel"])
            kand = sorted([h for h in z.get("kolls", []) if quelle_ok(h) and not SAMMEL_RE.search(h)
                           and (wp & welten(h, by_handle[h]["title"]))], key=lambda h: by_handle[h]["n"])
            bedarf = min(bedarf, 3)
        gefunden, gesehen = 0, set()
        for q in kand:
            if q in gesehen or q == z["handle"] or q in schon or not quelle_ok(q):
                continue
            gesehen.add(q)
            if (baum.get(("collections", q)) or {}).get("eltern") == key:
                continue                                     # Kind → Eltern deckt der Übersicht-Link (Punkt 3)
            if gib(q, href, anker, key):
                gefunden += 1
            if gefunden >= bedarf:
                break
        if gefunden < bedarf:
            offen.append((z["handle"], z["begriff"], bedarf - gefunden))

    # (3) Breadcrumb: Unterkollektion → Oberkategorie (Ankertext = Menü-Titel der Oberkategorie)
    eltern_fehlt = []
    for key, v in baum.items():
        el = v["eltern"]
        if key[0] != "collections" or not el or el[0] != "collections" or el[1] == key[1] or el[1] in KEINE_ELTERN:
            continue
        c, ec = by_handle.get(key[1]), by_handle.get(el[1])
        if not (c and ec and quelle_ok(key[1]) and ec["online"] and ec["n"] > 0 and not hausregel(el[1], ec["title"])):
            continue
        if el in links_in(BLOCK_RE.sub("", c["descriptionHtml"] or "")):
            continue
        q = plan.setdefault(key[1], {"links": [], "eltern": None})
        if q["eltern"] and LINK_RE.search(q["eltern"][0]) and urllib.parse.unquote(LINK_RE.search(q["eltern"][0]).group(2)) == el[1]:
            continue                                     # steht schon im Block
        eltern_fehlt.append((key[1], el[1]))
        q["eltern"] = (f"/collections/{el[1]}", titel_rein((baum.get(el) or {}).get("titel") or ec["title"]))
    # Nur Quellen behalten, deren Block sich ändern würde
    for h in list(plan):
        c = by_handle.get(h)
        if c and BLOCK_RE.search(c["descriptionHtml"] or "") and BLOCK_RE.search(c["descriptionHtml"]).group(0) == block_html(plan[h]):
            del plan[h]
    return plan, offen, eltern_fehlt



def block_html(eintrag):
    teile = []
    if eintrag["links"]:
        teile.append("<p class=\"ls-verwandt\"><strong>Passend dazu:</strong> " +
                     " · ".join(f"<a href=\"{html.escape(h)}\">{html.escape(a)}</a>" for h, a, _ in eintrag["links"]) + "</p>")
    if eintrag["eltern"]:
        h, a = eintrag["eltern"]
        teile.append(f"<p class=\"ls-verwandt-eltern\">Zur Übersicht: <a href=\"{html.escape(h)}\">{html.escape(a)}</a></p>")
    return ANFANG + "".join(teile) + ENDE


def einsetzen(alt, block):
    alt = alt or ""
    if BLOCK_RE.search(alt):
        return BLOCK_RE.sub(lambda _: block, alt, count=1)
    return (alt.rstrip() + "\n" + block) if alt.strip() else block


# ---------------------------------------------------------------- Schreiben
def ledger_schreiben(zeile):
    neu = not os.path.exists(LEDGER)
    with open(LEDGER, "a", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        if neu:
            w.writerow(["zeit", "handle", "id", "aktion", "alt_descriptionHtml_json", "neu_block_json", "links", "status"])
        w.writerow(zeile)


def schreiben(plan, colls):
    by_handle = {c["handle"]: c for c in colls}
    ok = fehler = 0
    for handle, e in sorted(plan.items()):
        if not e["links"] and not e["eltern"]:
            continue
        cid = by_handle[handle]["id"]
        frisch = gql('query($id:ID!){ collection(id:$id){ descriptionHtml } }', {"id": cid})["collection"]["descriptionHtml"] or ""
        block = block_html(e)
        neu = einsetzen(frisch, block)
        if neu == frisch:
            ledger_schreiben([dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), handle, cid, "block", json.dumps(frisch, ensure_ascii=False), json.dumps(block, ensure_ascii=False), len(e["links"]) + bool(e["eltern"]), "unverändert"])
            continue
        d = gql('mutation($in:CollectionInput!){ collectionUpdate(input:$in){ collection{ descriptionHtml } userErrors{ field message } } }',
                {"in": {"id": cid, "descriptionHtml": neu}})["collectionUpdate"]
        if d["userErrors"]:
            fehler += 1
            ledger_schreiben([dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), handle, cid, "block", json.dumps(frisch, ensure_ascii=False), json.dumps(block, ensure_ascii=False), len(e["links"]) + bool(e["eltern"]), "FEHLER " + str(d["userErrors"])[:150]])
            print("FEHLER", handle, d["userErrors"])
            continue
        zurueck = gql('query($id:ID!){ collection(id:$id){ descriptionHtml } }', {"id": cid})["collection"]["descriptionHtml"] or ""
        status = "ok" if ANFANG in zurueck and all(h in zurueck for h, _, _ in e["links"]) else "ZURUECKLESEN-ABWEICHUNG"
        ok += status == "ok"
        fehler += status != "ok"
        ledger_schreiben([dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), handle, cid, "block", json.dumps(frisch, ensure_ascii=False), json.dumps(block, ensure_ascii=False), len(e["links"]) + bool(e["eltern"]), status])
        print(f"{status:>4} {handle}: {len(e['links'])} Links" + (" + Eltern" if e["eltern"] else ""))
    print(f"geschrieben ok={ok} fehler={fehler} → {LEDGER}")


def block_entfernen(text):
    """Nimmt nur den ls-verwandt-Block aus dem Text; einsetzen() hängt ihn mit '\\n' an, der Rest bleibt wörtlich."""
    return BLOCK_RE.sub("", text or "").rstrip()


def _ledger_handles(datei):
    datei = datei or (sorted(glob.glob(os.path.join(ORDNER, "_interne_links_*.tsv"))) or [None])[-1]
    if not datei:
        print("kein Ledger"); return None, {}
    letzte = {}
    for z in csv.DictReader(open(datei, encoding="utf-8"), delimiter="\t"):
        if z["aktion"] == "block" and z["status"] == "ok":
            letzte[z["handle"]] = z
    return datei, letzte


def zurueck(datei=None):
    """Rückweg: liest jede Kollektion aus dem Ledger FRISCH und entfernt nur den Block <!-- ls-verwandt -->…<!-- /ls-verwandt -->.
    NICHT den Ledger-Altwert schreiben (Prüferbefund 05.10.): zwischen Schnappschuss und Rückweg hatte ein paralleler
    Schreiber in drei Kollektionen «Gratis Versand ab CHF 45» → «CHF 50» korrigiert — der Altwert hätte das falsche
    Versprechen zurückgebracht. Altwert nur im Notfall: --zurueck-voll."""
    datei, letzte = _ledger_handles(datei)
    if not letzte:
        return
    n = ohne = fehler = 0
    for handle, z in sorted(letzte.items()):
        cid = z["id"]
        live = gql('query($id:ID!){ collection(id:$id){ descriptionHtml } }', {"id": cid})["collection"]["descriptionHtml"] or ""
        if not BLOCK_RE.search(live):
            ohne += 1
            ledger_schreiben([dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), handle, cid, "zurueck", json.dumps(live, ensure_ascii=False), "", 0, "kein Block"])
            print("kein Block", handle)
            continue
        neu = block_entfernen(live)
        d = gql('mutation($in:CollectionInput!){ collectionUpdate(input:$in){ collection{ descriptionHtml } userErrors{ message } } }',
                {"in": {"id": cid, "descriptionHtml": neu}})["collectionUpdate"]
        if d["userErrors"]:
            st = "FEHLER " + str(d["userErrors"])[:100]
        else:
            rueck = gql('query($id:ID!){ collection(id:$id){ descriptionHtml } }', {"id": cid})["collection"]["descriptionHtml"] or ""
            st = "ok" if ANFANG not in rueck and rueck.rstrip() == neu else "ZURUECKLESEN-ABWEICHUNG"
        ledger_schreiben([dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), handle, cid, "zurueck", json.dumps(live, ensure_ascii=False), "", 0, st])
        n += st == "ok"
        fehler += st != "ok"
        print(st, handle)
    print(f"Block entfernt: {n}/{len(letzte)} · schon ohne Block {ohne} · Fehler {fehler} (Ledger {datei})")


def zurueck_voll(datei=None):
    """NOTFALL: schreibt den kompletten Ledger-Altwert zurück (überschreibt alles, was seit dem Schnappschuss geändert
    wurde). Nur mit ZURUECK_VOLL=1, und nur wenn der Live-Text ohne Block noch dem Altwert gleicht — sonst wird die
    Kollektion übersprungen und gemeldet (ERZWINGEN=1 überschreibt auch dann)."""
    if os.environ.get("ZURUECK_VOLL") != "1":
        print("--zurueck-voll schreibt den KOMPLETTEN Altwert zurück und überschreibt spätere Korrekturen (z. B. CHF 45 → 50)."
              " Normaler Rückweg ist --zurueck (entfernt nur den Block). Für den Notfall: ZURUECK_VOLL=1 setzen."); return
    datei, letzte = _ledger_handles(datei)
    if not letzte:
        return
    n = uebersprungen = 0
    for handle, z in sorted(letzte.items()):
        alt = json.loads(z["alt_descriptionHtml_json"])
        live = gql('query($id:ID!){ collection(id:$id){ descriptionHtml } }', {"id": z["id"]})["collection"]["descriptionHtml"] or ""
        if block_entfernen(live) != alt.rstrip() and os.environ.get("ERZWINGEN") != "1":
            uebersprungen += 1
            print("ÜBERSPRUNGEN (seit Schnappschuss verändert)", handle)
            ledger_schreiben([dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), handle, z["id"], "zurueck-voll", json.dumps(live, ensure_ascii=False), "", 0, "übersprungen: verändert"])
            continue
        d = gql('mutation($in:CollectionInput!){ collectionUpdate(input:$in){ collection{ descriptionHtml } userErrors{ message } } }',
                {"in": {"id": z["id"], "descriptionHtml": alt}})["collectionUpdate"]
        st = "ok" if not d["userErrors"] and (d["collection"]["descriptionHtml"] or "") == alt else "FEHLER " + str(d["userErrors"])[:100]
        ledger_schreiben([dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), handle, z["id"], "zurueck-voll", json.dumps(live, ensure_ascii=False), "", 0, st])
        n += st == "ok"
        print(st, handle)
    print(f"Altwert zurückgestellt: {n}/{len(letzte)} · übersprungen {uebersprungen}")


# ---------------------------------------------------------------- Wächter
def pruefen():
    try:
        colls, menus, arts, pages, start = lade_alles()
    except Exception as e:
        print(f"INTERNE-LINKS: unklar ({str(e)[:100]})"); return
    by_handle = {c["handle"]: c for c in colls}
    bloecke, befund, prod_handles = 0, [], set()
    for c in colls:
        m = BLOCK_RE.search(c["descriptionHtml"] or "")
        if not m:
            continue
        bloecke += 1
        for art, h in links_in(m.group(0)):
            if art == "collections":
                z = by_handle.get(h)
                if not z or not z["online"] or z["n"] == 0:
                    befund.append(f"{c['handle']} → /collections/{h} ({'fehlt' if not z else 'unveröffentlicht' if not z['online'] else 'leer'})")
            else:
                prod_handles.add((c["handle"], h))
    if prod_handles:
        prod = produkte_lesen(sorted({h for _, h in prod_handles}))
        for q, h in sorted(prod_handles):
            p = prod.get(h)
            if not p or p["status"] != "ACTIVE" or not p["onlineStoreUrl"]:
                befund.append(f"{q} → /products/{h} ({'fehlt' if not p else p['status']})")
    if befund:
        print(f"INTERNE-LINKS: ⚠️ {len(befund)} tote/leere Ziele in {bloecke} ls-verwandt-Blöcken · " + " · ".join(befund[:4]))
    else:
        print(f"INTERNE-LINKS: {bloecke} ls-verwandt-Blöcke, alle Ziele kaufbar")


# ---------------------------------------------------------------- Waisen (13.10.2026)
WAISEN_STAND = os.path.join(REPO, "dropship", "_waisen_kollektionen.json")
WAISEN_MIN_AKTIV = int(os.environ.get("WAISEN_MIN_AKTIV", "3"))
VERZEICHNIS = "alle-kategorien"


def aktive_je_kollektion(kolls):
    """{handle: aktive Produkte} — Aliase zu 20 je Anfrage (wie kategorien_verzeichnis.aktive_filtern)."""
    raus = {}
    for i in range(0, len(kolls), 20):
        teil = kolls[i:i + 20]
        felder = " ".join(f'a{j}: productsCount(query: "collection_id:{c["id"].split("/")[-1]} AND status:active"){{count}}'
                          for j, c in enumerate(teil))
        d = gql("query{" + felder + "}")
        for j, c in enumerate(teil):
            v = d.get(f"a{j}")
            if v is None:
                raise RuntimeError(f"productsCount fehlt für {c['handle']}")
            raus[c["handle"]] = v["count"]
    return raus


def eingangs_index(colls, arts, pages, je_menue, start):
    """{(art, handle): {Quelle, …}} — EIN Durchgang über alle Quell-Dokumente (statt je Ziel alle Texte zu lesen)."""
    ein = {}

    def dazu(ziel, quelle):
        ein.setdefault(ziel, set()).add(quelle)
    for m in ("main-menu", "footer"):
        for z in je_menue.get(m, set()):
            dazu(z, "menü:" + m)
    for z in start or set():
        dazu(z, "startseite")
    for c in colls:
        if c["online"]:
            for z in links_in(c["descriptionHtml"]):
                if z != ("collections", c["handle"]):
                    dazu(z, "koll:" + c["handle"])
    for a in arts:
        if a["isPublished"]:
            for z in links_in(a["body"]):
                dazu(z, "blog:" + a["handle"])
    for p in pages:
        if p["isPublished"]:
            for z in links_in(p["body"]):
                dazu(z, "seite:" + p["handle"])
    return ein


def waisen():
    """Waisen-Kollektionen messen (schreibt nur dropship/_waisen_kollektionen.json). Rückgabe 0 = gemessen, 2 = unklar."""
    try:
        import kategorien_verzeichnis as kv        # RAUS/RAUS_MUSTER/entdoppeln: dieselbe Auslassung wie das Verzeichnis
        colls, menus, arts, pages, start = lade_alles()
        if start is None:
            raise RuntimeError("Startseite nicht lesbar")
        baum, je_menue = menue_baum(menus)
        online = [c for c in colls if c["online"]]
        kand = [c for c in online if c["n"] >= WAISEN_MIN_AKTIV]
        aktiv = aktive_je_kollektion(kand)
    except Exception as e:
        print(f"WAISEN-KOLLEKTIONEN: unklar ({type(e).__name__}: {str(e)[:100]})")
        return 2
    intern = {c["handle"] for c in online if kv.ist_intern(c["handle"], c["title"])}      # EINE Regel mit dem Verzeichnis (02.12.)
    _, doppel = kv.entdoppeln([[c["handle"], c["title"], c["n"], c["id"].split("/")[-1]]
                               for c in online if c["handle"] not in intern])
    ziele = [c for c in kand if aktiv.get(c["handle"], 0) >= WAISEN_MIN_AKTIV and c["handle"] not in intern | doppel]
    # Gleichnamige (02.12.): das Verzeichnis legt sie zusammen («besteck» / «besteck-essstaebchen», beide «Besteck & Essstäbchen»);
    # wer dort nicht steht, darf hier nicht als «fehlender Link» zählen. Dieselbe Reihenfolge wie dort: erst aktive filtern, dann eindeutig().
    _, gleichnamig, _ = kv.eindeutig([[c["handle"], c["title"], c["n"], c["id"].split("/")[-1]] for c in ziele])
    ziele = [c for c in ziele if c["handle"] not in gleichnamig]
    ein = eingangs_index(colls, arts, pages, je_menue, start)
    verz = next((p for p in pages if p["handle"] == VERZEICHNIS), None)
    im_verz = {h for a, h in links_in((verz or {}).get("body"))} if verz and verz["isPublished"] else set()
    w = sorted(((c["handle"], c["title"], aktiv[c["handle"]]) for c in ziele if not ein.get(("collections", c["handle"]))),
               key=lambda x: -x[2])
    nicht_im_verz = sorted(c["handle"] for c in ziele if c["handle"] not in im_verz)
    stand = {"stand": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "ziele": len(ziele), "waisen": len(w),
             "liste": [{"handle": h, "titel": t, "aktiv": n} for h, t, n in w],
             "verzeichnis_veroeffentlicht": bool(verz and verz["isPublished"]), "nicht_im_verzeichnis": nicht_im_verz[:60],
             "ausgelassen_intern": sorted(intern), "ausgelassen_doppel": sorted(doppel),
             "ausgelassen_gleichnamig": sorted(gleichnamig)}
    try:
        with open(WAISEN_STAND, "w", encoding="utf-8") as f:
            json.dump(stand, f, ensure_ascii=False, indent=1)
    except OSError as e:
        print("  Stand nicht schreibbar:", e)
    zusatz = (f" · nicht im Verzeichnis {len(nicht_im_verz)}" if nicht_im_verz else "") + \
             ("" if verz and verz["isPublished"] else " · ⚠️ /pages/alle-kategorien fehlt/unveröffentlicht")
    if w:
        print(f"WAISEN-KOLLEKTIONEN: {len(w)} ({', '.join(h for h, _, _ in w[:12])}{' …' if len(w) > 12 else ''})"
              f" · von {len(ziele)} Kollektionen mit ≥ {WAISEN_MIN_AKTIV} aktiven{zusatz}")
    else:
        print(f"WAISEN-KOLLEKTIONEN: 0 · {len(ziele)} Kollektionen mit ≥ {WAISEN_MIN_AKTIV} aktiven, alle mit eingehendem Link{zusatz}")
    produktlinks_pruefen(colls)
    return 0


def produktlinks_pruefen(colls):
    """KOLLEKTIONSTEXT-PRODUKTLINKS (13.10.2026, K5): Produktlinks im GANZEN Text veröffentlichter Kollektionen (nicht nur im
    ls-verwandt-Block, den --pruefen wöchentlich liest). Anlass: weihnachten-2026 verlinkt seit 13.10. die Weihnachtskugeln
    direkt (Absatz «Christbaumschmuck»); tote_links.py liest nur Seiten/Ratgeber, kein Wächter las Kollektionstexte auf
    Produktlinks. Tot = fehlt, nicht ACTIVE oder nicht im Onlineshop. Meldet nur (Umbiegen ist eine Entscheidung)."""
    paare = sorted({(c["handle"], h) for c in colls if c["online"]
                    for art, h in links_in(c["descriptionHtml"]) if art == "products"})
    try:
        prod = produkte_lesen(sorted({h for _, h in paare}))
    except Exception as e:
        print(f"KOLLEKTIONSTEXT-PRODUKTLINKS: unklar ({type(e).__name__}: {str(e)[:80]})"); return
    tot = [(q, h, (prod.get(h) or {}).get("status") or "fehlt") for q, h in paare
           if not prod.get(h) or prod[h]["status"] != "ACTIVE" or not prod[h]["onlineStoreUrl"]]
    if tot:
        print(f"KOLLEKTIONSTEXT-PRODUKTLINKS: {len(tot)} tot von {len(paare)} · "
              + " · ".join(f"{q} → {h} ({st})" for q, h, st in tot[:5]))
    else:
        print(f"KOLLEKTIONSTEXT-PRODUKTLINKS: 0 tot · {len(paare)} Produktlinks in Kollektionstexten")


# ---------------------------------------------------------------- main
def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else "--trocken"
    if arg == "--zurueck":
        zurueck(sys.argv[2] if len(sys.argv) > 2 else None); return
    if arg == "--zurueck-voll":
        zurueck_voll(sys.argv[2] if len(sys.argv) > 2 else None); return
    if arg == "--pruefen":
        pruefen(); return
    if arg == "--kanarien":
        raise SystemExit(1 if kanarien() else 0)
    if arg == "--waisen":
        raise SystemExit(waisen())
    colls, menus, arts, pages, start = lade_alles()
    baum, je_menue = menue_baum(menus)
    ziele = ziele_sammeln(colls, arts, pages, je_menue, start)
    print(f"Kollektionen {len(colls)} (online+gefüllt {sum(1 for c in colls if c['online'] and c['n'])}) · Artikel {sum(a['isPublished'] for a in arts)} · "
          f"Seiten {sum(p['isPublished'] for p in pages)} · Startseite {'nicht lesbar' if start is None else str(len(start)) + ' Links'} · Ziele {len(ziele)}")
    if arg == "--messen":
        print(tabelle(ziele))
        json.dump(ziele, open(os.path.join(ORDNER, f"_interne_links_messung_{HEUTE}.json"), "w"), ensure_ascii=False, indent=0)
        unter = [z for z in ziele if z["ok"] and z["links"]["total"] < ZIEL_LINKS]
        print(f"Ziele mit < {ZIEL_LINKS} eingehenden Links: {len(unter)} von {sum(z['ok'] for z in ziele)} kaufbaren")
        return
    plan, offen, eltern_fehlt = plan_bauen(ziele, colls, baum)
    n_links = sum(len(e["links"]) for e in plan.values())
    print(f"Plan: {len(plan)} Quell-Kollektionen zu schreiben · {n_links} Links in ihren Blöcken · {sum(bool(e['eltern']) for e in plan.values())} Eltern-Links "
          f"(Unterkollektionen, denen der Übersicht-Link NEU fehlt: {len(eltern_fehlt)}) · offen {len(offen)}")
    for handle, e in sorted(plan.items()):
        print(f"  {handle}: " + " · ".join(f"[{a}]→{h}" for h, a, _ in e["links"]) + (f" · Übersicht→{e['eltern'][0]} [{e['eltern'][1]}]" if e["eltern"] else ""))
    for h, b, n in offen:
        print(f"  OFFEN {h} ({b}): {n} Quelle(n) fehlen")
    if arg == "--scharf":
        schreiben(plan, colls)
    else:
        print("(Trockenlauf — nichts geschrieben; --scharf schreibt)")


if __name__ == "__main__":
    main()
