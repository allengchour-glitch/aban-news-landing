#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Einspielen: «Ab»-Preis auf Produktkarten + Seite «Nicht gefunden» (22.12.2026). Bericht: BERICHT.md im selben Ordner.

  python3 dropship/theme-2212/karten-404/einspielen.py                      # Trockenlauf: vergleicht Live mit alt/
  SCHARF=1 python3 .../einspielen.py                                        # sichern, schreiben, zurücklesen
  SCHARF=1 python3 .../einspielen.py --zurueck                              # Originale zurück, neue Section löschen
  [SCHARF=1] ... --nur karten | --nur 404                                   # nur ein Teil (auch mit --zurueck)
  [SCHARF=1] ... --texte-it [--zurueck]                                     # 4 italienische Texte der 404-Seite
  python3 .../einspielen.py --selbsttest                                    # ohne Netz
Vorbedingung (fail-closed): die Live-Datei hat die Prüfsumme von alt/ (Einspielen) bzw. der zurückgelesenen Fassung (Rückweg).
"""
import hashlib, json, os, sys, time
HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HIER)))
sys.path.insert(0, os.path.join(REPO, "automation"))
TEILE = {"karten": ["snippets/price.liquid", "blocks/_product-card-gallery.liquid"],
         "404": ["sections/lx-404-auswahl.liquid", "templates/404.json"]}   # Reihenfolge: Section vor Vorlage
NEU_ANGELEGT = {"sections/lx-404-auswahl.liquid"}
NACH = os.path.join(HIER, "nach.json")   # Prüfsummen der zurückgelesenen Dateien (Shopify formatiert JSON um)
IT = {"text_GqmVFf.text": "<h1>Pagina non trovata</h1>",
      "text_Ua9XAW.text": "<p>Il link potrebbe essere errato oppure la pagina è stata rimossa.</p>",
      "button_PAQMwR.label": "Continua gli acquisti",
      "text_kat404.text": "<p>Oppure vai direttamente a: <a href=\"/it/collections/damen-mode\">Moda donna</a> · <a href=\"/it/collections/fur-ihn\">Moda uomo</a> · "
                          "<a href=\"/it/collections/premium-schmuck\">Gioielli</a> · <a href=\"/it/collections/beauty-geraete\">Beauty</a> · "
                          "<a href=\"/it/collections/elektronik-technik\">Tecnologia</a> · <a href=\"/it/pages/alle-kategorien\">Tutte le categorie</a></p>"}


def md5(t):
    return hashlib.md5(t.encode("utf-8")).hexdigest()


def datei(art, f):
    return open(os.path.join(HIER, art, f), encoding="utf-8", newline="").read()


def kern(f, t):
    """Vergleichswert: JSON-Vorlagen nach Inhalt (ohne Kopfkommentar/Einrückung), sonst zeichengenau."""
    if t is None or not f.endswith(".json"):
        return t
    return json.dumps(json.loads(t[t.index("*/") + 2:] if t.lstrip().startswith("/*") else t), ensure_ascii=False)


def gql(q, v=None):
    from seo_autopilot import gql as g
    r = g(q, v)
    return r.get("data", r)


def theme():
    n = gql("{themes(first:1,roles:[MAIN]){nodes{id name role}}}")["themes"]["nodes"][0]
    assert n["role"] == "MAIN"
    print("Live-Theme:", n["name"], n["id"])
    return n["id"]


def lesen(th, fs):
    r = gql("query($i:ID!,$n:[String!]!){theme(id:$i){files(filenames:$n,first:20){nodes{filename body{... on OnlineStoreThemeFileBodyText{content}}}}}}", {"i": th, "n": fs})
    d = {x["filename"]: x["body"]["content"] for x in r["theme"]["files"]["nodes"]}
    return {f: d.get(f) for f in fs}


def schreiben(th, f, t):
    r = gql("mutation($i:ID!,$f:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$i,files:$f){upsertedThemeFiles{filename} userErrors{field message}}}",
            {"i": th, "f": [{"filename": f, "body": {"type": "TEXT", "value": t}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"ABBRUCH {f}: {r['userErrors']} — schon Geschriebenes mit --zurueck zurücknehmen")


def loeschen(th, f):
    r = gql("mutation($i:ID!,$f:[String!]!){themeFilesDelete(themeId:$i,files:$f){deletedThemeFiles{filename} userErrors{field message}}}", {"i": th, "f": [f]})["themeFilesDelete"]
    if r["userErrors"]:
        raise SystemExit(f"ABBRUCH löschen {f}: {r['userErrors']}")


def plan(fs, live, zurueck, nach):
    """Rein: Liste (datei, inhalt|None=löschen). SystemExit bei fremdem Stand."""
    p = []
    for f in (reversed(fs) if zurueck else fs):
        ist, alt, neu = live[f], None if f in NEU_ANGELEGT else datei("alt", f), datei("neu", f)
        soll, vor = (alt, neu) if zurueck else (neu, alt)
        if kern(f, ist) == kern(f, soll) or (not zurueck and ist is not None and nach.get(f) == md5(ist)):
            print(f"  {f}: schon so"); continue
        if not (kern(f, ist) == kern(f, vor) or (zurueck and ist is not None and nach.get(f) == md5(ist))):
            raise SystemExit(f"ABBRUCH {f}: Live-Prüfsumme {ist and md5(ist)} ist weder alt noch neu — jemand hat die Datei geändert, nichts geschrieben")
        print(f"  {f}: {'löschen' if soll is None else 'schreiben'} (live md5 {ist and md5(ist)} → {soll and md5(soll)})")
        p.append((f, soll))
    return p


def warten(th, f, soll):
    for _ in range(8):
        time.sleep(3)
        ist = lesen(th, [f])[f]
        if ist is None and soll is None:
            return None
        if ist is not None and soll is not None and (ist == soll or (f.endswith(".json") and enthaelt(json.loads(kern(f, ist)), json.loads(kern(f, soll))))):
            return ist
    raise SystemExit(f"RÜCKLESEN {f}: Abweichung — bitte ansehen, Rückweg --zurueck")


def enthaelt(ist, soll):
    """Shopify darf in JSON-Vorlagen Vorgabewerte ergänzen; alles aus «soll» muss da sein."""
    if isinstance(soll, dict):
        return isinstance(ist, dict) and all(k in ist and enthaelt(ist[k], v) for k, v in soll.items())
    return ist == soll


def texte_it(scharf, zurueck):
    rid = "gid://shopify/OnlineStoreThemeJsonTemplate/404?theme_id=" + theme().split("/")[-1]
    c = gql('query($i:ID!){translatableResource(resourceId:$i){translatableContent{key digest} translations(locale:"it"){key value}}}', {"i": rid})["translatableResource"]
    ks = {k: next((x for x in c["translatableContent"] if f".main.{k}:" in x["key"]), None) for k in IT}
    if not all(ks.values()):
        raise SystemExit(f"ABBRUCH: Schlüssel fehlt {[k for k in ks if not ks[k]]}")
    print("  IT vorhanden:", [x["key"] for x in c["translations"]], "→", "entfernen" if zurueck else "setzen", len(IT))
    if not scharf:
        return print("TROCKEN")
    if zurueck:
        r = gql("mutation($i:ID!,$k:[String!]!){translationsRemove(resourceId:$i,translationKeys:$k,locales:[\"it\"]){userErrors{field message}}}", {"i": rid, "k": [x["key"] for x in ks.values()]})["translationsRemove"]
    else:
        r = gql("mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}",
                {"i": rid, "t": [{"key": ks[k]["key"], "locale": "it", "value": v, "translatableContentDigest": ks[k]["digest"]} for k, v in IT.items()]})["translationsRegister"]
    if r["userErrors"]:
        raise SystemExit(str(r["userErrors"]))
    n = gql('query($i:ID!){translatableResource(resourceId:$i){translations(locale:"it"){key}}}', {"i": rid})["translatableResource"]["translations"]
    print("  zurückgelesen: IT-Texte", len(n))


def selbsttest():
    ok = 0
    alle = TEILE["karten"] + TEILE["404"]
    alt = {f: None if f in NEU_ANGELEGT else datei("alt", f) for f in alle}
    neu = {f: datei("neu", f) for f in alle}
    assert [f for f, _ in plan(alle, alt, False, {})] == alle; ok += 1
    assert plan(alle, neu, False, {}) == []; ok += 1
    z = plan(alle, neu, True, {}); assert z[0][0] == "templates/404.json" and dict(z) == alt; ok += 1
    assert plan(alle, alt, True, {}) == []; ok += 1
    for zur in (False, True):
        for f in alle:
            fremd = dict(neu if zur else alt); fremd[f] = "{}" if f.endswith(".json") else "fremd"
            try:
                plan(alle, fremd, zur, {})
            except SystemExit:
                ok += 1; continue
            raise AssertionError(f"fremder Stand nicht erkannt: {f}")
    assert enthaelt({"a": 1, "b": 2}, {"a": 1}) and not enthaelt({"a": 2}, {"a": 1}); ok += 1
    print("SELBSTTEST OK", ok)


def main(a):
    if "--selbsttest" in a:
        return selbsttest()
    scharf, zur = os.environ.get("SCHARF") == "1", "--zurueck" in a
    if "--texte-it" in a:
        return texte_it(scharf, zur)
    fs = TEILE[a[a.index("--nur") + 1]] if "--nur" in a else TEILE["karten"] + TEILE["404"]
    th = theme()
    live = lesen(th, fs)
    nach = json.load(open(NACH)) if os.path.exists(NACH) else {}
    p = plan(fs, live, zur, nach)   # prüft ALLE Dateien, bevor die erste geschrieben wird
    if not scharf:
        return print(f"TROCKEN — {len(p)} Änderungen, SCHARF=1 schreibt")
    if p and not zur:
        s = os.path.join(HIER, "sicherung-" + time.strftime("%Y%m%d-%H%M%S"))
        for f in fs:
            if live[f] is not None:
                os.makedirs(os.path.dirname(os.path.join(s, f)), exist_ok=True)
                open(os.path.join(s, f), "w", encoding="utf-8", newline="").write(live[f])
    for f, t in p:
        loeschen(th, f) if t is None else schreiben(th, f, t)
        ist = warten(th, f, t)
        if not zur:
            nach[f] = md5(ist); json.dump(nach, open(NACH, "w"), indent=1)
        print(f"  {f}: zurückgelesen ok")
    print(f"FERTIG: {len(p)} Dateien. Nachprüfung: BERICHT.md, Abschnitt «Nach dem Einspielen»")


if __name__ == "__main__":
    main(sys.argv[1:])
