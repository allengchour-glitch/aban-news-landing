#!/usr/bin/env python3
"""anschluss_seiten.py — «Elektronik nach Anschluss»: Eigenschaften-Tags, eigene Seiten, Sammel-Seite und Menüplatz (04.12.2026).

ANLASS: Betreiber (Sitzung «Luxestyle status», 04.12. ~20:20 UTC): «auch eigene seite, schicke die mir — anschluss elektronik anschluss cinch und bluetooth mehr
eigenschaften». Auslegung (meine, nicht bestätigt): je Anschluss-Eigenschaft eine eigene Seite quer durch die Elektronik (Bluetooth, Cinch/RCA, AUX/Klinke, HDMI,
optisch), dazu eine Sammel-Seite «Elektronik nach Anschluss» und ein Menüplatz unter Elektronik; die Links gehen an den Betreiber.

Regeln (Präzision vor Vollständigkeit — eine Hülle «für Bluetooth-Kopfhörer» gehört NICHT auf die Bluetooth-Seite):
  · nur aktive Produkte ohne Sperr-Tag (BASIS_SPERR_TAGS aus origin/main:automation/lib/sperr_tags.mjs);
  · gezählt wird jede Nennung einzeln: verneint («ohne/kein/nicht angegeben»), Verträglichkeitsangabe («für/passend zu/kompatibel mit …») und Zubehör-Titel (Hülle, Case,
    Armband, Halter, Folie …) zählen nicht; eine einzige echte Nennung genügt;
  · Cinch/RCA und Klinke nur mit Elektronik-Kontext (Kabel, Stecker, Audio, Verstärker …): «Cinch» = Kordelzug/Taille in der Mode, «Klinke» = Türklinke;
  · Tags `anschluss-bluetooth|cinch|aux|hdmi|optisch`; Sammlung je Eigenschaft ab MIN Mitgliedern; die Sammlungen hängen NUR am Tag (nie «Titel enthält»).

  python3 automation/anschluss_seiten.py --lesen           # Bulk-Export aller aktiven Produkte → /tmp/anschluss_katalog.jsonl (~1–3 Min.)
  python3 automation/anschluss_seiten.py                   # Trockenlauf: Zahlen je Eigenschaft, Stichproben, Tag-Unterschied (schreibt nichts)
  LIVE=1 python3 automation/anschluss_seiten.py --live     # Tags setzen/entfernen (Pakete zu 20, 3 parallel, Throttle-Wiederholung)
  LIVE=1 python3 automation/anschluss_seiten.py --texte    # Beschreibung/SEO bestehender Seiten aus den Definitionen nachziehen
  LIVE=1 python3 automation/anschluss_seiten.py --seiten   # Sammlungen + Sammel-Seite anlegen, in 6 Kanälen veröffentlichen (Handle belegt = nie überschreiben)
  python3 automation/anschluss_seiten.py --selbsttest
Rücknahme: `ZURUECK=1 LIVE=1 … --live` entfernt alle `anschluss-*`-Tags; Sammlungen im Admin auf «nicht verfügbar» stellen.
"""
import sys, os, re, json, time, html, random, subprocess, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
SHOP = os.environ.get("SHOPIFY_SHOP", "au3j0y-hq.myshopify.com")
API = f"https://{SHOP}/admin/api/2025-10/graphql.json"
KATALOG = os.environ.get("ANSCHLUSS_KATALOG", "/tmp/anschluss_katalog.jsonl")
PUBLIKATIONEN = ["gid://shopify/Publication/301970915713", "gid://shopify/Publication/301971014017", "gid://shopify/Publication/302032716161",
                 "gid://shopify/Publication/302566834561", "gid://shopify/Publication/302872297857", "gid://shopify/Publication/302994456961"]
SPERR_TAGS = {"adult-nicht-bewerben", "18plus", "gmc-adult-pull", "raucher-rueckhol-0809", "nicht-bewerben", "compliance-pruefen", "waffenzubehoer-nicht-verkaufen", "stecker-nicht-ch"}
SATZ_VERSAND = "Lieferung in die Schweiz, Gratis-Versand ab CHF 50 nach Rabatt."

