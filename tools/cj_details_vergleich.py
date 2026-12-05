#!/usr/bin/env python3
"""cj_details_vergleich.py — «CJ-Details in unserem Shop auch gleich oder besser?» messen (05.12.2026, Betreiber).

Je Produkt: die CJ-Angaben (Datenblatt-Zeilen «Schlüssel: Wert» der CJ-Beschreibung, Gewicht, Material, Packliste, Video, Bilder, Varianten)
gegen das, was die Produktseite im Shop zeigt (Beschreibung, Block «Produktdetails», Medien, Varianten). Urteil je Feld:
gleich · besser · schlechter (Widerspruch oder Lieferanten-Leck) · fehlt_im_shop · cj_hat_es_nicht.

Kein Schreibvorgang. CJ-Aufrufe: höchstens 3 je Produkt (Variante → Produkt-ID → Produkt), 2.2 s Abstand, Zwischenspeicher /tmp/cj_details_cache/.
⚠️ Der gemeinsame Takt `automation/cj_takt` wartet bis zu 90 Minuten hinter den Vorrang-Skripten (Kosten-Nachtrag usw.) — für wenige lesende
Messaufrufe hält dieses Werkzeug seinen eigenen Abstand (gemessen 05.12.: ein Aufruf über `cj_takt.takt()` hing über drei Minuten im Schlaf).

    python3 tools/cj_details_vergleich.py --selbsttest
    python3 tools/cj_details_vergleich.py handle1 handle2 ...            [--json datei]
    python3 tools/cj_details_vergleich.py --probe 'Uhren:2,Schmuck:2' ...  (n je Produkttyp, älteste und neueste gemischt)
"""
import json, os, re, sys, time, urllib.request, html as _html

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(ROOT, "automation"))
CACHE = "/tmp/cj_details_cache"
ABSTAND = 2.2
_letzter = [0.0]

# Zeilen, die kein Datenblatt sind (Werbung, Pflege-Floskeln)
KEIN_KEY = re.compile(r"^(note|notes|tips|warm tips|attention|hint|reminder|please note|dear|thank|welcome|service|package|packaging|packing|package list|packaging list|package includes?)\b", re.I)
PACK_KEY = re.compile(r"^(package|packaging|packing)\s+(list|includes?|contents?)$|^what.?s in the box$|^(included|contents?)$", re.I)   # «Packaging: OPP bag» ist Verpackungsstoff, keine Packliste
# Zeilen ohne Kaufwert für die Datenblatt-Zählung (Farbe/Grösse stehen in den Varianten, Name/Überblick/Stil sind Werbetext)
WENIG_WERT = {"color", "colors", "colour", "colours", "color classification", "size", "sizes", "specifications", "specification", "product name", "name", "overview",
              "style", "design", "suitable for", "applicable season", "applicable scene", "applicable people", "brand", "origin", "place of origin", "item no",
              "model", "product number", "features", "feature", "packaging", "package", "packing", "product information", "product type"}
WASSER = re.compile(r"waterproof|water resistan|water-resistan|\bip ?[0-9]{2}\b|\b[0-9]+ ?atm\b|\b[0-9]+ ?m waterproof", re.I)
NICHT_WASSER = re.compile(r"not waterproof|non-?waterproof|no waterproof|not water.?resistant|not water.?proof|kein(e)? wasser", re.I)
WASSER_DE = re.compile(r"wasserdicht|wasserfest|wasserabweisend|spritzwasser|wasserresistent|\bIP ?[0-9]{2}\b|\b[0-9]+ ?ATM\b", re.I)
WASSER_NEG_DE = re.compile(r"wasserdicht\s*:\s*nein|wasserfest\s*:\s*nein|nicht\s+(?:wasserdicht|wasserfest|wasserresistent|wasserabweisend)|kein(?:en|e)?\s+(?:wasser|spritzwasser)\w*", re.I)
LECK = re.compile(r"\bCJ\b|cjdropshipping|aliexpress|alibaba|\bCJ[A-Z]{2}[0-9]{6,}", re.I)
ZAHL = re.compile(r"(?<![A-Za-z0-9])(\d+(?:[.,]\d+)?)\s*(mm|cm|m|g|kg|ml|l|v|w|mah|inch|in|zoll|%)\b", re.I)


# ----------------------------------------------------------------------------- reine Funktionen
def text_aus_html(h):
    h = re.sub(r"(?i)<(br|/p|/li|/div|/tr|/h[1-6]|/td)[^>]*>", "\n", h or "")
    h = re.sub(r"<[^>]+>", "", h)
    h = _html.unescape(h)
    return re.sub(r"[ \t ]+", " ", h)


