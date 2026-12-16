#!/usr/bin/env python3
"""Ratgeber-Rueckverweis: verlinkt Produkte zurueck auf den Ratgeber, der sie empfiehlt.

Warum: Die veroeffentlichten Ratgeber holen Google-Besucher und verlinken von dort auf
Produkte. Der Weg zurueck fehlte bei 67 von 67 Produkten (Messung 28.08.2026). Wer ueber
Google direkt auf der PRODUKTSEITE landet - beim Rizinusoel-Set 43 Sitzungen in 30 Tagen,
die zweitgroesste Landeseite des Shops - findet dort keine Antwort auf "wie wende ich das
an", obwohl der Shop genau diesen Text besitzt. Zwei Wirkungen: die Besucherin bleibt, und
Google sieht eine gegenseitige interne Verlinkung statt einer Sackgasse.

Grundsaetze:
  - NUR ANHAENGEN. Der Bestandstext wird nie ersetzt, nie umgeschrieben.
  - Beschreibung IMMER live unmittelbar vor dem Schreiben lesen (parallele Textlaeufe,
    Lehre 15.08.) - der Block wird an den frisch gelesenen Text gehaengt.
  - Idempotent: steht schon ein Link auf diesen Artikel drin, passiert nichts.
  - Nur ACTIVE Produkte, nur veroeffentlichte Artikel.
  - Nur MELDEN ohne FIX=1.

  DRY=1   nur zeigen (Standard)
  FIX=1   schreiben
  WACHE=1 zusaetzlich den BESTAND pruefen (alle Produkte im Ledger): Bloecke, deren Paar
          gesperrt ist oder gegen die Themenregel verstoesst, melden - mit FIX=1 entfernen.
          Bloecke, deren Artikel das Produkt nicht mehr verlinkt, nur melden (Zahl «veraltet»).
  NUR_WACHE=1 nur den Bestand pruefen, nichts Neues setzen
  --selbsttest  Themenregel gegen Kanarienvoegel pruefen (ohne Netz)

16.12.2026 - Klasse «fremder Ratgeber-Link»: Gemessen 858 Bloecke auf aktiven Produkten,
110 passten thematisch nicht (Kindersachen-Ratgeber auf Arbeitsschuhen, Jumpsuit-Ratgeber auf
Baby-Overalls und Hunde-Jumpsuit, Sommerkleider-Ratgeber auf Kleidersack/Kleiderstaender,
Rizinusoel-WICKEL auf Wickelkleid/-rock/-bluse, Salzlampe auf Nagellampe/Ueberwachungskamera,
Herren-Basics auf Damen-Jeansshorts). Ursache: die Ratgeber selbst verlinkten (oder verlinkten
frueher) unpassende Ware - die Wortsuche des Link-Fuellers sah «Wickel», «Kleider», «Resin»,
«Schnalle», «Caps». Dieser Lauf hat das 1:1 zurueckgespiegelt und nie wieder entfernt.
Regel seit 16.12.: (1) Sperrliste dropship/_ratgeber_rueckverweis_sperre.txt (Paar
«produkt|artikel», handgeprueft) wird nie gesetzt und im Bestand entfernt; (2) themen_konflikt()
verbietet Geschlechter-Widerspruch, Kinder-/Tierware in Erwachsenen-Ratgebern und
Kleider-Aufbewahrung in Kleider-Ratgebern - auch fuer kuenftige Ratgeber.
"""
import json, os, re, subprocess, sys, time

SHOP = "au3j0y-hq.myshopify.com"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(REPO, "dropship", "_ratgeber_rueckverweis.txt")
SPERRE = os.path.join(REPO, "dropship", "_ratgeber_rueckverweis_sperre.txt")
SICHERUNG = os.environ.get("SICHERUNG") or os.path.join(
    REPO, "dropship", "_ratgeber_rueckverweis_sicherung.jsonl")
