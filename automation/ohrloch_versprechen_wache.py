#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ohrloch_versprechen_wache.py — «ohne Ohrloch» nur, wo der Verschluss es hält (17.12.2026, Folgeaufgabe 24, dropship/OHRCLIP-REST-1712.md).

KLASSE: CJ nennt Huggie-Creolen, Klapp-Brisuren und sogar Ohrstecker «Ear Clip»/«Ear Cuffs»; der Importer schrieb daraus «ohne Ohrlöcher tragbar».
Am 06.12. waren es 5 Produkte (ohrclip_titel_0612.py), am 17.12. das Old-Money-Set (Titel «Ohrklemmen», Fotos: Stecker, Haken, Creole).
Lehre: auch ein Klemm-Wort im Titel beweist nichts — es stammt vom selben CJ-Namen.

REGEL (nur lesen, aktive Produkte, Titel + Beschreibung + SEO):
  · Aussage «ohne Ohrloch/Ohrlöcher», «kein(e) Ohrloch/Ohrlöcher (nötig|erforderlich)» — verneint («nicht automatisch ohne Ohrloch», «nicht ohne …») zählt nicht.
  · A «kein-clip-wort»: Titel ohne Clip/Klemme/Magnet/Cuff/Manschette → ⚠️ (Aussage steht ohne jeden Anker).
  · B «ungesichtet»: Titel MIT solchem Wort, Handle aber nicht in GESICHTET (Fotos einzeln angesehen, Verschluss belegt) → ⚠️, erst sichten, dann eintragen.
Quelle: Shopify-Suche (Standardsuche liest auch den Beschreibungstext) nach den Wortformen, danach jedes Produkt live gelesen.

  python3 automation/ohrloch_versprechen_wache.py --wache      # Exit 0 ok · 2 Befund · 3 Lauf unklar; Zeile «OHRLOCH-VERSPRECHEN: …»
  python3 automation/ohrloch_versprechen_wache.py --selbsttest # offline, Kanarien positiv und negativ
