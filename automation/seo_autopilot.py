#!/usr/bin/env python3
"""seo_autopilot.py — täglich EIN Ratgeber-Artikel aus echter Schweizer Suchnachfrage (02.10.2026).

ANLASS: Betreiber «mach besser als soro» (Soro = KI-SEO-Autopilot: Keywords → Artikel → On-Page-SEO → Links → Bild →
täglich veröffentlichen; trysoro.com, Shopify-App). GEMESSEN 02.10. (ShopifyQL 90 T, human): 331 Blog-Artikel bringen
~45 Sitzungen und 0 Warenkörbe — der letzte neue Ratgeber ist vom 25.09. «Mehr Text» allein bringt hier nichts.

Was dieser Autopilot BESSER macht als ein generischer Content-Roboter:
  1. NACHFRAGE STATT RATEN: Google-Autovervollständigung mit gl=ch/hl=de für jede Menü-Kollektion — echte Suchphrasen der
     Schweiz («hundebett waschbar», «… orthopädisch»). Konkurrenz-/Ladennamen (Landi, Qualipet, Galaxus …) fliegen raus.
  2. NUR THEMEN MIT WARE: die Kollektion braucht ≥ 6 aktive, kaufbare Produkte mit Bild; jeder Artikel verlinkt genau diese
     Produkte mit LIVE-Preis — kein Artikel, der auf leere Regale führt.
  3. KEINE KANNIBALISIERUNG: Wortvergleich gegen alle bestehenden Artikel (Titel + Handle); zu ähnlich → kein neuer Artikel.
  4. FAKTEN-TOR: Gemini schreibt NUR aus den mitgegebenen Produktdaten; danach prüft der Zweitprüfer (ChatGPT, bei leerem
     Guthaben Groq — zweitmodell.py) jede Aussage gegen die Fakten. Dazu harte Regeln: keine Heilversprechen
     (heilversprechen_wache.MUSTER), Du-Form (Sie-Erkennung), «ss» statt «ß», keine Konkurrenznamen, jeder Preis und jeder
     Produktlink muss aus der Faktenliste stammen. Durchgefallen → eine Überarbeitung, sonst wird NICHT veröffentlicht.
  5. ANTWORTMASCHINEN: Kernaussagen oben, FAQ-Block mit FAQPage-JSON-LD (ChatGPT/Google-Antworten), sauberer SEO-Titel/-Text.
  6. ERFOLG MESSEN: `--messen` schreibt Sitzungen/Warenkörbe je Autopilot-Artikel nach dropship/SEO-AUTOPILOT.md; was nach
     28 Tagen nichts bringt, wird als «überarbeiten» markiert (nicht gelöscht).
Ledger dropship/_seo_autopilot.tsv (Datum, Handle, Phrase, Kollektion, Produkte). Eimer-Etikette nach jeder Antwort.

  python3 automation/seo_autopilot.py                 # Trockenlauf: Thema + Artikel bauen und prüfen, NICHT veröffentlichen
  SCHARF=1 python3 automation/seo_autopilot.py        # veröffentlicht höchstens 1 Artikel (MAX=n für mehr)
  python3 automation/seo_autopilot.py --messen        # Wirkung messen
  N=10 [SCHARF=1] python3 automation/seo_autopilot.py --auffrischen   # bestehende Artikel: Produktblock + FAQ/JSON-LD
  python3 automation/seo_autopilot.py --kanarienvogel # Prüfregeln testen (ohne Netz), inkl. Tot-Kanarien (17.12.)
  NUR_ZAEHLEN=1 python3 automation/seo_autopilot.py --auffrischen   # nur messen: Blöcke mit totem/gesperrtem Produkt (sofort fällig)
  NUR=a,b OHNE_FAQ=1 [SCHARF=1] python3 automation/seo_autopilot.py --auffrischen   # gezielt nur Produktblöcke erneuern
"""
import hashlib
import html as H, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser
from eimer_etikette import nachlauf

SCHARF = os.environ.get("SCHARF") == "1"
MAX = int(os.environ.get("MAX", "1"))
LEDGER = os.path.join(REPO, "dropship", "_seo_autopilot.tsv")
BERICHT = os.path.join(REPO, "dropship", "SEO-AUTOPILOT.md")
URL = "https://au3j0y-hq.myshopify.com/admin/api/2026-01/graphql.json"
BLOG = "gid://shopify/Blog/119864721793"          # Ratgeber
MIN_WARE = 6
PAUSE_TAGE = 60                                     # dieselbe Kollektion frühestens wieder nach 60 Tagen
KONKURRENZ = re.compile(r"\b(landi|qualipet|fressnapf|ikea|galaxus|digitec|brack|aldi|lidl|coop|migros|manor|jumbo|"
                        r"zalando|amazon|temu|shein|decathlon|otto|interdiscount|media ?markt|ochsner|dosenbach|"
                        r"zooplus|kaufland|ricardo|tutti|aliexpress|wish|h&m|hm|zara|primark|tchibo|dm|müller|"
                        r"bauhaus|hornbach|obi|do it|hellweg|ebay|action|pepco|nanu|nana|jysk|xxxlutz|pfister|conforama)\b", re.I)
SIE_MITTE = re.compile(r"(?<![.!?:;] )(?<![.!?:;])\b(?:Sie|Ihnen|Ihr|Ihre|Ihrem|Ihren|Ihrer|Ihres)\b(?<!^Sie)")
ORT = re.compile(r"\b(bern|zürich|zuerich|basel|luzern|st\.? ?gallen|winterthur|lausanne|genf|lugano|biel|thun|aarau|zug|"
                 r"chur|schaffhausen|in der nähe|online|schweiz|ch|bestellen|outlet|second ?hand|gebraucht|occasion|"
                 r"wien|graz|linz|salzburg|innsbruck|berlin|hamburg|münchen|muenchen|köln|koeln|frankfurt|stuttgart|"
                 r"düsseldorf|dresden|leipzig|hannover|nürnberg|bremen|österreich|deutschland|mailand|paris|"
                 r"türkei|italien|spanien|polen|ungarn|tschechien|dubai|thailand|usa|amerika|china)\b", re.I)
INFO = re.compile(r"waschbar|orthopäd|test|vergleich|welche|wie |für |grösse|groesse|material|richtig|pflege|reinigen|"
                  r"tipps|ideen|unterschied|beste|outdoor|winter|herbst|weihnacht|klein|gross|xxl|damen|herren|kinder", re.I)
RATGEBER_STRENG = re.compile(r"\b(wie|was|welche[rsmn]?|worauf|warum|wann|wo)\b|ideen|tipps|test|vergleich|unterschied|pflege|"
                             r"waschen|reinigen|richtig|anleitung|für ", re.I)
GUT = re.compile(r"waschbar|orthopäd|test|vergleich|welche|wie|kaufen|für |grösse|groesse|material|richtig|pflege|"
                 r"reinigen|tipps|ideen|unterschied|beste|günstig|outdoor|winter|herbst|weihnacht|klein|gross|xxl", re.I)


# ---------------------------------------------------------------- Werkzeuge
DROSSEL_RUNDEN = 60


def _drossel_pause(j):
    """Sekunden bis wieder genug Punkte im Eimer sind (aus throttleStatus); ohne Angabe 12, nie mehr als 30."""
    k = (j.get("extensions") or {}).get("cost") or {}; s = k.get("throttleStatus") or {}
    try: fehlt, rate = max(float(k.get("requestedQueryCost") or 0), 600.0) - float(s.get("currentlyAvailable") or 0), float(s.get("restoreRate") or 0)
    except (TypeError, ValueError): return 12.0
    return min(30.0, fehlt / rate + 0.5) if fehlt > 0 and rate > 0 else 12.0


def gql(q, v=None, versuche=12):   # 01.12.2026: 8 → 12 (≈ 90 s → ≈ 210 s Geduld): Such-Boosts, Kategorien u. a. starben morgens (07–11 UTC) an «Throttled»,
    # weil Preislauf, Importer und Wächter den Eimer gemeinsam leeren; eine abgewiesene Anfrage kostet keine Punkte, Warten schadet also nichts.
    tok = (os.environ.get("SHOPIFY_ADMIN_TOKEN") or open("/tmp/cj_shop_token.txt").read()).strip()
    # 28.12.2026: Eine Drosselung ist kein Fehler. Sie zählt nicht als Versuch, sondern wartet, bis der gemeinsame Eimer wieder reicht (höchstens 60 Runden ≈ 15 Min.).
    # ANLASS: Nach dem Neustart 20:12 UTC starben Einzelentscheide nach 12 Versuchen an «Throttled», obwohl jede abgewiesene Anfrage gratis ist; 48 Skripte nutzen diesen Helfer.
    letzter, a, drossel = "", 0, 0
    while a < versuche:
        try:
            r = urllib.request.Request(URL, data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                       headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"})
            j = json.load(urllib.request.urlopen(r, timeout=60))
            nachlauf(j)
            if j.get("data") is not None and not j.get("errors"):
                return j["data"]
            letzter = json.dumps(j.get("errors"))[:200]
            if "THROTTLED" in letzter and drossel < DROSSEL_RUNDEN:
                drossel += 1; time.sleep(_drossel_pause(j)); continue
        except Exception as e:
            letzter = f"{type(e).__name__}: {str(e)[:150]}"
            if getattr(e, "code", 0) == 429 and drossel < DROSSEL_RUNDEN:
                drossel += 1; time.sleep(6); continue
        a += 1
        if a < versuche:
            time.sleep(1 + 3 * a)
    print("Shopify-Fehler: " + letzter, file=sys.stderr)
    raise RuntimeError(letzter)


def norm(t):
    t = unicodedata.normalize("NFD", (t or "").lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9 ]+", " ", t)


STOP = set("der die das und oder mit fur fuer ein eine einen im in am an auf zu von so wie was welche welcher richtig "
           "ratgeber tipps ideen guide kaufen worauf es ankommt 2026 schweiz ch den dem des ist sind dein deine".split())


def woerter(t):
    return {w for w in norm(t).split() if len(w) > 2 and w not in STOP}


def vorschlaege(begriff):
    url = ("https://suggestqueries.google.com/complete/search?client=firefox&hl=de&gl=ch&q="
           + urllib.parse.quote(begriff.strip() + " "))
    try:
        j = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))
        return [s for s in j[1] if isinstance(s, str)]
    except Exception as e:
        print(f"  Vorschläge für «{begriff}» nicht lesbar: {type(e).__name__}", file=sys.stderr)
        return []


