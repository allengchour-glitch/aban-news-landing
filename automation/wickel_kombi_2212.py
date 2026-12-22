#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wickel_kombi_2212.py — «Wickel-Kombi» für den Rizinusöl-Wickel (22.12.2026, Betreiber «kombi-angebot», «ja mach live»).

ZUSAGE (wörtlich freigegeben): «Wickel-Kombi: 2 nach Wahl −10 %, 3 nach Wahl −15 %, frei mischbar (Klett, Knöpfe, Bauch, Nacken, alle Farben),
automatisch im Warenkorb, ohne Code. 2 Stück kosten CHF 30.42 statt 33.80.»

TEILE: (1) zwei automatische Rabatte NUR auf dieses Produkt, (2) Hinweis + Knopf auf der Produktseite (templates/product.json, Block
lux_mengenrabatt), (3) «noch CHF X bis zum Gratisversand» rechnet mit 15 % statt 10 %, sobald ein Wickel im Korb liegt (cart-summary, Versandbalken
in theme.liquid, cart.lux-chlager, lx-warenkorb-ergaenzung), (4) Ratgeber DE + FR.
SCHALTER = Produkt-Tag «wickel-kombi» (Produktseite: Tag UND Produkt-ID, damit ein kopiertes Produkt den Rabatt nie verspricht; Warenkorb: Tag).
Tag weg = Seite, Balken und Warenkorb zeigen sofort wieder «ab 2 Stück 5 %, ab 3 Stück 10 %», ohne Theme-Änderung.

  python3 automation/wickel_kombi_2212.py                       Trockenlauf Theme (zeigt, was sich ändern würde)
  SCHARF=1 python3 automation/wickel_kombi_2212.py --theme      Sicherung theme_backup/*.vor-wickelkombi-2212, schreiben, zurücklesen
  SCHARF=1 python3 automation/wickel_kombi_2212.py --texte      Ratgeber DE + FR (Sicherung dropship/wickel-kombi-2212/artikel_vorher.json)
  SCHARF=1 python3 automation/wickel_kombi_2212.py --an         Rabatte einschalten + Tag setzen
  SCHARF=1 python3 automation/wickel_kombi_2212.py --zurueck    RÜCKWEG in einem Befehl: Tag weg, Ratgeber-Texte zurück, Rabatte aus
                                                                (Theme-Code bleibt liegen, ohne Tag wirkungslos)
  python3 automation/wickel_kombi_2212.py --selbsttest          ohne Netz
Wächter: automation/wickel_kombi_wache.py. Bericht: dropship/WICKEL-KOMBI-2212.md
"""
import json
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

PID_ZAHL = 16592643817863
PID = f"gid://shopify/Product/{PID_ZAHL}"
HANDLE = "rizinusol-wickel-wiederverwendbar-bauch-nacken"
BEISPIEL_VID = 66048961577351   # Rosa / Bauchwickel · Klett — das Beispiel rechnet mit dem LIVE-Preis dieser Variante
TAG = "wickel-kombi"
MARKE = "LX-WICKEL-KOMBI-2212"
RABATTE = {   # GID → (Titel, Mindestmenge, Anteil)
    "gid://shopify/DiscountAutomaticNode/2466071839111": ("Wickel-Kombi: 2 Stück −10 %", 2, 0.10),
    "gid://shopify/DiscountAutomaticNode/2466071871879": ("Wickel-Kombi: ab 3 Stück −15 %", 3, 0.15),
}
ARTIKEL = "gid://shopify/Article/1002487841153"
ORDNER = os.path.join(REPO, "dropship", "wickel-kombi-2212")
ART_SICH = os.path.join(ORDNER, "artikel_vorher.json")
MAX_ANTEIL = 15
VERSPRECHEN_15 = 5883   # ⌈50.00 / 0,85⌉ in Rappen: Warenwert vor Rabatt, ab dem auch mit −15 % CHF 50 bleiben

# ── Produktseite ──────────────────────────────────────────────────────────────────────────────────────────────────
PDP_ALT = "{%- if lx_mr_t contains 'mengenrabatt-a' or lx_mr_t contains 'mengenrabatt-b' -%}\n"
_JS = ("if(!window.fetch||!window.JSON)return true;var f=this,b=f.querySelector('button'),n=document.querySelector('product-form-component[data-product-id=&quot;%d&quot;] input[name=&quot;id&quot;]'),"
       "h=f.elements.namedItem('id'),ok=0;if(n){if(!n.value)return false;h.value=n.value;}b.disabled=true;"
       "fetch(f.getAttribute('action')+'.js',{method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify({items:[{id:+h.value,quantity:2}]})})"
       ".then(function(r){if(!r.ok)throw r;ok=1;return fetch('{{ routes.cart_url }}.js',{headers:{Accept:'application/json'}});}).then(function(r){return r.json();})"
       ".then(function(c){return import('@theme/events').then(function(m){document.dispatchEvent(new m.CartAddEvent(c,'lx-wickel-kombi',{source:'lx-wickel-kombi',itemCount:2,variantId:String(h.value)}));});})"
       ".then(function(){b.disabled=false;}).catch(function(){if(ok)location.href='{{ routes.cart_url }}';else f.submit();});return false;" % PID_ZAHL)
SATZ_DE = ("<strong>Wickel-Kombi:</strong> 2 Stück nach Wahl −10&nbsp;%, ab 3 Stück −15&nbsp;%. "
           "Farben und Ausführungen frei mischbar, im Warenkorb automatisch abgezogen.")
SATZ_FR = ("<strong>Combinaison au choix :</strong> 2 pièces −10&nbsp;%, dès 3 pièces −15&nbsp;%. "
           "Couleurs et modèles à mélanger librement, déduit automatiquement dans le panier.")
BSP_DE, BSP_FR = "2 Bauchwickel mit Klett: <strong>CHF ", "2 enveloppements abdominaux à velcro : <strong>CHF "
STATT_DE, STATT_FR = "</strong> statt ", "</strong> au lieu de "
KNOPF_DE, KNOPF_FR = "2× gewählte Ausführung in den Warenkorb", "Ajouter 2× le modèle choisi au panier"
KOMBI = ("{%- comment -%} " + MARKE + " (22.12.2026, Besitzerfreigabe «ja mach live»): nur Rizinusöl-Wickel, zwei automatische Rabatte «Wickel-Kombi: …» "
         "(2 Stück 10 %, ab 3 Stück 15 %). Schalter = Produkt-Tag " + TAG + "; Beispiel aus dem Variantenpreis gerechnet (Rabatt je Stück auf Rappen abgerundet wie die Kasse). "
         "Rückweg: automation/wickel_kombi_2212.py --zurueck {%- endcomment -%}\n"
         "{%- if closest.product.id == " + str(PID_ZAHL) + " and lx_mr_t contains '" + TAG + "' -%}\n"
         "{%- assign lx_wk_p = 0 -%}{%- for lx_wk_v in closest.product.variants -%}{%- if lx_wk_v.id == " + str(BEISPIEL_VID) + " -%}{%- assign lx_wk_p = lx_wk_v.price -%}{%- break -%}{%- endif -%}{%- endfor -%}\n"
         "{%- assign lx_wk_voll = lx_wk_p | times: 2 -%}{%- assign lx_wk_ab = lx_wk_p | divided_by: 10 | times: 2 -%}{%- assign lx_wk_neu = lx_wk_voll | minus: lx_wk_ab -%}\n"
         "<div class=\"lux-mengenrabatt lx-wickel-kombi\" style=\"margin:.2rem 0 .6rem;padding:.6rem .8rem;background:#f3f7f2;border:1px solid #cfe0cc;border-radius:8px;font-size:.9rem;line-height:1.4;color:#2c4a2a;\">\n"
         "<div>" + SATZ_DE + "{%- if lx_wk_p > 0 -%}<br>" + BSP_DE + "{{ lx_wk_neu | money_without_currency }}" + STATT_DE + "{{ lx_wk_voll | money_without_currency }}{%- endif -%}</div>\n"
         "{%- assign lx_wk_s = closest.product.selected_or_first_available_variant -%}{%- if lx_wk_s.available -%}\n"
         "<form method=\"post\" action=\"{{ routes.cart_add_url }}\" accept-charset=\"UTF-8\" style=\"margin:.5rem 0 0;\" onsubmit=\"" + _JS + "\">"
         "<input type=\"hidden\" name=\"id\" value=\"{{ lx_wk_s.id }}\"><input type=\"hidden\" name=\"quantity\" value=\"2\">"
         "<button type=\"submit\" style=\"font:inherit;font-weight:600;min-height:44px;padding:.45rem .9rem;border:1px solid #2c4a2a;border-radius:8px;background:#fff;color:#2c4a2a;cursor:pointer;\">" + KNOPF_DE + "</button></form>\n"
         "{%- endif -%}\n</div>\n")
PDP_NEU = KOMBI + "{%- elsif lx_mr_t contains 'mengenrabatt-a' or lx_mr_t contains 'mengenrabatt-b' -%}\n"
FR_ALT = "'href=\"/fr/collections/mengenrabatt-ab-3-stueck\"' }}{%- else -%}{{ lx_fr_lux_mengenrabatt }}"
FR_NEU = ("'href=\"/fr/collections/mengenrabatt-ab-3-stueck\"'"
          + "".join(f" | replace: '{a}', '{b}'" for a, b in ((SATZ_DE, SATZ_FR), (BSP_DE, BSP_FR), (STATT_DE, STATT_FR), (KNOPF_DE, KNOPF_FR)))
          + " }}{%- else -%}{{ lx_fr_lux_mengenrabatt }}")


def _j(s):
    """Zeichenkette so, wie sie im rohen JSON der Vorlage steht (ohne äussere Anführungszeichen)."""
    return json.dumps(s, ensure_ascii=False)[1:-1]


# ── Warenkorb (Gratisversand-Rechnung) ────────────────────────────────────────────────────────────────────────────
# cart.items_subtotal_price ist im echten Korb SCHON rabattiert (gemessen 22.12.: 2 Wickel → original 3380, items_subtotal 3042). Darum rechnet der Wickel-Fall mit
# original_total_price und ERSETZT die alte Zahl: sonst stünde bei 2 Wickeln «noch 28.41» statt 25.03, bei 3 (57.70 → 49.06) «noch 9.77» statt 1.13.
_REST15 = ("{%%- assign %(r)s = 5883 | minus: cart.original_total_price -%%}"
           "{%%- assign %(r)s4 = 5000 | minus: cart.total_price | times: 20 | plus: 16 | divided_by: 17 -%%}{%%- if %(r)s4 > %(r)s -%%}{%%- assign %(r)s = %(r)s4 -%%}{%%- endif -%%}")
CS_LOOP_ALT = "{%- assign lux_kein_mr = false -%}{%- break -%}{%- endif -%}{%- endfor -%}\n"
CS_LOOP_NEU = CS_LOOP_ALT + ("      {%- comment -%} " + MARKE + ": Rizinusöl-Wickel (Tag wickel-kombi) = bis 15 % statt 10 % → «noch X» rechnet mit 58.83 statt 55.56 {%- endcomment -%}\n"
                             "      {%- assign lux_wickel = false -%}{%- for lux_wi in cart.items -%}{%- if lux_wi.product.tags contains 'wickel-kombi' -%}{%- assign lux_wickel = true -%}{%- break -%}{%- endif -%}{%- endfor -%}\n")
CS_ATTR_ALT = "{% if lux_kein_mr %} data-lux-kein-mr=\"1\"{% endif %}"
CS_ATTR_NEU = CS_ATTR_ALT + "{% if lux_wickel %} data-lux-wickel=\"1\"{% endif %}"
CS_REST_ALT = "{%- if lux_gv_rest2 > lux_gv_rest -%}{%- assign lux_gv_rest = lux_gv_rest2 -%}{%- endif -%}{%- endif -%}"
CS_REST_NEU = CS_REST_ALT[:-len("{%- endif -%}")] + "{%- if lux_wickel -%}" + _REST15 % {"r": "lux_gv_rest"} + "{%- endif -%}{%- endif -%}"

JS_ANKER = "Math.max(5556-sub, Math.floor(((5000-tot)*10+8)/9)));\n"
JS_ZEILE = ("    if(!gratis&&(cart.kein_mr!==undefined?cart.wickel===true:!!document.querySelector('.lux-gratisversand[data-lux-wickel=\"1\"]')))"
            "rest=Math.max(5883-(cart.original_total_price||sub),Math.floor(((5000-tot)*20+16)/17)); /* " + MARKE + ": Rizinusoel-Wickel im Korb = bis 15 % statt 10 % */\n")