# ───────────────────────── Eigenschaften ─────────────────────────
# Ausdrücke: Wortanfang ohne davorstehenden Buchstaben; Zusammensetzungen («Bluetoothlautsprecher») sind gewollt.
RX = {
    "bluetooth": re.compile(r"(?<![a-zäöüß])bluetooth|(?<![a-z0-9])bt\s?[3-6]\.[0-9](?![0-9])", re.I),
    "cinch": re.compile(r"(?<![a-zäöüß])(?:cinch|chinch)(?!ed\b)|(?<![a-z0-9])(?:\d\s?)?rca(?![a-z])", re.I),
    "aux": re.compile(r"(?<![a-zäöüß0-9])aux(?![a-zäöüß])|(?<![a-zäöüß])klinke|kopfhörer[\s-]?(?:buchse|anschluss)|headphone[\s-]?jack|(?<![0-9])(?:3[.,]5|2[.,]5)\s?mm[\s-]*(?:klinke|jack|stecker|audio|buchse|anschluss|kopfhörer|aux)", re.I),
    "hdmi": re.compile(r"(?<![a-z])hdmi(?![a-z])", re.I),
    "wlan": re.compile(r"(?<![a-z])(?:wlan|wi-?fi)(?![a-z])", re.I),
    "mp3": re.compile(r"(?<![a-z0-9])mp3", re.I),
    # «Typ C» mit Leerzeichen steht in Variantenlisten («Typ Typ A Typ B Typ C», 04.12. Gegenprobe) — nur USB-C, Type-C und Typ-C mit Bindestrich
    "usbc": re.compile(r"(?<![a-z])usb[\s-]?(?:type[\s-]?|typ[\s-]?)?c(?![a-z])|(?<![a-z])type[\s-]?c(?![a-z])|(?<![a-z])typ-c(?![a-z])", re.I),
}
# Elektronik-Kontext: Pflicht bei den mehrdeutigen Wörtern (Cinch = Kordelzug/Taille, Klinke = Türklinke, AUX = Kürzel, 3,5 mm = Perlen)
KONTEXT = re.compile(r"kabel|stecker|buchse|anschluss|eingang|ausgang|audio|verstärker|verstaerker|lautsprecher|subwoofer|adapter|video|stereo|plug|jack|input|output|amplifier|speaker|cable|converter|wandler|receiver|mixer|plattenspieler|turntable|hifi|hi-fi|kopfhörer|headphone|soundbar|radio|auto|fernseher|\btv\b|beamer|projektor", re.I)
MODE_KONTEXT = re.compile(r"taille|waist|belt|gürtel|kordel|drawstring|schnür|korsett|\bkleid|\brock\b|hose|jacke|mantel|pullover|shirt|bluse|hoodie|tasche|beutel|rucksack|\bbag\b", re.I)
TUER = re.compile(r"(?:tür|tuer|fenster|griff|schloss|zimmer|\bdoor\b|window|handle|knob)[\s-]*klinke|klinke[\s-]*(?:tür|tuer|fenster|\bdoor\b)", re.I)
ZUBEHOER = re.compile(r"h(?:ü|ue)lle|etui|\bcase\b|\bcover\b|schutzfolie|schutzh|ersatz|armband|\bband\b|folie|halterung|\bhalter\b|ständer|staender|tragetasche|aufbewahr|reinigung|putz|cleaning|organizer|\btasche|silikon|aufkleber|sticker|schlüsselanhänger|ohrpolster|ohrkissen|ohrstöpsel|\bpads?\b", re.I)
# Höchstens EIN Wort zwischen Signalwort und Nennung: «ohne integriertes Bluetooth» ja, «Kein Kabelsalat dank Bluetooth» nein (04.12., Gegenprobe am Katalog).
NEG_VOR = re.compile(r"\b(?:ohne|kein|keine|keinen|keiner|keinem|nicht|without|no|non)\s+(?:[\w-]+\s+)?$", re.I)
KOMPAT_VOR = re.compile(r"\b(?:für|fur|for|passend\s+(?:zu|für)|kompatibel\s+(?:mit|zu)|geeignet\s+für|compatible\s+with|fits?|works?\s+with|nutzbar\s+mit)\s+(?:[\w-]+\s+)?$", re.I)
# «Unterstützung für MP3 / Anschluss für Bluetooth-Kopfhörer / Eingang für HDMI» nennt ein MERKMAL des Produkts (Musik-Player ee1d09: «Unterstützung für MP3-Musikformat»), keine Verträglichkeit
FEATURE_FUER = re.compile(r"\b(?:unterstützung|support|wiedergabe|funktion|modus|betrieb|verbindung|anschluss|eingang|ausgang|schnittstelle|unterstützt)\s+(?:für|for)\s+(?:[\w-]+\s+)?$", re.I)
NEG_NACH = re.compile(r"^[^.;:!?\n]{0,35}\b(?:nicht angegeben|nicht vorhanden|nicht enthalten|nicht unterstützt|nicht integriert|nicht verfügbar|fehlt|not included|not supported|not available|n/a)\b", re.I)
SATZ_NEG = re.compile(r"quelle nennt|nicht ausgewiesen|kein nachweis|nicht belegt|nicht genannt|nicht angegeben|nicht ersichtlich|keine angabe|keine aussage|nicht bekannt|nicht behauptet|nicht zugesagt|nicht zugesichert|nicht geklärt|nicht bestätigt|nicht erwähnt|nicht aufgeführt|nicht dokumentiert|nicht nachgewiesen|\bunklar\b|\bweder\b|nicht vorhanden|nicht enthalten|nicht unterstützt|nicht integriert|nicht verfügbar|not specified|not stated|not included", re.I)
NACH_DESIGN = re.compile(r"^[\s\u2011-]*(?:logo|symbol|zeichen|form|motiv)", re.I)
NAEHE_USBC = re.compile(r"anschluss|eingang|ausgang|schnittstelle|\bport\b|buchse|kabel|stecker|\bhub\b|adapter|ladeport|docking|dock\b|ladegerät|netzteil|power\s?bank|powerbank", re.I)
EIGENSCHAFTEN = ("bluetooth", "wlan", "usbc", "hdmi", "aux", "cinch", "mp3")


def tag(e):
    """Tag je Eigenschaft: Anschlüsse `anschluss-…`, die Funktion MP3 `funktion-mp3`."""
    return "funktion-mp3" if e == "mp3" else f"anschluss-{e}"