# ---------------------------------------------------------------- 1) Themen aus Nachfrage
def menue_kollektionen():
    F = "title url"
    d = gql('{menus(first:10){nodes{handle items{%s items{%s items{%s}}}}}}' % (F, F, F))
    m = [x for x in d["menus"]["nodes"] if x["handle"] == "main-menu"][0]
    out = []
    def lauf(items):
        for it in items:
            u = (it.get("url") or "").split("?")[0]
            if "/collections/" in u:
                h = u.rsplit("/collections/", 1)[1].strip("/")
                titel = re.sub(r"[^\w\s&'-]", "", it["title"]).strip()
                if h and titel and not re.search(r"sale|neu|alle|highlights|geschenk|merkliste", h + titel, re.I):
                    out.append((h, titel))
            lauf(it.get("items") or [])
    lauf(m["items"])
    seen, uniq = set(), []
    for h, t in out:
        if h not in seen:
            seen.add(h); uniq.append((h, t))
    return uniq


CHF_BETRAG = re.compile(
    r"\bCHF\s*(\d+(?:[.,]\d{1,2})?)(?!\d)"
    r"(?:\s*(?:[–—-]|bis|à)\s*(?:CHF\s*)?(\d+(?:[.,]\d{1,2})?)(?!\d))?", re.I)


def hoechster_betrag(match):
    return max(Decimal(n.replace(",", ".")) for n in match.groups() if n is not None)


def unter_chf(titel, handle=""):
    """Bei einer ausdrücklich genannten Preisgrenze zählt der kleinere Wert aus Titel und Pfad."""
    suchtext = H.unescape(titel or "") + " " + handle.replace("-", " ")
    werte = re.findall(r'\b(?:unter|moins de)\s+(?:CHF\s*(\d+(?:[.,]\d{1,2})?)|(\d+(?:[.,]\d{1,2})?)\s*(?:CHF|Franken|francs))\b',
                       suchtext, re.I)
    return min((Decimal((x or y).replace(",", ".")) for x, y in werte), default=None)


def preis_passt(grenze, band):
    """Unbestimmte Links auf Produkte mit teureren Ausführungen nicht für Budgettipps verwenden."""
    if grenze is None:
        return True
    return (bool(chf_preisspanne(band)) and 0 < Decimal(band["minVariantPrice"]["amount"])
            and Decimal(band["maxVariantPrice"]["amount"]) < grenze)


def ware(handle, thema=""):
    grenze = unter_chf(thema)
    d = gql('query($h:String!){collectionByHandle(handle:$h){id title products(first:40,sortKey:BEST_SELLING){nodes{'
            'handle title status totalInventory tracksInventory featuredMedia{preview{image{url}}} '
            'priceRangeV2{minVariantPrice{amount currencyCode} maxVariantPrice{amount currencyCode}} description(truncateAt:400) productType '
            'variants(first:1){nodes{availableForSale}}}}}}', {"h": handle})["collectionByHandle"]
    if not d:
        return None, []
    gut = []
    for p in d["products"]["nodes"]:
        if p["status"] != "ACTIVE" or not ((p.get("featuredMedia") or {}).get("preview") or {}).get("image"):
            continue
        if not zielgruppe_passt(thema, p["title"], p["handle"]) or not preis_passt(grenze, p.get("priceRangeV2")):
            continue
        if not any(v["availableForSale"] for v in p["variants"]["nodes"]):
            continue
        gut.append({"handle": p["handle"], "titel": p["title"],
                    "preis": f"{float(p['priceRangeV2']['minVariantPrice']['amount']):.2f}",
                    "bild": p["featuredMedia"]["preview"]["image"]["url"], "preisband": p["priceRangeV2"],
                    "info": re.sub(r"\s+", " ", p.get("description") or "")[:300]})
        if len(gut) >= 8:
            break
    return d["title"], gut


def bestehende_artikel():
    out, c = [], None
    while True:
        d = gql('query($c:String){articles(first:250,after:$c){pageInfo{hasNextPage endCursor} nodes{title handle}}}', {"c": c})["articles"]
        out += [(a["title"], a["handle"]) for a in d["nodes"]]
        if not d["pageInfo"]["hasNextPage"]:
            return out
        c = d["pageInfo"]["endCursor"]


def zu_aehnlich(phrase, bestehend):
    w = woerter(phrase)
    if not w:
        return None
    for t, h in bestehend:
        b = woerter(t) | woerter(h.replace("-", " "))
        if w and len(w & b) / len(w) >= 0.75:
            return t
    return None


def ledger():
    if not os.path.exists(LEDGER):
        return []
    return [l.rstrip("\n").split("\t") for l in open(LEDGER, encoding="utf-8") if l.strip() and not l.startswith("#")]


def themen(bestehend):
    jetzt = time.time()
    def alter(z):
        return (jetzt - time.mktime(time.strptime(z[0][:10], "%Y-%m-%d"))) / 86400
    # veröffentlicht → 60 Tage Pause; abgelehnt («-») → 7 Tage, dann neuer Versuch mit anderer Phrase
    kuerzlich = {z[3] for z in ledger() if len(z) > 3 and alter(z) < (7 if z[1] == "-" else PAUSE_TAGE)}
    # 02.10.2026: Reihenfolge nach echtem Schweizer Suchvolumen (Semrush-Ernte, suchvolumen.py) — vorher Menü-Reihenfolge.
    # Kollektionen ohne Volumen-Daten kommen danach in Menü-Reihenfolge (sort ist stabil).
    import suchvolumen
    # 02.10.2026 (Semrush-Ernte 2): Ratgeber-Phrasen mit gemessenem Volumen je Kollektion (ratgeber_themen_*.tsv) kommen
    # VOR die Google-Vorschläge und zählen als Ratgeber-Absicht; Kollektionen mit solchen Phrasen rücken nach Volumen vor.
    # Nur echte Ratgeber-Phrasen (Frage/Anleitung): Kauf-Begriffe wie «high heels» oder «polo shirt» gehören auf die
    # Kollektionsseite (seo_kollektion_suchbegriff.py) — ein Blog-Artikel dazu würde ihr Konkurrenz machen.
    def sem(h):
        return [(p, v) for p, v in suchvolumen.ratgeber_phrasen(h) if RATGEBER_STRENG.search(p)]

    def rang(k):
        return -max([suchvolumen.fuer_kollektion(k[1], k[0])] + [v for _, v in sem(k[0])])
    for handle, titel in sorted(menue_kollektionen(), key=rang):
        if handle in kuerzlich:
            continue
        stamm = re.sub(r"\s*&.*$", "", titel).strip()
        semvol = dict(sem(handle))
        kandidaten = []
        for s in list(semvol) + vorschlaege(stamm) + vorschlaege(stamm + " kaufen"):
            if s in kandidaten or KONKURRENZ.search(s) or ORT.search(s) or len(s.split()) < 2:
                continue
            if s not in semvol and not GUT.search(s):
                continue
            if zu_aehnlich(s, bestehend):
                continue
            kandidaten.append(s)
        ratgeber = lambda x: bool(INFO.search(x)) or x in semvol
        kandidaten.sort(key=lambda x: (not ratgeber(x), -semvol.get(x, 0), len(x)))   # Ratgeber-Absicht, dann Volumen
        if kandidaten and ratgeber(kandidaten[0]):
            yield handle, titel, kandidaten[:5]


# ---------------------------------------------------------------- 2) Schreiben
PROMPT = """Du schreibst für den Schweizer Onlineshop LuxeStyle (luxestyle.ch) einen Ratgeber-Artikel.
Suchanfrage aus der Schweiz (echte Google-Vorschläge): {phrasen}
Hauptthema: «{haupt}». Passende Kollektion im Shop: «{koll}» → Link /collections/{khandle}

FAKTEN — nur diese Produkte, Preise und Eigenschaften darfst du nennen (nichts dazuerfinden):
{fakten}

REGELN (hart):
- Schweizer Hochdeutsch: immer «ss», nie «ß». Du-Form («du», «dein»), nie «Sie». Preise als «CHF 49.90».
- Hilfreicher Ratgeber zuerst, Verkauf danach: erkläre, worauf man bei {haupt} achtet (Grösse, Material, Pflege, Einsatz …),
  allgemein gültiges Wissen ohne erfundene Zahlen, Tests, Studien, Auszeichnungen oder Kundenmeinungen.
- Allgemeinwissen nur, wenn es sicher stimmt (Polyester ist NICHT atmungsaktiv; im Zweifel weglassen).
- Keine Heilversprechen, keine medizinischen Aussagen, keine Konkurrenz- oder Ladennamen, kein «wir haben getestet».
- Produkte NUR mit Links aus der Faktenliste: <a href="/products/HANDLE">Titel</a> (CHF Preis). 3–6 davon sinnvoll einbauen.
- Aufbau: Einleitung (2–3 Sätze, Link zur Kollektion) · <h2>Das Wichtigste in Kürze</h2> mit <ul> (4–5 Punkte) ·
  3–5 <h2>-Abschnitte · <h2>Unsere Auswahl</h2> mit den Produkten · am Ende KEIN FAQ im Text (kommt separat).
- 700–1100 Wörter, nur HTML mit <p>, <h2>, <h3>, <ul>, <li>, <strong>, <a>.

Antworte NUR als JSON:
{{"titel": "<max 70 Zeichen, enthält das Hauptthema>", "handle": "<url-slug, nur a-z 0-9 und -, ohne Umlaute>",
  "seo_titel": "<max 60 Zeichen>", "seo_text": "<120–155 Zeichen>", "zusammenfassung": "<1–2 Sätze>",
  "html": "<Artikel>", "faq": [{{"frage": "...", "antwort": "<2–3 Sätze>"}}, … 4 Stück], "tags": ["…", "…"]}}"""

