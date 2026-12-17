#!/usr/bin/env python3
"""neuimport_reste_1712.py — Reste aus dropship/NEUIMPORT-QUALITAET-1712.md (Abschnitt «Reste 17.12.»).

Jede Klasse: Trockenlauf (Standard) → Sicherung dropship/neuimport-1712/reste_vorher.jsonl → SCHARF=1 → Rücklesen.

  drei [EXPORT]   Dreistellige Grösse im Farbwert («Lila-200.», «Grau-100 / 73», «Schwarz-175»). Regel = punktgroesse_regel.json
                  «drei» (dieselbe wie im Importer, lib/punktgroesse.mjs dreiGroesse). Mit Grösse-Option: Farbe/Grösse trennen.
                  Ohne Grösse-Option: Grösse-Option anlegen — nur wenn JEDER Farbwert die Form «Farbe-NNN» hat und das
                  Produkt nur die eine Option trägt (sonst gemeldet, nicht angefasst).
  kollision       Herren-Schnürschuh: doppelte Punkt-Varianten (CJ «Grau-42» und «Grau-42.») → löschen nur ohne Bestellbezug.
  zurueck         Sicherung rückwärts einspielen (nur Optionswerte/Preise; gelöschte Varianten nicht).
"""
import json, os, re, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from kaufwille_zeile import gql  # noqa: E402
import punktgroesse as pg  # noqa: E402

REPO = os.path.dirname(HIER)
SICHERUNG = os.path.join(REPO, "dropship", "neuimport-1712", "reste_vorher.jsonl")
SCHARF = os.environ.get("SCHARF") == "1"
DREI_WERT = re.compile(r"^(.*?[^\d\s·–\-,])\s*[-–,]\s*(\d{3})\.?$")


def sichern(klasse, eintrag):
    os.makedirs(os.path.dirname(SICHERUNG), exist_ok=True)
    eintrag = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "klasse": klasse, **eintrag}
    with open(SICHERUNG, "a", encoding="utf-8") as f:
        f.write(json.dumps(eintrag, ensure_ascii=False) + "\n")


Q_P = """query($i:ID!){product(id:$i){id title status tags productType category{fullName} options{id name optionValues{id name}}
 variants(first:250){nodes{id sku selectedOptions{name value} metafields(first:5,namespace:"mm-google-shopping"){nodes{key value}}}}}}"""


def live(pid):
    p = gql(Q_P, {"i": pid})["product"]
    if p:
        p["variants"] = p["variants"]["nodes"]
    return p


def kontext(p):
    return " ".join([p.get("title") or "", " ".join(p.get("tags") or []), p.get("productType") or "",
                     (p.get("category") or {}).get("fullName") or ""])


def drei_wert(w, ctx):
    m = DREI_WERT.match(str(w or "").strip())
    if not m or not pg.drei_groesse(m.group(2), ctx + " " + DEUTSCH_KONTEXT(ctx)):
        return None
    return [m.group(1).strip(), m.group(2)]


def DEUTSCH_KONTEXT(ctx):
    # deutsche Komposita (Hausschuhe, Lauflernschuhe, Babykleidchen) haben keine Wortgrenze vor «schuh» → als Schlagwort ergänzen
    t = ctx.lower()
    hits = [w for w in ("schuh", "sandal", "stiefel", "slipper", "baby", "kinder", "mädchen", "jungen", "strampler", "jacke",
                        "hemd", "pullover", "sakko", "cardigan", "polo", "kleid", "hose", "overall", "body", "set", "anzug",
                        "badeanzug", "pyjama", "shirt", "sweater") if w in t]
    return " ".join({"schuh": "shoes", "sandal": "sandals", "stiefel": "boots", "slipper": "slippers"}.get(h, "kids" if h in (
        "kinder", "mädchen", "jungen", "strampler", "body", "baby") else "clothing") for h in hits)


