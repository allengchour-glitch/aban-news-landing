#!/usr/bin/env python3
"""top_seiten_1712.py — Landeseite M22-Drohne an das Kaufbare angleichen (17.12.2026, Bericht dropship/TOP-SEITEN-OHNE-WARENKORB-1712.md).

Befund: 5 Sitzungen (direkt, Handy), 0 Warenkörbe. Die drei 4K-Varianten (ab CHF 54.90) hat CJ gestrichen
(cj_varianten_wache: DENY, nicht kaufbar). Titel, SEO, erster Absatz, Liste und Hauptbild warben weiter mit «4K oder 6K»
und der Handy-Fernbedienung der 4K-Version; kaufbar ist nur 6K mit Bildschirm-Fernbedienung ab CHF 89.90.
Änderung: Titel, SEO-Titel/-Beschreibung, erster Absatz + 2 Listenpunkte, Bildreihenfolge (Bildschirm-Fernbedienung
zuerst), Alt-Texte. NICHT: Preise, Varianten, Handle, Faktenblock, Drohnen-Hinweis. FR gibt es nicht.

  python3 automation/top_seiten_1712.py            # Trockenlauf (Plan zeigen)
  python3 automation/top_seiten_1712.py --scharf   # Sicherung dropship/_top_seiten_vor_1712.jsonl, schreiben, rücklesen
  python3 automation/top_seiten_1712.py --zurueck [--scharf]
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaufwille_zeile import gql

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SICHERUNG = os.path.join(REPO, "dropship", "_top_seiten_vor_1712.jsonl")
HANDLE = "m22-fernbedienung-mit-45-zoll-bildschirm-und-b-608100"
TITEL = "M22 Drohne mit 6K-Kamera, bürstenlosem Motor und 4.5-Zoll-Bildschirm-Fernbedienung"
SEO_T = "M22 Drohne 6K mit Bildschirm-Fernbedienung | LuxeStyle CH"
SEO_D = ("Faltdrohne M22 mit bürstenlosem Motor, Optical-Flow-Schwebefunktion und Hinderniserkennung: 6K-Kamera, "
         "Fernbedienung mit 4.5-Zoll-Bildschirm, 1 bis 3 Akkus.")
ALT_P = ("<p>Die Faltdrohne M22 mit bürstenlosem Motor ist für Luftaufnahmen gedacht. Es gibt sie als 4K-Version mit normaler "
         "Fernbedienung oder als 6K-Version mit einer Fernbedienung mit 4.5-Zoll-Bildschirm, jeweils mit 1, 2 oder 3 Akkus. "
         "Der bürstenlose Motor sorgt für hohe Effizienz und Langlebigkeit.</p>")
NEU_P = ("<p>Die Faltdrohne M22 mit bürstenlosem Motor ist für Luftaufnahmen gedacht. Lieferbar ist die 6K-Version mit einer "
         "Fernbedienung mit eingebautem 4.5-Zoll-Bildschirm, wahlweise mit 1, 2 oder 3 Akkus. Die 4K-Version mit normaler "
         "Fernbedienung (Handy-Halterung) führt der Lieferant nicht mehr. Lieferung in 10–20 Werktagen, 30 Tage Rückgabe.</p>")
ERSATZ = [(ALT_P, NEU_P),
          ("<li>Verfügbar in 4K- und 6K-Versionen mit Fernbedienung mit oder ohne Bildschirm</li>",
           "<li>Fernbedienung mit eingebautem 4.5-Zoll-Bildschirm</li>"),
          ("<li>HD-Aufnahmen für beeindruckende Luftaufnahmen</li>", "<li>Kamera: 6K laut Lieferant</li>")]
# Bildreihenfolge (Index in der Medienliste vom 17.12., gesichtet am Kontaktbogen): 5 = 4.5-Zoll-Fernbedienung,
# 7 = Dreifach-Kamera, 14/15/16 = Lieferumfang 6K mit 1/2/3 Akkus; 0/1/10 = 4K mit Handy-Halterung → nach hinten.
VORNE = [5, 7, 14, 15, 16]
HINTEN_4K = {0, 1, 10}
ALT = {5: "M22 Drohne: Fernbedienung mit 4.5-Zoll-Bildschirm (6K-Version)",
       7: "M22 Drohne mit Dreifach-Kamera und Hinderniserkennung",
       14: "M22 Drohne 6K, Lieferumfang mit 1 Akku", 15: "M22 Drohne 6K, Lieferumfang mit 2 Akkus",
       16: "M22 Drohne 6K, Lieferumfang mit 3 Akkus"}
ALT_4K = "M22 Drohne, frühere 4K-Version mit Handy-Fernbedienung (nicht mehr lieferbar)"

Q = '''query($h:String!){productByHandle(handle:$h){id title descriptionHtml seo{title description}
 media(first:40){nodes{id alt}} variants(first:10){nodes{title price availableForSale}}}}'''


def lies():
    return gql(Q, {"h": HANDLE})["productByHandle"]


def plan(p):
    body = p["descriptionHtml"]
    for a, n in ERSATZ:
        if n in body: continue
        if body.count(a) != 1: raise SystemExit(f"Anker fehlt/mehrfach: {a[:60]}")
        body = body.replace(a, n)
    m = [x["id"] for x in p["media"]["nodes"]]
    if len(m) != 17: raise SystemExit(f"Medienzahl {len(m)} ≠ 17 — Plan neu sichten")
    reihe = [m[i] for i in VORNE] + [m[i] for i in range(17) if i not in VORNE and i not in HINTEN_4K] + [m[i] for i in sorted(HINTEN_4K)]
    alts = {}
    for i, mid in enumerate(m):
        if i in ALT: alts[mid] = ALT[i]
        elif i in HINTEN_4K: alts[mid] = ALT_4K
        else: alts[mid] = f"M22 Drohne, Lieferumfang (Bild {i + 1})"
    return body, reihe, alts


def pruefen(p):
    body = p["descriptionHtml"]
    f = []
    if p["title"] != TITEL: f.append("Titel")
    if p["seo"]["title"] != SEO_T or p["seo"]["description"] != SEO_D: f.append("SEO")
    if NEU_P not in body or "4K- und 6K-Versionen" in body: f.append("Text")
    if re.search(r"\b4K\b", p["title"] + p["seo"]["title"] + p["seo"]["description"]): f.append("4K in Titel/SEO")
    m = p["media"]["nodes"]
    if not m or "4.5-Zoll-Bildschirm" not in (m[0]["alt"] or ""): f.append("Hauptbild")
    if any(x["alt"] and ("4K- oder 6K" in x["alt"]) for x in m): f.append("alte Alt-Texte")
    if "ß" in body: f.append("ß")
    kauf = [float(v["price"]) for v in p["variants"]["nodes"] if v["availableForSale"]]
    if not kauf or min(kauf) < 89.9: f.append("Kaufbarkeit geändert? (Plan setzt 6K ab 89.90 voraus)")
    return f


def schreiben(p, titel, seo_t, seo_d, body, reihe, alts):
    r = gql('mutation($i:ProductUpdateInput!){productUpdate(product:$i){userErrors{message}}}',
            {"i": {"id": p["id"], "title": titel, "descriptionHtml": body, "seo": {"title": seo_t, "description": seo_d}}})
    e = r["productUpdate"]["userErrors"]
    if e: raise SystemExit(f"productUpdate: {e}")
    r = gql('mutation($p:ID!,$m:[UpdateMediaInput!]!){productUpdateMedia(productId:$p,media:$m){mediaUserErrors{message}}}',
            {"p": p["id"], "m": [{"id": k, "alt": v} for k, v in alts.items()]})
    if r["productUpdateMedia"]["mediaUserErrors"]: raise SystemExit(f"Alt: {r['productUpdateMedia']['mediaUserErrors']}")
    r = gql('mutation($id:ID!,$mv:[MoveInput!]!){productReorderMedia(id:$id,moves:$mv){mediaUserErrors{message}}}',
            {"id": p["id"], "mv": [{"id": mid, "newPosition": str(i)} for i, mid in enumerate(reihe)]})
    if r["productReorderMedia"]["mediaUserErrors"]: raise SystemExit(f"Reihenfolge: {r['productReorderMedia']['mediaUserErrors']}")


def main(a):
    scharf = "--scharf" in a
    p = lies()
    if "--zurueck" in a:
        alt = json.loads(open(SICHERUNG).readline())
        print("Rückweg auf Stand", alt["zeit"], "(Trockenlauf)" if not scharf else "")
        if scharf:
            schreiben(p, alt["title"], alt["seo"]["title"], alt["seo"]["description"], alt["descriptionHtml"],
                      [x["id"] for x in alt["media"]], {x["id"]: x["alt"] for x in alt["media"]})
            print("zurückgesetzt")
        return 0
    body, reihe, alts = plan(p)
    print("Titel:", p["title"], "→", TITEL)
    print("SEO:", p["seo"]["title"], "→", SEO_T)
    print("Hauptbild neu:", alts[reihe[0]])
    print("Text-Ersatz:", sum(1 for a_, n in ERSATZ if a_ in p["descriptionHtml"]), "von", len(ERSATZ))
    if not scharf:
        print("TROCKENLAUF — nichts geschrieben"); return 0
    import time
    with open(SICHERUNG, "a") as s:
        s.write(json.dumps({"zeit": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "handle": HANDLE, "title": p["title"],
                            "seo": p["seo"], "descriptionHtml": p["descriptionHtml"], "media": p["media"]["nodes"]}, ensure_ascii=False) + "\n")
    schreiben(p, TITEL, SEO_T, SEO_D, body, reihe, alts)
    import time as _t; _t.sleep(4)
    f = pruefen(lies())
    print("Rücklesen:", "✅ ok" if not f else f"❌ {f}")
    return 0 if not f else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
