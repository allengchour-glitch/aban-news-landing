#!/usr/bin/env python3
"""cj_stecker_ch_heilen — Steckervarianten, die in CH/LI nicht passen, entfernen; EU zuerst (22.12.2026, Anlass Glätteisen 281472).

Warum ENTFERNEN statt nur DENY (bisher cj_stecker_pruefen --varianten): DENY lässt «US-Stecker» ausgegraut in der Auswahl, als
Standard/erste Option, im Google-Feed als «nicht auf Lager» und jeder andere Automat (lagerstand_hygiene, Lagerabgleich) sieht die
Variante weiter. Entfernen ist mit der vollständigen Sicherung (SKU, Preis, EK, Gewicht, Bild, Position, Metafelder, Text) rückholbar:
`--zurueck` legt die Varianten mit derselben SKU neu an (neue Varianten-ID). Offene Bestellungen mit einer betroffenen Variante/SKU
werden vorher geprüft → Produkt wird dann übersprungen. Regeln: automation/lib/stecker_ch.py + data/stecker_ch_regel.json.

  python3 automation/cj_stecker_ch_heilen.py --plan [PID …]          # Plan aus LIVE-Daten → dropship/stecker-ch-2212/plan.json
  python3 automation/cj_stecker_ch_heilen.py --schreiben [PID …]     # ausführen (Sicherung je Produkt, Rücklesen), Deckel 150
  python3 automation/cj_stecker_ch_heilen.py --zurueck PID …         # aus der Sicherung wiederherstellen
  python3 automation/cj_stecker_ch_heilen.py --selbsttest            # ohne Netz
"""
import json, os, re, sys, time
HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER); sys.path.insert(0, os.path.join(HIER, "lib"))
import stecker_ch as L

D = os.path.join(REPO, "dropship", "stecker-ch-2212")
SICH = os.path.join(D, "sicherung")
PLAN = os.path.join(D, "plan.json")
LEDGER = os.path.join(D, "ledger.tsv")
DECKEL = 150
TAG_DRAFT = "stecker-unpassend-ch"
TAG_GEHEILT = "stecker-ch-bereinigt"

# Ausdrückliche Einzelentscheide (gelesen 22.12., Belege im Bericht) — pid → Plan-Abweichung
MANUELL = {
    # Stossstangen-Reparaturmaschine: «EU-K13523US»/«US-K13523EU» tragen zwei Codes → nur die reinen EU-Fassungen bleiben
    "16617706553735": {"weg_wenn": r"US /|/ K13523US", "bleibt_wenn": r"EU / K13(?:523|820)EU"},
    # Heftgerät: «Haushaltsstromkabel» = CJ «White domestic power cord» (China-Netz), «Britisches Stromkabel» = UK
    # Prüfer 22.12. (CJ-Datenblätter gelesen): «110 Flat Plug» = US, «230» = «British standard 230V Three plug», «220 Round» = EU
    "15493852889473": {"weg_wenn": r"^110 Flachstecker|^230 Lila|^Lila Lockenstab$", "zuerst": r"220 Rundstecker"},
    # Mischpult: «Cyan» = CJ «CT8-CN», «Ukraine» = «CT8-UA» (unbelegt, EU-Fassung desselben Modells bleibt)
    "16617716679047": {"weg_wenn": r"Cyan|Ukraine"},
    # Wachslampe: CJ «YS» neben UK/AU/EU, Datenblatt nennt 110 V US — nicht EU. USB-Lader: «AS» = American Standard neben EU/AU/UK
    "16734413193607": {"weg_wenn": r"^YS$"},
    "15495025197441": {"weg_wenn": r"^AS$"},
    # 23.12. (CJ-Datenblätter): «Uni» = CJ «UC-…» = «American standard»; Ladestation: «Stecker»/«BLACKPLUG» ohne Land neben EU, «Packing box» ist keine Ware;
    # Dampfkamm «American»
    "15495027491201": {"weg_wenn": r"^Uni /"},
    "15450836861313": {"weg_wenn": r"^(?:Stecker|BLACKPLUG|Packing box)$"},
    "15493796692353": {"weg_wenn": r"^American"},
    "16815759753607": {"weg_wenn": r"Haushaltsstromkabel|Britisches Stromkabel"},
}
NIE = L.REGEL["ausnahmen_pid"]   # eine Quelle für diesen Schreiber und cj_stecker_pruefen --varianten
# Nur Stecker im falschen Format, CJ führt KEINE passende Fassung (CJ-Variantenliste 22.12. gelesen) → Entwurf
NUR_FALSCH = {
    "15454197940609": "Ozon-Maschine: CJ führt nur UK-Stecker (8/8 Varianten)",
    "16817411359111": "Beheizbare Unterlage: CJ-SKU nur «220VUS» (11/11)",
    "16811576557959": "Akku-Rasierer: CJ führt nur «USA 220V» (2/2, 23.12.)",
    "16604904325511": "Funk-Türklingel: CJ führt nur UK- und CH(=China)-Stecker, Rest «Heart-Style» ohne Angabe (23.12.)",
    "15493895127425": "Durchlauferhitzer 3000 W mit China-Stecker + Adapter: über der Last einer Schweizer 10-A-Steckdose (2300 W), kein EU-Stecker (23.12.)",
    "15522274705793": "Wand-Touch-Steckdose: nur «Israel Gauge» (4/4)",
}


