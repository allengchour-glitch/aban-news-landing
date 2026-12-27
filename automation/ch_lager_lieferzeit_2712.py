#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ch_lager_lieferzeit_2712.py — Lieferzusage «ab Schweizer Lager» auf das setzen, was gemessen ist (27.12.2026).

ANLASS: Seiten, Kasse, Google und eine Klaviyo-Mail sagen «ab Schweizer Lager meist 2–3 Werktage». GEMESSEN (Admin-API, alle Bestellungen):
drei Bestellungen mit Fortura-Ware — #1027 storniert (nicht lagernd), #1031 5 Werktage bis zur Übergabe (Zustellung laut Journal 6),
#1059 am 27.12. nach 12 Werktagen noch offen. Keine einzige in 2–3 Werktagen.

VARIANTE A (Standard): 5–20 Werktage. 5 = der einzige belegte Fall, 20 = dieselbe Obergrenze wie beim übrigen Sortiment.
VARIANTE B («meist 2–3 Werktage» zurück): erst mit schriftlicher Bestätigung von Fortura UND einer belegten Zustellung in 2–3 Werktagen;
Weg = `--zurueck` (stellt jeden Text aus der Sicherung wieder her) + Patch rückwärts + versand_transit_wache.py --scharf.

REIHENFOLGE (sonst schreiben die Wächter die alte Zusage zurück): 1) dropship/ch-lager-lieferzeit-2712.patch anwenden,
2) versand_transit_wache.py --scharf (Kasse + Google), 3) dieses Skript. SCHARF verweigert, solange 1) fehlt.

  python3 automation/ch_lager_lieferzeit_2712.py                    # Probelauf: alle Fundstellen live lesen, nichts schreiben
  NUR=theme,richtlinie python3 automation/ch_lager_lieferzeit_2712.py  # Teile: theme richtlinie seite artikel kollektion produkt
  SCHARF=1 python3 automation/ch_lager_lieferzeit_2712.py           # schreiben (Sicherung → schreiben → zurücklesen)
  SCHARF=1 python3 automation/ch_lager_lieferzeit_2712.py --zurueck # Rückweg: nur Felder, die noch genau unseren Text tragen
  python3 automation/ch_lager_lieferzeit_2712.py --selbsttest       # offline
