#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""judgeme_nachlese_0312.py — doppelt importierte Bewertungen einzelner Produkte per Produkt-Lesung finden und ausblenden (03.12.2026, Top-Landeseiten-QA, Bündel B01).

LÜCKE (Nachprüfung B01, gemessen): `judgeme_doppel_wache.py` liest je Sternstufe höchstens 10'000 Bewertungen (die API klemmt `page` bei 100); die ältesten 5★-Importe (07.08., IDs ≈ 1'287'xxx'xxx) sind darum unlesbar
(«5★ 2454 nicht lesbar», wächst mit jeder neuen Bewertung) — Kopien darin bleiben stehen. Beispiel «LED Wasserwellen Projektionsleuchte»: «5.0 · 11 Bewertungen» = 6 Stimmen + 5 Kopien aus drei Importläufen vom 07.08. (04:17, 04:18, 05:09 UTC).
Die Regel des Wächters (gleicher Lauf nie, später gleiche Sterne + Ähnlichkeit ≥ 0,6, die früheste bleibt) findet sie sofort, sobald man das EINE Produkt über seine Judge.me-Produkt-ID liest (`/reviews?product_id=` statt der Sternstufen-Liste).

WAS ES TUT: für die Shopify-Produkte der Liste PRODUKTE (die vier Seiten des QA-Bündels) die Judge.me-Produkt-ID über `/products/-1?external_id=` holen, ALLE Bewertungen lesen und dieselbe Regel (`finde_doppel`/`auszublenden` aus dem Wächter, samt Freigabe-Datei) anwenden.
Ohne FIX=1 nur Messung. Mit FIX=1: `PUT curated=spam` (= «Hide»), zurücklesen, Ledger-Zeile in `dropship/_judgeme_doppel.tsv` (wie der Wächter); Rückweg je Bewertung `PUT {"curated":"ok"}`. Innerhalb EINES Laufs wird nie ausgeblendet (z. B. das Thermo-Paar «M***X»: dort entscheidet ein Mensch am Widget).
NICHT gelöst (Betreiber-Paket V1): Herkunftshinweis, aggregateRating, die am 01.10. ausgeblendeten 1–3-Sterne-Bewertungen.

  python3 automation/judgeme_nachlese_0312.py               # Messung
  FIX=1 python3 automation/judgeme_nachlese_0312.py         # blendet die Kopien aus
  python3 automation/judgeme_nachlese_0312.py --selbsttest
"""
import json, os, sys, time, urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import judgeme_doppel_wache as w  # noqa: E402
from judgeme_fake_wache import lade_env, hole  # noqa: E402

PRODUKTE = {   # Shopify-Handle → (Shopify-Produkt-ID wird zur Laufzeit aus dem Handle geholt)
    "led-wasserwellen-projektionsleuchte-677504": None,
    "usb-gewitterwolken-licht-mit-app-musik-sync-105984": None,
    "thermo-strumpfhose-mit-fleece-futter-065536": None,
    "kristall-tischlampe-mit-touch-funktion-775808": None,
}


def lese_produkt(env, shop_id):
    """Alle Bewertungen eines Produkts (Judge.me-Produkt-ID über external_id), bis 20 Seiten à 100."""
    b = w.basis(env)
    jp = hole(f"{w.API}/products/-1?" + urllib.parse.urlencode({**b, "external_id": shop_id}))["product"]["id"]
    alle = {}
    for seite in range(1, 21):
        d = hole(f"{w.API}/reviews?" + urllib.parse.urlencode({**b, "per_page": 100, "page": seite, "product_id": jp}))
        rs = d.get("reviews") or []
        for x in rs:
            alle[x["id"]] = w._eintrag(x)
        if len(rs) < 100:
            break
    return list(alle.values())


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:80]!r} ≠ {str(soll)[:80]!r}")
    # Regel des Wächters an drei synthetischen Läufen: spätere Läufe mit gleichem Text/Sternen = Kopie, die früheste bleibt
    def r(i, t, body, st=5):
        return {"id": i, "pext": 1, "rating": st, "body": body, "t": t, "published": True, "curated": "ok", "handle": "p", "titel": "p", "import": True, "rid": 9}
    bew = [r(1, "2026-08-07T04:17:35+00:00", "Tolles Produkt. Gute Qualität und schnelle Lieferung."), r(2, "2026-08-07T04:17:36+00:00", "Ich liebe es!"),
           r(3, "2026-08-07T04:18:45+00:00", "Tolles Produkt. Gute Qualität und schnelle Lieferung."), r(4, "2026-08-07T05:09:26+00:00", "Ich liebe es!"),
           # ein späterer Lauf mit NEUEM Text bleibt stehen (kein Wiederholungslauf)
           r(5, "2026-08-08T09:00:00+00:00", "Ganz etwas anderes und neues, das nur einmal vorkommt hier.")]
    kopien, _ = w.finde_doppel(bew)
    weg = w.auszublenden(bew, kopien, frozenset())
    gleich("zwei Kopien erkannt (3 und 4), Vorlagen 1 und 2 bleiben", sorted(i for i, _ in weg), [3, 4])
    gleich("Produktliste hat vier Einträge", len(PRODUKTE), 4)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main():
    if "--selbsttest" in sys.argv:
        return selbsttest()
    from kaufwille_zeile import gql
    fix = os.environ.get("FIX") == "1"
    env = lade_env()
    if not env.get("JUDGEME_PRIVATE_TOKEN"):
        print("JUDGEME-NACHLESE: kein privater Token in /tmp/judgeme.env")
        return 2
    jetzt = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    freigabe = w.lade_freigabe()
    gesamt_weg, ok_n = [], 0
    for handle in PRODUKTE:
        p = gql('query($h:String!){ productByHandle(handle:$h){ id handle status } }', {"h": handle})["productByHandle"]
        if not p:
            print(f"{handle}: Produkt nicht gefunden")
            continue
        sid = int(p["id"].split("/")[-1])
        bew = lese_produkt(env, sid)
        pub = [x for x in bew if w.veroeffentlicht(x)]
        kopien, innerhalb = w.finde_doppel(bew)
        weg = w.auszublenden(bew, kopien, freigabe)
        nach = {x["id"]: x for x in bew}
        print(f"{handle[:48]}: {len(bew)} gelesen, {len(pub)} veröffentlicht, {len(weg)} Kopien zum Ausblenden, {len(innerhalb)} fast gleiche Paare im selben Lauf (nie automatisch)")
        for rid, bleibt in weg:
            a = nach[rid]
            print(f"    Kopie {rid} {a['t']} «{a['body'][:50]}» ↔ bleibt {bleibt}")
        if fix:
            for i, (rid, bleibt) in enumerate(weg):
                erg = w.ausblenden(env, rid)
                a = nach[rid]
                w.ledger_zeile(jetzt, rid, a["pext"], a["handle"], a["rating"], bleibt, "ausgeblendet" if erg == "ok" else erg)
                if erg == "ok":
                    ok_n += 1
                else:
                    print(f"    Fehlschlag {rid}: {erg}")
                    if i == 0:
                        print("    Kanarienvogel: erste Ausblendung nicht wirksam — Abbruch")
                        return 3
                time.sleep(0.4)
        gesamt_weg += weg
    print(f"JUDGEME-NACHLESE: {len(gesamt_weg)} Kopien auf {len(PRODUKTE)} Produkten" + (f" · {ok_n} ausgeblendet (zurückgelesen)" if fix else " · nur gemessen (FIX=1 blendet aus)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
