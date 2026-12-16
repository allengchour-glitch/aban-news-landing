#!/usr/bin/env python3
"""seo_preis_wache.py — Preise in SEO-Titel/Meta stimmen mit den Variantenpreisen überein (16.12.2026).

ANLASS: HYPD-Messung 16.12. — der Rizinusöl-Wickel (Pos. 8, CTR 1 % auf «rizinusöl wickel») bekam einen SEO-Titel
mit Preis («… Set ab CHF 16.90»). Ein Preis im Suchergebnis veraltet still, sobald jemand den Variantenpreis ändert
(Repricer, Aktion). Diese Wache prüft (dazu Länge: Titel ≤65, Meta ≤160) jedes Produkt in `dropship/_seo_preis_produkte.txt`: jeder «CHF xx.xx» in
seo.title / seo.description (DE) und meta_title / meta_description (FR) muss einem aktuellen Variantenpreis
entsprechen; «ab CHF x» muss der kleinste Preis sein.

Aufruf: --pruefen (Exit 1 bei Abweichung, eine Zeile je Befund) · --selbsttest (ohne Netz).
Schreibt NICHTS. Neue Produkte mit Preis im SEO-Text: Produkt-GID in die Liste eintragen.
"""
import os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
LISTE = os.path.join(HIER, "..", "dropship", "_seo_preis_produkte.txt")
PREIS = re.compile(r"(ab|dès)?\s*CHF\s*(\d+(?:\.\d{2})?)", re.I)


def befunde(texte, preise):
    """texte: {name: str}; preise: Liste float. Liefert Liste Befund-Strings."""
    out = []
    if not preise:
        return ["keine Variantenpreise"]
    mini = min(preise)
    for name, t in texte.items():
        # Länge (Prüfer 16.12.: Bauer-Meta hatte 166/185 Zeichen, Google schneidet ab)
        grenze = 65 if name.endswith("title") else 160
        if t and len(t) > grenze:
            out.append(f"{name}: {len(t)} Zeichen > {grenze}")
        for m in PREIS.finditer(t or ""):
            wert = float(m.group(2))
            # Versand-/Schwellenwerte sind keine Produktpreise
            nach = (t[m.end():m.end() + 25] + " " + t[max(0, m.start() - 25):m.start()]).lower()
            if any(w in nach for w in ("versand", "gratis", "livraison", "port")):
                continue
            if m.group(1) and abs(wert - mini) > 0.001:
                out.append(f"{name}: «ab CHF {wert:.2f}», kleinster Preis {mini:.2f}")
            elif not m.group(1) and not any(abs(wert - p) < 0.001 for p in preise):
                out.append(f"{name}: CHF {wert:.2f} ist kein Variantenpreis")
    return out


def selbsttest():
    p = [16.9, 17.9, 22.9]
    assert befunde({"t": "Wickel · Set ab CHF 16.90"}, p) == []
    assert befunde({"t": "Set ab CHF 15.90"}, p)
    assert befunde({"d": "Set CHF 22.90. Versand CH ab CHF 4.90."}, p) == []
    assert befunde({"d": "Set CHF 21.90."}, p)
    assert befunde({"fr": "set dès CHF 16.90"}, p) == []
    assert befunde({"fr": "Livraison en Suisse dès CHF 4.90."}, p) == []
    assert befunde({"seo.description": "x" * 161}, p)
    assert befunde({"seo.title": "x" * 66}, p)
    print("SEO-PREIS-TEST: ok")


def pruefen():
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    ids = [z.split("#")[0].strip() for z in open(LISTE, encoding="utf-8")] if os.path.exists(LISTE) else []
    ids = [i for i in ids if i]
    fehl = 0
    for gid in ids:
        d = gql('{product(id:"%s"){title status seo{title description} variants(first:100){nodes{price}} '
                'translations(locale:"fr"){key value}}}' % gid)
        p = (d or {}).get("product")
        if not p:
            print(f"SEO-PREIS: ⚠️ {gid} nicht lesbar"); fehl += 1; continue
        if p["status"] != "ACTIVE":
            continue
        preise = [float(v["price"]) for v in p["variants"]["nodes"]]
        tr = {t["key"]: t["value"] for t in p.get("translations") or []}
        texte = {"seo.title": p["seo"]["title"], "seo.description": p["seo"]["description"],
                 "fr.meta_title": tr.get("meta_title"), "fr.meta_description": tr.get("meta_description")}
        for b in befunde(texte, preise):
            print(f"SEO-PREIS: ⚠️ {p['title'][:50]} — {b}"); fehl += 1
    print(f"SEO-PREIS: {len(ids)} Produkt(e) geprüft, {fehl} Befund(e)")
    return 1 if fehl else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv:
        selbsttest(); sys.exit(0)
    sys.exit(pruefen())
