#!/usr/bin/env python3
"""masse_einheit_fix_1612.py — Prüfung Elektronik-Specs Lauf 2 (16.12.2026).

Im Faktenblock der von Lauf 1/2 beschriebenen Produkte (dropship/_elektronik_specs_1612.jsonl) stehen
Längenmasse mit CJ-Grossschreibung («6CM», «80MM», «30 CM») oder ganz ohne Einheit («17.5 × 13.5 × 6.5»).
Regel seit heute in cj_specs.extractSpecs: Einheit klein, ohne Einheit keine Zeile. Dieses Skript zieht
den Bestand dieser Produkte nach: Einheit klein schreiben bzw. die einheitslose Zeile entfernen.

    python3 automation/masse_einheit_fix_1612.py          # Trockenlauf
    SCHARF=1 python3 automation/masse_einheit_fix_1612.py # schreiben (Sicherung dropship/_masse_einheit_vor_1612.jsonl, Rücklesen)
"""
import json, os, re, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaufwille_zeile import gql

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dropship")
SICHERUNG = os.path.join(R, "_masse_einheit_vor_1612.jsonl")
LABELS = r"(?:Masse|Durchmesser|Länge|Breite|Höhe|Dicke|Verpackungsmasse|Masse \([^)<]*\))"
LI = re.compile(r"<li>\s*<strong>(" + LABELS + r"):</strong>\s*([^<]*)</li>\n?")
HAT_EINHEIT = re.compile(r"(?:\d|\s|^)(?:cm|mm|m)(?=$|[^A-Za-z])|Zoll|[\"″”‘’]", re.I)


def korrigiere(html):
    aend = []

    def ers(m):
        lab, val = m.group(1), m.group(2)
        if not HAT_EINHEIT.search(val):
            aend.append((lab, val, None))
            return ""
        neu = re.sub(r"(\d)\s*(CM|MM|M)(?![A-Za-z])", lambda x: x.group(1) + x.group(2).lower(), val)
        if neu != val:
            aend.append((lab, val, neu))
            return m.group(0).replace(val, neu)
        return m.group(0)

    if 'class="ls-produktdetails"' not in html:
        return html, []
    a, b = html.split('class="ls-produktdetails"', 1)
    ende = b.find("</div>")
    block, rest = b[:ende], b[ende:]
    neu = LI.sub(ers, block)
    if re.search(r"<ul>\s*</ul>", neu):   # Block wäre leer → nicht anfassen
        return html, []
    return a + 'class="ls-produktdetails"' + neu + rest, aend


def selbsttest():
    h = '<div class="ls-produktdetails">\n<h4>Produktdetails</h4>\n<ul>\n<li>\n<strong>Material:</strong> Kunststoff</li>\n<li>\n<strong>Masse:</strong> 17.5 × 13.5 × 6.5</li>\n<li>\n<strong>Durchmesser:</strong> 23CM</li>\n<li>\n<strong>Masse:</strong> 20 × 30cm</li>\n</ul>\n</div><p>Masse: 5CM</p>'
    n, a = korrigiere(h)
    assert "17.5 × 13.5" not in n and "23cm" in n and "20 × 30cm" in n and "<p>Masse: 5CM</p>" in n, n
    assert len(a) == 2, a
    print("selbsttest ok")


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    scharf = os.environ.get("SCHARF") == "1"
    hs = []
    for l in open(os.path.join(R, "_elektronik_specs_1612.jsonl")):
        h = json.loads(l)["handle"]
        if h not in hs:
            hs.append(h)
    n_prod = n_zeil = 0
    for h in hs:
        p = gql('query($q:String!){products(first:1,query:$q){nodes{id handle descriptionHtml}}}', {"q": "handle:" + h})["products"]["nodes"]
        if not p or p[0]["handle"] != h:
            continue
        p = p[0]
        neu, aend = korrigiere(p["descriptionHtml"])
        if not aend:
            continue
        n_prod += 1; n_zeil += len(aend)
        tr = gql('query($i:ID!){translatableResource(resourceId:$i){translations(locale:"fr"){key value outdated}}}', {"i": p["id"]})["translatableResource"]["translations"]
        fr = [t for t in tr if t["key"] == "body_html"]
        print(h, aend, "FR:", [t["outdated"] for t in fr])
        if not scharf:
            continue
        with open(SICHERUNG, "a") as f:
            f.write(json.dumps({"zeit": datetime.datetime.utcnow().isoformat() + "Z", "id": p["id"], "handle": h,
                                "descriptionHtml": p["descriptionHtml"], "fr": fr}, ensure_ascii=False) + "\n")
        r = gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{descriptionHtml} userErrors{message}}}', {"p": {"id": p["id"], "descriptionHtml": neu}})
        if r["productUpdate"]["userErrors"]:
            print("  FEHLER", r["productUpdate"]["userErrors"]); continue
        zur = gql('query($i:ID!){product(id:$i){descriptionHtml}}', {"i": p["id"]})["product"]["descriptionHtml"]
        _, rest = korrigiere(zur)
        print("  zurückgelesen:", "ok" if not rest else f"NOCH {rest}")
    print(f"{'GESCHRIEBEN' if scharf else 'TROCKEN'}: {n_prod} Produkte, {n_zeil} Zeilen")


if __name__ == "__main__":
    main()