Weitere Schalter: MIT_ENTWURF=1 (auch Entwurf-Produkte), CAP=n (höchstens n Objekte), ZEIGE=n (Beispiele je Teil).
Nicht hier: Kassen-Transit (versand_transit_wache.py), KB-Fakt (knowledge_base_fakten.py), Klaviyo-Vorlage RfQt4V (Klaviyo-Werkzeug).
"""
import collections
import fcntl
import hashlib
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
SCHARF = os.environ.get("SCHARF") == "1"
ZURUECK = "--zurueck" in sys.argv
VON, BIS = (int(x) for x in os.environ.get("SPANNE", "5-20").split("-"))
BEARB = 1                                   # deliveryPromiseSettings.processingTime = P1D
TEILE = [t for t in os.environ.get("NUR", "theme,richtlinie,seite,artikel,kollektion,produkt").split(",") if t]
CAP = int(os.environ.get("CAP", "0"))
ZEIGE = int(os.environ.get("ZEIGE", "3"))
SICH = os.path.join(REPO, "dropship", "_ch_lager_lieferzeit_2712_vorher.jsonl")      # eine Zeile je Feld: alt + Prüfsumme neu
REGEL = os.path.join(HIER, "data", "versand_transit_regel.json")
TEXT_SCHLOSS = "/tmp/lock_produkttext.lock"                                            # gemeinsames Schloss aller Produkttext-Schreiber
SPANNE = f"{VON}–{BIS}"

# ------------------------------------------------------------------ Textregel (rein, ohne Netz)
_L = r"(?:\s|&nbsp;)*"
_T = r"(?:</?(?:strong|b|em)>)?"
_STRICH = r"(–|-|‑|—|&ndash;|&#8211;|\bbis\b|\bà\b)"
_EINHEIT = (r"(?:Werktag|Arbeitstag|Wärchtäg|business\s+day|jours?\b|giorni|bis\s*10\s*(?:–|-|&ndash;)\s*20|à\s*10\s*(?:–|-|&ndash;)\s*20|bis\s*20\b|"
            r",\s*sonst\s*10|from\s+(?:our\s+)?Swiss)")
_QUAL = r"(?:meist|in der Regel|üblicherweise|généralement|en règle générale|en général|le plus souvent|usually|di solito)"
ZAHL = re.compile(r"(?P<q>\b" + _QUAL + r"\b(?P<qr>\s*:?" + _L + r"))?(?P<mitte>(?:(?:in|nach|en|chez toi en|chez vous en|livrés? en)" + _L + r")?" + _T + r")"
                  r"(?<![\d.,–-])2(?P<l1>" + _L + r")(?P<s>" + _STRICH + r")(?P<l2>" + _L + r")3(?=" + _L + _T + _L + _EINHEIT + r")", re.I)
KONTEXT = re.compile(r"Lager|Swiss|suisse|svizzero|DPD|Artikel|article|liefer|livr", re.I)
KEIN = re.compile(r"Rücksend|Rückerstatt|Antwort|Akku|Bearbeitung|Drei-Tage|R-Wert|trimm|Druck ca\.", re.I)


def zahl_ersetzen(t, von=VON, bis=BIS, kontext=True):
    """«meist (in) 2–3 Werktage(n)» → «(in) 5–20 Werktage(n)» (DE/FR/EN/IT); das «meist» fällt weg, weil keine Mehrheit belegt ist.
    «2–3 bis 10–20 Werktage» (ganzer Shop) → «5–20 Werktage». Schreibweise des Strichs bleibt («&ndash;», «bis», «à»)."""
    def neu(m):
        if kontext:
            spanne = re.match(r"\s*(?:bis|à)\s*\d", t[m.end():])        # «2–3 bis 20 Werktage» = ganzer Shop, braucht kein Lager-Wort
            if not (spanne or KONTEXT.search(t[max(0, m.start() - 160):m.end() + 110])) or KEIN.search(t[max(0, m.start() - 40):m.start()]):
                return m.group(0)
        strich = "–" if m.group("s") == "-" else m.group("s")
        mitte = m.group("mitte")
        kopf = mitte[:1].upper() + mitte[1:] if (m.group("q") and m.group("q")[0].isupper() and mitte) else mitte
        return f"{kopf}{von}{m.group('l1')}{strich}{m.group('l2')}{bis}"
    t = ZAHL.sub(neu, t or "")
    return re.sub(rf"\b{von}(\s*(?:–|&ndash;)\s*){bis}\s*(?:bis|à)\s*(?:10\s*(?:–|-|&ndash;)\s*)?20\b", rf"{von}\g<1>{bis}", t)


# Wörtliche Sätze, die das Tempo ohne Zahl behaupten oder den internen Rechenweg zeigen (alt → neu). Gilt für alle Teile.
SAETZE = [
    ("Die Kasse rechnet 1 Werktag Bearbeitung und 1–2 Werktage Versand innerhalb der Schweiz und zeigt dir das Lieferdatum, bevor du bezahlst.",
     f"Rechne mit {SPANNE} Werktagen; das voraussichtliche Lieferdatum zeigt dir die Kasse, bevor du bezahlst."),
    ("Plüschtiere, die schon in der Schweiz liegen und meist in wenigen Tagen da sind.",
     f"Plüschtiere, die schon in der Schweiz liegen. Rechne mit {SPANNE} Werktagen bis zur Lieferung."),
    ("von 13 bis 80 cm. Meist in wenigen Tagen da.", f"von 13 bis 80 cm. Lieferung in {SPANNE} Werktagen."),
    ("Artikel ab Schweizer Lager sind meist nach wenigen Tagen da, das Datum steht beim Artikel. Bestelle trotzdem zwei Wochen vorher, dann bleibt Zeit",
     f"Rechne für Artikel ab Schweizer Lager mit {SPANNE} Werktagen; das Datum steht beim Artikel. Bestelle rund sechs Wochen vorher, dann bleibt Zeit"),
    ("<strong>Schnell da:</strong> Kein Weg über den Zoll und kein Paket aus Übersee.", "<strong>Ohne Zoll:</strong> kein Weg über die Grenze und kein Paket aus Übersee."),
    ("<h3>Was ist schnell da?</h3>", "<h3>Was liegt schon in der Schweiz?</h3>"),
    ("Kostüme ab Schweizer Lager: schnell geliefert | LuxeStyle", "Kostüme ab Schweizer Lager | LuxeStyle"),
    ("Spielzeug ab Schweizer Lager – schnell geliefert | LuxeStyle", "Spielsachen ab Schweizer Lager | LuxeStyle"),
    ("Geschenke ab Schweizer Lager – schnell geliefert | LuxeStyle", "Geschenke ab Schweizer Lager | LuxeStyle"),
    ("Schnell geliefert: Spielzeug ab Schweizer Lager 🇨🇭", "Spielsachen ab Schweizer Lager 🇨🇭"),
    ("🎄 Schnell da: Geschenke ab Schweizer Lager 🇨🇭", "Geschenke ab Schweizer Lager 🇨🇭"),
    ("Schnell da: Geschenke ab Schweizer Lager 🇨🇭", "Geschenke ab Schweizer Lager 🇨🇭"),
    ("Vous souhaitez recevoir votre commande rapidement ? Choisissez les articles en stock en Suisse.", "Ces articles sont en stock en Suisse et ne passent pas la douane."),
    ("Ware ab Schweizer Lager geht am nächsten Werktag raus. Direktversand", "Ware ab Schweizer Lager verschickt das Lager direkt an dich, sobald deine Bestellung dort bearbeitet ist. Direktversand"),
    ("Les articles du stock suisse partent le jour ouvrable suivant.", "Les articles du stock suisse partent directement de l'entrepôt dès que votre commande y est traitée."),
    ("Das Lieferdatum steht beim Artikel und in der Kasse – unter den Paketartikeln die schnellste Möglichkeit, aber nicht für jeden Artikel und ohne festes Datum.",
     "Das voraussichtliche Lieferdatum steht beim Artikel und in der Kasse; ein festes Datum versprechen wir nicht."),
    ("Artikel aus dem Schweizer Lager sind am schnellsten da. Reicht es nicht,", "Reicht es nicht,"),
    ("Entdecke die aktuelle Auswahl mit Blitzversand in unserer Kollektion", "Entdecke die aktuelle Auswahl in unserer Kollektion"),
    ("mit Kauf-Tipps und Blitzversand aus der Schweiz.", "mit Kauf-Tipps."),
    ("Alle Modelle mit Blitzversand aus dem Schweizer Lager findest du", "Alle Modelle findest du"),
    ("«Blitzversand aus dem Schweizer Lager»", "«Ab Schweizer Lager»"),
    ("Blitzversand-Artikel kommen ab Schweizer Lager ", "Artikel ab Schweizer Lager kommen "),
    ("Blitzversand-Artikel ab CH-Lager:", "Artikel ab Schweizer Lager:"),
    ("Ab Schweizer Lager (Blitzversand):", "Ab Schweizer Lager:"),
    ("« Expédition éclair depuis l'entrepôt suisse »", "« Depuis l’entrepôt suisse »"),
    ("les articles en expédition éclair arrivent depuis l'entrepôt suisse", "les articles de l'entrepôt suisse arrivent"),
    ("Articles en expédition éclair depuis le stock suisse :", "Articles du stock suisse :"),
    ("Depuis l'entrepôt suisse (envoi express) :", "Depuis l'entrepôt suisse :"),
    ("ab Schweizer Lager meist 2–3, sonst 10–20 Werktage", f"ab Schweizer Lager {SPANNE}, sonst 10–20 Werktage"),
    ("aus dem Lager in der Schweiz, in 2–3 Werktagen bei dir.", "aus dem Lager in der Schweiz. Das voraussichtliche Lieferdatum steht beim Artikel."),
    ("expédiés depuis notre entrepôt en Suisse, chez vous en 2–3 jours ouvrables.", "expédiés depuis notre entrepôt en Suisse. La date de livraison estimée figure sur l’article."),
    # Nachtrag Prüfer 27.12.: Sätze ohne Zahl oder mit unlogischem Rest nach der Zahl-Ersetzung («5–20 bis 10–20»)
    ("Je nach Artikel 2–3 Werktage (ab Schweizer Lager) bis 10–20 Werktage", f"Ab Schweizer Lager {SPANNE} Werktage, im Direktversand 10–20 Werktage"),
    ("🚚 Express-Geschenk-Tipp", "🚚 Tipp zur Lieferzeit"),
    ("mit fairen Preisen und schneller Lieferung.", "mit fairen Preisen."),
    ("Alle Beauty-Essentials mit Blitzversand findest du", "Alle Beauty-Essentials findest du"),
    ("Artikel ab Schweizer Lager haben den kürzesten Weg, das Datum steht beim Artikel.", f"Artikel ab Schweizer Lager brauchen {SPANNE} Werktage, das Datum steht beim Artikel."),
    ("En stock en Suisse, livraison rapide.", "En stock en Suisse, livré en 5 à 20 jours ouvrables."),
    ("Ein Teil der Artikel liegt in der Schweiz und ist schnell da, die übrigen", "Ein Teil der Artikel liegt in der Schweiz, die übrigen"),
    ("{% else %}Am schnellsten: {% endif %}", "{% else %}Alternative: {% endif %}"),
    ('replace: \\"Am schnellsten: \\", \\"Le plus rapide : \\"', 'replace: \\"Alternative: \\", \\"Alternative : \\"'),
]
# Rechenwerk der Theme-Vorlagen: (alt, neu, erwartete Anzahl je Datei). Fehlt etwas, wird die Datei NICHT geschrieben.
_TRANSIT_ALT = "{%- if lx_stufe >= 1 -%}{%- assign lx_tmin = 1 -%}{%- assign lx_tmax = 2 -%}"
_TRANSIT_NEU = "{%- if lx_stufe >= 1 -%}{%- assign lx_tmin = " + str(VON - BEARB) + " -%}{%- assign lx_tmax = " + str(BIS - BEARB) + " -%}"
_SEITE = [(_TRANSIT_ALT, _TRANSIT_NEU),
          ("{%- assign lager = '🇨🇭 Blitzversand aus dem Schweizer Lager' -%}", "{%- assign lager = '🇨🇭 Ab Schweizer Lager' -%}"),
          ("{%- assign lx_ch_bis = 3 -%}", "{%- assign lx_ch_bis = " + str(BIS) + " -%}"),
          ("{%- assign lx_ch_bis = 4 -%}", "{%- assign lx_ch_bis = " + str(BIS + 1) + " -%}"),
          ("{%- for lx_ch_i in (1..14) -%}", "{%- for lx_ch_i in (1..45) -%}"),
          ("Transit 1–2 Werktage", f"Transit {VON - BEARB}–{BIS - BEARB} Werktage")]
CODE = {"templates/product.json": _SEITE, "templates/product.lxszene.json": _SEITE, "templates/product.viele-varianten.json": _SEITE,
        "templates/cart.json": [(_TRANSIT_ALT, _TRANSIT_NEU)]}
THEME_DATEIEN = list(CODE) + ["locales/de.json", "locales/fr.json", "sections/footer-group.json", "sections/lux-assistent.liquid",
                              "snippets/meta-tags.liquid", "templates/collection.lxbewegt.json", "templates/collection.lxkopf.json", "templates/index.luxe-legacy.json"]


def text_neu(t):
    """Rein: ganzer Text → neuer Text. Zweimal angewendet ergibt dasselbe (idempotent, siehe Selbsttest)."""
    if not t:
        return t
    for a, b in SAETZE:
        t = t.replace(a, b)
    return zahl_ersetzen(t)


def ohne_liquid_kommentar(t):
    return re.sub(r"\{%-?\s*comment\s*-?%\}.*?\{%-?\s*endcomment\s*-?%\}", " ", t or "", flags=re.S)


def reste(t):
    """Was nach dem Lauf NICHT mehr dastehen darf (Gegenprobe mit gröberem Muster als die Ersetzung)."""
    t = ohne_liquid_kommentar(t)
    aus = []
    for m in re.finditer(r"(?<![\d.,–-])(?:[12])\s*(?:–|-|&ndash;|bis|à)\s*[23](?:\s|&nbsp;|</?\w+>)*(?:Werktag\w*|jours?\s+ouvr\w+|business days|giorni lav\w+)|"
                         r"(?-i:Blitzversand)(?![^<{]{0,40}'\s*,\s*'🇨🇭 Exp)[^\s<]*|exp[ée]dition éclair|Schnell (?:da|geliefert):|schnell geliefert \||(?:nach|in) wenigen Tagen da|am schnellsten(?: da|: )|livraison rapide|schneller Lieferung|ist schnell da", t, re.I):
        vor = t[max(0, m.start() - 130):m.end() + 90]
        if re.search(r"Rücksend|Antwort|Bearbeitungszeit|Feiertag", vor) or not re.search(r"Lager|suisse|Swiss|svizz|Schweiz|DPD", vor, re.I):
            continue
        aus.append(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t[max(0, m.start() - 50):m.end() + 40])))
    return aus


# ------------------------------------------------------------------ Shop
def gql(q, v=None):
    from kaufwille_zeile import gql as g
    for i in range(6):
        try:
            return g(q, v)
        except Exception as e:  # noqa: BLE001
            if i == 5 or not re.search(r"THROTTL|timed? ?out|50[0-9]|reset|Drossel", str(e), re.I):
                raise
            time.sleep(5 * (i + 1))


def md5(t):
    return hashlib.md5((t or "").encode()).hexdigest()


def blaettern(key, felder, q=None, n=50):
    nach = None
    while True:
        d = gql(f'query($a:String,$q:String){{{key}(first:{n},after:$a' + (",query:$q" if q else "") + '){pageInfo{hasNextPage endCursor} nodes{' + felder + '}}}'
                if q else f'query($a:String){{{key}(first:{n},after:$a){{pageInfo{{hasNextPage endCursor}} nodes{{{felder}}}}}}}',
                {"a": nach, **({"q": q} if q else {})})[key]
        yield from d["nodes"]
        if not d["pageInfo"]["hasNextPage"]:
            return
        nach = d["pageInfo"]["endCursor"]


_FR = 'tr:translations(locale:"fr"){key value}'
_MF = 'mt:metafield(namespace:"global",key:"title_tag"){value} md:metafield(namespace:"global",key:"description_tag"){value}'


def objekte(teil):
    """→ {teil, id, name, de:{feld: text}, fr:{key: text}} — live gelesen."""
    if teil == "produkt":
        q = "tag:profil-ch-lager" + ("" if os.environ.get("MIT_ENTWURF") == "1" else " AND status:active")
        for n in blaettern("products", "id handle descriptionHtml seo{title description} " + _FR, q):
            yield {"id": n["id"], "name": n["handle"], "de": {"descriptionHtml": n["descriptionHtml"], "seo.description": n["seo"]["description"],
                   "seo.title": n["seo"]["title"]}, "fr": {t["key"]: t["value"] for t in n["tr"]}}
    elif teil == "kollektion":
        for n in blaettern("collections", "id handle title descriptionHtml seo{title description} " + _FR):
            yield {"id": n["id"], "name": n["handle"], "de": {"title": n["title"], "descriptionHtml": n["descriptionHtml"], "seo.title": n["seo"]["title"],
                   "seo.description": n["seo"]["description"]}, "fr": {t["key"]: t["value"] for t in n["tr"]}}
    elif teil in ("seite", "artikel"):
        key = "pages" if teil == "seite" else "articles"
        for n in blaettern(key, "id handle title isPublished body " + ("summary " if teil == "artikel" else "") + _MF + " " + _FR):
            de = {"title": n["title"], "body": n["body"], "mf.title_tag": (n["mt"] or {}).get("value"), "mf.description_tag": (n["md"] or {}).get("value")}
            if teil == "artikel":
                de["summary"] = n["summary"]
            yield {"id": n["id"], "name": n["handle"] + ("" if n["isPublished"] else " (unveröffentlicht)"), "de": de, "fr": {t["key"]: t["value"] for t in n["tr"]}}
    elif teil == "richtlinie":
        for p in gql('{shop{shopPolicies{id type body translations(locale:"fr"){key value}}}}')["shop"]["shopPolicies"]:
            yield {"id": p["id"], "name": p["type"], "de": {"policy": p["body"]}, "fr": {t["key"]: t["value"] for t in p["translations"]}}


def schreib_de(teil, oid, name, felder):
    """felder = {feld: neuer Text}. Wirft bei userErrors."""
    seo = {k.split(".")[1]: v for k, v in felder.items() if k.startswith("seo.")}
    einf = {k: v for k, v in felder.items() if "." not in k and k != "policy"}
    if teil == "richtlinie":
        r = gql("mutation($p:ShopPolicyInput!){shopPolicyUpdate(shopPolicy:$p){userErrors{field message}}}", {"p": {"type": name, "body": felder["policy"]}})["shopPolicyUpdate"]
    elif teil in ("produkt", "kollektion"):
        typ, m, i = ("ProductUpdateInput", "productUpdate", "product") if teil == "produkt" else ("CollectionInput", "collectionUpdate", "input")
        r = gql(f"mutation($p:{typ}!){{{m}({i}:$p){{userErrors{{field message}}}}}}", {"p": {"id": oid, **einf, **({"seo": seo} if seo else {})}})[m]
    else:
        m = "pageUpdate" if teil == "seite" else "articleUpdate"
        typ, i = ("PageUpdateInput", "page") if teil == "seite" else ("ArticleUpdateInput", "article")
        mf = [{"namespace": "global", "key": k[3:], "value": v} for k, v in felder.items() if k.startswith("mf.")]
        r = gql(f"mutation($id:ID!,$p:{typ}!){{{m}(id:$id,{i}:$p){{userErrors{{field message}}}}}}", {"id": oid, "p": {**einf, **({"metafields": mf} if mf else {})}})[m]
    if r["userErrors"]:
        raise RuntimeError(f"{name}: {r['userErrors']}")


def schreib_fr(rid, felder):
    """translationsRegister mit dem FRISCHEN Digest (nach dem deutschen Schreiben lesen, sonst gilt die Übersetzung als veraltet)."""
    tc = gql("query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest}}}", {"i": rid})["translatableResource"]["translatableContent"]
    dg = {t["key"]: t["digest"] for t in tc}
    fehlt = [k for k in felder if k not in dg]
    if fehlt:
        raise RuntimeError(f"{rid}: kein Digest für {fehlt}")
    r = gql("mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}",
            {"i": rid, "t": [{"key": k, "locale": "fr", "value": v, "translatableContentDigest": dg[k]} for k, v in felder.items()]})["translationsRegister"]
    if r["userErrors"]:
        raise RuntimeError(f"{rid} fr: {r['userErrors']}")


def sichern(zeile):
    with open(SICH, "a", encoding="utf-8") as f:
        f.write(json.dumps({"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **zeile}, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def lese_eins(teil, oid):
    if teil == "richtlinie":
        return next(o for o in objekte("richtlinie") if o["id"] == oid)
    typ, extra = {"produkt": ("Product", "descriptionHtml seo{title description}"), "kollektion": ("Collection", "title descriptionHtml seo{title description}"),
                  "seite": ("Page", "title body " + _MF), "artikel": ("Article", "title body summary " + _MF)}[teil]
    n = gql(f"query($i:ID!){{node(id:$i){{... on {typ}{{id {extra} {_FR}}}}}}}", {"i": oid})["node"]
    de = {k: n[k] for k in ("title", "body", "summary", "descriptionHtml") if k in n}
    if "seo" in n:
        de.update({"seo.title": n["seo"]["title"], "seo.description": n["seo"]["description"]})
    if "mt" in n:
        de.update({"mf.title_tag": (n["mt"] or {}).get("value"), "mf.description_tag": (n["md"] or {}).get("value")})
    return {"id": oid, "de": de, "fr": {t["key"]: t["value"] for t in n["tr"]}}


# ------------------------------------------------------------------ Theme
def theme_id():
    return gql("{themes(roles:[MAIN],first:1){nodes{id name}}}")["themes"]["nodes"][0]


def theme_lesen(tid, namen):
    d = gql("query($i:ID!,$f:[String!]!){theme(id:$i){files(filenames:$f,first:20){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}}}}",
            {"i": tid, "f": namen})["theme"]["files"]["nodes"]
    return {n["filename"]: n["body"].get("content") for n in d}


def theme_neu(name, alt):
    """→ (neu, Probleme). Rechenwerk nur mit exakt einem Treffer je Zeile; ist das Neue schon da, gilt die Zeile als erledigt."""
    neu, prob = alt, []
    for a, b in CODE.get(name, []):
        n = neu.count(a)
        if n == 1:
            neu = neu.replace(a, b)
        elif n == 0 and b in neu:
            continue
        else:
            prob.append(f"{n}× «{a[:60]}»")
    neu = text_neu(neu)
    if name.endswith(".json"):
        k = neu.find("{", neu.find("*/") + 2 if neu.lstrip().startswith("/*") else 0)
        try:
            json.loads(neu[k:])
        except Exception as e:  # noqa: BLE001
            prob.append(f"JSON unlesbar: {e}")
    return neu, prob


def theme_schreiben(tid, name, inhalt):
    r = gql("mutation($t:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$t,files:$f){upsertedThemeFiles{filename} userErrors{field message}}}",
            {"t": tid, "f": [{"filename": name, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise RuntimeError(f"{name}: {r['userErrors']}")


def theme_fr():
    """Französische Übersetzungen der Theme-Vorlagen (Akkordeon-Texte): [(resourceId, key, alt)]."""
    aus = []
    for typ in ("ONLINE_STORE_THEME_JSON_TEMPLATE", "ONLINE_STORE_THEME_SECTION_GROUP"):
        nach = None
        while True:
            d = gql('query($t:TranslatableResourceType!,$a:String){translatableResources(resourceType:$t,first:25,after:$a){pageInfo{hasNextPage endCursor} '
                    'nodes{resourceId translatableContent{key} translations(locale:"fr"){key value}}}}', {"t": typ, "a": nach})["translatableResources"]
            for n in d["nodes"]:
                eigene = {c["key"] for c in n["translatableContent"]}   # 27.12.: «product» zeigt auch die Übersetzungen von product.lxszene, schreiben geht nur dort
                aus += [(n["resourceId"], t["key"], t["value"]) for t in n["translations"] if t["key"] in eigene]
            if not d["pageInfo"]["hasNextPage"]:
                break
            nach = d["pageInfo"]["endCursor"]
    gesehen, eins = set(), []
    for r, k, v in aus:                          # derselbe Schlüssel erscheint je Vorlage mehrfach — einmal schreiben genügt
        if k not in gesehen:
            gesehen.add(k)
            eins.append((r, k, v))
    return eins


# ------------------------------------------------------------------ Lauf
def patch_da():
    """SCHARF nur, wenn die Regel schon die neue Spanne trägt — sonst setzt die tägliche --scharf-Wache Kasse und Google auf 2–3 zurück."""
    ch = json.load(open(REGEL, encoding="utf-8"))["profile_zonen"]["CH-Lager"]["CH"]
    return (ch["min_tage"], ch["max_tage"]) == (VON, BIS)


def zaehle(t):
    return len(ZAHL.findall(t or ""))


def lauf_teil(teil, stat):
    geschrieben = 0
    beispiele = []
    for o in objekte(teil):
        de = {f: text_neu(v) for f, v in o["de"].items() if v and text_neu(v) != v}
        fr = {k: text_neu(v) for k, v in o["fr"].items() if v and text_neu(v) != v and k != "handle"}
        for f, v in {**{f"de.{k}": de.get(k, x) for k, x in o["de"].items()}, **{f"fr.{k}": fr.get(k, x) for k, x in o["fr"].items()}}.items():
            for r in reste(v):
                stat["reste"].append(f"{teil} {o['name']} {f}: {r}")
        if not de and not fr:
            continue
        stat[f"{teil}: Objekte"] += 1
        for f in de:
            stat[f"{teil}: Feld {f}"] += 1
        for f in fr:
            stat[f"{teil}: Feld fr.{f}"] += 1
        if len(beispiele) < ZEIGE:
            f = next(iter(de or fr))
            beispiele.append((o["name"], f, unterschied(o["de"].get(f) if de else o["fr"].get(f), (de or fr)[f])))
        if not SCHARF or (CAP and geschrieben >= CAP):
            continue
        frisch = lese_eins(teil, o["id"])                      # gleich vor dem Schreiben noch einmal lesen
        de = {f: text_neu(v) for f, v in frisch["de"].items() if v and text_neu(v) != v}
        fr = {k: text_neu(v) for k, v in frisch["fr"].items() if v and text_neu(v) != v and k != "handle"}
        if teil in ("produkt", "kollektion") and any(k.startswith("seo.") for k in de):   # seo-Eingabe ersetzt beide Felder
            for k in ("seo.title", "seo.description"):
                de.setdefault(k, frisch["de"].get(k))
        sichern({"teil": teil, "id": o["id"], "name": o["name"], "de_alt": {k: frisch["de"].get(k) for k in de}, "de_neu": {k: md5(v) for k, v in de.items()},
                 "fr_alt": {k: frisch["fr"][k] for k in fr}, "fr_neu": {k: md5(v) for k, v in fr.items()}})
        try:
            if de:
                schreib_de(teil, o["id"], o["name"], de)
            if fr or (de and frisch["fr"]):
                # auch unveränderte Übersetzungen eines geänderten deutschen Felds neu anmelden, sonst gelten sie als veraltet
                paar = {"descriptionHtml": "body_html", "body": "body_html", "policy": "body", "title": "title", "seo.title": "meta_title",
                        "seo.description": "meta_description", "mf.title_tag": "meta_title", "mf.description_tag": "meta_description", "summary": "summary_html"}
                mit = {paar[k]: frisch["fr"][paar[k]] for k in de if paar.get(k) in frisch["fr"]}
                schreib_fr(o["id"], {**mit, **fr})
            nach = lese_eins(teil, o["id"])
            rest = [r for v in list(nach["de"].values()) + list(nach["fr"].values()) for r in reste(v)]
            offen = [k for k, v in de.items() if (nach["de"].get(k) or "") != (v or "") and text_neu(nach["de"].get(k)) != nach["de"].get(k)]
            if offen:
                raise RuntimeError(f"zurückgelesen anders: {offen}")
            stat["zurückgelesen ok"] += 1
            stat["reste nach Schreiben"] += len(rest)
        except Exception as e:  # noqa: BLE001
            stat["FEHLER"] += 1
            print(f"  ✗ {teil} {o['name']}: {str(e)[:200]}")
        geschrieben += 1
    for n, f, u in beispiele:
        print(f"  {teil} · {n} · {f}\n     {u}")


def unterschied(a, b):
    """Erste geänderte Stelle, lesbar."""
    a, b = a or "", b or ""
    i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), 0)
    s = max(0, i - 60)
    roh = lambda t: re.sub(r"\s+", " ", re.sub(r"<[^>]*>?", " ", t[s:i + 80]))
    return f"alt: …{roh(a)}…\n     neu: …{roh(b)}…"


def lauf_theme(stat):
    th = theme_id()
    print(f"  Live-Theme: {th['name']} ({th['id'].rsplit('/', 1)[-1]})")
    live = theme_lesen(th["id"], THEME_DATEIEN)
    for name in THEME_DATEIEN:
        alt = live.get(name)
        if alt is None:
            stat["FEHLER"] += 1
            print(f"  ✗ {name}: nicht lesbar")
            continue
        neu, prob = theme_neu(name, alt)
        for r in reste(neu):
            stat["reste"].append(f"theme {name}: {r}")
        if prob:
            stat["FEHLER"] += 1
            print(f"  ✗ {name}: übersprungen — {prob}")
            continue
        if neu == alt:
            continue
        stat["theme: Dateien"] += 1
        print(f"  theme · {name} · {zaehle(alt)} Zahl-Stellen + {sum(alt.count(a) for a, _ in SAETZE + CODE.get(name, []))} wörtliche\n     {unterschied(alt, neu)}")
        if not SCHARF:
            continue
        if theme_lesen(th["id"], [name])[name] != alt:
            stat["FEHLER"] += 1
            print(f"  ✗ {name}: hat sich eben geändert — nochmals laufen lassen")
            continue
        sichern({"teil": "theme", "id": th["id"], "name": name, "de_alt": {"inhalt": alt}, "de_neu": {"inhalt": None}})
        theme_schreiben(th["id"], name, neu)
        time.sleep(1)
        zur = theme_lesen(th["id"], [name])[name]
        ok = theme_neu(name, zur) == (zur, []) and (_TRANSIT_ALT not in zur)
        sichern({"teil": "theme-neu", "id": th["id"], "name": name, "de_neu": {"inhalt": md5(zur)}})
        stat["zurückgelesen ok" if ok else "FEHLER"] += 1
        if not ok:
            print(f"  ✗ {name}: zurückgelesen anders als geschrieben")
    for rid, key, alt in theme_fr():
        neu = text_neu(alt)
        if neu == alt:
            continue
        stat["theme: FR-Übersetzungen"] += 1
        print(f"  theme-fr · {key[:80]}\n     {unterschied(alt, neu)}")
        if SCHARF:
            sichern({"teil": "theme-fr", "id": rid, "name": key, "fr_alt": {key: alt}, "fr_neu": {key: md5(neu)}})
            schreib_fr(rid, {key: neu})
            stat["zurückgelesen ok"] += 1


def zurueck():
    zeilen = [json.loads(z) for z in open(SICH, encoding="utf-8")]
    neu_theme = {z["name"]: z["de_neu"]["inhalt"] for z in zeilen if z["teil"] == "theme-neu"}
    stat = collections.Counter()
    gesehen = set()
    fr_ist = {k: v for _, k, v in theme_fr()} if any(z["teil"] == "theme-fr" for z in zeilen) else {}
    for z in zeilen:                                            # älteste Sicherung je Objekt gewinnt
        if z["teil"] == "theme-neu" or (z["teil"], z["id"], z["name"]) in gesehen:
            continue
        gesehen.add((z["teil"], z["id"], z["name"]))
        if z["teil"] not in TEILE and not (z["teil"].startswith("theme") and "theme" in TEILE):
            continue
        if z["teil"] == "theme":
            ist = theme_lesen(z["id"], [z["name"]]).get(z["name"])
            if md5(ist) != neu_theme.get(z["name"]):
                stat["übersprungen (inzwischen geändert)"] += 1
                print(f"  – {z['name']}: seither geändert, nicht angefasst")
                continue
            if SCHARF:
                theme_schreiben(z["id"], z["name"], z["de_alt"]["inhalt"])
            stat["zurück"] += 1
            continue
        if z["teil"] == "theme-fr":
            if md5(fr_ist.get(z["name"])) != z["fr_neu"][z["name"]]:
                stat["übersprungen (inzwischen geändert)"] += 1
                continue
            if SCHARF:
                schreib_fr(z["id"], z["fr_alt"])
            stat["zurück"] += 1
            continue
        ist = lese_eins(z["teil"], z["id"])
        de = {k: v for k, v in z["de_alt"].items() if md5(ist["de"].get(k)) == z["de_neu"][k]}
        fr = {k: v for k, v in z["fr_alt"].items() if md5(ist["fr"].get(k)) == z["fr_neu"][k]}
        stat["Felder übersprungen (inzwischen geändert)"] += len(z["de_alt"]) + len(z["fr_alt"]) - len(de) - len(fr)
        if SCHARF and de:
            if any(k.startswith("seo.") for k in de):
                for k in ("seo.title", "seo.description"):
                    de.setdefault(k, ist["de"].get(k))
            schreib_de(z["teil"], z["id"], z["name"], de)
        if SCHARF and fr:
            schreib_fr(z["id"], fr)
        stat["zurück"] += bool(de or fr)
    print("RÜCKWEG " + ("" if SCHARF else "(trocken) ") + str(dict(stat)))


def main():
    if ZURUECK:
        return zurueck()
    if SCHARF and not patch_da():
        sys.exit(f"ABBRUCH: {os.path.relpath(REGEL, REPO)} trägt noch nicht {VON}–{BIS}. Zuerst dropship/ch-lager-lieferzeit-2712.patch anwenden "
                 "und versand_transit_wache.py --scharf laufen lassen — sonst schreiben die Wächter 2–3 zurück.")
    stat = collections.defaultdict(int)
    stat["reste"] = []
    schloss = None
    if SCHARF and "produkt" in TEILE:
        schloss = open(TEXT_SCHLOSS, "w")
        fcntl.flock(schloss, fcntl.LOCK_EX)
    print(f"CH-LAGER-LIEFERZEIT → «{SPANNE} Werktage» · {'SCHARF' if SCHARF else 'PROBELAUF (schreibt nichts)'} · Teile: {', '.join(TEILE)}")
    for teil in TEILE:
        t0 = time.time()
        lauf_theme(stat) if teil == "theme" else lauf_teil(teil, stat)
        print(f"  — {teil} fertig ({time.time() - t0:.0f} s)")
    rest = stat.pop("reste")
    for k in sorted(stat):
        print(f"  {k}: {stat[k]}")
    print(f"  Reste, die die Regel nicht fasst: {len(rest)}")
    for r in rest[:25]:
        print("   ·", r[:230])
    print("FERTIG" + ("" if SCHARF else " (nichts geschrieben)"))
    return 1 if stat.get("FEHLER") else 0


def selbsttest():
    f = [
        ("mit DPD, meist in 2–3 Werktagen bei dir</li>", "mit DPD, in 5–20 Werktagen bei dir</li>"),
        ("Ab Schweizer Lager, meist in 2–3 Werktagen bei dir.", "Ab Schweizer Lager, in 5–20 Werktagen bei dir."),
        ("ab Schweizer Lager meist <strong>2–3 Werktage</strong>, bei", "ab Schweizer Lager <strong>5–20 Werktage</strong>, bei"),
        ("Lager:</strong> meist <strong>2&ndash;3 Werktage</strong>;", "Lager:</strong> <strong>5&ndash;20 Werktage</strong>;"),
        ("Ab Schweizer Lager dauert es meist 2 bis 3 Werktage, Direktversand 10 bis 20 Werktage.", "Ab Schweizer Lager dauert es 5 bis 20 Werktage, Direktversand 10 bis 20 Werktage."),
        ("Lieferzeit je Artikel 2–3 bis 10–20 Werktage (steht", "Lieferzeit je Artikel 5–20 Werktage (steht"),
        ("die Lieferung liegt je nach Artikel bei 2–3 bis 10–20 Werktagen.", "die Lieferung liegt je nach Artikel bei 5–20 Werktagen."),
        ("avec DPD, le plus souvent chez toi en 2 à 3 jours ouvrables</li>", "avec DPD, chez toi en 5 à 20 jours ouvrables</li>"),
        ("En stock en Suisse, livré le plus souvent en 2 à 3 jours ouvrables.", "En stock en Suisse, livré en 5 à 20 jours ouvrables."),
        ("l'entrepôt suisse :</strong> généralement <strong>2&ndash;3 jours ouvrables</strong>", "l'entrepôt suisse :</strong> <strong>5&ndash;20 jours ouvrables</strong>"),
        ("shipping (usually 2–3 from our Swiss warehouse).", "shipping (5–20 from our Swiss warehouse)."),
        ("di solito 2–3 giorni lavorativi dal nostro magazzino svizzero", "5–20 giorni lavorativi dal nostro magazzino svizzero"),
        ("<li>2–3 bis 20 Werktage ehrlich kommuniziert, Versand</li>", "<li>5–20 Werktage ehrlich kommuniziert, Versand</li>"),
        ("Blitzversand-Artikel kommen ab Schweizer Lager meist in 2–3 Werktagen, Druck", "Artikel ab Schweizer Lager kommen in 5–20 Werktagen, Druck"),
        # bleibt stehen
        ("Trimmen (alle 2-3 Tage) hält die Länge. Lager", None), ("R-Wert von 2-3, für Frühjahr. Schweiz", None),
        ("Antwort innert 2–3 Werktagen, ab Schweizer Lager", None), ("Lager: 12–3 Werktage", None), ("10–20 Werktage ab Lager", None),
        ("Druck ca. 2–5 Werktage", None),
    ]
    fehler = []
    for a, soll in f:
        n = text_neu(a)
        if n != (a if soll is None else soll):
            fehler.append(f"{a!r} → {n!r}")
        if text_neu(n) != n:
            fehler.append(f"nicht idempotent: {n!r}")
    for a, b in SAETZE:
        if text_neu(text_neu(a)) != text_neu(a) or "ß" in b:
            fehler.append(f"Satz: {b[:60]!r}")
    if len(reste("🇨🇭 ab Schweizer Lager meist 2–3 Werktage")) != 1 or reste("ab Schweizer Lager 5–20 Werktage"):
        fehler.append("Gegenprobe reste()")
    print("SELBSTTEST " + (f"OK ({len(f) + len(SAETZE) + 1} Fälle)" if not fehler else "FEHLER\n  " + "\n  ".join(fehler)))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main())
