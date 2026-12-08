#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_banner_0312.py — die Ankündigungsleiste auf den französischen Seiten: neue Meldung übersetzt, deutsche Links auf /fr/…, veraltete Zeilen erneuert (03.12.2026, Landeseiten-QA, Befunde b7a-16, b7b-2).

BEFUND (Prüfer, /fr): eine von sieben Meldungen ist deutsch, zwei Links zeigen auf deutsche Pfade, eine Meldung ist veraltet übersetzt. GEMESSEN (Übersetzungsliste von `header-group.json`): die heutige Weihnachts-Meldung
`ls_announce_xmas` (Text + Link, `weihnachten_banner_0312.py`, 03.12. vormittags) hat keine französische Fassung — der Schlüssel einer übersetzbaren Zeile trägt einen Hash des Quelltexts, nach jeder Textänderung muss die
Übersetzung neu angelegt werden (Lehre 03.12.); `ls_announce_gk.link` (Geschenkkarte) hat nie eine gehabt; vier Texte (1, 3, 4, 5) sind als veraltet markiert, Zeile 3 ist inhaltlich überholt
(französisch «Paiement sécurisé et chiffré», deutsch «Schweizer Shop · TWINT · Klarna (Rechnung) …»).

WAS ES TUT: je Schlüssel (Suffix) ein französischer Wert, nur wenn der deutsche Wortlaut der Erwartung entspricht (fail-closed); Sie-Form → «vous»; keine Datums- oder Liefer-Zusage über den deutschen Satz hinaus.

  python3 automation/fr_banner_0312.py              # Trockenlauf
  SCHARF=1 python3 automation/fr_banner_0312.py     # registriert, liest zurück
  python3 automation/fr_banner_0312.py --selbsttest
Rückweg: die Übersetzungen unter dem NEUEN Schlüssel sind zusätzlich; nach dem Banner-Rückbau am 25.12. bleiben sie ohne Wirkung liegen.

