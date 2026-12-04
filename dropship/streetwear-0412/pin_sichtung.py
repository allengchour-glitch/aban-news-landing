#!/usr/bin/env python3
"""pin_sichtung.py — Pinterest-Pins fürs Streetwear-Regal: 1000-px-Sichtung der Sitzung als Bild-Jury (04.12.2026, Betreiber «printerest top sachen in shop»).

ANLASS: `metricool_pinterest_pin.mjs` stellt das Regal `streetwear-grafik` mit Vorrang nach vorn (dropship/_pinterest_vorrang.txt, Pflicht-Tag
start-geprueft-0412), aber die Bild-Jury (Gemini 402, Groq-Tageskontingent leer) lehnte alle 25 Kandidaten ab («ohne Urteil»). Wie bei den Reels (jury_sitzung.py)
urteilt hier die Sitzung nach dem Ansehen — an den 2:3-Pin-Bildern in 1000 px (bild_formate.py), nicht an den 450-px-Kontaktbögen der Regal-Sichtung.

GEMESSEN beim Ansehen (14 Pin-Bilder): 3 von 14 (21 %) trugen ein bei 450 px NICHT lesbares Fremdzeichen — Kragenetikett «CRAXYON», Marken-Etikett «VISUAL CASTLE»,
Kappe mit «DUKE»-Aufdruck. Dieselbe Klasse wie die 23 Regal-Entnahmen vom Vormittag; die drei verlassen das Regal (Tag marken-pruefen), die Pins nehmen nur Ware, die in
1000 px gesichtet ist. Der Rest des Regals ist nur bei 450 px gesichtet — kleine Kragenetiketten können dort noch stehen.

  python3 dropship/streetwear-0412/pin_sichtung.py            Trockenlauf: Noten, Schnitt, Cache-Schlüssel, Regal-Änderungen anzeigen (schreibt nichts)
  LIVE=1 python3 dropship/streetwear-0412/pin_sichtung.py     schreibt die Urteile in dropship/_gemini_jury.tsv und nimmt die Marken-Fälle aus dem Regal
  python3 dropship/streetwear-0412/pin_sichtung.py --selbsttest

Regeln wie jury_sitzung.py: dieselbe Formel (Schnitt ≥ 7.0, tiefste Note ≥ 5, kein K.-o.), Noten EHRLICH nach dem Ansehen, Begründung konkret. Abgelehnte Pins werden
genauso eingetragen — der Poster überspringt sie dann sofort statt jedes Mal OCR + Jury zu versuchen. Cache-Schlüssel = sha1(Bytes der Pin-Datei + Caption), Caption
GENAU wie im Poster: «<Shop-Titel>\\nCHF <Mindestpreis, 2 Stellen>».
"""
import csv, hashlib, json, os, sys, time, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, os.path.join(REPO, "automation"))
LIVE = os.environ.get("LIVE") == "1"
SHOP = os.environ.get("SHOPIFY_SHOP", "au3j0y-hq.myshopify.com")
PIN_BRANCH = os.environ.get("PIN_BRANCH", "claude/luxestyle-status-tztnn1")
RAW = f"https://raw.githubusercontent.com/allengchour-glitch/aban-news-landing/{PIN_BRANCH}/social/pins/"
# Reihenfolge der Noten wie jury_sitzung.KRIT: erstes_bild, bildqualitaet, sauberkeit, text_im_bild, stimmigkeit, wirkung
URTEILE = {
    "kurzarmliger-strickcardigan-mit-jacquardmuster-600400": ([7, 6, 8, 8, 8, 7], [],
        "Herren-Strickpolo in Beige-Weiss mit Rautenmuster gross und klar, passt zum Titel, kein Fremdtext; Kopf des Models nur als weicher Spiegelrand (Quelle quadratisch), Quelle 800 px leicht weich."),
    "vintage-longsleeve-mit-buchstaben-print-631800": ([7, 7, 4, 8, 8, 7], [],
        "Am Kragen sitzt ein lesbares Herstellerlabel «CRAXYON» (Fremdmarke im Bild; «FORCE»/«69» sind Print) — Sauberkeit 4, Pin nicht freigeben, Stück verlässt das Regal (marken-pruefen)."),
    "locker-geschnittener-cardigan-mit-geometermust-605500": ([7, 6, 3, 8, 4, 6], [],
        "Das Model trägt eine Kappe mit lesbarem «DUKE»-Aufdruck (fremde Marke), und der Cardigan zeigt Blatt-/Blumenmuster statt des «Geometermusters» aus dem Titel; Stück verlässt das Regal."),
    "langarmshirt-mit-druck-aus-polyester-606500": ([8, 7, 9, 8, 7, 8], [],
        "Gelb kariertes Overshirt mit Flammen-Totenkopf-Rückenprint «HELLO», rosa und blaue Ärmel, frei auf Weiss, gross und scharf (1400 px); kein Fremdtext ausser dem Print."),
    "freizeitshirt-mit-patchwork-streifen-kurzarmli-629600": ([7, 7, 8, 8, 8, 7], [],
        "Türkis-blaues Patchwork-Streifenhemd frei auf Weiss, scharf (1920 px), Titel passt; das Produkt füllt rund 60 % der Breite, am Hals nur ein unleserliches Mini-Etikett."),
    "freizeit-oberteil-mit-print-606400": ([9, 8, 9, 8, 8, 8], [],
        "Weisses Oversize-Hemd mit grossem schwarzem Skelett-/Flügel-Grafikdruck auf dunklem Asphalt, sehr scharf (1498×1998), starkes Gothic-Streetwear-Motiv ohne Logo oder Fremdtext."),
    "cardigan-mit-leopardenmuster-604200": ([8, 7, 8, 8, 9, 8], [],
        "Lächelndes Model im Leoparden-Cardigan mit Pink-Bündchen vor weissen Häusern, Titel passt genau, scharf, kein Fremdtext; oberer Rand weicher Spiegel."),
    "kapuzen-cardigan-mit-3d-tiermuster-623000": ([7, 7, 8, 8, 4, 7], [],
        "Weisser Kapuzen-Strickcardigan mit Norweger-/Fair-Isle-Bordüre; das «3D-Tiermuster» aus dem Titel ist im Bild nicht zu sehen — Titel und Bild passen nicht zusammen."),
    "hemd-mit-blumenmuster-und-revers-611200": ([8, 8, 9, 8, 7, 7], [],
        "Hawaii-Hemd mit tropischem Blumenmuster und schwarzen Kuhköpfen frei auf Weiss, scharf, kein Fremdtext; der Titel nennt die Kühe nicht, die Stimmung ist eher verspielt als hochwertig."),
    "hemd-mit-blattermuster-und-kurzen-armeln-629300": ([6, 7, 4, 8, 8, 6], [],
        "Am Kragen hängt ein lesbares Marken-Etikett «VISUAL CASTLE» (Fremdmarke im Bild), das Hemd wirkt klein im Rahmen — Pin nicht freigeben, Stück verlässt das Regal (marken-pruefen)."),
    "graffiti-print-t-shirt-fur-manner-loose-style-625700": ([8, 6, 8, 8, 6, 7], [],
        "Weisses Hemd mit schwarzem Graffiti-Druck («28.11. SUBOTA» ist Teil des Prints) auf Beton, gross; zeigt ein Langarmhemd, der Titel sagt «T-Shirt» (Abweichung); Quelle 800 px leicht weich."),
    "langarm-t-shirt-mit-asymmetrischem-streifen-pa-625200": ([8, 8, 9, 8, 9, 8], [],
        "Model im schwarzen Stehkragen-Shirt mit Nadelstreifen-Patchwork-Ärmeln vor grauem Grund, Titel passt genau, scharf (900×1200), kein Logo oder Fremdtext."),
    "kurzarmhemd-im-japanischen-retro-karo-601500": ([6, 7, 9, 8, 9, 6], [],
        "Blau-weisses Karohemd in Rückansicht frei auf Weiss, Titel passt, sauber; das Produkt ist eher klein und das Motiv schlicht, das Bild stoppt den Daumen nur mässig."),
    "3d-digital-flightjack-fur-manner-301824": ([6, 5, 8, 8, 9, 5], [],
        "Bomberjacke mit 3D-Druck «MOTOCROSS is calling… and I must go!» (Telefon-Meme); die Freisteller-Kanten an Kragen und Schulter sind grob, Quelle 800 px aufgeblasen, das Motiv wirkt billig."),
}
# Marken-Fälle: verlassen das Regal (Tags look-streetwear, start-geprueft-0412, look-streetwear-start ab; marken-pruefen drauf → Google-Kanal räumt der Aufseher).
MARKEN_RAUS = {"vintage-longsleeve-mit-buchstaben-print-631800": "Kragenetikett CRAXYON",
               "locker-geschnittener-cardigan-mit-geometermust-605500": "Kappe «DUKE» + Titel passt nicht zum Muster",
               "hemd-mit-blattermuster-und-kurzen-armeln-629300": "Marken-Etikett VISUAL CASTLE"}
