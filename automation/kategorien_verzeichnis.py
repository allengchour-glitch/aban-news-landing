#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kategorien_verzeichnis.py — baut die Seite «Alle Kategorien» aus den LIVE-Kollektionen.

WARUM: Im Onlineshop sind 348 Kollektionen mit Ware veröffentlicht, das Hauptmenü zeigt
davon rund 80. Über 260 Kategorien sind damit nur über die Suche oder Zufall erreichbar —
und für Google praktisch unsichtbar, weil auf sie KEIN interner Link zeigt. Eine einzige
Verzeichnisseite behebt beides: Besucherinnen sehen die ganze Breite auf einen Blick, und
jede Kollektion bekommt einen Link von einer veröffentlichten Seite.

⚠️ OHNE STÜCKZAHLEN. `productsCount` einer Kollektion zählt ENTWÜRFE MIT — «Geschenke unter
CHF 100» meldet 64'661, der ganze aktive Katalog hat aber nur 45'833 Produkte. Eine Zahl auf
der Seite wäre also eine Falschaussage. Sie wird nur intern zum Sortieren benutzt.

⚠️ DOPPELGÄNGER werden zusammengelegt. Es gibt Paare wie «Camping» / «Camping & Outdoor»
(beide 233) und «Garten» / «Garten & Balkon» (beide 286) — dieselbe Ware unter zwei Namen.
Als Dublette gilt nur: gleiche Produktzahl UND der eine Titel beginnt mit dem anderen.
Das ist bewusst eng — sonst verschwinden echte Unterkategorien.

DRY=1 zeigt die Gruppierung zum Lesen, ohne die Seite anzufassen.

⚠️ RÜCKGANG-SPERRE (13.10.2026, SEO-Sofort ON-M5). Seit dem 13.10. läuft das Verzeichnis TÄGLICH im Aufseher
(vorher rief es kein Runner — die Seite stand vom 10.10. bis 13.10. still, drei neue Kollektionen mit gemessener
Nachfrage — gps-tracker, futterautomaten, trinkbrunnen-katzen — fehlten). Ein Tageslauf darf aber nicht still
Kategorien verlieren: liefert Shopify eine halbe Kollektionsliste oder fallen viele Kollektionen unter 3 aktive,
wäre die Seite danach dünner und niemand merkt es. Darum wird VOR dem Schreiben die Linkzahl der LIVE-Seite
gelesen. Fällt die neue Zahl um mehr als RUECKGANG_MAX (5), schreibt der Lauf NICHT und meldet
«VERZEICHNIS: ⚠️ Rückgang n» (Aufseher-Zeile + dropship/_kategorien_verzeichnis_stand.json). Ist der Rückgang
gewollt (Saisonende), einmal von Hand: ERZWINGEN=1 python3 automation/kategorien_verzeichnis.py
Altwert: dropship/_kategorien_verzeichnis_alt.html (der Seitentext VOR dem letzten Schreiben);
Rückweg: python3 automation/kategorien_verzeichnis.py --zurueck
Unverändert → kein Schreibzugriff.