def gql(q, v=None):
    from seo_autopilot import gql as g
    r = g(q, v or {})
    return r


Q_PRODUKT = """query($i:ID!){
 product(id:$i){id title handle status tags productType descriptionHtml
  options{id name position optionValues{id name}}
  variants(first:250){nodes{
    id title sku position price compareAtPrice barcode taxable inventoryPolicy availableForSale
    selectedOptions{name value}
    media(first:5){nodes{id}}
    metafields(first:30){nodes{namespace key type value}}
    inventoryItem{id tracked requiresShipping unitCost{amount} measurement{weight{value unit}}
      inventoryLevels(first:10){nodes{location{id} quantities(names:["available"]){quantity}}}
    }
  }}
 }
 fr: translatableResource(resourceId:$i){translations(locale:"fr"){key value outdated}}
}"""


def lesen(pid):
    r = gql(Q_PRODUKT, {"i": f"gid://shopify/Product/{pid}"})
    p = r["product"]
    if not p:
        return None
    p["variants"] = p["variants"]["nodes"]
    p["fr"] = (r.get("fr") or {}).get("translations") or []
    return p


def teile(v):
    from cj_stecker_pruefen import sku_rest
    return [o["value"] for o in v["selectedOptions"] if o["value"] != "Default Title"] + [sku_rest(v.get("sku"))]


def plan_fuer(p, offen):
    pid = p["id"].split("/")[-1]
    if pid in NIE:
        return {"pid": pid, "art": "nie", "grund": NIE[pid]}
    if p["status"] != "ACTIVE":
        return {"pid": pid, "art": "nicht-aktiv"}
    codes = L.codes_je_variante(p["title"], [teile(v) for v in p["variants"]], p.get("productType") or "")
    werte = [" / ".join(o["value"] for o in v["selectedOptions"]) for v in p["variants"]]
    weg = [i for i, c in enumerate(codes) if L.fremd(c)]
    if pid in MANUELL:
        m = MANUELL[pid]
        weg = [i for i, w in enumerate(werte) if (re.search(m["weg_wenn"], w) and not ("bleibt_wenn" in m and re.search(m["bleibt_wenn"], w)))]
    basis = {"pid": pid, "titel": p["title"], "handle": p["handle"], "n": len(p["variants"]),
             "codes": {werte[i]: codes[i] for i in range(len(werte))}}
    if pid in NUR_FALSCH:
        return {**basis, "art": "entwurf", "grund": NUR_FALSCH[pid]}
    if not weg:
        return {**basis, "art": "nichts"}
    if len(weg) == len(p["variants"]):
        return {**basis, "art": "liste", "grund": "nur fremde Stecker, CJ-Liste nicht geprüft"}
    betroffen = {p["variants"][i]["id"] for i in weg}
    skus = {(p["variants"][i]["sku"] or "").upper() for i in weg}
    hit = [o for o in offen if o["vid"] in betroffen or (o["sku"] or "").upper() in skus]
    if hit:
        return {**basis, "art": "offene-bestellung", "grund": ", ".join(o["o"] for o in hit)}
    bleiben = [i for i in range(len(p["variants"])) if i not in weg]
    zuerst = MANUELL.get(pid, {}).get("zuerst")
    bleiben.sort(key=lambda i: (bool(zuerst) and not re.search(zuerst, werte[i]), codes[i] not in ("EU", "MEHRFACH"), p["variants"][i]["position"]))
    return {**basis, "art": "entfernen", "weg": [p["variants"][i]["id"] for i in weg],
            "weg_werte": [werte[i] for i in weg],
            "reihenfolge": [p["variants"][i]["id"] for i in bleiben],
            "eu_bleibt": sum(codes[i] == "EU" for i in bleiben)}