REGAL_TAGS = ("look-streetwear", "start-geprueft-0412", "look-streetwear-start")


def caption(titel, preis_min):
    """Wie metricool_pinterest_pin.mjs: `${k.title}\\nCHF ${parseFloat(min).toFixed(2)}`."""
    return f"{titel}\nCHF {float(preis_min):.2f}"


def selbsttest():
    fehler = 0
    for ist, soll in ((caption("A B", "24.9"), "A B\nCHF 24.90"), (caption("X", "19"), "X\nCHF 19.00"), (caption("Y", "40.900"), "Y\nCHF 40.90")):
        if ist != soll:
            fehler += 1; print("FEHLER", repr(ist), "soll", repr(soll))
    import jury_sitzung as js
    ok = 0
    for h, (noten, ko, grund) in URTEILE.items():
        if len(noten) != 6 or len(grund) < 25: fehler += 1; print("FEHLER Urteil", h)
        ok += 1
    if sum(1 for h in MARKEN_RAUS if h not in URTEILE): fehler += 1; print("FEHLER MARKEN_RAUS ohne Urteil")
    print(f"Selbsttest: {'ok' if not fehler else str(fehler) + ' Fehler'} ({len(URTEILE)} Urteile, {len(MARKEN_RAUS)} Marken-Fälle)")
    return fehler


