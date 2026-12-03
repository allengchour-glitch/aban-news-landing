#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""galerie_kopien_wache.py — legen NEUE Importe wieder identische Zusatzbilder an? (Landeseiten-QA 03.12.2026, Bündel B24)

BEFUND: Der CJ-Importer hängte Variantenbilder mit `productCreateMedia` an — mit derselben CJ-URL, die schon als Galerie-Bild hochgeladen war. Shopify legt dann ein
neues Medium `<original>_<uuid>.jpg` an, die Variante zeigt auf die Kopie, das Original bleibt als byte-gleicher Zusatz-Slide stehen (Kundin sieht dasselbe Bild zweimal).
Gemessen 03.12. an den 25 neuesten aktiven cj-real-Produkten: 20 trugen das Muster, bei allen 20 lag das Original in der Galerie.
QUELLE BEHOBEN (03.12.): `automation/lib/variantenmedien.mjs` (Test `lib/variantenmedien_test.mjs`) — `cj_category_fill.mjs` und `cj_variantenbild.mjs` verknüpfen ein Variantenbild,
das schon in der Galerie liegt, mit dem vorhandenen Medium statt eine Kopie anzulegen. Der Bestand mit Kopien bleibt (Löschen von Medien ist klassenweit und unumkehrbar — nur auf Anweisung).

DIESE WACHE misst nur NEUE Produkte (angelegt NACH `dropship/_galerie_kopien_seit.txt`, ISO-Zeit; Runden mit altem Code laufen bis dahin aus):
Variante mit Bild `<name>_<uuid>.<endung>` UND `<name>.<endung>` liegt in der Galerie desselben Produkts = Kopie.
Still, solange nichts auffällt; ⚠️ ab 3 betroffenen Produkten oder ab 25 % bei mindestens 8 geprüften. Ruft nur eine Shopify-Leseanfrage ab (Zwischenspeicher: keiner nötig).

  python3 automation/galerie_kopien_wache.py            # eine Zeile, nur wenn ⚠️ oder unklar (für den Aufseher)
  python3 automation/galerie_kopien_wache.py --zeige    # immer eine Zeile mit den Zahlen
  python3 automation/galerie_kopien_wache.py --selbsttest
