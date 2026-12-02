#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""freunde_trustpilot_0312.py — «trusted montieren» + «5 Fr Geschenk-Code für den weitergegebenen Link, muss aber kaufen» (02.12.2026).

BETREIBER 02.12. ~22 UTC (wörtlich): «trusted montieren» · «5 fr geschenk code für weiter link geben muss aber kaufen».
ENTSCHEID (Workflow wf_a204b334-689, Skeptiker-Plan, Volltext dropship/freunde-0212/PLAN-skeptiker.json):
  (1) «trusted» = Trustpilot sichtbar machen, NICHTS kaufen (Sterne-Widget erst im Bezahlplan Plus ab USD 319/Mt, Trusted Shops ab CHF 119/Mt, je 12 Monate,
      beides mehr als die Monatsmarge): nur ein wahrer Link «Schon bestellt? Bewerte uns auf Trustpilot» in der Fusszeile (lädt nichts von Dritten).
  (2) CHF 5 für beide, beide müssen kaufen: Freundin = Code FREUND5 (CHF 5 ab CHF 55 Warenwert, einmal je Kundin, 30 Einlösungen, bis 31.03.2027, nicht
      kombinierbar), Weitergebende = persönlicher Code DANKE-xxxxxx erst nach gelieferter, nicht erstatteter Bestellung der Freundin (von Hand geprüft).
      Nie an eine Bewertung gekoppelt (Trustpilot verbietet Anreize). Reihenfolge: Sicherungen → Trustpilot-Link → Code (aktiv, unverlinkt) → Warenkorb-Test
      → zwei Seiten (unveröffentlicht, noindex) → AGB/Datenschutz → veröffentlichen → Fusszeilen-Link «Freunde einladen».

  python3 automation/freunde_trustpilot_0312.py sicherungen           # Schritt 0: Live-Stände nach dropship/freunde-0212 und dropship/trustpilot-0212
  [SCHARF=1] python3 … trustpilot                                     # Schritt 1: Fusszeilen-Link (Trockenlauf Vorgabe)
  [SCHARF=1] python3 … code                                           # Schritt 2: FREUND5 anlegen (aktiv, nirgends verlinkt)
  python3 … test                                                      # Schritt 3: Warenkorb-Test ohne Zahlung (Storefront-cartCreate) → dropship/freunde-0212/TEST.md
  [SCHARF=1] python3 … seiten                                         # Schritt 4: zwei Seiten unveröffentlicht + noindex (seo.hidden=1)
  [SCHARF=1] python3 … recht                                          # Schritt 5: AGB + Datenschutz (Absätze), Datum
  [SCHARF=1] python3 … veroeffentlichen                               # Schritt 6: beide Seiten veröffentlichen
  [SCHARF=1] python3 … fusslink                                       # Schritt 7: zweite Zeile «Freunde einladen: CHF 5 für beide» in der Fusszeile
  python3 … pruefen                                                   # eine Zeile «FREUNDE: …» (nur lesen; steht auch in der Bestell-Ampel)
  [SCHARF=1] python3 … danke <Bestellnr. der Freundin>                # Dankeschön-Code DANKE-xxxxxx für die Werbende (nur nach Zustellung, ohne Erstattung; Ledger danke-ledger.tsv)
  [SCHARF=1] python3 … zurueck <trustpilot|fusslink|code|seiten|recht|alles>
  python3 … selbsttest                                                # ohne Netz

FAIL-CLOSED: kein Schreiben, wenn das Theme nicht MAIN ist, ein Anker nicht genau einmal vorkommt, die geänderte Datei nicht mehr als JSON lesbar wäre oder sich
die Datei seit dem Lesen verändert hat (md5). Rückweg ohne Skript: dropship/trustpilot-0212/footer-vorher.json (Theme), dropship/freunde-0212/*-vorher.html (Richtlinien),
discountCodeDeactivate (Codes), pageUpdate isPublished false (Seiten).
"""
import datetime as dt
import json
import os
import re
import secrets
import sys
import time
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
REPO = os.path.dirname(HIER)
DF = os.path.join(REPO, "dropship", "freunde-0212")
DT = os.path.join(REPO, "dropship", "trustpilot-0212")
SHOP = "au3j0y-hq.myshopify.com"
FOOTER = "sections/footer-group.json"
SCHARF = os.environ.get("SCHARF") == "1"

TP_ALT = '30 Tage Rückgabe (ausser selbst gestaltete Artikel)</a></p>"'
TP_NEU = (r'30 Tage Rückgabe (ausser selbst gestaltete Artikel)</a><br>Schon bestellt? <a href=\"https://ch.trustpilot.com/evaluate/luxestyle.ch\" '
          r'target=\"_blank\" rel=\"noopener nofollow\">Bewerte uns auf Trustpilot</a></p>"')
FR_ALT = r'Bewerte uns auf Trustpilot</a></p>"'
FR_NEU = r'Bewerte uns auf Trustpilot</a><br><a href=\"/pages/freunde-einladen\">Freunde einladen: CHF 5 für beide</a></p>"'

CODE = "FREUND5"
CODE_TITEL = "Freunde-Aktion FREUND5 (CHF 5 ab CHF 55)"
MINDESTWERT = os.environ.get("MINDESTWERT", "55.00")           # 02.12.2026: Warenkorb-Test Fall B (CHF 54.90 → mit Code 56.90 statt 54.90) fiel durch → Rückfall 55 (nach CHF 5 Abzug bleibt immer ≥ 50 = Gratisversand)
ENDE = "2027-03-31T21:59:59Z"
LIMIT = 30
MARKE_AGB = "<!-- lx-freunde-agb -->"

SEITEN = (
    ("freunde-einladen", "Freunde einladen: CHF 5 für beide", "seite-einladen.html"),
    ("freundin-willkommen", "CHF 5 für deine erste Bestellung", "seite-willkommen.html"),
)


def datei(name):
    return open(os.path.join(DF, name), encoding="utf-8").read()


def monat_de(d):
    return ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"][d.month - 1]


def heute_ch():
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime.now(ZoneInfo("Europe/Zurich")).date()
    except Exception:  # noqa: BLE001
        return (dt.datetime.utcnow() + dt.timedelta(hours=1)).date()


def datum_text(d=None):
    d = d or heute_ch()
    return f"{d.day}. {monat_de(d)} {d.year}"


def zerlegen(raw):
    i = raw.find("{", raw.find("*/") if "*/" in raw else 0)
    return raw[:i], json.loads(raw[i:])


