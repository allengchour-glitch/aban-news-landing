#!/usr/bin/env python3
"""ads_kandidaten.py — welche Produkte verdienen Google-Shopping-Geld? (05.12.2026, Betreiber «google ads pimp, mehr besucher»)

ANLASS (gemessen 05.12.): 33 Bestellungen seit 01.10.; die bezahlten Käufe über Google kommen von Uhren (#1053 Quarzuhr über
`google/product_sync`) und vom Rizinusöl-Wickel (Google/SEO) — nie über `google/cpc`. Die einzige laufende Anzeige
(`weihnachtspyjama_ch_58`) bewirbt Ware mit Rohmarge ≈ 0 bis CHF 8. Eine Anzeige zahlt sich nur aus, wenn die Marge je Verkauf
deutlich über dem Klickpreis ÷ Kaufquote liegt. Dieses Werkzeug wählt deshalb Kandidaten NACH MARGE UND BELEGTER NACHFRAGE,
nicht nach Gefühl, und schreibt NICHTS in den Shop (Etiketten setzt `tools/ads_label_setzen.py`, trocken ist Vorgabe).

WAS EIN KANDIDAT ERFÜLLEN MUSS (jede Bedingung hat im Selbsttest einen eigenen Fall, in dem NUR sie entscheidet):
  aktiv · im Google-Kanal veröffentlicht · kein Sperr-Tag / nicht in der Sperrliste / kein heikler Titel · NICHT per Metafeld
  `excluded_destination` von den Shopping-Anzeigen ausgeschlossen (die Ads-Kuration hat ~29'900 Produkte dort ausgeschlossen) ·
  Hauptbild ohne Fremdmarken-/«Swiss»-Schrift (OCR, `bild_sperre.txt`) · keine Google-Diagnose-Meldung für CH (Meldungen nur für [LI] zählen nicht) · kein Gesundheits-/Messversprechen im Titel · erste Runde nur klassische Uhren (keine Smartwatch) · ≥ 3 Bilder · Preis 19–79 CHF (alle Varianten; 19 = Grenze der Ads-Kuration «billig») · bekannter Einkaufspreis je Variante ·
  Rohmarge der SCHLECHTESTEN Variante ≥ 12 CHF (unitCost = Ware + volle Fracht, konservativ; Zahlungsgebühr extra abgezogen).

Gruppen (→ `mm-google-shopping.custom_label_0`):  ads-uhren (Produkttyp «Uhren»)  ·  ads-gewinner (anderes, mit Kauf seit 01.10.
oder ≥ 2 Warenkorb-Sitzungen in 60 Tagen). Preisstufe → label_1, Margenstufe → label_2 (für Gebotsstufen in Google Ads).

    python3 tools/ads_kandidaten.py --selbsttest
    python3 tools/ads_kandidaten.py [--n 250] [--csv dropship/google-ads-0512/kandidaten.csv]
"""
import csv, json, os, re, sys, time, collections

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(ROOT, "automation"))

