#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""einvarianten_text_1712.py — «Erhältlich in Schwarz, Weiss, Pink, Lila» ohne Auswahl im Shop (17.12.2026, dropship/EINVARIANTEN-CJ-1712.md).

KLASSE: Der Produkttext (aus dem CJ-Datenblatt geschrieben) verspricht mehrere Farben/Grössen, das Shopprodukt hat aber nur EINE Variante.
Die Kundin kann nichts wählen und bekommt, was CJ gerade schickt (#1067 Powerbank: Text «Schwarz, Weiss, Pink, Lila», geliefert Weiss).

REGEL je Fundstelle (Absatz/Listenpunkt mit Versprechen, Erkennung `versprechen_saetze`):
  · belegte Zuordnung (dropship/_cj_varianten_zuordnung.tsv) UND der Listenpunkt ist nur die Farbliste UND die Farbe der zugeordneten
    CJ-Variante ist eindeutig übersetzbar → Listenpunkt wird «Farbe: <gelieferte Farbe>».
  · sonst: Satz bzw. Listenpunkt entfernen (Rest des Absatzes bleibt). Steht der Satz nicht wörtlich im HTML → überspringen (von Hand).
Nur AKTIVE Produkte mit genau einer Variante. Deckel 60 Produkte je Lauf. Vorher Sicherung (dropship/_einvarianten_text_vor_1712.json, ergänzt, nie
überschrieben), nach dem Schreiben zurücklesen.

  python3 automation/einvarianten_text_1712.py --dry  --ids datei.txt   # zeigt nur
  python3 automation/einvarianten_text_1712.py --scharf --ids datei.txt # schreibt (höchstens DECKEL)
  python3 automation/einvarianten_text_1712.py --zurueck <gid>          # stellt die Sicherung eines Produkts wieder her
  python3 automation/einvarianten_text_1712.py --selbsttest
"""
import html
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
SICHERUNG = os.path.join(REPO, "dropship", "_einvarianten_text_vor_1712.json")
CACHE = os.path.join(REPO, "dropship", "_einvarianten_cj_cache.json")
ZUORDNUNG = os.path.join(REPO, "dropship", "_cj_varianten_zuordnung.tsv")
DECKEL = int(os.environ.get("DECKEL", "60"))

FARBE_DE = r"(Schwarz|Weiss|Weiß|Pink|Rosa|Lila|Violett|Rot|Blau|Grün|Gelb|Orange|Grau|Braun|Beige|Gold|Silber|Roségold|Rosegold|Khaki|Navy|Türkis|Creme|Champagner|Bunt|Transparent|Hellgrau|Dunkelblau|Hellblau|Dunkelgrün|Mint|Bordeaux|Weinrot|Apricot|Kaffee|Camel)"
ANKER = re.compile(r"(?:[Ee]rhältlich|[Vv]erfügbar|[Ll]ieferbar)\s+(?:in|als)\b")
MEHR = re.compile(r"\b(verschiedenen|mehreren|vielen|zahlreichen|unterschiedlichen|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|\d{1,3})\s+"
                  r"(Farben|Farbtönen|Farbvarianten|Farbkombinationen|Grössen|Größen|Ausführungen|Varianten|Designs|Modellen|Mustern|Längen|Formaten|Kapazitäten)\b")
LISTE = re.compile(r"[,/]|\b(und|oder|sowie|bis)\b")
ABK = re.compile(r"\b(?:z\.\s?B|u\.\s?a|d\.\s?h|bzw|ca|inkl|evtl|max|min|Nr|Stk|St|vgl|usw|etc)\.", re.I)
INHALT = re.compile(r"(enthält|Set\b|Palette|inklusive|Lieferumfang|Packung|besteht aus)")


def versprechen_saetze(t):
    """Sätze eines Klartexts, die mehrere wählbare Ausführungen versprechen."""
    tr = []
    # Abkürzungen schützen («(z.B. M, L)» darf den Satz nicht teilen — sonst bleibt «M, L) …» als Rest stehen)
    geschuetzt = ABK.sub(lambda m: m.group(0).replace(".", "\u2024"), t)
    for s in [x.replace("\u2024", ".") for x in re.split(r"(?<=[.!?])\s+", geschuetzt)]:
        a = ANKER.search(s)
        if a:
            rest = s[a.end():a.end() + 160]
            if MEHR.search(rest) or (LISTE.search(rest) and len(re.findall(FARBE_DE, rest)) >= 2) or re.search(r"\b(Farben|Grössen|Größen)\b", rest):
                tr.append(s)
                continue
        m = MEHR.search(s)
        if m and re.search(r"(erhältlich|verfügbar|gibt es|wählbar|zur Auswahl|wähle|wählen)", s, re.I) and not INHALT.search(s):
            if not (m.group(1).isdigit() and int(m.group(1)) < 2):
                tr.append(s)
                continue
        if re.match(r"^\s*Farben\s*:", s) and len(re.findall(FARBE_DE, s)) >= 2:
            tr.append(s)
    return tr


def _klartext(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h or ""))).strip()


def fundstellen(h):
    """[(start, ende, tag, innen, klartext, saetze)] für <li>/<p> mit Versprechen."""
    out = []
    for m in re.finditer(r"<(li|p)\b[^>]*>(.*?)</\1>", h or "", re.S | re.I):
        t = _klartext(m.group(2))
        ss = versprechen_saetze(t)
        if ss:
            out.append((m.start(), m.end(), m.group(1).lower(), m.group(2), t, ss))
    return out


_FARBE = None


def _farbtabelle():
    """FARBE aus automation/variantenwerte_deutsch.py (per ast — das Modul öffnet beim Import das Shop-Token)."""
    global _FARBE
    if _FARBE is None:
        import ast
        baum = ast.parse(open(os.path.join(HIER, "variantenwerte_deutsch.py"), encoding="utf-8").read())
        for k in baum.body:
            if isinstance(k, ast.Assign) and any(getattr(t, "id", "") == "FARBE" for t in k.targets):
                _FARBE = ast.literal_eval(k.value)
    return _FARBE


def _farbe_de(variant_key):
    """'White-20000 MA' → 'Weiss' (nur wenn genau EIN Teil eine bekannte Farbe ist)."""
    teile = [t.strip().lower() for t in str(variant_key or "").split("-")]
    FARBE = _farbtabelle()
    treffer = [FARBE[t] for t in teile if t in FARBE]
    return treffer[0] if len(treffer) == 1 else None


def umbauen(h, gelieferte_farbe=None):
    """→ (neues_html, [Aktionen], [übersprungen]). Arbeitet von hinten nach vorn, damit die Positionen stimmen."""
    aktionen, uebersprungen = [], []
    neu = h
    for st, en, tag, innen, t, ss in sorted(fundstellen(h), key=lambda x: -x[0]):
        ganz = len(ss) == 1 and ss[0].strip(" .") == t.strip(" .")
        if ganz and tag == "li" and gelieferte_farbe and re.search(FARBE_DE, t) and not MEHR.search(t):
            neu = neu[:st] + f"<li>Farbe: {html.escape(gelieferte_farbe, quote=False)}</li>" + neu[en:]
            aktionen.append(f"ersetzt «{t}» → «Farbe: {gelieferte_farbe}»")
            continue
        if ganz:
            neu = neu[:st] + neu[en:]
            aktionen.append(f"entfernt {tag} «{t}»")
            continue
        block = neu[st:en]
        ok = True
        for s in ss:
            for form in (s, html.escape(s, quote=False)):
                if form in block:
                    block = block.replace(form, "", 1)
                    break
            else:
                ok = False
        if not ok:
            uebersprungen.append(f"{tag} «{t[:80]}» (Satz nicht wörtlich im HTML)")
            continue
        block = re.sub(r"[ \t]{2,}", " ", block)
        block = re.sub(r"\s+(</(?:p|li)>)$", r"\1", block)
        if not _klartext(re.sub(r"^<[^>]+>|</[^>]+>$", "", block)):
            block = ""
        neu = neu[:st] + block + neu[en:]
        aktionen.append(f"Satz entfernt «{'» «'.join(x[:70] for x in ss)}»")
    neu = re.sub(r"<ul\b[^>]*>\s*</ul>", "", neu)
    return neu, aktionen, uebersprungen


def zuordnung():
    z = {}
    if os.path.exists(ZUORDNUNG):
        for zeile in open(ZUORDNUNG, encoding="utf-8"):
            f = zeile.rstrip("\n").split("\t")
            if not zeile.startswith("#") and len(f) >= 2 and f[1].strip():
                z[f[0].strip().upper()] = f[1].strip()
    return z


def variant_key_fuer(sku, vid):
    """variantKey der zugeordneten vid aus dem CJ-Cache (kein CJ-Aufruf)."""
    try:
        pids = json.load(open(CACHE, encoding="utf-8")).get("pids") or {}
    except OSError:
        return None
    for e in pids.values():
        if (e.get("sku") or "").upper() == sku.upper():
            for v in e.get("varianten") or []:
                if (v.get("vid") or "") == vid:
                    return v.get("variantKey")
    return None


Q_PROD = "query($id:ID!){product(id:$id){id handle status variantsCount{count} variants(first:1){nodes{sku}} descriptionHtml}}"
M_UPD = "mutation($p:ProductUpdateInput!){productUpdate(product:$p){product{id descriptionHtml} userErrors{field message}}}"


def lauf(ids, scharf):
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    sich = json.load(open(SICHERUNG, encoding="utf-8")) if os.path.exists(SICHERUNG) else {}
    zuo = zuordnung()
    geschrieben, protokoll = 0, []
    for gid in ids:
        if geschrieben >= DECKEL:
            protokoll.append({"id": gid, "ergebnis": "Deckel erreicht"})
            continue
        p = gql(Q_PROD, {"id": gid})["product"]
        if not p or p["status"] != "ACTIVE" or p["variantsCount"]["count"] != 1:
            protokoll.append({"id": gid, "ergebnis": "nicht aktiv/mehrere Varianten — übersprungen"})
            continue
        sku = ((p["variants"]["nodes"] or [{}])[0].get("sku") or "").strip()
        farbe = None
        if sku.upper() in zuo:
            farbe = _farbe_de(variant_key_fuer(sku, zuo[sku.upper()]))
        neu, akt, ueb = umbauen(p["descriptionHtml"], farbe)
        eintrag = {"id": gid, "handle": p["handle"], "sku": sku, "zuordnung": sku.upper() in zuo, "aktionen": akt, "uebersprungen": ueb}
        if not akt or neu == p["descriptionHtml"]:
            eintrag["ergebnis"] = "nichts zu tun"
            protokoll.append(eintrag)
            continue
        if scharf:
            if gid not in sich:
                sich[gid] = {"handle": p["handle"], "descriptionHtml": p["descriptionHtml"]}
                json.dump(sich, open(SICHERUNG, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            d = gql(M_UPD, {"p": {"id": gid, "descriptionHtml": neu}})["productUpdate"]
            if d["userErrors"]:
                eintrag["ergebnis"] = f"Fehler {d['userErrors']}"
            else:
                zur = gql(Q_PROD, {"id": gid})["product"]["descriptionHtml"]
                rest = fundstellen(zur)
                eintrag["ergebnis"] = "geschrieben, zurückgelesen" + (f" — {len(rest)} Fundstelle(n) bleiben (übersprungen)" if rest else "")
                eintrag["zurueckgelesen_gleich"] = zur == neu
                geschrieben += 1
        else:
            eintrag["ergebnis"] = "DRY"
        protokoll.append(eintrag)
    return geschrieben, protokoll


KANARIEN_HTML = [
    # (Name, HTML, Farbe, erwartetes HTML-Stück das NICHT mehr da sein darf, Stück das bleiben/entstehen muss)
    ("#1067 Liste → Farbe", "<ul>\n<li>LED</li>\n<li>Erhältlich in Schwarz, Weiss, Pink, Lila</li>\n</ul>", "Weiss", "Pink, Lila", "<li>Farbe: Weiss</li>"),
    ("Liste ohne Zuordnung → weg", "<ul>\n<li>LED</li>\n<li>Erhältlich in Schwarz, Weiss, Pink, Lila</li>\n</ul>", None, "Erhältlich", "<li>LED</li>"),
    ("Abkürzung z.B. teilt nicht", "<p>Warm. In verschiedenen Grössen erhältlich (z.B. M, L und XL). Waschbar.</p>", None, "M, L und XL", "Waschbar."),
    ("Satz im Absatz", "<p>Der Schal hält warm. Er ist in vielen Farben erhältlich. Waschbar bei 30 Grad.</p>", None, "vielen Farben", "Waschbar bei 30 Grad."),
    ("Grössenliste mit Zuordnung → weg (keine Farbe)", "<ul><li>Erhältlich in den Grössen XS, S, M, L</li><li>Baumwolle</li></ul>", "Weiss", "Grössen XS", "<li>Baumwolle</li>"),
    ("Palette bleibt", "<p>Die Palette enthält eine Auswahl von acht Farben zur Wahl.</p>", None, None, "acht Farben"),
    ("einzelne Farbe bleibt", "<ul><li>Erhältlich in Schwarz</li></ul>", None, None, "Erhältlich in Schwarz"),
    ("einzige Zeile → leere Liste weg", "<h3>X</h3><ul><li>Verfügbar in Grün, Weiss und Schwarz</li></ul>", None, "<ul>", "<h3>X</h3>"),
]


def selbsttest():
    f = 0
    for name, h, farbe, weg, bleibt in KANARIEN_HTML:
        neu, akt, ueb = umbauen(h, farbe)
        if (weg and weg in neu) or (bleibt and bleibt not in neu):
            f += 1
            print(f"  ✗ {name}: {neu!r} ({akt}, {ueb})")
    try:
        if _farbe_de("White-20000 MA") != "Weiss" or _farbe_de("Black-White") is not None or _farbe_de("Style 1") is not None:
            f += 1
            print("  ✗ _farbe_de")
    except Exception as e:
        f += 1
        print(f"  ✗ _farbe_de: {e}")
    print(f"Selbsttest: {len(KANARIEN_HTML) + 1 - f}/{len(KANARIEN_HTML) + 1} ok")
    return f == 0


def main(argv):
    if "--selbsttest" in argv:
        return 0 if selbsttest() else 1
    if not selbsttest():
        return 3
    if "--zurueck" in argv:
        sys.path.insert(0, HIER)
        from kaufwille_zeile import gql
        gid = argv[argv.index("--zurueck") + 1]
        s = json.load(open(SICHERUNG, encoding="utf-8"))[gid]
        d = gql(M_UPD, {"p": {"id": gid, "descriptionHtml": s["descriptionHtml"]}})["productUpdate"]
        print(d["userErrors"] or f"zurück: {s['handle']}")
        return 0
    ids = [z.strip() for z in open(argv[argv.index("--ids") + 1]) if z.strip() and not z.lstrip().startswith("#")]
    n, prot = lauf(ids, "--scharf" in argv)
    for e in prot:
        print(json.dumps(e, ensure_ascii=False))
    print(f"FERTIG: {n} geschrieben ({'SCHARF' if '--scharf' in argv else 'DRY'}), {len(prot)} geprüft")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