def plane_drei(p):
    """→ (modus, aenderungen, gemeldet). modus 'trennen' (Grösse-Option da) | 'anlegen' (nur Farbe-Option)."""
    if pg.POD_TAG in (p.get("tags") or []):
        return None, [], [("*", "POD")]
    namen = [o["name"] for o in p["options"]]
    fo = next((n for n in namen if pg.FARB_OPT.match(n)), None)
    go = next((n for n in namen if pg.GR_OPT.match(n)), None)
    if not fo:
        return None, [], []
    ctx = kontext(p)
    sel = lambda v: {s["name"]: s["value"] for s in v["selectedOptions"]}
    treffer = [v for v in p["variants"] if drei_wert(sel(v).get(fo), ctx)]
    if not treffer:
        return None, [], []
    if go:
        gr_werte = [x["name"] for x in [o for o in p["options"] if o["name"] == go][0]["optionValues"]]
        belegt = {tuple(sorted(sel(v).items())) for v in p["variants"] if v not in treffer}
        aend, gem = [], []
        for v in treffer:
            alt = sel(v)
            f, nn = drei_wert(alt[fo], ctx)
            neu = dict(alt); neu[fo] = pg.farbe_de(f); neu[go] = pg.gr_schreibweise(nn, gr_werte)
            k = tuple(sorted(neu.items()))
            if k in belegt:
                gem.append((v["id"], f"Kollision {neu[fo]} / {neu[go]}")); continue
            belegt.add(k)
            aend.append({"id": v["id"], "alt": alt, "neu": neu})
        return "trennen", aend, gem
    if len(namen) != 1:
        return None, [], [("*", f"weitere Option {namen} — nicht eindeutig")]
    if len(treffer) != len(p["variants"]):
        rest = [sel(v)[fo] for v in p["variants"] if v not in treffer][:3]
        return None, [], [("*", f"nicht alle Farbwerte «Farbe-NNN» ({rest}) — nicht eindeutig")]
    aend, belegt = [], set()
    for v in treffer:
        alt = sel(v)
        f, nn = drei_wert(alt[fo], ctx)
        neu = {fo: pg.farbe_de(f), "Grösse": nn}
        k = (neu[fo], nn)
        if k in belegt:
            return None, [], [("*", f"Kollision {k} — nicht eindeutig")]
        belegt.add(k)
        aend.append({"id": v["id"], "alt": alt, "neu": neu})
    return "anlegen", aend, []


M_V = pg.M_V
M_OC = """mutation($p:ID!,$o:[OptionCreateInput!]!){productOptionsCreate(productId:$p,options:$o,variantStrategy:LEAVE_AS_IS){userErrors{field message code}}}"""


def heilen_drei(ids):
    s = {"produkte": 0, "varianten": 0, "angelegt": 0, "gemeldet": 0, "fehler": 0}
    for pid in ids:
        p = live(pid)
        if not p or p["status"] != "ACTIVE":
            continue
        modus, aend, gem = plane_drei(p)
        for vid, grund in gem:
            s["gemeldet"] += 1
            print(f"  · {p['title'][:50]}: {grund}")
        if not aend:
            continue
        s["produkte"] += 1; s["varianten"] += len(aend); s["angelegt"] += modus == "anlegen"
        print(f"{'SCHARF' if SCHARF else 'TROCKEN'} [{modus}] {p['title'][:50]} ({len(aend)}): "
              + ", ".join(f"{list(a['alt'].values())} → {list(a['neu'].values())}" for a in aend[:2]))
        if not SCHARF:
            continue
        mf_alt = {v["id"]: {m["key"]: m["value"] for m in v["metafields"]["nodes"]} for v in p["variants"]}
        sichern("drei", {"produkt": pid, "titel": p["title"], "modus": modus,
                         "optionen_vorher": [o["name"] for o in p["options"]],
                         "varianten": [{"id": a["id"], "alt": a["alt"], "neu": a["neu"], "mf": mf_alt.get(a["id"], {})} for a in aend]})
        fo = next(n for n in aend[0]["neu"] if pg.FARB_OPT.match(n))
        go = next(n for n in aend[0]["neu"] if pg.GR_OPT.match(n))
        if modus == "anlegen":
            werte = sorted({a["neu"][go] for a in aend}, key=int)
            e = gql(M_OC, {"p": pid, "o": [{"name": go, "values": [{"name": w} for w in werte]}]})["productOptionsCreate"]["userErrors"]
            if e:
                print(f"  ⚠️ Option anlegen: {e[:1]}"); s["fehler"] += 1; continue
        inp = [{"id": a["id"], "optionValues": [{"optionName": k, "name": v} for k, v in a["neu"].items()]} for a in aend]
        r = gql(M_V, {"p": pid, "v": inp})["productVariantsBulkUpdate"]
        if r["userErrors"]:
            print(f"  ⚠️ FEHLER {r['userErrors'][:2]}"); s["fehler"] += 1; continue
        hat_color = any("color" in m for m in mf_alt.values())
        mfs = []
        for a in aend:
            mfs.append({"ownerId": a["id"], "namespace": "mm-google-shopping", "key": "size", "type": "single_line_text_field",
                        "value": a["neu"][go].replace("Gr. ", "")})
            if hat_color:
                mfs.append({"ownerId": a["id"], "namespace": "mm-google-shopping", "key": "color", "type": "single_line_text_field",
                            "value": a["neu"][fo]})
        for i in range(0, len(mfs), 25):
            e = gql(pg.M_MF, {"m": mfs[i:i + 25]})["metafieldsSet"]["userErrors"]
            if e:
                print(f"  ⚠️ Metafeld {e[:1]}")
        pg._verwaiste_weg(pid)
        groessen_sortieren(pid, go)
        z = live(pid)
        sel = {v["id"]: {x["name"]: x["value"] for x in v["selectedOptions"]} for v in z["variants"]}
        ok = all(sel.get(a["id"]) == a["neu"] if modus == "trennen" else
                 {k: sel.get(a["id"], {}).get(k) for k in a["neu"]} == a["neu"] for a in aend)
        print(f"  {'✓ zurückgelesen' if ok else '⚠️ RÜCKLESEN ABWEICHEND'}")
        s["fehler"] += 0 if ok else 1
    print(f"DREI FERTIG: {s['produkte']} Produkte ({s['angelegt']} Grösse-Option angelegt) · {s['varianten']} Varianten · "
          f"{s['gemeldet']} gemeldet · {s['fehler']} Fehler" + ("" if SCHARF else " (trocken)"))
    return s