⚠️ STILLER TIMEOUT (gemessen 02.12.2026): Die Seite stand seit 21.11. auf 412 Links, der Lauf hätte 1'560 geschrieben, und die
Ampel «WAISEN-KOLLEKTIONEN» zählte 551. Der Aufseher gab dem Lauf 600 s; er braucht ~190 s bei ruhigem Shopify-Eimer und über
600 s, sobald Preislauf/Importer den Eimer leerhalten (eimer_etikette.nachlauf wartet dann nach jeder Antwort). `timeout`
beendet still, der Aufseher druckte trotzdem FERTIG. Seither: 1800 s, Exit-Code wird gemeldet («VERZEICHNIS: ⚠️ Abbruch rc=…»).
Ein einfaches Hochsetzen des Zeitlimits hätte aber ungeprüft veröffentlicht, was in 1'560 Kandidaten steckt: 18 interne
Startseiten-Pools, die Mengenrabatt-Auswahlen, Shopifys «Home page», Rauch-Zubehör 18+ und Magnetarmbänder (Heilversprechen)
— darum gibt es `ist_intern()` (EINE Regel, auch für die Waisen-Messung in interne_links.py) — und 86 Titel, die 2–4× vorkamen
(«Sneaker» für Damen, Herren und Allgemein) — darum `eindeutig()`.
Selbsttest (ohne Shop): python3 automation/kategorien_verzeichnis.py --selbsttest
"""
import html, json, os, re, subprocess, sys, time, urllib.parse

try:  # Eimer-Etikette (Regel «helfer-ohne-eimer»): nach jeder Antwort den throttleStatus lesen
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from eimer_etikette import nachlauf
except Exception:  # pragma: no cover
    def nachlauf(d):
        return 0

SHOP = "au3j0y-hq.myshopify.com"
try:
    TOK = open("/tmp/cj_shop_token.txt").read().strip()
except OSError:
    TOK = ""          # der Selbsttest läuft ohne Shop; main() bricht ohne Token ab
QUELLE = os.environ.get("QUELLE", "/tmp/kollektionen.json")
HANDLE = "alle-kategorien"
DRY = os.environ.get("DRY") == "1"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAND = os.path.join(REPO, "dropship", "_kategorien_verzeichnis_stand.json")
ALT = os.path.join(REPO, "dropship", "_kategorien_verzeichnis_alt.html")
RUECKGANG_MAX = int(os.environ.get("RUECKGANG_MAX", "5"))
ERZWINGEN = os.environ.get("ERZWINGEN") == "1"
VLINK_RE = re.compile(r'href="/collections/([^"#?]+)"')

# Interne Kuratier-Hilfen, keine Kundenkategorien.
RAUS = {"home-page", "hero-favoriten", "im-video-vorgestellt", "frauen-favoriten",
        "bestseller-lieblinge", "highlights-schmuck-mode",
        # 02.12.2026, am Voll-Lauf gemessen (alle in Shopify veröffentlicht, keine Kundenkategorie):
        "frontpage",                   # Shopifys Standard-Kollektion «Home page» = Startseiten-Auswahl (16 Produkte)
        "bestseller-premium-heroes",   # handgepflegte Hero-Auswahl (10); die Kundenkategorie «Bestseller» ist bestseller-shop
        # nicht bewerben (Klasse google_sperrliste.py): Rauch-/Kifferzubehör 18+, Kupfer-/Magnetarmbänder (Heilversprechen-Klasse)
        "smoke-zubehoer", "raucherzubehoer", "kupfer-magnetarmbaender"}
RAUS_MUSTER = re.compile(r"getaggt|\(intern\)|^test", re.I)
# Hilfs-Kollektionen nach Handle: die 18 Pools der Startseiten-Rotation («startseite-pool-<endung>», wechseln alle 4 h) und die
# Rabatt-Auswahlen der Mengenrabatt-Regel («mengenrabatt-ab-2-stueck», -3-). Ein künftiges «…-ab-5-stueck» ist damit gleich erfasst.
RAUS_HANDLE_MUSTER = re.compile(r"^(?:startseite-pool|mengenrabatt)-")


def ist_intern(handle, titel):
    """EINE Regel für das Verzeichnis UND die Waisen-Messung (interne_links.py --waisen): kein Kundensortiment → nie verlinken,
    nie als «fehlender Link» zählen."""
    return (handle in RAUS or bool(RAUS_MUSTER.search(titel or ""))
            or bool(RAUS_HANDLE_MUSTER.search(handle or "")))

# Reihenfolge zählt: das ERSTE passende Gebiet gewinnt. Deshalb stehen enge Begriffe oben
# (Kostüm vor Damen-Mode, sonst landet «Damenkostüme» in der Mode).
# Reihenfolge zählt: das ERSTE passende Gebiet gewinnt. Der Probelauf hat drei Fehlgriffe
# gezeigt, die alle aus der Reihenfolge kamen — sie ist deshalb bewusst gesetzt:
#   · «Herren-Pullover & Strick» landete unter DAMENMODE, weil dort `strick` steht.
#     → Herrenmode kommt VOR Damenmode.
#   · «Garten-Werkzeug & Pflege» landete unter BEAUTY, weil dort `pflege` steht.
#     → Garten und Auto kommen VOR Beauty.
#   · «Leinen, Geschirre & Tierkleidung» landete unter WOHNEN, weil dort `geschirr` steht.
#     → Haustiere kommt VOR Wohnen.
# ⚠️ Und zwei Muster-Fallen, beide hier schon einmal teuer bezahlt:
#   · `led` steckt in «**Led**er & Accessoires» — dieselbe Falle wie «IPL» in «L-IPL-iner».
#     Kurze Abkürzungen brauchen eine Grenze: `led-` / `\bled\b`.
#     Zwei weitere im zweiten Probelauf: `ski` steckt in «**Ski**ncare» (Hautpflege
#     landete im Sport) und `auto` in «**Auto**matik» (Chronographen landeten beim
#     Auto-Zubehör). Drei Substring-Fallen in EINER Datei — bei kurzen Wörtern ist
#     die Wortgrenze die Regel, nicht die Ausnahme.
#   · Der Umlaut-Plural frisst den Treffer: «Armbänder» passt NICHT auf `armband`,
#     «Rucksäcke» nicht auf `rucksack`. Beide Formen gehören ins Muster.
GEBIETE = [
    ("🎭 Kostüme & Fasnacht",  r"kost[üu]m|fasnacht|halloween|per[üu]cke|verkleid|"
                               r"trachten|^masken$"),
    ("🎁 Geschenke & Anlässe", r"geschenk|mitbringsel|hochzeit|weihnacht|christmas|advent|"
                               r"muttertag|vatertag|valentin|abschluss|berufseinstieg"),
    ("🐾 Haustiere",           r"haustier|hunde|hund\b|katze|napf|näpfe|pet\b|aquari|nager|"
                               r"vogel|tierkleidung|tierspielzeug|leinen, geschirre|"
                               r"halsb|(?<!& )\bleinen?\b|lederleine|doppelleine|kratz|futterautomat|"
                               r"futterspender|kleintier|trinkbrunnen|schutzkragen|halskrause"),
    ("🏋️ Sport & Fitness",     r"sport|fitness|yoga|pilates|home-gym|lauf-|fussball|fanshop|"
                               r"fanartikel|velo|radsport|\bski\b|snowboard|wandern|trekking|"
                               r"spring-?seil|hantel|kettlebell|bauchtrainer|bauchroller|liegest[üu]tz|"
                               r"klimmz|widerstandsb|expander|faszien|massagepistole|balance board|"
                               r"gymnastik|tischtennis|badminton|golf & billard|taillentrainer|hula|"
                               r"trainingsger|wanderst[öo]cke|\bhelme?\b|mountainbike|scooter|schwimm|"
                               r"\bbadi\b|recovery"),
    ("🌿 Garten & Outdoor",    r"garten|balkon|camping|outdoor|grill|bbq|pool|strand|angeln|"
                               r"solar|pflanzgef|blument[öo]pfe|zelte|schlafs[aä]ck|picknick|"
                               r"wasserspass|h[äa]ngematte|draussen|regen- & sonnenschirme|fliegengitter|"
                               r"sch[äa]dlingsabwehr|insektenfallen|vertreiber"),
    ("🚗 Auto & Werkzeug",     r"\bauto\b|auto-|autos|kfz|werkzeug|maschinen|bohren|"
                               r"s[äa]gen|schrauben|handwerk|"
                               r"lenkrad|waschpistole|karosserie|schaltkn|autow|innenreinigung|"
                               r"hochdruckreiniger|elektro-installation|renovier|sanit[äa]r|abfluss|"
                               r"rohre, ventile|kleber, klebeb|t[üu]rklingel|safes|armlehnen|diebstahlschutz|"
                               r"reifen, luftpumpen|r[üu]cksitzorganizer|schleifen & trennen"),
    ("👔 Herrenmode",          r"^herren|grooming|bart"),
    ("👗 Damenmode",           r"^damen|^für sie|kleider|blusen|r[öo]cke|jumpsuit|bademode|"
                               r"abend-look|loungewear|shapewear|strick|dessous"),
    ("👕 Mode & Bekleidung",   r"t-shirt|\btops\b|jeans|denim|westen|gilets|hoodie|"
                               r"pullover|hosen|hemden|jacken|bekleidung|unterw|socken|"
                               r"nachtw|pyjama|"
                               r"shorts|poloshirt|langarm|kurzarm|\bshirts?\b|sweatshirt|leggings|m[äa]ntel|"
                               r"trenchcoat|cardigan|anz[üu]ge|sakko|blazer|(?:spitzen|tank|tr[äa]ger)tops?\b|"
                               r"camisole|oversize|\bcapes?\b|poncho|bikini|badeanzug|tankini|umstandsmode|"
                               r"henley|half-zip|v-ausschnitt|^(?:straight|slim|loose|bootcut|ripped|destroyed)\b|"
                               r"zweiteiler|sets mit (?:hose|rock)|familien-looks|partner & paare|partnerlook|"
                               r"office-look"),
    ("☀️ Saison",              r"sommer|winter|herbst|fr[üu]hling|saison|k[äa]lte|"
                               r"1\.?\s*august|schweizer edition|schweiz edition|summer 2026"),
    ("👟 Schuhe",              r"schuh|sneaker|ballerina|heels|pumps|sandale|loafer|"
                               r"stiefel|boots|slipper|"
                               r"pantoletten|clogs|blockabsatz|\bflats\b|derby & oxford|mary janes|"
                               r"keilabsatz|flip-flops"),
    ("👜 Taschen & Accessoires", r"tasche|rucks[aä]ck|geldb|portemonnaie|wallet|g[üu]rtel|"
                                 r"caps|h[üu]te|kopfbedeckung|schals|m[üu]tzen|stirnband|"
                                 r"handschuh|sonnenbrille|brillen|kleinleder|leder & access|"
                                 r"crossbody|kartenetui|kartenhalter|kulturbeutel|reisegep[äa]ck|kopft[üu]cher"),
    ("💎 Schmuck & Uhren",     r"schmuck|uhren|uhr\b|armb[aä]nd|halskette|ohrring|ringe|"
                               r"anh[äa]nger|chronograph|piercing|moissanit|"
                               r"ohrstecker|creolen|ohrclips|ear cuffs?|perlenkette|(?<!lichter)ketten\b|"
                               r"broschen|armreif|zirkonia|choker|leder mit edelstahl|^edelstahl mit|"
                               r"^herz aus edelstahl|^vintage aus edelstahl|blumen & schmetterlinge mit perlen"),
    ("💄 Beauty & Pflege",     r"beauty|pflege|haar|nagel|n[äa]gel|manik|make|kosmetik|parfum|"
                               r"duft|d[üu]fte|skincare|ipl|gesichts|rasur|zahn|self.?care|wellness|"
                               r"\bspa\b|gesundheit|"
                               r"foundation|concealer|rouge|bronzer|highlighter|lippenstift|lipgloss|lip glaze|"
                               r"eyeliner|mascara|wimpern|lashes|lidschatten|\bpuder\b|fixierspray|cremes|lotionen|"
                               r"\bseren\b|essenzen|porenreiniger|mitesser|gl[äa]tteisen|locken|curler|f[öo]hne|"
                               r"augenbrauen|schminkspiegel|selbstbr[äa]uner|rizin|\bems|mikrostrom|augenmassage|"
                               r"vegan & cruelty|schlafmasken?|haltungsgurte|bandagen|gelenkst[üu]tzen|"
                               r"komfort im alter|gehhilfen"),
    ("🎮 Gaming",              r"gaming|controller|gamepad|konsole|handheld|xbox|"
                               r"playstation|nintendo"),
    ("📱 Technik & Elektronik", r"elektronik|technik|handy|smartphone|tablet|laptop|computer|"
                                r"kabel|adapter|ladeger|powerbank|kopfh[öo]rer|audio|"
                                r"lautsprecher|kamera|drohne|beamer|heimkino|smartwatch|"
                                r"wearable|gadget|hightech|halterung|magsafe|foto & video|"
                                r"3d-druck|3d-filament|3d-drucker|homeoffice|vr, ai|"
                                r"tastatur|mikrofon|\busb\b|speicher|festplatte|\bssd\b|\bm\.2|\blader\b|ladestation|"
                                r"netzteil|ladepads|\bmah\b|\bgps\b|selfie|gimbal|stativ|netzwerk|wlan|fernbedienung|"
                                r"\bradios?\b|mp3|akkus?\b|batterien|panzerglas|displayschutz|\bdji\b|mavic|smart ring|"
                                r"smart-home|alarm, sensoren|\bhubs\b|docking|kartenleser|mauspads?|headsets?\b|in-ear|"
                                r"ger[äa]uschunterdr|\bbluetooth\b|\b4k\b|herzfrequenz|farbdisplay|anruffunktion|"
                                r"apple watch|funkger[äa]te|\bpc\b|erweiterungskarten"),
    ("🎨 Hobby & Kreatives",   r"malen nach zahlen|diamond painting|stoffe|meterware|bastelsets|diy-kits|\bstick-|"
                               r"h[äa]kel|kreuzstich|stickerei|\bgarn\b|n[äa]hsets|handarbeit|zeichenbedarf|"
                               r"notizb[üu]cher|journaling|kalender & planer|instrument|gitarre|ukulele|trommel|"
                               r"kalimba|epoxid|\bharz\b|^sticker & aufkleber|b[äa]nder, borten|stifte, pinsel|"
                               r"\bmnz\b|farben, pinsel"),
    ("✏️ Selbst gestalten",    r"selbst gestalten|^personalisiert|gravur"),
    ("🏠 Wohnen & Küche",      r"wohn|deko|kissen|textil|k[üu]che|kochen|backen|geschirr|"
                               r"gl[äa]ser|aufbewahrung|ordnung|badezimmer|beleuchtung|lampe|"
                               r"leuchte|led-|\bled\b|kerzen|aroma|diffuser|haushalt|"
                               r"heizdecke|kaffee|cocktail|shaker|m[öo]bel|teppich|vasen|pfannen|"
                               r"t[öo]pfe|w[äa]rme & komfort|"
                               r"vorh[äa]nge|gardinen|kochl[öo]ffel|backform|gem[üu]seschneider|mixer|entsafter|"
                               r"vorratsdosen|besteck|servierplatten|sch[äa]len & sch|\bteller\b|bettw[äa]sche|"
                               r"\bdecken\b|plaids|handt[üu]cher|handtuchhalter|duschk|armaturen|wasserh[äa]hne|"
                               r"m[üu]lleimer|w[äa]schek|putzen|staubsauger|saugroboter|wasserkocher|fritteusen|"
                               r"reiskocher|\bwoks?\b|eisw[üu]rfel|silikonformen|\bsiebe\b|\bwaagen\b|k[öo]rbe|"
                               r"schubladenboxen|schrank-organizer|garderobenhalter|etageren|tischdecken|"
                               r"keramik & porzellan|memory-schaum|ventilatoren|luftreiniger|luftbefeuchter|wecker|"
                               r"\btassen\b|trinkflaschen|thermos|isolierbecher|lunchbox|bento|bilderrahmen|"
                               r"wandtattoos|poster|leinwandbilder|wandbilder|regale|schneidebretter|m[üu]hlen|"
                               r"messbecher|[öo]l- & essigspender|antihaft|giessformen|seifenspender|kunstblumen|"
                               r"partyzubeh[öo]r|\bwein|barware|\bbar\b|barzubeh|kochutensil|entkerner|zangen, wender|"
                               r"silikon-sets|\bschneiden\b|messersch[äa]rfer|thermobecher|trinkbecher|\bbecher\b|"
                               r"reinigung|reiniger|desinfektion|b[üu]geln|figuren & skulpturen|wasserfilter|"
                               r"nachtlicht|ambiente|mopps|\bbesen\b|\bhaken\b"),
    ("🧸 Kinder & Baby",       r"kinder|baby|kleinkind|spielzeug|pl[üu]sch|kuscheltier|schul|"
                               r"basteln|kneten|bruder|rc-|ferngesteuert|modellauto|lernspiel|"
                               r"strampler|puzzle|baustein|klemmbaust|bauklötze|modellbau|puppen|spielfiguren|"
                               r"miniaturwelten|rollenspiel|gesellschafts-|geschicklichkeit|panzer, milit|"
                               r"gel[äa]ndewagen|fahrzeuge & rc|fahrzeugbaus|stillen, flaschen|beikost|baden, wickeln"),
    ("💼 Büro & Schreibwaren", r"b[üu]ro|home.?office|schreibwaren|desk|papeterie"),
    ("⚡ Neu, Trends & Angebote", r"^neu|neuheit|trend|hype|bestseller|topseller|angebot|deal|"
                                  r"sale\b|blitz|lager|express|schnell geliefert|premium|"
                                  r"viral|impulse|unter chf|gerade auf instagram|aus allen welten|bestbewertet"),
]
UEBRIG = "🔎 Weitere Kategorien"


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}})
    for i in range(8):
        r = subprocess.run(["curl", "-s", "--max-time", "60",
                            f"https://{SHOP}/admin/api/2026-01/graphql.json",
                            "-H", "X-Shopify-Access-Token: " + TOK,
                            "-H", "Content-Type: application/json", "--data-binary", "@-"],
                           input=p, capture_output=True, text=True)  # 01.12.2026: Nutzlast per stdin («Argument list too long»)
        try:
            d = json.loads(r.stdout)
            nachlauf(d)
            if d.get("data"):
                return d
            if "THROTTL" in json.dumps(d.get("errors") or "").upper():
                time.sleep(4 + i * 3); continue
            if d.get("errors"):
                print("  GraphQL-Fehler:", json.dumps(d["errors"])[:180]); return None
        except Exception:
            pass
        time.sleep(3 + i * 2)
    return None


def entdoppeln(koll):
    """Entfernt Doppelgänger: gleiche Produktzahl UND ein Titel ist Präfix des anderen."""
    nach_zahl = {}
    for k in koll:
        nach_zahl.setdefault(k[2], []).append(k)
    weg = set()
    for gruppe in nach_zahl.values():
        if len(gruppe) < 2:
            continue
        for a in gruppe:
            for b in gruppe:
                if a is b or a[0] in weg or b[0] in weg:
                    continue
                ta, tb = a[1].lower(), b[1].lower()
                # Der KÜRZERE Titel fliegt raus — «Camping & Outdoor» sagt mehr als «Camping».
                if len(ta) < len(tb) and tb.startswith(ta):
                    weg.add(a[0])
    return [k for k in koll if k[0] not in weg], weg


# --- Gleiche Titel unterscheidbar machen (02.12.2026) -----------------------------------------------------------------------
# GEMESSEN am Voll-Lauf (1'560 Kandidaten): 86 Titel kamen 2–4× vor, 179 Einträge — «Sneaker» für Damen, Herren und «alle»,
# «Hoodies», «Gürtel», «Holz & Bambus» (viermal, vier verschiedene Küchen-Unterkategorien). Eine Verzeichnisseite mit drei
# gleich beschrifteten Links ist ein Rätsel. Der Zusatz kommt AUS DEM HANDLE (nie geraten): erst Geschlecht/Alter («(Damen)»,
# «(Kinder & Baby)»), reicht das nicht, die Handle-Wörter, die den Geschwistern fehlen («Kurzarm (Herren, Poloshirts)»), und wo
# auch das nichts unterscheidet (der Handle sagt nichts, was der Titel nicht schon sagt: «besteck» / «besteck-essstaebchen»,
# beide «Besteck & Essstäbchen»), bleibt die grösste Kollektion stehen — die anderen sind dieselbe Seite unter zweiter Adresse.
GESCHLECHT = {"damen": "Damen", "herren": "Herren", "kinder": "Kinder", "baby": "Baby"}
# Handle-Wörter ohne Aussage (Präfix «sub-» der Alt-Kollektionen, Füllwörter): sie unterscheiden nichts.
ZUSATZ_STOP = {"sub", "alle", "tier", "shop", "und", "mit", "fuer", "der", "die", "das", "von"}
# Handles sind ASCII («kopfhoerer»). Eine Schreibweise mit ae/oe/ue wird NIE geraten — «Poesie» und «Kopfhörer» sehen gleich aus;
# bekannte Fälle stehen hier, alles andere fällt auf «zusammenlegen» zurück.
SCHREIBUNG = {"kopfhoerer": "Kopfhörer", "t shirts": "T-Shirts", "t shirt": "T-Shirt"}
_SCHREIB = sorted(((tuple(k.split()), v) for k, v in SCHREIBUNG.items()), key=lambda x: -len(x[0]))


def _fuss(s):
    """Kleinschreibung ohne Umlaute — Handles sind ASCII, Titel nicht."""
    s = (s or "").casefold()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        s = s.replace(a, b)
    return s


def _titelschluessel(titel):
    return re.sub(r"\s+", " ", _fuss(titel)).strip()


def _gedeckt(wort, titelwoerter):
    """Sagt der Titel das Handle-Wort schon? Auch als Teil eines Titelworts («regale» in «wandregale», «hoodie» in «hoodies»,
    «magnet» in «magnetisch»); Teile unter 4 Buchstaben zählen nur als ganzes Wort."""
    if wort in titelwoerter:
        return True
    return len(wort) >= 4 and any(wort in w or (len(w) >= 4 and w in wort) for w in titelwoerter)


def _zusatz_teile(handle, titel):
    """(kopf, rest): kopf = führende Geschlechts-/Altersteile des Handles («damen», «kinder-baby»), rest = die übrigen
    Handle-Wörter, die der Titel noch nicht sagt."""
    teile = [t for t in (handle or "").split("-") if t]
    kopf = []
    while teile and teile[0] in GESCHLECHT:
        kopf.append(GESCHLECHT[teile.pop(0)])
    woerter = set(re.findall(r"[a-z0-9]+", _fuss(titel)))
    return kopf, [t for t in teile if t not in ZUSATZ_STOP and not _gedeckt(t, woerter)]


def _etikett(woerter):
    """Anzeigetext aus Handle-Wörtern, oder None, wenn die Schreibweise nicht sicher ist (ae/oe/ue ausserhalb von SCHREIBUNG)."""
    aus, i = [], 0
    while i < len(woerter):
        for k, v in _SCHREIB:
            if tuple(woerter[i:i + len(k)]) == k:
                aus.append(v)
                i += len(k)
                break
        else:
            if re.search(r"ae|oe|ue", woerter[i]):
                return None
            aus.append(woerter[i].capitalize())
            i += 1
    return " ".join(aus)


def eindeutig(koll):
    """[[handle, titel, anzahl, …], …] → (Liste mit eindeutigen Titeln, zusammengelegte Handles, {handle: (alt, neu)}).
    Rein, ohne Shop. Die grösste Kollektion (Anzahl, dann kürzerer Handle, dann Alphabet) bleibt, wenn nichts unterscheidet."""
    koll = [list(k) for k in koll]
    neu = {k[0]: k[1] for k in koll}
    weg = set()

    def beste(gruppe):
        return min(gruppe, key=lambda k: (-k[2], len(k[0]), k[0]))

    nach_titel = {}
    for k in koll:
        nach_titel.setdefault(_titelschluessel(k[1]), []).append(k)
    for gruppe in nach_titel.values():
        if len(gruppe) < 2:
            continue
        teile = {k[0]: _zusatz_teile(k[0], k[1]) for k in gruppe}
        for k in gruppe:                                    # Stufe 1: Geschlecht/Alter aus dem Handle
            if teile[k[0]][0]:
                neu[k[0]] = f"{k[1]} ({' & '.join(teile[k[0]][0])})"
        eimer = {}
        for k in gruppe:
            eimer.setdefault(_titelschluessel(neu[k[0]]), []).append(k)
        for mitglieder in eimer.values():
            if len(mitglieder) < 2:
                continue
            reste = {k[0]: teile[k[0]][1] for k in mitglieder}   # Stufe 2: Handle-Wörter, die den Geschwistern fehlen
            gemeinsam = set.intersection(*[set(r) for r in reste.values()])
            etiketten = {}
            for k in mitglieder:
                d = [t for t in reste[k[0]] if t not in gemeinsam]
                etiketten[k[0]] = _etikett(d) if d else ""
            if None not in etiketten.values() and len(set(etiketten.values())) == len(etiketten):   # höchstens EIN leeres Etikett
                for k in mitglieder:
                    if etiketten[k[0]]:
                        zus = ", ".join(([" & ".join(teile[k[0]][0])] if teile[k[0]][0] else []) + [etiketten[k[0]]])
                        neu[k[0]] = f"{k[1]} ({zus})"
            else:                                           # Stufe 3: nichts unterscheidet → die grösste bleibt
                b = beste(mitglieder)
                weg.update(k[0] for k in mitglieder if k is not b)
    while True:                                             # Stufe 4: auch mit FREMDEN Titeln darf nichts doppelt stehen
        gesehen = {}
        for k in koll:
            if k[0] not in weg:
                gesehen.setdefault(_titelschluessel(neu[k[0]]), []).append(k)
        doppelt = [g for g in gesehen.values() if len(g) > 1]
        if not doppelt:
            break
        for g in doppelt:
            b = beste(g)
            weg.update(k[0] for k in g if k is not b)
    ergebnis = [[k[0], neu[k[0]]] + k[2:] for k in koll if k[0] not in weg]
    return ergebnis, weg, {k[0]: (k[1], neu[k[0]]) for k in koll if k[0] not in weg and neu[k[0]] != k[1]}


def _erstes_handle_wort(handle):
    """Das Oberthema steht im Handle vorn («herren-t-shirts-kurzarm», «tier-halsbaender», «mnz-tiere»); Alt-Präfixe («sub-», «sg-»,
    «ft-») zählen nicht. Umlaute zurückgesetzt, damit «vorhaenge» das Muster «vorh[äa]nge» trifft."""
    toks = [t for t in (handle or "").split("-") if t]
    while toks and toks[0] in ("sub", "sg", "ft", "alle"):
        toks.pop(0)
    wort = toks[0] if toks else ""
    for a, b in (("ae", "ä"), ("oe", "ö"), ("ue", "ü")):
        wort = wort.replace(a, b)
    return wort


def gebiet(titel, handle=None):
    """Gebiet aus dem Titel. Ohne Treffer (445 von 1'525 Einträgen am 02.12.: «Straight», «Mit GPS», «Edelstahl mit Leder» — Unterkategorien,
    deren Titel das Oberthema nicht nennt) entscheidet das ERSTE Handle-Wort, nur am Wortanfang: «kochutensilien» enthält «hute»,
    das Taschen-Muster «h[üu]te» träfe mitten im Wort."""
    t = titel.lower()
    for name, muster in GEBIETE:
        if re.search(muster, t):
            return name
    wort = _erstes_handle_wort(handle)
    if wort:
        for name, muster in GEBIETE:
            if re.search(r"\b(?:" + muster + ")", wort):
                return name
    return UEBRIG


def gruppieren(koll, orig):
    """[[handle, anzeigetitel, anzahl, …]] → [(Gebiet, [(titel, handle, anzahl), …])]. Eingeordnet wird nach dem URSPRÜNGLICHEN
    Titel (orig[handle]): «(Herren, T-Shirts)» ist ein Etikett, kein Inhalt — sonst landete der eine Geschwister-Eintrag wegen
    des Zusatzes in einem anderen Gebiet als der andere. Innerhalb des Gebiets: viele Produkte zuerst, bei Gleichstand nach
    Handle (derselbe Stand ergibt denselben Seitentext, sonst schriebe der Tageslauf wegen vertauschter Zeilen)."""
    def sortiert(eintraege):
        return sorted(eintraege, key=lambda x: (-x[2], x[1]))

    gruppen = {}
    for k in koll:
        gruppen.setdefault(gebiet(orig.get(k[0], k[1]), k[0]), []).append((k[1], k[0], k[2]))
    reihen = [(name, sortiert(gruppen[name])) for name, _ in GEBIETE if name in gruppen]
    if UEBRIG in gruppen:
        reihen.append((UEBRIG, sortiert(gruppen[UEBRIG])))
    return reihen


def quelle_bauen():
    """Baut /tmp/kollektionen.json live neu — die Datei ist ein Wipe-Opfer (31.08.):
    ohne diesen Rueckfall stirbt der Lauf an FileNotFoundError und das Verzeichnis
    veraltet still. Format: [handle, titel, productsCount, None]."""
    aus, cur = [], None
    while True:
        d = gql('query($c:String){collections(first:100,after:$c){pageInfo{hasNextPage endCursor}'
                ' nodes{id handle title productsCount{count}'
                ' p:publishedOnPublication(publicationId:"gid://shopify/Publication/301970915713")}}}',
                {"c": cur})
        pg = (d.get("data") or {}).get("collections")
        if not pg:
            raise SystemExit("Quelle nicht baubar — Shopify blieb stumm (KEIN leeres Verzeichnis schreiben)")
        for n in pg["nodes"]:
            if n["p"]:
                aus.append([n["handle"], n["title"], n["productsCount"]["count"],
                            n["id"].split("/")[-1]])
        if not pg["pageInfo"]["hasNextPage"]:
            break
        cur = pg["pageInfo"]["endCursor"]
    json.dump(aus, open(QUELLE, "w"))
    return aus


MINDEST_AKTIV = int(os.environ.get("MINDEST_AKTIV", "3"))


def aktive_filtern(koll):
    """Verlinkt nur, was fuer Kundinnen wirklich etwas hergibt.

    ⚠️ `productsCount` zaehlt ENTWUERFE MIT — «Angebote & Deals» meldet 351 und hat
    GENAU EIN aktives Produkt (die konstruierten Streichpreise wurden am 24.08.
    entfernt, die Smart-Regel IS_PRICE_REDUCED findet seither fast nichts). Eine
    Kachel oder ein Verzeichniseintrag auf so eine Kollektion ist eine Sackgasse
    mit Beschriftung. Gezaehlt wird deshalb mit `status:active` je Kollektion,
    gebuendelt ueber Aliase (20 je Anfrage, ~1 Punkt pro Zaehler).
    Die Kollektion bleibt veroeffentlicht — sie heilt sich selbst, sobald es
    wieder Ware gibt; falsch waere nur, sie zu BEWERBEN.
    """
    mit_id = [k for k in koll if len(k) > 3 and k[3]]
    if not mit_id:
        return koll, []
    aktiv = {}
    for i in range(0, len(mit_id), 20):
        teil = mit_id[i:i + 20]
        felder = " ".join(
            f'a{j}: productsCount(query: "collection_id:{k[3]} AND status:active"){{count}}'
            for j, k in enumerate(teil))
        d = None
        for runde in range(3):
            d = gql("query{" + felder + "}")
            if d is not None:
                break
            print(f"  ⚠️ Aktiv-Zählung {i // 20 + 1}: keine Antwort (Runde {runde + 1}/3) — warte {20 * (runde + 1)} s", flush=True)
            time.sleep(20 * (runde + 1))
        if d is None:
            # 02.12.2026: früher AttributeError (None.get) → Traceback + rc=1. gql() liefert nach 8 Versuchen None (Drossel/5xx unter der
            # Eimer-Konkurrenz von Preislauf/Importern). Eine halb gezählte Liste brächte Sackgassen-Kacheln auf die öffentliche Seite →
            # lieber gar nicht schreiben und klar melden; der Nachholer des Aufsehers versucht es in der nächsten Stunde erneut.
            print("VERZEICHNIS: ⚠️ Lesefehler — Aktiv-Zählung nicht lesbar (Drossel?), Seite NICHT aktualisiert", flush=True)
            sys.exit(3)
        dat = d.get("data") or {}
        if not dat:
            return koll, []          # stumme Antwort ist kein Befund → nichts wegwerfen
        for j, k in enumerate(teil):
            v = dat.get(f"a{j}")
            if v is not None:
                aktiv[k[0]] = v["count"]
    behalten = [k for k in koll if aktiv.get(k[0], MINDEST_AKTIV) >= MINDEST_AKTIV]
    duenn = [(k[0], k[1], aktiv[k[0]]) for k in koll
             if k[0] in aktiv and aktiv[k[0]] < MINDEST_AKTIV]
    return behalten, duenn


def anker(name):
    """«🏋️ Sport & Fitness» → «g-sport-fitness»: Sprungmarke eines Gebiets (ASCII, ohne Emoji — Shopify-Seitentexte tragen id-Attribute)."""
    return "g-" + re.sub(r"[^a-z0-9]+", "-", _fuss(name)).strip("-")


def seite_bauen(reihen, anzahl):
    """Seitentext der Verzeichnisseite. Oben eine Sprungleiste zu den Gebieten (die Seite hat über 1'500 Links in gut 20 Gebieten;
    ohne Leiste scrollt man sich zu Tode). Die Sprungmarken sind «#…»-Links, keine Kollektionslinks: `verzeichnis_links()` zählt sie nicht."""
    leiste = " ".join(f'<a href="#{anker(n)}">{html.escape(n, quote=False)}</a>' for n, _ in reihen)
    teile = ['<div class="lux-kat">',
             '<p class="lux-kat-lead">Der ganze Shop auf einen Blick — '
             f'{anzahl} Kategorien. Was du suchst, ist meist zwei Klicks entfernt.</p>',
             f'<nav class="lux-kat-nav" aria-label="Gebiete">{leiste}</nav>']
    for name, eintraege in reihen:
        teile.append(f'<h2 class="lux-kat-h" id="{anker(name)}">{html.escape(name, quote=False)}</h2><ul class="lux-kat-l">')
        for t, h, _ in eintraege:
            # Emoji-Handles prozent-kodiert (so stand die Live-Seite am 13.10. — ein roher Emoji-Pfad ist kein gültiger URL-Pfad)
            teile.append(f'<li><a href="/collections/{urllib.parse.quote(h, safe="-_.")}">{html.escape(t, quote=False)}</a></li>')
        teile.append('</ul>')
    teile.append('</div>')
    teile.append(
        '<style>'
        '.lux-kat-lead{font-size:1.05rem;opacity:.85;margin:0 0 1.2rem}'
        '.lux-kat-nav{display:flex;flex-wrap:wrap;gap:.45rem .6rem;margin:0 0 1.6rem}'
        '.lux-kat-nav a{text-decoration:none;padding:.3rem .8rem;border:1px solid rgba(128,128,128,.35);'
        'border-radius:999px;font-size:.92rem;line-height:1.3}'
        '.lux-kat-nav a:hover{text-decoration:underline}'
        '.lux-kat-h{margin:2.2rem 0 .8rem;font-size:1.25rem;border-bottom:1px solid rgba(128,128,128,.25);'
        'padding-bottom:.4rem;scroll-margin-top:5rem}'
        '.lux-kat-l{list-style:none;padding:0;margin:0;display:grid;gap:.35rem .9rem;'
        'grid-template-columns:repeat(auto-fill,minmax(230px,1fr))}'
        '.lux-kat-l a{text-decoration:none;display:block;padding:.3rem 0;line-height:1.35}'
        '.lux-kat-l a:hover{text-decoration:underline}'
        '</style>')
    return "\n".join(teile)