# ── Optionsnamen/-werte säubern (nach dem Entfernen) ─────────────────────────────────────────────
STECKERWERT = re.compile(r"(?i)^(?:eu|europ\w*|euro)(?:[\s_-]*(?:stecker|plug|standard|norm|regulations?|regulierungen?|code|version|specifications?|spezifikation\w*|vorschriften?))*"
                         r"(?:[\s·]*220\s*V)?$|^eurocode$")
EU_TOK = r"(?:EU|Eu|Europ[a-zäöü]*|Euro)(?:[\s_-]*(?:Stecker|Plug|plug|Standard|standard|Norm|Regulations?|Regulierungen|Version))?"


def eu_streichen(wert):
    w = re.sub(rf"^{EU_TOK}(?![A-Za-zäöü])[\s·/,_-]*", "", wert)
    w = re.sub(rf"[\s·/,_-]+{EU_TOK}$", "", w)
    return w.strip() if w.strip() and w.strip() != wert else wert


def umbenennen(optionen):
    """optionen: [{id,name,optionValues:[{id,name}]}] → [(option_id, neuer_name|None, [(value_id, neu)])]"""
    out = []
    for o in optionen:
        werte = [v["name"] for v in o["optionValues"]]
        if all(STECKERWERT.match(w) for w in werte) and len(werte) == 1:
            neu = [(o["optionValues"][0]["id"], "EU-Stecker")] if werte[0] != "EU-Stecker" else []
            name = "Stecker" if o["name"] != "Stecker" else None
            if name and any(x["name"] == "Stecker" for x in optionen):
                name = None
            if name or neu:
                out.append((o["id"], name, neu))
            continue
        neu_w = [eu_streichen(w) for w in werte]
        if len({w.lower() for w in neu_w}) != len(neu_w) or any(len(w) < 2 for w in neu_w):
            continue
        ch = [(v["id"], n) for v, n in zip(o["optionValues"], neu_w) if n != v["name"]]
        if ch:
            out.append((o["id"], None, ch))
    return out


def texte_ersetzen(pid, html):
    """Hand-geprüfte Ersetzungen aus texte.json: {pid: [[alt, neu], …]} — alt muss genau einmal vorkommen."""
    f = os.path.join(D, "texte.json")
    if not os.path.exists(f):
        return html, []
    fehlt = []
    for alt, neu in json.load(open(f, encoding="utf-8")).get(pid, []):
        if html.count(alt) == 1:
            html = html.replace(alt, neu)
        elif neu and neu in html:
            continue
        else:
            fehlt.append(alt[:60])
    return html, fehlt


def log(*z):
    with open(LEDGER, "a") as fh:
        fh.write("\t".join([time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())] + [str(x) for x in z]) + "\n")


def fehler(r, feld):
    return r[feld]["userErrors"]


def fr_lesen(ids):
    out = {}
    for i in range(0, len(ids), 50):
        r = gql('query($ids:[ID!]!){translatableResourcesByIds(resourceIds:$ids,first:50){nodes{resourceId translatableContent{key digest} translations(locale:"fr"){key value}}}}',
                {"ids": ids[i:i + 50]})
        for n in r["translatableResourcesByIds"]["nodes"]:
            t = {x["key"]: x["value"] for x in n["translations"]}
            if "name" in t:
                out[n["resourceId"]] = (t["name"], {c["key"]: c["digest"] for c in n["translatableContent"]})
    return out


def fr_wert(alt_fr, neu_de):
    """Neuer FR-Name: «EU-Stecker» → «Fiche EU»; sonst den EU-Zusatz auch aus der alten FR-Fassung streichen."""
    if neu_de == "Stecker":
        return "Fiche"
    if neu_de == "EU-Stecker":
        return "Fiche EU"
    w = re.sub(r"(?i)[\s·/,_-]*(?:\bstandard[\s_-]*)?\b(?:EU|europ[ée]en\w*)\b(?:[\s_-]*standard)?", "", alt_fr).strip(" -·/,")
    return w or alt_fr