GOOGLE_PUB = "gid://shopify/Publication/302872297857"
PREIS_MIN, PREIS_MAX = 19.0, 79.0
MARGE_MIN = 12.0
BILDER_MIN = 3
ZAHLUNGSGEBUEHR = (0.029, 0.30)          # Anteil, Fixbetrag (Shopify Payments, Näherung)
GEWINNER_KARTEN_MIN = 2
# Meldungen, die nur «Google prüft noch» heissen — kein Fehler, aber auch kein Beleg für «sauber» → Kandidat bleibt, wird gezählt
HARMLOS = re.compile(r"under review|wird geprüft|in review", re.I)
# 05.12.: diese Handles sind bewusst NICHT bewerbbar, auch wenn sie sonst passen (Betreiber-/Gedächtnis-Linie)
# 05.12.: Gesundheits-/Messversprechen im Titel = Richtlinien-Risiko («Unreliable claims», «Personalized advertising: personal hardships» an einer
# Herzfrequenz-Smartwatch gemessen) und Medizinprodukt-Grenze. Der Pool ist gross genug (über 1'000 Treffer), also strikt.
GESUND = re.compile(r"blutdruck|blutzucker|blutsauerstoff|sauerstoff|\bspo2\b|\bekg\b|\becg\b|fieber|temperatur|gesundheit|herzfrequenz|herzmess|herz-|puls|schlaf|glukose|ketone|harns", re.I)
# Erste Testrunde = klassische Uhren (Quarz, Mechanik, Automatik, Holz …): 10 von 12 verkauften Uhren seit 01.10. kosten CHF 23.90–35.90 und sind keine Smartwatches.
SMART = re.compile(r"smart|intelligent|fitness|\bgps\b|tracker|ortung|\b[45]g\b|amoled|bluetooth-?anruf|sportuhr", re.I)
# 05.12. (Kontaktbogen der ersten 200): ~25 der «Uhren» waren Armbänder, Gehäuse und Ersatzteile (Apple Watch, Garmin, Federstege) — keine Uhren, andere Kundschaft,
# CHF 25–40 gegen CHF 5 bei Amazon/AliExpress, und ein Bild zeigte «CHANEL»-Schriftzug auf Apple-Watch-Zifferblättern. Eine Uhr trägt ein Wort auf «-uhr» im Titel.
UHR_WORT = re.compile(r"(?:^|[^a-zäöü])(?:[a-zäöü-]*uhr)(?![a-zäöü])", re.I)
FREMDMARKE = re.compile(r"apple|iwatch|garmin|fenix|samsung|huawei|xiaomi|fitbit|casio|rolex|omega|cartier|patek|chanel|seiko|citizen|tissot|swatch|fossil|g-?shock", re.I)
SPERRE_BILD = os.path.join(ROOT, "dropship", "google-ads-0512", "bild_sperre.txt")   # Handles, deren Hauptbild Fremdmarken-/«Swiss»-Schrift trägt (tools/ads_bild_ocr.py)
NIE_BEWERBEN_TAGS = {"nicht-bewerben", "lizenz-nicht-bewerben", "heilversprechen-risiko", "google-kanal-desinfektion",
                     "18plus", "adult", "waffe-pruefen", "kostuem"}
# 21.12.2026 (Betreiber «ch lager sind doofe produkten», danach «ads gebe ich dir frei …»): Ware ab Schweizer Lager (Fortura: Plüsch, Bruder-Spielzeug,
# Kostüme) wird NIE beworben. Anlass: der «Plüsch Berner Sennenhund 70 cm» stand seit 17.12. in der Auswahl von «Bessere Produkte 1712» und bekam
# 9 bezahlte Klicks. Eigener Grund (nicht «sperre»), damit die Zählung zeigt, wie viele Kandidaten NUR daran scheitern. Regeln: dropship/ADS-AUTOMATION-2112.md §2.
CH_LAGER_TAGS = {"profil-ch-lager", "ch-lager", "fortura"}


def nur_li(meldung):
    """True, wenn die Google-Meldung NUR Liechtenstein betrifft («… [LI].»). Anzeigen laufen in der Schweiz; 302 Uhren trugen am 05.12.
    «Missing shipping info in some countries … [LI]» — das sperrt CH nicht (dropship/GOOGLE-FEEDBACK.md, Abschnitt «Weiteres Lieferland»)."""
    m = re.search(r"\[([A-Z]{2}(?:\s*,\s*[A-Z]{2})*)\]\.?\s*$", (meldung or "").strip())
    return bool(m) and "CH" not in [x.strip() for x in m.group(1).split(",")]


def netto_marge(preis, ek):
    """Rohmarge nach Zahlungsgebühr. ek = unitCost (Ware + volle Fracht)."""
    return preis - ek - (preis * ZAHLUNGSGEBUEHR[0] + ZAHLUNGSGEBUEHR[1])


def preisstufe(p):
    return "preis-24-29" if p < 30 else "preis-30-39" if p < 40 else "preis-40-59" if p < 60 else "preis-60-79"


def margenstufe(m):
    return "marge-15plus" if m >= 15 else "marge-12-15"


def bild_sperre_laden(pfad=SPERRE_BILD):
    if not os.path.exists(pfad):
        return frozenset()
    return frozenset(l.split("#")[0].strip() for l in open(pfad, encoding="utf-8") if l.split("#")[0].strip())