def _blaetter(x, pfad=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from _blaetter(v, pfad + "/" + str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _blaetter(v, pfad + f"[{i}]")
    else:
        yield pfad, x


def anzahl_aenderungen(alt, neu):
    try:
        a = dict(_blaetter(zerlegen(alt)[1]))
        b = dict(_blaetter(zerlegen(neu)[1]))
    except Exception:  # noqa: BLE001
        return -1
    if a.keys() != b.keys():
        return -1
    return sum(1 for k in a if a[k] != b[k])


def ersetzen(raw, alt, neu, erwartet_schon):
    """Rein: Rohtext → (neuer Text | None, 'neu' | 'schon' | 'anker'). Genau EIN Blatt darf sich ändern."""
    if erwartet_schon in raw:
        return raw, "schon"
    if raw.count(alt) != 1:
        return None, "anker"
    n = raw.replace(alt, neu)
    return (n, "neu") if anzahl_aenderungen(raw, n) == 1 else (None, "anker")


def zurueckbauen(raw, alt, neu):
    if raw.count(neu) != 1:
        return (raw, "nichts") if raw.count(neu) == 0 else (None, "anker")
    return raw.replace(neu, alt), "zurueck"


# ───────────────────────────── Shopify
def netz():
    from kaufwille_zeile import gql
    from main_theme import gid
    return gql, gid()


def theme_lesen(gql, th, name=FOOTER):
    r = gql('query($i:ID!,$f:[String!]!){theme(id:$i){role files(filenames:$f,first:3){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}',
            {"i": th, "f": [name]})["theme"]
    n = r["files"]["nodes"][0]
    return r["role"], n["body"]["content"], n["checksumMd5"]


def theme_schreiben(gql, th, name, inhalt):
    r = gql("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
            {"id": th, "files": [{"filename": name, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"{name}: userErrors {r['userErrors']}")


def footer_aendern(gql, th, alt, neu, schon, zurueck=False):
    rolle, raw, md5 = theme_lesen(gql, th)
    if rolle != "MAIN":
        raise SystemExit(f"Theme nicht MAIN ({rolle})")
    n, st = (zurueckbauen(raw, alt, neu) if zurueck else ersetzen(raw, alt, neu, schon))
    print(f"  {FOOTER}: {st}")
    if st == "anker":
        raise SystemExit("Anker passt nicht (genau einmal erwartet) — nichts geändert")
    if st in ("schon", "nichts"):
        return st
    if not SCHARF:
        print("TROCKEN — SCHARF=1 schreibt"); return "trocken"
    _, raw2, md5b = theme_lesen(gql, th)
    if md5b != md5:
        raise SystemExit("Footer hat sich seit dem Lesen verändert — nichts geschrieben, später wiederholen")
    os.makedirs(DT, exist_ok=True)
    sich = os.path.join(DT, "footer-vorher.json")
    if not os.path.exists(sich):
        open(sich, "w", encoding="utf-8").write(raw)
    theme_schreiben(gql, th, FOOTER, n)
    _, nach, md5c = theme_lesen(gql, th)
    ok = (neu in nach) != zurueck and anzahl_aenderungen(raw, nach) == 1
    print(f"  zurückgelesen: {'✓' if ok else '✗'} (md5 {md5[:8]} → {md5c[:8]})")
    if not ok:
        raise SystemExit("Rücklesen weicht ab — Sicherung dropship/trustpilot-0212/footer-vorher.json")
    return "geschrieben"


# ───────────────────────────── Schritt 0
def s_sicherungen(gql, th):
    os.makedirs(DF, exist_ok=True)
    os.makedirs(DT, exist_ok=True)
    rolle, raw, _ = theme_lesen(gql, th)
    sf = os.path.join(DT, "footer-vorher.json")
    if not os.path.exists(sf):
        open(sf, "w", encoding="utf-8").write(raw)
    pol = {p["type"]: p["body"] for p in gql("query{shop{shopPolicies{type body}}}")["shop"]["shopPolicies"]}
    for typ, name in (("TERMS_OF_SERVICE", "agb-vorher.html"), ("PRIVACY_POLICY", "datenschutz-vorher.html")):
        pf = os.path.join(DF, name)
        if not os.path.exists(pf):
            open(pf, "w", encoding="utf-8").write(pol[typ])
    agb, ds = pol["TERMS_OF_SERVICE"], pol["PRIVACY_POLICY"]
    k = gql('query{a:codeDiscountNodeByCode(code:"FREUND5"){id} p:pages(first:5,query:"handle:freunde*"){nodes{handle}}}')
    print(f"Theme {rolle} · footer {len(raw)} Z. text_lx_kontakt {'text_lx_kontakt' in raw} · Trustpilot-Link {'Bewerte uns auf Trustpilot' in raw}")
    print(f"AGB {len(agb)} Z. endet mit lx-geschenkkarte-agb: {agb.rstrip().endswith('<!-- lx-geschenkkarte-agb -->')} · Freunde-Block {MARKE_AGB in agb}")
    print(f"Datenschutz {len(ds)} Z. Trustpilot-Abschnitt {'Bewertungseinladungen über Trustpilot' in ds} · Freunde-Abschnitt {'<h3>Freunde-Aktion</h3>' in ds}")
    print(f"FREUND5 vorhanden: {bool(k['a'])} · Seiten freunde*: {[n['handle'] for n in k['p']['nodes']]}")


# ───────────────────────────── Schritt 2
def code_eingabe(titel, code, beginn, ende, limit, mindest):
    return {"title": titel, "code": code, "startsAt": beginn, "endsAt": ende, "usageLimit": limit, "appliesOncePerCustomer": True,
            "context": {"all": "ALL"}, "combinesWith": {"orderDiscounts": False, "productDiscounts": False, "shippingDiscounts": True},
            "minimumRequirement": {"subtotal": {"greaterThanOrEqualToSubtotal": mindest}},
            # 02.12.2026: «appliesOnOneTimePurchase/appliesOnSubscription» lehnt Shopify ab, solange der Shop keine Abos nutzt (userErrors INVALID) → weggelassen
            "customerGets": {"value": {"discountAmount": {"amount": "5.00", "appliesOnEachItem": False}}, "items": {"all": True}}}


M_CREATE = ("mutation FreundCode($d: DiscountCodeBasicInput!) { discountCodeBasicCreate(basicCodeDiscount: $d) { codeDiscountNode { id codeDiscount { ... on DiscountCodeBasic "
            "{ title status startsAt endsAt usageLimit appliesOncePerCustomer discountClasses combinesWith { orderDiscounts productDiscounts shippingDiscounts } "
            "minimumRequirement { ... on DiscountMinimumSubtotal { greaterThanOrEqualToSubtotal { amount } } } } } } userErrors { field code message } } }")
Q_CODE = ('query($c:String!){ codeDiscountNodeByCode(code:$c){ id codeDiscount{ ... on DiscountCodeBasic { title status startsAt endsAt usageLimit asyncUsageCount '
          'appliesOncePerCustomer discountClasses summary combinesWith{orderDiscounts productDiscounts shippingDiscounts} '
          'minimumRequirement{ ... on DiscountMinimumSubtotal{ greaterThanOrEqualToSubtotal{amount} } } } } } }')


def jetzt_utc():
    return dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")


def s_code(gql, th):
    vorhanden = gql(Q_CODE, {"c": CODE})["codeDiscountNodeByCode"]
    if vorhanden:
        c0 = vorhanden["codeDiscount"]
        print("FREUND5 steht schon:", json.dumps(c0, ensure_ascii=False)[:400])
        ist = float(c0["minimumRequirement"]["greaterThanOrEqualToSubtotal"]["amount"])
        if abs(ist - float(MINDESTWERT)) < 0.001:
            return
        print(f"Mindestwert {ist:.2f} → {float(MINDESTWERT):.2f} (Test Fall B)")
        if not SCHARF:
            print("TROCKEN — SCHARF=1 aktualisiert"); return
        d = code_eingabe(CODE_TITEL, CODE, c0["startsAt"], ENDE, LIMIT, MINDESTWERT)
        r = gql("mutation($id:ID!,$d:DiscountCodeBasicInput!){discountCodeBasicUpdate(id:$id, basicCodeDiscount:$d){codeDiscountNode{id} userErrors{field code message}}}",
                {"id": vorhanden["id"], "d": d})["discountCodeBasicUpdate"]
        if r["userErrors"]:
            raise SystemExit(f"userErrors {r['userErrors']}")
        n2 = gql(Q_CODE, {"c": CODE})["codeDiscountNodeByCode"]["codeDiscount"]
        print("aktualisiert:", json.dumps(n2, ensure_ascii=False)[:500])
        return
    d = code_eingabe(CODE_TITEL, CODE, jetzt_utc(), ENDE, LIMIT, MINDESTWERT)
    print("Eingabe:", json.dumps(d, ensure_ascii=False)[:500])
    if not SCHARF:
        print("TROCKEN — SCHARF=1 legt den Code an"); return
    r = gql(M_CREATE, {"d": d})["discountCodeBasicCreate"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {r['userErrors']}")
    nach = gql(Q_CODE, {"c": CODE})["codeDiscountNodeByCode"]
    c = nach["codeDiscount"]
    ok = (c["status"] == "ACTIVE" and c["usageLimit"] == LIMIT and c["appliesOncePerCustomer"] and not c["combinesWith"]["orderDiscounts"]
          and not c["combinesWith"]["productDiscounts"] and c["combinesWith"]["shippingDiscounts"] and c["asyncUsageCount"] == 0
          and abs(float(c["minimumRequirement"]["greaterThanOrEqualToSubtotal"]["amount"]) - float(MINDESTWERT)) < 0.001)   # Shopify liefert «35.0»
    print(json.dumps(c, ensure_ascii=False))
    print("FREUND5 angelegt:", nach["id"], "· zurückgelesen", "✓" if ok else "✗ (abweichend — prüfen)")
    open(os.path.join(DF, "code-id.txt"), "w").write(nach["id"] + "\n")


def code_abschalten(gql):
    n = gql(Q_CODE, {"c": CODE})["codeDiscountNodeByCode"]
    if not n:
        print("FREUND5 gibt es nicht"); return
    if not SCHARF:
        print("TROCKEN — SCHARF=1 deaktiviert", n["id"]); return
    r = gql("mutation($id:ID!){discountCodeDeactivate(id:$id){codeDiscountNode{id} userErrors{field code message}}}", {"id": n["id"]})["discountCodeDeactivate"]
    print("deaktiviert:" if not r["userErrors"] else "Fehler:", r["userErrors"] or n["id"])


# ───────────────────────────── Schritt 3 (Warenkorb-Test ohne Zahlung)
def sf_token(gql):
    p = "/tmp/sf_token.txt"
    if os.path.exists(p) and os.path.getsize(p) > 10:
        return open(p).read().strip()
    r = gql('mutation{storefrontAccessTokenCreate(input:{title:"testkorb-0312"}){storefrontAccessToken{accessToken} userErrors{field message}}}')["storefrontAccessTokenCreate"]
    if r["userErrors"]:
        raise SystemExit(f"Storefront-Token: {r['userErrors']}")
    t = r["storefrontAccessToken"]["accessToken"]
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.write(fd, (t + "\n").encode()); os.close(fd)
    return t


def sf(tok, q, v):
    r = urllib.request.Request(f"https://{SHOP}/api/2025-10/graphql.json", data=json.dumps({"query": q, "variables": v}).encode(),
                               headers={"X-Shopify-Storefront-Access-Token": tok, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=60))


CART = """mutation($lines:[CartLineInput!]!,$adr:MailingAddressInput!,$codes:[String!]){
 cartCreate(input:{lines:$lines, discountCodes:$codes, buyerIdentity:{countryCode:CH, deliveryAddressPreferences:[{deliveryAddress:$adr}]}}){
  cart{ id discountCodes{ code applicable }
    cost{ subtotalAmount{amount} totalAmount{amount} }
    discountAllocations{ discountedAmount{amount} }
    lines(first:10){ nodes{ quantity cost{ subtotalAmount{amount} totalAmount{amount} } } }
    deliveryGroups(first:5){ nodes{ deliveryOptions{ title estimatedCost{amount} } } } }
  userErrors{ field message } } }"""
ADR = {"address1": "Dorfstrasse 1", "city": "Belp", "zip": "3123", "country": "Switzerland", "province": "BE"}


def korb(tok, lines, codes):
    d = sf(tok, CART, {"lines": lines, "adr": ADR, "codes": codes})
    if d.get("errors"):
        return {"fehler": json.dumps(d["errors"], ensure_ascii=False)[:200]}
    c = d["data"]["cartCreate"]
    if c["userErrors"]:
        return {"fehler": str(c["userErrors"])[:200]}
    k = c["cart"]
    opts = [(o["title"], float(o["estimatedCost"]["amount"])) for g in k["deliveryGroups"]["nodes"] for o in g["deliveryOptions"]]
    return {"vor_rabatt": sum(float(x["cost"]["subtotalAmount"]["amount"]) for x in k["lines"]["nodes"]),
            "zwischen": float(k["cost"]["subtotalAmount"]["amount"]), "rabatt": sum(float(x["discountedAmount"]["amount"]) for x in k["discountAllocations"]),
            "versand": min((p for _, p in opts), default=None), "total": float(k["cost"]["totalAmount"]["amount"]),
            "codes": [(x["code"], x["applicable"]) for x in k["discountCodes"]]}


def s_test(gql, th):
    tok = sf_token(gql)
    ids = {"A": ("gid://shopify/ProductVariant/55732479099265", 1), "B": ("gid://shopify/ProductVariant/55748880073089", 1), "C": ("gid://shopify/ProductVariant/55743294800257", 1)}
    # D: drei Stück aus einer Mengenrabatt-Kollektion (der Automatik-Rabatt «ab 3 Stück 10 %»), E: Geschenkkarte CHF 50
    g = gql('query{ p:productByHandle(handle:"luxestyle-gutschein"){ variants(first:10){ nodes{ id title price } } } }')
    karten = [(v["id"], float(v["price"])) for v in g["p"]["variants"]["nodes"]]
    ids["E"] = (next((i for i, p in karten if abs(p - 50.0) < 0.01), karten[0][0]), 1)
    ids["D"] = (ids["A"][0], 3)
    faelle = [("A", ids["A"], ["FREUND5"], "ein Artikel CHF 39.90"), ("B", ids["B"], ["FREUND5"], "ENTSCHEIDUNGSFALL: ein Artikel CHF 54.90 (Gratisversand-Schwelle 50)"),
              ("C", ids["C"], ["FREUND5"], "ein Artikel CHF 69.90"), ("D", ids["D"], ["FREUND5"], "drei Stück Fall A (Mengenrabatt ab 3 Stück)"),
              ("E", ids["E"], ["FREUND5"], "Geschenkkarte CHF 50: der Code darf nichts abziehen"), ("F", ids["A"], ["WELCOME10", "FREUND5"], "Fall A mit beiden Codes: nie beide")]
    zeilen, bestanden, fall_b = [], True, None
    for name, (gid_v, menge), codes, text in faelle:
        lines = [{"merchandiseId": gid_v, "quantity": menge}]
        ohne, mit = korb(tok, lines, []), korb(tok, lines, codes)
        time.sleep(1.5)
        if "fehler" in ohne or "fehler" in mit:
            zeilen.append(f"| {name} | {text} | FEHLER {ohne.get('fehler') or mit.get('fehler')} |||||"); bestanden = False; continue
        teurer = mit["total"] > ohne["total"] + 0.001
        if name == "B":
            fall_b = (mit, ohne)
        if name == "E" and mit["rabatt"] > 0.001:
            bestanden = False
        if teurer:
            bestanden = False
        zeilen.append(f"| {name} | {text} | {mit['zwischen']:.2f} | {mit['rabatt']:.2f} | {mit['versand']} | {mit['total']:.2f} | {ohne['total']:.2f} | {'TEURER' if teurer else 'ok'} | {mit['codes']} |")
    md = ["# Warenkorb-Test FREUND5 (02.12.2026, Storefront-cartCreate, keine Bestellung, keine Zahlung)", "",
          "| Fall | Beschreibung | Zwischensumme | Rabatt | Versand | Total mit Code | Total ohne Code | Urteil | Codes |", "|---|---|---|---|---|---|---|---|---|", *zeilen, "",
          f"Bestanden (in keinem Fall teurer mit Code, Geschenkkarte ohne Abzug): {'JA' if bestanden else 'NEIN'}", ""]
    if fall_b:
        mit, ohne = fall_b
        md.append(f"Fall B: Versand mit Code {mit['versand']} gegen ohne Code {ohne['versand']} → " + (f"Mindestwert {MINDESTWERT} reicht (der Code verteuert keinen Fall)" if (mit["versand"] or 0) == 0 else "ACHTUNG: Mindestwert zu niedrig, Gratisversand-Schwelle 50 wird unterschritten"))
    open(os.path.join(DF, "TEST.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))


# ───────────────────────────── Schritt 4 bis 6 (Seiten)
Q_SEITE = 'query($q:String!){pages(first:5,query:$q){nodes{id handle title isPublished body}}}'


def s_seiten(gql, th):
    for handle, titel, f in SEITEN:
        body = datei(f)
        if MINDESTWERT != "55.00":
            body = body.replace("CHF 55", f"CHF {MINDESTWERT.split('.')[0]}")
        s = gql(Q_SEITE, {"q": f"handle:{handle}"})["pages"]["nodes"]
        if s:
            print(f"  {handle}: steht schon (veröffentlicht {s[0]['isPublished']})"); continue
        print(f"  {handle}: neu, {len(body)} Zeichen, Skript {'<script' in body}")
        if not SCHARF:
            continue
        p = {"title": titel, "handle": handle, "body": body, "isPublished": False,
             "metafields": [{"namespace": "seo", "key": "hidden", "type": "number_integer", "value": "1"}]}
        r = gql("mutation($p:PageCreateInput!){pageCreate(page:$p){page{id handle isPublished} userErrors{field code message}}}", {"p": p})["pageCreate"]
        if r["userErrors"]:
            raise SystemExit(f"{handle}: {r['userErrors']}")
        nach = gql(Q_SEITE, {"q": f"handle:{handle}"})["pages"]["nodes"][0]
        ok = "<script" in nach["body"] and not nach["isPublished"]
        print(f"  {handle}: angelegt {nach['id']} · unveröffentlicht · Skript im Body {'✓' if '<script' in nach['body'] else '✗ (Shopify entfernt Skripte → Rückfall templates/page.freunde.json)'}")
        if not ok:
            print("  ⚠️ Rücklesen weicht ab")
    if not SCHARF:
        print("TROCKEN — SCHARF=1 legt die Seiten an")


def s_veroeffentlichen(gql, th, an=True):
    for handle, titel, f in SEITEN:
        s = gql(Q_SEITE, {"q": f"handle:{handle}"})["pages"]["nodes"]
        if not s:
            print(f"  {handle}: fehlt"); continue
        if s[0]["isPublished"] == an:
            print(f"  {handle}: schon {'veröffentlicht' if an else 'unveröffentlicht'}"); continue
        if not SCHARF:
            print(f"  {handle}: TROCKEN — SCHARF=1 setzt isPublished={an}"); continue
        r = gql("mutation($id:ID!,$p:PageUpdateInput!){pageUpdate(id:$id,page:$p){page{handle isPublished} userErrors{field code message}}}", {"id": s[0]["id"], "p": {"isPublished": an}})["pageUpdate"]
        print(f"  {handle}: isPublished={r['page']['isPublished'] if r['page'] else '?'} {r['userErrors'] or ''}")


def seiten_loeschen(gql):
    for handle, _, _ in SEITEN:
        s = gql(Q_SEITE, {"q": f"handle:{handle}"})["pages"]["nodes"]
        if s and SCHARF:
            print("  gelöscht:", handle, gql("mutation($id:ID!){pageDelete(id:$id){deletedPageId userErrors{field message}}}", {"id": s[0]["id"]})["pageDelete"])
        elif s:
            print("  TROCKEN — SCHARF=1 löscht", handle)


# ───────────────────────────── Schritt 5 (Richtlinien)
def agb_neu(alt, datum):
    if MARKE_AGB in alt:
        return alt, "schon"
    a = "<p><strong>Stand: "
    m = re.findall(r"<p><strong>Stand: [^<]*</strong></p>", alt)
    if len(m) != 1:
        return None, "anker"
    n = alt.replace(m[0], f"<p><strong>Stand: {datum}</strong></p>").rstrip("\n") + "\n" + datei("agb-block.html").strip() + "\n"
    n = n.replace("CHF 55", f"CHF {MINDESTWERT.split('.')[0]}") if MINDESTWERT != "55.00" else n
    return n, "neu"


def ds_neu(alt, datum):
    if "<h3>Freunde-Aktion</h3>" in alt:
        return alt, "schon"
    if alt.count("<h3>Aufsichtsbehörde</h3>") != 1:
        return None, "anker"
    m = re.findall(r"Letzte Fassung: [0-9]+\. [A-Za-zä]+ [0-9]{4}", alt)
    if len(m) != 1:
        return None, "anker"
    n = alt.replace("<h3>Aufsichtsbehörde</h3>", datei("datenschutz-block.html").strip() + "\n<h3>Aufsichtsbehörde</h3>").replace(m[0], f"Letzte Fassung: {datum}")
    return n, "neu"


def s_recht(gql, th):
    pol = {p["type"]: p["body"] for p in gql("query{shop{shopPolicies{type body}}}")["shop"]["shopPolicies"]}
    datum = datum_text()
    plan = {"TERMS_OF_SERVICE": agb_neu(pol["TERMS_OF_SERVICE"], datum), "PRIVACY_POLICY": ds_neu(pol["PRIVACY_POLICY"], datum)}
    for typ, (n, st) in plan.items():
        print(f"  {typ}: {st}")
        if st == "anker":
            raise SystemExit(f"{typ}: Anker passt nicht — nichts geschrieben")
    if not SCHARF:
        print("TROCKEN — SCHARF=1 schreibt AGB und Datenschutz"); return
    for typ, (n, st) in plan.items():
        if st == "schon":
            continue
        r = gql("mutation($p:ShopPolicyInput!){shopPolicyUpdate(shopPolicy:$p){shopPolicy{type updatedAt} userErrors{field code message}}}", {"p": {"type": typ, "body": n}})["shopPolicyUpdate"]
        if r["userErrors"]:
            raise SystemExit(f"{typ}: {r['userErrors']}")
    nach = {p["type"]: p["body"] for p in gql("query{shop{shopPolicies{type body}}}")["shop"]["shopPolicies"]}
    ok_agb = MARKE_AGB in nach["TERMS_OF_SERVICE"] and "Freunde-Aktion (bis 31. März 2027)" in nach["TERMS_OF_SERVICE"]
    ok_ds = "<h3>Freunde-Aktion</h3>" in nach["PRIVACY_POLICY"] and "Bewertungseinladungen über Trustpilot" in nach["PRIVACY_POLICY"]
    print(f"  zurückgelesen: AGB {'✓' if ok_agb else '✗'} · Datenschutz {'✓' if ok_ds else '✗'}")


def recht_zurueck(gql):
    for typ, name, marke in (("TERMS_OF_SERVICE", "agb-vorher.html", MARKE_AGB), ("PRIVACY_POLICY", "datenschutz-vorher.html", "<h3>Freunde-Aktion</h3>")):
        pol = {p["type"]: p["body"] for p in gql("query{shop{shopPolicies{type body}}}")["shop"]["shopPolicies"]}
        if marke not in pol[typ]:
            print(f"  {typ}: Freunde-Text steht nicht drin"); continue
        if not SCHARF:
            print(f"  {typ}: TROCKEN — SCHARF=1 schreibt die Sicherung zurück"); continue
        r = gql("mutation($p:ShopPolicyInput!){shopPolicyUpdate(shopPolicy:$p){shopPolicy{type} userErrors{field code message}}}", {"p": {"type": typ, "body": datei(name)}})["shopPolicyUpdate"]
        print(f"  {typ}: zurückgeschrieben {r['userErrors'] or '✓'}")


# ───────────────────────────── Dankeschön für die Werbenden (nach Zustellung, von Hand ausgelöst)
DANKE_LEDGER = os.path.join(DF, "danke-ledger.tsv")   # Bestellung der Freundin \t Bestellnummer der Werbenden \t Code \t Datum
Q_BEST_CODE = """query($q:String!){ orders(first:50, query:$q, sortKey:CREATED_AT, reverse:true){ nodes{
  id name createdAt cancelledAt
  customAttributes{ key value }
  totalRefundedSet{ shopMoney{ amount } }
  customer{ id }
  shippingAddress{ address1 zip }
  fulfillments(first:5){ displayStatus deliveredAt } } } }"""


def danke_ledger():
    try:
        return {z.split("\t")[0] for z in open(DANKE_LEDGER, encoding="utf-8").read().splitlines() if z.strip() and not z.startswith("#")}
    except OSError:
        return set()


def empfehlung(o):
    for a in o.get("customAttributes") or []:
        if a.get("key") == "Empfohlen von" and re.fullmatch(r"[0-9]{3,6}", (a.get("value") or "").strip()):
            return a["value"].strip()
    return None


def danke_faellig(orders, erledigt):
    """Rein. Fällig = Bestellung mit FREUND5 UND Empfehlungsnummer, nicht storniert, nichts erstattet, alle Sendungen zugestellt, noch nicht im Ledger."""
    aus = []
    for o in orders:
        ref = empfehlung(o)
        ful = o.get("fulfillments") or []
        if not ref or o["name"] in erledigt or o.get("cancelledAt"):
            continue
        if float(((o.get("totalRefundedSet") or {}).get("shopMoney") or {}).get("amount") or 0) > 0:
            continue
        if ful and all(f.get("displayStatus") == "DELIVERED" for f in ful):
            aus.append((o["name"], ref))
    return aus


def danke_eingabe(titel, code, kunde_gid, beginn, ende):
    """Persönlicher Code über CHF 5, nur für die werbende Kundin, einmal einlösbar, 60 Tage."""
    d = code_eingabe(titel, code, beginn, ende, 1, MINDESTWERT)
    d["context"] = {"customers": {"add": [kunde_gid]}}
    return d


def s_danke(gql, nr):
    """danke <Bestellnummer der Freundin>: prüft alles, legt (nur SCHARF=1) den persönlichen Code an, trägt das Ledger ein, druckt den Mailtext (Versand von Hand)."""
    nr = nr.lstrip("#")
    erledigt = danke_ledger()
    bn = gql(Q_BEST_CODE, {"q": f"discount_code:{CODE} name:#{nr}"})["orders"]["nodes"]
    if not bn:
        raise SystemExit(f"#{nr}: keine Bestellung mit {CODE}")
    o = bn[0]
    if o["name"] in erledigt:
        raise SystemExit(f"{o['name']}: Dankeschön steht schon im Ledger")
    if not danke_faellig([o], erledigt):
        raise SystemExit(f"{o['name']}: noch nicht fällig (zugestellt? nichts erstattet? Empfehlungsnummer im Warenkorb-Attribut?)")
    ref = empfehlung(o)
    wb = gql(Q_BEST_CODE, {"q": f"name:#{ref}"})["orders"]["nodes"]
    if not wb or wb[0]["name"].lstrip("#") != ref:
        raise SystemExit(f"Bestellung der Werbenden #{ref} nicht gefunden — von Hand klären")
    w = wb[0]
    if not w.get("customer") or not o.get("customer"):
        raise SystemExit("Kunde fehlt an einer der beiden Bestellungen — von Hand klären")
    if w["customer"]["id"] == o["customer"]["id"]:
        raise SystemExit("Eigenbestellung (dieselbe Kunden-ID) — kein Dankeschön")
    a1, a2 = (w.get("shippingAddress") or {}), (o.get("shippingAddress") or {})
    if a1 and a2 and (a1.get("address1") or "").strip().lower() == (a2.get("address1") or "").strip().lower() and a1.get("zip") == a2.get("zip"):
        raise SystemExit("Dieselbe Lieferadresse — kein Dankeschön (AGB: Bestellungen an dieselbe Adresse zählen nicht)")
    schon = sum(1 for z in open(DANKE_LEDGER, encoding="utf-8").read().splitlines() if z.split("\t")[1:2] == [ref]) if os.path.exists(DANKE_LEDGER) else 0
    if schon >= 3:
        raise SystemExit(f"#{ref} hat schon {schon} Dankeschön-Codes (Höchstwert 3)")
    code = "DANKE-" + "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(6))
    beginn = jetzt_utc()
    ende = (dt.datetime.utcnow() + dt.timedelta(days=60)).strftime("%Y-%m-%dT23:59:59Z")
    d = danke_eingabe(f"Danke-Code für #{ref} (vermittelt {o['name']})", code, w["customer"]["id"], beginn, ende)
    print(f"{o['name']} → Werbende #{ref}, Code {code}, gültig bis {ende[:10]}")
    if not SCHARF:
        print("TROCKEN — SCHARF=1 legt den Code an und trägt das Ledger ein"); return
    r = gql(M_CREATE, {"d": d})["discountCodeBasicCreate"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {r['userErrors']}")
    print("angelegt:", json.dumps(r["codeDiscountNode"], ensure_ascii=False)[:400])
    with open(DANKE_LEDGER, "a", encoding="utf-8") as f:
        f.write(f"{o['name']}\t{ref}\t{code}\t{dt.date.today().isoformat()}\n")
    print(f"Ledger ergänzt. Mailtext: dropship/freunde-0212/mail-texte.txt (Dankeschön) mit Code {code}; Versand von Hand, nie an eine Bewertung koppeln.")


# ───────────────────────────── Prüfzeile
def zeile(gql, th):
    try:
        n = gql(Q_CODE, {"c": CODE})["codeDiscountNodeByCode"]
        s = gql(Q_SEITE, {"q": "handle:freunde* OR handle:freundin*"})["pages"]["nodes"]
        _, raw, _ = theme_lesen(gql, th)
        c = (n or {}).get("codeDiscount") or {}
        bestell = ""
        if int(c.get("asyncUsageCount") or 0) > 0:
            bn = gql(Q_BEST_CODE, {"q": f"discount_code:{CODE}"})["orders"]["nodes"]
            fall = danke_faellig(bn, danke_ledger())
            bestell = (f" · Bestellungen mit Code {len(bn)} (mit Empfehlung {sum(1 for o in bn if empfehlung(o))})"
                       + (f" · ⚠️ Dankeschön fällig: {', '.join(f'{a}→#{b}' for a, b in fall)} (python3 automation/freunde_trustpilot_0312.py danke <Nr>)" if fall else ""))
        return (f"FREUNDE: Code {c.get('status', 'fehlt')} {c.get('asyncUsageCount', 0)}/{c.get('usageLimit', LIMIT)} Einlösungen{bestell} · Seiten "
                f"{sum(1 for x in s if x['isPublished'])}/{len(SEITEN)} veröffentlicht · Fusszeile Trustpilot {'ja' if 'Bewerte uns auf Trustpilot' in raw else 'NEIN'}, "
                f"Freunde-Link {'ja' if '/pages/freunde-einladen' in raw else 'nein'}")
    except Exception as e:  # noqa: BLE001
        return f"FREUNDE: unklar ({type(e).__name__}: {str(e)[:100]})"


# ───────────────────────────── Selbsttest
def selbsttest():
    f = []
    raw = "/*\n * Kopf\n */\n" + json.dumps({"sections": {"footer": {"blocks": {"text_lx_kontakt": {"settings": {"text": '<p><a href="/policies/refund-policy">30 Tage Rückgabe (ausser selbst gestaltete Artikel)</a></p>', "x": "y"}}}}}}, ensure_ascii=False, indent=2)
    n, st = ersetzen(raw, TP_ALT, TP_NEU, "Bewerte uns auf Trustpilot")
    if st != "neu" or "Bewerte uns auf Trustpilot" not in n:
        f.append(f"trustpilot: {st}")
    else:
        zerlegen(n)
        if ersetzen(n, TP_ALT, TP_NEU, "Bewerte uns auf Trustpilot") != (n, "schon"):
            f.append("trustpilot nicht idempotent")
        n2, st2 = ersetzen(n, FR_ALT, FR_NEU, "/pages/freunde-einladen")
        if st2 != "neu" or "Freunde einladen: CHF 5 für beide" not in n2:
            f.append(f"fusslink: {st2}")
        else:
            zerlegen(n2)
            a, s3 = zurueckbauen(n2, FR_ALT, FR_NEU)
            b, s4 = zurueckbauen(a, TP_ALT, TP_NEU)
            if (s3, s4) != ("zurueck", "zurueck") or b != raw:
                f.append("Rückbau ergibt nicht den Ausgangstext")
    if ersetzen(raw.replace("</a></p>", "</a></p></p>"), TP_ALT, TP_NEU, "Bewerte uns auf Trustpilot")[1] != "anker":
        f.append("verändertes Ende nicht erkannt")
    if anzahl_aenderungen(raw, raw.replace('"x": "y"', '"x": "z"').replace(TP_ALT, TP_NEU)) != 2:
        f.append("zweite Änderung nicht gezählt")
    d = code_eingabe("t", "X", "2026-12-03T00:00:00Z", ENDE, 30, "35.00")
    if d["customerGets"]["value"]["discountAmount"]["amount"] != "5.00" or d["combinesWith"]["orderDiscounts"] or d["usageLimit"] != 30:
        f.append("Code-Eingabe")
    if not (5 / 35 <= 0.15):
        f.append("15-%-Regel")
    agb = "<p><strong>Stand: 5. Oktober 2026</strong></p>\n<p>Text</p>\n<!-- lx-geschenkkarte-agb -->\n"
    if os.path.exists(os.path.join(DF, "agb-block.html")):
        n3, s5 = agb_neu(agb, "3. Dezember 2026")
        if s5 != "neu" or "Stand: 3. Dezember 2026" not in n3 or MARKE_AGB not in n3 or agb_neu(n3, "x")[1] != "schon":
            f.append(f"agb: {s5}")
        ds = "<p>x</p><h3>Aufsichtsbehörde</h3><p>Letzte Fassung: 26. November 2026</p>"
        n4, s6 = ds_neu(ds, "3. Dezember 2026")
        if s6 != "neu" or "Letzte Fassung: 3. Dezember 2026" not in n4 or n4.index("<h3>Freunde-Aktion</h3>") > n4.index("<h3>Aufsichtsbehörde</h3>") or ds_neu(n4, "x")[1] != "schon":
            f.append(f"datenschutz: {s6}")
        if ds_neu("<p>x</p>", "x")[1] != "anker":
            f.append("Datenschutz-Anker")
    try:
        z = lambda name, ref, ful, erst="0", storno=None: {"name": name, "cancelledAt": storno, "customAttributes": [{"key": "Empfohlen von", "value": ref}] if ref else [],
                                                            "totalRefundedSet": {"shopMoney": {"amount": erst}}, "fulfillments": [{"displayStatus": x} for x in ful]}
        fall = danke_faellig([z("#1", "1036", ["DELIVERED"]), z("#2", "1036", ["IN_TRANSIT"]), z("#3", "1036", ["DELIVERED"], "5.00"), z("#4", None, ["DELIVERED"]),
                              z("#5", "1036", ["DELIVERED"], storno="2026-12-03"), z("#6", "1036", []), z("#7", "abc", ["DELIVERED"]), z("#8", "1036", ["DELIVERED", "DELIVERED"])], {"#8"})
        if fall != [("#1", "1036")]:
            f.append(f"danke_faellig: {fall}")
        di = danke_eingabe("t", "DANKE-X", "gid://shopify/Customer/1", "2026-12-03T00:00:00Z", "2027-02-01T23:59:59Z")
        if di["usageLimit"] != 1 or di["context"] != {"customers": {"add": ["gid://shopify/Customer/1"]}} or di["customerGets"]["value"]["discountAmount"]["amount"] != "5.00":
            f.append("danke_eingabe")
    except Exception as e:  # noqa: BLE001
        f.append(f"danke-Selbsttest: {e}")
    if "FREUND5" in datei("seite-einladen.html").split("<script>")[0] if os.path.exists(os.path.join(DF, "seite-einladen.html")) else False:
        f.append("Code steht im sichtbaren Seitentext")
    if f:
        print("SELBSTTEST FEHLER:", *f, sep="\n  "); return 1
    print("Selbsttest OK")
    return 0


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "selbsttest":
        return selbsttest()
    if cmd not in ("sicherungen", "trustpilot", "code", "test", "seiten", "recht", "veroeffentlichen", "fusslink", "pruefen", "zurueck", "danke"):
        print(__doc__); return 2
    gql, th = netz()
    if cmd == "sicherungen":
        s_sicherungen(gql, th)
    elif cmd == "trustpilot":
        footer_aendern(gql, th, TP_ALT, TP_NEU, "Bewerte uns auf Trustpilot")
    elif cmd == "code":
        s_code(gql, th)
    elif cmd == "test":
        s_test(gql, th)
    elif cmd == "seiten":
        s_seiten(gql, th)
    elif cmd == "recht":
        s_recht(gql, th)
    elif cmd == "veroeffentlichen":
        s_veroeffentlichen(gql, th)
    elif cmd == "fusslink":
        footer_aendern(gql, th, FR_ALT, FR_NEU, "/pages/freunde-einladen")
    elif cmd == "pruefen":
        print(zeile(gql, th))
    elif cmd == "danke":
        if len(sys.argv) < 3:
            print("danke <Bestellnummer der Freundin>"); return 2
        s_danke(gql, sys.argv[2])
    elif cmd == "zurueck":
        was = sys.argv[2] if len(sys.argv) > 2 else ""
        if was in ("fusslink", "alles"):
            footer_aendern(gql, th, FR_ALT, FR_NEU, "/pages/freunde-einladen", zurueck=True)
        if was in ("trustpilot", "alles"):
            footer_aendern(gql, th, TP_ALT, TP_NEU, "Bewerte uns auf Trustpilot", zurueck=True)
        if was in ("seiten", "alles"):
            s_veroeffentlichen(gql, th, an=False)
        if was in ("code", "alles"):
            code_abschalten(gql)
        if was in ("recht", "alles"):
            recht_zurueck(gql)
        if was not in ("trustpilot", "fusslink", "code", "seiten", "recht", "alles"):
            print("zurueck <trustpilot|fusslink|code|seiten|recht|alles>"); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