def fr_nachziehen(pid, alt_fr, umb):
    """umb: {resource_id: neuer deutscher Name}. FR nur dort neu registrieren, wo vorher eine FR-Fassung bestand."""
    ids = [i for i in umb if i in alt_fr]
    if not ids:
        return
    neu = {}
    for i in range(0, len(ids), 50):
        r = gql('query($ids:[ID!]!){translatableResourcesByIds(resourceIds:$ids,first:50){nodes{resourceId translatableContent{key digest}}}}', {"ids": ids[i:i + 50]})
        for n in r["translatableResourcesByIds"]["nodes"]:
            neu[n["resourceId"]] = {c["key"]: c["digest"] for c in n["translatableContent"]}
    for i in ids:
        v = fr_wert(alt_fr[i][0], umb[i])
        r = gql("mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{message}}}",
                {"id": i, "t": [{"locale": "fr", "key": "name", "value": v, "translatableContentDigest": neu[i]["name"]}]})
        if r["translationsRegister"]["userErrors"]:
            log(pid, "fr-fehler", r["translationsRegister"]["userErrors"])
        else:
            log(pid, "fr", alt_fr[i][0], "->", v)


def entfernen(p, pl):
    pid, gid = pl["pid"], p["id"]
    r = gql("mutation($p:ID!,$v:[ID!]!){productVariantsBulkDelete(productId:$p,variantsIds:$v){userErrors{field message}}}",
            {"p": gid, "v": pl["weg"]})
    if fehler(r, "productVariantsBulkDelete"):
        return f"delete: {fehler(r, 'productVariantsBulkDelete')}"
    log(pid, "entfernt", len(pl["weg"]))
    live = lesen(pid)
    ids = [v["id"] for v in live["variants"]]
    soll = [i for i in pl["reihenfolge"] if i in ids]
    if len(ids) > 1 and ids != soll:
        r = gql("mutation($p:ID!,$pos:[ProductVariantPositionInput!]!){productVariantsBulkReorder(productId:$p,positions:$pos){userErrors{message}}}",
                {"p": gid, "pos": [{"id": i, "position": n + 1} for n, i in enumerate(soll)]})
        if fehler(r, "productVariantsBulkReorder"):
            return f"reorder: {fehler(r, 'productVariantsBulkReorder')}"
        live = lesen(pid)
    plan_umb = umbenennen(live["options"])
    umb = {}
    for oid, name, werte in plan_umb:
        if name:
            umb[oid] = name
        umb.update({v: n for v, n in werte})
    alt_fr = fr_lesen(list(umb)) if umb else {}
    for oid, name, werte in plan_umb:
        opt = {"id": oid}
        if name:
            opt["name"] = name
        r = gql("""mutation($p:ID!,$o:OptionUpdateInput!,$u:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$u,variantStrategy:LEAVE_AS_IS){userErrors{field message code}}}""",
                {"p": gid, "o": opt, "u": [{"id": v, "name": n} for v, n in werte]})
        if fehler(r, "productOptionUpdate"):
            log(pid, "umbenennen-fehler", fehler(r, "productOptionUpdate"))
    fr_nachziehen(pid, alt_fr, umb)
    return None


def text_schreiben(p, pid):
    html, fehlt = texte_ersetzen(pid, p["descriptionHtml"] or "")
    if fehlt:
        log(pid, "text-fehlt", fehlt)
        print("   ⚠️ Textstelle nicht gefunden:", fehlt)
    if html != p["descriptionHtml"]:
        with open("/tmp/lock_produkttext.lock", "w") as lk:
            import fcntl
            fcntl.flock(lk, fcntl.LOCK_EX)
            r = gql("mutation($id:ID!,$h:String!){productUpdate(input:{id:$id,descriptionHtml:$h}){userErrors{message}}}", {"id": p["id"], "h": html})
            if fehler(r, "productUpdate"):
                return f"text: {fehler(r, 'productUpdate')}"
        log(pid, "text")
    return None