def bewerte(p, nachfrage=None, best=None, sperr_ids=frozenset(), sperr_fn=None, heikel_fn=None, bild_sperre=frozenset()):
    """p = Produkt-Dict aus der Admin-API (siehe ABFRAGE). Rückgabe: dict(ok, gruende, ...). Rein, ohne Netz."""
    nachfrage, best = nachfrage or {}, best or {}
    g = []
    tags = {t.lower() for t in (p.get("tags") or [])}
    if p.get("status") != "ACTIVE":
        g.append("nicht_aktiv")
    if not p.get("publishedOnGoogle"):
        g.append("nicht_im_google_kanal")
    gid = str(p.get("id", "")).split("/")[-1]
    if (sperr_fn and sperr_fn(p.get("tags"))) or gid in sperr_ids or (tags & NIE_BEWERBEN_TAGS) or any(t.startswith("google-gesperrt") or t.startswith("google-kanal-") for t in tags):
        g.append("sperre")
    if tags & CH_LAGER_TAGS:
        g.append("ch_lager_nicht_bewerben")
    if heikel_fn and heikel_fn(p.get("title", "")):
        g.append("heikler_titel")
    if GESUND.search(p.get("title", "") or ""):
        g.append("gesundheitsanspruch")
    if (p.get("productType") or "") == "Uhren" and SMART.search(p.get("title", "") or ""):
        g.append("smartwatch_vorerst_nicht")
    if (p.get("productType") or "") == "Uhren" and not UHR_WORT.search(p.get("title", "") or ""):
        g.append("kein_uhr_wort")
    if FREMDMARKE.search(p.get("title", "") or ""):
        g.append("fremdmarke_im_titel")
    if p.get("handle") in bild_sperre:
        g.append("bild_schrift")
    exd = ((p.get("exd") or {}).get("value") or "")
    if "shopping_ads" in exd.lower():
        g.append("ads_ausgeschlossen")
    msgs = [m.get("message", "") for d in ((p.get("feedback") or {}).get("details") or []) for m in (d.get("messages") or [])]
    if any(not HARMLOS.search(m) and not nur_li(m) for m in msgs):
        g.append("google_meldung")
    if ((p.get("mediaCount") or {}).get("count") or 0) < BILDER_MIN:
        g.append("zu_wenig_bilder")
    vs = (p.get("variants") or {}).get("nodes") or []
    preise = [float(v["price"]) for v in vs if v.get("price") not in (None, "")]
    if not preise:
        g.append("kein_preis")
        return dict(ok=False, gruende=g, marge_min=None, marge_netto=None, preis_min=None, score=0)
    if min(preise) < PREIS_MIN or max(preise) > PREIS_MAX:
        g.append("preis_ausserhalb")
    margen = []
    for v in vs:
        ek = ((v.get("inventoryItem") or {}).get("unitCost") or {}).get("amount")
        if ek in (None, ""):
            g.append("ek_unbekannt")
            margen = []
            break
        margen.append(netto_marge(float(v["price"]), float(ek)) + (float(v["price"]) * ZAHLUNGSGEBUEHR[0] + ZAHLUNGSGEBUEHR[1]))   # brutto für die Schwelle
    marge_min = min(margen) if margen else None
    marge_netto = min(netto_marge(float(v["price"]), float(v["inventoryItem"]["unitCost"]["amount"])) for v in vs) if margen else None
    if marge_min is not None and marge_min < MARGE_MIN:
        g.append("marge_zu_klein")
    h = p.get("handle", "")
    n = nachfrage.get(h, {})
    b = best.get(h, {})
    gruppe = "ads-uhren" if (p.get("productType") or "") == "Uhren" else "ads-gewinner"
    if gruppe == "ads-gewinner" and not (b.get("n", 0) >= 1 or n.get("carts", 0) >= GEWINNER_KARTEN_MIN):
        g.append("keine_belegte_nachfrage")
    score = 0.0
    if marge_netto is not None:
        score += min(marge_netto, 30)
    pm = min(preise)
    score += 12 if 24 <= pm <= 45 else (0 if pm <= 60 else -8)      # SETZUNG: Käufe seit 01.10. liegen bei CHF 23.90–35.90 (eine bei 59.90), darüber fehlt der Beleg
    score += 25 * (b.get("n", 0) > 0) + 6 * min(b.get("n", 0), 3) + 3 * min(n.get("carts", 0), 5) + min(n.get("sessions", 0), 10)
    return dict(ok=not g, gruende=g, gruppe=gruppe, marge_min=marge_min, marge_netto=marge_netto,
                preis_min=min(preise), preis_max=max(preise), bilder=(p.get("mediaCount") or {}).get("count"),
                score=round(score, 1), meldungen=len(msgs), orders90=b.get("n", 0), carts60=n.get("carts", 0), sessions60=n.get("sessions", 0))


