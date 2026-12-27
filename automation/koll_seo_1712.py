#!/usr/bin/env python3
"""koll_seo_1712.py — Kollektionen auf Google-Seite 2/3 («knapp verpasst») nachschärfen (17.12.2026).

ANLASS: Search Console 28 T (16.11.–13.12.2026, OpenSEO), nur DE-/collections/: 10 Seiten mit ≥ 50 Impressionen und
Position 11–40, alle ohne Klick oder fast. Bericht: dropship/KOLL-SEO-1712.md. Nachmessung 06.01.2027.

BEWUSST NICHT ANGEFASST (siehe Bericht): herren-jacken-kapuze, vorratsdosen, glaetteisen-locken-foehn, personalisierte-armbaender
(Batch 4 von elektronik_seo_0512.py am 05.12., Messung 19.12. läuft), weihnachtspyjama-familie (anlass_lieferzeit_wache.py),
silberketten (nur 2 aktive Produkte, kein Silber-Material belegt). Keine Kollektion aus dem Zufallsversuch 1207 (behandelt/Kontrolle)
— das Skript prüft das gegen dropship/kollektionstexte-1207/zuteilung.json und bricht sonst ab.

WAS ES TUT je Kollektion im PLAN:
  - SEO-Titel (≤ 60) und SEO-Meta (≤ 155, mit «ab CHF x» = kleinster Einstiegspreis der AKTIVEN, im Onlineshop sichtbaren Mitglieder)
  - Einleitung oben im markierten Block <!--lx-koll-seo-1712-->…<!--/lx-koll-seo-1712--> (ersetzt optional einen alten Kopf-Absatz)
  - optional feste Satz-Ersetzungen im bestehenden Text (nur wenn der Alt-Satz genau einmal vorkommt)
  Schutzblöcke (ls-verwandt, Häufige Fragen, gd2, Lieferzeit-Zeile) bleiben Byte für Byte.

AUFRUF
  python3 automation/koll_seo_1712.py                 # Trockenlauf (zeigt Titel/Meta/Einleitung)
  SCHARF=1 python3 automation/koll_seo_1712.py        # schreibt, liest zurück, Sicherung vorher (dropship/_koll_seo_vor_1712.jsonl)
  python3 automation/koll_seo_1712.py --wache         # nur lesen: Block da, Preis stimmt; FIX=1 zieht «ab CHF» nach (Block + Meta)
  SCHARF=1 python3 automation/koll_seo_1712.py --zurueck   # Altwerte aus der Sicherung zurück
  python3 automation/koll_seo_1712.py --selbsttest    # ohne Netz: Längen, Hausregeln
"""
import json, os, re, sys
from datetime import datetime, timezone

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
SICHERUNG = os.path.join(REPO, "dropship", "_koll_seo_vor_1712.jsonl")
ZUTEILUNG = os.path.join(REPO, "dropship", "kollektionstexte-1207", "zuteilung.json")
MA, ME = "<!--lx-koll-seo-1712-->", "<!--/lx-koll-seo-1712-->"
VERSAND = ("Der Versand in die Schweiz kostet CHF 4.90, ab CHF 50 Bestellwert nach Abzug von Rabatten ist er gratis; im Direktversand "
           "rechnest du mit 10–20 Werktagen, das voraussichtliche Lieferdatum steht auf jeder Produktseite.")
META_VERSAND = "Versand CH CHF 4.90, ab CHF 50 gratis."

