#!/usr/bin/env python3
"""strom_hinweis.py — Geräte, die Strom oder Radiofrequenz auf den Körper geben, tragen einen Warnhinweis (28.12.2026).

BEFUND: 155 aktive Artikel nennen EMS, Mikrostrom, Reizstrom, TENS oder Radiofrequenz; nur 16 sagten, wer sie nicht verwenden darf. Für Menschen mit
Herzschrittmacher ist das keine Kleinigkeit, und wer solche Geräte in der Schweiz abgibt, muss vor erkennbaren Gefahren warnen (PrSG Art. 3 Abs. 4).
REGEL: Gerät für Gesicht, Augen, Muskeln, Nacken, Schlaf … + Strom-Wort in Titel oder eigenem Text, kein Wort «Schrittmacher» → ein Listenpunkt (oder Absatz) mit SATZ.
NIE: Funk («RF433», Dimmer, Fernbedienung), Blitzgeräte, Bewegungsmelder, Artikelnummern («RF011»), Leitgel, Roller ohne Strom, Querverweise auf Ratgeber.
    python3 automation/strom_hinweis.py --selbsttest
    python3 automation/strom_hinweis.py             # Probelauf (Exit 2 = etwas zu tun)
    SCHARF=1 python3 automation/strom_hinweis.py    # schreiben, Sicherung dropship/_strom_hinweis_vorher.jsonl
    python3 automation/strom_hinweis.py --zurueck ID,ID
"""
import fcntl
import html as H
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
SICHER = os.path.join(os.path.dirname(HIER), "dropship", "_strom_hinweis_vorher.jsonl")
KATALOG = "/tmp/anschluss_katalog.jsonl"
SATZ = "Nicht verwenden bei Herzschrittmacher oder anderen elektrischen Implantaten, bei Epilepsie und in der Schwangerschaft"
STROM = re.compile(r"(?<![a-zäöü])ems(?![a-zäöü])|mi[ck]ro-?(?:strom|current|ströme)|reizstrom|(?<![a-zäöü])tens(?![a-zäöü])|(?:strom|elektrische[nr]?|elektro)[- ]?impuls|(?:elektro|muskel|nerven)[- ]?stimul|iontophores|"
                   r"elektroporation|radiofrequenz|(?<![a-zäöü])rf(?![a-zäöü\d])|schwachstrom", re.I)
KOERPER = re.compile(r"massage|massier|massager|gesicht|augen|\bhaut|muskel|bauch|nacken|\bhals|schlaf|fuss|\bfüss|beauty|schönheit|pflege|kopfhaut|fitness|trainer|trainings|lifting|kinn|pflaster|elektroden", re.I)
KEIN = re.compile(r"fernbedien|dimmer|schalter|blitz|sensor|bewegungsmelder|ortungsgerät|hoodie|pullover|leitgel|kontaktgel|jade[- ]?roller|gua[- ]?sha[- ]?(?:board|stein|set)|kamera|steckdose|smart home hub|controller|zink|massage-?stick|"
                  r"moskito|insekt|hundehalsband|weidezaun|led[- ](?:strip|leiste|streifen)", re.I)
SCHON = re.compile(r"schrittmacher", re.I)
ENDEN = ('<div class="ls-produktdetails"', '<div style="background:#f7faf7', "<!-- ls-xsell", "<h3>Versand &amp; Lieferung</h3>", "<h3>Versand & Lieferung</h3>")
FRAGE = "query($i:[ID!]!){nodes(ids:$i){... on Product{id title status tags descriptionHtml}}}"


def klar(h):
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", h or ""))).strip()


def eigen(h):
    """Eigener Text ohne Kasten, Querverweise und Ratgeber-Link."""
    h = re.sub(r"📖.{0,400}?</p>", "", re.sub(r"<p\b[^>]*>(?:(?!</p>).)*📖(?:(?!</p>).)*</p>", "", h or "", flags=re.S), flags=re.S)
    return klar(re.split(r"🛡️|<!-- ls-xsell", h)[0])


def fehlt(p):
    x = p["title"] + " ¦ " + eigen(p["descriptionHtml"])
    if KEIN.search(p["title"]) or SCHON.search(klar(p["descriptionHtml"])) or not STROM.search(x) or not KOERPER.search(p["title"] + " " + eigen(p["descriptionHtml"])[:400]):
        return False
    return bool(KOERPER.search(p["title"])) or bool(re.search(r"mikro-?strom|(?<![a-zäöü])ems(?![a-zäöü])|reizstrom|impuls|radiofrequenz|stimul", x, re.I))


def text(h):
    """SATZ als letzter Punkt der letzten Liste vor dem Fakten- oder Sorglos-Kasten; ohne Liste als eigener Absatz."""
    ende = min([h.find(e) for e in ENDEN if e in h] or [len(h)])
    k, rest = h[:ende], h[ende:]
    i = k.rfind("</ul>")
    if i >= 0:
        return k[:i].rstrip() + f"\n<li>{SATZ}</li>\n" + k[i:] + rest
    return k.rstrip() + f"<p>{SATZ}.</p>" + rest