TAGS = {tag(e) for e in ("bluetooth", "wlan", "usbc", "hdmi", "aux", "cinch", "mp3")}
# MP3 als Aufzählung kompatibler/aufladbarer Geräte («Geräte wie Mobiltelefone, MP3/4-Player …», Solar-Ladegerät) ist keine Funktion des Produkts
MP3_KOMPAT = re.compile(r"(?:geräte|devices)\s+(?:wie|like)\b[^.;:!?\n]{0,50}$|\blad(?:en|e|ung)\b[^.;:!?\n]{0,40}$", re.I)
# USB-C und WLAN gelten nur in Elektronik-Typen (ein Rührbecher mit Type-C-Ladung ist kein «Elektronik nach Anschluss»)
TYP_ELEKTRONIK = {"Elektronik", "Gadget", "Gaming-Zubehör", "Auto-Zubehör", "Spass-Elektronik", "Beleuchtung", "Uhren", "Haustierbedarf", "Aufbewahrung & Organizer", "Sport & Outdoor"}
TYP_NUR_ELEKTRONIK = {"usbc": {"Elektronik", "Gadget", "Gaming-Zubehör", "Auto-Zubehör", "Spass-Elektronik"}}
# Produkttypen, in denen Anschluss-Wörter fast nie den Anschluss des Produkts meinen (Rucksack mit Kopfhörer-Durchführung, Kleid mit Kordelzug …)
TYP_AUSSCHLUSS = {"Taschen", "Damenmode", "Herrenmode", "Kindermode", "Make-up", "Schmuck", "Beauty & Pflege", "Hautpflege", "Haarpflege", "Spielzeug & Spiele"}


def klartext(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h or ""))).strip()


def echte_nennungen(rx, text, nahe=None, extra_vor=None):
    """Anzahl der Nennungen, die weder verneint noch Verträglichkeitsangabe noch bloss Design sind (Satzprüfung für die Vorsichtssätze des Shops)."""
    n = 0
    for m in rx.finditer(text):
        vor = text[max(0, m.start() - 45):m.start()]
        nach = text[m.end():m.end() + 45]
        if NEG_VOR.search(vor) or (KOMPAT_VOR.search(vor) and not FEATURE_FUER.search(vor)) or NEG_NACH.search(nach) or NACH_DESIGN.search(nach) or (extra_vor is not None and extra_vor.search(vor)):
            continue
        a = max(text.rfind(c, 0, m.start()) for c in ".;!?\n")
        b = [text.find(c, m.end()) for c in ".;!?\n"]; b = min([x for x in b if x >= 0] or [len(text)])
        if SATZ_NEG.search(text[a + 1:b]):
            continue
        if nahe is not None and not nahe.search(text[max(0, m.start() - 28):m.end() + 28]):
            continue
        n += 1
    return n


def eigenschaften(titel, beschreibung, optionen="", tags=(), typ=""):
    """→ {Eigenschaft: 'titel'|'text'|'tag'} für ein aktives Produkt ohne Sperr-Tag."""
    if SPERR_TAGS & set(tags):
        return {}
    voll = f"{titel} . {beschreibung} . {optionen}"
    zubehoer = bool(ZUBEHOER.search(titel))
    out = {}
    for e in EIGENSCHAFTEN:
        rx = RX[e]
        if typ in TYP_AUSSCHLUSS and e != "bluetooth":
            continue
        if e in TYP_NUR_ELEKTRONIK and typ not in TYP_NUR_ELEKTRONIK[e]:
            continue
        nahe = NAEHE_USBC if e == "usbc" else None
        extra = MP3_KOMPAT if e == "mp3" else None
        if e in ("cinch", "aux"):
            if not KONTEXT.search(voll) or (e == "cinch" and MODE_KONTEXT.search(titel)):
                continue
            if e == "aux" and TUER.search(voll):
                voll_e = TUER.sub(" ", voll)
            else:
                voll_e = voll
        else:
            voll_e = voll
        n_titel = echte_nennungen(rx, titel, nahe, extra)
        if n_titel and not (zubehoer and e != "bluetooth"):
            out[e] = "titel"; continue
        if zubehoer:
            continue
        if echte_nennungen(rx, voll_e, nahe, extra):
            out[e] = "text"
    return out


