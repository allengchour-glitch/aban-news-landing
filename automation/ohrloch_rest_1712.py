#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ohrloch_rest_1712.py — Folgeaufgabe 24 «Ohrclip-Rest» (17.12.2026): falsche «ohne Ohrloch»-Aussage beim Old-Money-Ohrschmuck.

BEFUND (alle Bilder einzeln angesehen, CJ-Lieferantenangabe gelesen, Bericht dropship/OHRCLIP-REST-1712.md):
  · old-money-style-ohrklemmen-mit-perlmutt-224514 (7 Modelle): Bild 3 Ohrhaken, Bild 6 Huggie-Creole mit Anhänger, Bild 4/5 Stecker durch die
    Verkaufskarte, Bild 1/2/7 Stecker-Optik ohne Klemmbügel. CJ nennt es «Ear Cuffs», die Fotos zeigen Ohrringe für Ohrlöcher → Titel, Text, SEO und die
    7 Bild-Alt-Texte (eigenes Schema «– Ansicht N», das alt_titel_abgleich.py nicht kennt) werden zu «Ohrringe», die Aussage «ohne Ohrlöcher» umgedreht.
  · vergoldete-mehrlagige-conch-ohrklemmen-626400: offener Ear-Cuff, Bild 2/4/5 am Conch ohne Durchstich, CJ «Earring Type: Cuff Earrings»
    → Aussage «Keine Ohrlöcher nötig» STIMMT, nichts geändert.
Nicht angefasst: Handle, Preis, Varianten, Tags, Kollektionen, Bilder selbst, Fuss (Sorglos-Kasten, Cross-Sell, Marker). FR-Übersetzung: keine (gemessen 17.12.).

  python3 automation/ohrloch_rest_1712.py                 # Trockenlauf: zeigt Alt → Neu, schreibt nichts
  SCHARF=1 python3 automation/ohrloch_rest_1712.py        # Sicherung (vorher.json, nie überschreiben), Schreiben unter dem Text-Schloss, Rücklesen
  SCHARF=1 python3 automation/ohrloch_rest_1712.py --zurueck   # stellt den Vorher-Stand her, nur wenn das Produkt noch genau so steht wie von uns geschrieben
  python3 automation/ohrloch_rest_1712.py --selbsttest    # offline
