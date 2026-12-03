#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_zoll_text_0312.py — der französische Warenkorb verspricht «Droits de douane et taxes inclus», der deutsche sagt es nicht (03.12.2026, Top-Landeseiten-QA, Befund b7a-1).

BEFUND (Prüfer, französische Blusen-Seite → Warenkorb): unter dem Total steht «Droits de douane et taxes inclus. L’expédition est calculée lors du paiement.» Die deutsche Warenkorbseite sagt an derselben Stelle
«Preise in CHF. Versand wird beim Checkout berechnet.» — der deutsche Quelltext der Theme-Zeichenketten `content.*duties*` / `content.*taxes_included*` wurde früher von der Zoll-Zusage befreit (der Shop kann Zoll und
Steuern aus Übersee nicht zusichern), die französischen Übersetzungen blieben beim Shopify-Standardtext «frais de douane et taxes inclus». Eine Zusage, die der Shop nicht erfüllen kann.

WAS ES TUT: für alle 15 Zeichenketten, deren deutscher Wortlaut mit «Preise in CHF.» beginnt, wird die französische Übersetzung durch den sinngleichen Satz ohne Zollzusage ersetzt («Prix en CHF. L’expédition est calculée
lors du paiement.», mit/ohne Rabatte, mit/ohne Link). Fail-closed: weicht der deutsche Wortlaut von der Tabelle ab, wird die Zeichenkette übersprungen und gemeldet. Die alten französischen Werte stehen für den Rückweg in
`dropship/fr-zoll-text-0312-liste.json`.

  python3 automation/fr_zoll_text_0312.py              # Trockenlauf
  SCHARF=1 python3 automation/fr_zoll_text_0312.py     # registriert, liest zurück
  SCHARF=1 python3 automation/fr_zoll_text_0312.py --zurueck
  python3 automation/fr_zoll_text_0312.py --pruefen    # eine Zeile «FR-ZOLL: …» (nur lesen)
  python3 automation/fr_zoll_text_0312.py --selbsttest