def selbsttest():
    f = 0
    def ok(was, ist, soll):
        nonlocal f
        if ist != soll: f += 1; print(f"  FEHL {was}: {ist!r}, soll {soll!r}")
        else: print(f"  OK   {was}")
    e = lambda t, b="", o="", tags=(): eigenschaften(t, b, o, tags)
    ok("Titel Bluetooth", e("Bluetooth-Lautsprecher mit Akku").get("bluetooth"), "titel")
    ok("Text Bluetooth 5.3", e("Sportkopfhörer", "Die Kopfhörer verbinden sich per Bluetooth 5.3 mit dem Handy.").get("bluetooth"), "text")
    ok("verneint: ohne Bluetooth", "bluetooth" in e("MP3-Player", "Dieser Player ist ohne Bluetooth, Kopfhörer per Kabel."), False)
    ok("verneint: nicht angegeben (eigener Satz vom MP3-Player)", "bluetooth" in e("MP3-Player mit 1,8-Zoll-Display und Tasten", "Eine Bluetooth-Funktion ist nicht angegeben – Kopfhörer werden per Kabel angeschlossen."), False)
    ok("Hülle für Bluetooth-Kopfhörer zählt nicht", "bluetooth" in e("Schutzhülle für Bluetooth-Kopfhörer", "Passt für Bluetooth-Kopfhörer."), False)
    ok("kompatibel mit Bluetooth-Geräten bei Hülle", "bluetooth" in e("Silikon-Case Ohrhörer", "kompatibel mit Bluetooth Geräten"), False)
    ok("Sort-Tag allein ist kein Beleg", "bluetooth" in e("Gaming-Controller", "Kabelloser Controller mit 2,4G-Empfänger", "", ("sort-controller-bluetooth-kabellos",)), False)
    ok("«Kein Kabelsalat dank Bluetooth» ist keine Verneinung", e("Kopfhörer", "Kein Kabelsalat dank Bluetooth 5.3 und Ladecase.").get("bluetooth"), "text")
    ok("«ohne integriertes Bluetooth» ist verneint", "bluetooth" in e("Lautsprecher", "Der Lautsprecher kommt ohne integriertes Bluetooth."), False)
    ok("RCA nach «für einfache Navigation» zählt", e("CD-Player", "Display für einfache Navigation RCA-Schnittstelle für Lautsprecheranschluss, Audio-Kabel").get("cinch"), "text")
    ok("«passend für alle Bluetooth-Geräte» (Adapter-Text) zählt als Verträglichkeit, andere Nennung rettet", e("Adapter", "Der Adapter ist passend für alle Bluetooth-Geräte. Er unterstützt Bluetooth 5.0.").get("bluetooth"), "text")
    ok("Rucksack mit Kopfhöreranschluss ist kein AUX-Produkt", "aux" in eigenschaften("Rucksack mit Kopfhöreranschluss", "Mit Kabel-Durchführung", "", (), "Taschen"), False)
    ok("WLAN-Kamera", e("WLAN-Überwachungskamera 2K").get("wlan"), "titel")
    ok("ohne WLAN verneint", "wlan" in e("Beamer", "Funktioniert auch ohne WLAN per HDMI."), False)
    ok("USB-C Hub", eigenschaften("USB-C-Hub 7-in-1", "", "", (), "Elektronik").get("usbc"), "titel")
    ok("Typ-C Kabel", eigenschaften("Ladekabel Typ-C 2 m", "Schnellladekabel", "", (), "Elektronik").get("usbc"), "titel")
    ok("Sperr-Tag schliesst aus", e("Bluetooth-Lautsprecher", "", "", ("stecker-nicht-ch",)), {})
    ok("Cinch-Kabel", e("Cinch-Kabel 2 auf 2, vergoldet", "Audio-Kabel mit Stecker").get("cinch"), "titel")
    ok("RCA mit Zahl", e("3,5-mm-Klinke auf 2RCA Audio-Kabel").get("cinch"), "titel")
    ok("Cinch in der Mode (Kordelzug) zählt nicht", "cinch" in e("Kleid mit Cinch-Taille", "Taille mit Kordelzug"), False)
    ok("cinched ist kein Cinch", "cinch" in e("Cinched Waist Kleid", "Taille mit Kordelzug"), False)
    ok("RCA ohne Elektronik-Kontext zählt nicht", "cinch" in e("RCA Pullover", "Strick"), False)
    ok("AUX-Eingang", e("Autoradio mit AUX-Eingang").get("aux"), "titel")
    ok("Klinke als Audio-Anschluss", e("Adapter 3,5 mm Klinke auf USB-C", "Audio-Adapter").get("aux"), "titel")
    ok("Türklinke ist keine Klinke", "aux" in e("Türklinke Edelstahl", "Griff für Tür und Fenster, Adapter für Schloss"), False)
    ok("3,5 mm Perlen sind keine Klinke", "aux" in e("Perlenarmband", "Perlen 3,5 mm gross, Verschluss"), False)
    ok("HDMI-Kabel", e("HDMI-Kabel 4K 2 m").get("hdmi"), "titel")
    ok("HDMI nur im Text", e("Streaming-Box", "Mit HDMI-Ausgang für den Fernseher.").get("hdmi"), "text")
    ok("Halter für HDMI-Kabel zählt nicht (Zubehör)", "hdmi" in e("Halterung für HDMI-Kabel", "Kabelhalter"), False)
    ok("Soundbar mit mehreren", sorted(e("Soundbar", "Bluetooth 5.0, HDMI ARC, optischer Audio-Eingang und AUX-Eingang").keys()), ["aux", "bluetooth", "hdmi"])
    ok("Vorsichtssatz «Die Quelle nennt weder HDMI-Ausgang noch …» zählt nicht", "hdmi" in e("Mini-Konsole", "Die Quelle nennt weder HDMI-Ausgang noch eine bestimmte Bildschirmgrösse."), False)
    ok("Vorsichtssatz «HDMI-Anschluss allein ist kein Nachweis» zählt nicht", "hdmi" in e("Mini-Konsole mit AV-Anschluss", "Ein HDMI-Anschluss allein ist dafür kein Nachweis."), False)
    ok("«wird nicht behauptet» zählt nicht", "hdmi" in e("TV-Konsole", "Eine HDMI-Verbindung oder Kompatibilität mit modernen Konsolen wird nicht behauptet."), False)
    ok("«nicht» im selben Satz stört nicht («nicht wasserdicht … Bluetooth»)", e("Lautsprecher", "Der Lautsprecher ist nicht wasserdicht, nutzt aber Bluetooth.").get("bluetooth"), "text")
    ok("«nicht rutschendes Design» ist keine Verneinung von Bluetooth (Musik-Player ee1d09)", e("Musik-Player", "Der Musik-Player unterstützt Bluetooth 4.2 und bietet ein mattes, nicht rutschendes Design.").get("bluetooth"), "text")
    ok("«Unterstützung für MP3-Musikformat» ist ein Merkmal", e("Musik-Player", "Unterstützung für MP3-Musikformat und AMV-Videoformat.").get("mp3"), "text")
    ok("«Hülle für MP3-Player» bleibt Verträglichkeit", "mp3" in e("Tasche", "Praktische Hülle für MP3-Player."), False)
    ok("MP3 im Titel", e("Bluetooth MP3-Player mit Touchscreen").get("mp3"), "titel")
    ok("MP3 als Dateiformat im Text", e("Lautsprecher", "Unterstützt MP3- und WAV-Dateien über USB.").get("mp3"), "text")
    ok("MP3-Player als aufladbares Gerät zählt nicht", "mp3" in e("Solar-Ladegerät", "Daran hängen kannst du diverse Geräte wie Mobiltelefone, MP3/4-Player, Digitalkameras."), False)
    ok("Hülle für MP3-Player ist Zubehör", "mp3" in e("Schutzhülle für MP3-Player", "Passt für MP3-Player."), False)
    ok("MP3 verneint", "mp3" in e("Lautsprecher", "Kein MP3 Support, nur Bluetooth."), False)
    ok("«nicht» weit weg stört nicht", e("Lautsprecher", "Er ist laut und klar. Bluetooth 5.3 verbindet in Sekunden. Das Gehäuse ist nicht gummiert.").get("bluetooth"), "text")
    ok("WLAN-Logo als Design zählt nicht", "wlan" in e("LED Wandlampe", "WLAN-Logo-Form, humorvolles Design"), False)
    ok("Variante «Typ C» ist kein USB-C", "usbc" in eigenschaften("Sofakissenbezug", "Kissen", "Typ Typ A Typ B Typ C", (), "Elektronik"), False)
    ok("Type-C-Ladung im Rührbecher (Küche) zählt nicht", "usbc" in eigenschaften("Rührbecher", "Akku mit Type-C-Anschluss", "", (), "Küche & Bar"), False)
    ok("Type-C-Anschluss am Controller (Gaming) zählt", eigenschaften("Wireless Controller", "Dank des TYPE-C-Anschlusses einfach zu verbinden.", "", (), "Gaming-Zubehör").get("usbc"), "text")
    ok("Reinigungsset für Bluetooth-Headsets ist Zubehör", "bluetooth" in e("6-in-1 Reinigungsset für Bluetooth-Headsets", "Reinigt Bluetooth-Headsets"), False)
    print("SELBSTTEST", "OK" if not f else f"FEHLER ({f})")
    return f


