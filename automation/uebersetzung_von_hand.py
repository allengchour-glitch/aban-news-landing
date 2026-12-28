#!/usr/bin/env python3
"""uebersetzung_von_hand.py — Übersetzungen (fr, it) zu von Hand geschriebenen Produkttexten nachziehen (28.12.2026).

ANLASS: Nach jeder Textwelle zeigt die französische und italienische Seite bei übersetzten Artikeln weiter den alten, falschen Titel und Text (Shopify merkt nur «outdated»).
    python3 automation/uebersetzung_von_hand.py --offen TEXTE.jsonl            # welche Artikel dieser Datei haben eine veraltete fr-/it-Übersetzung?
    python3 automation/uebersetzung_von_hand.py DATEI.jsonl                    # Probelauf
    SCHARF=1 python3 automation/uebersetzung_von_hand.py DATEI.jsonl           # schreiben (Sicherung dropship/texte-von-hand/sicherung_uebersetzung.jsonl, Rücklesen)
    python3 automation/uebersetzung_von_hand.py --selbsttest
Eine Zeile JSON je Artikel und Sprache: {"id", "locale": "fr"|"it", "titel", "kopf", "punkte": [..], "wissen"?: [[Stichwort, Satz], ..], "seo_titel", "seo_text"}
Der Text wird nur ersetzt, wenn es schon eine Übersetzung des Texts gibt: Kopf neu, alles ab Faktenblock, Sorglos-Kasten oder Versand bleibt (gleiche Grenzen wie texte_von_hand.py)."""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from texte_von_hand import neuer_text                                                    # noqa: E402

SICHER = os.path.join(os.path.dirname(HIER), "dropship", "texte-von-hand", "sicherung_uebersetzung.jsonl")
UEBER = {"fr": ("Points forts", "À savoir avant l’achat"), "it": ("Caratteristiche", "Da sapere prima dell’acquisto")}
FRAGE = ("query($i:ID!,$l:String!){product(id:$i){status} translatableResource(resourceId:$i){translatableContent{key digest} translations(locale:$l){key value outdated}}}")


def text(alt, z):
    """→ (neuer Text, Grund): Kopf in der Sprache z['locale'], Rest der alten Übersetzung unverändert."""
    neu, grund = neuer_text(alt, {k: v for k, v in z.items() if k in ("kopf", "punkte", "wissen", "tabelle_weg")})
    a, b = UEBER[z["locale"]]
    return neu.replace("<h3>Das zeichnet es aus</h3>", f"<h3>{a}</h3>").replace("<h3>Das solltest du vor dem Kauf wissen</h3>", f"<h3>{b}</h3>"), grund


def pruefe(z):
    f = []
    if z.get("locale") not in UEBER: f.append("Sprache")
    for k, n in (("titel", 75), ("seo_titel", 60), ("seo_text", 165)):
        if not (z.get(k) or "").strip() or len(z[k]) > n: f.append(f"{k} {len(z.get(k) or '')}")
    if re.search(r"\b(?:und|für|mit|der|die|das|Lieferung|Rückgabe)\b", " ".join([z.get("titel", ""), z.get("kopf", ""), *(z.get("punkte") or []), z.get("seo_text", "")])): f.append("deutsches Wort")
    return f


def lauf(zeilen, gql, scharf, melde=print):
    n = {"geschrieben": 0, "offen": 0, "gleich": 0, "von Hand": 0, "Fehler": 0}
    for z in zeilen:
        g = "gid://shopify/Product/" + str(z["id"]).split("/")[-1]
        d = gql(FRAGE, {"i": g, "l": z.get("locale", "")}); r = d.get("translatableResource")
        f = pruefe(z)
        if f or not r or (d.get("product") or {}).get("status") != "ACTIVE":
            n["von Hand"] += 1; melde(f"  ↷ {z['id']} {z.get('locale')}: {', '.join(f) or 'nicht aktiv'}"); continue
        alt = {t["key"]: t["value"] for t in r["translations"]}; digest = {c["key"]: c["digest"] for c in r["translatableContent"]}
        soll = {"title": z["titel"], "meta_title": z["seo_titel"], "meta_description": z["seo_text"]}
        if "body_html" in alt:
            soll["body_html"], grund = text(alt["body_html"], z)
            if grund: n["von Hand"] += 1; melde(f"  ↷ {z['id']} {z['locale']}: {grund}"); continue
        norm = lambda t: re.sub(r"\s+", "", t or "")
        veraltet = {t["key"] for t in r["translations"] if t["outdated"]}
        gleich = lambda a, v: all(norm(a.get(k)) == norm(w) for k, w in soll.items()) and not v & set(soll)
        if gleich(alt, veraltet): n["gleich"] += 1; continue
        melde(f"  {'→' if scharf else '·'} {z['id']} {z['locale']} {alt.get('title', '')[:50]} ⇒ {z['titel']}")
        if not scharf: n["offen"] += 1; continue
        with open(SICHER, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "id": z["id"], "locale": z["locale"], "vorher": alt}, ensure_ascii=False) + "\n")
        e = gql("mutation($i:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$i,translations:$t){userErrors{field message}}}",
                {"i": g, "t": [{"key": k, "value": w, "locale": z["locale"], "translatableContentDigest": digest[k]} for k, w in soll.items() if k in digest]})["translationsRegister"]["userErrors"]
        q = gql(FRAGE, {"i": g, "l": z["locale"]})["translatableResource"]["translations"]
        ok = not e and gleich({t["key"]: t["value"] for t in q}, {t["key"] for t in q if t["outdated"]})
        n["geschrieben" if ok else "Fehler"] += 1
        if not ok: melde(f"    ⚠️ {e or 'Rücklesen weicht ab'}")
    return n