def schreiben(pids):
    plan = json.load(open(PLAN))
    offen = offene()
    os.makedirs(SICH, exist_ok=True)
    n = ok = 0
    for pl in plan:
        pid = pl["pid"]
        if pids and pid not in pids:
            continue
        if pl["art"] not in ("entfernen", "entwurf"):
            continue
        if n >= DECKEL:
            print("Deckel erreicht"); break
        p = lesen(pid)
        neu = plan_fuer(p, offen)                        # LIVE neu rechnen — der Plan darf veraltet sein
        if neu["art"] not in ("entfernen", "entwurf"):
            print(f"  ↷ {pid} jetzt {neu['art']}"); continue
        n += 1
        f = os.path.join(SICH, f"{pid}.json")
        if not os.path.exists(f):
            ids = [o["id"] for o in p["options"]] + [v["id"] for o in p["options"] for v in o["optionValues"]]
            p["fr_optionen"] = {k: v[0] for k, v in fr_lesen(ids).items()}
            json.dump(p, open(f, "w"), ensure_ascii=False, indent=1)
        if neu["art"] == "entwurf":
            r = gql("mutation($id:ID!){productUpdate(input:{id:$id,status:DRAFT}){userErrors{message}}}", {"id": p["id"]})
            e = fehler(r, "productUpdate")
            if not e:
                gql("mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}", {"id": p["id"], "t": [TAG_DRAFT]})
                live = lesen(pid)
                e = None if live["status"] == "DRAFT" and TAG_DRAFT in live["tags"] else "Rücklesen: nicht DRAFT"
            log(pid, "entwurf", e or "ok", neu["grund"])
        else:
            e = entfernen(p, neu) or text_schreiben(lesen(pid), pid)
            if not e:
                live = lesen(pid)
                rest = {v["id"] for v in live["variants"]}
                codes = L.codes_je_variante(live["title"], [teile(v) for v in live["variants"]], live.get("productType") or "")
                if rest & set(neu["weg"]):
                    e = "Rücklesen: Variante noch da"
                elif pid not in MANUELL and any(L.fremd(c) for c in codes):
                    e = f"Rücklesen: noch fremd {codes}"
                elif len(rest) != len(p["variants"]) - len(neu["weg"]):
                    e = "Rücklesen: Variantenzahl falsch"
                else:
                    gql("mutation($id:ID!,$t:[String!]!){tagsAdd(id:$id,tags:$t){userErrors{message}}}", {"id": p["id"], "t": [TAG_GEHEILT]})
            log(pid, "geheilt" if not e else "FEHLER", e or f"{len(neu['weg'])} weg")
        print(("✅" if not e else "⛔"), pid, neu["art"], neu.get("titel", "")[:50], e or f"-{len(neu.get('weg', []))} Var.")
        if e:
            print("Abbruch nach Fehler"); break
        ok += 1
    print(f"FERTIG: {ok}/{n} ok")


def offene():
    out, cur = [], None
    for _ in range(20):
        r = gql('query($c:String){orders(first:100,after:$c,query:"status:open"){pageInfo{hasNextPage endCursor} nodes{name cancelledAt '
                'lineItems(first:50){nodes{sku unfulfilledQuantity variant{id}}}}}}', {"c": cur})["orders"]
        for o in r["nodes"]:
            if o["cancelledAt"]:
                continue
            for li in o["lineItems"]["nodes"]:
                if li["unfulfilledQuantity"]:
                    out.append({"o": o["name"], "sku": li["sku"], "vid": (li["variant"] or {}).get("id")})
        if not r["pageInfo"]["hasNextPage"]:
            break
        cur = r["pageInfo"]["endCursor"]
    return out