PLAN = {
    "damen-kleider-blumen": {
        "titel": "Blumenkleider Damen: Midi, Maxi & A-Linie | LuxeStyle CH",
        "meta": "Blumenkleider für Damen ab CHF {ab}: Midi-, Maxi- und Minikleider mit Blumenmuster, darunter A-Linien-Kleider. " + META_VERSAND,
        "intro": ("<p><strong>Blumenkleider für Damen ab CHF {ab}.</strong> Hier findest du Midi-, Maxi- und Minikleider mit Blumenmuster, "
                  "darunter A-Linien-Kleider, ärmellose Modelle und Kleider mit Puffärmeln. " + VERSAND + "</p>"
                  "<h2>Blumenkleid wählen: Länge, Schnitt und Ärmel</h2><ul>"
                  "<li><strong>Länge:</strong> Minikleider enden über dem Knie, Midikleider reichen bis über die Wade, Maxikleider bis zum Knöchel.</li>"
                  "<li><strong>Schnitt:</strong> A-Linien-Kleider fallen ab der Taille weiter aus und kaschieren die Hüfte, eng geschnittene Kleider betonen die Figur.</li>"
                  "<li><strong>Ärmel:</strong> Ärmellose Modelle und Puffärmel passen zu warmen Tagen, mit Langarm oder Strickjacke trägst du ein Blumenkleid auch in der Übergangszeit.</li>"
                  "<li><strong>Grösse:</strong> Vergleiche Brust-, Taillen- und Hüftumfang mit den Massen auf der Produktseite, soweit der Lieferant sie nennt.</li>"
                  "</ul>"),
        "ersetze_kopf": "<p>Blumenkleider aus unserer Auswahl «Kleider» für Damen.</p>",
    },
    "freizeit-sportrucksaecke": {
        "titel": "Sportrucksäcke & Freizeitrucksäcke kaufen | LuxeStyle CH",
        "meta": "Sportrucksäcke und Freizeitrucksäcke ab CHF {ab}: für Training und Ballsport, Tages- und College-Rucksäcke. " + META_VERSAND,
        "intro": ("<p><strong>Sportrucksäcke und Freizeitrucksäcke ab CHF {ab}.</strong> Für Training, Tennis, Badminton oder Fussball gibt es "
                  "Sportrucksäcke, einige mit getrenntem Fach für nasse Kleidung; für den Alltag Tages-, College- und Canvas-Rucksäcke. " + VERSAND + "</p>"),
    },
    "personalisierte-ketten": {
        "titel": "Personalisierte Ketten mit Buchstaben | LuxeStyle CH",
        "meta": "Personalisierte Ketten mit Buchstaben-Anhänger ab CHF {ab}, bei mehreren Modellen wählst du den Buchstaben selbst. " + META_VERSAND,
        "intro": ("<p><strong>Personalisierte Ketten mit Buchstaben-Anhänger ab CHF {ab}.</strong> Bei mehreren Modellen wählst du deinen "
                  "Anfangsbuchstaben in der Auswahl auf der Produktseite, bei anderen ist der Anhänger fest vorgegeben. " + VERSAND + "</p>"),
        "saetze": [("Rund die Hälfte der Modelle trägt einen Buchstaben-Anhänger, einige ein Herz. Dazu kommen Modelle, die der Artikel als "
                    "Namens-, Gravur- oder Geburtsstein-Kette bezeichnet. ", "")],
    },
    "rucksaecke": {
        "titel": "Rucksäcke kaufen: Business, Laptop & Reise | LuxeStyle CH",
        "meta": "Rucksäcke ab CHF {ab}: Business- und Laptop-Rucksäcke, Reise-, Outdoor- und Schulrucksäcke. " + META_VERSAND,
        "intro": ("<p><strong>Rucksäcke ab CHF {ab}</strong> für Büro, Reise und Freizeit: Business- und Laptop-Rucksäcke, Reise- und "
                  "Outdoor-Rucksäcke, Schulrucksäcke und Modelle aus Leder oder Canvas. Ob ein Laptopfach, ein USB-Anschluss oder ein "
                  "wasserabweisender Stoff dabei ist, steht beim jeweiligen Artikel. " + VERSAND + "</p>"),
        "ersetze_kopf": ("<p>Entdecke deinen neuen Lieblingsrucksack! Ob casual für den Alltag, klassisch fürs Büro oder praktisch für die Reise "
                         "— hier findest du dein Modell in vielen Farben und Grössen.</p>"),
    },
}

# 27.12.2026: personalisierte-ketten — Text und Meta der Live-Fassung vom 27.12. (sonst setzt FIX=1 die alte Vorlage wieder ein), Lieferzeit vorn.
sys.path.insert(0, HIER)
from chatgpt_landeseiten_2712 import KETTEN as _KETTEN  # noqa: E402
PLAN["personalisierte-ketten"].update({"titel": _KETTEN["titel"], "meta": _KETTEN["meta"], "intro": _KETTEN["de"], "saetze": []})