"""
import json
import os
import re
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
LISTE = os.path.join(REPO, "dropship", "fr-zoll-text-0312-liste.json")
RID = "gid://shopify/OnlineStoreThemeLocaleContent/214565814663"

L = '<a href="{{ link }}">'
TABELLE = {   # deutscher Wortlaut → französischer Satz ohne Zollzusage
    "Preise in CHF.": "Prix en CHF.",
    "Preise in CHF. Versand wird beim Checkout berechnet.": "Prix en CHF. L’expédition est calculée lors du paiement.",
    "Preise in CHF. Rabatte und Versand werden beim Checkout berechnet.": "Prix en CHF. Les réductions et l’expédition sont calculées lors du paiement.",
    "Preise in CHF. Rabatte und " + L + "Versand</a> werden beim Checkout berechnet.": "Prix en CHF. Les réductions et l’" + '<a href="{{ link }}">' + "expédition</a> sont calculées lors du paiement.",
    "Preise in CHF. Steuern, Rabatte und Versand werden beim Checkout berechnet.": "Prix en CHF. Les taxes, les réductions et l’expédition sont calculées lors du paiement.",
    "Preise in CHF. Steuern, Rabatte und " + L + "Versand</a> werden beim Checkout berechnet.": "Prix en CHF. Les taxes, les réductions et l’" + '<a href="{{ link }}">' + "expédition</a> sont calculées lors du paiement.",
}

Q = 'query($i:ID!){ translatableResource(resourceId:$i){ translatableContent{ key value digest } translations(locale:"fr"){ key value outdated } } }'
M_REG = 'mutation($i:ID!,$t:[TranslationInput!]!){ translationsRegister(resourceId:$i, translations:$t){ userErrors{ message field } } }'


def plan(inhalt, uebersetzungen):
    """([(key, alt_fr, neu_fr, digest)], [Meldung]) — nur Schlüssel `content.*` mit deutschem «Preise in CHF.»-Anfang."""
    fr = {t["key"]: t for t in uebersetzungen}
    aus, meld = [], []
    for c in inhalt:
        k, de = c["key"], (c["value"] or "")
        if not k.startswith("content.") or not de.startswith("Preise in CHF."):
            continue
        neu = TABELLE.get(de)
        if neu is None:
            meld.append(f"{k}: deutscher Wortlaut nicht in der Tabelle ({de[:60]!r}) — übersprungen")
            continue
        alt = (fr.get(k) or {}).get("value")
        if alt == neu and not (fr.get(k) or {}).get("outdated"):
            continue
        aus.append((k, alt, neu, c["digest"]))
    return aus, meld


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:90]!r} ≠ {str(soll)[:90]!r}")
    inh = [{"key": "content.duties_included", "value": "Preise in CHF.", "digest": "d1"},
           {"key": "content.x_html", "value": "Preise in CHF. Rabatte und " + L + "Versand</a> werden beim Checkout berechnet.", "digest": "d2"},
           {"key": "content.taxes_at_checkout_shipping_at_checkout_without_policy", "value": "Steuern, Rabatte und Versand werden beim Checkout berechnet.", "digest": "d3"},
           {"key": "content.unbekannt", "value": "Preise in CHF. Etwas ganz anderes.", "digest": "d4"},
           {"key": "shopify.checkout.x", "value": "Preise in CHF.", "digest": "d5"}]
    tr = [{"key": "content.duties_included", "value": "Frais de douane inclus.", "outdated": False}]
    aus, meld = plan(inh, tr)
    gleich("zwei Schlüssel geplant", [a[0] for a in aus], ["content.duties_included", "content.x_html"])
    gleich("Zoll-Zusage weg", all("douane" not in a[2].lower() for a in aus), True)
    gleich("alter Wert gemerkt", aus[0][1], "Frais de douane inclus.")
    gleich("unbekannter Wortlaut gemeldet, nicht geplant", len(meld) == 1 and "unbekannt" in meld[0], True)
    gleich("Steuern-am-Checkout-Satz und fremde Namensräume bleiben", len(aus), 2)
    gleich("Link-Platzhalter erhalten", L in aus[1][2], True)
    gleich("kein «tu»-Ton", any(" tu " in v or "ton " in v for v in TABELLE.values()), False)
    gleich("alle Sätze nennen CHF und keine Zollzusage", all(v.startswith("Prix en CHF") and "douane" not in v.lower() and "incl" not in v.lower() for v in TABELLE.values()), True)
    gleich("zweiter Lauf: nichts mehr zu tun", plan(inh, [{"key": "content.duties_included", "value": "Prix en CHF.", "outdated": False},
                                                      {"key": "content.x_html", "value": TABELLE[inh[1]["value"]], "outdated": False}])[0], [])
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from kaufwille_zeile import gql
    scharf = os.environ.get("SCHARF") == "1"
    r = gql(Q, {"i": RID})["translatableResource"]
    if "--pruefen" in argv:
        aus, meld = plan(r["translatableContent"], r["translations"])
        print("FR-ZOLL: " + ("alle Sätze ohne Zollzusage" if not aus and not meld else f"{len(aus)} noch mit Zollzusage/veraltet, {len(meld)} unbekannt"))
        return 0 if not aus else 1
    if "--zurueck" in argv:
        if not os.path.exists(LISTE):
            print("keine Liste — nichts zurückzusetzen")
            return 0
        alt = json.load(open(LISTE))
        dig = {c["key"]: c["digest"] for c in r["translatableContent"]}
        tr = [{"locale": "fr", "key": e["key"], "value": e["alt"], "translatableContentDigest": dig[e["key"]]} for e in alt if e["alt"] and e["key"] in dig]
        print(f"{len(tr)} Übersetzungen auf den alten Stand zurück", "(TROCKEN)" if not scharf else "")
        if scharf and tr:
            rr = gql(M_REG, {"i": RID, "t": tr})["translationsRegister"]
            print("userErrors:", rr["userErrors"])
            return 1 if rr["userErrors"] else 0
        return 0
    aus, meld = plan(r["translatableContent"], r["translations"])
    for m in meld:
        print("·", m)
    print(f"{len(aus)} Übersetzung(en) geplant")
    for k, alt, neu, d in aus:
        print(f"  {k}\n     alt: {(alt or '—')[:90]}\n     neu: {neu[:90]}")
    if not scharf or not aus:
        print("TROCKEN — SCHARF=1 registriert" if aus else "nichts zu tun")
        return 0
    if not os.path.exists(LISTE):
        json.dump([{"key": k, "alt": alt} for k, alt, neu, d in aus], open(LISTE, "w"), ensure_ascii=False, indent=1)
    tr = [{"locale": "fr", "key": k, "value": neu, "translatableContentDigest": d} for k, alt, neu, d in aus]
    for i in range(0, len(tr), 8):
        rr = gql(M_REG, {"i": RID, "t": tr[i:i + 8]})["translationsRegister"]
        if rr["userErrors"]:
            print("FEHLER", rr["userErrors"])
            return 2
    ok = False
    for _ in range(6):
        time.sleep(2.5)
        r2 = gql(Q, {"i": RID})["translatableResource"]
        have = {t["key"]: t for t in r2["translations"]}
        ok = all(have.get(k, {}).get("value") == neu and not have[k]["outdated"] for k, alt, neu, d in aus)
        if ok:
            break
    print("RÜCKGELESEN ✓" if ok else "⚠️ RÜCKLESEN FEHLT")
    return 0 if ok else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