# ───────────────────────── Shopify ─────────────────────────
_TOK = None


def token():
    global _TOK
    if _TOK: return _TOK
    try: _TOK = open("/tmp/cj_shop_token.txt").read().strip()
    except Exception: _TOK = ""
    if not _TOK:
        cid, sec = os.environ.get("SHOPIFY_CLIENT_ID"), os.environ.get("SHOPIFY_CLIENT_SECRET")
        if not (cid and sec): sys.exit("kein Shopify-Zugang")
        r = urllib.request.Request(f"https://{SHOP}/admin/oauth/access_token", data=json.dumps({"client_id": cid, "client_secret": sec, "grant_type": "client_credentials"}).encode(), headers={"Content-Type": "application/json"})
        _TOK = json.load(urllib.request.urlopen(r, timeout=40))["access_token"]
    return _TOK


def gql(q, v=None, versuche=5):
    for i in range(versuche):
        try:
            r = urllib.request.Request(API, data=json.dumps({"query": q, "variables": v or {}}).encode(), headers={"X-Shopify-Access-Token": token(), "Content-Type": "application/json"})
            d = json.load(urllib.request.urlopen(r, timeout=120))
        except Exception:
            time.sleep(2 + 3 * i); continue
        if d.get("errors") and any("THROTTLED" in json.dumps(e) for e in d["errors"]):
            time.sleep(3 + 3 * i); continue
        return d
    sys.exit("Shopify antwortet nicht")


BULK = '{ products(query: "status:active") { edges { node { id handle title status tags productType vendor descriptionHtml options { name values } } } } }'


# 05.12.2026 (Gehirn-Regel «fremder-bulk», Aufseher-Meldung 10:42): den Stand der EIGENEN Bulk-Operation über ihre ID abfragen, nie über
# `currentBulkOperation` — das ist der zuletzt gestartete Export der App, bei mehreren Wächtern also oft ein fremder (klinge_ch_wache las so
# 47'084 statt 81'415 Produkte). Hier hätte ein fremder Export die Einstufung und damit die Tags `anschluss-*` verfälscht.
BULK_STAND = "query($i:ID!){ node(id:$i){ ... on BulkOperation{ id status errorCode objectCount url } } }"