PRUEF = """Du bist ein strenger Faktenprüfer. Unten stehen FAKTEN (Produktdaten eines Shops) und ein ARTIKEL.
Finde jede Aussage im Artikel, die etwas Konkretes über die genannten PRODUKTE behauptet, das NICHT aus den Fakten
hervorgeht (erfundene Masse, Materialien, Funktionen, Testergebnisse, Auszeichnungen, Kundenmeinungen, Lieferzeiten,
Garantien), sowie Heilversprechen. Allgemeines Ratgeber-Wissen ist erlaubt — melde es aber, wenn es SACHLICH FALSCH ist
(z. B. «Polyester ist atmungsaktiv», falsche Pflegehinweise, falsche Normen).
FAKTEN:
{fakten}
ARTIKEL:
{text}
Antworte NUR als JSON: {{"probleme": ["<Zitat aus dem Artikel> — <warum>", …]}} (leere Liste, wenn alles belegt ist)."""


def fakten_text(produkte):
    return "\n".join(f"- {p['titel']} · CHF {p['preis']} · /products/{p['handle']} · {p['info']}" for p in produkte)


def text_aus(html):
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", html or ""))).strip()


def regeln(art, produkte):
    """Harte Prüfungen ohne KI → Liste der Verstösse."""
    from heilversprechen_wache import MUSTER, FEHLALARM
    v = []
    for feld, maximum in (("seo_titel", 60), ("seo_text", 155)):
        if feld in art and (not isinstance(art[feld], str) or not art[feld].strip()
                            or len(art[feld].strip()) > maximum or art[feld].strip().endswith(("…", "..."))):
            v.append(f"{feld} vollständig und mit höchstens {maximum} Zeichen schreiben")
    alles = art.get("html", "") + " " + " ".join(f"{f.get('frage','')} {f.get('antwort','')}" for f in art.get("faq", []))
    t = text_aus(alles)
    if "ß" in alles:
        v.append("ß statt ss")
    m = MUSTER.search(t)
    if m and not FEHLALARM.search(t[max(0, m.start() - 80):m.end() + 80]):
        v.append(f"Heilversprechen: «{m.group(0)}»")
    # Höflichkeitsform nur MITTEN im Satz eindeutig («wählen Sie», «für Ihren Hund»); am Satzanfang ist «Sie ist …»
    # meist 3. Person (die Tasche) — 02.10. Trockenlauf: zweimal fälschlich abgelehnt.
    satz = text_aus(re.sub(r"</?(?:p|li|h2|h3|ul|ol|br)[^>]*>", " . ", alles))
    m = SIE_MITTE.search(satz)
    if m:
        v.append(f"Sie-Form: «…{satz[max(0, m.start() - 25):m.end() + 15]}…»")
    if len(re.findall(r"\b(?:du|dein\w*|dir|dich)\b", t, re.I)) < 3:
        v.append("keine Du-Form")
    k = KONKURRENZ.search(t)
    if k:
        v.append(f"Konkurrenzname: «{k.group(0)}»")
    erlaubt = {p["handle"] for p in produkte}
    grenze = unter_chf(art.get("titel"), art.get("handle") or "")
    for h in re.findall(r'href="/products/([^"?#]+)', alles):
        if h not in erlaubt:
            v.append(f"Produktlink nicht in den Fakten: {h}")
        elif grenze is not None or art.get("titel"):
            ziel = next(p for p in produkte if p["handle"] == h)
            if not zielgruppe_passt(art.get("titel"), ziel["titel"], h):
                v.append(f"Zielgruppe passt nicht zum Artikel: {h}")
            if not preis_passt(grenze, ziel.get("preisband")):
                v.append(f"Preisgrenze nicht belegt: {h}")
    preise = {p["preis"] for p in produkte}
    # Das vorgeschriebene Format der generierten Einzelpreise mit genau seinem Link vergleichen.
    fakten = {p["handle"]: p["preis"] for p in produkte}
    for link in re.finditer(r'<a\b[^>]*\shref="/products/([^"?#]+)"[^>]*>.*?</a>\s*\(\s*', alles, re.I | re.S):
        preis = CHF_BETRAG.match(alles, link.end())
        h = link[1]
        if preis and h in fakten and (preis[2] is not None or hoechster_betrag(preis) != Decimal(fakten[h])):
            v.append(f"Preis passt nicht zum Produktlink: {h}")
    for match in CHF_BETRAG.finditer(t):
        pr = format(hoechster_betrag(match), ".2f")
        davor = t[max(0, match.start() - 65):match.start()]
        if re.search(r"(?:gratis[\s-]*versand|kostenloser?\s+versand|versandkostenfrei|versand\s+gratis)\s+ab\s*$", davor, re.I):
            if pr != "50.00":
                v.append("Versandgrenze im öffentlichen Text muss CHF 50 sein")
            continue
        if grenze is not None and Decimal(pr) >= grenze:
            if not match[2] and Decimal(pr) == grenze and re.search(r"\b(?:unter|moins de)\s*$", davor, re.I):
                continue
            v.append(f"Preis muss unter CHF {grenze} liegen: CHF {pr}")
        elif pr not in preise:
            v.append(f"Preis nicht in den Fakten: CHF {pr}")
    links = len(set(re.findall(r'href="/products/([^"?#]+)', art.get("html", ""))))
    if links < 3:
        v.append(f"nur {links} Produktlinks (mind. 3)")
    worte = len(text_aus(art.get("html", "")).split())
    if worte < 550:
        v.append(f"zu kurz ({worte} Wörter)")
    if len(art.get("faq") or []) < 3:
        v.append("FAQ fehlt")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", art.get("handle", "")):
        v.append("Handle ungültig")
    return v


def schreiben(haupt, phrasen, koll, khandle, produkte, rueckmeldung=""):
    from titel_kauderwelsch_wache import gemini
    text = PROMPT.format(phrasen="; ".join(phrasen), haupt=haupt, koll=koll, khandle=khandle, fakten=fakten_text(produkte))
    if rueckmeldung:
        text += "\n\nÜBERARBEITE: Die vorige Fassung hatte diese Fehler — vermeide sie:\n" + rueckmeldung
    return gemini(text)


def faktenpruefung(art, produkte):
    import zweitmodell
    t = text_aus(art.get("html", "")) + " FAQ: " + " ".join(f"{f.get('frage','')} {f.get('antwort','')}" for f in art.get("faq", []))
    for a in range(5):   # Groq-Minutenkontingent teilt sich mit anderen Läufen → warten statt aufgeben
        try:
            r = zweitmodell.chat_json(PRUEF.format(fakten=fakten_text(produkte), text=t[:12000]))
            break
        except RuntimeError as e:
            if "429" not in str(e) or isinstance(e, zweitmodell.TagesKontingentLeer) or a == 4:   # 06.10.: Typ statt Wortlaut
                raise
            time.sleep(60 * (a + 1))
    return [str(x) for x in (r.get("probleme") or [])][:8], zweitmodell.LETZTES_MODELL


def body_bauen(art):
    return block_ersetzen(art["html"].strip(), MARKE_F, faq_html(art.get("faq") or []))


def titelbild(art, produkte):
    """Nur für neue Artikel mit Linkformat aus PROMPT. Keine Vermutung bei Variantenwahl."""
    thema = art.get("titel") or ""
    grenze = unter_chf(thema, art.get("handle") or "")
    kandidaten = {p["handle"]: p for p in produkte}
    for h in re.findall(r'<a\b[^>]*\shref="/products/([^"?#]+)"', art.get("html", ""), re.I):
        p = kandidaten.get(h)
        if (p and p.get("bild") and p.get("titel") and zielgruppe_passt(thema, p["titel"], h)
                and preis_passt(grenze, p.get("preisband"))):
            return {"url": p["bild"], "altText": p["titel"][:120]}
    raise RuntimeError("Kein passendes Titelbild aus den verlinkten Produkten")


def veroeffentlichen(art, produkte):
    handle = art["handle"][:80]
    d = gql('mutation($a:ArticleCreateInput!){articleCreate(article:$a){article{id handle} userErrors{field message}}}', {"a": {
        "blogId": BLOG, "title": art["titel"][:120], "handle": handle, "body": body_bauen(art),
        "summary": f"<p>{H.escape(art.get('zusammenfassung', ''))}</p>", "author": {"name": "LuxeStyle Redaktion"},
        "tags": list(dict.fromkeys(["ratgeber", "seo-autopilot"] + [t.lower() for t in art.get("tags", [])][:5])),
        "isPublished": True, "image": titelbild(art, produkte),
        "metafields": [{"namespace": "global", "key": "title_tag", "type": "single_line_text_field", "value": art["seo_titel"].strip()},
                       {"namespace": "global", "key": "description_tag", "type": "single_line_text_field", "value": art["seo_text"].strip()}]}}, versuche=1)
    r = d["articleCreate"]
    if r["userErrors"] or not r["article"]:
        raise RuntimeError(f"articleCreate: {r['userErrors']}")
    return r["article"]