FIX = os.environ.get("FIX") == "1"
WACHE = os.environ.get("WACHE") == "1"
CAP = int(os.environ.get("CAP", "200"))
sys.path.insert(0, os.path.join(REPO, "automation"))

# ---------------------------------------------------------------- Themenregel (16.12.2026)
_HERR = re.compile(r"(?<![a-zäöü])(herren|herrn|maenner|männer|manner|vater|vatertag|papa|gentleman)", re.I)
_DAME = re.compile(r"(?<![a-zäöü])(damen|frauen|mutter|muttertag|mama|ladies)", re.I)
# Kinder- und Tierware getrennt: Kinderware passt in jeden Sachratgeber (Kinder-Drohne im
# Drohnen-Ratgeber), nur nicht in einen ausdruecklich erwachsenen (Jumpsuits Damen, Vatertag).
# Tierware passt nur, wo der Ratgeber selbst von Tieren handelt.
_KIND = re.compile(r"(?<![a-zäöü])(baby|babys|kinder(?!leicht)\w*|kleinkind\w*|neugeboren\w*)", re.I)
_TIER = re.compile(r"(?<![a-zäöü])(hunde(?!rt|motiv|muster|form)\w*|hund(?![a-zäöü])|katzen(?!motiv|muster|form|klaue|ohr|auge|design|print|look)\w*|katze(?![a-zäöü])|haustier\w*)", re.I)
_TIER_ARTIKEL = re.compile(r"(hund|katze|haustier|tier|welpe|vierbeiner|kratzbaum|trinkbrunnen)", re.I)
_KIND_ARTIKEL = re.compile(r"(baby|kind|familie|eltern|schul|spielzeug|pluesch|plüsch|kuscheltier|weihnacht|advent)", re.I)
_ERWACHSEN = re.compile(r"(herren|damen|maenner|männer|manner|vater|vatertag|frauen|mutter|muttertag|partner|hochzeit)", re.I)
# «Kleider» = Kleidung in Aufbewahrungs-Komposita, nicht das Kleid (Sommerkleider-Falle)
_KLEIDER_AUFBEWAHRUNG = re.compile(r"kleider\s*-?\s*(sack|staender|ständer|organizer|schrank|buegel|bügel|beutel|stange|haken|box)|kleidersack|kleiderständer|kleiderstaender|f(ü|ue)r kleider und", re.I)


def _norm(t):
    return (t or "").replace("-", " ").lower()


def themen_konflikt(artikel_handle, artikel_titel, produkt_titel):
    """Gibt einen Grund zurueck, wenn der Ratgeber erkennbar nicht zum Produkt passt, sonst ''.
    Bewusst eng: nur Klassen, die am 16.12. gemessen wurden. Alles andere entscheidet der
    Ratgeber selbst (er verlinkt das Produkt) plus die handgepruefte Sperrliste."""
    a = _norm(artikel_handle) + " " + _norm(artikel_titel)
    p = produkt_titel or ""
    a_herr, a_dame = bool(_HERR.search(a)), bool(_DAME.search(a))
    p_herr, p_dame = bool(_HERR.search(p)), bool(_DAME.search(p))
    if a_herr and not a_dame and p_dame and not p_herr:
        return "geschlecht: Herren-Ratgeber auf Damenware"
    if a_dame and not a_herr and p_herr and not p_dame:
        return "geschlecht: Damen-Ratgeber auf Herrenware"
    if _TIER.search(p) and not _TIER_ARTIKEL.search(a):
        return "tierware in fremdem Ratgeber"
    if _KIND.search(p) and _ERWACHSEN.search(a) and not _KIND_ARTIKEL.search(a):
        return "kinderware in Erwachsenen-Ratgeber"
    if "kleider" in a and _KLEIDER_AUFBEWAHRUNG.search(p):
        return "kleider-aufbewahrung in Kleider-Ratgeber"
    return ""