def zurueck(pid):
    alt = json.load(open(os.path.join(SICH, f"{pid}.json")))
    gid = alt["id"]
    live = lesen(pid)
    # 1) Optionsnamen/-werte zurück (Zuordnung über die bleibenden Varianten-IDs)
    lv = {v["id"]: v for v in live["variants"]}
    for o in live["options"]:
        ao = next((x for x in alt["options"] if x["id"] == o["id"]), None) or alt["options"][o["position"] - 1]
        umb = {}
        for v in alt["variants"]:
            if v["id"] in lv:
                a = v["selectedOptions"][ao["position"] - 1]["value"]
                b = lv[v["id"]]["selectedOptions"][o["position"] - 1]["value"]
                if a != b:
                    umb[b] = a
        ups = [{"id": x["id"], "name": umb[x["name"]]} for x in o["optionValues"] if x["name"] in umb]
        if ups or o["name"] != ao["name"]:
            r = gql("""mutation($p:ID!,$o:OptionUpdateInput!,$u:[OptionValueUpdateInput!]){productOptionUpdate(productId:$p,option:$o,optionValuesToUpdate:$u,variantStrategy:LEAVE_AS_IS){userErrors{message}}}""",
                    {"p": gid, "o": {"id": o["id"], "name": ao["name"]}, "u": ups})
            assert not r["productOptionUpdate"]["userErrors"], r
    # 2) entfernte Varianten neu anlegen
    fehlen = [v for v in alt["variants"] if v["id"] not in lv]
    if fehlen:
        neu = []
        for v in fehlen:
            item = {"sku": v["sku"], "tracked": v["inventoryItem"]["tracked"], "requiresShipping": v["inventoryItem"]["requiresShipping"]}
            if v["inventoryItem"].get("unitCost"):
                item["cost"] = v["inventoryItem"]["unitCost"]["amount"]
            w = ((v["inventoryItem"].get("measurement") or {}).get("weight"))
            if w:
                item["measurement"] = {"weight": {"value": w["value"], "unit": w["unit"]}}
            x = {"optionValues": [{"optionName": o["name"], "name": o["value"]} for o in v["selectedOptions"]], "price": v["price"],
                 "compareAtPrice": v["compareAtPrice"], "taxable": v["taxable"], "barcode": v["barcode"],
                 "inventoryPolicy": v["inventoryPolicy"], "inventoryItem": item}
            if v["media"]["nodes"]:
                x["mediaId"] = v["media"]["nodes"][0]["id"]
            if v["metafields"]["nodes"]:
                x["metafields"] = v["metafields"]["nodes"]
            neu.append(x)
        for i in range(0, len(neu), 100):
            r = gql("""mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkCreate(productId:$p,variants:$v){userErrors{field message}}}""",
                    {"p": gid, "v": neu[i:i + 100]})
            assert not r["productVariantsBulkCreate"]["userErrors"], r
    # 3) Reihenfolge, Text, Status, Tags
    live = lesen(pid)
    nach_opt = {tuple(o["value"] for o in v["selectedOptions"]): v["id"] for v in live["variants"]}
    pos = [{"id": nach_opt[tuple(o["value"] for o in v["selectedOptions"])], "position": v["position"]}
           for v in sorted(alt["variants"], key=lambda v: v["position"])]
    if len(pos) > 1:
        r = gql("mutation($p:ID!,$pos:[ProductVariantPositionInput!]!){productVariantsBulkReorder(productId:$p,positions:$pos){userErrors{message}}}",
                {"p": gid, "pos": pos})
        assert not r["productVariantsBulkReorder"]["userErrors"], r
    r = gql("mutation($i:ProductInput!){productUpdate(input:$i){userErrors{message}}}",
            {"i": {"id": gid, "descriptionHtml": alt["descriptionHtml"], "status": alt["status"], "tags": alt["tags"]}})
    assert not r["productUpdate"]["userErrors"], r
    live = lesen(pid)
    fr_alt = alt.get("fr_optionen") or {}
    namen = {}
    for ao in alt["options"]:
        lo = next((x for x in live["options"] if x["name"] == ao["name"]), None)
        if not lo:
            continue
        if ao["id"] in fr_alt:
            namen[lo["id"]] = fr_alt[ao["id"]]
        for av in ao["optionValues"]:
            lv_ = next((x for x in lo["optionValues"] if x["name"] == av["name"]), None)
            if lv_ and av["id"] in fr_alt:
                namen[lv_["id"]] = fr_alt[av["id"]]
    if namen:
        ids = list(namen)
        r = gql('query($ids:[ID!]!){translatableResourcesByIds(resourceIds:$ids,first:50){nodes{resourceId translatableContent{key digest}}}}', {"ids": ids[:50]})
        for n in r["translatableResourcesByIds"]["nodes"]:
            d = {c["key"]: c["digest"] for c in n["translatableContent"]}
            gql("mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{message}}}",
                {"id": n["resourceId"], "t": [{"locale": "fr", "key": "name", "value": namen[n["resourceId"]], "translatableContentDigest": d["name"]}]})
    a = sorted((v["sku"], v["price"], v["position"], tuple(o["value"] for o in v["selectedOptions"])) for v in alt["variants"])
    b = sorted((v["sku"], v["price"], v["position"], tuple(o["value"] for o in v["selectedOptions"])) for v in live["variants"])
    gleich = a == b and live["descriptionHtml"] == alt["descriptionHtml"] and live["status"] == alt["status"]
    log(pid, "zurueck", "ok" if gleich else "ABWEICHUNG")
    print(pid, "zurueckgestellt", "✅" if gleich else "⛔ Abweichung prüfen")