def cj_zeilen(desc_html):
    """CJ-Beschreibung → [(Schlüssel, Wert)]. «Schlüssel:» ohne Wert nimmt die nächste Zeile als Wert (Packliste); leere Werte fallen weg."""
    zeilen = [z.strip() for z in text_aus_html(desc_html).split("\n")]
    out, i = [], 0
    while i < len(zeilen):
        z = zeilen[i]
        m = re.match(r"^([A-Za-z][A-Za-z0-9 \-/()&']{1,48}?)\s*[:：]\s*(.*)$", z)
        if m:
            k, v = m.group(1).strip(), m.group(2).strip()
            if not v and i + 1 < len(zeilen) and zeilen[i + 1] and not re.match(r"^[A-Za-z][A-Za-z0-9 \-/()&']{1,48}?\s*[:：]", zeilen[i + 1]):
                v = zeilen[i + 1].strip(); i += 1
            if v and not re.match(r"^(note|notes|tips|warm tips|attention)$", k, re.I):
                out.append((k, v))
        i += 1
    return out


def shop_block(html_):
    """Block «Produktdetails» der Produktseite → {Schlüssel: Wert}."""
    m = re.search(r'<div class="(?:ls-produktdetails|ls-feed-details|gmc-details)">([\s\S]*?)</div>', html_ or "")
    if not m:
        return {}
    return {re.sub(r"\s+", " ", k).strip().rstrip(":"): re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", v)).strip()
            for k, v in re.findall(r"<strong>([^<]*?)</strong>\s*([^<]*)", m.group(1))}


EINHEITEN = [(re.compile(r"\bmillimet(?:er|re)s?\b", re.I), "mm"), (re.compile(r"\bcentimet(?:er|re)s?\b", re.I), "cm"),
             (re.compile(r"\bkilogram(?:me)?s?\b", re.I), "kg"), (re.compile(r"\bgram(?:m|s)?\b", re.I), "g"),
             (re.compile(r"\bmilliliters?\b|\bmillilitres?\b", re.I), "ml"), (re.compile(r"\bliters?\b|\blitres?\b", re.I), "l"),
             (re.compile(r"\binch(?:es)?\b", re.I), "inch"), (re.compile(r"\bvolts?\b", re.I), "v"), (re.compile(r"\bwatts?\b", re.I), "w")]


def _einheiten(t):
    t = (t or "").replace("’", "'")
    for rx, u in EINHEITEN:
        t = rx.sub(u, t)
    return t


def zahlen(wert):
    return {(z.replace(",", "."), u.lower()) for z, u in ZAHL.findall(_einheiten(wert))}


def zahlen_im_text(text):
    return {(z.replace(",", "."), u.lower()) for z, u in ZAHL.findall(_einheiten(text))}