def offen(datei, gql):
    I = [str(json.loads(l)["id"]).split("/")[-1] for l in open(datei, encoding="utf-8") if l.strip()]; n = 0
    for k in range(0, len(I), 50):
        for r in gql('query($i:[ID!]!){translatableResourcesByIds(resourceIds:$i,first:50){nodes{resourceId fr:translations(locale:"fr"){key outdated} it:translations(locale:"it"){key outdated}}}}',
                     {"i": ["gid://shopify/Product/" + x for x in I[k:k + 50]]})["translatableResourcesByIds"]["nodes"]:
            for s in UEBER:
                a = [t["key"] for t in r[s] if t["outdated"]]
                if a: n += 1; print(r["resourceId"].split("/")[-1], s, ",".join(a))
    print(f"UEBERSETZUNG: {n} veraltet von {len(I)} Artikeln")


def selbsttest():
    f, zahl = [], 0

    def ok(name, x):
        nonlocal zahl
        zahl += 1
        if not x: f.append(name)
    kasten = '<div style="background:#f7faf7;">Achats</div>'
    z = {"id": "1", "locale": "fr", "titel": "Tapis de léchage", "kopf": "Tapis rond en silicone.", "punkte": ["Ventouse"], "wissen": [["Forme", "Tapis plat."]], "seo_titel": "Tapis de léchage", "seo_text": "Tapis de léchage en silicone."}
    t, g = text("<p>Vieux</p>" + kasten, z)
    ok("Kopf französisch, Rest bleibt", not g and t.startswith("<p>Tapis rond") and "Points forts" in t and "À savoir avant" in t and t.endswith(kasten) and "zeichnet" not in t and "Vieux" not in t)
    ok("italienisch", "Caratteristiche" in text("<p>x</p>" + kasten, {**z, "locale": "it"})[0])
    ok("deutsches Wort fällt auf", pruefe({**z, "kopf": "Tapis für chiens"}) and not pruefe(z))
    ok("Länge und Sprache", pruefe({**z, "titel": "x" * 80}) and pruefe({**z, "locale": "en"}) and pruefe({**z, "seo_text": ""}))
    S = {"tr": {"title": "Vieux", "body_html": "<p>Vieux</p>" + kasten, "meta_title": "V", "meta_description": "V"}, "alt": True}
    schrieb = []

    def gql(q, v):
        if "translationsRegister" in q:
            schrieb.append(v); S["alt"] = False; S["tr"].update({t["key"]: t["value"] for t in v["t"]}); return {"translationsRegister": {"userErrors": []}}
        return {"product": {"status": "ACTIVE"}, "translatableResource": {"translatableContent": [{"key": k, "digest": "d" + k} for k in ("title", "body_html", "meta_title", "meta_description")], "translations": [{"key": k, "value": w, "outdated": S["alt"]} for k, w in S["tr"].items()]}}
    global SICHER
    merk, SICHER = SICHER, os.devnull
    still = lambda *a: None
    ok("Probelauf schreibt nicht", lauf([z], gql, False, still)["offen"] == 1 and not schrieb)
    ok("schreibt mit Prüfsumme", lauf([z], gql, True, still)["geschrieben"] == 1 and {t["translatableContentDigest"] for t in schrieb[0]["t"]} == {"dtitle", "dbody_html", "dmeta_title", "dmeta_description"})
    ok("zweiter Lauf tut nichts", lauf([z], gql, True, still)["gleich"] == 1 and len(schrieb) == 1)
    S["alt"] = True
    ok("gleicher Text, aber veraltet → neu eintragen", lauf([z], gql, False, still)["offen"] == 1)
    S["tr"].pop("body_html"); S["tr"]["title"] = "Vieux"; schrieb.clear()
    ok("ohne übersetzten Text nur Titel und Suchtext", lauf([z], gql, True, still)["geschrieben"] == 1 and {t["key"] for t in schrieb[0]["t"]} == {"title", "meta_title", "meta_description"})
    SICHER = merk
    print(f"UEBERSETZUNG Selbsttest: {zahl - len(f)}/{zahl}", *f)
    return not f


if __name__ == "__main__":
    A = sys.argv[1:]
    if "--selbsttest" in A: sys.exit(0 if selbsttest() else 1)
    if not A: print(__doc__); sys.exit(2)
    from kaufwille_zeile import gql
    if A[0] == "--offen": offen(A[1], gql); sys.exit(0)
    n = lauf([json.loads(l) for l in open(A[0], encoding="utf-8") if l.strip()], gql, os.environ.get("SCHARF") == "1")
    print("UEBERSETZUNG:", ", ".join(f"{v} {k}" for k, v in n.items() if v) or "nichts")
    sys.exit(1 if n["Fehler"] else 0)