def gql(tok, q, v=None):
    for i in range(6):
        r = urllib.request.Request(f"https://{SHOP}/admin/api/2025-10/graphql.json", data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                   headers={"Content-Type": "application/json", "X-Shopify-Access-Token": tok})
        d = json.load(urllib.request.urlopen(r, timeout=60))
        if any((e.get("extensions") or {}).get("code") == "THROTTLED" for e in d.get("errors", [])):
            time.sleep(2 + 2 * i); continue
        return d
    raise RuntimeError("THROTTLED")


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(1 if selbsttest() else 0)
    import gemini_jury as g, jury_sitzung as js
    tok = open("/tmp/cj_shop_token.txt").read().strip()
    q = " OR ".join(f"handle:{h}" for h in URTEILE)
    d = gql(tok, "query($q:String!){products(first:50,query:$q){nodes{id handle title tags priceRangeV2{minVariantPrice{amount}}}}}", {"q": q})
    prod = {p["handle"]: p for p in d["data"]["products"]["nodes"]}
    manifest = {}
    with open(os.path.join(REPO, "social/pins/_index.tsv"), encoding="utf-8") as f:
        for z in csv.DictReader(f, delimiter="\t"):
            if z["format"] == "pin": manifest[z["name"]] = z
    vorhanden = {}
    if os.path.exists(g.CACHE):
        for z in open(g.CACHE, encoding="utf-8"):
            t = z.rstrip("\n").split("\t")
            if len(t) >= 3: vorhanden[t[0]] = t[2]
    geschrieben = uebersprungen = 0
    print(f"{'Handle':58} {'Schnitt':>7} {'min':>4}  Urteil")
    for h, (noten, ko, grund) in URTEILE.items():
        p, m = prod.get(h), manifest.get(h)
        if not p or not m:
            print(f"{h[:58]:58}  ⛔ {'Produkt fehlt im Shop' if not p else 'keine Pin-Datei im Manifest'}"); continue
        datei = os.path.join(REPO, "social/pins", m["datei"])
        cap = caption(p["title"], p["priceRangeV2"]["minVariantPrice"]["amount"])
        sig = js.sig_von(open(datei, "rb").read(), cap)
        v = g.urteilen({"noten": dict(zip(js.KRIT, noten)), "ko": ko, "gruende": grund})
        print(f"{h[:58]:58} {v['schnitt']:7.2f} {min(noten):4}  {'OK ' if v['ok'] else 'NEIN'}  {'(Cache-Eintrag vorhanden)' if sig in vorhanden else ''}")
        if not LIVE: continue
        if sig in vorhanden: uebersprungen += 1; continue
        v2, fehl = js.eintragen(sig, f"{RAW}{m['datei']}?v={m['sha1']}", noten, ko, grund)
        if fehl: print("   ⛔", fehl); continue
        geschrieben += 1
    if LIVE: print(f"Jury-Cache: {geschrieben} geschrieben, {uebersprungen} schon vorhanden")
    # Regal: Marken-Fälle raus
    for h, warum in MARKEN_RAUS.items():
        p = prod.get(h)
        if not p: print(f"Regal: {h} — Produkt fehlt"); continue
        weg = [t for t in p["tags"] if t in REGAL_TAGS]
        print(f"Regal: {h[:55]:55} Tags raus {weg or '—'}, marken-pruefen {'schon drauf' if 'marken-pruefen' in p['tags'] else 'dazu'} ({warum})")
        if not LIVE: continue
        if weg:
            r = gql(tok, "mutation($id:ID!,$t:[String!]!){tagsRemove(id:$id,tags:$t){userErrors{message}}}", {"id": p["id"], "t": weg})
            if r["data"]["tagsRemove"]["userErrors"]: print("   ⛔", r["data"]["tagsRemove"]["userErrors"])
        if "marken-pruefen" not in p["tags"]:
            r = gql(tok, "mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}", {"id": p["id"], "t": ["marken-pruefen"]})
            if r["data"]["tagsAdd"]["userErrors"]: print("   ⛔", r["data"]["tagsAdd"]["userErrors"])
    if not LIVE: print("Trockenlauf — nichts geschrieben (LIVE=1 schreibt).")


if __name__ == "__main__":
    main()