def befund(produkte):
    """Aktive Produkte mit KAUFBARER fremder Steckervariante (Wache, schreibt nie). NIE-Liste (Radio-Band, Rasierer) ausgenommen."""
    out = []
    for p in produkte:
        pid = p["id"].split("/")[-1]
        if pid in NIE:
            continue
        vs = p["variants"]
        codes = L.codes_je_variante(p["title"], [teile(v) for v in vs], p.get("productType") or "")
        werte = [" / ".join(o["value"] for o in v["selectedOptions"]) for v in vs]
        weg = [i for i, c in enumerate(codes) if L.fremd(c)]
        if pid in MANUELL:
            m = MANUELL[pid]
            weg = [i for i, w in enumerate(werte) if re.search(m["weg_wenn"], w) and not ("bleibt_wenn" in m and re.search(m["bleibt_wenn"], w))]
        offen = [werte[i] for i in weg if vs[i].get("availableForSale")]
        if offen:
            out.append((pid, p["title"], offen))
    return out


def wache():
    """Neuimporte (72 h) + schon bereinigte Produkte (niemand legt die Varianten wieder an). Exit 2 = ⚠️, 3 = unklar."""
    ab = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 72 * 3600))
    prod = {}
    try:
        for q in (f"status:active created_at:>={ab}", f"status:active tag:{TAG_GEHEILT}"):
            cur = None
            for _ in range(400):
                r = gql("""query($q:String!,$c:String){products(first:40,after:$c,query:$q){pageInfo{hasNextPage endCursor}
                            nodes{id title productType variants(first:60){nodes{sku availableForSale selectedOptions{name value}}}}}}""",
                        {"q": q, "c": cur})["products"]
                for n in r["nodes"]:
                    n["variants"] = n["variants"]["nodes"]
                    prod[n["id"]] = n
                if not r["pageInfo"]["hasNextPage"]:
                    break
                cur = r["pageInfo"]["endCursor"]
    except Exception as e:
        print(f"⚠️ STECKER-CH: unklar ({type(e).__name__}: {str(e)[:120]})")
        return 3
    b = befund(prod.values())
    if b:
        print(f"⚠️ STECKER-CH: {len(b)} Produkt(e) mit kaufbarem fremdem Stecker, z. B. " +
              "; ".join(f"{p} {t[:30]} {w[:2]}" for p, t, w in b[:3]) + " → cj_stecker_ch_heilen.py --plan/--schreiben <pid>")
        return 2
    print(f"STECKER-CH: ok — {len(prod)} Produkte (Neuimporte 72 h + bereinigte) ohne kaufbaren US/UK/AU/CN-Stecker")
    return 0