CH_ALT = "\"kein_mr\":{{ lux_kein | json }}}"
CH_NEU = "\"kein_mr\":{{ lux_kein | json }}{%- for lux_wi in cart.items -%}{%- if lux_wi.product.tags contains 'wickel-kombi' -%},\"wickel\":true,\"original_total_price\":{{ cart.original_total_price | json }}{%- break -%}{%- endif -%}{%- endfor -%}}"

WE_LOOP_ALT = "{%- assign lx_wke_mr = true -%}{%- endif -%}\n"
WE_LOOP_NEU = WE_LOOP_ALT + "    {%- if lx_wke_i.product.tags contains 'wickel-kombi' -%}{%- assign lx_wke_wk = true -%}{%- endif -%}{%- comment -%} " + MARKE + " {%- endcomment -%}\n"
WE_INIT_ALT, WE_INIT_NEU = "{%- assign lx_wke_mr = false -%}", "{%- assign lx_wke_mr = false -%}{%- assign lx_wke_wk = false -%}"
WE_REST_ALT = "    {%- if lx_wke_rest2 > lx_wke_rest -%}{%- assign lx_wke_rest = lx_wke_rest2 -%}{%- endif -%}\n"
WE_REST_NEU = WE_REST_ALT + "    {%- if lx_wke_wk -%}" + _REST15 % {"r": "lx_wke_rest"} + "{%- endif -%}\n"