M_REORDER = """mutation($p:ID!,$o:[OptionReorderInput!]!){productOptionsReorder(productId:$p,options:$o){userErrors{field message}}}"""


def groessen_sortieren(pid, go):
    """Grösse-Werte numerisch ordnen (Shopify hängt neue Werte hinten an bzw. übernimmt die Variantenreihenfolge)."""
    opts = gql(pg.Q_OPT, {"i": pid})["product"]["options"]
    o = next((x for x in opts if x["name"] == go), None)
    if not o:
        return
    werte = [x["name"] for x in o["optionValues"]]
    zahl = lambda w: int(re.sub(r"\D", "", w) or 0) if re.fullmatch(r"(Gr\. )?\d{1,3}", w) else None
    if any(zahl(w) is None for w in werte):
        return
    soll = sorted(werte, key=zahl)
    if soll == werte:
        return
    e = gql(M_REORDER, {"p": pid, "o": [{"name": n["name"], **({"values": [{"name": w} for w in soll]} if n["name"] == go else {})}
                                          for n in opts]})["productOptionsReorder"]["userErrors"]
    if e:
        print(f"  ⚠️ sortieren: {e[:1]}")


def kandidaten_drei(pfad):
    ids = []
    for z in open(pfad, encoding="utf-8"):
        try:
            p = json.loads(z)
        except ValueError:
            continue
        if p.get("status", "ACTIVE") != "ACTIVE":
            continue
        for o in p.get("options") or []:
            werte = [x["name"] for x in o.get("optionValues") or []] or o.get("values") or []
            if pg.FARB_OPT.match(o.get("name", "")) and any(DREI_WERT.match(w or "") for w in werte):
                ids.append(p["id"]); break
    return ids