def sperre_lesen():
    aus = set()
    if os.path.exists(SPERRE):
        for z in open(SPERRE, encoding="utf-8"):
            z = z.split("#", 1)[0].strip()
            if "|" in z:
                h, a = [x.strip() for x in z.split("|", 1)]
                aus.add((h, a))
    return aus


_BLOCK = re.compile(r'\n?<div style="border-left:3px solid #d9e7d9;[^"]*">\s*📖 <strong>Passend dazu im Ratgeber:</strong> '
                    r'<a href="/blogs/[a-z0-9\-]+/([a-z0-9\-]+)">[^<]*</a>\s*</div>\n?')


def bloecke(html):
    """[(artikel_handle, start, ende)] aller Rueckverweis-Bloecke."""
    return [(m.group(1), m.start(), m.end()) for m in _BLOCK.finditer(html or "")]


def bloecke_entfernen(html, weg):
    """Entfernt die Bloecke der Artikel in `weg`; nichts sonst. Gibt (neu, anzahl) zurueck."""
    n = 0
    for ah, s0, s1 in sorted(bloecke(html), key=lambda x: -x[1]):
        if ah in weg:
            html = html[:s0] + "\n" + html[s1:]
            n += 1
    html = re.sub(r"\n{3,}", "\n\n", html)
    return html, n