# ---------------------------------------------------------------- 2b) Bestehende Artikel aufwerten (02.10.2026)
# GEMESSEN 02.10.: 320 veröffentlichte Artikel — 231 verlinken KEIN Produkt (nur eine Kollektion), nur 24 tragen FAQ-JSON-LD.
# Soro schreibt nur Neues; wer schon Seiten hat, gewinnt mehr, wenn jede bestehende Seite auf kaufbare Ware führt und
# Antwortmaschinen eine FAQ findet. Der Artikeltext selbst bleibt UNVERÄNDERT (bestehende Rankings nicht gefährden) —
# es kommen nur zwei markierte Blöcke dazu, die jeder Lauf ersetzt statt verdoppelt:
#   <!-- lx-produkte --> … <!-- /lx-produkte -->   3–4 kaufbare Produkte der verlinkten Kollektion, Live-Preis, alle 30 T neu
#   <!-- lx-faq --> … <!-- /lx-faq -->              FAQ + FAQPage-JSON-LD; Antworten NUR aus dem Artikeltext (Zweitprüfer prüft)
# Hat ein Artikel schon «Häufige Fragen» mit <h3>/<p>-Paaren, wird daraus nur das JSON-LD gebaut (kein neuer Text).
AUFFRISCH_LEDGER = os.path.join(REPO, "dropship", "_seo_auffrischen.tsv")
PRODUKT_TAGE = 30
TOT_SICHERUNG = os.path.join(REPO, "dropship", "seo-autopilot-tot", "vorher.jsonl")   # 17.12.: alter Body vor jeder Tot-Erneuerung
MARKE_P = ("<!-- lx-produkte -->", "<!-- /lx-produkte -->")
MARKE_F = ("<!-- lx-faq -->", "<!-- /lx-faq -->")

FAQ_PROMPT = """Erstelle zu diesem Ratgeber-Artikel eines Schweizer Onlineshops 4 häufige Fragen mit Antworten.
REGELN: Jede Antwort (2–3 Sätze) darf NUR enthalten, was im ARTIKEL steht — nichts dazuerfinden. Schweizer Hochdeutsch («ss»,
nie «ß»), Du-Form, keine Heilversprechen, keine Ladennamen, keine Preise. Fragen so, wie Menschen sie bei Google stellen.
ARTIKEL «{titel}»:
{text}
Antworte NUR als JSON: {{"faq": [{{"frage": "...", "antwort": "..."}}, …]}}"""

FAQ_PRUEF = """Prüfe, ob jede ANTWORT vollständig durch den ARTIKEL gedeckt ist. Melde jede Antwort, die etwas behauptet, das NICHT im
Artikel steht, oder die sachlich falsch ist.
ARTIKEL:
{text}
FAQ:
{faq}
Antworte NUR als JSON: {{"probleme": ["<Frage> — <warum>", …]}} (leere Liste, wenn alles gedeckt ist)."""


def block_ersetzen(body, marke, inhalt):
    a, z = marke
    body = re.sub(re.escape(a) + r".*?" + re.escape(z), "", body, flags=re.S).rstrip()
    return body + ("\n" + a + "\n" + inhalt + "\n" + z if inhalt else "")


ALLGEMEIN = set("guide ratgeber tipps ideen anleitung uebungen wirkung mythen test vergleich kaufen richtig pflege reinigen "
                "trends basics welche worauf ankommt grosse kleine beste besten neue schweiz damen herren kinder frauen maenner "
                "geschenke geschenk ideen fuer was wie warum wann wirklich bringt sie bringen arten unterschied unterschiede "
                "praktisch modern stil stile jahr jahre 2025 2026 alltag reise uni haus zuhause winter sommer herbst "
                "schweizer swiss baumwolle leder holz seide edelstahl silber gold metall kunststoff ultimative".split())


SUCH_PROMPT = """Ein Ratgeber-Artikel eines Schweizer Onlineshops heisst: «{titel}».
Nenne 1–3 deutsche Suchwörter für die PRODUKTE, um die es im Artikel geht — so, wie sie in deutschen Produkttiteln stehen
(z. B. «Seidenkissenbezug», «Faszienrolle», «Diffuser»). Kein Material allein (Baumwolle, Leder), kein Land, kein Adjektiv.
Antworte NUR als JSON: {{"woerter": ["…"]}}"""


def _stämme(n):
    """Suchwort (norm, ohne Leerzeichen) → Grundformen: «kerzen» → {kerzen, kerze}; nie kürzer als 5 Zeichen."""
    st = {n}
    for suf in ("en", "n", "s", "e"):
        if n.endswith(suf) and len(n) - len(suf) >= 5:
            st.add(n[: -len(suf)])
    return st


def titel_traegt(wort, titel):
    """23.11.2026: Trägt der Produkttitel das Suchwort als KOPF eines Wortes? Deutsche Komposita tragen ihr Thema am ENDE
    («Rizinusöl-Wickel», «Bauchwickel» = Wickel), nicht am Anfang («Wickel-Rock», «Wickelkleid», «Wickelarmband» = Rock,
    Kleid, Armband). Der alte Teilwort-Test («wickel» steckt in «wickelrock») setzte am 23.11. vier Mode-Artikel unter den
    Rizinusöl-Ratgeber. Bindestriche gehören zum Wort, Endungen -e/-n/-en/-s/-er/-es/-ern sind erlaubt."""
    st = _stämme(norm(wort).replace(" ", ""))
    roh = unicodedata.normalize("NFD", (titel or "").lower()).encode("ascii", "ignore").decode()
    vorher = []                       # Wörter VOR dem Treffer: steht dort ein Zubehör-Kopf, ist das Produkt Zubehör
    for tok in roh.split():
        t = re.sub(r"[^a-z0-9]", "", tok)
        if tok.rstrip("»«,.;:)").endswith("-"):        # «Kerzen- & Seifenform» = abgeschnittenes Kompositum → Kopf folgt später
            vorher.append(t); continue
        if any(t.endswith(s + e) for s in st for e in ("", "e", "n", "en", "s", "es", "er", "ern")):
            if vorher and (vorher[-1] in PRAEP or (len(vorher) > 1 and vorher[-1] in ARTIKELW and vorher[-2] in PRAEP)):
                return False                           # «Reparatur-Set für Elektronik», «Pflaster für die Gesichtspflege»
            if len(vorher) > 1 and vorher[-2] in PRAEP and re.search(r"\d", vorher[-1]):
                return False                           # 17.12.: «Programmer für BGA315 Festplatten» = Zubehör für ein Modell
            if any(v.endswith(ZUBEHOER) for v in vorher):   # «Silikonform Muschel-Kerzen», «Schaumform … Kerzen»
                return False
            return True
        vorher.append(t)
    return False