VERBOTEN = re.compile(r"ß|!|\b(beste[nr]?|perfekte?n?|top|günstigste|hochwertig\w*|premium|garantiert|blitz\w*|schnell\w*)\b", re.I)


def chf(x):
    return f"{x:.2f}"


def soll(h, ab):
    p = PLAN[h]
    return {"titel": p["titel"], "meta": p["meta"].format(ab=chf(ab)), "intro": MA + p["intro"].format(ab=chf(ab)) + ME}


def neues_html(h, alt, ab):
    p, s = PLAN[h], soll(h, ab)
    html = alt or ""
    html = re.sub(re.escape(MA) + r".*?" + re.escape(ME), "", html, flags=re.S)
    if p.get("ersetze_kopf") and html.count(p["ersetze_kopf"]) == 1:
        html = html.replace(p["ersetze_kopf"], "", 1)
    for a, n in p.get("saetze", []):
        if html.count(a) == 1:
            html = html.replace(a, n, 1)
    return s["intro"] + html


def selbsttest():
    fehler = 0
    for h in PLAN:
        s = soll(h, 14.9)
        for name, t, grenze in (("titel", s["titel"], 60), ("meta", s["meta"], 155)):
            if len(t) > grenze:
                print(f"FEHLER {h} {name} {len(t)} > {grenze}"); fehler += 1
        for name, t in (("titel", s["titel"]), ("meta", s["meta"]), ("intro", re.sub("<[^>]+>", " ", s["intro"]))):
            m = VERBOTEN.search(t)
            if m:
                print(f"FEHLER {h} {name} verbotenes Wort «{m.group(0)}»"); fehler += 1
        if "CHF 4.90" not in s["intro"] or "CHF 50" not in s["intro"] or "10–20 Werktag" not in s["intro"]:
            print(f"FEHLER {h} Versand/Lieferzeit fehlt"); fehler += 1
        # Schutzblöcke bleiben
        alt = "<p>x</p><!-- ls-verwandt --><p>v</p><!-- /ls-verwandt --><h2>Häufige Fragen</h2><p>f</p>"
        n = neues_html(h, alt, 14.9)
        if not n.endswith(alt) or n.count(MA) != 1:
            print(f"FEHLER {h} Schutzblock/Block"); fehler += 1
        if neues_html(h, n, 15.9).count(MA) != 1:
            print(f"FEHLER {h} Block doppelt nach zweitem Lauf"); fehler += 1
    z = json.load(open(ZUTEILUNG, encoding="utf-8"))
    for h in PLAN:
        if h in z["behandelt"] or h in z["kontrolle"]:
            print(f"FEHLER {h} gehört zum Zufallsversuch 1207"); fehler += 1
    print(f"SELBSTTEST: {'grün' if not fehler else str(fehler) + ' Fehler'} ({len(PLAN)} Kollektionen)")
    return 1 if fehler else 0


def lesen(gql, h):
    c = gql('query($h:String!){collectionByHandle(handle:$h){id handle descriptionHtml seo{title description}}}', {"h": h})["collectionByHandle"]
    preise, cur = [], None
    while True:
        d = gql('''query($h:String!,$c:String){collectionByHandle(handle:$h){products(first:250,after:$c){pageInfo{hasNextPage endCursor}
                 nodes{status onlineStoreUrl priceRangeV2{minVariantPrice{amount}}}}}}''', {"h": h, "c": cur})["collectionByHandle"]["products"]
        preise += [float(x["priceRangeV2"]["minVariantPrice"]["amount"]) for x in d["nodes"] if x["status"] == "ACTIVE" and x["onlineStoreUrl"]]
        if not d["pageInfo"]["hasNextPage"]:
            break
        cur = d["pageInfo"]["endCursor"]
    c["ab"] = min(preise) if preise else None
    c["aktiv"] = len(preise)
    return c


def norm(s):
    """Shopify setzt Zeilenumbrüche zwischen Block-Tags — Vergleich ohne Leerraum zwischen Tags."""
    return re.sub(r">\s+<", "><", re.sub(r"\s+", " ", s or "")).strip()


M = ('mutation($i:CollectionInput!){collectionUpdate(input:$i){collection{id descriptionHtml seo{title description}} userErrors{field message}}}')


