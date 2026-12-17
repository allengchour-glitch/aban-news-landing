#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_outdated_1612.py — veraltete französische Übersetzungen (outdated=true) von Kollektionen, Seiten, Artikeln, Richtlinien
von Hand neu schreiben und registrieren (16.12.2026, Folgeaufgabe 12).

ANLASS: Shopify markiert eine FR-Übersetzung als «outdated», sobald der deutsche Text geändert wird, liefert sie aber weiter aus.
Gemessen 16.12.2026: 298 veraltete Ressourcen (293 Kollektionen, 2 Seiten, 2 Artikel, 1 Richtlinie; Produkte separat).
Viele FR-Fassungen nannten noch «CHF 7» Versand, alte Lieferfristen oder fehlende Abschnitte.

Die FR-Texte schreibt die Sitzung SELBST (kein Text-KI-Dienst) in `dropship/fr-outdated-1612/*.json`:
    {"<resourceId>": {"handle": "...", "werte": {"<key>": "<FR-Wert>", ...}}, ...}
Interne Links dürfen wie im DE-Text stehen («/collections/x»); der Schreiber setzt «/fr» davor (wie die bisherigen FR-Fassungen).

    python3 automation/fr_outdated_1612.py --messen                  # Zahl veralteter FR-Übersetzungen je Ressourcentyp
    python3 automation/fr_outdated_1612.py [--live] dropship/fr-outdated-1612/batch1.json …   # ohne --live: nur prüfen
    python3 automation/fr_outdated_1612.py --selbsttest
    python3 automation/fr_outdated_1612.py --zurueck                 # alte FR-Werte aus dropship/_fr_outdated_vor_1612.jsonl zurück

Prüfung vor jedem Schreiben (alles muss halten, sonst wird die Ressource NICHT geschrieben):
  · kein deutscher Wortrest (Liste DE_WORTE, nur Text ausserhalb von Tags/URLs)
  · HTML-Tag-Zahl FR == DE (für *_html / body)
  · keine Du-Form (tu/ton/ta/tes/toi/ton/tien)
  · kein alter Versandpreis CHF 7 (Regel der Wache tools/fr_versandpreis_wache.py + «CHF 7.» am Satzende)
  · kein Platzhalter ({{ }}, TODO, XXX, [..])