AENDERUNGEN = {
    "templates/product.json": [(_j(PDP_ALT), _j(PDP_NEU)), (_j(FR_ALT), _j(FR_NEU))],
    "snippets/cart-summary.liquid": [(CS_LOOP_ALT, CS_LOOP_NEU), (CS_ATTR_ALT, CS_ATTR_NEU), (CS_REST_ALT, CS_REST_NEU)],
    "layout/theme.liquid": [(JS_ANKER, JS_ANKER + JS_ZEILE)],
    "templates/cart.lux-chlager.liquid": [(CH_ALT, CH_NEU)],
    "snippets/lx-warenkorb-ergaenzung.liquid": [(WE_INIT_ALT, WE_INIT_NEU), (WE_LOOP_ALT, WE_LOOP_NEU), (WE_REST_ALT, WE_REST_NEU)],
}


def patchen(datei, text):
    """Rein: (neu, geändert?). Jeder Anker muss genau 1× vorkommen, sonst ValueError (nie blind schreiben)."""
    if all(n in text for _, n in AENDERUNGEN[datei]):
        return text, False
    neu = text
    for a, n in AENDERUNGEN[datei]:
        if neu.count(a) != 1 or n in neu:
            raise ValueError(f"{datei}: Anker {neu.count(a)}× (erwartet 1) — «{a[:70]}…»")
        neu = neu.replace(a, n, 1)
    if datei.endswith(".json"):
        json.loads(neu[neu.index("*/") + 2:] if neu.lstrip().startswith("/*") else neu)
    return neu, True