def selbsttest():
    f = []
    P = lambda t, opts, vs, tags=(): {"title": t, "tags": list(tags), "options": [{"name": n, "optionValues": [{"name": w} for w in ws]} for n, ws in opts],
                                      "variants": [{"id": f"v{i}", "selectedOptions": [{"name": n, "value": w} for n, w in s]} for i, s in enumerate(vs)]}
    m, a, g = plane_drei(P("Zweiteiliges Kinder-Set mit Hose", [("Farbe", ["Grau", "Grau-100"]), ("Grösse", ["73", "80"])],
                           [[("Farbe", "Grau"), ("Grösse", "73")], [("Farbe", "Grau"), ("Grösse", "80")], [("Farbe", "Grau-100"), ("Grösse", "73")]]))
    if m != "trennen" or [x["neu"] for x in a] != [{"Farbe": "Grau", "Grösse": "100"}]:
        f.append(f"trennen: {m} {a} {g}")
    m, a, g = plane_drei(P("Kork-Babyschuhe für Mädchen", [("Farbe", ["Lila-130", "Lila-140."])],
                           [[("Farbe", "Lila-130")], [("Farbe", "Lila-140.")]]))
    if m != "anlegen" or [x["neu"] for x in a] != [{"Farbe": "Lila", "Grösse": "130"}, {"Farbe": "Lila", "Grösse": "140"}]:
        f.append(f"anlegen: {m} {a} {g}")
    m, a, g = plane_drei(P("Grüner Tischläufer", [("Ausführung", ["Quasten · 35–120"])], [[("Ausführung", "Quasten · 35–120")]]))
    if a:
        f.append("Tischläufer angefasst")
    m, a, g = plane_drei(P("LED Lampe", [("Farbe", ["Weiss-200"])], [[("Farbe", "Weiss-200")]]))
    if a:
        f.append("Lampe ohne Kontext angefasst")
    m, a, g = plane_drei(P("Kinder Sandalen", [("Farbe", ["Rosa, 130", "Pink-Muster 170"])], [[("Farbe", "Rosa, 130")], [("Farbe", "Pink-Muster 170")]]))
    if a or not g:
        f.append(f"gemischt nicht gemeldet: {a} {g}")
    m, a, g = plane_drei(P("Herren Sandalen", [("Farbe", ["Schwarz-338"])], [[("Farbe", "Schwarz-338")]]))
    if a:
        f.append("338 angefasst")
    if f:
        print("RESTE-TEST: ROT\n  " + "\n  ".join(f)); return 1
    print("RESTE-TEST: 6 von 6 grün"); return 0


# ───────────── Kollision (Herren-Schnürschuh) ─────────────
Q_ORD = """query($q:String){orders(first:20,query:$q){nodes{name lineItems(first:50){nodes{sku variant{id}}}}}}"""


Q_KOLL = """query($i:ID!){product(id:$i){id title createdAt variants(first:250){nodes{id sku price inventoryPolicy selectedOptions{name value}
 inventoryItem{unitCost{amount}}}}}}"""
M_VDEL = """mutation($p:ID!,$v:[ID!]!){productVariantsBulkDelete(productId:$p,variantsIds:$v){userErrors{field message}}}"""


def kollision(pid):
    """Punkt-Variante, deren SKU ohne Punkt schon als eigene Variante existiert (CJ führt «Grey-42» UND «Grey-42.»)."""
    p = gql(Q_KOLL, {"i": pid})["product"]
    vs = p["variants"]["nodes"]
    skus = {v["sku"] for v in vs}
    doppelt = [v for v in vs if v["sku"].endswith(".") and v["sku"][:-1] in skus]
    print(f"{p['title']}: {len(doppelt)} doppelte Punkt-Varianten")
    weg = []
    for v in doppelt:
        seit = p["createdAt"][:10]
        o = gql(Q_ORD, {"q": f'sku:"{v["sku"]}" created_at:>={seit}'})["orders"]["nodes"]
        o2 = gql(Q_ORD, {"q": f'created_at:>={seit}'})["orders"]["nodes"]
        bezug = [x["name"] for x in o + o2 for li in x["lineItems"]["nodes"]
                 if (li.get("variant") or {}).get("id") == v["id"] or li.get("sku") == v["sku"]]
        print(f"  {v['sku']} {[s['value'] for s in v['selectedOptions']]} Bestellbezug: {sorted(set(bezug)) or 'keiner'}")
        if not bezug:
            weg.append(v)
    if not weg or not SCHARF:
        print(f"  {'TROCKEN' if not SCHARF else 'nichts'}: {len(weg)} würden entfernt"); return p
    sichern("kollision", {"produkt": pid, "titel": p["title"], "entfernt": weg})
    e = gql(M_VDEL, {"p": pid, "v": [v["id"] for v in weg]})["productVariantsBulkDelete"]["userErrors"]
    if e:
        print(f"  ⚠️ {e[:1]}"); return p
    pg._verwaiste_weg(pid)
    z = gql(Q_KOLL, {"i": pid})["product"]["variants"]["nodes"]
    rest = {v["id"] for v in z}
    print(f"  {'✓ zurückgelesen: ' + str(len(weg)) + ' entfernt, ' + str(len(z)) + ' Varianten' if not rest & {v['id'] for v in weg} else '⚠️ noch da'}")
    return p


