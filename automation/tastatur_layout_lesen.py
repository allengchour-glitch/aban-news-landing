#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tastatur_layout_lesen.py — welche Tastaturen liefert CJ mit fremder Beschriftung? (27.12.2026). Liest nur, ändert nichts im Shop.

ANLASS: «USB-Gaming-Tastatur AK-600» stand vorn in PC-Gaming (Seite, die ChatGPT oft empfiehlt). CJ nennt als einzige Ausführung «AK-600 Russian Version»,
unser Text behauptete US-Layout. Auf Entwurf gesetzt (Marke gesperrt-layout-fremd). Ob es weitere gibt, steht nur im CJ-Datenblatt.

  python3 automation/tastatur_layout_lesen.py            # fehlende Datenblätter lesen (10 Punkte je Produkt) → dropship/tastatur-layout-2712/cj.jsonl
  python3 automation/tastatur_layout_lesen.py --treffer  # Treffer aus dem Ledger zeigen (ohne Netz)
  python3 automation/tastatur_layout_lesen.py --pruefen  # Exit 0 = jede Tastatur der Liste hat eine Zeile
  python3 automation/tastatur_layout_lesen.py --selbsttest
Wiederholbar: Was im Ledger steht, wird nicht noch einmal gefragt; «nicht erreicht» wird nicht quittiert."""
import json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HIER)
ORDNER = os.path.join(REPO, "dropship", "tastatur-layout-2712"); LISTE = os.path.join(ORDNER, "liste.json"); LEDGER = os.path.join(ORDNER, "cj.jsonl")
SPRACHE = r"(?:russian|cyrillic|ukrainian|arabic|hebrew|persian|farsi|korean|thai|japanese|greek|turkish|spanish|french|azerty|portuguese|italian|nordic)"
LUECKE = r"(?:[\s/,&+():-]|\b(?:and|or|english|us|uk|german|language|black|white|backlit|wired|wireless|full|standard)\b){0,10}"   # nur Füllwörter, sonst trifft «French fries keycap»
FREMD = re.compile(rf"\b{SPRACHE}\b{LUECKE}\b(?:version|layout|keyboards?|letters?|characters?|alphabet|keycaps?|printing|print|keys?)\b"
                   rf"|\b(?:version|layout|language|letters?|printing)\b{LUECKE}\b{SPRACHE}\b", re.I)


def klar(t):
    import html
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(str(t or "")))).strip()


def treffer(zeile):
    """[(Ort, Textstelle)] — Name, Beschreibung und jede Variante getrennt, damit man sieht, ob nur EINE Ausführung betroffen ist."""
    aus = []
    for ort, t in [("Name", zeile.get("name")), ("Text", zeile.get("text"))] + [("Variante", v) for v in zeile.get("varianten") or []]:
        for m in FREMD.finditer(klar(t)):
            aus.append((ort, klar(t)[max(0, m.start() - 40):m.end() + 40])); break
        else:
            if ort == "Variante" and re.search(rf"\b{SPRACHE}\b", klar(t), re.I):
                aus.append((ort, klar(t)))
    return aus


def ledger():
    return {json.loads(z)["id"]: json.loads(z) for z in open(LEDGER, encoding="utf-8") if z.strip()} if os.path.exists(LEDGER) else {}


def main():
    liste = json.load(open(LISTE, encoding="utf-8")); da = ledger()
    fehlt = [p for p in liste if p["id"] not in da]
    if "--pruefen" in sys.argv:
        print(f"TASTATUR-LAYOUT: {len(liste) - len(fehlt)} von {len(liste)} gelesen"); return 0 if not fehlt else 1
    if "--treffer" not in sys.argv:
        sys.path.insert(0, HIER)
        import cj_stecker_pruefen as c
        for p in fehlt:
            url = c.cj_url(p["sku"])
            if not url:
                z = {"id": p["id"], "titel": p["titel"], "sku": p["sku"], "stand": "keine-cj-nummer"}
            else:
                r = c.cj(url)
                if r is None:
                    continue                                   # nicht erreicht = nicht quittiert
                d = r.get("data") or {}
                z = {"id": p["id"], "titel": p["titel"], "sku": p["sku"], "stand": "ok" if d else f"cj-{r.get('code')}", "name": d.get("productNameEn"),
                     "text": klar(d.get("description"))[:4000], "varianten": [v.get("variantNameEn") or v.get("variantKey") for v in d.get("variants") or []][:60]}
            with open(LEDGER, "a", encoding="utf-8") as f:
                f.write(json.dumps(z, ensure_ascii=False) + "\n")
        da = ledger()
    n = 0
    for z in da.values():
        t = treffer(z)
        if t:
            n += 1; print(f"• {z['id']} {z['titel'][:60]} · {len(z.get('varianten') or [])} Ausf. · " + " | ".join(f"{o}: {s}" for o, s in t[:3])[:420])
    print(f"TASTATUR-LAYOUT: {len(da)} von {len(liste)} gelesen · {n} mit fremder Beschriftung im CJ-Datenblatt")
    return 0


def selbsttest():
    f = [({"text": "Color Special: AK-600 Russian Version Package: Gaming keyboard*1"}, 1), ({"text": "Layout: English/Russian/Spanish"}, 1), ({"name": "Russian keyboard film"}, 1),
         ({"varianten": ["K68 Black Russian", "K68 Black English"]}, 1), ({"text": "104 keys, US layout, black, made for Russia market shipping"}, 0), ({"text": "Japanese style design desk mat"}, 0),
         ({"name": "Gaming keyboard", "varianten": ["Black", "White"]}, 0), ({"text": "French fries keycap toy"}, 0), ({"text": "Hebrew letters printed on keys"}, 1)]
    rot = [x for x, n in f if (len(treffer(x)) > 0) != bool(n)]
    print(f"Selbsttest: {len(f) - len(rot)}/{len(f)}" + (f" · falsch: {rot}" if rot else "")); return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else main())