ABFRAGE = '''query($c:String,$q:String!){ products(first:50, after:$c, query:$q){ pageInfo{hasNextPage endCursor}
 nodes{ id handle title productType status tags mediaCount{count}
  publishedOnGoogle: publishedOnPublication(publicationId:"%s")
  exd: metafield(namespace:"mm-google-shopping", key:"excluded_destination"){ value }
  cl0: metafield(namespace:"mm-google-shopping", key:"custom_label_0"){ value }
  cl1: metafield(namespace:"mm-google-shopping", key:"custom_label_1"){ value }
  cl2: metafield(namespace:"mm-google-shopping", key:"custom_label_2"){ value }
  variants(first:20){ nodes{ id price inventoryItem{ unitCost{amount} } } }
  feedback{ details{ app{title} messages{ message } } } } } }''' % GOOGLE_PUB


def _gql():
    from kaufwille_zeile import gql
    return gql


def holen(abfrage, seiten_max=80):
    gql = _gql()
    cur, rows, seiten = None, [], 0
    while seiten < seiten_max:
        d = gql(ABFRAGE, {"c": cur, "q": abfrage})["products"]
        rows += d["nodes"]; seiten += 1
        if not d["pageInfo"]["hasNextPage"]:
            return rows, True
        cur = d["pageInfo"]["endCursor"]
    return rows, False


def nachfrage_60d():
    gql = _gql()
    q = ("FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_completed_checkout GROUP BY landing_page_path "
         "WHERE human_or_bot_session = 'human' AND landing_page_type = 'Product' SINCE -60d UNTIL today ORDER BY sessions DESC LIMIT 1000")
    t = gql('query($q:String!){shopifyqlQuery(query:$q){tableData{rows} parseErrors}}', {"q": q})["shopifyqlQuery"]
    if t.get("parseErrors"):
        raise RuntimeError("ShopifyQL " + str(t["parseErrors"])[:120])
    out = collections.defaultdict(lambda: {"sessions": 0, "carts": 0, "kauf": 0})
    for r in (t.get("tableData") or {}).get("rows") or []:
        pth = (r.get("landing_page_path") or "")
        m = re.match(r"^(?:/[a-z]{2})?/products/([^/?#]+)", pth)
        if not m:
            continue
        o = out[m.group(1)]
        o["sessions"] += int(r.get("sessions") or 0); o["carts"] += int(r.get("sessions_with_cart_additions") or 0)
        o["kauf"] += int(r.get("sessions_that_completed_checkout") or 0)
    return dict(out)


def bestellungen(seit="2026-10-01"):
    gql = _gql()
    q = '''query($c:String,$q:String!){ orders(first:100, after:$c, query:$q){ pageInfo{hasNextPage endCursor}
      nodes{ displayFinancialStatus lineItems(first:20){ nodes{ quantity variant{ product{ handle } } } } } } }'''
    cur, out = None, collections.defaultdict(lambda: {"n": 0})
    while True:
        d = gql(q, {"c": cur, "q": f"created_at:>={seit}"})["orders"]
        for o in d["nodes"]:
            if not (o.get("displayFinancialStatus") or "").upper().startswith(("PAID", "PARTIALLY_PAID")):
                continue
            for li in o["lineItems"]["nodes"]:
                h = (((li.get("variant") or {}).get("product")) or {}).get("handle")
                if h:
                    out[h]["n"] += li.get("quantity") or 1
        if not d["pageInfo"]["hasNextPage"]:
            return dict(out)
        cur = d["pageInfo"]["endCursor"]