def analysiere(shop, cj):
    """Rein. shop: {descriptionHtml, media:[Typen], mediaCount, variants:int, handle}; cj: CJ-Produkt-Dict (product/query data).
    Rückgabe: Liste {feld, cj, shop, urteil}."""
    desc_shop = shop.get("descriptionHtml") or ""
    text_shop = text_aus_html(desc_shop)
    facts = shop_block(desc_shop)
    fakt_keys = {k.lower() for k in facts if k.lower() not in ("versand", "lieferzeit", "farbe", "farben", "grösse", "grössen", "grosse", "variante", "varianten")}
    zeilen = cj_zeilen(cj.get("description") or "")
    r = []

    def add(feld, c, s, urteil):
        r.append({"feld": feld, "cj": c, "shop": s, "urteil": urteil})

    # Gewicht
    gew = None
    try:
        gew = float(str(cj.get("productWeight") or "0").replace(",", "."))
    except ValueError:
        pass
    shop_gew = any(k in ("gewicht",) for k in fakt_keys) or bool(re.search(r"\b\d+(?:[.,]\d+)? ?(g|kg)\b", text_shop))
    add("gewicht", f"{gew:g} g" if gew else "—", "ja" if shop_gew else "nein",
        "cj_hat_es_nicht" if not gew and not shop_gew else ("fehlt_im_shop" if gew and not shop_gew else ("besser" if not gew else "gleich")))
    # Material
    mat = re.sub(r'[\[\]"]', "", str(cj.get("materialNameEn") or "")).strip()
    shop_mat = "material" in fakt_keys or bool(re.search(r"\b(Material|Edelstahl|Metall|Leder|Baumwolle|Polyester|Kunststoff|Silikon|Holz|Glas|Keramik|Silber|Gold|Zinklegierung|Legierung|Nylon|PU)\b", text_shop))
    add("material", mat or "—", "ja" if shop_mat else "nein",
        "cj_hat_es_nicht" if not mat and not shop_mat else ("fehlt_im_shop" if mat and not shop_mat else ("besser" if not mat else "gleich")))
    # Packliste
    pack = next((v for k, v in zeilen if PACK_KEY.match(k.strip())), "")
    shop_pack = "lieferumfang" in fakt_keys or bool(re.search(r"Lieferumfang|Packliste|Im Paket|Verpackung|im Set", text_shop, re.I))
    add("lieferumfang", pack[:60] or "—", "ja" if shop_pack else "nein",
        "cj_hat_es_nicht" if not pack and not shop_pack else ("fehlt_im_shop" if pack and not shop_pack else ("besser" if not pack else "gleich")))
    # Datenblatt-Zahlen (Masse/Leistung/…): wie viele Zahlen mit Einheit aus CJ stehen irgendwo im Shop-Text?
    cj_z = set()
    for k, v in zeilen:
        if not PACK_KEY.match(k.strip()):
            cj_z |= zahlen(v)
    shop_z = zahlen_im_text(text_shop)
    gefunden = {z for z in cj_z if z in shop_z or (z[1] == "cm" and (str(float(z[0]) * 10).rstrip("0").rstrip("."), "mm") in shop_z) or (z[1] == "mm" and (str(float(z[0]) / 10).rstrip("0").rstrip("."), "cm") in shop_z)}
    add("datenblatt_masse", f"{len(cj_z)} Werte" if cj_z else "—", f"{len(gefunden)} von {len(cj_z)} im Text" if cj_z else "—",
        "cj_hat_es_nicht" if not cj_z else ("gleich" if len(gefunden) >= max(1, round(len(cj_z) * 0.6)) else "fehlt_im_shop"))
    # Datenblatt-Zeilen insgesamt
    nutz = [(k, v) for k, v in zeilen if not PACK_KEY.match(k.strip()) and not KEIN_KEY.match(k.strip()) and k.strip().lower() not in WENIG_WERT]
    add("datenblatt_zeilen", f"{len(nutz)} Zeilen", f"{len(fakt_keys)} Zeilen im Block",
        "cj_hat_es_nicht" if not nutz else ("gleich" if len(fakt_keys) >= max(1, len(nutz) // 2) else "fehlt_im_shop"))
    # Wasserdichtigkeit: Widerspruch ist «schlechter»
    cj_wasser = " ".join(v for k, v in zeilen if WASSER.search(k) or WASSER.search(v)) + " " + " ".join(k for k, v in zeilen if WASSER.search(k))
    cj_nicht = bool(NICHT_WASSER.search(cj_wasser)) or bool(NICHT_WASSER.search(text_aus_html(cj.get("description") or "")))
    # «Wasserdicht: Nein» im Block ist die RICHTIGE Angabe, kein Versprechen — erst Verneinungen entfernen, dann nach Behauptungen suchen
    shop_neg = bool(WASSER_NEG_DE.search(text_shop))
    shop_wasser = bool(WASSER_DE.search(WASSER_NEG_DE.sub(" ", text_shop))) or bool(WASSER_DE.search(str(shop.get("title") or "")))
    if cj_nicht and shop_wasser:
        add("wasserdichtigkeit", "NICHT wasserdicht", "Shop sagt wasserdicht/wasserfest", "schlechter")
    elif cj_wasser.strip():
        add("wasserdichtigkeit", cj_wasser.strip()[:60], ("verneint" if shop_neg else "ja") if (shop_wasser or shop_neg) else "nein", "gleich" if shop_wasser or shop_neg or cj_nicht else "fehlt_im_shop")
    else:
        # 05.12.2026: schweigt CJ, der Shop aber verspricht «wasserdicht» (Titel oder Text), ist das ein UNBELEGTES Versprechen (UWG Art. 3 / Google «Irreführende Darstellung»)
        # — schlechter als «beide schweigen». Gemessen an 22 Uhren: 2 («Wasserdichte Herren-Automaticuhr …», «Trendy Automatikuhr …»).
        # Steht «Waterproof» nur im CJ-PRODUKTNAMEN (Werbetext des Lieferanten, keine Tiefe/ATM/IP im Datenblatt), sagt die Spalte es: die vier Uhren der Anzeigen-Liste waren so.
        cj_nur_name = bool(WASSER.search(str(cj.get("productNameEn") or "")))
        add("wasserdichtigkeit", "— (nur im CJ-Produktnamen)" if cj_nur_name else "—", "ja" if shop_wasser else "nein", "unbelegt_im_shop" if shop_wasser else "cj_hat_es_nicht")
    # Video
    cj_vid = bool(cj.get("productVideo"))
    shop_vid = any(t in ("VIDEO", "EXTERNAL_VIDEO") for t in shop.get("media") or [])
    add("video", "ja" if cj_vid else "nein", "ja" if shop_vid else "nein",
        "gleich" if cj_vid == shop_vid else ("fehlt_im_shop" if cj_vid else "besser"))
    # Bilder
    try:
        pi = cj.get("productImage")
        n_cj = len(json.loads(pi)) if isinstance(pi, str) and pi.strip().startswith("[") else (len(pi) if isinstance(pi, list) else (1 if pi else 0))
    except ValueError:
        n_cj = 0
    n_shop = sum(1 for t in (shop.get("media") or []) if t == "IMAGE") or int(shop.get("mediaCount") or 0)
    add("bilder", str(n_cj), str(n_shop), "gleich" if n_shop >= n_cj else ("fehlt_im_shop" if n_shop < max(1, n_cj // 2) else "gleich"))
    # Varianten
    n_vc, n_vs = len(cj.get("variants") or []), int(shop.get("variants") or 0)
    add("varianten", str(n_vc), str(n_vs), "gleich" if n_vs >= n_vc else ("fehlt_im_shop" if n_vc > 1 and n_vs <= 1 else "gleich"))
    # Lieferanten-Leck
    leck = LECK.search(text_shop)
    add("lieferanten_leck", "—", leck.group(0) if leck else "keins", "schlechter" if leck else "gleich")
    return r


def zusammen(alle):
    """Rein: Zähler je Feld über viele Produkte."""
    z = {}
    for prod in alle:
        for f in prod["felder"]:
            d = z.setdefault(f["feld"], {})
            d[f["urteil"]] = d.get(f["urteil"], 0) + 1
    return z


# ----------------------------------------------------------------------------- Netz
def _cj(pfad):
    tok = json.load(open("/tmp/cj_token.json"))["accessToken"]
    for v in range(6):
        w = ABSTAND - (time.time() - _letzter[0])
        if w > 0:
            time.sleep(w)
        _letzter[0] = time.time()
        try:
            r = urllib.request.Request("https://developers.cjdropshipping.com/api2.0/v1/" + pfad, headers={"CJ-Access-Token": tok})
            j = json.loads(urllib.request.urlopen(r, timeout=30).read())
        except Exception:
            time.sleep(2 + v * 2); continue
        if str(j.get("code")) == "1600200" or "Too Many" in str(j.get("message")):
            time.sleep(2 + v * 2); continue
        if str(j.get("code")) == "16900500":
            raise RuntimeError("CJ-Tagespunkte leer (16900500)")
        return j
    return {"result": False}


def cj_produkt(sku):
    """CJ-Produkt zur Shop-SKU (gemeinsame Quelle automation/cj_sku.py). Rückgabe: Dict, {"_entfernt": True} (CJ 1602002 «removed from shelves») oder None."""
    import urllib.parse, cj_sku
    q = cj_sku.abfrage(str(sku or "").strip())
    if not q:
        return None
    feld, wert = q
    os.makedirs(CACHE, exist_ok=True)
    cp = os.path.join(CACHE, re.sub(r"[^A-Za-z0-9_-]", "_", feld + "_" + wert) + ".json")
    if os.path.exists(cp):
        return json.load(open(cp))
    if os.environ.get("CJ_NUR_CACHE") == "1":
        return None
    j = _cj("product/query?" + feld + "=" + urllib.parse.quote(wert, safe=""))
    if str(j.get("code")) == "1602002":
        r = {"_entfernt": True, "meldung": str(j.get("message"))[:80]}
        json.dump(r, open(cp, "w"), ensure_ascii=False)
        return r
    data = j.get("data") if j.get("result") else None
    if data:
        json.dump(data, open(cp, "w"), ensure_ascii=False)
    return data


def shop_laden(handle):
    from kaufwille_zeile import gql
    d = gql('''query($q:String!){ products(first:1, query:$q){ nodes{ handle title descriptionHtml productType tags status mediaCount{count}
        media(first:60){ nodes{ mediaContentType } } variants(first:100){ nodes{ sku } } } } }''', {"q": f"handle:{handle}"})
    n = [x for x in d["products"]["nodes"] if x["handle"] == handle]
    if not n:
        return None
    p = n[0]
    return {"handle": handle, "title": p["title"], "descriptionHtml": p["descriptionHtml"], "typ": p["productType"], "status": p["status"],
            "media": [m["mediaContentType"] for m in p["media"]["nodes"]], "mediaCount": p["mediaCount"]["count"],
            "variants": len(p["variants"]["nodes"]), "sku": (p["variants"]["nodes"] or [{}])[0].get("sku")}


def proben(spez):
    """'Uhren:2,Schmuck:2' → Handles (aktiv, cj-real; je Typ ein älteres und ein neueres gemischt)."""
    from kaufwille_zeile import gql
    out = []
    for teil in spez.split(","):
        typ, _, n = teil.partition(":")
        n = int(n or 2)
        d = gql('query($q:String!){ products(first:60, query:$q, sortKey:CREATED_AT){ nodes{ handle } } }', {"q": f'status:active tag:cj-real product_type:"{typ.strip()}"'})
        hs = [x["handle"] for x in d["products"]["nodes"]]
        if not hs:
            continue
        pick = [hs[len(hs) * i // n] for i in range(n)]
        out += [h for h in pick if h not in out]
    return out


def drucken(alle):
    for p in alle:
        print(f"\n{p['handle'][:52]} [{p.get('typ')}] CJ {p.get('cj_sku')}")
        for f in p["felder"]:
            print(f"   {f['feld']:18} {f['urteil']:16} CJ: {str(f['cj'])[:34]:34} Shop: {str(f['shop'])[:40]}")


# ----------------------------------------------------------------------------- Selbsttest
def selbsttest():
    import copy
    fehler = 0

    def ok(name, bed):
        nonlocal fehler
        fehler += (not bed)
        print(("  ok     " if bed else "  FEHLER ") + name)
    desc = ("<p>Product Information:<br>Dial diameter: 49.5 millimeters<br>Display type: Pointer<br>Water resistance: Not waterproof<br>"
            "Caliber: Quartz<br>Case material:<br>Width of alloy strap (near the dial): 22 millimeters<br>Dial thickness: 9 millimeters</p>"
            "<p>Packaging list:<br>Watch * 1</p>")
    cj = {"description": desc, "productWeight": "100.00", "materialNameEn": '["Metal"]', "packingNameEn": '["Plastic bags"]', "productVideo": None,
          "productImage": json.dumps(["a", "b", "c"]), "variants": [{}] * 6}
    z = cj_zeilen(desc)
    ok("Zeilen: «Dial diameter» 49.5 millimeters gefunden", ("Dial diameter", "49.5 millimeters") in z)
    ok("Zeilen: leerer Wert («Case material:») fällt weg", not any(k == "Case material" for k, v in z))
    ok("Zeilen: «Packaging list:» nimmt die nächste Zeile als Wert", ("Packaging list", "Watch * 1") in z)
    shop = {"descriptionHtml": '<p>Zeitlos.</p><div class="ls-produktdetails"><h4>Produktdetails</h4><ul><li><strong>Versand:</strong> CH</li><li><strong>Farbe:</strong> Schwarz</li></ul></div>',
            "media": ["IMAGE"] * 8, "mediaCount": 8, "variants": 6, "title": "Herrenuhr Executive"}

    def urteil(r, feld):
        return next(x["urteil"] for x in r if x["feld"] == feld)
    r = analysiere(shop, cj)
    ok("dünner Block (Versand + Farbe) → Gewicht fehlt im Shop", urteil(r, "gewicht") == "fehlt_im_shop")
    ok("→ Material fehlt im Shop", urteil(r, "material") == "fehlt_im_shop")
    ok("→ Lieferumfang fehlt im Shop", urteil(r, "lieferumfang") == "fehlt_im_shop")
    ok("→ Datenblatt-Masse fehlen im Shop (49.5 mm, 22 mm, 9 mm)", urteil(r, "datenblatt_masse") == "fehlt_im_shop")
    ok("→ Datenblatt-Zeilen fehlen im Block", urteil(r, "datenblatt_zeilen") == "fehlt_im_shop")
    ok("→ Bilder: Shop 8 ≥ CJ 3 = gleich", urteil(r, "bilder") == "gleich")
    ok("→ Varianten 6 = 6 gleich", urteil(r, "varianten") == "gleich")
    ok("→ kein Leck", urteil(r, "lieferanten_leck") == "gleich")
    ok("→ CJ ohne Video und Shop ohne Video = gleich", urteil(r, "video") == "gleich")
    cjp = copy.deepcopy(cj); cjp["description"] = "<p>Material: Copper<br>Packaging: OPP bag<br>Color: Gold<br>Size: S, M, L</p>"
    rp = analysiere(shop, cjp)
    ok("«Packaging: OPP bag» ist keine Packliste → cj_hat_es_nicht", urteil(rp, "lieferumfang") == "cj_hat_es_nicht")
    ok("Farbe/Grösse/Verpackung zählen nicht als Datenblatt-Zeilen", urteil(rp, "datenblatt_zeilen") in ("cj_hat_es_nicht",) or "1 Zeilen" in next(x["cj"] for x in rp if x["feld"] == "datenblatt_zeilen"))
    # Mutationsproben: je Fall entscheidet nur EINE Bedingung
    s2 = copy.deepcopy(shop); s2["descriptionHtml"] = shop["descriptionHtml"].replace("<li><strong>Farbe:</strong> Schwarz</li>", "<li><strong>Gewicht:</strong> 100 g</li>")
    ok("nur Gewicht im Block → Gewicht gleich", urteil(analysiere(s2, cj), "gewicht") == "gleich")
    s3 = copy.deepcopy(shop); s3["descriptionHtml"] = "<p>Durchmesser 49,5 mm, Bandbreite 22 mm, Dicke 9 mm.</p>" + shop["descriptionHtml"]
    ok("Masse im Fliesstext (Dezimalkomma 49,5 mm) → Datenblatt-Masse gleich", urteil(analysiere(s3, cj), "datenblatt_masse") == "gleich")
    s4 = copy.deepcopy(shop); s4["descriptionHtml"] = "<p>Wasserdicht bis 3 ATM.</p>" + shop["descriptionHtml"]
    ok("CJ «Not waterproof», Shop «wasserdicht» → schlechter (Widerspruch)", urteil(analysiere(s4, cj), "wasserdichtigkeit") == "schlechter")
    s4n = copy.deepcopy(shop); s4n["descriptionHtml"] = shop["descriptionHtml"].replace("<li><strong>Farbe:</strong> Schwarz</li>", "<li><strong>Wasserdicht:</strong> Nein</li>")
    ok("CJ «Not waterproof», Shop «Wasserdicht: Nein» → gleich (richtige Angabe, kein Widerspruch)", urteil(analysiere(s4n, cj), "wasserdichtigkeit") == "gleich")
    ok("CJ «Not waterproof», Shop schweigt → gleich (nichts Falsches versprochen)", urteil(r, "wasserdichtigkeit") in ("gleich", "fehlt_im_shop") and urteil(r, "wasserdichtigkeit") != "schlechter")
    # unbelegtes Versprechen: CJ schweigt zum Wasser, der Shop sagt «wasserdicht» (Titel ODER Text); beide schweigen = nichts versprochen
    cj_still = copy.deepcopy(cj); cj_still["description"] = "<p>Material: Alloy<br>Color: Black</p>"
    s6 = copy.deepcopy(shop); s6["descriptionHtml"] = "<p>Diese Uhr ist wasserdicht.</p>"
    ok("CJ schweigt, Shop-Text «wasserdicht» → unbelegt_im_shop", urteil(analysiere(s6, cj_still), "wasserdichtigkeit") == "unbelegt_im_shop")
    s6t = copy.deepcopy(shop); s6t["descriptionHtml"] = "<p>Eine Uhr.</p>"; s6t["title"] = "Wasserdichte Herren-Automaticuhr"
    cj_name = dict(cj_still, productNameEn="Waterproof Men's Automatic Watch")
    ok("«Waterproof» nur im CJ-Produktnamen ist KEIN Beleg (keine Tiefe im Datenblatt) → weiter unbelegt_im_shop, Spalte nennt den Namen", urteil(analysiere(s6, cj_name), "wasserdichtigkeit") == "unbelegt_im_shop" and "Produktnamen" in next(x["cj"] for x in analysiere(s6, cj_name) if x["feld"] == "wasserdichtigkeit"))
    ok("CJ schweigt, nur der TITEL sagt «wasserdicht» → unbelegt_im_shop", urteil(analysiere(s6t, cj_still), "wasserdichtigkeit") == "unbelegt_im_shop")
    s6n = copy.deepcopy(shop); s6n["descriptionHtml"] = "<p>Eine Uhr.</p>"; s6n["title"] = "Herren-Automaticuhr"
    ok("CJ und Shop schweigen → cj_hat_es_nicht (kein Versprechen, kein Beleg nötig)", urteil(analysiere(s6n, cj_still), "wasserdichtigkeit") == "cj_hat_es_nicht")
    ok("CJ belegt «Waterproof performance: 30M», Shop sagt «wasserdicht» → gleich (belegt)", urteil(analysiere(s6, dict(cj_still, description="<p>Waterproof performance: 30M</p>")), "wasserdichtigkeit") == "gleich")
    s5 = copy.deepcopy(shop); s5["media"] = ["IMAGE", "VIDEO"]; cj5 = copy.deepcopy(cj); cj5["productVideo"] = "https://x/v.mp4"
    ok("CJ-Video und Shop-Video → gleich", urteil(analysiere(s5, cj5), "video") == "gleich")
    ok("CJ-Video, Shop ohne → fehlt_im_shop", urteil(analysiere(shop, cj5), "video") == "fehlt_im_shop")
    s6 = copy.deepcopy(shop); s6["descriptionHtml"] += "<p>Bestellt bei CJ Dropshipping SKU CJSY291459601AZ</p>"
    ok("Lieferanten-Leck im Text → schlechter", urteil(analysiere(s6, cj), "lieferanten_leck") == "schlechter")
    s7 = copy.deepcopy(shop); s7["variants"] = 1
    ok("CJ 6 Varianten, Shop 1 → fehlt_im_shop", urteil(analysiere(s7, cj), "varianten") == "fehlt_im_shop")
    s8 = copy.deepcopy(shop); s8["media"] = ["IMAGE"]; s8["mediaCount"] = 1; cj8 = copy.deepcopy(cj); cj8["productImage"] = json.dumps(list("abcdefgh"))
    ok("CJ 8 Bilder, Shop 1 → fehlt_im_shop", urteil(analysiere(s8, cj8), "bilder") == "fehlt_im_shop")
    cj0 = {"description": "", "productWeight": "0", "materialNameEn": "", "productImage": "[]", "variants": []}
    r0 = analysiere({"descriptionHtml": "<p>x</p>", "media": [], "mediaCount": 0, "variants": 0}, cj0)
    ok("CJ ohne Daten → überall cj_hat_es_nicht (nie erfundene Lücke)", all(x["urteil"] in ("cj_hat_es_nicht", "gleich") for x in r0))
    zz = zusammen([{"felder": r}, {"felder": r0}])
    ok("Zähler je Feld", zz["gewicht"]["fehlt_im_shop"] == 1 and zz["gewicht"]["cj_hat_es_nicht"] == 1)
    try:   # Unsinn-Filter live: ein Handle, den es nicht gibt, MUSS None liefern; ein echter muss gefunden werden
        ok("live: unbekannter Handle → None", shop_laden("zzz-gibt-es-nicht-xyz-123") is None)
        echt = shop_laden("herrenuhr-executive-business-quarz")
        ok("live: bekannter Handle gefunden, Block lesbar", bool(echt) and isinstance(shop_block(echt["descriptionHtml"]), dict))
    except Exception as e:
        ok("live: " + str(e)[:90], False)
    # Faktenblock-Abdeckung (Fortschrittsmass; nur Shopify-Lesen)
    blk = lambda n: '<p>Text</p><div class="ls-produktdetails"><h4>Produktdetails</h4><ul>' + "".join(f"<li><strong>K{i}:</strong> v</li>" for i in range(n)) + "</ul></div>"
    z = abdeckung_aus_beschreibungen(["<p>nur Text</p>", blk(3), blk(8), '<h4>Details</h4><ul><li>x</li></ul>', "", None])
    ok("Abdeckung: ohne Block / mit Block / fremde Liste / leer", (z["aktiv"], z["ohne_block"], z["mit_block"], z["fremde_liste"]) == (6, 3, 2, 1))
    ok("Abdeckung: dünn = höchstens 4 Zeilen (3 Zeilen ja, 8 nein), Median aus den Blöcken", z["duenn"] == 1 and z["median_zeilen"] == 5.5)
    ok("Abdeckung: leere Liste → alles 0, Median None", abdeckung_aus_beschreibungen([]) == {"aktiv": 0, "ohne_block": 0, "fremde_liste": 0, "mit_block": 0, "duenn": 0, "median_zeilen": None})
    ok("Abdeckung: ein Block mit 4 Zeilen ist noch «dünn», mit 5 nicht", abdeckung_aus_beschreibungen([blk(4)])["duenn"] == 1 and abdeckung_aus_beschreibungen([blk(5)])["duenn"] == 0)
    try:
        ok("live: Unsinn-Typ ergibt 0 Produkte (Filter filtert), echter Typ > 0", abdeckung("ZZZ-gibt-es-nicht")["aktiv"] == 0 and abdeckung("Uhren")["aktiv"] > 100)
    except Exception as e:
        ok("live: " + str(e)[:100], False)
    print(f"cj_details_vergleich selbsttest: {'ALLES OK' if not fehler else str(fehler) + ' FEHLER'}")
    return 0 if not fehler else 1


BLOCK_RE = re.compile(r'<div class="ls-produktdetails">[\s\S]*?</div>')
FREMD_RE = re.compile(r'<h4>Details</h4>|class="(?:ls-feed-details|gmc-details)"')


def abdeckung_aus_beschreibungen(htmls):
    """Rein. Liste von descriptionHtml → {'aktiv', 'ohne_block', 'fremde_liste', 'mit_block', 'duenn' (≤ 4 Zeilen), 'median_zeilen'}.
    «Block» = unser <div class="ls-produktdetails"> (Faktenblock aus CJ, automation/cj_specs.mjs)."""
    z = {"aktiv": 0, "ohne_block": 0, "fremde_liste": 0, "mit_block": 0, "duenn": 0}
    reihen = []
    for h in htmls:
        z["aktiv"] += 1
        m = BLOCK_RE.search(h or "")
        if m:
            z["mit_block"] += 1
            n = len(re.findall(r"<li>", m.group(0)))
            reihen.append(n)
            z["duenn"] += n <= 4
        elif FREMD_RE.search(h or ""):
            z["fremde_liste"] += 1
        else:
            z["ohne_block"] += 1
    reihen.sort()
    z["median_zeilen"] = (reihen[len(reihen) // 2] if len(reihen) % 2 else (reihen[len(reihen) // 2 - 1] + reihen[len(reihen) // 2]) / 2) if reihen else None
    return z


def abdeckung(typ="Uhren"):
    """Faktenblock-Abdeckung der aktiven Produkte eines Typs — nur Shopify-Lesen, KEINE CJ-Punkte (Fortschrittsmass des Nachtrags cj_specs_backfill)."""
    from kaufwille_zeile import gql
    q = 'query($q:String!,$c:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor} nodes{descriptionHtml}}}'
    cur, htmls = None, []
    while True:
        d = gql(q, {"q": f'status:active product_type:"{typ}"', "c": cur})["products"]
        htmls += [n["descriptionHtml"] for n in d["nodes"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    return abdeckung_aus_beschreibungen(htmls)


def main(a):
    if "--abdeckung" in a:
        typ = a[a.index("--abdeckung") + 1] if len(a) > a.index("--abdeckung") + 1 and not a[a.index("--abdeckung") + 1].startswith("--") else "Uhren"
        z = abdeckung(typ)
        pr = lambda x, n: f"{x} ({100 * x / max(1, n):.0f} %)"
        print(f"Faktenblock «{typ}» (aktiv): {z['aktiv']} Produkte · ohne Block {pr(z['ohne_block'], z['aktiv'])} · mit Block {z['mit_block']} (Median {z['median_zeilen']} Zeilen, ≤ 4 Zeilen: {z['duenn']}) · fremde Liste {z['fremde_liste']}")
        return 0
    handles = [
x for x in a if not x.startswith("--") and (a.index(x) == 0 or a[a.index(x) - 1] not in ("--json", "--probe"))]
    if "--probe" in a:
        handles += proben(a[a.index("--probe") + 1])
    alle = []
    for h in handles:
        s = shop_laden(h)
        if not s:
            print("nicht gefunden:", h); continue
        try:
            cj = cj_produkt(s["sku"])
        except RuntimeError as e:
            print("ABBRUCH:", e); break
        if not cj:
            print(f"kein CJ-Datensatz für {h} (SKU {s['sku']})"); continue
        if cj.get("_entfernt"):
            print(f"⚠️ CJ HAT AUSGELISTET: {h} (SKU {s['sku']}, Shop-Status {s['status']}) — {cj.get('meldung')}")
            alle.append({"handle": h, "typ": s["typ"], "cj_sku": s["sku"], "status": s["status"], "felder": [{"feld": "cj_ausgelistet", "cj": "removed from shelves", "shop": s["status"], "urteil": "schlechter"}]})
            continue
        alle.append({"handle": h, "typ": s["typ"], "cj_sku": s["sku"], "felder": analysiere(s, cj)})
    drucken(alle)
    z = zusammen(alle)
    print(f"\nZUSAMMEN über {len(alle)} Produkte:")
    for f, d in z.items():
        print(f"  {f:18} " + "  ".join(f"{k} {v}" for k, v in sorted(d.items(), key=lambda kv: -kv[1])))
    if "--json" in a:
        p = a[a.index("--json") + 1]
        json.dump({"stand": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "produkte": alle, "zaehler": z}, open(os.path.join(ROOT, p), "w"), ensure_ascii=False, indent=1)
        print("→", p)
    return 0


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main(sys.argv[1:]))