def selbsttest():
    f = 0
    def pruef(name, ist, soll):
        nonlocal f
        ok = bool(ist) == soll
        f += not ok
        print(("ok   " if ok else "FEHL ") + name + (f"  ({ist})" if ist else ""))
    k = themen_konflikt
    # Konflikte, die am 16.12. im Bestand standen
    pruef("Herren-Basics auf Damen-Ledergürtel", k("herren-basics-die-wichtigsten-kleidungsstucke-im-schrank", "", "Damen Ledergürtel für Jeans und Hosen"), True)
    pruef("Damen-T-Shirt-Ratgeber auf Herren-Langarmshirt", k("t-shirts-kaufen-damen-ratgeber", "", "Herren V-Ausschnitt Langarmshirt"), True)
    pruef("Hoodies Damen auf Herren-Fleece", k("hoodies-kaufen-damen-guide", "", "Thermo-Fleece Hoodie für Herren, Camouflage"), True)
    pruef("Jumpsuit-Ratgeber auf Baby-Overall", k("jumpsuits-damen-kaufen-guide", "", "Baby-Overall mit Blumenmuster"), True)
    pruef("Jumpsuit-Ratgeber auf Hunde-Jumpsuit", k("jumpsuits-damen-kaufen-guide", "", "Hunde-Jumpsuit atmungsaktiv"), True)
    pruef("Herbst-Wohnideen auf Hunde-Pullover", k("wohn-ideen-herbst-2026", "", "Hunde-Pullover mit Kürbis-Muster"), True)
    pruef("Männergeschenke auf Kinder-Geschenkset", k("manner-geschenke-unter-50-chf-7-ideen-die-wirklich-ankommen", "", "Winter-Geschenkset für Kinder"), True)
    pruef("Vatertag auf Kinder-Geschenkset", k("vatertag-2026-die-perfekten-geschenke", "", "Winter-Geschenkset für Kinder"), True)
    pruef("Sommerkleider auf Kleidersack", k("sommerkleider-2026-welche-schnitte-stehen-dir", "", "Grosse Kleidersack-Reisetasche"), True)
    pruef("Sommerkleider auf Kleiderständer", k("sommerkleider-2026-welche-schnitte-stehen-dir", "", "Verstellbarer Kleiderständer auf Rollen"), True)
    pruef("Sommerkleider auf Vakuumbeutel für Kleider und Gepäck", k("sommerkleider-2026-welche-schnitte-stehen-dir", "", "Vakuumbeutel-Set mit Pumpe für Kleider und Gepäck"), True)
    # Kanarienvoegel: passen und muessen bleiben
    pruef("Kanarie: Herren-/Damenuhr im Herrenuhr-Ratgeber", k("herrenuhr-kaufen-ratgeber-schweiz", "", "Herren-/Damenuhr, minimalistisch, Retro-Holz"), False)
    pruef("Kanarie: Herrenuhr im Vatertag-Ratgeber", k("vatertag-2026-die-perfekten-geschenke", "", "Herren-Uhr Geschenkset"), False)
    pruef("Kanarie: Hundeleine im Hund-im-Dunkeln-Ratgeber", k("hund-im-dunkeln-so-bleibt-dein-vierbeiner-sicher-komplettguide", "", "Leder-Hundeleine mit Anti-Zug-Design"), False)
    pruef("Kanarie: Baby-Schlafsack im Baby-Ratgeber", k("baby-schlaft-nicht-7-tipps-die-wirklich-helfen", "", "Baby-Schlafsack Winter-Pucksack für Neugeborene"), False)
    pruef("Kanarie: Kinder-Trikot im WM-Trikot-Ratgeber", k("fussballtrikots-wm-2026-schweiz-kaufen", "Fussballtrikots WM 2026", "Kinder-Trikot mit Dreieck-Print, langärmlig"), False)
    pruef("Kanarie: Hundebett im Hundebett-Ratgeber", k("hundebett-kaufen-oder-selber-bauen-ratgeber", "", "Hundebett Sofa"), False)
    pruef("Kanarie: Katzenbrunnen im Katzen-Ratgeber", k("trinkbrunnen-katzen-groesse-material-ratgeber", "", "3L Trinkbrunnen für Katzen & kleine Hunde"), False)
    pruef("Kanarie: Kleid im Sommerkleider-Ratgeber", k("sommerkleider-trends-2026-die-schonsten-looks-fur-die-schweiz", "", "Übergrosse Cardigan-Kleider"), False)
    pruef("Kanarie: Kinder-Drohne im Drohnen-Ratgeber", k("drohnen-ratgeber-kameradrohne-fur-einsteiger-wahlen", "", "Kinder-Drohne mit 4K-Kamera"), False)
    pruef("Kanarie: Hundeschlafsack? Tier-Trinkflasche im Trinkflaschen-Ratgeber (Tier fremd -> Konflikt)", k("trinkflaschen-thermobecher-nachhaltig-praktisch", "", "Reise-Trinkflasche für Haustiere mit Futterfach"), True)
    pruef("Kanarie: Hundehalsband im Hund-im-Dunkeln", k("hund-im-dunkeln-so-bleibt-dein-vierbeiner-sicher-komplettguide", "", "Leuchtendes LED-Hundehalsband"), False)
    pruef("Kanarie: Tastenkappen Katzenmotiv sind keine Tierware", k("tastaturen-test-fuer-deine-beduerfnisse", "", "Tastenkappen-Set für Tastaturen – Katzenmotiv"), False)
    pruef("Kanarie: Herrenuhr «Hund» kein Treffer in Hundertwasser", k("herrenuhr-kaufen-ratgeber-schweiz", "", "Uhr Hundertwasser-Edition für Herren"), False)
    pruef("Kanarie: Damen-Portemonnaie in Frauen-Geschenken", k("geschenke-fuer-frauen-2026-schweiz", "", "Damen Portemonnaie aus Echtleder mit vielen Kartenfächern"), False)
    pruef("Kanarie: Weihnachtsgeschenke auf Jungen-Uhr (Geschenk erlaubt Kinderware)", k("weihnachtsgeschenke-2026-schweiz-ideen", "", "Kinder-Smartwatch"), False)
    pruef("Kanarie: Kindle-Hülle (kein Kinder-Wort)", k("tastaturen-test-fuer-deine-beduerfnisse", "", "Kindle Hülle mit Tastatur"), False)
    # Pruefer 16.12.: Motiv-/Muster-/Form-Woerter und «kinderleicht» sind keine Tier-/Kinderware
    pruef("Kanarie: Hausschuhe mit Hundemotiv in Damen-Ratgeber", k("geschenke-fuer-frauen-2026-schweiz", "", "Weiche Plüsch-Hausschuhe mit Hundemotiv, rutschfest"), False)
    pruef("Kanarie: Schal mit Hundemuster", k("schals-damen-winter-ratgeber", "", "Jacquard-Schal mit Hundemuster, 180×65 cm"), False)
    pruef("Kanarie: Stoff mit Katzenmuster", k("naehen-lernen-ratgeber", "", "Dicker Baumwollstoff mit süssem Katzenmuster"), False)
    pruef("Kanarie: Flaschenoeffner in Katzenklauenform", k("geschenke-fuer-kaffeeliebhaber", "", "Handbottle-Öffner in Katzenklauenform"), False)
    pruef("Kanarie: Kinderleichtes Sneaker im Damen-Schuh-Ratgeber", k("sneaker-damen-ratgeber", "", "Kinderleichtes Sneaker mit weicher Sohle"), False)
    pruef("Gegenprobe: Hundenapf bleibt Tierware", k("geschenke-fuer-frauen-2026-schweiz", "", "Anti-Rutsch Slow-Feeder Napf für Hunde"), True)
    # Block-Entfernung: nur der genannte Block, Rest unberuehrt
    def blk(a):
        return ('\n<div style="border-left:3px solid #d9e7d9;padding:8px 0 8px 12px;margin:14px 0;font-size:14px;line-height:1.5;">\n'
                f'📖 <strong>Passend dazu im Ratgeber:</strong> <a href="/blogs/magazin/{a}">T</a>\n</div>\n')
    html = "<p>Text</p>\n" + blk("a-eins") + blk("b-zwei") + "\n<div>🛡️ Sorglos shoppen</div>"
    neu, n = bloecke_entfernen(html, {"a-eins"})
    pruef("Block-Entfernung: genau einer weg", n == 1 and "a-eins" not in neu and "b-zwei" in neu and "Sorglos" in neu and neu.startswith("<p>Text</p>"), True)
    pruef("Block-Erkennung: zwei Bloecke", len(bloecke(html)) == 2, True)
    print("SELBSTTEST", "OK" if f == 0 else f"{f} FEHLER")
    return 1 if f else 0