# ───────────── Kategorie (3 Rest-Neuimporte vom Typ «Trend-Produkt», KI-Heiler setzte aus: kein Zweitprüfer frei) ─────────────
KATEGORIE_HAND = {   # Handzuordnung nach Titel + Bild (17.12.), IDs per taxonomy.categories(search:) gemessen
    "gid://shopify/Product/16808288616839": "gid://shopify/TaxonomyCategory/aa-6-2",      # Navelring → Body Jewelry
    "gid://shopify/Product/16808297103751": "gid://shopify/TaxonomyCategory/ha-2-20-4",   # Dichtungsband → Weatherstrip Seal
    "gid://shopify/Product/16808303133063": "gid://shopify/TaxonomyCategory/os-3-5-3",    # Tagesplaner → Planners
}
M_KAT = """mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id category{id fullName}} userErrors{message}}}"""


def kategorie():
    for pid, kat in KATEGORIE_HAND.items():
        p = gql("query($i:ID!){product(id:$i){id title category{id}}}", {"i": pid})["product"]
        if p["category"]:
            print(f"  = {p['title'][:50]}: hat schon {p['category']['id']}"); continue
        print(f"{'SCHARF' if SCHARF else 'TROCKEN'} {p['title'][:50]} → {kat}")
        if not SCHARF:
            continue
        sichern("kategorie", {"produkt": pid, "titel": p["title"], "alt": None, "neu": kat})
        r = gql(M_KAT, {"p": {"id": pid, "category": kat}})["productUpdate"]
        ok = not r["userErrors"] and (r["product"]["category"] or {}).get("id") == kat
        print(f"  {'✓ zurückgelesen ' + r['product']['category']['fullName'] if ok else '⚠️ ' + str(r['userErrors'])}")


# ───────────── Einzelfälle aus der Stichprobe (Bild angesehen 17.12.) ─────────────
P_ = "gid://shopify/Product/"
EINZEL = {
    P_ + "16809691447687": {  # Bild: Dirndl-Kleid + Spitzenschürze (CJ-Packliste «Dress, Apron»), kein Hemd
        "titel": "Dirndl-Kleid mit Spitzenschürze in Altrosa",
        "ersetzen": [("ein leichtes Hemd mit Tüllrock", "ein Dirndl-Kleid in Altrosa mit Spitzenschürze"),
                     ("Das Hemd besteht", "Das Kleid besteht"), ("mit einem passenden Schürze", "mit einer passenden Schürze"),
                     ("ein Hemd und eine Schürze", "ein Kleid und eine Schürze")]},
    P_ + "16810047734151": {"titel": "Weihnachtsbaumdecke aus weissem Plüsch mit Schneebällen",
                            "ersetzen": [("ein weicher, weisser Plüsch-Skirt, das", "eine weiche, weisse Weihnachtsbaumdecke aus Plüsch, die"),
                                         ("Der Skirt besteht", "Die Decke besteht"), ("Er ist in den Grössen", "Sie ist in den Grössen")]},
    P_ + "16810424762759": {"titel": "Weihnachtsbaumdecke aus Vlies, 122 cm",
                            "ersetzen": [("sorgt dieses Skirt", "sorgt diese Weihnachtsbaumdecke"), ("Es misst 48 Zoll", "Sie misst 122 cm (48 Zoll)")]},
    P_ + "16808727347591": {"titel": "Herren-Schneestiefel mit Fellobermaterial", "ersetzen": []},
    P_ + "16808699396487": {"titel": "Brustgeschirr für kleine und mittlere Hunde", "ersetzen": []},
    P_ + "16808321548679": {"titel": "Fitness-Armband mit Herzfrequenz und Schlafüberwachung", "ersetzen": []},
    P_ + "16807299285383": {  # Bild: Baby-Spielbogen (Holzgestell mit Hängefiguren), kein Fitnessrahmen; 14 Ausführungen, nicht 10
        "titel": "Baby-Spielbogen aus Buchenholz mit Hängefiguren",
        "ersetzen": [("Für spielerisches Training zu Hause bietet der Kinder-Fitnessrahmen eine stabile Plattform zum Ausprobieren von Bewegungsabläufen.",
                      "Der Baby-Spielbogen aus Buchenholz mit hängenden Figuren lädt dein Baby beim Liegen zum Greifen und Entdecken ein."),
                     ("in zehn Modellvarianten erhältlich", "in 14 Ausführungen erhältlich"), ("Erhältlich in zehn Farbvarianten", "Erhältlich in 14 Ausführungen")]},
    P_ + "16808297103751": {  # Bild «3PCS/5PCS»: Rollen à 20 m, Option Menge 1/3/5 Stk → Stückzahl in den Titel; Hauptbild ohne Fremdtext
        "titel": "Winddichtes Fenster- und Türdichtungsband · 1, 3 oder 5 Rollen à 20 m", "ersetzen": [],
        "hauptbild": "gid://shopify/MediaImage/78663834927495"},
    P_ + "16809584034183": {"titel": None, "ersetzen": [], "hauptbild": "gid://shopify/MediaImage/78672193814919"},  # Gerät ohne Werbetafeln
}
Q_E = """query($i:ID!){product(id:$i){id title descriptionHtml seo{title description} media(first:50){nodes{id}}}}"""
M_E = """mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id title seo{title}} userErrors{field message}}}"""
M_REO = """mutation($i:ID!,$m:[MoveInput!]!){productReorderMedia(id:$i,moves:$m){job{id} mediaUserErrors{message}}}"""