def selbsttest():
    ok = True
    for alt, de, soll in [("Variation standard EU", "Variation", "Variation"), ("Prise EU", "EU-Stecker", "Fiche EU"), ("Type d’alimentation", "Stecker", "Fiche")]:
        if fr_wert(alt, de) != soll:
            ok = False
            print("❌ fr_wert", alt, fr_wert(alt, de))

    def t(n, ist, soll):
        nonlocal ok
        if ist != soll:
            ok = False
            print("❌", n, ist, "soll", soll)

    def V(i, *werte, sku="", pos=None, status=True):
        return {"id": f"v{i}", "sku": sku, "position": pos or i, "selectedOptions": [{"value": w} for w in werte]}

    def P(titel, vs, pid="1", status="ACTIVE"):
        return {"id": f"gid://shopify/Product/{pid}", "title": titel, "handle": "h", "status": status, "variants": vs}

    pl = plan_fuer(P("Glätteisen", [V(1, "US-Stecker"), V(2, "EU-Stecker"), V(3, "UK-Stecker")]), [])
    t("US auf Position 1 → weg, EU zuerst", (pl["art"], pl["weg"], pl["reihenfolge"]), ("entfernen", ["v1", "v3"], ["v2"]))
    pl = plan_fuer(P("Glätteisen", [V(1, "US-Stecker", sku="X-US"), V(2, "EU-Stecker")]), [{"o": "#1", "sku": "x-us", "vid": None}])
    t("offene Bestellung schützt", pl["art"], "offene-bestellung")
    pl = plan_fuer(P("Glätteisen", [V(1, "US-Stecker"), V(2, "UK-Stecker")]), [])
    t("nur fremd → Liste (kein blindes Löschen)", pl["art"], "liste")
    t("Entwurf-Liste", plan_fuer(P("Ozon-Maschine", [V(1, "UK 5g")], pid="15454197940609"), [])["art"], "entwurf")
    t("Radio nie", plan_fuer(P("Notfallradio", [V(1, "x")], pid="15447567729025"), [])["art"], "nie")
    pl = plan_fuer(P("Stossstangen-Reparaturmaschine", [V(1, "Schwarz EU", "K13523US"), V(2, "Schwarz US", "K13523EU"), V(3, "Schwarz EU", "K13523EU")],
                     pid="16617706553735"), [])
    t("Manuell Stossstange", pl["weg"], ["v1", "v2"])
    t("eu_streichen", [eu_streichen(w) for w in ["EU Schwarz", "Weiss EU-Stecker", "Europäischer Standard Schwarz", "Schwarz EU Set", "EU", "Eurocode"]],
      ["Schwarz", "Weiss", "Schwarz", "Schwarz EU Set", "EU", "Eurocode"])
    o = [{"id": "o1", "name": "Abmessung", "optionValues": [{"id": "a", "name": "European regulations"}]}]
    t("reine Stecker-Option → «Stecker: EU-Stecker»", umbenennen(o), [("o1", "Stecker", [("a", "EU-Stecker")])])
    o = [{"id": "o1", "name": "Farbe", "optionValues": [{"id": "a", "name": "EU Schwarz"}, {"id": "b", "name": "EU Weiss"}]}]
    t("Farbe bleibt, EU raus", umbenennen(o), [("o1", None, [("a", "Schwarz"), ("b", "Weiss")])])
    o = [{"id": "o1", "name": "Farbe", "optionValues": [{"id": "a", "name": "EU Schwarz"}, {"id": "b", "name": "Schwarz"}]}]
    t("keine Dubletten erzeugen", umbenennen(o), [])
    W = lambda pid, titel, *vs: {"id": f"gid://shopify/Product/{pid}", "title": titel,
                                  "variants": [{"sku": "", "availableForSale": a, "selectedOptions": [{"value": w}]} for w, a in vs]}
    t("Wache: kaufbarer US-Stecker", [x[0] for x in befund([W("1", "Glätteisen", ("EU-Stecker", True), ("US-Stecker", True))])], ["1"])
    t("Wache: gesperrter US-Stecker ok", befund([W("1", "Glätteisen", ("EU-Stecker", True), ("US-Stecker", False))]), [])
    t("Wache: Radio ausgenommen", befund([W("15447567729025", "Notfallradio", ("Amerikanische Version", True), ("Europäische Version", True))]), [])
    t("Wache: Ring keine Klasse", befund([W("2", "Vintage-Ring", ("US No 7", True))]), [])
    print("SELBSTTEST", "OK" if ok and L.selbsttest(melden=False) else "FEHLER")
    return ok and L.selbsttest(melden=False)


if __name__ == "__main__":
    a = sys.argv[1:]
    pids = [x for x in a[1:] if x.isdigit()]
    if not a or a[0] == "--selbsttest":
        sys.exit(0 if selbsttest() else 1)
    os.makedirs(D, exist_ok=True)
    if a[0] == "--wache":
        sys.exit(wache())
    elif a[0] == "--plan":
        offen = offene()
        alt = {x["pid"]: x for x in (json.load(open(PLAN)) if os.path.exists(PLAN) else [])}
        for i, pid in enumerate(pids):
            p = lesen(pid)
            if p:
                alt[pid] = plan_fuer(p, offen)
        json.dump(list(alt.values()), open(PLAN, "w"), ensure_ascii=False, indent=1)
        import collections
        print(collections.Counter(x["art"] for x in alt.values()))
    elif a[0] == "--schreiben":
        schreiben(pids)
    elif a[0] == "--zurueck":
        for pid in pids:
            zurueck(pid)