"""
import datetime
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
SEIT_DATEI = os.path.join(REPO, "dropship", "_galerie_kopien_seit.txt")
MUSTER = re.compile(r"^(.+)_([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\.(jpg|jpeg|png|webp)$", re.I)
ABSOLUT = 3          # ab so vielen betroffenen Produkten ⚠️
ANTEIL = 0.25        # oder ab diesem Anteil …
MIN_FUER_ANTEIL = 8  # … sobald mindestens so viele geprüft sind
Q = ('query($q:String!){ products(first:30, sortKey:CREATED_AT, reverse:true, query:$q){ nodes{ handle createdAt '
     'media(first:40){ nodes{ ... on MediaImage{ image{ url } } } } variants(first:40){ nodes{ image{ url } } } } } }')


def dateiname(url):
    return str(url or "").split("?")[0].rsplit("/", 1)[-1]


def hat_kopie(galerie_urls, variantenbild_urls):
    """True, wenn ein Variantenbild `<name>_<uuid>.<ext>` heisst und `<name>.<ext>` in der Galerie liegt (Namensvergleich ohne Gross-/Kleinschreibung)."""
    namen = {dateiname(u).lower() for u in galerie_urls if u}
    for u in variantenbild_urls:
        m = MUSTER.match(dateiname(u))
        if m and f"{m.group(1)}.{m.group(3)}".lower() in namen:
            return True
    return False


def nur_ab(knoten, s):
    """Nur Produkte, deren createdAt >= s ist (die Shopify-Suche allein reicht nicht: ohne Anführungszeichen um den Zeitstempel zählt sie den GANZEN Tag).
    Kaputte oder fehlende Zeitstempel fallen heraus — lieber ein Produkt zu wenig geprüft als ein Fehlalarm über Alt-Importe."""
    aus = []
    for p in knoten:
        try:
            t = datetime.datetime.fromisoformat(str(p["createdAt"]).replace("Z", "+00:00"))
        except (KeyError, ValueError, TypeError):
            continue
        if t >= s:
            aus.append(p)
    return aus


def bewerten(geprueft, betroffen):
    """(Zustand, Text) — Zustand 'ok' | 'warn'."""
    if geprueft and (betroffen >= ABSOLUT or (geprueft >= MIN_FUER_ANTEIL and betroffen / geprueft >= ANTEIL)):
        return "warn", f"⚠️ GALERIE-KOPIEN: {betroffen} von {geprueft} neuen Produkten tragen wieder ein identisches Zusatzbild (Variantenbild = Kopie `<name>_<uuid>`) — Importer prüfen (lib/variantenmedien.mjs, Runner-Log)"
    return "ok", f"GALERIE-KOPIEN: {betroffen} von {geprueft} neuen Produkten mit identischem Zusatzbild ✓"


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:80]!r} ≠ {str(soll)[:80]!r}")
    gal = ["https://cdn.shopify.com/s/files/1/x/files/aaaa1111-bbbb.jpg?v=1", "https://cdn.shopify.com/s/files/1/x/files/zweites.png?v=1"]
    kopie = "https://cdn.shopify.com/s/files/1/x/files/aaaa1111-bbbb_66ad8aff-617a-4612-a303-2fd6a2419172.jpg?v=9"
    gleich("Kopie mit Original in der Galerie", hat_kopie(gal, [kopie]), True)
    gleich("Gross-/Kleinschreibung egal", hat_kopie([g.upper().replace("HTTPS", "https") for g in gal], [kopie.lower()]), True)
    gleich("Variantenbild ist das Original selbst", hat_kopie(gal, [gal[0]]), False)
    gleich("Kopie ohne Original in der Galerie (fremdes Bild)", hat_kopie(gal[1:], [kopie]), False)
    gleich("anderer Suffix (kein UUID) ist keine Kopie", hat_kopie(gal, ["https://x/files/aaaa1111-bbbb_klein.jpg"]), False)
    gleich("andere Endung = anderes Bild", hat_kopie(gal, ["https://x/files/aaaa1111-bbbb_66ad8aff-617a-4612-a303-2fd6a2419172.png"]), False)
    gleich("leere Listen", hat_kopie([], []), False)
    gleich("None-Einträge stören nicht", hat_kopie([None] + gal, [None, kopie]), True)
    gleich("0 von 12 = ok", bewerten(12, 0)[0], "ok")
    gleich("2 von 20 = ok (unter Schwelle)", bewerten(20, 2)[0], "ok")
    gleich("3 von 40 = warn (absolut)", bewerten(40, 3)[0], "warn")
    gleich("2 von 8 = warn (25 %)", bewerten(8, 2)[0], "warn")
    gleich("2 von 7 = ok (zu wenig für Anteil)", bewerten(7, 2)[0], "ok")
    gleich("nichts geprüft = ok, kein Alarm", bewerten(0, 0)[0], "ok")
    s0 = datetime.datetime(2026, 12, 3, 13, 0, tzinfo=datetime.timezone.utc)
    kn = [{"handle": "alt-am-selben-tag", "createdAt": "2026-12-03T07:35:00Z"}, {"handle": "knapp-davor", "createdAt": "2026-12-03T12:59:59Z"},
          {"handle": "genau", "createdAt": "2026-12-03T13:00:00Z"}, {"handle": "neu", "createdAt": "2026-12-03T13:40:00Z"}, {"handle": "morgen", "createdAt": "2026-12-04T00:05:00Z"}]
    gleich("Uhrzeit zählt: nur ab Stichzeit, nicht der ganze Tag", [p["handle"] for p in nur_ab(kn, s0)], ["genau", "neu", "morgen"])
    gleich("kaputte/fehlende Zeitstempel fallen heraus", [p["handle"] for p in nur_ab([{"handle": "x", "createdAt": "nix"}, {"handle": "y"}, {"handle": "z", "createdAt": None}, kn[3]], s0)], ["neu"])
    gleich("leere Liste", nur_ab([], s0), [])
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def seit():
    try:
        roh = open(SEIT_DATEI, encoding="utf-8").read().strip().splitlines()[0].strip()
        return datetime.datetime.fromisoformat(roh.replace("Z", "+00:00"))
    except Exception:
        return None


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    zeige = "--zeige" in argv
    s = seit()
    if s is None:
        print("GALERIE-KOPIEN: unklar — dropship/_galerie_kopien_seit.txt fehlt oder ist unlesbar")
        return 0
    jetzt = datetime.datetime.now(datetime.timezone.utc)
    if jetzt < s:
        if zeige:
            print(f"GALERIE-KOPIEN: wartet bis {s:%d.%m. %H:%M} UTC (Runden mit altem Code laufen aus)")
        return 0
    from kaufwille_zeile import gql
    try:
        # ⚠️ 03.12.2026: die Shopify-Suche löst die UHRZEIT nur auf, wenn der Zeitstempel in Anführungszeichen steht (ungequotet zählt sie den ganzen Tag: 125 statt 5).
        # Darum gequotet UND zur Sicherheit clientseitig nach createdAt gefiltert — die erste Fassung meldete 16 von 30 «Kopien» von Produkten, die VOR dem Fix angelegt waren.
        d = nur_ab(gql(Q, {"q": f"status:active tag:cj-real created_at:>'{s:%Y-%m-%dT%H:%M:%SZ}'"})["products"]["nodes"], s)
    except Exception as e:
        print(f"GALERIE-KOPIEN: unklar — {type(e).__name__}: {str(e)[:80]}")
        return 0
    betroffen = 0
    for p in d:
        gal = [m["image"]["url"] for m in (p.get("media") or {}).get("nodes", []) if m and m.get("image")]
        vb = [v["image"]["url"] for v in (p.get("variants") or {}).get("nodes", []) if v and v.get("image")]
        if hat_kopie(gal, vb):
            betroffen += 1
    zustand, text = bewerten(len(d), betroffen)
    if zustand == "warn" or zeige:
        print(text + (f" (seit {s:%d.%m. %H:%M} UTC)" if zeige else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