def einzel():
    for pid, plan in EINZEL.items():
        p = gql(Q_E, {"i": pid})["product"]
        html, seo_t, seo_d = p["descriptionHtml"], (p["seo"] or {}).get("title") or "", (p["seo"] or {}).get("description") or ""
        fehlt = []
        for a, b in plan["ersetzen"]:
            if a not in html and a not in seo_d:
                fehlt.append(a[:30])
            html, seo_d = html.replace(a, b), seo_d.replace(a, b)
        neu_titel = plan.get("titel") or p["title"]
        if plan.get("titel") and seo_t.startswith(p["title"]):
            seo_t = neu_titel + seo_t[len(p["title"]):]
        hb = plan.get("hauptbild")
        medien = [m["id"] for m in p["media"]["nodes"]]
        hb_noetig = bool(hb) and medien and medien[0] != hb and hb in medien
        print(f"{'SCHARF' if SCHARF else 'TROCKEN'} {p['title'][:45]} → {neu_titel[:60]}"
              + (f" · Hauptbild {hb[-6:]}" if hb_noetig else "") + (f" · ⚠️ nicht gefunden: {fehlt}" if fehlt else ""))
        if not SCHARF:
            continue
        sichern("einzel", {"produkt": pid, "titel": p["title"], "descriptionHtml": p["descriptionHtml"], "seo": p["seo"], "medien": medien})
        if neu_titel != p["title"] or html != p["descriptionHtml"]:
            r = gql(M_E, {"p": {"id": pid, "title": neu_titel, "descriptionHtml": html, "seo": {"title": seo_t, "description": seo_d}}})["productUpdate"]
            if r["userErrors"]:
                print(f"  ⚠️ {r['userErrors'][:1]}"); continue
        if hb_noetig:
            e = gql(M_REO, {"i": pid, "m": [{"id": hb, "newPosition": "0"}]})["productReorderMedia"]["mediaUserErrors"]
            if e:
                print(f"  ⚠️ Bild {e[:1]}")
        time.sleep(2 if hb_noetig else 0)
        z = gql(Q_E, {"i": pid})["product"]
        ok = z["title"] == neu_titel and all(b in z["descriptionHtml"] or b in ((z["seo"] or {}).get("description") or "")
                                             for a, b in plan["ersetzen"] if a[:30] not in fehlt)
        ok = ok and (not hb_noetig or z["media"]["nodes"][0]["id"] == hb)
        print(f"  {'✓ zurückgelesen' if ok else '⚠️ RÜCKLESEN ABWEICHEND'}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__); sys.exit(0)
    if a[0] == "--selbsttest":
        sys.exit(selbsttest())
    if a[0] == "drei":
        pfad = a[1] if len(a) > 1 else "/tmp/farbmuster_export.jsonl"
        ids = kandidaten_drei(pfad)
        nur = os.environ.get("NUR")
        if nur:
            ids = [i for i in ids if i.endswith(nur)]
        print(f"{len(ids)} Kandidaten aus {pfad}")
        s = heilen_drei(ids)
        sys.exit(1 if s["fehler"] else 0)
    if a[0] == "einzel":
        einzel(); sys.exit(0)
    if a[0] == "kategorie":
        kategorie(); sys.exit(0)
    if a[0] == "kollision":
        kollision(a[1]); sys.exit(0)
    print(__doc__)