08.12.2026 (Prüfung wf_4cb29a16-89e, Befund 3): Für den Block `ls_announce_xmas` pflegt SEITDEM die Anlass-Wache (anlass_lieferzeit_wache.py; Felder text_fr / text_datum_fr / danach_fr in
data/anlass_kollektionen.json) die französische Fassung selbst — nach jedem Schreiben des deutschen Textes mit frischem Digest und Rücklesen (outdated-Übersetzungen werden ausgeliefert!).
Dieses Skript ist darum für diesen Block nur noch der Erstanstoss vom 03.12.: es registriert PLAN[0]/[1] nur, solange der deutsche Wortlaut noch der ALT-Text ist (fail-closed in plan()), und
überschreibt den Wache-Stand nie. Es ist nirgends im Aufseher verdrahtet.
"""
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
RID = "gid://shopify/OnlineStoreThemeSectionGroup/header-group?theme_id=214565814663"

# (Schlüssel-Teil vor dem Hash, erwarteter deutscher Wortlaut, französischer Wert)
PLAN = [
    ("ls_announce_xmas.text:", "🎄 Geschenke ab Schweizer Lager: Plüsch & Spielzeug meist in 2–3 Werktagen bei dir (genaues Lieferdatum auf der Produktseite)",
     "🎄 Cadeaux depuis l’entrepôt suisse : peluches et jouets en général chez vous en 2–3 jours ouvrés (date de livraison exacte sur la fiche produit)"),
    ("ls_announce_xmas.link:", "/collections/spielzeug-ch-lager", "/fr/collections/spielzeug-ch-lager"),
    ("ls_announce_gk.link:", "/products/luxestyle-gutschein", "/fr/products/luxestyle-gutschein"),
    ("ls_announce_1.text:", "Lieferung nur in die Schweiz & nach Liechtenstein · in der Schweiz gratis ab CHF 50 nach Rabatt",
     "🇨🇭 Livraison uniquement en Suisse et au Liechtenstein · 🚚 en Suisse, gratuite dès CHF 50 (après rabais)"),
    ("ls_announce_3.text:", "🇨🇭 Schweizer Shop · TWINT · Klarna (Rechnung) · 30 Tage Rückgabe (ausser selbst gestaltete Artikel)",
     "🇨🇭 Boutique suisse · TWINT · Klarna (facture) · 30 jours de retour (sauf articles personnalisés)"),
    ("ls_announce_4.text:", "Kostüme ab Schweizer Lager – für Partys und die Fasnacht ab 11.11. (Lieferdatum auf der Produktseite)",
     "🎭 Costumes en stock en Suisse – pour vos fêtes et le carnaval dès le 11.11. (date de livraison sur la fiche produit)"),
    ("ls_announce_5.text:", "Mengenrabatt bei ausgewählten Artikeln: ab 2 Stück –5%, ab 3 Stück bis –10% — automatisch im Warenkorb",
     "🛒 Rabais de quantité sur certains articles : dès 2 pièces –5 %, dès 3 pièces jusqu’à –10 % — appliqué automatiquement au panier"),
]

Q = 'query($i:ID!){ translatableResource(resourceId:$i){ translatableContent{ key value digest } translations(locale:"fr"){ key value outdated } } }'
M_REG = 'mutation($i:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$i, translations:$t){ userErrors{ message field } } }'


def plan(inhalt, uebersetzungen):
    """([(key, fr, digest)], [Meldung]) — nur was fehlt, veraltet oder abweicht; fail-closed bei geändertem deutschem Wortlaut."""
    fr = {t["key"]: t for t in uebersetzungen}
    aus, meld = [], []
    for teil, de_soll, fr_neu in PLAN:
        c = [x for x in inhalt if teil in x["key"]]
        if len(c) != 1:
            meld.append(f"{teil}: {len(c)} Schlüssel (erwartet 1) — übersprungen")
            continue
        c = c[0]
        if (c["value"] or "").strip() != de_soll:
            meld.append(f"{teil}: deutscher Wortlaut weicht ab ({(c['value'] or '')[:50]!r}) — übersprungen")
            continue
        t = fr.get(c["key"])
        if t and t["value"] == fr_neu and not t["outdated"]:
            continue
        aus.append((c["key"], fr_neu, c["digest"]))
    return aus, meld


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:90]!r} ≠ {str(soll)[:90]!r}")
    inh = [{"key": "header_announcements_x.ls_announce_xmas.text:abc", "value": PLAN[0][1], "digest": "d1"},
           {"key": "header_announcements_x.ls_announce_xmas.link:abd", "value": PLAN[1][1], "digest": "d2"},
           {"key": "header_announcements_x.ls_announce_3.text:abe", "value": "etwas anderes", "digest": "d3"}]
    aus, meld = plan(inh, [{"key": inh[1]["key"], "value": "/fr/collections/spielzeug-ch-lager", "outdated": False}])
    gleich("Text fehlt → geplant, Link ok → nicht", [a[0].split(".")[-1].split(":")[0] for a in aus], ["text"])
    gleich("geänderter deutscher Wortlaut → gemeldet", any("ls_announce_3" in m and "weicht ab" in m for m in meld), True)
    gleich("fehlende Schlüssel gemeldet", sum("0 Schlüssel" in m for m in meld) >= 1, True)
    gleich("alle FR-Werte ohne Eszett", any("ß" in p[2] for p in PLAN), False)
    gleich("kein «tu»-Ton", any(" tu " in p[2] or " ton " in p[2] for p in PLAN), False)
    gleich("Links beginnen mit /fr/", all(p[2].startswith("/fr/") for p in PLAN if ".link:" in p[0]), True)
    gleich("keine Zusage über den deutschen Satz hinaus (2–3 Werktage bleibt 2–3)", "2–3 jours ouvrés" in PLAN[0][2], True)
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    r = gql(Q, {"i": RID})["translatableResource"]
    aus, meld = plan(r["translatableContent"], r["translations"])
    for m in meld:
        print("·", m)
    print(f"{len(aus)} Übersetzung(en) geplant")
    for k, v, d in aus:
        print("  ", k.split(".")[-2] + "." + k.split(".")[-1].split(":")[0], "→", v[:100])
    if not scharf or not aus:
        print("TROCKEN — SCHARF=1 registriert" if aus else "nichts zu tun")
        return 0
    tr = [{"locale": "fr", "key": k, "value": v, "translatableContentDigest": d} for k, v, d in aus]
    rr = gql(M_REG, {"i": RID, "t": tr})["translationsRegister"]
    if rr["userErrors"]:
        print("FEHLER", rr["userErrors"])
        return 2
    ok = False
    for _ in range(6):
        time.sleep(2.5)
        have = {t["key"]: t for t in gql(Q, {"i": RID})["translatableResource"]["translations"]}
        ok = all(have.get(k, {}).get("value") == v and not have[k]["outdated"] for k, v, d in aus)
        if ok:
            break
    print("RÜCKGELESEN ✓" if ok else "⚠️ RÜCKLESEN FEHLT")
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