Schreiben: translationsRegister mit dem Digest aus translatableContent, danach Rücklesen: Wert == neu und outdated == false.
"""
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
SICHERUNG = os.path.join(REPO, "dropship", "_fr_outdated_vor_1612.jsonl")
LEDGER = os.path.join(REPO, "dropship", "_fr_outdated_1612.jsonl")
TYPEN = ["COLLECTION", "PAGE", "ARTICLE", "BLOG", "SHOP_POLICY", "MENU", "LINK", "FILTER"]

DE_WORTE = {"und", "mit", "für", "fuer", "der", "die", "das", "dem", "den", "des_", "ein", "eine", "einen", "nicht", "oder", "ist", "sind",
            "auf", "bei", "zum", "zur", "von", "aus", "wie", "auch", "nach", "über", "ueber", "werden", "wird", "kann", "können", "sie_",
            "versand", "lieferung", "lieferzeit", "werktage", "rückgabe", "gratis", "schweiz", "kaufen", "jetzt", "alle", "mehr",
            "damen", "herren", "kinder", "geschenk", "geschenke", "artikel", "warenkorb", "kasse", "ansehen", "entdecken", "passend",
            "zubehör", "grösse", "grössen", "farbe", "farben", "material", "ohne", "sowie", "dazu", "nur", "noch", "sehr", "dein", "deine",
            "ihr", "unsere", "unser", "wir", "ich", "zu", "im", "am", "vom"}
DE_WORTE = {w for w in DE_WORTE if not w.endswith("_")}
DU = re.compile(r"\b(tu|toi|ton|ta|tes|tien|tienne)\b", re.I)
ALT7 = re.compile(r"CHF\s*7(?:[.,]00|[.,]-)?(?![\d–\-])(?![.,]\d)|(?<![\d.,])7(?:[.,]00)?[ \u00a0]?CHF")  # 17.12.: nur EIN Leerzeichen — Tabellenzelle «7» vor Zelle «CHF 10» war Fehlalarm
PLATZ = re.compile(r"\{\{|\}\}|TODO|XXX|\[\.\.\.?\]|…\]", re.I)
TAG = re.compile(r"<[^>]+>")


def text_ohne_tags(h):
    h = re.sub(r"<(script|style)\b.*?</\1>", " ", h or "", flags=re.S | re.I)
    h = TAG.sub(" ", h)
    h = re.sub(r"https?://\S+|\S+@\S+", " ", h)
    return re.sub(r"&[a-z#0-9]+;", " ", h)


def de_reste(fr):
    """Liefert die deutschen Wörter im FR-Text (Eigennamen wie LuxeStyle zählen nicht; nur Wörter aus DE_WORTE)."""
    woerter = re.findall(r"[A-Za-zÄÖÜäöüßéèêàâçîïôûùœ]+", text_ohne_tags(fr))
    return sorted({w for w in woerter if w.lower() in DE_WORTE})


def tagzahl(h):
    return len(TAG.findall(h or ""))


def fr_links(h):
    """Interne Links «/collections/…», «/pages/…» usw. → «/fr/…» (bereits /fr/ bleibt)."""
    return re.sub(r'href="/(?!fr/|fr"|/)', 'href="/fr/', h or "")


def pruefen(key, de, fr):
    f = []
    reste = de_reste(fr)
    if reste:
        f.append("DE-Reste " + ",".join(reste[:8]))
    if key in ("body_html", "body") and tagzahl(de) != tagzahl(fr):
        f.append(f"Tags DE {tagzahl(de)} ≠ FR {tagzahl(fr)}")
    if DU.search(text_ohne_tags(fr)):
        f.append("Du-Form «" + DU.search(text_ohne_tags(fr)).group(0) + "»")
    if ALT7.search(TAG.sub(" ", fr or "")):   # auch JSON-LD im <script> zählt
        f.append("CHF 7")
    if PLATZ.search(text_ohne_tags(fr)):
        f.append("Platzhalter")
    if not (fr or "").strip():
        f.append("leer")
    return f


def selbsttest():
    f = []
    if not de_reste("<p>Livraison und retour</p>"):
        f.append("DE-Rest «und» übersehen")
    if de_reste('<p>Livraison gratuite dès CHF 50 · <a href="/fr/collections/geschenke-fuer-ihn">cadeaux</a></p>'):
        f.append("Handle im Link als DE-Rest gezählt")
    if not pruefen("body_html", "<p>a</p><p>b</p>", "<p>a b</p>"):
        f.append("Tag-Zahl übersehen")
    if not pruefen("title", "x", "Pour toi"):
        f.append("Du-Form übersehen")
    if pruefen("title", "x", "Pour vous, la tête"):
        f.append("Fehlalarm Du-Form")
    for t in ["en dessous CHF 7. Délai", "coûte CHF 7.00", "CHF 7 et", "Livraison CHF 7, gratuite"]:
        if not ALT7.search(t):
            f.append("CHF 7 übersehen: " + t)
    if not ALT7.search("livraison 7 CHF"):
        f.append("«7 CHF» übersehen")
    if ALT7.search(TAG.sub(" ", "<td>7</td>\n<td>CHF 10</td>")):
        f.append("Fehlalarm Tabellenzelle 7 / CHF 10")
    for t in ["CHF 7–15 de retour", "CHF 4.90", "CHF 7.90", "CHF 70", "CHF 17.90"]:
        if ALT7.search(t):
            f.append("Fehlalarm CHF 7: " + t)
    if fr_links('<a href="/collections/x">') != '<a href="/fr/collections/x">' or fr_links('<a href="/fr/pages/y">') != '<a href="/fr/pages/y">':
        f.append("fr_links")
    if fr_links('<a href="https://luxestyle.ch/x">') != '<a href="https://luxestyle.ch/x">':
        f.append("fr_links fasst externe an")
    print("SELBSTTEST " + ("OK" if not f else "FEHLGESCHLAGEN: " + "; ".join(f)) + " (17 Fälle)")
    return 0 if not f else 1


def messen():
    from kaufwille_zeile import gql
    tot = 0
    teile = []
    for t in TYPEN:
        cur, o = None, 0
        while True:
            d = gql('query($t:TranslatableResourceType!,$a:String){translatableResources(first:200,resourceType:$t,after:$a){pageInfo{hasNextPage endCursor} '
                    'nodes{translations(locale:"fr"){outdated}}}}', {"t": t, "a": cur})["translatableResources"]
            o += sum(1 for x in d["nodes"] if any(k["outdated"] for k in x["translations"]))
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
        tot += o
        teile.append(f"{t} {o}")
    print(f"FR-OUTDATED: {tot} Ressourcen mit veralteter FR-Übersetzung · " + " · ".join(teile))
    return tot


def lesen(ids):
    from kaufwille_zeile import gql
    out = {}
    for i in range(0, len(ids), 10):
        r = gql('query($ids:[ID!]!){translatableResourcesByIds(first:10,resourceIds:$ids){nodes{resourceId translatableContent{key value digest} '
                'translations(locale:"fr"){key value outdated}}}}', {"ids": ids[i:i + 10]})["translatableResourcesByIds"]["nodes"]
        for n in r:
            out[n["resourceId"]] = n
    return out


def laufen(dateien, live):
    from kaufwille_zeile import gql
    patch = {}
    for p in dateien:
        patch.update(json.load(open(p, encoding="utf-8")))
    stand = lesen(list(patch))
    ok = fehl = 0
    for rid, e in patch.items():
        n = stand.get(rid)
        if not n:
            print("FEHLT", rid); fehl += 1; continue
        inhalt = {c["key"]: c for c in n["translatableContent"]}
        alt = {t["key"]: t for t in n["translations"]}
        eintraege, probleme = [], []
        for k, v in e["werte"].items():
            if k not in inhalt:
                probleme.append(f"{k}: kein DE-Feld"); continue
            v = fr_links(v) if k in ("body_html", "body") else v
            pr = pruefen(k, inhalt[k]["value"], v)
            if pr:
                probleme.append(f"{k}: " + "; ".join(pr))
            eintraege.append({"key": k, "value": v, "locale": "fr", "translatableContentDigest": inhalt[k]["digest"]})
        noch = [k for k, t in alt.items() if t["outdated"] and k not in e["werte"]]
        if noch:
            probleme.append("nicht abgedeckt: " + ",".join(noch))
        if probleme:
            print("✗", e.get("handle"), " | ".join(probleme)); fehl += 1; continue
        if not live:
            print("✓ (trocken)", e.get("handle"), [x["key"] for x in eintraege]); ok += 1; continue
        r = gql('mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{field message}}}',
                {"id": rid, "t": eintraege})["translationsRegister"]
        if r["userErrors"]:
            print("✗ API", e.get("handle"), str(r["userErrors"])[:200]); fehl += 1; continue
        zur = lesen([rid])[rid]
        m = {t["key"]: t for t in zur["translations"]}
        abw = [x["key"] for x in eintraege if x["key"] not in m or m[x["key"]]["value"] != x["value"] or m[x["key"]]["outdated"]]
        if abw:
            print("✗ Rücklesen", e.get("handle"), abw); fehl += 1; continue
        with open(LEDGER, "a", encoding="utf-8") as f:
            for x in eintraege:
                f.write(json.dumps({"resourceId": rid, "handle": e.get("handle"), "key": x["key"], "alt": (alt.get(x["key"]) or {}).get("value"),
                                    "neu": x["value"], "digest": x["translatableContentDigest"]}, ensure_ascii=False) + "\n")
        print("✓", e.get("handle"), [x["key"] for x in eintraege], "outdated=false zurückgelesen"); ok += 1
    print(f"{'LIVE' if live else 'TROCKEN'}: {ok} ok, {fehl} nicht geschrieben")
    return 0 if not fehl else 1


def zurueck():
    from kaufwille_zeile import gql
    rows = [json.loads(z) for z in open(SICHERUNG, encoding="utf-8")]
    stand = lesen([r["id"] for r in rows])
    for r in rows:
        inhalt = {c["key"]: c for c in stand[r["id"]]["translatableContent"]}
        t = [{"key": k, "value": v, "locale": "fr", "translatableContentDigest": inhalt[k]["digest"]} for k, v in r["fr_alt"].items() if v and k in inhalt]
        if t:
            gql('mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{message}}}', {"id": r["id"], "t": t})
            print("zurück", r["handle"] or r["id"])


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--selbsttest" in a:
        sys.exit(selbsttest())
    if "--messen" in a:
        messen(); sys.exit(0)
    if "--zurueck" in a:
        zurueck(); sys.exit(0)
    sys.exit(laufen([x for x in a if not x.startswith("--")], "--live" in a))