"""
import re
import sys

SUCHWOERTER = ["Ohrloch", "Ohrlöcher", "Ohrlöchern", "Ohrlochs", "Piercing"]  # Piercing: Prüfer 17.12. (Papillon, Herz-Clip)
VERSPRECHEN = re.compile(r"\b(?:ohne|keine?)\s+(?:[\wäöü-]+\s+){0,2}?(?:ohrl[oö]ch(?:er|ern|s)?|piercings?)\b", re.I)
VERNEINT = re.compile(r"\bnicht\s+(?:automatisch\s+|unbedingt\s+|immer\s+)?$", re.I)
CLIP_TITEL = re.compile(r"clip|klemm|magnet|cuff|manschette|fake", re.I)
# Fotos einzeln angesehen, Verschluss hält ohne Ohrloch (Handle → Beleg)
GESICHTET = {
    "vergoldete-mehrlagige-conch-ohrklemmen-626400": "17.12.2026 Bilder 1–6: offener Ear-Cuff, Bild 2/4/5 am Conch ohne Durchstich; CJ «Earring Type: Cuff Earrings»",
}
Q_SUCHE = 'query($q:String!,$c:String){products(first:100,query:$q,after:$c){pageInfo{hasNextPage endCursor} nodes{id}}}'
Q_PROD = 'query($id:ID!){product(id:$id){id handle title status descriptionHtml seo{title description}}}'


def versprechen(text):
    """Erste NICHT verneinte «ohne Ohrloch»-Stelle oder None."""
    t = re.sub(r"<[^>]+>", " ", text or "")
    t = re.sub(r"\s+", " ", t)
    for m in VERSPRECHEN.finditer(t):
        if not VERNEINT.search(t[max(0, m.start() - 30):m.start()]):
            return m.group(0)
    return None


def befund(handle, titel, text):
    """None (ok) · 'kein-clip-wort' · 'ungesichtet'."""
    if not versprechen(text):
        return None
    if not CLIP_TITEL.search(titel or ""):
        return "kein-clip-wort"
    if handle not in GESICHTET:
        return "ungesichtet"
    return None


KANARIEN = [  # (handle, titel, text, soll)
    ("x-1", "Old Money Style Ohrringe mit Perlmutt", "<li>Keine Ohrlöcher erforderlich</li>", "kein-clip-wort"),
    ("x-2", "Perlen-Ohrstecker", "Die Ohrringe können ohne Ohrlöcher getragen werden.", "kein-clip-wort"),
    ("x-3", "Huggie-Creolen Set", "Kein Ohrloch nötig!", "kein-clip-wort"),
    ("x-4", "Old Money Style Ohrklemmen mit Perlmutt", "Die Ohrklemmen sind so konzipiert, dass sie ohne Ohrlöcher getragen werden können.", "ungesichtet"),
    ("x-5", "Magnet-Ohrringe", "ohne gestochenes Ohrloch", "ungesichtet"),
    ("vergoldete-mehrlagige-conch-ohrklemmen-626400", "Vergoldete mehrlagige Conch Ohrklemmen", "<li>Keine Ohrlöcher nötig</li>", None),
    ("x-6", "Huggie-Creolen Set im Vintage-Stil", "Wichtig: Ein Artikel mit der Bezeichnung Ohrclip ist nicht automatisch ohne Ohrloch tragbar.", None),
    ("x-7", "Ohrhänger", "Nicht ohne Ohrloch tragbar.", None),
    ("x-8", "Ohrlochstech-Set", "Ohrloch stechen leicht gemacht, für Ohrlöcher.", None),
    ("x-9", "Ohrringe", "<li>Für Ohrlöcher (nicht zum Anklemmen)</li>", None),
    ("x-10", "Ohrlochkissen", "Schlafen ohne Druck auf das Ohrloch.", None),
    ("x-11", "Ear-Cuffs «Papillon» – blauer Schmetterling", "<li>📎 Ear-Cuff ohne Piercing</li>", "ungesichtet"),
    ("x-12", "Ohrstecker «Papillon» – blauer Schmetterling", "Ohne Piercing, voller Wirkung.", "kein-clip-wort"),
    ("x-13", "Herzförmige Strass-Huggies", "<li>Kein Piercing nötig</li>", "kein-clip-wort"),
    ("x-14", "Fake-Nasenpiercing Ring", "Ohne Piercing tragbar.", "ungesichtet"),
    ("x-15", "Piercing-Pflegespray", "Für frische Piercings.", None),
]


def selbsttest():
    f = 0
    for h, t, x, soll in KANARIEN:
        ist = befund(h, t, x)
        if ist != soll:
            f += 1
            print(f"  ✗ {t!r} / {x!r}: ist {ist!r}, soll {soll!r}")
    print(f"Selbsttest: {len(KANARIEN) - f}/{len(KANARIEN)} ok")
    return f == 0


def wache():
    sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
    from kaufwille_zeile import gql
    ids = set()
    for w in SUCHWOERTER:
        cur = None
        while True:
            d = gql(Q_SUCHE, {"q": f"{w} status:active", "c": cur})["products"]
            ids |= {n["id"] for n in d["nodes"]}
            if not d["pageInfo"]["hasNextPage"]:
                break
            cur = d["pageInfo"]["endCursor"]
    funde, mit = [], 0
    for i in sorted(ids):
        p = gql(Q_PROD, {"id": i})["product"]
        if not p or p["status"] != "ACTIVE":
            continue
        text = " ".join([p["title"], p["descriptionHtml"] or "", p["seo"]["title"] or "", p["seo"]["description"] or ""])
        mit += bool(versprechen(text))
        b = befund(p["handle"], p["title"], text)
        if b:
            funde.append(f"{p['handle']} ({b})")
    if funde:
        print(f"⚠️ OHRLOCH-VERSPRECHEN: {len(funde)} aktive versprechen «ohne Ohrloch» ohne Beleg: {', '.join(funde[:6])} — Fotos sichten "
              f"(Verschluss am Ohr), dann Text korrigieren oder Handle in GESICHTET eintragen (automation/ohrloch_versprechen_wache.py)")
        return 2
    print(f"OHRLOCH-VERSPRECHEN: ok — {len(ids)} Treffer der Suche, {mit} mit «ohne Ohrloch», alle mit Klemm-/Clip-Wort und gesichtet")
    return 0


def main(argv):
    if not selbsttest():
        print("⚠️ OHRLOCH-VERSPRECHEN: Kanarien rot")
        return 3
    if "--selbsttest" in argv:
        return 0
    if "--wache" not in argv:
        print("nur --wache oder --selbsttest (dieses Werkzeug schreibt nie)")
        return 0
    try:
        return wache()
    except Exception as e:
        print(f"⚠️ OHRLOCH-VERSPRECHEN: Lauf unklar ({str(e)[:120]})")
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