def main(argv):
    n_max = int(argv[argv.index("--n") + 1]) if "--n" in argv else 250
    pfad = argv[argv.index("--csv") + 1] if "--csv" in argv else os.path.join(ROOT, "dropship", "google-ads-0512", "kandidaten.csv")
    import google_sperrliste as gs
    sperr = set(str(x) for x in gs.gesperrte_ids())
    heikel = lambda t: bool(gs.ist_heikel(t) or gs.ist_feuerzeug(t) or gs.ist_desinfektion(t) or gs.ist_heilschmuck(t) or gs.ist_kostuem(t))
    bsp = bild_sperre_laden()
    nach, best = nachfrage_60d(), bestellungen()
    uhren, komplett = holen("status:active AND product_type:Uhren")
    # Gewinner ausserhalb der Uhren: Handles mit Kauf oder Warenkorb-Nachfrage nachladen
    handles = {h for h, b in best.items() if b["n"] >= 1} | {h for h, v in nach.items() if v["carts"] >= GEWINNER_KARTEN_MIN}
    have = {p["handle"] for p in uhren}
    gql = _gql()
    extra = []
    for h in sorted(handles - have):
        d = gql('query($q:String!){products(first:1,query:$q){nodes{ id handle title productType status tags mediaCount{count} '
                'publishedOnGoogle: publishedOnPublication(publicationId:"%s") exd: metafield(namespace:"mm-google-shopping", key:"excluded_destination"){value} '
                'cl0: metafield(namespace:"mm-google-shopping", key:"custom_label_0"){value} '
                'variants(first:20){nodes{id price inventoryItem{unitCost{amount}}}} feedback{details{app{title} messages{message}}} }}}' % GOOGLE_PUB,
                {"q": f"handle:{h}"})["products"]["nodes"]
        extra += [p for p in d if p["handle"] == h]
    alle = uhren + extra
    res = []
    for p in alle:
        r = bewerte(p, nach, best, sperr, gs.tag_gesperrt, heikel, bsp)
        r.update(handle=p["handle"], titel=p["title"], id=p["id"], typ=p.get("productType"), label0_alt=(p.get("cl0") or {}).get("value"))
        res.append(r)
    ok = sorted([r for r in res if r["ok"]], key=lambda r: -r["score"])
    gruende = collections.Counter(g for r in res if not r["ok"] for g in r["gruende"])
    gew = [r for r in ok if r["gruppe"] == "ads-gewinner"]
    uhr = [r for r in ok if r["gruppe"] == "ads-uhren"]
    auswahl = gew + uhr[: max(0, n_max - len(gew))]
    os.makedirs(os.path.dirname(pfad), exist_ok=True)
    with open(pfad, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["rang", "gruppe", "handle", "titel", "preis_min", "preis_max", "marge_min_brutto", "marge_netto_min", "bilder", "orders_seit_01_10", "karten_60t", "sitzungen_60t", "score", "label_alt", "id"])
        for i, r in enumerate(auswahl, 1):
            w.writerow([i, r["gruppe"], r["handle"], r["titel"][:70], r["preis_min"], r["preis_max"], round(r["marge_min"], 2), round(r["marge_netto"], 2),
                        r["bilder"], r["orders90"], r["carts60"], r["sessions60"], r["score"], r["label0_alt"] or "", r["id"]])
    print(f"geprüft: {len(res)} Produkte (Uhren {len(uhren)}{'' if komplett else ' — NICHT komplett, Seitengrenze'}, Gewinner nachgeladen {len(extra)})")
    print(f"Kandidaten ok: {len(ok)} (Uhren {len(uhr)}, Gewinner {len(gew)}) · Auswahl: {len(auswahl)} → {os.path.relpath(pfad, ROOT)}")
    print("Ausschlussgründe (ein Produkt kann mehrere haben):", dict(gruende.most_common()))
    print("Top 8:", [(r["gruppe"][4:], r["handle"][:34], round(r["marge_netto"], 1), r["score"]) for r in auswahl[:8]])
    json.dump({"stand": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "geprueft": len(res), "ok": len(ok), "auswahl": len(auswahl),
               "gruende": dict(gruende), "komplett": komplett}, open(os.path.join(os.path.dirname(pfad), "stand.json"), "w"), ensure_ascii=False, indent=1)
    return 0