"""
import fcntl
import json
import os
import signal
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
ORDNER = os.path.join(REPO, "dropship", "ohrclip-rest-1712")
VORHER = os.path.join(ORDNER, "vorher.json")
SCHLOSS = "/tmp/lock_produkttext.lock"
HANDLE = "old-money-style-ohrklemmen-mit-perlmutt-224514"
TITEL_ALT = "Old Money Style Ohrklemmen mit Perlmutt"
TITEL_NEU = "Old Money Style Ohrringe mit Perlmutt"
TEXT = [
    ("Diese eleganten Ohrklemmen im «Old Money Style»", "Diese eleganten Ohrringe im «Old Money Style»"),
    ("Die Ohrklemmen sind so konzipiert, dass sie ohne Ohrlöcher getragen werden können und bieten eine komfortable Passform.",
     "Es sind Ohrringe für Ohrlöcher (Stecker, Haken oder Creole, je nach Modell) und keine Ohrklemmen; den Verschluss siehst du auf den Bildern."),
    ("<li>Keine Ohrlöcher erforderlich</li>", "<li>Für Ohrlöcher: Stecker, Haken oder Creole je nach Modell</li>"),
]
Q = 'query($h:String!){productByHandle(handle:$h){id handle title status descriptionHtml seo{title description} media(first:60){nodes{id alt}}}}'
M_U = 'mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id} userErrors{field message}}}'
M_M = 'mutation($id:ID!,$m:[UpdateMediaInput!]!){productUpdateMedia(productId:$id,media:$m){media{id alt} mediaUserErrors{message}}}'


def ersetze_einmal(text, alt, neu):
    if (text or "").count(alt) != 1:
        raise ValueError(f"Fundstelle nicht genau 1x: {alt[:60]!r} ({(text or '').count(alt)}x)")
    return text.replace(alt, neu)


def plan(live):
    """Soll-Stand aus dem Live-Stand oder ValueError (Schutz: Titel muss noch der alte sein)."""
    if live["title"] != TITEL_ALT:
        raise ValueError(f"Titel ist nicht mehr der alte: {live['title']!r}")
    d = live["descriptionHtml"]
    for a, n in TEXT:
        d = ersetze_einmal(d, a, n)
    seo = {"title": ersetze_einmal(live["seo"]["title"] or "", "Ohrklemmen", "Ohrringe") if live["seo"]["title"] else None,
           "description": ersetze_einmal(live["seo"]["description"] or "", "Ohrklemmen", "Ohrringe") if live["seo"]["description"] else None}
    media = [{"id": m["id"], "alt": m["alt"].replace(TITEL_ALT, TITEL_NEU)} for m in live["media"]["nodes"]
             if TITEL_ALT in (m["alt"] or "")]
    return {"title": TITEL_NEU, "descriptionHtml": d, "seo": seo, "media": media}


def schloss(sek=240):
    f = open(SCHLOSS, "a")
    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("Text-Schloss belegt")))
    signal.alarm(sek)
    try:
        fcntl.flock(f, fcntl.LOCK_EX)
    finally:
        signal.alarm(0)
    return f


def schreiben(gql, pid, soll):
    r = gql(M_U, {"p": {"id": pid, "title": soll["title"], "descriptionHtml": soll["descriptionHtml"],
                       "seo": {k: v for k, v in soll["seo"].items() if v is not None}}})["productUpdate"]
    if r["userErrors"]:
        raise SystemExit(f"productUpdate: {r['userErrors']}")
    if soll["media"]:
        r = gql(M_M, {"id": pid, "m": soll["media"]})["productUpdateMedia"]
        if r["mediaUserErrors"]:
            raise SystemExit(f"productUpdateMedia: {r['mediaUserErrors']}")


def stimmt(live, soll):
    alts = {m["id"]: m["alt"] for m in live["media"]["nodes"]}
    f = []
    if live["title"] != soll["title"]:
        f.append("Titel")
    if live["descriptionHtml"] != soll["descriptionHtml"]:
        f.append("Text")
    for k, v in soll["seo"].items():
        if v is not None and live["seo"][k] != v:
            f.append("SEO " + k)
    f += [f"Alt {m['id']}" for m in soll["media"] if alts.get(m["id"]) != m["alt"]]
    return f


def selbsttest():
    live = {"id": "gid://x/1", "title": TITEL_ALT, "status": "ACTIVE",
            "descriptionHtml": "<!-- ls-var-v1 --><p>" + TEXT[0][0] + " sind schön. " + TEXT[1][0] + " Ende.</p><ul>" + TEXT[2][0] + "</ul><!-- ls-xsell-v1 -->",
            "seo": {"title": TITEL_ALT + " | LuxeStyle CH", "description": TITEL_ALT + " bei LuxeStyle"},
            "media": {"nodes": [{"id": "m1", "alt": TITEL_ALT}, {"id": "m2", "alt": TITEL_ALT + " – Ansicht 2"}, {"id": "m3", "alt": "Hand mit Ohrring"}]}}
    s = plan(live)
    ok = [s["title"] == TITEL_NEU, "ohne Ohrl" not in s["descriptionHtml"], "Keine Ohrlöcher" not in s["descriptionHtml"],
          "ls-xsell-v1" in s["descriptionHtml"] and s["descriptionHtml"].startswith("<!-- ls-var-v1 -->"),
          s["seo"]["title"] == TITEL_NEU + " | LuxeStyle CH", len(s["media"]) == 2 and s["media"][1]["alt"] == TITEL_NEU + " – Ansicht 2",
          stimmt(dict(live, title=s["title"], descriptionHtml=s["descriptionHtml"], seo=s["seo"],
                      media={"nodes": [{"id": m["id"], "alt": m["alt"]} for m in s["media"]] + [{"id": "m3", "alt": "Hand mit Ohrring"}]}), s) == []]
    for koeder in (dict(live, title=TITEL_NEU), dict(live, descriptionHtml=live["descriptionHtml"].replace(TEXT[1][0], ""))):
        try:
            plan(koeder)
            ok.append(False)
        except ValueError:
            ok.append(True)
    print(f"Selbsttest: {sum(ok)}/{len(ok)} ok")
    return all(ok)


def main(argv):
    if not selbsttest():
        return 2
    if "--selbsttest" in argv:
        return 0
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    live = gql(Q, {"h": HANDLE})["productByHandle"]
    if "--zurueck" in argv:
        vor = json.load(open(VORHER, encoding="utf-8"))
        soll = plan(vor)
        fehl = stimmt(live, soll)
        if fehl:
            raise SystemExit(f"Produkt steht nicht mehr wie von uns geschrieben ({fehl}) — nichts zurückgestellt")
        zur = {"title": vor["title"], "descriptionHtml": vor["descriptionHtml"], "seo": vor["seo"],
               "media": [{"id": m["id"], "alt": m["alt"]} for m in vor["media"]["nodes"] if m["id"] in {x["id"] for x in soll["media"]}]}
        if not scharf:
            print("TROCKEN --zurueck: würde Vorher-Stand herstellen")
            return 0
        with schloss():
            schreiben(gql, live["id"], zur)
        fehl = stimmt(gql(Q, {"h": HANDLE})["productByHandle"], zur)
        print("ZURÜCK: " + ("ok, zurückgelesen" if not fehl else f"FEHLER {fehl}"))
        return 1 if fehl else 0
    soll = plan(live)
    print(f"{HANDLE} ({live['status']})\n  Titel: {live['title']!r} → {soll['title']!r}")
    for a, n in TEXT:
        print(f"  Text:  {a[:70]!r}\n      → {n[:90]!r}")
    print(f"  SEO:   {live['seo']} → {soll['seo']}\n  Alt-Texte: {len(soll['media'])}")
    if not scharf:
        print("TROCKEN: nichts geschrieben")
        return 0
    os.makedirs(ORDNER, exist_ok=True)
    if not os.path.exists(VORHER):
        json.dump(live, open(VORHER, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with schloss():
        schreiben(gql, live["id"], soll)
    fehl = stimmt(gql(Q, {"h": HANDLE})["productByHandle"], soll)
    print("FERTIG: " + ("geschrieben und gleich zurückgelesen" if not fehl else f"FEHLER beim Rücklesen {fehl}"))
    return 1 if fehl else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