def ohne_wickel(datei, text):
    """Rein: die Live-Datei ohne die Wickel-Kombi-Stücke — für die Soll-Vergleiche von warenkorb_einig / warenkorb_gratisversand / warenkorb_ergaenzung_1612
    (die vergleichen Zeile für Zeile; vor und nach dem Einbau gilt dasselbe Soll, jede ANDERE Abweichung bleibt sichtbar)."""
    for a, n in reversed(AENDERUNGEN[datei]):
        text = text.replace(n, a)
    return text


def noch_wickel(orig, tot):
    """Rappen, die an Ware noch fehlen, wenn ein Wickel im Korb liegt (0 = gratis) — derselbe Rechenweg wie Liquid und JS. orig = Warenwert VOR Rabatt."""
    return 0 if tot >= 5000 else max(5883 - orig, ((5000 - tot) * 20 + 16) // 17)


# ── Ratgeber ──────────────────────────────────────────────────────────────────────────────────────────────────────
TEXTE = {
    "de": [("</a>. Ab 2 Stück 5\xa0% Rabatt, ab 3 Stück 10\xa0% (auch gemischt, im Warenkorb abgezogen).</p>", "</a>.</p>"),
           ("Das Öl ist nicht im Lieferumfang. Lieferung in die Schweiz und nach Liechtenstein.</span><br>",
            "Das Öl ist nicht im Lieferumfang. Lieferung in die Schweiz und nach Liechtenstein.</span><br><span style=\"font-size:14px\"><strong>Wickel-Kombi:</strong> "
            "2 Stück nach Wahl −10\xa0%, ab 3 Stück −15\xa0%, frei mischbar, im Warenkorb automatisch abgezogen.</span><br>")],
    "fr": [("</a>. 5 % de rabais dès 2 pièces, 10 % dès 3 (même panachées, déduit dans le panier).</p>", "</a>.</p>"),
           ("L'huile n'est pas comprise dans la livraison. Livraison en Suisse et au Liechtenstein.</span><br>",
            "L'huile n'est pas comprise dans la livraison. Livraison en Suisse et au Liechtenstein.</span><br><span style=\"font-size:14px\"><strong>Combinaison au choix :</strong> "
            "2 pièces −10\xa0%, dès 3 pièces −15\xa0%, à mélanger librement, déduit automatiquement dans le panier.</span><br>")],
}


def text_tausch(html, sprache, zurueck=False):
    """Rein: (neu, geändert?). ValueError, wenn ein Anker nicht genau 1× da ist."""
    paare = [(n, a) if zurueck else (a, n) for a, n in TEXTE[sprache]]
    lang = paare[1]
    if zurueck:   # «</a>.</p>» ist als Suchtext zu kurz → an der Bestseller-Marke festmachen
        if TEXTE[sprache][0][0] in html and lang[0] not in html:
            return html, False
        i = html.index("<!--lx-bestseller-rizinus-->")
        k = html.index("</a>.</p>", i)
        html2 = html[:k] + TEXTE[sprache][0][0] + html[k + len("</a>.</p>"):]
    else:
        if TEXTE[sprache][1][1] in html and TEXTE[sprache][0][0] not in html:
            return html, False
        if html.count(paare[0][0]) != 1:
            raise ValueError(f"Ratgeber {sprache}: Rabattsatz {html.count(paare[0][0])}×")
        html2 = html.replace(*paare[0], 1)
    if html2.count(lang[0]) != 1:
        raise ValueError(f"Ratgeber {sprache}: Karten-Anker {html2.count(lang[0])}×")
    return html2.replace(*lang, 1), True


# ── Netz ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def _gql(*a, **k):
    from seo_autopilot import gql
    return gql(*a, **k)


def theme_lesen(theme, dateien):
    r = _gql("query($i:ID!,$n:[String!]!){theme(id:$i){role files(filenames:$n,first:20){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}}}}",
             {"i": theme, "n": list(dateien)})["theme"]
    if r["role"] != "MAIN":
        raise RuntimeError(f"Theme nicht MAIN ({r['role']})")
    return {n["filename"]: n["body"]["content"] for n in r["files"]["nodes"]}


def _fehler(r):
    if r["userErrors"]:
        raise RuntimeError(json.dumps(r["userErrors"], ensure_ascii=False))
    return r


def theme_lauf(scharf):
    from main_theme import gid
    th = gid(frisch=True)
    alt = theme_lesen(th, AENDERUNGEN)
    plan = {}
    for d in AENDERUNGEN:
        neu, ge = patchen(d, alt[d])
        print(f"  {d}: {'%d → %d Zeichen' % (len(alt[d]), len(neu)) if ge else 'schon drin'}")
        if ge:
            plan[d] = neu
    if not plan:
        return 0
    if not scharf:
        print("TROCKEN — SCHARF=1 … --theme schreibt")
        return 0
    for d in plan:
        p = os.path.join(REPO, "theme_backup", d.replace("/", "__") + ".vor-wickelkombi-2212")
        if not os.path.exists(p):
            open(p, "w", encoding="utf-8", newline="").write(alt[d])
    _fehler(_gql("mutation($id:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$f){upsertedThemeFiles{filename} userErrors{field message}}}",
                 {"id": th, "f": [{"filename": d, "body": {"type": "TEXT", "value": v}} for d, v in plan.items()]})["themeFilesUpsert"])
    ist = {}
    for _ in range(8):
        time.sleep(4)
        ist = theme_lesen(th, plan)
        if all(all(n in ist[d] for _, n in AENDERUNGEN[d]) for d in plan):
            gleich = [d for d in plan if ist[d] == plan[d]]
            print(f"GESCHRIEBEN + ZURÜCKGELESEN: {len(plan)} Dateien, davon {len(gleich)} zeichengleich mit dem Plan")
            return 0
    print("RÜCKLESEN FEHLT")
    return 1


def artikel_lesen():
    a = _gql('query($i:ID!){article(id:$i){body translations(locale:"fr"){key value outdated} } translatableResource(resourceId:$i){translatableContent{key digest}}}', {"i": ARTIKEL})
    fr = next((t for t in a["article"]["translations"] if t["key"] == "body_html"), None)
    return a["article"]["body"], fr, a


def texte_lauf(scharf, zurueck=False):
    de, fr, roh = artikel_lesen()
    de2, g1 = text_tausch(de, "de", zurueck)
    fr2, g2 = text_tausch(fr["value"], "fr", zurueck)
    print(f"  Ratgeber DE: {'ändern' if g1 else 'schon so'} · FR: {'ändern' if g2 else 'schon so'}")
    if not (g1 or g2) or not scharf:
        return 0
    os.makedirs(ORDNER, exist_ok=True)
    if not os.path.exists(ART_SICH):
        json.dump({"id": ARTIKEL, "de": de, "fr": fr["value"]}, open(ART_SICH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if g1:
        _fehler(_gql("mutation($i:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$i,article:$a){article{id} userErrors{field message}}}", {"i": ARTIKEL, "a": {"body": de2}})["articleUpdate"])
    # FR immer neu registrieren: die DE-Änderung macht die Übersetzung sonst «veraltet»
    dig = {t["key"]: t["digest"] for t in artikel_lesen()[2]["translatableResource"]["translatableContent"]}
    _fehler(_gql("mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}",
                 {"i": ARTIKEL, "t": [{"key": "body_html", "locale": "fr", "value": fr2, "translatableContentDigest": dig["body_html"]}]})["translationsRegister"])
    d3, f3, _ = artikel_lesen()
    ok = text_tausch(d3, "de", zurueck)[1] is False and text_tausch(f3["value"], "fr", zurueck)[1] is False and not f3["outdated"]
    print("  Ratgeber zurückgelesen: " + ("ok, DE + FR aktuell" if ok else "ABWEICHUNG"))
    return 0 if ok else 1


def schalten(an, scharf):
    print("  Rabatte " + ("EIN" if an else "AUS") + ", Tag «" + TAG + "» " + ("setzen" if an else "entfernen"))
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0

    def tag():
        m = "tagsAdd" if an else "tagsRemove"
        _fehler(_gql("mutation($i:ID!,$t:[String!]!){%s(id:$i,tags:$t){userErrors{field message}}}" % m, {"i": PID, "t": [TAG]})[m])

    def rabatte():
        m = "discountAutomaticActivate" if an else "discountAutomaticDeactivate"
        for g in RABATTE:
            _fehler(_gql("mutation($i:ID!){%s(id:$i){userErrors{field message}}}" % m, {"i": g})[m])
    # nie eine Anzeige ohne Rabatt: einschalten = zuerst Rabatt, ausschalten = zuerst Anzeige
    for schritt in ((rabatte, tag) if an else (tag, rabatte)):
        schritt()
    r = _gql("{product(id:\"%s\"){tags} %s}" % (PID, " ".join('r%d:automaticDiscountNode(id:"%s"){automaticDiscount{... on DiscountAutomaticBasic{title status}}}' % (i, g) for i, g in enumerate(RABATTE))))
    print("  zurückgelesen: Tag", TAG in r["product"]["tags"], "·", [r["r%d" % i]["automaticDiscount"] for i in range(len(RABATTE))])
    return 0


def selbsttest():
    f, n = [], [0]

    def p(name, ok):
        n[0] += 1
        if not ok:
            f.append(name)
    for d in AENDERUNGEN:   # Sicherung (= Stand vorher) → patchen → idempotent; doppelter Anker = Abbruch
        pf = os.path.join(REPO, "theme_backup", d.replace("/", "__") + ".vor-wickelkombi-2212")
        if not os.path.exists(pf):
            continue
        alt = open(pf, encoding="utf-8", newline="").read()
        neu, g = patchen(d, alt)
        p(f"{d} ändert", g and neu != alt)
        p(f"{d} idempotent", patchen(d, neu) == (neu, False))
        zur = neu
        for a, b in reversed(AENDERUNGEN[d]):
            zur = zur.replace(b, a, 1)
        p(f"{d} Rückweg zeichengleich", zur == alt)
        try:
            patchen(d, alt + AENDERUNGEN[d][0][0])
            p(f"{d} doppelter Anker muss abbrechen", False)
        except ValueError:
            p("", True)
    p("5883 = ⌈5000/0,85⌉", VERSPRECHEN_15 == -(-5000 * 100 // (100 - MAX_ANTEIL)))
    for sub in range(1690, 5883, 7):   # Zusage: wer «noch X» als Wickel dazulegt und 15 % bekommt, hat CHF 50 nach Rabatt
        for tot in (sub, sub - sub // 10, sub - sub * 15 // 100):
            x = noch_wickel(sub, tot)
            if x and ((sub + x) * 85 < 500000 - 85 or tot + x * 0.85 < 4999.9):
                p(f"noch {sub}/{tot}", False)
    p("gemessene Körbe 22.12. (original, total)", [noch_wickel(*k) for k in ((1690, 1690), (3380, 3042), (5770, 4906), (7360, 6258))] == [4193, 2503, 113, 0])
    p("nie mit dem schon rabattierten items_subtotal_price", "items_subtotal_price" not in _REST15 and "original_total_price" in JS_ZEILE and "original_total_price" in CH_NEU)
    p("Gegenprobe: alte 55.56 reichte mit 15 % nicht", 5556 * 0.85 < 5000)
    if os.path.exists(ART_SICH):
        s = json.load(open(ART_SICH, encoding="utf-8"))
        for l in ("de", "fr"):
            neu, g = text_tausch(s[l], l)
            p(f"Text {l}", g and "−15\xa0%" in neu and "10 % dès 3" not in neu and "ab 3 Stück 10\xa0%" not in neu)
            p(f"Text {l} idempotent", text_tausch(neu, l) == (neu, False))
            p(f"Text {l} Rückweg", text_tausch(neu, l, True)[0] == s[l])
    print(f"SELBSTTEST wickel_kombi_2212: {'OK' if not f else 'FEHLER ' + ' | '.join(f[:6])} ({n[0]} Prüfungen)")
    return 1 if f else 0


def main(a):
    scharf = os.environ.get("SCHARF") == "1"
    if "--selbsttest" in a:
        return selbsttest()
    if "--texte" in a:
        return texte_lauf(scharf)
    if "--an" in a:
        return schalten(True, scharf)
    if "--zurueck" in a:
        rc = schalten(False, scharf)
        return texte_lauf(scharf, True) or rc
    return theme_lauf(scharf and "--theme" in a)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