def lesen():
    from bulk_laden import bulk_laden
    bid = None
    for versuch in range(12):
        d = gql('mutation($q:String!){ bulkOperationRunQuery(query:$q){ bulkOperation{ id status } userErrors{ message } } }', {"q": BULK})["data"]["bulkOperationRunQuery"]
        if not d["userErrors"] and d.get("bulkOperation"):
            bid = d["bulkOperation"]["id"]; break
        msg = d["userErrors"][0]["message"][:80] if d["userErrors"] else "keine Operation zurückgegeben"
        print("  Bulk läuft schon:", msg, "— warte 20 s"); time.sleep(20)
    if not bid:
        print("Bulk-Operation nicht startbar"); return 3
    t0 = time.time()
    while time.time() - t0 < 600:
        time.sleep(8)
        s = gql(BULK_STAND, {"i": bid})["data"]["node"]
        if s and s["status"] == "COMPLETED": break
        if s and s["status"] in ("FAILED", "CANCELED", "EXPIRED"): print("Bulk", s); return 3
    else:
        print("Bulk-Zeitüberschreitung"); return 3
    print(f"Bulk fertig: {s['objectCount']} Objekte nach {time.time()-t0:.0f} s")
    return 0 if bulk_laden(s["url"], KATALOG) else 3


def katalog():
    """Erzeugt (Produkt, Eigenschaften) für alle aktiven Produkte ohne Sperr-Tag-Sonderfall."""
    with open(KATALOG, encoding="utf-8") as f:
        for z in f:
            if not z.strip(): continue
            p = json.loads(z)
            if "__parentId" in p or not p.get("id", "").startswith("gid://shopify/Product/"): continue
            opt = " ".join(f"{o['name']} {' '.join(o['values'])}" for o in (p.get("options") or []))
            yield p, eigenschaften(p["title"], klartext(p.get("descriptionHtml")), opt, p.get("tags") or [], p.get("productType") or "")


def trocken(stichprobe=14):
    zaehl = {e: {"titel": 0, "text": 0, "tag": 0} for e in EIGENSCHAFTEN}
    proben = {e: {"titel": [], "text": [], "tag": []} for e in EIGENSCHAFTEN}
    ziel, hat, n = {e: set() for e in EIGENSCHAFTEN}, {e: set() for e in EIGENSCHAFTEN}, 0
    random.seed(41)
    for p, ei in katalog():
        n += 1
        for e in EIGENSCHAFTEN:
            if tag(e) in (p.get("tags") or []): hat[e].add(p["id"])
        for e, art in ei.items():
            zaehl[e][art] += 1; ziel[e].add(p["id"])
            if len(proben[e][art]) < 400: proben[e][art].append(f'{p["title"][:70]} | {p.get("productType","")[:14]}')
    print(f"{n} aktive Produkte gelesen")
    for e in EIGENSCHAFTEN:
        z = zaehl[e]
        print(f"\n== {e.upper():9} gesamt {len(ziel[e]):5}  (Titel {z['titel']}, Text {z['text']}, Tag {z['tag']})  · hat Tag {len(hat[e])} · +{len(ziel[e]-hat[e])} −{len(hat[e]-ziel[e])}")
        for art in ("titel", "text", "tag"):
            s = proben[e][art]
            for x in random.sample(s, min(stichprobe if art != "titel" else 8, len(s))): print(f"   {art[:3]} {x}")
    return {e: ziel[e] for e in EIGENSCHAFTEN}, hat


def tags_schreiben(plan):
    """plan: {produkt_id: ([add],[remove])} → Pakete zu 20 Aliase, 3 parallel."""
    items = list(plan.items())
    pakete = [items[i:i + 20] for i in range(0, len(items), 20)]
    def lauf(paket):
        teile = []
        for k, (pid, (add, rem)) in enumerate(paket):
            if add: teile.append(f'a{k}: tagsAdd(id:"{pid}", tags:{json.dumps(add)}){{ userErrors{{ message }} }}')
            if rem: teile.append(f'r{k}: tagsRemove(id:"{pid}", tags:{json.dumps(rem)}){{ userErrors{{ message }} }}')
        d = gql("mutation { " + " ".join(teile) + " }")
        fehler = [u["message"] for v in (d.get("data") or {}).values() if v for u in v["userErrors"]]
        return len(paket), fehler
    ok_n, fehler = 0, []
    with ThreadPoolExecutor(3) as ex:
        for n, fe in ex.map(lauf, pakete):
            ok_n += n; fehler += fe
    print(f"Tags geschrieben: {ok_n} Produkte, {len(fehler)} Fehler", ("— " + fehler[0]) if fehler else "")
    return not fehler


def live():
    if os.environ.get("LIVE") != "1": print("Trockenlauf — LIVE=1 setzen"); return 0
    plan = {}
    if os.environ.get("ZURUECK") == "1":
        for p, _ in katalog():
            r = sorted(TAGS & set(p.get("tags") or []))
            if r: plan[p["id"]] = ([], r)
    else:
        for p, ei in katalog():
            soll = {tag(e) for e in ei}
            hat = TAGS & set(p.get("tags") or [])
            add, rem = sorted(soll - hat), sorted(hat - soll)
            if add or rem: plan[p["id"]] = (add, rem)
    print(f"Änderungen: {len(plan)} Produkte (+{sum(len(a) for a, _ in plan.values())} −{sum(len(r) for _, r in plan.values())})")
    return 0 if (not plan or tags_schreiben(plan)) else 1