def main():
    # ⚠️ Die Quelle wird bei JEDEM Lauf live neu gebaut. Bis 03.09. galt
    # «nur bauen, wenn die Datei fehlt» — /tmp ueberlebt aber Container-Neustarts,
    # und der Cache stand drei Tage still: der Lauf meldete taeglich «aktualisiert»
    # und schrieb dabei den Stand vom 31.08. zurueck (16 neue Kategorien fehlten).
    # Ein Cache ohne Verfallsdatum ist ein Zeugnis ueber die Vergangenheit.
    # Nur ein ausdruecklich per Env gesetzter QUELLE-Pfad wird noch gelesen.
    if not TOK:
        raise SystemExit("Kein Shop-Token (/tmp/cj_shop_token.txt) — Lauf abgebrochen, Seite NICHT angefasst")
    t0 = time.time()
    if os.environ.get("QUELLE"):
        if not os.path.exists(QUELLE):
            quelle_bauen()
    else:
        quelle_bauen()
    alle = json.load(open(QUELLE))
    print(f"  Quelle: {len(alle)} veröffentlichte Kollektionen ({time.time() - t0:.0f} s)")
    koll = [k for k in alle if not ist_intern(k[0], k[1])]
    intern = len(alle) - len(koll)
    koll, weg = entdoppeln(koll)
    print(f"{len(koll)} Kategorien · {len(weg)} Doppelgänger zusammengelegt · {intern} interne ausgelassen")
    t1 = time.time()
    koll, duenn = aktive_filtern(koll)
    print(f"  Aktive gezählt ({time.time() - t1:.0f} s)")
    if duenn:
        print(f"⚠️ {len(duenn)} ohne kaufbare Ware — NICHT verlinkt: "
              + ", ".join(f"{t} ({n})" for _, t, n in duenn[:12]))
    orig = {k[0]: k[1] for k in koll}
    koll, gleichnamig, umbenannt = eindeutig(koll)
    print(f"{len(koll)} Einträge · {len(umbenannt)} Titel mit Zusatz eindeutig gemacht · "
          f"{len(gleichnamig)} gleichnamige zusammengelegt"
          + (f" ({', '.join(sorted(gleichnamig)[:12])}{' …' if len(gleichnamig) > 12 else ''})" if gleichnamig else ""))
    reihen = gruppieren(koll, orig)

    for name, eintraege in ([] if os.environ.get("AUFSEHER") == "1" else reihen):   # Aufseher-Log: nur Ergebniszeilen
        print(f"\n{name}  ({len(eintraege)})")
        print("   " + " · ".join(t for t, _, _ in eintraege[:14])
              + (" …" if len(eintraege) > 14 else ""))

    body = seite_bauen(reihen, len(koll))

    # ⚠️ `pageByHandle` gibt es in 2024-10 nicht mehr ("Field doesn't exist on QueryRoot").
    # Gesucht wird über die Seitenliste mit Handle-Filter.
    vorhanden = seite_lesen()
    if vorhanden == "PAUSE":
        print("PAUSE (Shopify antwortet nicht) — Seite unveraendert")
        return
    titel = "Alle Kategorien — der ganze Shop auf einen Blick"
    alt_links = verzeichnis_links(vorhanden["body"]) if vorhanden else []
    neu_links = verzeichnis_links(body)
    weg = sorted(set(alt_links) - set(neu_links))
    dazu = sorted(set(neu_links) - set(alt_links))
    rueckgang = len(set(alt_links)) - len(set(neu_links))
    stand = {"stand": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "links_alt": len(set(alt_links)),
             "links_neu": len(set(neu_links)), "rueckgang": max(rueckgang, 0), "neu": dazu[:40], "weg": weg[:40]}
    if DRY:
        print(f"\n(DRY=1 — Seite nicht angefasst) VERZEICHNIS trocken: {len(set(neu_links))} Links (live {len(set(alt_links))}) · "
              f"neu {len(dazu)}: {', '.join(dazu)} · weg {len(weg)}: {', '.join(weg)} · "
              f"{'⚠️ Sperre würde greifen' if vorhanden and rueckgang > RUECKGANG_MAX else 'Sperre greift nicht'}")
        return
    if vorhanden and rueckgang > RUECKGANG_MAX and not ERZWINGEN:
        stand["geschrieben"] = False
        stand_schreiben(stand)
        print(f"VERZEICHNIS: ⚠️ Rückgang {rueckgang} ({len(set(alt_links))} → {len(set(neu_links))} Links) — NICHT geschrieben · "
              f"fehlen: {', '.join(weg[:12])}{' …' if len(weg) > 12 else ''} · gewollt? ERZWINGEN=1")
        print("Verzeichnis gesperrt — Lauf ohne Schreiben beendet")
        return
    if vorhanden and gleich(vorhanden["body"], body) and vorhanden["title"] == titel:
        stand["geschrieben"] = False
        stand_schreiben(stand)
        print(f"VERZEICHNIS: unverändert · {len(set(neu_links))} Links")
        print("Verzeichnis fertig")
        return
    if vorhanden:
        with open(ALT, "w", encoding="utf-8") as f:       # Altwert VOR dem Schreiben (Rückweg --zurueck)
            f.write(vorhanden["body"] or "")
        r = gql('mutation($id:ID!,$p:PageUpdateInput!){pageUpdate(id:$id,page:$p)'
                '{userErrors{message}}}',
                {"id": vorhanden["id"], "p": {"title": titel, "body": body}})
        art = "aktualisiert"
    else:
        r = gql('mutation($p:PageCreateInput!){pageCreate(page:$p){page{id handle}'
                'userErrors{message}}}',
                {"p": {"title": titel, "handle": HANDLE, "body": body,
                       "isPublished": True}})
        art = "angelegt"
    if r is None:
        print("PAUSE (Shopify antwortet nicht)"); return
    fehler = (list((r.get("data") or {}).values()) or [{}])[0].get("userErrors")
    if fehler:
        print("VERZEICHNIS: ⚠️ Schreibfehler", json.dumps(fehler, ensure_ascii=False)[:200]); return
    zurueck = seite_lesen()
    ok = isinstance(zurueck, dict) and gleich(zurueck["body"], body)
    stand["geschrieben"] = ok
    stand_schreiben(stand)
    print(f"Seite /pages/{HANDLE} {art} — {len(koll)} Kategorien verlinkt · zurückgelesen {'ok' if ok else 'ABWEICHUNG'}")
    print(f"VERZEICHNIS: {len(set(neu_links))} Links (vorher {len(set(alt_links))})"
          + (f" · neu: {', '.join(dazu[:10])}{' …' if len(dazu) > 10 else ''}" if dazu else "")
          + (f" · weg: {', '.join(weg[:10])}" if weg else "")
          + ("" if ok else " · ⚠️ Zurücklesen weicht ab"))
    print("Verzeichnis fertig")