PRAEP = {"fur", "fuer", "mit", "aus", "zum", "zur", "von", "und", "", "gegen", "ohne", "als", "oder"}
ARTIKELW = {"der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "deine", "dein", "ihre", "ihr"}
ZUBEHOER = ("form", "formen", "halter", "staender", "stander", "schablone", "zubehor", "zubehoer", "etui", "hulle", "huelle",
            "organizer", "deko")


def body_hash(body, *, shopify=False):
    # Shopify rückt Tags mit Zeilenumbrüchen ein. Wortabstände im Text bleiben für den Vergleich wesentlich.
    if shopify:
        body = re.sub(r">[ \t]*[\r\n]\s*(?=<)", ">", body.strip())
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def body_gleich(a, b):
    return isinstance(a, str) and isinstance(b, str) and body_hash(a, shopify=True) == body_hash(b, shopify=True)


ERWACHSENE = re.compile(r"\b(manner|maenner|mann|herren|frauen|frau|damen|sie|ihn|mama|papa|muttertag|vatertag)\b")
KIND = re.compile(r"\b(kind|kinder|baby|babys|kleinkind|madchen|maedchen|jungen|junge)\b")


def zielgruppe_passt(thema, titel, handle):
    """Eindeutige Widersprüche aus Titel und Produktpfad aussortieren. Neutrale Namen bleiben prüfbar."""
    frage = norm(thema)
    produkt = norm(f"{titel} {handle}")
    damen = bool(re.search(r"\b(?:damen\w*|frauen|frau|mama|muttertag)\b", frage))
    herren = bool(re.search(r"\b(?:herren\w*|manner|maenner|mann|papa|vatertag)\b", frage))
    # Bei der Suche nach Jeans als Hose reichen Material- oder Outfit-Bezüge nicht.
    if re.search(r"\b(?:damen|herren)?jeans(?:hose[n]?)?\b", frage) and (damen or herren):
        if (not re.search(r"\b\w*jeans(?:hose[n]?)?\b", norm(titel))
                or re.search(r"\b\w*(?:hemd|jacke|kleid|rock|bluse|weste|hemdbluse)(?:n|er)?\b", norm(titel))):
            return False
    erwachsen = damen or herren or ERWACHSENE.search(frage)
    if not erwachsen:
        return True
    if KIND.search(produkt) or re.search(r"\b(?:baby|kleinkind|kinder|maedchen|madchen)\w*\b", produkt):
        return False
    if re.search(r"\b(?:hund|hunde(?!rt)\w*|katze|katzen\w*|haustier\w*)\b", produkt):
        return False
    if damen == herren or re.search(r"\bunisex\b", produkt):
        return True
    fuer_sie = bool(re.search(r"\b(?:damen\w*|frauen|frau)\b", produkt))
    fuer_ihn = bool(re.search(r"\b(?:herren\w*|manner|maenner|mann)\b", produkt))
    return fuer_sie == fuer_ihn or damen == fuer_sie


def such_woerter_ki(titel):
    """17.12.2026 (Folgeaufgabe 39): Suchwörter über text_ki_ausweich — Gemini flash-lite GRATIS mit Tagesdeckel, kein Kimi (kein Guard
    = kostet nichts). Vorher titel_kauderwelsch_wache.gemini: gemini-2.5-flash ist für den Text-Schlüssel seit 16.12. gesperrt (HTTP 404)
    und fiel nur bei 402 auf das leere Groq-Kontingent. Deckel voll/Sperre → RuntimeError: der Aufrufer überspringt den Artikel
    (Block bleibt stehen), der nächste Lauf holt es nach."""
    import text_ki_ausweich as tka
    try:
        antwort = tka.nach_primaer(SUCH_PROMPT.format(titel=titel), None, wer="seo_autopilot", ohne_gemini=False, max_tokens=300)
    except tka.KiAussetzen as e:
        raise RuntimeError(f"Text-KI ausgesetzt ({str(e)[:90]})")
    woerter = antwort.get("woerter") if isinstance(antwort, dict) else None
    if not isinstance(woerter, list) or not any(isinstance(w, str) and w.strip() for w in woerter):
        raise RuntimeError("keine auswertbaren Suchwörter")
    return [w for w in woerter if isinstance(w, str) and w.strip()]


POWERBANK = re.compile(r"power ?bank|starthilfe|jump ?starter|powerstation|power station", re.I)
EROTIK_KOSTUEM = re.compile(r"erotik|dessous|reizw[äa]sche|vibrator|dildo|sexspielzeug|bdsm|fetisch|kost[üu]m(?!-?schmuck)|cosplay", re.I)   # Kostümschmuck = Modeschmuck


def sperrklasse(titel, tags=()):
    """Gehört ein Produkt zu einer Klasse, die nicht beworben/versandt wird? → Grund oder "".
    Nur vorhandene Regeln: google_sperrliste (Tags), klingenregel, gefahrgut_regel, akku_einzeln_wache; dazu Powerbank-/Erotik-/Kostüm-Titel."""
    import google_sperrliste, klingenregel, gefahrgut_regel, akku_einzeln_wache
    tags = [str(t) for t in (tags or [])]
    t = titel or ""
    grund = google_sperrliste.ausschluss_tag(tags)
    if grund:
        return "tag:" + grund
    if klingenregel.ist_klinge(t) or klingenregel.ist_handklinge(t):
        return "klinge"
    g = gefahrgut_regel.gefahrgut(t)
    if g.get("klasse"):
        return "gefahrgut:" + g["klasse"]
    if akku_einzeln_wache.SPERR_TAG in tags or akku_einzeln_wache.verdaechtig_de(t) \
            or akku_einzeln_wache.kategorie_akku({"title": t, "tags": tags}):
        return "akku"
    if POWERBANK.search(t):
        return "powerbank"
    if EROTIK_KOSTUEM.search(t):
        return "erotik/kostüm"
    return ""


def ware_zum_thema(titel, handle, wort_vorher=None, ohne=()):
    """Kaufbare Produkte zum Artikelthema, deren TITEL das Suchwort trägt — sonst [] (lieber kein Block als ein falscher).
    02.10.: erst «erste Kollektion» (Salzlampe → Quarzuhr), dann «längstes Titelwort» (Silk-Pillowcase → «Baumwolle»,
    Ätherische Öle → «Schweizer») — beides falsch. Jetzt nennt die Text-KI die Produkt-Suchwörter, der Titel-Test bleibt hart.
    17.12.2026: zuerst das Suchwort des letzten Auffrischens (Ledger «produkte:<wort>», kein KI-Aufruf), erst wenn es keine 3 Treffer
    mehr bringt die Text-KI (text_ki_ausweich, gratis). Ersatz nur ACTIVE + im Online Store + ohne Sperrklasse; `ohne` = tote Handles."""
    kandidaten = [wort_vorher] if wort_vorher else []
    ki_gefragt = False
    unpassend = False
    grenze = unter_chf(titel, handle)
    i = 0
    while True:
        if i >= len(kandidaten):
            if ki_gefragt:
                break
            ki_gefragt = True
            kandidaten += [w for w in such_woerter_ki(titel)[:3] if norm(w) not in {norm(k) for k in kandidaten}]
            if i >= len(kandidaten):
                break
        w = kandidaten[i]
        i += 1
        n = norm(w).replace(" ", "")
        if len(n) < 4 or n in ALLGEMEIN or KONKURRENZ.search(w):
            continue
        stamm = n[:-1] if n.endswith(("n", "s", "e")) and len(n) > 6 else n
        d = gql('query($q:String!){products(first:40,query:$q){nodes{handle title status onlineStoreUrl tags featuredMedia{preview{image{url}}} '
                'priceRangeV2{minVariantPrice{amount currencyCode} maxVariantPrice{amount currencyCode}} '
                'variants(first:1){nodes{availableForSale}}}}}',
                {"q": f"status:active AND title:{stamm}*"})["products"]["nodes"]
        gut = []
        for p in d:
            if not titel_traegt(w, p["title"]) or not (p.get("featuredMedia") or {}).get("preview"):
                continue
            if p.get("status") != "ACTIVE" or not p.get("onlineStoreUrl") or p["handle"] in ohne:
                continue
            if sperrklasse(p["title"], p.get("tags")):
                continue
            if not zielgruppe_passt(titel, p["title"], p["handle"]) or not preis_passt(grenze, p.get("priceRangeV2")):
                unpassend = True
                continue
            if not any(v["availableForSale"] for v in p["variants"]["nodes"]):
                continue
            gut.append({"handle": p["handle"], "titel": p["title"],
                        "preistext": chf_preisspanne(p.get("priceRangeV2"))})
        if len(gut) >= 3:
            return w, gut[:4]
    if unpassend:
        # Ein leeres Ergebnis würde vorhandene Karten aus dem Artikel entfernen.
        raise RuntimeError("zu wenig passende Produkte nach Zielgruppen- und Preisprüfung")
    return None, []

def chf_preisspanne(spannweite):
    """Ein fixer Preis setzt zwei übereinstimmende Grenzen in Shopwährung voraus."""
    try:
        mindest, hoechst = (spannweite[k] for k in ("minVariantPrice", "maxVariantPrice"))
        if mindest["currencyCode"] != "CHF" or hoechst["currencyCode"] != "CHF":
            return ""
        von, bis = Decimal(mindest["amount"]), Decimal(hoechst["amount"])
        if not (von.is_finite() and bis.is_finite() and 0 <= von <= bis):
            return ""
    except (TypeError, KeyError, InvalidOperation):
        return ""
    return f"CHF {von:.2f}" if von == bis else f"CHF {von:.2f}–{bis:.2f}"


class Variantenlinks(HTMLParser):
    """Manuell ausgewählte Produktvarianten, auch in absoluten oder übersetzten internen Links."""
    def __init__(self, html):
        super().__init__()
        self.handles = set()
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        try:
            url = urllib.parse.urlsplit(dict(attrs).get("href") or "")
        except ValueError:
            return
        if url.netloc and url.hostname not in ("luxestyle.ch", "www.luxestyle.ch"):
            return
        produkt = re.fullmatch(r"/(?:[a-z]{2}(?:-[a-z]{2})?/)?products/([^/]+)/?", url.path, re.I)
        varianten = urllib.parse.parse_qs(url.query).get("variant", [])
        if produkt and any(v.isascii() and v.isdecimal() for v in varianten):
            self.handles.add(urllib.parse.unquote(produkt[1]))


def produkt_block(produkte, khandle, ktitel):
    karten = []
    for p in produkte[:4]:
        preis = f" – {p['preistext']}" if p["preistext"] else ""
        karten.append(f'<li><a href="/products/{p["handle"]}">{H.escape(p["titel"])}</a>{preis}</li>')
    zeilen = "".join(karten)
    return (f"<h2>Passend dazu im Shop</h2><ul>{zeilen}</ul>"
            f'<p><a href="/collections/{khandle}">Mehr dazu im Shop ansehen</a></p>')


def faq_html(faq):
    teile = ["<h2>Häufige Fragen</h2>"] + [f"<h3>{H.escape(f['frage'])}</h3><p>{H.escape(f['antwort'])}</p>" for f in faq]
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": f["frage"], "acceptedAnswer": {"@type": "Answer", "text": f["antwort"]}} for f in faq]}
    return "".join(teile) + '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>"


def faq_vorhanden(body):
    """Bestehende «Häufige Fragen»-Sektion → [(frage, antwort)] aus <h3>/<p>-Paaren (oder [] )."""
    m = re.search(r"<h2[^>]*>\s*(?:Häufige Fragen|FAQ)[^<]*</h2>(.*?)(?=<h2|$)", body, re.S | re.I)
    if not m:
        return []
    paare = re.findall(r"<h3[^>]*>(.*?)</h3>\s*<p[^>]*>(.*?)</p>", m.group(1), re.S)
    return [{"frage": text_aus(q), "antwort": text_aus(a)} for q, a in paare if text_aus(q) and text_aus(a)]


def faq_regeln(faq):
    from heilversprechen_wache import MUSTER, FEHLALARM
    t = " ".join(f"{f['frage']} {f['antwort']}" for f in faq)
    v = []
    if "ß" in t:
        v.append("ß")
    m = MUSTER.search(t)
    if m and not FEHLALARM.search(t[max(0, m.start() - 80):m.end() + 80]):
        v.append(f"Heilversprechen «{m.group(0)}»")
    if SIE_MITTE.search(" . ".join(f"{f['frage']} . {f['antwort']}" for f in faq)):
        v.append("Sie-Form")
    if KONKURRENZ.search(t):
        v.append("Konkurrenzname")
    if len(faq) < 3:
        v.append("zu wenige Fragen")
    return v


def faq_erzeugen(titel, text):
    from titel_kauderwelsch_wache import gemini
    import zweitmodell
    faq = [f for f in (gemini(FAQ_PROMPT.format(titel=titel, text=text[:9000])).get("faq") or [])
           if isinstance(f, dict) and f.get("frage") and f.get("antwort")][:5]
    v = faq_regeln(faq)
    if v:
        return None, "Regeln: " + ", ".join(v)
    for a in range(5):
        try:
            r = zweitmodell.chat_json(FAQ_PRUEF.format(text=text[:9000], faq=json.dumps(faq, ensure_ascii=False)))
            break
        except RuntimeError as e:
            if "429" not in str(e) or isinstance(e, zweitmodell.TagesKontingentLeer) or a == 4:   # 06.10.: Typ statt Wortlaut
                raise
            time.sleep(60 * (a + 1))
    probleme = [str(x) for x in (r.get("probleme") or [])]
    if probleme:
        # nur die belegten Fragen behalten — reicht es noch für 3, ist die FAQ brauchbar
        schlecht = {f["frage"] for f in faq if any(f["frage"][:40] in p for p in probleme)}
        faq = [f for f in faq if f["frage"] not in schlecht]
        if len(faq) < 3 or len(schlecht) < len(probleme):
            return None, f"Zweitprüfer ({zweitmodell.LETZTES_MODELL}): " + " | ".join(probleme)[:200]
    return faq, f"ok ({zweitmodell.LETZTES_MODELL})"


def auffrisch_ledger():
    d = {}
    if os.path.exists(AUFFRISCH_LEDGER):
        with open(AUFFRISCH_LEDGER, encoding="utf-8") as quelle:
            for zeile in quelle:
                z = zeile.rstrip("\n").split("\t")
                if len(z) >= 3:
                    d[z[0]] = z   # letzter Eintrag gewinnt
    return d


def auffrisch_beleg(handle, status, aktionen, *werte):
    with open(AUFFRISCH_LEDGER, "a", encoding="utf-8") as f:
        f.write("\t".join((handle, time.strftime("%Y-%m-%d"), status, aktionen, *werte)) + "\n")
        f.flush()
        os.fsync(f.fileno())


def artikel_lesen(artikel_id):
    return gql('query($id:ID!){node(id:$id){... on Article {body isPublished}}}', {"id": artikel_id}).get("node")


def artikel_einmal_schreiben(a, body, aktionen):
    """Erst den alten und den erwarteten Body belegen. Nur den einen Schreibaufruf ohne Wiederholung senden."""
    auffrisch_beleg(a["handle"], "unklar", aktionen, a["id"], body_hash(a["body"]), body_hash(body, shopify=True))
    try:
        r = gql('mutation($id:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$id,article:$a){article{body} userErrors{message}}}',
                {"id": a["id"], "a": {"body": body}}, versuche=1).get("articleUpdate") or {}
        if r.get("userErrors"):
            print(f"    ✗ {r['userErrors']}", flush=True)
            return "fehler"
        if body_gleich((r.get("article") or {}).get("body"), body):
            return "ok"
    except RuntimeError as e:
        print(f"    Schreibantwort unklar ({str(e)[:100]}), prüfe gespeicherten Artikel", flush=True)
    try:
        gelesen = artikel_lesen(a["id"])
        if gelesen and gelesen.get("isPublished") and body_gleich(gelesen.get("body"), body):
            return "ok"
    except RuntimeError as e:
        print(f"    Rücklesen unklar ({str(e)[:100]})", flush=True)
    return "unklar"


def besuche_je_artikel():
    try:
        d = gql('{ shopifyqlQuery(query: "FROM sessions SHOW sessions GROUP BY landing_page_path WHERE human_or_bot_session = '
                "'human' AND landing_page_path CONTAINS '/blogs/' SINCE -90d LIMIT 1000\") { tableData { rows } } }")["shopifyqlQuery"]
    except RuntimeError:
        return {}
    z = {}
    for r in (d.get("tableData") or {}).get("rows") or []:
        h = r["landing_page_path"].rstrip("/").rsplit("/", 1)[-1]
        z[h] = z.get(h, 0) + int(r["sessions"])
    return z


def block_handles(body):
    """Produkt-Handles in den Autopilot-Blöcken <!-- lx-produkte --> … (dieselbe Lesart wie ratgeber_toter_eintrag_0812)."""
    out = []
    for blk in re.findall(re.escape(MARKE_P[0]) + r"(.*?)" + re.escape(MARKE_P[1]), body or "", re.S):
        out += re.findall(r'<a\s+href="/products/([a-z0-9-]+)"', blk)
    return out


def produkt_lage(handles):
    """Handles → {handle: Grund} für jedes Block-Produkt, das NICHT mehr zeigbar ist: fehlt, nicht ACTIVE, nicht im Online Store,
    oder Sperrklasse. Lebende Produkte fehlen im Ergebnis."""
    tot, hs = {}, sorted(set(handles))
    for i in range(0, len(hs), 40):
        teil = hs[i:i + 40]
        q = "{" + " ".join(f'p{k}: productByIdentifier(identifier:{{handle:{json.dumps(h)}}}){{status onlineStoreUrl title tags}}'
                           for k, h in enumerate(teil)) + "}"
        d = gql(q)
        for k, h in enumerate(teil):
            p = d.get(f"p{k}")
            if not p:
                tot[h] = "fehlt"
            elif p["status"] != "ACTIVE":
                tot[h] = p["status"].lower()
            elif not p["onlineStoreUrl"]:
                tot[h] = "nicht-publiziert"
            else:
                g = sperrklasse(p["title"], p.get("tags"))
                if g:
                    tot[h] = "sperrklasse-" + g
    return tot


def ledger_wort(z):
    """Suchwort des letzten Auffrischens aus dem Ledger («produkte:<wort>») oder None."""
    m = re.search(r"(?:^|,)produkte:([^,]+)", (z[3] if z and len(z) > 3 else "") or "")
    return m.group(1).strip() if m else None


def ist_faellig(z, jetzt, heute=None, tot=False):
    """Ist ein Artikel zum Auffrischen fällig? z = letzter Ledger-Eintrag des Artikels (oder None), jetzt = time.time().

    ⚠️ GEMESSEN 04.12.2026 (/tmp/seo_autopilot.log, 855 Läufe seit 23.11.): «teil» (Produktblock fertig, FAQ später) und «fehler» galten bei
    JEDEM Lauf als fällig. Weil der Aufseher den Block bei jedem Zyklus startete (344 Läufe am 03.12.) und die FAQ ohne Zweitprüfer nie fertig
    wurde, schrieb der Lauf immer wieder denselben, meistbesuchten Artikel neu (geschenke-fuer-kaffeeliebhaber 134×, ein zweiter 28× — 162 von
    188 Überschreibungen), mit wechselnder Produktauswahl. Jetzt: «teil»/«fehler» höchstens EINMAL PRO TAG erneut (das Ledger führt nur das Datum),
    alles andere erst nach PRODUKT_TAGE.
    17.12.2026 (Folgeaufgabe 39): tot=True (der Produktblock nennt ein Produkt, das fehlt, nicht ACTIVE, nicht im Online Store oder in einer
    Sperrklasse ist) → SOFORT fällig, nicht erst nach 30 Tagen — aber wie «teil»/«fehler» höchstens EINMAL PRO TAG (sonst Schleife wie am 03.12.,
    wenn sich kein Ersatz findet)."""
    if not z:
        return True
    heute = heute or time.strftime("%Y-%m-%d")
    if tot:
        return z[1][:10] < heute
    if z[2] in ("fehler", "teil"):
        return z[1][:10] < heute
    return (jetzt - time.mktime(time.strptime(z[1][:10], "%Y-%m-%d"))) / 86400 >= PRODUKT_TAGE


def auffrischen(n):
    led = auffrisch_ledger()
    besuche = besuche_je_artikel()
    arts, c = [], None
    while True:
        d = gql('query($c:String){articles(first:100,after:$c){pageInfo{hasNextPage endCursor} '
                'nodes{id handle title body isPublished}}}', {"c": c})["articles"]
        arts += [a for a in d["nodes"] if a["isPublished"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        c = d["pageInfo"]["endCursor"]
    jetzt = time.time()
    try:
        tote = produkt_lage([h for a in arts for h in block_handles(a["body"])])
    except RuntimeError as e:
        print(f"  Produktlage nicht lesbar ({str(e)[:100]}) — nur 30-Tage-Regel", flush=True)
        tote = {}
    tot_art = {a["handle"]: sorted({h for h in block_handles(a["body"]) if h in tote}) for a in arts}
    tot_art = {k: v for k, v in tot_art.items() if v}

    def faellig(a):
        return ist_faellig(led.get(a["handle"]), jetzt, tot=a["handle"] in tot_art)
    nur =[h for h in os.environ.get("NUR", "").split(",") if h]
    # Der Artikellauf hat die aktuellen Bodies soeben gelesen. Offene Writes vor der normalen Auswahl auflösen.
    offen = {z[4]: z for z in led.values() if len(z) == 7 and z[2] == "unklar"}
    vorhandene_ids = {a["id"] for a in arts}
    for artikel_id, z in offen.items():
        if artikel_id not in vorhandene_ids and (not nur or z[0] in nur):
            print(f"  {z[0]}: offen, kein veröffentlichter Artikel mit gespeicherter ID", flush=True)
    kand = []
    for a in arts:
        if nur and a["handle"] not in nur:
            continue
        z = offen.get(a["id"]) or led.get(a["handle"])
        if z and z[2] == "unklar":
            if (len(z) != 7 or z[4] != a["id"] or not isinstance(a.get("body"), str)
                    or not all(re.fullmatch(r"[0-9a-f]{64}", h) for h in z[5:7])):
                print(f"  {a['handle']}: offener Schreibbeleg unvollständig oder unpassend", flush=True)
                continue
            if body_hash(a["body"], shopify=True) == z[6]:
                if SCHARF:
                    auffrisch_beleg(z[0], "teil" if "faq-später" in z[3].split(",") else "ok", z[3])
                print(f"  {a['handle']}: früherer Schreibversuch bestätigt", flush=True)
                continue
            if body_hash(a["body"]) != z[5]:
                print(f"  {a['handle']}: abweichender Text nach offenem Schreibversuch, erhalten", flush=True)
                continue
            if a["handle"] != z[0]:
                print(f"  {a['handle']}: Handle seit offenem Schreibversuch geändert, erhalten", flush=True)
                continue
            # Exakt der alte Text: mit frisch ermittelter Ware und neuer Gegenprobe planen.
            kand.append(a)
        elif nur or (faellig(a) and ("/collections/" in (a["body"] or "") or a["handle"] in tot_art)):
            kand.append(a)
    # Tote Blöcke zuerst (Besucher landen sonst auf einem Entwurf/404), dann Besuchte
    kand.sort(key=lambda a: (a["handle"] not in tot_art, -besuche.get(a["handle"], 0), MARKE_P[0] in (a["body"] or "")))
    n_tot = sum(1 for a in kand if a["handle"] in tot_art)
    print(f"Auffrischen: {len(arts)} veröffentlichte, {len(tot_art)} Blöcke mit totem Produkt ({len(set(tote))} Produkte), "
          f"{len(kand)} fällig (davon {n_tot} sofort wegen totem Produkt), bearbeite bis {n}", flush=True)
    if os.environ.get("NUR_ZAEHLEN") == "1":
        for a in kand:
            if a["handle"] in tot_art:
                print(f"  TOT {a['handle']} [{besuche.get(a['handle'], 0)} Besuche]: "
                      + ", ".join(f"{h} ({tote[h]})" for h in tot_art[a["handle"]]), flush=True)
        print(f"SEO-AUFFRISCHEN-TOT: {len(tot_art)} Blöcke mit totem Produkt · {n_tot} sofort fällig · {len(kand)} fällig gesamt", flush=True)
        return 0
    ok = 0
    ohne_zweit = False
    for a in kand[:n]:
        body = a["body"] or ""
        roh = re.sub(re.escape(MARKE_P[0]) + r".*?" + re.escape(MARKE_P[1]), "", body, flags=re.S)
        roh = re.sub(re.escape(MARKE_F[0]) + r".*?" + re.escape(MARKE_F[1]), "", roh, flags=re.S)
        text = text_aus(roh)
        was = []
        # Produktkarten mit redaktioneller Variantenwahl bleiben im ursprünglichen Block.
        produktabschnitte = re.findall(re.escape(MARKE_P[0]) + r"(.*?)" + re.escape(MARKE_P[1]), body, re.S)
        if any(Variantenlinks(block).handles for block in produktabschnitte):
            was.append("Variantenlinks erhalten")
        else:
            tot_hier = tot_art.get(a["handle"], [])
            try:
                wort, produkte = ware_zum_thema(a["title"], a["handle"], wort_vorher=ledger_wort(led.get(a["handle"])),
                                                ohne=set(tote))
            except RuntimeError as e:
                print(f"  {a['handle']}: Produktauswahl unklar ({str(e)[:100]})", flush=True)
                continue
            kuratiert = Variantenlinks(roh).handles
            produkte = [p for p in produkte if p["handle"] not in kuratiert]
            if tot_hier:
                was.append("tot:" + "+".join(tot_hier))
            if not produkte and MARKE_P[0] in body and tot_hier:
                # Kein Ersatz: nur die toten Einträge streichen, lebende bleiben (wie ratgeber_toter_eintrag_0812)
                import ratgeber_toter_eintrag_0812 as rte
                neu, akt, hinweis = rte.plane(body, set(tot_hier))
                if hinweis or rte.beweis(body, neu, akt):
                    print(f"  {a['handle']}: tote Einträge nicht sicher streichbar ({hinweis or 'Beweis'})", flush=True)
                    continue
                body = neu
                was.append("tote-gestrichen")
            elif not produkte and MARKE_P[0] in body:
                body = block_ersetzen(body, MARKE_P, "")
                was.append("produkte-entfernt")
            if produkte:
                kh = next((k for k in re.findall(r'/collections/([a-z0-9-]+)', roh) if k not in ("all", "frontpage")), "all")
                block = produkt_block(produkte, kh, wort.capitalize())
                if kh == "all":
                    block = block.split('<p><a href="/collections/all')[0]
                body = block_ersetzen(body, MARKE_P, block)
                was.append(f"produkte:{wort}")
        # FAQ: vorhandene Sektion → nur JSON-LD; sonst neu aus dem Artikeltext (nicht doppelt, wenn Block schon steht)
        if os.environ.get("OHNE_FAQ") == "1":
            pass                                   # 17.12.: gezielte Block-Erneuerung, FAQ bleibt dem normalen Lauf
        elif "FAQPage" not in roh and MARKE_F[0] not in body:
            alt = faq_vorhanden(roh)
            if len(alt) >= 2:
                ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                    {"@type": "Question", "name": f["frage"], "acceptedAnswer": {"@type": "Answer", "text": f["antwort"]}} for f in alt]}
                body = block_ersetzen(body, MARKE_F, '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>")
                was.append(f"ld-aus-vorhandener-faq:{len(alt)}")
            elif len(text.split()) >= 250:
                if ohne_zweit:
                    faq, grund = None, "Zweitprüfer heute leer"
                    was.append("faq-später")
                else:
                    try:
                        faq, grund = faq_erzeugen(a["title"], text)
                    except RuntimeError as e:   # Tageskontingent leer → Produktblöcke weiter, FAQ beim nächsten Lauf
                        print(f"  ⏸ Zweitprüfer nicht verfügbar ({str(e)[:100]}) — ab hier nur Produktblöcke", flush=True)
                        ohne_zweit, faq, grund = True, None, "Zweitprüfer leer"
                        was.append("faq-später")
                if faq:
                    body = block_ersetzen(body, MARKE_F, faq_html(faq))
                    was.append(f"faq:{len(faq)}")
                elif "faq-später" not in was:
                    was.append("faq-abgelehnt")
                    print(f"    FAQ abgelehnt: {grund}", flush=True)
        if body == (a["body"] or ""):
            if SCHARF and ("Variantenlinks erhalten" in was or a["id"] in offen) and "faq-später" not in was:
                auffrisch_beleg(a["handle"], "ok", ",".join(was) or "Original geprüft, kein Änderungsbedarf")
            print(f"  · {a['handle']}: nichts zu tun ({', '.join(was) or 'keine Ware/FAQ'})", flush=True)
            continue
        print(f"  {'✓' if SCHARF else '(trocken)'} {a['handle']} [{besuche.get(a['handle'], 0)} Besuche]: {', '.join(was)}", flush=True)
        if not SCHARF:
            open(f"/tmp/seo_auffrischen_{a['handle'][:40]}.html", "w").write(body)
            continue
        aktuell = artikel_lesen(a["id"])
        if not aktuell or not aktuell.get("isPublished") or aktuell.get("body") != a["body"]:
            print(f"  {a['handle']}: Artikel seit der Auswahl geändert, Auffrischen verschoben", flush=True)
            continue
        aktionen = ",".join(was)
        if a["handle"] in tot_art:
            os.makedirs(os.path.dirname(TOT_SICHERUNG), exist_ok=True)
            with open(TOT_SICHERUNG, "a", encoding="utf-8") as f:
                f.write(json.dumps({"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "handle": a["handle"], "id": a["id"],
                                    "tot": tot_art[a["handle"]], "body": a["body"]}, ensure_ascii=False) + "\n")
        status = artikel_einmal_schreiben(a, body, aktionen)
        if status == "unklar":
            print(f"  {a['handle']}: Schreibstand offen, nächster Lauf vergleicht Original und Ziel", flush=True)
            continue
        if status == "ok" and "faq-später" in was:
            status = "teil"
        auffrisch_beleg(a["handle"], status, aktionen)
        ok += status in ("ok", "teil")
    print(f"FERTIG Auffrischen: {ok} aktualisiert", flush=True)
    return 0


# ---------------------------------------------------------------- 3) Messen
def messen():
    eintraege = [z for z in ledger() if len(z) > 2 and z[1] != "-"]
    if not eintraege:
        print("noch keine Autopilot-Artikel"); return 0
    d = gql('{ shopifyqlQuery(query: "FROM sessions SHOW sessions, sessions_with_cart_additions GROUP BY landing_page_path '
            "WHERE human_or_bot_session = 'human' AND landing_page_path CONTAINS '/blogs/ratgeber/' SINCE -90d LIMIT 1000\") "
            '{ parseErrors tableData { rows } } }')["shopifyqlQuery"]
    zahl = {}
    for r in (d.get("tableData") or {}).get("rows") or []:
        h = r["landing_page_path"].rstrip("/").rsplit("/", 1)[-1]
        s, w = zahl.get(h, (0, 0))
        zahl[h] = (s + int(r["sessions"]), w + int(r["sessions_with_cart_additions"]))
    zeilen = ["# SEO-Autopilot — Wirkung", "", f"Stand {time.strftime('%Y-%m-%d %H:%M')} UTC · Quelle ShopifyQL (human, 90 T)", "",
              "| Datum | Artikel | Phrase | Sitzungen | Warenkörbe | Urteil |", "|---|---|---|---|---|---|"]
    for z in eintraege:
        datum, handle, phrase = z[0], z[1], z[2]
        s, w = zahl.get(handle, (0, 0))
        alter = (time.time() - time.mktime(time.strptime(datum[:10], "%Y-%m-%d"))) / 86400
        urteil = "läuft" if s else ("überarbeiten" if alter >= 28 else f"zu jung ({alter:.0f} T)")
        zeilen.append(f"| {datum[:10]} | [{handle}](https://luxestyle.ch/blogs/ratgeber/{handle}) | {phrase} | {s} | {w} | {urteil} |")
    open(BERICHT, "w", encoding="utf-8").write("\n".join(zeilen) + "\n")
    print("\n".join(zeilen[-len(eintraege):]))
    return 0


# ---------------------------------------------------------------- Kanarienvögel (ohne Netz)
def kanarienvogel():
    p = [{"handle": "hundebett-a", "titel": "Hundebett A", "preis": "49.90", "bild": "", "info": ""},
         {"handle": "hundebett-b", "titel": "Hundebett B", "preis": "59.90", "bild": "", "info": ""},
         {"handle": "hundebett-c", "titel": "Hundebett C", "preis": "39.90", "bild": "", "info": ""}]
    lang = " ".join(["Ein waschbares Hundebett ist praktisch für dich und deinen Hund."] * 80)
    gut = {"handle": "hundebett-waschbar", "faq": [{"frage": "a", "antwort": "b"}] * 4,
           "html": f'<p>{lang}</p><p><a href="/products/hundebett-a">A</a> (CHF 49.90) <a href="/products/hundebett-b">B</a> '
                   f'(CHF 59.90) <a href="/products/hundebett-c">C</a> (CHF 39.90). Gratis Versand ab CHF 50.</p>'}
    faelle = [("sauber", gut, 0),
              ("ß", {**gut, "html": gut["html"] + "<p>Grösse und Maß</p>"}, 1),
              ("Heilversprechen", {**gut, "html": gut["html"] + "<p>Das Kissen lindert Rückenschmerzen sofort.</p>"}, 1),
              ("Sie-Form", {**gut, "html": gut["html"] + "<p>Wählen Sie die richtige Grösse.</p>"}, 1),
              ("fremder Link", {**gut, "html": gut["html"] + '<a href="/products/fremd">X</a>'}, 1),
              ("falscher Preis", {**gut, "html": gut["html"] + "<p>nur CHF 19.90</p>"}, 1),
              ("Konkurrenz", {**gut, "html": gut["html"] + "<p>günstiger als bei Qualipet</p>"}, 1)]
    ok = 0
    for name, art, soll in faelle:
        v = regeln(art, p)
        treffer = (len(v) > 0) == bool(soll)
        ok += treffer
        print(f"{'✓' if treffer else '✗'} {name}: {v}")
    vor = ["hundebett waschbar", "hundebett landi", "hundebett", "hundebett orthopädisch"]
    gefiltert = [s for s in vor if not KONKURRENZ.search(s) and GUT.search(s) and len(s.split()) >= 2]
    t = gefiltert == ["hundebett waschbar", "hundebett orthopädisch"]
    ok += t
    print(f"{'✓' if t else '✗'} Vorschlagsfilter: {gefiltert}")
    print(f"Kanarienvögel {ok}/{len(faelle) + 1}")
    t_ok, t_n = tot_kanarien()
    return 0 if ok == len(faelle) + 1 and t_ok == t_n else 1


def tot_kanarien():
    """17.12.2026 (Folgeaufgabe 39), ohne Netz: totes Produkt → sofort fällig (1×/Tag), lebendes → erst nach 30 T; Sperrklassen; Block-Lesung.
    Gegenprobe: dieselben Fälle mit tot=False müssen NICHT fällig sein (sonst prüft der Test nichts)."""
    heute = "2026-12-17"
    jetzt = time.mktime(time.strptime(heute, "%Y-%m-%d")) + 3600
    vor5 = ["artikel", "2026-12-12", "ok", "produkte:Faszienrolle"]
    vor31 = ["artikel", "2026-11-16", "ok", "produkte:Faszienrolle"]
    heute_z = ["artikel", heute, "ok", "produkte:Faszienrolle"]
    body = ('<p>Text</p>\n<!-- lx-produkte -->\n<h2>Passend dazu im Shop</h2><ul><li><a href="/products/rolle-a">A</a> – CHF 19.90</li>'
            '<li><a href="/products/rolle-b">B</a></li></ul><p><a href="/collections/fitness">Mehr</a></p>\n<!-- /lx-produkte -->')
    faelle = [
        ("totes Produkt, Ledger 5 T alt → fällig", ist_faellig(vor5, jetzt, heute, tot=True), True),
        ("lebendes Produkt, Ledger 5 T alt → nicht fällig", ist_faellig(vor5, jetzt, heute, tot=False), False),
        ("totes Produkt, heute schon bearbeitet → nicht nochmals", ist_faellig(heute_z, jetzt, heute, tot=True), False),
        ("lebendes Produkt, Ledger 31 T alt → fällig", ist_faellig(vor31, jetzt, heute, tot=False), True),
        ("kein Ledger → fällig", ist_faellig(None, jetzt, heute, tot=False), True),
        ("Ledger-Wort gelesen", ledger_wort(vor5), "Faszienrolle"),
        ("Ledger ohne Wort", ledger_wort(["a", heute, "ok", "ld-aus-vorhandener-faq:4"]), None),
        ("Block-Handles", block_handles(body), ["rolle-a", "rolle-b"]),
        ("Link ausserhalb des Blocks zählt nicht", block_handles('<a href="/products/x">x</a>' + body), ["rolle-a", "rolle-b"]),
        ("Sperrklasse Klinge", sperrklasse("Klappmesser Edelstahl mit Holzgriff").startswith("klinge"), True),
        ("Sperrklasse Gefahrgut", sperrklasse("Sturmfeuerzeug Jet-Flamme nachfüllbar").startswith("gefahrgut"), True),
        ("Sperrklasse Powerbank", sperrklasse("Powerbank 20000mAh USB-C"), "powerbank"),
        ("Sperrklasse Akku", sperrklasse("Drohnen-Akku 3000mAh"), "akku"),
        ("Sperrklasse Erotik per Tag", sperrklasse("Spitzen-Body", ["erotik"]), "tag:erotik"),
        ("Sperrklasse Kostüm per Titel", sperrklasse("Halloween Hexen-Kostüm Damen"), "erotik/kostüm"),
        ("keine Sperrklasse: Faszienrolle", sperrklasse("Faszienrolle mit Noppen"), ""),
        ("keine Sperrklasse: Akku-Handsauger", sperrklasse("Akku-Handsauger kabellos"), ""),
        ("keine Sperrklasse: Kostümschmuck", sperrklasse("Kostümschmuck Ohrringe Gold"), ""),
        ("Zubehör für Modell ≠ Festplatte", titel_traegt("Festplatte", "V1SPro Programmer für BGA315 Festplatten"), False),
        ("Festplatte bleibt Festplatte", titel_traegt("Festplatte", "Externe Festplatte 1TB USB 3.0"), True),
    ]
    ok = 0
    for name, ist, soll in faelle:
        t = ist == soll
        ok += t
        print(f"{'✓' if t else '✗'} {name}: {ist!r}")
    print(f"Tot-Kanarien {ok}/{len(faelle)}")
    return ok, len(faelle)


# ---------------------------------------------------------------- Ablauf
def main():
    if "--kanarienvogel" in sys.argv:
        return kanarienvogel()
    if "--messen" in sys.argv:
        return messen()
    if "--auffrischen" in sys.argv:
        return auffrischen(int(os.environ.get("N", "10")))
    print(f"START {time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())} · {'SCHARF' if SCHARF else 'TROCKEN'}", flush=True)
    bestehend = bestehende_artikel()
    print(f"{len(bestehend)} bestehende Artikel", flush=True)
    fertig = 0
    for khandle, ktitel, phrasen in themen(bestehend):
        koll, produkte = ware(khandle, phrasen[0])
        if len(produkte) < MIN_WARE:
            print(f"  · {ktitel}: nur {len(produkte)} kaufbare Produkte — übersprungen", flush=True)
            continue
        haupt = phrasen[0]
        print(f"→ Thema «{haupt}» · Kollektion {khandle} · {len(produkte)} Produkte · Phrasen {phrasen}", flush=True)
        art, rueck, protokoll = None, "", []
        for runde in range(2):
            art = schreiben(haupt, phrasen, koll, khandle, produkte, rueck)
            v = regeln(art, produkte)
            if not art.get("seo_titel") or not art.get("seo_text"):
                v.append("Suchtext oder Suchtitel fehlt")
            probleme, modell = ([], "") if v else faktenpruefung(art, produkte)
            protokoll.append(f"Runde {runde + 1}: Regeln {v or 'ok'} · Faktenprüfung ({modell}) {probleme or 'ok'}")
            print("  " + protokoll[-1], flush=True)
            if not v and not probleme:
                break
            rueck = "\n".join(v + probleme)
            art = None
        if not art:
            print(f"  ✗ «{haupt}» nach 2 Runden nicht sauber — nicht veröffentlicht", flush=True)
            with open(LEDGER, "a", encoding="utf-8") as f:
                f.write(f"{time.strftime('%Y-%m-%d')}\t-\t{haupt}\t{khandle}\tabgelehnt: {rueck[:150].replace(chr(10), ' | ')}\n")
            continue
        if zu_aehnlich(art["titel"], bestehend):
            print(f"  · Titel «{art['titel']}» zu nah an «{zu_aehnlich(art['titel'], bestehend)}» — übersprungen", flush=True)
            continue
        print(f"  ✓ «{art['titel']}» /blogs/ratgeber/{art['handle']} · {len(text_aus(art['html']).split())} Wörter · FAQ {len(art['faq'])}", flush=True)
        if not SCHARF:
            open("/tmp/seo_autopilot_entwurf.json", "w").write(json.dumps(art, ensure_ascii=False, indent=1))
            print("  (trocken) Entwurf: /tmp/seo_autopilot_entwurf.json", flush=True)
            return 0
        a = veroeffentlichen(art, produkte)
        with open(LEDGER, "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%Y-%m-%d')}\t{a['handle']}\t{haupt}\t{khandle}\t{','.join(p['handle'] for p in produkte[:6])}\n")
        print(f"  ✅ veröffentlicht: https://luxestyle.ch/blogs/ratgeber/{a['handle']}", flush=True)
        bestehend.append((art["titel"], a["handle"]))
        fertig += 1
        if fertig >= MAX:
            break
    print(f"FERTIG: {fertig} veröffentlicht", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