# ───────────────────────── Seiten ─────────────────────────
SEITEN = {
    "bluetooth": dict(handle="bluetooth-geraete", titel="Bluetooth-Geräte", min=12,
                      seo="Bluetooth-Geräte: Lautsprecher, Kopfhörer, Smartwatches | LuxeStyle CH",
                      text="Elektronik mit Bluetooth quer durch alle Kategorien: Lautsprecher, Kopfhörer, Smartwatches, Tastaturen, Controller, Tracker, Adapter und mehr. Jedes Produkt nennt Bluetooth in Titel oder Beschreibung; Version und Reichweite stehen auf der jeweiligen Produktseite."),
    "wlan": dict(handle="wlan-geraete", titel="WLAN- & WiFi-Geräte", min=12,
                 seo="WLAN- & WiFi-Geräte: Kameras, Drohnen, Beamer, Smart Home | LuxeStyle CH",
                 text="Elektronik mit WLAN bzw. WiFi: Überwachungskameras, Drohnen, Beamer, Smart-Home-Geräte, Streaming-Boxen und mehr. Jedes Produkt nennt WLAN oder WiFi in Titel oder Beschreibung."),
    "usbc": dict(handle="usb-c-anschluss", titel="Mit USB-C-Anschluss", min=12,
                 seo="USB-C-Anschluss: Kabel, Hubs, Ladegeräte, Controller | LuxeStyle CH",
                 text="Elektronik mit USB-C-Anschluss: Ladegeräte, Kabel, Hubs, Docks, Controller, Powerbanks und Geräte, die über USB-C laden oder verbinden. Jedes Produkt nennt den USB-C- bzw. Type-C-Anschluss in Titel oder Beschreibung."),
    "hdmi": dict(handle="hdmi-anschluss", titel="Mit HDMI-Anschluss", min=12,
                 seo="HDMI-Anschluss: Spielkonsolen, Beamer, Streaming, Adapter | LuxeStyle CH",
                 text="Elektronik mit HDMI-Anschluss: Spielkonsolen für den Fernseher, Beamer, Streaming-Boxen, Adapter, Switches und Zubehör. Jedes Produkt nennt HDMI in Titel oder Beschreibung."),
    "aux": dict(handle="aux-klinke-anschluss", titel="Mit AUX- & Klinken-Anschluss (3,5 mm)", min=12,
                seo="AUX- & Klinken-Anschluss (3,5 mm): Kopfhörer, Lautsprecher | LuxeStyle CH",
                text="Elektronik mit AUX-Eingang oder 3,5-mm-Klinkenanschluss: kabelgebundene Kopfhörer und Headsets, Lautsprecher, Adapter und Audio-Geräte. Jedes Produkt nennt den Anschluss in Titel oder Beschreibung."),
    "cinch": dict(handle="cinch-anschluss-rca", titel="Mit Cinch-Anschluss (RCA)", min=3,
                  seo="Cinch- & RCA-Anschluss: Audio-Adapter und Player | LuxeStyle CH",
                  text="Elektronik mit Cinch- bzw. RCA-Anschluss: Audio-Adapter, Player und Zubehör für Stereoanlage und Fernseher. Der Anschluss steht jeweils in Titel oder Beschreibung des Produkts. Die Auswahl ist noch klein."),
}
KOMBI = {
    "bluetooth_mp3": dict(handle="bluetooth-mp3-geraete", titel="Bluetooth-Geräte mit MP3-Wiedergabe", eig=("bluetooth", "mp3"), min=6,
                          seo="Bluetooth-Geräte mit MP3: Player, Lautsprecher, Transmitter | LuxeStyle CH",
                          text="Bluetooth-Geräte, die auch MP3 abspielen: MP3-Player, Lautsprecher mit USB- oder Speicherkarten-Wiedergabe, Kopfhörer, Smartwatches mit Musikspeicher und Auto-Transmitter. Jedes Produkt nennt Bluetooth und MP3 in Titel oder Beschreibung; Speicher, Bluetooth-Version und Akkulaufzeit stehen auf der jeweiligen Produktseite."),
}
HUB = dict(handle="elektronik-nach-anschluss", titel="Elektronik nach Anschluss", seo="Elektronik nach Anschluss: Bluetooth, WLAN, USB-C, HDMI | LuxeStyle CH")


def geplante_zahlen():
    """Mitgliederzahl je Seite aus der Einstufung des Bulk-Exports (die Shopify-Suche zählt frisch gesetzte Tags erst nach Minuten)."""
    z = {e: 0 for e in EIGENSCHAFTEN}; k = {n: 0 for n in KOMBI}
    for _, ei in katalog():
        for e in ei: z[e] += 1
        for n, kd in KOMBI.items():
            if all(e in ei for e in kd["eig"]): k[n] += 1
    return z, k


def zaehle_tag(tag_name):
    n, cur = 0, None
    while True:
        d = gql('query($c:String){ products(first:250, after:$c, query:"tag:%s AND status:active"){ pageInfo{hasNextPage endCursor} nodes{ id } } }' % tag_name, {"c": cur})["data"]["products"]
        n += len(d["nodes"])
        if not d["pageInfo"]["hasNextPage"]: return n
        cur = d["pageInfo"]["endCursor"]