def selbsttest():
    F = []; ok = lambda n, a, b: None if a == b else F.append(f"{n}: {a!r} ≠ {b!r}")
    P = lambda t, d="<p>Handliches Gerät.</p>": {"title": t, "descriptionHtml": d}
    for t in ("EMS-Bauchmuskel-Trainingsgürtel", "Mikrostrom Gesichtsmassagegerät", "Reizstromgerät mit Elektroden-Pads", "Radiofrequenz-Gerät fürs Gesicht", "Gesichtspflegegerät mit RF", "Muskelstimulator für Bauch"):
        ok("fehlt " + t, fehlt(P(t)), True); ok("mit Hinweis " + t, fehlt(P(t, f"<p>{SATZ}</p>")), False)
    ok("Körper nur im Text", fehlt(P("7-Modus EMS-Iontophorese-Gerät", "<p>Für die Haut zu Hause.</p>")), True)
    ok("nur im Text", fehlt(P("Augen-Massager", "<p>Mit EMS und Wärme.</p>")), True)
    for t, d in (("Dimmer mit RF", ""), ("Universal-Funkfernbedienung RF433", ""), ("Ring-Makroblitz RF-550D", ""), ("Flanell-Hoodie", "<p>Farben: RF011</p>"), ("EMS Leitgel für Muskelentspannung", ""), ("Jade Roller Premium", "<p>Kühlt die Haut.</p>"),
                 ("Nackenmassagegerät", "<p>Mit Wärme.</p>"), ("Gesichtsroller", "<p>Kühlt.</p><p>📖 Passend dazu: Ice Roller &amp; Mikrostrom</p>"), ("Handtasche", "<p>Versand mit EMS.</p>")):
        ok("nie " + t, fehlt(P(t, d)), False)
    kasten = '<div style="background:#f7faf7;x">🛡️ <ul><li>x</li></ul></div>'
    ok("Liste", text("<p>A</p><ul><li>B</li></ul>" + kasten), f"<p>A</p><ul><li>B</li>\n<li>{SATZ}</li>\n</ul>" + kasten); ok("ohne Liste", text("<p>A</p>" + kasten), f"<p>A</p><p>{SATZ}.</p>" + kasten)
    ok("ganz ohne Kasten", text("<p>A</p>"), f"<p>A</p><p>{SATZ}.</p>"); ok("danach still", fehlt(P("EMS-Gürtel für den Bauch", text("<p>A</p>"))), False)
    ok("Faktenblock bleibt", text('<ul><li>B</li></ul><div class="ls-produktdetails"><ul><li>F</li></ul></div>').endswith('</ul><div class="ls-produktdetails"><ul><li>F</li></ul></div>'), True)
    print("STROM-HINWEIS Selbsttest:", "OK" if not F else "FEHLER\n  " + "\n  ".join(F)); return 1 if F else 0


def bestand(gql):
    """Kandidaten aus dem Tagesexport, dazu die Neuware der letzten Tage aus der Suche; geurteilt wird immer am frischen Artikel."""
    ids = []
    if os.path.exists(KATALOG):
        for l in open(KATALOG, encoding="utf-8"):
            if STROM.search(l):
                d = json.loads(l)
                if d["status"] == "ACTIVE" and fehlt(d): ids.append(d["id"])
    r = gql("query{products(first:250,sortKey:CREATED_AT,reverse:true,query:\"status:active\"){nodes{id title descriptionHtml}}}")["products"]["nodes"]
    if len(r) < 100: raise RuntimeError("Neuware nicht lesbar")
    ids += [p["id"] for p in r if fehlt(p) and p["id"] not in ids]
    for i in range(0, len(ids), 20):
        yield from (p for p in gql(FRAGE, {"i": ids[i:i + 20]})["nodes"] if p and p["status"] == "ACTIVE" and fehlt(p))


def setzen(gql, i, h):
    e = gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}", {"p": {"id": i, "descriptionHtml": h}})["productUpdate"]["userErrors"]
    return e[0]["message"] if e else ""


def main():
    from kaufwille_zeile import gql
    scharf, n, gut, schlecht, schloss = os.environ.get("SCHARF") == "1", 0, 0, 0, None
    for p in bestand(gql):
        if scharf:
            if schloss is None: schloss = open("/tmp/lock_produkttext.lock", "w"); fcntl.flock(schloss, fcntl.LOCK_EX)
            p = gql(FRAGE, {"i": [p["id"]]})["nodes"][0]
            if not p or p["status"] != "ACTIVE" or not fehlt(p): continue
        n += 1; i = p["id"].split("/")[-1]; neu = text(p["descriptionHtml"]); print(f"  fehlt {i} {p['title'][:90]}")
        if not scharf: continue
        with open(SICHER, "a", encoding="utf-8") as f: f.write(json.dumps({"t": time.strftime("%FT%TZ", time.gmtime()), "id": i, "descriptionHtml": p["descriptionHtml"]}, ensure_ascii=False) + "\n")
        fehler = setzen(gql, p["id"], neu); q = gql(FRAGE, {"i": [p["id"]]})["nodes"][0]
        ganz = not fehler and SATZ in klar(q["descriptionHtml"]) and klar(q["descriptionHtml"]).replace(SATZ, "").replace(" ", "").replace(".", "") == klar(p["descriptionHtml"]).replace(" ", "").replace(".", "")
        gut += ganz; schlecht += not ganz
        if not ganz: print("    ⚠️", fehler or "Rücklesen passt nicht")
    print(f"{'FERTIG ' + time.strftime('%FT%TZ', time.gmtime()) + ': ' if not schlecht and (scharf or not n) else ''}STROM-HINWEIS: {n} ohne Warnhinweis" + (f" · {gut} ergänzt · {schlecht} Fehler" if scharf else ""))
    return 1 if schlecht else 2 if n and not scharf else 0


def zurueck(ids):
    from kaufwille_zeile import gql
    alt = {}
    for l in open(SICHER, encoding="utf-8"):
        d = json.loads(l); alt.setdefault(d["id"], d)
    for i in ids: print(i, setzen(gql, "gid://shopify/Product/" + i, alt[i]["descriptionHtml"]) or "zurückgesetzt")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(selbsttest() if "--selbsttest" in a else zurueck(a[a.index("--zurueck") + 1].split(",")) if "--zurueck" in a else main())