def selbsttest():
    """Gegenprobe: ein Gutfall, dann je Schutzbedingung ein Fall, in dem NUR sie entscheidet (Mutationsprobe), dazu der Unsinn-Filter live."""
    import copy
    gut = dict(id="gid://shopify/Product/1", handle="gute-uhr", title="Quarzuhr Herren", productType="Uhren", status="ACTIVE", tags=["uhren"],
               mediaCount={"count": 5}, publishedOnGoogle=True, exd=None, feedback={"details": []},
               variants={"nodes": [{"id": "v1", "price": "32.90", "inventoryItem": {"unitCost": {"amount": "15.45"}}}]})
    fehler = 0

    def pruefe(name, p, soll_ok, soll_grund=None, **kw):
        nonlocal fehler
        r = bewerte(p, **kw)
        ok = r["ok"] == soll_ok and (soll_grund is None or soll_grund in r["gruende"])
        if not ok:
            fehler += 1
        print(("  ok     " if ok else "  FEHLER ") + f"{name}: ok={r['ok']} gruende={r['gruende']}")
    pruefe("Gutfall", gut, True)
    m = copy.deepcopy(gut); m["status"] = "DRAFT"; pruefe("nur Status", m, False, "nicht_aktiv")
    m = copy.deepcopy(gut); m["publishedOnGoogle"] = False; pruefe("nur Google-Kanal", m, False, "nicht_im_google_kanal")
    m = copy.deepcopy(gut); m["tags"] = ["uhren", "google-gesperrt-adult"]; pruefe("nur Sperr-Tag-Präfix", m, False, "sperre")
    m = copy.deepcopy(gut); m["tags"] = ["uhren", "heilversprechen-risiko"]; pruefe("nur Risiko-Tag", m, False, "sperre")
    for t in sorted(CH_LAGER_TAGS):
        m = copy.deepcopy(gut); m["tags"] = ["uhren", t]; pruefe(f"nur CH-Lager-Tag «{t}»", m, False, "ch_lager_nicht_bewerben")
    m = copy.deepcopy(gut); m["tags"] = ["uhren", "Profil-CH-Lager"]; pruefe("CH-Lager-Tag in anderer Schreibweise", m, False, "ch_lager_nicht_bewerben")
    m = copy.deepcopy(gut); m["tags"] = ["uhren", "eu-lager", "lager-schweiz-geplant", "fortura-aehnlich"]; pruefe("ähnliche Tags (eu-lager …) sperren nicht", m, True)
    m = copy.deepcopy(gut); m["tags"] = ["uhren", "profil-ch-lager"]; r = bewerte(m)
    if r["gruende"] != ["ch_lager_nicht_bewerben"]:
        fehler += 1; print("  FEHLER CH-Lager-Fall hat weitere Gründe:", r["gruende"])
    else:
        print("  ok     CH-Lager-Fall scheitert NUR an der neuen Regel")
    pruefe("nur Sperrliste-ID", gut, False, "sperre", sperr_ids=frozenset({"1"}))
    pruefe("nur heikler Titel", gut, False, "heikler_titel", heikel_fn=lambda t: True)
    m = copy.deepcopy(gut); m["exd"] = {"value": '["Shopping_ads"]'}; pruefe("nur Ads-Ausschluss", m, False, "ads_ausgeschlossen")
    m = copy.deepcopy(gut); m["feedback"] = {"details": [{"messages": [{"message": "Over capacity for Shopping ads [CH]"}]}]}; pruefe("nur Google-Meldung", m, False, "google_meldung")
    m = copy.deepcopy(gut); m["feedback"] = {"details": [{"messages": [{"message": "Image under review"}]}]}; pruefe("«under review» ist kein Ausschluss", m, True)
    m = copy.deepcopy(gut); m["feedback"] = {"details": [{"messages": [{"message": "Missing shipping info in some countries in [Free_listings,Shopping_ads] [LI]."}]}]}; pruefe("Meldung nur für [LI] sperrt CH nicht", m, True)
    m = copy.deepcopy(gut); m["feedback"] = {"details": [{"messages": [{"message": "Inappropriate image in [] [CH,LI]."}]}]}; pruefe("Meldung für [CH,LI] sperrt", m, False, "google_meldung")
    m = copy.deepcopy(gut); m["title"] = "Quarzuhr mit Blutdruck-Anzeige"; pruefe("nur Gesundheitsanspruch", m, False, "gesundheitsanspruch")
    m = copy.deepcopy(gut); m["title"] = "Smartwatch Herren Edelstahl"; pruefe("nur Smartwatch (Uhren)", m, False, "smartwatch_vorerst_nicht")
    m = copy.deepcopy(gut); m["title"] = "Smartwatch Herren Edelstahl"; m["productType"] = "Haushalt"; pruefe("Smart-Regel gilt nur für Produkttyp Uhren", m, True, best={"gute-uhr": {"n": 1}})
    m = copy.deepcopy(gut); m["title"] = "Herren-Armband aus hochwertigem Rindleder"; pruefe("nur kein Uhr-Wort (Armband = Zubehör)", m, False, "kein_uhr_wort")
    m = copy.deepcopy(gut); m["title"] = "Quarzuhr passend für Apple Watch Fans"; pruefe("nur Fremdmarke im Titel", m, False, "fremdmarke_im_titel")
    m = copy.deepcopy(gut); m["title"] = "Herren Quarzuhr mit Kalender und Edelstahlarmband"; pruefe("Uhr MIT Armband im Titel bleibt Kandidat", m, True)
    m = copy.deepcopy(gut); m["title"] = "Silikonarmband für Taucheruhren"; pruefe("Armband für Taucheruhren (Uhren-Plural) ist Zubehör", m, False, "kein_uhr_wort")
    m = copy.deepcopy(gut); m["title"] = "Pulsuhr mit drehbarem Zifferblatt"; pruefe("Pulsuhr = Messversprechen", m, False, "gesundheitsanspruch")
    pruefe("nur Bild-Sperre (Fremdmarken-/Swiss-Schrift auf dem Hauptbild)", gut, False, "bild_schrift", bild_sperre=frozenset({"gute-uhr"}))
    pruefe("andere Handles in der Bild-Sperre ändern nichts", gut, True, bild_sperre=frozenset({"andere-uhr"}))
    m = copy.deepcopy(gut); m["mediaCount"] = {"count": 2}; pruefe("nur Bilder", m, False, "zu_wenig_bilder")
    m = copy.deepcopy(gut); m["variants"]["nodes"][0]["price"] = "18.90"; m["variants"]["nodes"][0]["inventoryItem"]["unitCost"]["amount"] = "2"; pruefe("nur Preis zu niedrig", m, False, "preis_ausserhalb")
    m = copy.deepcopy(gut); m["variants"]["nodes"][0]["price"] = "89.90"; m["variants"]["nodes"][0]["inventoryItem"]["unitCost"]["amount"] = "20"; pruefe("nur Preis zu hoch", m, False, "preis_ausserhalb")
    m = copy.deepcopy(gut); m["variants"]["nodes"][0]["inventoryItem"]["unitCost"] = None; pruefe("nur EK unbekannt", m, False, "ek_unbekannt")
    m = copy.deepcopy(gut); m["variants"]["nodes"][0]["inventoryItem"]["unitCost"]["amount"] = "25.00"; pruefe("nur Marge (7.90 < 12)", m, False, "marge_zu_klein")
    m = copy.deepcopy(gut); m["variants"]["nodes"].append({"id": "v2", "price": "32.90", "inventoryItem": {"unitCost": {"amount": "25.00"}}}); pruefe("schlechteste Variante zählt", m, False, "marge_zu_klein")
    m = copy.deepcopy(gut); m["productType"] = "Haushalt"; pruefe("Nicht-Uhr ohne Nachfrage", m, False, "keine_belegte_nachfrage")
    pruefe("Nicht-Uhr MIT Kauf", m, True, best={"gute-uhr": {"n": 1}})
    pruefe("Nicht-Uhr MIT 2 Warenkörben", m, True, nachfrage={"gute-uhr": {"carts": 2, "sessions": 9}})
    r1 = bewerte(gut); r2 = bewerte(gut, best={"gute-uhr": {"n": 2}}, nachfrage={"gute-uhr": {"carts": 3, "sessions": 8}})
    if not r2["score"] > r1["score"]:
        fehler += 1; print("  FEHLER Score steigt nicht mit Nachfrage")
    else:
        print("  ok     Score steigt mit belegter Nachfrage")
    # Unsinn-Filter live: ein Titel, den es nicht gibt, MUSS 0 Zeilen liefern (sonst filtert die Abfrage nicht)
    try:
        rows, _ = holen("status:active AND title:zzzgibtesnichtxyz123", seiten_max=1)
        if rows:
            fehler += 1; print("  FEHLER Unsinn-Filter lieferte", len(rows), "Zeilen")
        else:
            print("  ok     Unsinn-Filter liefert 0 Zeilen (Abfrage filtert wirklich)")
        rows, _ = holen("status:active AND product_type:Uhren", seiten_max=1)
        if len(rows) < 10:
            fehler += 1; print("  FEHLER Uhren-Abfrage liefert zu wenig:", len(rows))
        else:
            print(f"  ok     Uhren-Abfrage liefert {len(rows)} Zeilen auf Seite 1")
    except Exception as e:  # kein Netz / kein Token → Test nicht bestanden, nicht übersprungen
        fehler += 1; print("  FEHLER live:", str(e)[:120])
    print(f"ads_kandidaten selbsttest: {'ALLES OK' if not fehler else str(fehler) + ' FEHLER'}")
    return 0 if not fehler else 1


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main(sys.argv[1:]))