def sammlung(handle, titel, html_text, seo_titel, seo_text, regeln, oder):
    ex = gql('{ collectionByHandle(handle:"%s"){ id title } }' % handle)["data"]["collectionByHandle"]
    if ex: print(f"  = {handle} existiert schon ({ex['title']}) — nicht überschrieben"); return ex["id"]
    inp = {"title": titel, "handle": handle, "descriptionHtml": html_text, "sortOrder": "BEST_SELLING", "seo": {"title": seo_titel[:70], "description": seo_text[:320]},
           "ruleSet": {"appliedDisjunctively": oder, "rules": [{"column": "TAG", "relation": "EQUALS", "condition": t} for t in regeln]}}
    r = gql('mutation($i:CollectionInput!){ collectionCreate(input:$i){ collection{ id handle } userErrors{ field message } } }', {"i": inp})["data"]["collectionCreate"]
    if r["userErrors"]: print("  FEHLER", handle, r["userErrors"]); return None
    cid = r["collection"]["id"]
    p = gql('mutation($id:ID!,$i:[PublicationInput!]!){ publishablePublish(id:$id,input:$i){ userErrors{ message } } }', {"id": cid, "i": [{"publicationId": x} for x in PUBLIKATIONEN]})["data"]["publishablePublish"]
    print(f"  + {handle}: angelegt, veröffentlicht {'ok' if not p['userErrors'] else p['userErrors']}")
    return cid


def seiten():
    if os.environ.get("LIVE") != "1": print("Trockenlauf — LIVE=1 setzen"); return 0
    z, k = geplante_zahlen(); angelegt = []
    for e, sd in SEITEN.items():
        print(f"{e}: {z[e]} Produkte (Mindestens {sd['min']})")
        if z[e] < sd["min"]: print("  zu klein — keine Seite"); continue
        beschr = f"<p>{sd['text']} {SATZ_VERSAND}</p>"
        if sammlung(sd["handle"], sd["titel"], beschr, sd["seo"], sd["text"][:150] + " " + SATZ_VERSAND, [tag(e)], False): angelegt.append(e)
    for n, kd in KOMBI.items():
        print(f"{n}: {k[n]} Produkte (Mindestens {kd['min']})")
        if k[n] < kd["min"]: print("  zu klein — keine Seite"); continue
        sammlung(kd["handle"], kd["titel"], f"<p>{kd['text']} {SATZ_VERSAND}</p>", kd["seo"], kd["text"][:150] + " " + SATZ_VERSAND, [tag(e) for e in kd["eig"]], False)
    if len(angelegt) >= 2:
        sammlung(HUB["handle"], HUB["titel"], hub_html(angelegt), HUB["seo"], "Elektronik nach Anschluss: Bluetooth, WLAN, USB-C, HDMI, AUX und Cinch. " + SATZ_VERSAND, [tag(e) for e in angelegt], True)
    return 0


def hub_html(angelegt):
    links = " · ".join(f'<a href="/collections/{SEITEN[e]["handle"]}">{SEITEN[e]["titel"]}</a>' for e in angelegt)
    return (f"<p>Elektronik nach Anschluss: wähle die Verbindung, die dein Gerät braucht. {links}</p><p>Die Zuordnung folgt den Angaben in Titel und Beschreibung der Produkte. {SATZ_VERSAND}</p>")


def texte_aktualisieren():
    """Beschreibung und SEO-Text der vorhandenen Seiten aus SEITEN/HUB nachziehen (Titel, Handle, Regeln bleiben)."""
    if os.environ.get("LIVE") != "1": print("Trockenlauf — LIVE=1 setzen"); return 0
    vorhanden = []
    for e in SEITEN:
        sd = SEITEN[e]; c = gql('{ collectionByHandle(handle:"%s"){ id } }' % sd["handle"])["data"]["collectionByHandle"]
        if not c: continue
        vorhanden.append(e)
        r = gql('mutation($i:CollectionInput!){ collectionUpdate(input:$i){ userErrors{ message } } }', {"i": {"id": c["id"], "descriptionHtml": f"<p>{sd['text']} {SATZ_VERSAND}</p>", "seo": {"title": sd["seo"][:70], "description": (sd["text"][:150] + " " + SATZ_VERSAND)[:320]}}})["data"]["collectionUpdate"]
        print(f"  {sd['handle']}: {'ok' if not r['userErrors'] else r['userErrors']}")
    for n, kd in KOMBI.items():
        c = gql('{ collectionByHandle(handle:"%s"){ id } }' % kd["handle"])["data"]["collectionByHandle"]
        if c:
            r = gql('mutation($i:CollectionInput!){ collectionUpdate(input:$i){ userErrors{ message } } }', {"i": {"id": c["id"], "descriptionHtml": f"<p>{kd['text']} {SATZ_VERSAND}</p>", "seo": {"title": kd["seo"][:70], "description": (kd["text"][:150] + " " + SATZ_VERSAND)[:320]}}})["data"]["collectionUpdate"]
            print(f"  {kd['handle']}: {'ok' if not r['userErrors'] else r['userErrors']}")
    c = gql('{ collectionByHandle(handle:"%s"){ id } }' % HUB["handle"])["data"]["collectionByHandle"]
    if c and vorhanden:
        r = gql('mutation($i:CollectionInput!){ collectionUpdate(input:$i){ userErrors{ message } } }', {"i": {"id": c["id"], "descriptionHtml": hub_html(vorhanden)}})["data"]["collectionUpdate"]
        print(f"  {HUB['handle']}: {'ok' if not r['userErrors'] else r['userErrors']}")
    return 0


def main():
    a = sys.argv[1:]
    if "--selbsttest" in a: sys.exit(1 if selbsttest() else 0)
    if "--lesen" in a: sys.exit(lesen())
    if "--live" in a: sys.exit(live())
    if "--seiten" in a: sys.exit(seiten())
    if "--texte" in a: sys.exit(texte_aktualisieren())
    trocken()


if __name__ == "__main__":
    main()
