#!/usr/bin/env python3
"""ab_preis_texte_1712.py — Produkte mit gestrichener günstiger Variante an das Kaufbare angleichen (17.12.2026,
Bericht dropship/TOP-SEITEN-OHNE-WARENKORB-1712.md, Abschnitt «Gestrichene Varianten shopweit»; Muster top_seiten_1712.py).

Grundlage: Voll-Export aktiver Produkte 17.12. (64'671): 14 Produkte, bei denen die günstigste kaufbare Variante > 20 % über
der günstigsten überhaupt liegt. M22 ist schon erledigt (top_seiten_1712.py). Von den übrigen 13 werben 7 in Titel, Text,
Faktenblock oder Hauptbild mit gestrichenen Ausführungen; 6 nicht (Text nennt keine Variante, Hauptbild passt) → unberührt.
Änderung je Produkt nur an Ankern, die genau 1× vorkommen (fail-closed). NICHT: Preise, Varianten, Handle, SEO-Beschreibung.

  python3 automation/ab_preis_texte_1712.py            # Trockenlauf
  python3 automation/ab_preis_texte_1712.py --scharf   # Sicherung dropship/_ab_preis_texte_vor_1712.jsonl, schreiben, rücklesen
  python3 automation/ab_preis_texte_1712.py --zurueck [--scharf]
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaufwille_zeile import gql

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SICHERUNG = os.path.join(REPO, "dropship", "_ab_preis_texte_vor_1712.jsonl")

# handle → {titel, ersatz[(alt, neu)], vorne[Medien-Index vom 17.12.], hinten[Medien-Index]}; Bildindizes am Kontaktbogen gesichtet
PLAN = {
    "deformierbare-led-garagenleuchte-60w-7122ff": {
        "titel": "Deformierbare LED-Garagenleuchte · 2er- oder 3er-Pack",
        "ersatz": [
            ("Zur Auswahl stehen Weiss mit 6000 K, Warm mit 3000 K, Silber und Blau, mit oder ohne Sensor, mit 60 oder 80 W und als "
             "Einzelleuchte, Zweier- oder Dreierpack.",
             "Lieferbar ist derzeit die weisse 60-W-Ausführung (6000 K) im Zweier- oder Dreierpack, wahlweise mit Sensor. Warm, "
             "Silber, Blau, 80 W und die Einzelleuchte führt der Lieferant nicht mehr."),
            ("<h4>Lieferumfang</h4>\n<ul><li>1 Leuchte</li></ul>",
             "<h4>Lieferumfang</h4>\n<ul><li>2 oder 3 Leuchten (je nach Auswahl)</li></ul>"),
        ]},
    "fitness-yogamatte-10mm-93a2aa": {
        "ersatz": [
            ("Dank der Standardgrösse von 61 x 183 cm hast du ausreichend Platz", "Mit 185 × 80 cm hast du ausreichend Platz"),
            ("Die Matte ist in schlichtem Grau oder elegantem Schwarz erhältlich und fügt sich nahtlos in jede Trainingsumgebung ein.",
             "Lieferbar ist derzeit die schwarze Ausführung (Set) in 185 × 80 cm; die Matten in 183 × 61 cm (Grau, Schwarz) führt "
             "der Lieferant nicht mehr."),
            ("<li>Praktische Grösse von 61 x 183 cm</li>", "<li>Grösse: 185 × 80 cm</li>"),
            ("<li>Verfügbar in den Farben Grau und Schwarz</li>", "<li>Farbe: Schwarz</li>"),
        ],
        "vorne": [5]},   # 0 = graue 183er-Matte (gestrichen), 5 = schwarze 185 × 80
    "automatischer-seifenspender-1adb26": {
        "titel": "Automatischer Seifenspender · 3er- oder 4er-Set",
        "ersatz": [
            ("und anderen oeffentlichen Bereichen.</p>",
             "und anderen öffentlichen Bereichen. Lieferbar ist er derzeit im Set mit 3 oder 4 Spendern in Schwarz; den "
             "Einzelspender und die blaue Ausführung führt der Lieferant nicht mehr.</p>"),
        ]},
    "babysitz-toilettenstuhl-3e78df": {
        "titel": "Babysitz Toilettenstuhl · 10 Stück",
        "ersatz": [
            ("Verfügbar in den Farben Rosa, Himmelblau und Grün.</p>",
             "Lieferbar ist derzeit das 10er-Pack in Grün oder Blau; Einzelstücke, Rosa sowie die 5er- und 20er-Packs führt der "
             "Lieferant nicht mehr.</p>"),
            ("<li>Farben: Rosa, Himmelblau, Grün</li>", "<li>Lieferbar: 10er-Pack in Grün oder Blau</li>"),
        ],
        "vorne": [1, 5]},  # 0 = Rosa (gestrichen), 1 = «10pcs» Blau, 5 = «10pcs» Grün
    "hundebett-warmer-schlafsack-7087d5": {
        "ersatz": [
            ("<li>Verfügbar in zwei Grössen (S: 42x42x30cm, M: 52x52x32cm)</li>",
             "<li>Grösse M: 52 × 52 × 32 cm (Grösse S führt der Lieferant derzeit nicht)</li>"),
        ]},
    "chivo-kw10pro-smartwatch-fur-damen-ea75ea": {
        "ersatz": [],
        "vorne": [1], "hinten": [0]},  # 0 = USB-Kabel (gestrichenes Zubehör) als Hauptbild → nach hinten
    "multifunktionaler-gemuseschneider-7-in-1-8a8371": {
        "titel": "Multifunktionaler Gemüseschneider 7-in-1 · 2 Stück",
        "ersatz": [
            ("stilvolles Design.</p>",
             "stilvolles Design. Lieferbar ist derzeit nur das Zweierpack in Schwarz; Einzelgeräte und die übrigen Farben führt "
             "der Lieferant nicht mehr.</p>"),
        ]},
}

Q = '''query($h:String!){productByHandle(handle:$h){id handle title descriptionHtml seo{title description}
 media(first:40){nodes{id alt}} variants(first:30){nodes{title price availableForSale}}}}'''


def lies(h):
    return gql(Q, {"h": h})["productByHandle"]


def plan(p, pl):
    body = p["descriptionHtml"]
    for a, n in pl["ersatz"]:
        if n in body: continue
        if body.count(a) != 1: raise SystemExit(f"{p['handle']}: Anker fehlt/mehrfach: {a[:60]}")
        body = body.replace(a, n)
    m = [x["id"] for x in p["media"]["nodes"]]
    vorne, hinten = pl.get("vorne", []), pl.get("hinten", [])
    reihe = None
    if vorne or hinten:
        if max(vorne + hinten) >= len(m): raise SystemExit(f"{p['handle']}: Medienzahl {len(m)} passt nicht zum Plan")
        reihe = [m[i] for i in vorne] + [m[i] for i in range(len(m)) if i not in vorne and i not in hinten] + [m[i] for i in hinten]
    titel = pl.get("titel") or p["title"]
    seo_t = p["seo"]["title"]
    if pl.get("titel") and seo_t and seo_t.strip() == f"{p['title']} | LuxeStyle CH":
        seo_t = f"{titel} | LuxeStyle CH"
    return titel, seo_t, body, reihe


def schreiben(p, titel, seo_t, body, reihe):
    inp = {"id": p["id"], "title": titel, "descriptionHtml": body, "seo": {"title": seo_t, "description": p["seo"]["description"]}}
    r = gql('mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{field message}}}', {"p": inp})
    if r["productUpdate"]["userErrors"]: raise SystemExit(f"{p['handle']}: {r['productUpdate']['userErrors']}")
    if reihe and reihe != [x["id"] for x in p["media"]["nodes"]]:
        moves = [{"id": mid, "newPosition": str(i)} for i, mid in enumerate(reihe)]
        r = gql('mutation($id:ID!,$m:[MoveInput!]!){productReorderMedia(id:$id,moves:$m){userErrors{field message}}}', {"id": p["id"], "m": moves})
        if r["productReorderMedia"]["userErrors"]: raise SystemExit(f"{p['handle']} Medien: {r['productReorderMedia']['userErrors']}")


def pruefen(p, pl, reihe):
    f = []
    if pl.get("titel") and p["title"] != pl["titel"]: f.append("Titel")
    for a, n in pl["ersatz"]:
        if n not in p["descriptionHtml"] or (a not in n and a in p["descriptionHtml"]): f.append(f"Text:{a[:25]}")
    if reihe and [x["id"] for x in p["media"]["nodes"]][:len(pl.get("vorne", []))] != reihe[:len(pl.get("vorne", []))]: f.append("Bildreihe")
    if "ß" in p["title"] + p["descriptionHtml"]: f.append("ß")
    return f


def main():
    scharf, zur = "--scharf" in sys.argv, "--zurueck" in sys.argv
    if zur:
        alt = [json.loads(l) for l in open(SICHERUNG)]
        for a in alt:
            print("zurück:", a["handle"], a["title"])
            if scharf:
                p = lies(a["handle"])
                schreiben(p, a["title"], a["seo"]["title"], a["descriptionHtml"], [x["id"] for x in a["media"]["nodes"]])
        return
    vorher = []
    for h, pl in PLAN.items():
        p = lies(h)
        titel, seo_t, body, reihe = plan(p, pl)
        kauf = sorted(float(v["price"]) for v in p["variants"]["nodes"] if v["availableForSale"])
        print(f"{h}: kaufbar ab {kauf[0] if kauf else '-'} · Titel {'→ ' + titel if titel != p['title'] else '='} · "
              f"Text {len(p['descriptionHtml'])}→{len(body)} · Bilder {'neu' if reihe else '='}")
        vorher.append((p, pl, titel, seo_t, body, reihe))
    if not scharf:
        print("TROCKEN — --scharf schreibt"); return
    with open(SICHERUNG, "a") as fh:
        for p, *_ in vorher: fh.write(json.dumps(p, ensure_ascii=False) + "\n")
    fehler = 0
    for p, pl, titel, seo_t, body, reihe in vorher:
        if titel == p["title"] and body == p["descriptionHtml"] and not reihe: continue
        schreiben(p, titel, seo_t, body, reihe)
        f = pruefen(lies(p["handle"]), pl, reihe)
        print(("  ✅ " if not f else "  ⚠️ ") + p["handle"] + (" " + ",".join(f) if f else ""))
        fehler += bool(f)
    print("RÜCKGELESEN", "ok" if not fehler else f"{fehler} mit Befund")


if __name__ == "__main__":
    main()