def seite_lesen():
    """Die Verzeichnisseite live (id, title, body) · None = gibt es nicht · "PAUSE" = Shopify stumm."""
    d = gql('query($q:String!){pages(first:5,query:$q){nodes{id handle title body}}}',
            {"q": f"handle:{HANDLE}"})
    if d is None:
        return "PAUSE"
    treffer = [n for n in ((d.get("data") or {}).get("pages") or {}).get("nodes", [])
               if n["handle"] == HANDLE]
    return treffer[0] if treffer else None


def gleich(a, b):
    """Inhaltsgleich trotz Shopify-Umformung: Shopify setzt «&» als «&amp;» und bricht zwischen Tags um (gemessen
    13.10.: 229× &amp;, «</h2>\n<ul»). Verglichen wird ohne Leerraum zwischen Tags und mit aufgelösten Entitäten."""
    n = lambda s: re.sub(r">\s+<", "><", html.unescape(s or "")).strip()
    return n(a) == n(b)


def verzeichnis_links(body):
    """Kollektions-Handles, auf die der Seitentext verlinkt (Reihenfolge wie im Text), dekodiert — «%F0%9F%8E%81-…» und
    «🎁-…» sind derselbe Link."""
    return [urllib.parse.unquote(h) for h in VLINK_RE.findall(body or "")]