def schreiben(gql, c, html, titel, meta):
    r = gql(M, {"i": {"id": c["id"], "descriptionHtml": html, "seo": {"title": titel, "description": meta}}})["collectionUpdate"]
    if r["userErrors"]:
        return f"userErrors {r['userErrors']}"
    b = lesen(gql, c["handle"])
    if norm(b["descriptionHtml"]) != norm(html) or b["seo"]["title"] != titel or b["seo"]["description"] != meta:
        return "Rücklesen weicht ab"
    return ""


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    print("START " + datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), flush=True)
    if "--zurueck" in sys.argv:
        alt = {}
        for z in open(SICHERUNG, encoding="utf-8"):
            e = json.loads(z)
            alt.setdefault(e["handle"], e)  # erster Eintrag = echter Altwert
        for h, e in alt.items():
            print(f"{h}: zurück auf «{e['seo']['title']}»")
            if scharf:
                c = lesen(gql, h)
                f = schreiben(gql, c, e["descriptionHtml"], e["seo"]["title"] or "", e["seo"]["description"] or "")
                print("  " + (f or "ok (zurückgelesen)"))
        return 0
    if "--wache" in sys.argv:
        fix = os.environ.get("FIX") == "1"
        befunde = 0
        for h in PLAN:
            c = lesen(gql, h)
            if c["ab"] is None:
                print(f"⚠️ {h}: keine aktiven Produkte"); befunde += 1; continue
            s = soll(h, c["ab"])
            html = c["descriptionHtml"] or ""
            ist = re.search(re.escape(MA) + r".*?" + re.escape(ME), html, flags=re.S)
            ok_block = bool(ist) and norm(ist.group(0)) == norm(s["intro"]) and html.count(MA) == 1
            ok_seo = c["seo"]["title"] == s["titel"] and c["seo"]["description"] == s["meta"]
            if ok_block and ok_seo:
                print(f"{h}: ok (ab CHF {chf(c['ab'])}, {c['aktiv']} aktiv)"); continue
            befunde += 1
            print(f"⚠️ {h}: Block {'ok' if ok_block else 'abweichend'}, SEO {'ok' if ok_seo else 'abweichend'} (ab CHF {chf(c['ab'])})")
            if fix and ist:  # nur nachziehen, wenn unser Block noch steht (nie gegen eine fremde Änderung schreiben)
                f = schreiben(gql, c, neues_html(h, html, c["ab"]), s["titel"], s["meta"])
                print("  nachgezogen " + (f or "ok"))
        print(f"KOLL-SEO-1712: {len(PLAN)} geprüft · {befunde} Befunde" + (" (FIX)" if fix else ""))
        print("FERTIG")
        return 0
    if selbsttest():
        return 1
    n = 0
    for h in PLAN:
        c = lesen(gql, h)
        if c["ab"] is None:
            print(f"{h}: keine aktiven Produkte — übersprungen"); continue
        s = soll(h, c["ab"])
        html = neues_html(h, c["descriptionHtml"], c["ab"])
        print(f"\n== {h} ({c['aktiv']} aktiv, ab CHF {chf(c['ab'])})")
        print(f"  Titel alt «{c['seo']['title']}» → neu «{s['titel']}» ({len(s['titel'])})")
        print(f"  Meta  alt «{c['seo']['description']}»\n        neu «{s['meta']}» ({len(s['meta'])})")
        print(f"  Text  {len(c['descriptionHtml'] or '')} → {len(html)} Zeichen")
        if not scharf:
            continue
        with open(SICHERUNG, "a", encoding="utf-8") as f:
            f.write(json.dumps({"zeit": datetime.now(timezone.utc).isoformat(timespec="seconds"), "handle": h, "id": c["id"],
                                "descriptionHtml": c["descriptionHtml"], "seo": c["seo"]}, ensure_ascii=False) + "\n")
        fehler = schreiben(gql, c, html, s["titel"], s["meta"])
        print("  " + (f"FEHLER {fehler}" if fehler else "geschrieben + zurückgelesen"))
        n += 0 if fehler else 1
    print(f"\nKOLL-SEO-1712: {n} geschrieben" + ("" if scharf else " (TROCKEN — SCHARF=1 schreibt)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
