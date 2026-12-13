#!/usr/bin/env python3
"""Versandpreis CHF 7 → CHF 4.90 in Kollektionstexten (descriptionHtml) und Blogartikeln (body), 13.12.2026.

Anlass: Tarif Standard CH seit 13.12. 4.90 (CLAUDE.md «VERSAND CH UNTER CHF 50»); Seiten + Theme waren umgestellt,
Kollektionen und Ratgeber nicht (Workflow wf_4af405cd-c69: 80 Kollektionen, 14 publizierte Artikel).
Ersetzt nur die ZAHL «7» (auch «7.00», «7.–», «7.-») hinter «CHF », wenn im selben Satzglied (ohne «.!?» oder HTML-Tag
dazwischen, ≤ 60 Zeichen) ein Versandwort steht. «CHF 7.90», «CHF 70», «CHF 7,5» bleiben (Lookahead).
  python3 versandpreis_texte_490.py            # Trockenlauf mit Trefferliste
  python3 versandpreis_texte_490.py --schreiben  # Sicherung dropship/_versand_kollektion_blog_1312.jsonl, Rücklesen
  python3 versandpreis_texte_490.py --selbsttest
"""
import json, os, re, sys
HIER = os.path.dirname(os.path.abspath(__file__))
SICH = os.path.join(HIER, "..", "dropship", "_versand_kollektion_blog_1312.jsonl")
VW = r"(?:versand|lieferung|liefer|porto|shipping|livraison|exp[ée]dition|frais de port)"
ZAHL = r"CHF\s?(7)(?:\.00|\.–|\.-)?(?![0-9])(?![.,][0-9])"
VOR = re.compile(VW + r"[^.!?<>]{0,60}?" + ZAHL, re.I)
NACH = re.compile(ZAHL + r"[^.!?<>]{0,60}?" + VW, re.I)

def ersetze(t):
    spans = set()
    for rx in (VOR, NACH):
        for m in rx.finditer(t):
            spans.add(m.span(1))
            # «7.00» / «7.–» gleich mit ersetzen
    out, last = [], 0
    for a, b in sorted(spans):
        rest = t[b:b + 3]
        ende = b + (3 if rest in (".00",) else 2 if rest[:2] in (".–", ".-") else 0)
        out.append(t[last:a]); out.append("4.90"); last = ende
    out.append(t[last:])
    return "".join(out), len(spans)

def selbsttest():
    f = [ersetze("Der Versand kostet CHF 7 und ist ab CHF 50 gratis.")[0] == "Der Versand kostet CHF 4.90 und ist ab CHF 50 gratis.",
         ersetze("Versand CHF 7.00.")[0] == "Versand CHF 4.90.",
         ersetze("CHF 7.– Versand")[0] == "CHF 4.90 Versand",
         ersetze("Versand CHF 7.90")[1] == 0,
         ersetze("7 Ideen ab CHF 7 für dich")[1] == 0,
         ersetze("Versand gratis. Ab CHF 7 gibts Socken")[1] == 0,
         ersetze("<li>Versand</li><li>CHF 7</li>")[1] == 0,
         ersetze("Versand CHF 70")[1] == 0]
    print("Selbsttest", sum(f), "/", len(f)); sys.exit(0 if all(f) else 1)

def alle(gql, art):
    cur = None; out = []
    q = {"k": "query($c:String){collections(first:100,after:$c){pageInfo{hasNextPage endCursor} nodes{id handle descriptionHtml}}}",
         "a": "query($c:String){articles(first:100,after:$c){pageInfo{hasNextPage endCursor} nodes{id handle isPublished body}}}"}[art]
    while True:
        d = gql(q, {"c": cur}); d = d["collections" if art == "k" else "articles"]
        out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]: return out
        cur = d["pageInfo"]["endCursor"]

def main():
    if "--selbsttest" in sys.argv: selbsttest()
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    sch = "--schreiben" in sys.argv
    tot = obj = ok = 0
    sich = open(SICH, "a") if sch else None
    for art, feld in (("k", "descriptionHtml"), ("a", "body")):
        for n in alle(gql, art):
            alt = n.get(feld) or ""
            neu, k = ersetze(alt)
            if not k: continue
            tot += k; obj += 1
            if not sch:
                for m in list(VOR.finditer(alt))[:1] + list(NACH.finditer(alt))[:1]:
                    print(art, n["handle"][:45], "|", re.sub(r"\s+", " ", alt[max(0, m.start()-30):m.end()+15]))
                continue
            sich.write(json.dumps({"id": n["id"], "feld": feld, "alt": alt}, ensure_ascii=False) + "\n")
            if art == "k":
                r = gql("mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{descriptionHtml} userErrors{message}}}", {"i": {"id": n["id"], "descriptionHtml": neu}})["collectionUpdate"]
                zur = (r.get("collection") or {}).get("descriptionHtml") or ""
            else:
                r = gql("mutation($i:ID!,$a:ArticleUpdateInput!){articleUpdate(id:$i,article:$a){article{body} userErrors{message}}}", {"i": n["id"], "a": {"body": neu}})["articleUpdate"]
                zur = (r.get("article") or {}).get("body") or ""
            if r["userErrors"]: print("FEHLER", n["handle"], r["userErrors"]); continue
            ok += ersetze(zur)[1] == 0 and "4.90" in zur
    print(f"VERSANDPREIS-TEXTE: {tot} Stellen in {obj} Objekten" + (f" · geschrieben+zurückgelesen {ok}/{obj}" if sch else " (Trockenlauf)"))

if __name__ == "__main__":
    main()