def token():
    p = "/tmp/cj_shop_token.txt"
    if os.path.exists(p):
        t = open(p).read().strip()
        if t:
            return t
    subprocess.run(["bash", os.path.join(REPO, "automation", "shop_token_refresh.sh")],
                   capture_output=True)
    return open(p).read().strip()

TOK = None

def gql(q, v=None):
    global TOK
    if TOK is None:
        TOK = token()
    body = {"query": q}
    if v:
        body["variables"] = v
    for versuch in range(10):
        r = subprocess.run(["curl", "-s", "--max-time", "45",
                            f"https://{SHOP}/admin/api/2026-01/graphql.json",
                            "-H", "X-Shopify-Access-Token: " + TOK,
                            "-H", "Content-Type: application/json",
                            "-d", json.dumps(body)], capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
        except Exception:
            time.sleep(3); continue
        errs = d.get("errors") or []
        # Eine Drosselung ist kein Abbruchgrund - sie sagt nur, wie lange zu warten ist.
        if any((e.get("extensions") or {}).get("code") == "THROTTLED" for e in errs):
            kosten = (d.get("extensions") or {}).get("cost") or {}
            ts = kosten.get("throttleStatus") or {}
            fehlt = kosten.get("requestedQueryCost", 100) - ts.get("currentlyAvailable", 0)
            rate = ts.get("restoreRate") or 100
            time.sleep(min(20, max(2, fehlt / rate + 1))); continue
        return d
    return {"errors": [{"message": "aufgegeben"}]}

def alle_artikel():
    aus, cur = [], None
    while True:
        d = gql("""query($c:String){articles(first:25,after:$c){pageInfo{hasNextPage endCursor}
                   nodes{title handle isPublished blog{handle} body}}}""", {"c": cur})
        if "errors" in d:
            print("Artikel-Abruf fehlgeschlagen:", str(d["errors"])[:200]); return None
        a = d["data"]["articles"]
        aus += a["nodes"]
        if not a["pageInfo"]["hasNextPage"]:
            return aus
        cur = a["pageInfo"]["endCursor"]

def block(pfad, titel):
    return ('\n<div style="border-left:3px solid #d9e7d9;padding:8px 0 8px 12px;'
            'margin:14px 0;font-size:14px;line-height:1.5;">\n'
            f'📖 <strong>Passend dazu im Ratgeber:</strong> <a href="{pfad}">{titel}</a>\n'
            '</div>')

def einfuegen(html, neu):
    """Vor den Trust-Baustein setzen, sonst ans Ende. Nie etwas ersetzen."""
    marke = html.find("🛡️ Sorglos shoppen")
    if marke > 0:
        start = html.rfind("<div", 0, marke)
        if start > 0:
            return html[:start] + neu + "\n" + html[start:]
    return html + neu

def main():
    arts = alle_artikel()
    if arts is None:
        print("PAUSE"); return 1
    ziele = {}
    for a in arts:
        if not a["isPublished"]:
            continue
        pfad_basis = "/blogs/" + a["blog"]["handle"] + "/"
        for h in set(re.findall(r"/products/([a-z0-9\-]+)", a["body"] or "")):
            ziele.setdefault(h, []).append((pfad_basis + a["handle"], a["title"], a["handle"]))
    titel_von = {a["handle"]: a["title"] for a in arts}
    verlinkt = {}
    for h, zs in ziele.items():
        for _, _, ah in zs:
            verlinkt.setdefault(ah, set()).add(h)
    sperre = sperre_lesen()
    gesperrt = 0

    erledigt = set()
    if os.path.exists(LEDGER):
        erledigt = {z.strip() for z in open(LEDGER) if z.strip()}

    gesetzt = uebersprungen = fehlend = 0
    zeilen = []
    for h in sorted(ziele):
        if len(ziele[h]) and h + "|" + ziele[h][0][2] in erledigt:
            continue
        if gesetzt >= CAP or os.environ.get("NUR_WACHE") == "1":
            break
        d = gql("""query($q:String!){products(first:1,query:$q){nodes{id title status
                   descriptionHtml}}}""", {"q": "handle:" + h})
        n = (d.get("data", {}).get("products") or {}).get("nodes") or []
        if not n or n[0]["status"] != "ACTIVE":
            fehlend += 1
            continue
        p = n[0]
        html = p["descriptionHtml"] or ""
        vorhanden = set(re.findall(r"/blogs/[a-z0-9\-]+/([a-z0-9\-]+)", html))
        offen = []
        for z in ziele[h]:
            if z[2] in vorhanden:
                continue
            if (h, z[2]) in sperre or themen_konflikt(z[2], z[1], p["title"]):
                gesperrt += 1
                continue
            offen.append(z)
        offen = offen[:2]
        if not offen:
            uebersprungen += 1
            continue
        neu = html
        for pfad, titel, ahandle in offen:
            neu = einfuegen(neu, block(pfad, titel))
        zeilen.append(f"  {p['title'][:50]:52s} -> {offen[0][0]}")
        if FIX:
            r = gql("""mutation($in:ProductInput!){productUpdate(input:$in){
                       userErrors{field message}}}""",
                    {"in": {"id": p["id"], "descriptionHtml": neu}})
            ue = ((r.get("data") or {}).get("productUpdate") or {}).get("userErrors") or []
            if ue or "errors" in r:
                print("  FEHLER", p["title"][:40], str(ue or r["errors"])[:120]); continue
            try:
                from eimer_etikette import nachlauf
                nachlauf(r)
            except Exception:
                pass
            with open(LEDGER, "a") as f:
                for _, _, ah in offen:
                    f.write(h + "|" + ah + "\n")
        gesetzt += 1

    print(f"verlinkte Produkte gesamt: {len(ziele)}")
    print(f"  {'gesetzt' if FIX else 'zu setzen'}: {gesetzt} | schon verlinkt: {uebersprungen} | nicht aktiv: {fehlend} | gesperrt/Themenregel: {gesperrt}")
    for z in zeilen[:40]:
        print(z)
    if not FIX and gesetzt:
        print("  (nur Anzeige - mit FIX=1 schreiben)")
    entfernt = 0
    if WACHE:
        entfernt = bestand_pruefen(erledigt, verlinkt, titel_von, sperre)
    # FERTIG haengt an der Zahl der AENDERUNGEN, nicht an Meldungen (Lehre 21.08.).
    if gesetzt == 0 and entfernt == 0:
        print("FERTIG")
    return 0


def bestand_pruefen(erledigt, verlinkt, titel_von, sperre):
    """Tageswaechter: jeder Block im Bestand muss zum Produkt passen.
    gesperrt/Themenregel -> melden, mit FIX=1 entfernen (Sicherung vorher, Ruecklesen danach);
    veraltet (Artikel verlinkt das Produkt nicht mehr) -> nur zaehlen, Thema kann trotzdem passen."""
    handles = sorted({z.split("|", 1)[0] for z in erledigt} | {h for h, _ in sperre})
    falsch = veraltet = entfernt = gepr = 0
    meldung = []
    for h in handles:
        d = gql("""query($h:String!){productByHandle(handle:$h){id title status descriptionHtml}}""", {"h": h})
        p = (d.get("data") or {}).get("productByHandle")
        if not p or p["status"] != "ACTIVE":
            continue
        html = p["descriptionHtml"] or ""
        weg = {}
        for ah, _, _ in bloecke(html):
            gepr += 1
            if (h, ah) in sperre:
                weg[ah] = "sperrliste"
            else:
                g = themen_konflikt(ah, titel_von.get(ah, ""), p["title"])
                if g:
                    weg[ah] = g
                elif h not in verlinkt.get(ah, set()):
                    veraltet += 1
        if not weg:
            continue
        falsch += len(weg)
        for ah, g in weg.items():
            meldung.append(f"  falsch: {p['title'][:44]:46s} <- {ah[:50]} ({g})")
        if FIX and entfernt < CAP:
            neu, n = bloecke_entfernen(html, set(weg))
            if n == 0:
                continue
            with open(SICHERUNG, "a", encoding="utf-8") as f:
                f.write(json.dumps({"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "id": p["id"],
                                    "handle": h, "weg": weg, "descriptionHtml": html}, ensure_ascii=False) + "\n")
            r = gql("""mutation($in:ProductInput!){productUpdate(input:$in){userErrors{field message}}}""",
                    {"in": {"id": p["id"], "descriptionHtml": neu}})
            ue = ((r.get("data") or {}).get("productUpdate") or {}).get("userErrors") or []
            if ue or "errors" in r:
                print("  FEHLER", h, str(ue or r.get("errors"))[:120]); continue
            try:
                from eimer_etikette import nachlauf
                nachlauf(r)
            except Exception:
                pass
            # Ruecklesen per id (der Suchindex hinkt ~1 min)
            rb = gql("""query($id:ID!){product(id:$id){descriptionHtml}}""", {"id": p["id"]})
            rest = {ah for ah, _, _ in bloecke(((rb.get("data") or {}).get("product") or {}).get("descriptionHtml") or "")}
            if rest & set(weg):
                print("  RUECKLESEN FEHL", h, sorted(rest & set(weg)))
            else:
                entfernt += n
    for z in meldung[:40]:
        print(z)
    print(f"RATGEBER-RUECKVERWEIS BESTAND: {gepr} Bloecke geprueft | falsch {falsch} | "
          f"{'entfernt' if FIX else 'zu entfernen'} {entfernt if FIX else falsch} | veraltet (nur Info) {veraltet}")
    return entfernt


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        sys.exit(selbsttest())
    sys.exit(main())
