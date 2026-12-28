#!/usr/bin/env python3
"""groesse_platzhalter.py — «Blau-14.5 cm / 15 cm»: die wahre Grösse steckt im Farbnamen, im Grössenfeld steht ein Platzhalter (28.12.2026)

ANLASS (gemessen 28.12.2026): Rund 100 aktive Artikel führen eine Grösse im Farbfeld, obwohl es ein Grössenfeld gibt. Kennt der Importer die Zwischengrösse nicht («14.5 cm»,
«34–35», «3–6 Monate»), hängt er sie an den Farbnamen und setzt ins Grössenfeld die erste Grösse der Liste. Die Kundin liest «Blau-14.5 cm» und daneben «15 cm».
Verwandt: groesse_im_farbwert.py (nur XL-, US- und W-Grössen), auswahl_trennen.py (Artikel ohne eigenes Grössenfeld).

REGEL (nichts raten): umgehängt wird eine Ausführung nur, wenn
  1. der Farbwert auf eine Grösse derselben ART endet wie die Werte im Grössenfeld (cm zu cm, Schuhgrösse zu Schuhgrösse, Monate zu Monaten, S–5XL zu S–5XL) — «Weiss 3.5 cm» neben
     Schuhgrössen ist die Absatzhöhe und bleibt;
  2. alle Ausführungen dieses Farbwerts EINE einzige Grösse tragen (den Platzhalter);
  3. das Ziel (Farbe, Grösse) frei ist. Ist eines belegt, bleibt der ganze Artikel stehen.
Preise, Artikelnummern, Bilder und Ausführungs-Nummern bleiben.

  python3 automation/groesse_platzhalter.py [ID ..]     Probe (Kandidaten aus EXPORT=/tmp/anschluss_katalog.jsonl)
  SCHARF=1 … | --sortieren ID .. | --zurueck ID | --selbsttest              Sicherung dropship/_groesse_platzhalter_vorher.jsonl
Wer startet DICH? fixer_keepalive.sh, täglich mit SCHARF=1.
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.environ.get("REPO") or os.path.dirname(HIER)
sys.path.insert(0, HIER)
EXPORT = os.environ.get("EXPORT", "/tmp/anschluss_katalog.jsonl"); SICHER = os.path.join(REPO, "dropship", "_groesse_platzhalter_vorher.jsonl")
G = "gid://shopify/Product/"
Z = r"\d{1,3}(?:[.,]\d)?"
ART = [("cm", re.compile(rf"({Z}(?:\s?[×x]\s?{Z})*)\s?cm", re.I), lambda m: f"{m[1].replace(',', '.')} cm"), ("mm", re.compile(rf"({Z})\s?mm", re.I), lambda m: f"{m[1].replace(',', '.')} mm"),
       ("monate", re.compile(r"(\d{1,2})\s?[–-]\s?(\d{1,2})\s?(?:M|Monate)", re.I), lambda m: f"{int(m[1])}–{int(m[2])} Monate"), ("jahre", re.compile(r"(\d{1,2})\s?[–-]\s?(\d{1,2})\s?(?:Y|J|Jahre)", re.I), lambda m: f"{int(m[1])}–{int(m[2])} Jahre"),
       ("schuh", re.compile(r"((?:1[6-9]|[2-4]\d|50)(?:\.5)?(?:\s?[–-]\s?(?:1[7-9]|[2-4]\d|50))?)", re.I), lambda m: re.sub(r"\s?[–-]\s?", "–", m[1])),
       ("buchstabe", re.compile(r"(XXS|XS|S|M|L|X{1,6}L|[2-9]XL)"), lambda m: m[1] if len(m[1]) < 4 or m[1][0] != "X" else f"{m[1].count('X')}XL")]
FELD_FARBE = re.compile(r"farbe|ausführung|variante|motiv|muster|design|stil", re.I); FELD_GROESSE = re.compile(r"gr[öo]sse|länge|alter|fusslänge|innenlänge", re.I)


def art(w):
    """(Art, Normalform) eines ganzen Grössenwerts oder None."""
    for n, r, f in ART:
        m = r.fullmatch(w.strip())
        if m:
            return n, f(m)
    return None


def zerlegen(w, n):
    """«Blau-14.5 cm», «Rot S», «Pink, Grösse 19», «Bordeaux-23. 5 cm» → (Farbe, Grösse in Normalform) für Art n; None bei Sets und Aufzählungen («Müllbeutel S und L»)."""
    r, f = next((r, f) for a, r, f in ART if a == n); w = re.sub(r"(?<=\d)\. (?=\d)", ".", w.strip())
    m = re.fullmatch(rf"(.*[^\s,·–-])\s?(?:[-,·]\s?|\s){r.pattern}", w, r.flags)
    if not m:
        return None
    x = r.fullmatch(w[len(m[1]):].lstrip(" ,·-")); farbe = re.sub(r"[\s,·–-]*(?:Grösse|Grösse:|Gr\.?|Size)$", "", m[1].strip()).strip()
    if not x or not re.search(r"[A-Za-zäöüÄÖÜ]{2}", farbe) or re.match(r"(?i)set\b", farbe) or re.search(r"(?i)\b(?:und|oder|bis|ab|zu)$|[&+/]$", farbe):
        return None
    g = f(x); paar = re.fullmatch(r"(\d+)–(\d+)", g)
    return None if n == "schuh" and paar and not 0 < int(paar[2]) - int(paar[1]) <= 2 else (farbe, g)


BUCHST = ["XXS", "XS", "S", "M", "L", "XL", "XXL", "2XL", "3XL", "4XL", "5XL", "6XL", "7XL", "8XL", "9XL"]


def rang(w):
    """Sortierschlüssel eines Grössenwerts: Zahl, sonst Buchstabenreihe, sonst ans Ende."""
    a = art(w); z = re.search(r"\d+(?:\.\d+)?", a[1]) if a and a[0] != "buchstabe" else None
    return (0, float(z[0])) if z else (0, BUCHST.index(a[1])) if a and a[1] in BUCHST else (1, 0)


def plan(p):
    """→ (Zuordnung [(Variante, {Feld: neu}, alter Titel)], Grund)"""
    V = p["variants"]["nodes"]; namen = [o["name"] for o in p["options"]]
    fg = next((n for n in namen if FELD_GROESSE.search(n)), None); ff = next((n for n in namen if n != fg and FELD_FARBE.search(n)), None)
    if not fg or not ff:
        return [], "kein Farb- und Grössenfeld"
    S = [{o["name"]: o["value"] for o in v["selectedOptions"]} for v in V]
    arten = [art(w)[0] if art(w) else None for w in {s[fg] for s in S}]
    n = max(set(arten), key=arten.count) if arten else None
    if not n or arten.count(n) < 0.6 * len(arten):
        return [], "Grössenfeld ohne klare Art"
    form = {art(s[fg])[1]: s[fg] for s in S if art(s[fg])}                                       # Schreibweise des Ladens behalten («14 cm»)
    aus, belegt = [], {tuple(s[k] for k in namen) for s in S}
    farben = {s[ff] for s in S}
    for w in sorted(farben):
        t = zerlegen(w, n)
        if not t:
            continue
        dort = [k for k, s in enumerate(S) if s[ff] == w]
        if len({S[k][fg] for k in dort}) != 1:
            continue                                                                             # trägt echte Grössen: der Zusatz bedeutet etwas anderes
        for k in dort:
            neu = {**S[k], ff: t[0], fg: form.get(t[1], t[1])}
            aus.append((V[k]["id"], neu, w, S[k][fg]))
    if not aus:
        return [], "nichts zu tun"
    weg = {a[0] for a in aus}; belegt = {tuple(s[k] for k in namen).__str__().lower() for v, s in zip(V, S) if v["id"] not in weg}
    for vid, neu, w, alt in aus:
        z = tuple(neu[k] for k in namen).__str__().lower()
        if z in belegt:
            return [], f"Ziel belegt: {neu[ff]} / {neu[fg]}"
        belegt.add(z)
    return aus, ""


FRAGE = "query($i:ID!,$c:String){product(id:$i){id title status tags options{id name optionValues{name}} variants(first:250,after:$c){pageInfo{hasNextPage endCursor} nodes{id title sku price selectedOptions{name value}}}}}"


def lesen(gql, i):
    p, c, V = None, None, []
    while True:
        q = gql(FRAGE, {"i": G + i, "c": c})["product"]
        if not q:
            return None
        p = p or q; V += q["variants"]["nodes"]; s = q["variants"]["pageInfo"]
        if not s["hasNextPage"]:
            return {**p, "variants": {"nodes": V}}
        c = s["endCursor"]


def setzen(gql, p, ziel):
    """ziel = [(Variante, {Feld: Wert})] → None | Grund. Fehlende Werte zuerst anlegen, dann umhängen, dann zurücklesen."""
    da = {o["name"]: (o["id"], {v["name"] for v in o["optionValues"]}) for o in p["options"]}
    for n, (oid, werte) in da.items():
        fehlt = list(dict.fromkeys(z[n] for _, z in ziel if z[n] not in werte))
        if fehlt:
            e = gql("mutation($p:ID!,$o:ID!,$a:[OptionValueCreateInput!]){productOptionUpdate(productId:$p,option:{id:$o},optionValuesToAdd:$a,variantStrategy:LEAVE_AS_IS){userErrors{message}}}",
                    {"p": p["id"], "o": oid, "a": [{"name": f} for f in fehlt]})["productOptionUpdate"]["userErrors"]
            if e:
                return f"Wert nicht angelegt: {e[0]['message'][:80]}"
    e = gql("mutation($p:ID!,$v:[ProductVariantsBulkInput!]!){productVariantsBulkUpdate(productId:$p,variants:$v){userErrors{message}}}",
            {"p": p["id"], "v": [{"id": i, "optionValues": [{"optionName": n, "name": w} for n, w in z.items()]} for i, z in ziel]})["productVariantsBulkUpdate"]["userErrors"]
    if e:
        return f"nicht umgehängt: {e[0]['message'][:80]}"
    q = lesen(gql, p["id"].split("/")[-1]); ist = {v["id"]: {o["name"]: o["value"] for o in v["selectedOptions"]} for v in q["variants"]["nodes"]}
    alt = {v["id"]: (v["sku"], v["price"]) for v in p["variants"]["nodes"]}
    if any(ist.get(i) != z for i, z in ziel) or {v["id"]: (v["sku"], v["price"]) for v in q["variants"]["nodes"]} != alt:
        return "Rücklesen weicht ab"
    return None


def sortieren(gql, i, warte=time.sleep):
    """Neue Grössen stehen sonst am Ende der Liste. Shopify zeigt frisch angelegte Werte verzögert, darum bis zu dreimal nachfassen. → True, wenn aufsteigend."""
    import auswahl_trennen as T
    for k in range(3):
        q = lesen(gql, i); o = next(o for o in q["options"] if FELD_GROESSE.search(o["name"])); W = [w["name"] for w in o["optionValues"]]; soll = sorted(W, key=rang)
        if W == soll:
            return True
        warte(1 + k); T.ordnen(gql, q["id"], {"felder": [(x["name"], soll if x["name"] == o["name"] else [w["name"] for w in x["optionValues"]]) for x in q["options"]]})
    return [w["name"] for w in next(o for o in lesen(gql, i)["options"] if FELD_GROESSE.search(o["name"]))["optionValues"]] == soll


def kandidaten():
    for l in open(EXPORT, encoding="utf-8"):
        p = json.loads(l)
        if p.get("status", "ACTIVE") != "ACTIVE" or len(p.get("options") or []) < 2:
            continue
        g = next((o for o in p["options"] if FELD_GROESSE.search(o["name"])), None)
        if not g:
            continue
        arten = [art(w)[0] for w in g["values"] if art(w)]
        if arten and any(zerlegen(w, a) for a in set(arten) for o in p["options"] if o is not g for w in o["values"]):
            yield p["id"].split("/")[-1]


def selbsttest():
    F = []; ok = lambda n, x: None if x else F.append(n)

    def P(*Zeilen, felder=("Farbe", "Grösse")):
        V = [{"id": str(k), "title": "", "sku": f"S{k}", "price": "1", "selectedOptions": [{"name": n, "value": w} for n, w in zip(felder, z)]} for k, z in enumerate(Zeilen)]
        return {"id": G + "1", "title": "T", "options": [{"id": n, "name": n, "optionValues": [{"name": w} for w in dict.fromkeys(z[k] for z in Zeilen)]} for k, n in enumerate(felder)], "variants": {"nodes": V}}
    werte = lambda p: [tuple(z[1].values()) for z in plan(p)[0]]
    ok("Zwischengrösse in cm", werte(P(("Blau", "14 cm"), ("Blau", "15 cm"), ("Blau-14.5 cm", "15 cm"), ("Rot-15.5 cm", "15 cm"))) == [("Blau", "14.5 cm"), ("Rot", "15.5 cm")])
    ok("Schuhgrössen-Paar", werte(P(("Pink Bunny", "28"), ("Pink Bunny", "29"), ("Pink Bunny, 34–35", "25"))) == [("Pink Bunny", "34–35")])
    ok("Buchstabengrösse", werte(P(("Rot", "M"), ("Blau", "S"), ("Rot S", "M"), ("Schwarz-XXXXL", "M"))) == [("Rot", "S"), ("Schwarz", "4XL")])
    ok("Monate", werte(P(("Grau", "0–3 Monate"), ("Grau", "3–6 Monate"), ("Rot, 6-9M", "0–3 Monate"))) == [("Rot", "6–9 Monate")])
    ok("Absatzhöhe neben Schuhgrösse bleibt", plan(P(("Weiss 3.5 cm", "35"), ("Schwarz 3.5 cm", "36"), ("Rot", "37"))) == ([], "nichts zu tun"))
    ok("Zusatz mit echten Grössen bleibt", plan(P(("Mesh, 8 cm", "40 cm"), ("Mesh, 8 cm", "42 cm"), ("Rot", "44 cm"))) == ([], "nichts zu tun"))
    ok("belegtes Ziel hält den ganzen Artikel an", plan(P(("Blau", "14 cm"), ("Blau-14 cm", "15 cm"), ("Rot-13 cm", "15 cm")))[1].startswith("Ziel belegt"))
    ok("zwei Umzüge auf dasselbe Ziel", plan(P(("Blau-14 cm", "15 cm"), ("Blau, 14cm", "15 cm"), ("Rot", "16 cm")))[1].startswith("Ziel belegt"))
    ok("ohne Grössenfeld", plan(P(("Blau-14 cm", "A"), felder=("Farbe", "Material")))[1] == "kein Farb- und Grössenfeld")
    ok("gemischtes Grössenfeld", plan(P(("Blau-14 cm", "Einheitsgrösse"), ("Rot", "gross"), ("Gelb", "15 cm")))[1] == "Grössenfeld ohne klare Art")
    ok("Code ohne Farbwort bleibt", plan(P(("A-14 cm", "15 cm"), ("Rot", "16 cm")))[1] == "nichts zu tun")
    ok("Artikelnummer ist keine Grösse", plan(P(("Karamell 41", "M"), ("Rot", "L"), ("Blau", "S")))[1] == "nichts zu tun")
    ok("Schreibweise des Ladens bleibt", werte(P(("Rot", "14 cm"), ("Gelb", "15 cm"), ("Blau-14cm", "15 cm"))) == [("Blau", "14 cm")])
    ok("drittes Feld bleibt", werte(P(("Blau", "14 cm", "Leder"), ("Rot", "15 cm", "Samt"), ("Blau-14.5 cm", "14 cm", "Samt"), felder=("Farbe", "Grösse", "Material"))) == [("Blau", "14.5 cm", "Samt")])
    ok("«Grösse» und «Gr.» fallen weg", werte(P(("Pink, Grösse 19", "22"), ("Blau-Gr. 50", "22"), ("Rot", "23"), ("Rot", "22"))) == [("Blau", "50"), ("Pink", "19")])
    ok("zerrissene Zahl", werte(P(("Bordeaux-23. 5 cm", "23 cm"), ("Rot", "24 cm"))) == [("Bordeaux", "23.5 cm")])
    ok("Set und Aufzählung bleiben", plan(P(("Set 25, Müllbeutel S und L", "S"), ("Set L", "S"), ("Beutel S und L", "S"), ("Rot", "M")))[1] == "nichts zu tun")
    ok("Grössenbereich über mehrere Nummern bleibt", plan(P(("Rosa, Grösse 21–25", "26"), ("Rot", "27")))[1] == "nichts zu tun")
    ok("Reihenfolge", sorted(["15 cm", "9 cm", "14.5 cm"], key=rang) == ["9 cm", "14.5 cm", "15 cm"] and sorted(["XL", "S", "XXS", "4XL"], key=rang) == ["XXS", "S", "XL", "4XL"] and sorted(["34–35", "Einheitsgrösse", "28"], key=rang) == ["28", "34–35", "Einheitsgrösse"])
    # Schreiben mit Attrappe
    p = P(("Blau", "14 cm"), ("Rot", "15 cm"), ("Blau-14.5 cm", "15 cm")); Zst = {"p": p}; log = []

    def gql(q, v):
        log.append((q[:30], v))
        if "optionValuesToAdd" in q:
            return {"productOptionUpdate": {"userErrors": []}}
        if "productVariantsBulkUpdate" in q:
            for x in v["v"]:
                next(n for n in Zst["p"]["variants"]["nodes"] if n["id"] == x["id"])["selectedOptions"] = [{"name": o["optionName"], "value": o["name"]} for o in x["optionValues"]]
            return {"productVariantsBulkUpdate": {"userErrors": []}}
        return {"product": {**Zst["p"], "variants": {**Zst["p"]["variants"], "pageInfo": {"hasNextPage": False, "endCursor": None}}}}
    z = [(a[0], a[1]) for a in plan(p)[0]]
    ok("schreibt neuen Wert und liest zurück", setzen(gql, json.loads(json.dumps(p)), z) is None and [x[1]["a"] for x in log if "a" in x[1]] == [[{"name": "14.5 cm"}]] and Zst["p"]["variants"]["nodes"][2]["selectedOptions"][1]["value"] == "14.5 cm")
    ok("Rücklesen erkennt Stillstand", setzen(lambda q, v: {"productOptionUpdate": {"userErrors": []}, "productVariantsBulkUpdate": {"userErrors": []}, "product": {**P(("Blau", "14 cm"), ("Rot", "15 cm"), ("Blau-14.5 cm", "15 cm")), "variants": {
        "pageInfo": {"hasNextPage": False, "endCursor": None}, **P(("Blau", "14 cm"), ("Rot", "15 cm"), ("Blau-14.5 cm", "15 cm"))["variants"]}}}, P(("Blau", "14 cm"), ("Rot", "15 cm"), ("Blau-14.5 cm", "15 cm")), z) == "Rücklesen weicht ab")
    print("PLATZHALTER Selbsttest:", "OK (21)" if not F else "FEHLER " + ", ".join(F)); return len(F)


def main():
    if "--selbsttest" in sys.argv:
        sys.exit(1 if selbsttest() else 0)
    from kaufwille_zeile import gql
    ids = [a for a in sys.argv[1:] if a.isdigit()]
    if "--zurueck" in sys.argv:
        for l in open(SICHER, encoding="utf-8"):
            s = json.loads(l)
            if s["id"].split("/")[-1] in ids:
                p = lesen(gql, s["id"].split("/")[-1]); print(s["titel"][:50], setzen(gql, p, [(k, v) for k, v in s["vorher"].items()]) or "ok")
        return
    if "--sortieren" in sys.argv:
        for i in ids:
            print(i, "sortiert" if sortieren(gql, i) else "⚠️ Reihenfolge offen", flush=True)
        return
    if not ids and (not os.path.exists(EXPORT) or time.time() - os.path.getmtime(EXPORT) > 60 * 3600):
        print("PLATZHALTER: ⚠️ kein frischer Export"); sys.exit(2)
    scharf = os.environ.get("SCHARF") == "1"; n = {"umgehängt": 0, "Halt": 0, "Fehler": 0}
    for i in ids or list(kandidaten()):
        p = lesen(gql, i)
        if not p or p["status"] != "ACTIVE":
            continue
        a, grund = plan(p)
        if not a:
            if grund.startswith("Ziel belegt"):
                n["Halt"] += 1; print(f"  ⛔ {i} {p['title'][:46]} | {grund}")
            continue
        r = "Probe"
        if scharf:
            with open(SICHER, "a", encoding="utf-8") as fh:
                S = {v["id"]: {o["name"]: o["value"] for o in v["selectedOptions"]} for v in p["variants"]["nodes"]}
                fh.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "id": p["id"], "titel": p["title"], "vorher": {x[0]: S[x[0]] for x in a}}, ensure_ascii=False) + "\n")
            f = setzen(gql, p, [(x[0], x[1]) for x in a]); r = f or "ok"
            if not f:
                sortieren(gql, i)
            n["Fehler"] += bool(f)
        n["umgehängt"] += 1
        print(f"  {i} {p['title'][:46]} | {len(a)} Ausführungen: " + "; ".join(f"{x[2]} / {x[3]} → {' / '.join(x[1].values())}" for x in a[:4]) + f" [{r}]", flush=True)
    print(f"FERTIG {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}: PLATZHALTER {'⚠️ ' if n['Fehler'] else ''}" + " · ".join(f"{v} {k}" for k, v in n.items())); sys.exit(1 if n["Fehler"] else 0)


if __name__ == "__main__":
    main()