def stand_schreiben(stand):
    try:
        with open(STAND, "w", encoding="utf-8") as f:
            json.dump(stand, f, ensure_ascii=False, indent=1)
    except OSError as e:
        print("  Stand nicht schreibbar:", e)


def zurueck():
    """Rückweg: schreibt den Seitentext aus dropship/_kategorien_verzeichnis_alt.html zurück (liest live zurück)."""
    if not os.path.exists(ALT):
        print("kein Altwert", ALT); return
    alt = open(ALT, encoding="utf-8").read()
    v = seite_lesen()
    if not isinstance(v, dict):
        print("Seite nicht lesbar/vorhanden — nichts zurückgestellt"); return
    r = gql('mutation($id:ID!,$p:PageUpdateInput!){pageUpdate(id:$id,page:$p){userErrors{message}}}',
            {"id": v["id"], "p": {"body": alt}})
    z = seite_lesen()
    print("zurückgestellt" if isinstance(z, dict) and gleich(z["body"], alt) else f"FEHLER {json.dumps(r)[:200]}",
          f"· {len(set(verzeichnis_links(alt)))} Links")

def selbsttest():
    """Ohne Shop. Feste Zahlen, keine Konstante des geprüften Codes als Soll (Lehre 02.12.); danach Mutationsprobe: jede Änderung
    an einer Stelle des Codes muss mindestens einen Fall kippen."""
    import types
    quelle = open(os.path.abspath(__file__), encoding="utf-8").read()

    def faelle(m):
        f = []

        def titel(liste):
            return {k[0]: k[1] for k in liste}
        # A) interne Hilfs-Kollektionen — eine Regel für Verzeichnis und Waisen-Messung
        for h, t, soll in [("startseite-pool-schmuck", "Startseite Pool Schmuck", True),
                           ("startseite-pool-neuheiten", "Neuheiten-Pool", True),
                           ("mengenrabatt-ab-5-stueck", "Mengenrabatt: ab 5 Stück 20 %", True),
                           ("frontpage", "Home page", True), ("bestseller-premium-heroes", "Bestseller", True),
                           ("smoke-zubehoer", "Kifferzubehör & Smoke-Zubehör (18+)", True),
                           ("raucherzubehoer", "Raucherzubehör & Dreh-Zubehör (18+)", True),
                           ("kupfer-magnetarmbaender", "Kupfer- & Magnetarmbänder", True),
                           ("home-page", "Home", True), ("x-liste", "Liste (intern)", True), ("abc", "Test ABC", True),
                           ("pool", "Pool", False), ("pool-sonnenschutz-gartenmoebel", "Pool, Sonnenschutz & Gartenmöbel", False),
                           ("bestseller-shop", "Bestseller", False), ("meine-startseite-pool-x", "Eigene Liste", False)]:
            if m.ist_intern(h, t) != soll:
                f.append(f"A ist_intern({h!r}) ≠ {soll}")
        # B) gleiche Titel unterscheidbar machen
        e, weg, umb = m.eindeutig([["damen-sneaker", "Sneaker", 225, "a"], ["herren-sneaker", "Sneaker", 613, "b"],
                                   ["schuh-sneaker", "Sneaker", 1410, "c"]])
        if titel(e) != {"damen-sneaker": "Sneaker (Damen)", "herren-sneaker": "Sneaker (Herren)", "schuh-sneaker": "Sneaker"} \
                or weg or len(umb) != 2 or [k[3] for k in e] != ["a", "b", "c"]:
            f.append(f"B1 Sneaker-Trio {titel(e)} weg={weg} umbenannt={len(umb)}")
        e, weg, _ = m.eindeutig([["besteck", "Besteck & Essstäbchen", 77, "a"], ["besteck-essstaebchen", "Besteck & Essstäbchen", 46, "b"]])
        if weg != {"besteck-essstaebchen"} or titel(e) != {"besteck": "Besteck & Essstäbchen"}:
            f.append(f"B2 gleiche Seite unter zwei Adressen: weg={weg} {titel(e)}")
        e, weg, _ = m.eindeutig([["schneidebretter-holz-bambus", "Holz & Bambus", 49, "a"], ["kochutensilien-holz", "Holz & Bambus", 23, "b"],
                                 ["servierplatten-holz", "Holz & Bambus", 32, "c"], ["regale-holz-bambus", "Holz & Bambus", 21, "d"]])
        if weg or sorted(titel(e).values()) != ["Holz & Bambus (Kochutensilien)", "Holz & Bambus (Regale)",
                                                "Holz & Bambus (Schneidebretter)", "Holz & Bambus (Servierplatten)"]:
            f.append(f"B3 Holz & Bambus {sorted(titel(e).values())} weg={weg}")
        e, weg, _ = m.eindeutig([["herren-poloshirts-kurzarm", "Kurzarm", 53, "a"], ["herren-t-shirts-kurzarm", "Kurzarm", 130, "b"]])
        if weg or titel(e) != {"herren-poloshirts-kurzarm": "Kurzarm (Herren, Poloshirts)",
                               "herren-t-shirts-kurzarm": "Kurzarm (Herren, T-Shirts)"}:
            f.append(f"B4 Geschlecht + Handle-Wort: {titel(e)} weg={weg}")
        e, weg, _ = m.eindeutig([["herren-overalls", "Overalls & Jumpsuits", 30, "a"], ["kinder-baby-overalls", "Overalls & Jumpsuits", 17, "b"]])
        if weg or titel(e) != {"herren-overalls": "Overalls & Jumpsuits (Herren)",
                               "kinder-baby-overalls": "Overalls & Jumpsuits (Kinder & Baby)"}:
            f.append(f"B5 Kinder & Baby: {titel(e)} weg={weg}")
        e, weg, _ = m.eindeutig([["xx-schluessel", "Gleich", 10, "a"], ["xx-ring", "Gleich", 20, "b"]])
        if weg != {"xx-schluessel"} or titel(e) != {"xx-ring": "Gleich"}:
            f.append(f"B6 unsichere Schreibweise darf nicht erraten werden: weg={weg} {titel(e)}")
        e, weg, _ = m.eindeutig([["kopfhoerer-kabellos-bluetooth", "Kabellos & Bluetooth", 87, "a"],
                                 ["controller-bluetooth-kabellos", "Kabellos & Bluetooth", 109, "b"]])
        if weg or titel(e) != {"kopfhoerer-kabellos-bluetooth": "Kabellos & Bluetooth (Kopfhörer)",
                               "controller-bluetooth-kabellos": "Kabellos & Bluetooth (Controller)"}:
            f.append(f"B7 bekannte Schreibweise «Kopfhörer»: {titel(e)} weg={weg}")
        e, weg, _ = m.eindeutig([["damen-x", "X", 5, "a"], ["herren-x", "X", 6, "b"], ["y", "X (Damen)", 100, "c"]])
        if weg != {"damen-x"} or titel(e) != {"herren-x": "X (Herren)", "y": "X (Damen)"}:
            f.append(f"B8 Zusatz kollidiert mit fremdem Titel: weg={weg} {titel(e)}")
        e, weg, _ = m.eindeutig([["pullover-strick", "Pullover & Strick", 5, "a"], ["strick", "Pullover & Strick", 5, "b"]])
        if weg != {"pullover-strick"}:
            f.append(f"B9 Gleichstand: der kürzere Handle bleibt, weg={weg}")
        e, weg, _ = m.eindeutig([["bbb", "Aaa Bbb", 5, "a"], ["aaa", "Aaa Bbb", 5, "b"]])
        if weg != {"bbb"}:
            f.append(f"B9b Gleichstand und Länge: der alphabetisch erste bleibt, weg={weg}")
        e, weg, _ = m.eindeutig([["sneaker", "sneaker", 5, "a"], ["sneakers", "Sneaker", 9, "b"]])
        if weg != {"sneaker"}:
            f.append(f"B10 Gross-/Kleinschreibung zählt nicht: weg={weg}")
        eingabe = [["a", "Alpha", 3, "1"], ["b", "Beta", 4, "2"]]
        e, weg, umb = m.eindeutig(eingabe)
        if e != eingabe or weg or umb:
            f.append(f"B11 ohne Doppelte bleibt alles, wie es ist: {e} {weg} {umb}")
        e, weg, _ = m.eindeutig([["haengematten", "Hängematten", 19, "a"], ["haengematten-camping", "Hängematten", 16, "b"]])
        if weg or titel(e) != {"haengematten": "Hängematten", "haengematten-camping": "Hängematten (Camping)"}:
            f.append(f"B12 Umlaute im Titel zählen als gesagt: {titel(e)} weg={weg}")
        e, weg, _ = m.eindeutig([["muesli", "Müsli", 10, "a"], ["knusper", "Müsli", 5, "b"]])   # Splitter «m»/«sli» decken «muesli» NICHT
        if weg or titel(e) != {"muesli": "Müsli", "knusper": "Müsli (Knusper)"}:
            f.append(f"B12b Umlaut im Titel wird für den Vergleich umgeschrieben: {titel(e)} weg={weg}")
        e, weg, _ = m.eindeutig([["wandregale", "Wandregale", 18, "a"], ["regale-wandregale-wand", "Wandregale", 22, "b"]])
        if weg != {"wandregale"}:
            f.append(f"B13 Teile eines Titelworts zählen als gesagt: weg={weg} {titel(e)}")
        e, weg, _ = m.eindeutig([["sport-o", "Sporthose", 5, "a"], ["sport-e", "Sporthose", 9, "b"]])
        if weg or titel(e) != {"sport-o": "Sporthose (O)", "sport-e": "Sporthose (E)"}:
            f.append(f"B14 Kurzteile zählen nur als ganzes Wort: {titel(e)} weg={weg}")
        e, weg, _ = m.eindeutig([["tier-kratz-baeume", "Kratzbäume", 44, "a"], ["kratzbaeume", "Kratzbäume", 90, "b"]])
        if weg != {"tier-kratz-baeume"}:
            f.append(f"B15 Füllwort «tier» unterscheidet nichts: weg={weg} {titel(e)}")
        e, weg, _ = m.eindeutig([["xx-ring", "Gleich", 20, "a"], ["xx-kette", "Gleich", 10, "b"]])
        if weg or titel(e) != {"xx-ring": "Gleich (Ring)", "xx-kette": "Gleich (Kette)"}:
            f.append(f"B16 gemeinsame Handle-Wörter bleiben aus dem Etikett: {titel(e)} weg={weg}")
        e, weg, _ = m.eindeutig([["sub-sandalen", "Sandalen", 1899, "a"], ["damen-sandalen", "Sandalen", 1044, "b"]])
        if weg or titel(e) != {"sub-sandalen": "Sandalen", "damen-sandalen": "Sandalen (Damen)"}:
            f.append(f"B17 Alt-Präfix sub-: {titel(e)} weg={weg}")
        # C) Gebiete — nach dem URSPRÜNGLICHEN Titel, feste Reihenfolge
        r = m.gruppieren([["a", "Zeta (Herren, T-Shirts)", 1, "1"], ["b", "Zeta (Herren, Poloshirts)", 2, "2"]],
                         {"a": "Zeta", "b": "Zeta"})
        if r != [(m.UEBRIG, [("Zeta (Herren, Poloshirts)", "b", 2), ("Zeta (Herren, T-Shirts)", "a", 1)])]:
            f.append(f"C1 Einordnung nach dem Ursprungstitel: {r}")
        r = m.gruppieren([["b", "Zeta", 5, "1"], ["a", "Zeta", 5, "2"], ["c", "Zeta", 9, "3"]], {})
        if [x[1] for x in r[0][1]] != ["c", "a", "b"]:
            f.append(f"C2 Reihenfolge: viele Produkte zuerst, dann Handle: {[x[1] for x in r[0][1]]}")
        # D) Einordnung: Titel zuerst, sonst das ERSTE Handle-Wort am Wortanfang
        G = {n.split(" ", 1)[1]: n for n, _ in m.GEBIETE}
        for t, h, soll in [("Zeta", "herren-zeta", G["Herrenmode"]), ("Zeta", "sub-vorhaenge-zeta", G["Wohnen & Küche"]),
                           ("Zeta", "kochutensilien-zeta", G["Wohnen & Küche"]), ("Zeta", "roecke", G["Damenmode"]),
                           ("Zeta", "zeta-hanteln", m.UEBRIG), ("Zeta", "sg-hanteln", G["Sport & Fitness"]),
                           ("Zeta", "mnz-tiere", G["Hobby & Kreatives"]), ("Sneaker", "herren-x", G["Schuhe"]),
                           ("Samt, Chenille & Leinen", "vorhaenge-samt-leinen", G["Wohnen & Küche"]),
                           ("Roll- & ausziehbare Leinen", "tier-leinen-roll", G["Haustiere"]),
                           ("LED-Strips & Lichterketten", "licht-led-strip", G["Wohnen & Küche"]),
                           ("Perlenketten", "perlenketten", G["Schmuck & Uhren"]),
                           ("Laptops & Zubehör", "laptops", G["Technik & Elektronik"]),
                           ("Tassen & Flaschen selbst gestalten", "sg-trinken", G["Selbst gestalten"]),
                           ("Aufkleber, Folien & Beleuchtung", "auto-aussen-dekor-licht", G["Wohnen & Küche"]),
                           ("Sticker & Aufkleber", "sticker-aufkleber", G["Hobby & Kreatives"]),
                           ("Straight", "herren-jeans-straight", G["Mode & Bekleidung"]),
                           ("Zeta", "", m.UEBRIG), ("Zeta", None, m.UEBRIG)]:
            if m.gebiet(t, h) != soll:
                f.append(f"D gebiet({t!r}, {h!r}) = {m.gebiet(t, h)!r} (soll {soll!r})")
        if m.gebiet("Zeta") != m.UEBRIG:
            f.append("D0 ohne Handle und ohne Titeltreffer: Weitere Kategorien")
        # E) Seite: Sprungleiste + id je Gebiet, Sprungmarken zählen nicht als Kollektionslinks
        if m.anker("🏋️ Sport & Fitness") != "g-sport-fitness" or m.anker("🎭 Kostüme & Fasnacht") != "g-kostueme-fasnacht":
            f.append(f"E1 Sprungmarke: {m.anker('🏋️ Sport & Fitness')!r} / {m.anker('🎭 Kostüme & Fasnacht')!r}")
        if len({m.anker(n) for n, _ in m.GEBIETE} | {m.anker(m.UEBRIG)}) != len(m.GEBIETE) + 1:
            f.append("E2 zwei Gebiete teilen sich eine Sprungmarke")
        b = m.seite_bauen([("🏋️ Sport & Fitness", [("Hanteln & Gewichte", "hanteln", 5), ("Yoga", "yoga", 3)]),
                           (m.UEBRIG, [("Rest", "rest", 1)])], 3)
        if ('href="#g-sport-fitness"' not in b or 'id="g-sport-fitness"' not in b or 'id="g-weitere-kategorien"' not in b
                or m.verzeichnis_links(b) != ["hanteln", "yoga", "rest"] or "3 Kategorien" not in b):
            f.append(f"E3 Seitentext: {m.verzeichnis_links(b)} {b[:300]!r}")
        r = m.gruppieren([["herren-zeta", "Zeta (Herren)", 3, "1"]], {"herren-zeta": "Zeta"})
        if r != [(G["Herrenmode"], [("Zeta (Herren)", "herren-zeta", 3)])]:
            f.append(f"C3 gruppieren reicht den Handle an gebiet() weiter: {r}")
        # F) Aktiv-Zählung (02.12.2026): eine stumme Antwort (gql → None, Drossel/5xx) gibt keinen Traceback, sondern Wiederholung, dann
        #    klaren Abbruch (Exit 3, Seite bleibt). Ohne Netz: gql und time.sleep werden im geprüften Modul ersetzt.
        import contextlib
        import io
        alt_gql, alt_time = m.gql, m.time
        try:
            m.time = types.SimpleNamespace(sleep=lambda s: None)
            aufrufe = []

            def stumm(q, v=None):
                aufrufe.append(q)
                return None
            m.gql = stumm
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    m.aktive_filtern([["a", "A", 5, "1"]])
                f.append("F1 stumme Zählung: kein Abbruch")
            except SystemExit as e:
                if e.code != 3 or len(aufrufe) != 3:
                    f.append(f"F1 stumme Zählung: Exit {e.code}, {len(aufrufe)} Versuche (soll 3 / 3)")
            except Exception as e:
                f.append(f"F1 stumme Zählung: {type(e).__name__} statt klarem Abbruch")
            antworten = [None, {"data": {"a0": {"count": 0}, "a1": {"count": 50}}}]
            m.gql = lambda q, v=None: antworten.pop(0)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    ok, duenn = m.aktive_filtern([["leer", "Leer", 9, "1"], ["voll", "Voll", 9, "2"]])
            except SystemExit as e:
                f.append(f"F2 nach einem Fehlversuch: Abbruch Exit {e.code} statt Wiederholung")
                ok, duenn = [], []
            if [k[0] for k in ok] != ["voll"] or duenn != [("leer", "Leer", 0)]:
                f.append(f"F2 nach einem Fehlversuch zählen: {ok} {duenn}")
        finally:
            m.gql, m.time = alt_gql, alt_time
        return f
    fehler = faelle(sys.modules[__name__])
    mut = [("Startseiten-Pools nicht ausgelassen", "(?:startseite-pool|" + "mengenrabatt)-", "(?:mengen" + "rabatt)-"),
           ("Mengenrabatt nicht ausgelassen", "(?:startseite-pool|" + "mengenrabatt)-", "(?:startseite-" + "pool)-"),
           ("Handle-Muster ohne Anker", 'r"^(?:startseite-pool|' + 'mengenrabatt)-"', 'r"(?:startseite-' + 'pool|mengenrabatt)-"'),
           ("Titel-Muster ignoriert", 'bool(RAUS_MUSTER.' + 'search(titel or ""))', "False"),
           ("Handle-Liste ignoriert", "return (handle in " + "RAUS or", "return (False or"),
           ("Geschlecht nicht angehängt", "neu[k[0]] = f\"{k[1]} ({' & '." + "join(teile[k[0]][0])})\"", "neu[k[0]] = k[1]"),
           ("Geschlecht nicht erkannt", "while teile and teile[0] in " + "GESCHLECHT:", "while False:"),
           ("Kinder & Baby ohne «&»", "({' & '." + "join(teile[k[0]][0])})\"", "({' '." + "join(teile[k[0]][0])})\""),
           ("gemeinsame Wörter im Etikett", "d = [t for t in reste[k[0]] if t not " + "in gemeinsam]", "d = list(reste[k[0]])"),
           ("None-Etikett erlaubt", "if None not " + "in etiketten.values() and", "if True and"),
           ("Etikett ohne Trennzeichen", 'zus = ", ".' + "join((", 'zus = " ".join(('),
           ("grösste bleibt nicht", "key=lambda k: (-k[2], " + "len(k[0]), k[0]))", "key=lambda k: (k[2], len(k[0]), k[0]))"),
           ("Länge entscheidet nicht", "key=lambda k: (-k[2], " + "len(k[0]), k[0]))", "key=lambda k: (-k[2], 0, k[0]))"),
           ("Alphabet entscheidet nicht", "key=lambda k: (-k[2], len(k[0]), " + "k[0]))", "key=lambda k: (-k[2], len(k[0])))"),
           ("fremde Titel-Kollision unbemerkt", "doppelt = [g for g in " + "gesehen.values() if len(g) > 1]", "doppelt = []"),
           ("Schreibweise Gross/Klein zählt", 's = (s or "")' + ".casefold()", 's = (s or "")'),
           ("Umlaute nicht übersetzt", 'for a, b in (("ä", "ae"), ' + '("ö", "oe"), ("ü", "ue"), ("ß", "ss")):', "for a, b in ():"),
           ("Schreibweise wird geraten", 'if re.search(r"ae|oe|' + 'ue", woerter[i]):', "if False:"),
           ("Schreibweisen-Liste ignoriert", "if tuple(woerter[i:i + " + "len(k)]) == k:", "if False:"),
           ("Teil eines Titelworts zählt nicht", "return len(wort) >= 4 and " + "any(wort in w or (len(w) >= 4 and w in wort) for w in titelwoerter)", "return False"),
           ("Kurzteile zählen als gesagt", "return len(wort) >= " + "4 and any(", "return len(wort) >= 1 and any("),
           ("Füllwörter unterscheiden", "if t not in ZUSATZ_STOP and not " + "_gedeckt(t, woerter)]", "if not _gedeckt(t, woerter)]"),
           ("Einordnung nach Anzeigetitel", "gruppen.setdefault(gebiet(orig.get(k[0], " + "k[1]), k[0]), [])", "gruppen.setdefault(gebiet(k[1], k[0]), [])"),
           ("gruppieren ohne Handle", "gebiet(orig.get(k[0], k[1]), " + "k[0]), [])", "gebiet(orig.get(k[0], k[1])), [])"),
           ("Fallback ohne Wortgrenze", 're.search(r"\\b(?:" + ' + 'muster + ")", wort)', 're.search(muster, wort)'),
           ("Fallback über den ganzen Handle", "wort = _erstes_handle_wort(" + "handle)", 'wort = (handle or "").replace("-", " ")'),
           ("Alt-Präfix bleibt stehen", 'while toks and toks[0] in ("sub", ' + '"sg", "ft", "alle"):', "while False:"),
           ("Umlaute im Handle nicht zurückgesetzt", 'for a, b in (("ae", "ä"), ' + '("oe", "ö"), ("ue", "ü")):', "for a, b in ():"),
           ("Titel entscheidet nicht", "if re.search(muster, t):\n            return name\n    " + "wort =", "if False:\n            return name\n    wort ="),
           ("Leinen-Lookbehind fehlt", "(?<!& )" + "\\bleinen?\\b", "\\bleinen?\\b"),
           ("Lichterketten-Lookbehind fehlt", "(?<!lichter)" + "ketten\\b", "ketten\\b"),
           ("Aufkleber stiehlt dem Auto", "^sticker & " + "aufkleber|", "sticker|aufkleber|"),
           ("Sprungmarke mit Umlauten", 're.sub(r"[^a-z0-9]+", "-", ' + '_fuss(name)).strip("-")', 're.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")'),
           ("Gebiet ohne id", 'class="lux-kat-h" id="{anker(' + 'name)}"', 'class="lux-kat-h"'),
           ("Sprungleiste fehlt", 'f\'<nav class="lux-kat-nav" aria-label="Gebiete">{' + 'leiste}</nav>\'', "''"),
           ("Anzahl im Lead falsch", "f'{anzahl} " + "Kategorien. Was du", "f'0 Kategorien. Was du"),
           ("Reihenfolge nur nach Anzahl", "return sorted(eintraege, key=lambda x: (-x[2], " + "x[1]))", "return sorted(eintraege, key=lambda x: -x[2])"),
           ("stumme Zählung bricht nicht ab", "Seite NICHT aktualisiert\", flush=True)\n            sys." + "exit(3)",
            "Seite NICHT aktualisiert\", flush=True)\n            pass"),
           ("keine Wiederholung bei stummer Zählung", "for runde in " + "range(3):", "for runde in range(1):"),
           ("Wiederholung endet nie", "if d is not None:\n                " + "break", "if False:\n                break")]
    erkannt = 0
    for name, alt, neu in mut:
        if quelle.count(alt) != 1:
            fehler.append(f"Mutant «{name}»: Stelle {quelle.count(alt)}× (soll 1×)")
            continue
        mod = types.ModuleType("mutant")
        mod.__file__ = os.path.abspath(__file__)
        try:
            exec(compile(quelle.replace(alt, neu), "mutant", "exec"), mod.__dict__)
            gekippt = bool(faelle(mod))
        except Exception:
            gekippt = True                 # ein Absturz zählt als erkannt: die Änderung bleibt nicht unbemerkt
        if gekippt:
            erkannt += 1
        else:
            fehler.append(f"Mutant «{name}» NICHT erkannt")
    if fehler:
        print("SELBSTTEST FEHLGESCHLAGEN:\n  " + "\n  ".join(fehler))
        return 1
    print(f"SELBSTTEST OK: Fälle A–F · {erkannt}/{len(mut)} Mutanten erkannt")
    return 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    if "--zurueck" in sys.argv:
        zurueck()
    else:
        main()
