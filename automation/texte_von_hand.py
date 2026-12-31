#!/usr/bin/env python3
"""texte_von_hand.py — von Hand (oder nach Bildprüfung) geschriebene Produkttexte sicher in den Shop bringen (28.12.2026).

Eine Zeile JSON je Artikel: {"id", "titel"?, "kopf"?, "punkte"?: [..], "wissen"?: [[Stichwort, Satz], ..], "seo_titel"?, "seo_text"?, "ersetzen"?: [[alt, neu], ..], "fakten"?: {"Material": "Keramik", "Masse": ""}, "nur_tags"?: true}
 · fakten ändert Zeilen unter «Produktdetails» nach ihrem Stichwort: neuer Wert oder "" = Zeile weg (28.12.2026: «Material: Glas» stand unter einem Keramikteller).
 · Der Text wird immer frisch gelesen (nie aus einem Export). Ersetzt wird nur der Textkopf: alles vor dem Faktenblock, dem Sorglos-Kasten oder «Versand & Lieferung». Der Lieferzeit-Balken bleibt.
 · Steht im alten Kopf eine Tabelle oder ein Bild, bricht der Artikel ab («von Hand»); mit "tabelle_weg": true gewollt. Eine erkannte Grössentabelle (lx-groesse, ls-masstabelle, Überschrift «Grössentabelle») bleibt unter dem neuen Text stehen.
 · "zusatz": "Satz" hängt einen Satz ans Ende des Textkopfs, der übrige Text bleibt.
 · Ein Wert unter "fakten", dessen Zeile fehlt, wird ergänzt; ohne Block «Produktdetails» wird er ausgelassen.
 · Vorher Sicherung nach dropship/texte-von-hand/sicherung.jsonl, danach Rücklesen. Zweiter Lauf = «schon so».
    python3 automation/texte_von_hand.py --selbsttest
    python3 automation/texte_von_hand.py DATEI.jsonl            # Probelauf
    SCHARF=1 [WORKER=4] python3 automation/texte_von_hand.py DATEI.jsonl   # schreiben (Textschloss /tmp/lock_produkttext.lock); WORKER = Artikel gleichzeitig
    python3 automation/texte_von_hand.py --zurueck ID,ID        # letzte Sicherung zurück
"""
import fcntl
import html as H
import json
import os
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
from seo_titel_grenze import MARKE as SHOP_MARKE                                          # noqa: E402  () = ohne Shop-Zusatz (Autopilot auf main ist repariert)
SICHER = os.path.join(os.path.dirname(HIER), "dropship", "texte-von-hand", "sicherung.jsonl")
ENDEN = ('<div class="ls-produktdetails"', "<!-- ls-fakten-v1 -->", '<div class="ls-fakten"', '<div style="background:#f7faf7', "<h3>Versand &amp; Lieferung</h3>", "<h3>Versand & Lieferung</h3>")
ENDEN_CH = ("<h4>Details</h4>", "<h4>Warum bei LuxeStyle kaufen?</h4>")   # Artikel ab Schweizer Lager haben keinen Faktenblock; ohne diese Marke würden Details, Versandkasten und Warnhinweise mit ersetzt (28.12.2026)
OHNE = lambda t: re.sub(r"\s+", "", t)
SCHLOSS = threading.Lock()   # eine Sicherungszeile ist länger als der Schreibpuffer: ohne Schloss mischen sich gleichzeitige Zeilen
BALKEN = re.compile(r'^\s*<p class="ls-liefer".*?</p>\s*', re.S)
MARKE = "<!-- ls-var-v1 -->"
WASSER = re.compile(r"<!-- lx-wasser-1612 -->\s*<p>.*?</p>", re.S)   # belegter Datenblatt-Stand (uhren_wasser_beleg.py) — bleibt beim Ersetzen des Kopfes stehen
FRAGE = "query($i:ID!){product(id:$i){id title status tags descriptionHtml seo{title description}}}"


def fest(alt_kopf, z):
    """Der Wasserschutz-Absatz aus dem alten Kopf, ausser der neue Kopf sagt selbst etwas zum Wasserschutz."""
    w = WASSER.search(alt_kopf)
    return w.group(0) if w and "Wasserschutz" not in z.get("kopf", "") else ""


def baue(z, wasser=""):
    li = lambda x: f"<li>{x}</li>"
    t = (z["kopf"] if z["kopf"].lstrip().startswith("<") else f'<p>{z["kopf"]}</p>') + wasser
    if z.get("punkte"):
        t += "\n<h3>Das zeichnet es aus</h3><ul>\n" + "\n".join(map(li, z["punkte"])) + "\n</ul>"
    if z.get("wissen"):
        t += "\n<h3>Das solltest du vor dem Kauf wissen</h3><ul>\n" + "\n".join(li(f"<strong>{a}:</strong> {b}") for a, b in z["wissen"]) + "\n</ul>"
    return t


MASSBLOCK = re.compile(r'<!-- lx-groesse-v1 -->\s*<div class="lx-groesse".*?</table>\s*</div>\s*(?:<p\b[^>]*>.*?</p>\s*)?</div>|<div class="ls-masstabelle">.*?</div>\s*<!--/ls-masstabelle-->|(?:<h[34]>[^<]*(?:Grössentabelle|Masse)[^<]*</h[34]>\s*)<table\b.*?</table>', re.S)


def neuer_text(alt, z):
    """→ (neuer Text, Grund). Grund gesetzt = nicht schreiben."""
    neu = alt
    if z.get("kopf"):
        b = BALKEN.match(alt)
        a = b.end() if b else 0
        k = min([alt.index(e, a) for e in ENDEN if e in alt[a:]] or [alt.index(e, a) for e in ENDEN_CH if e in alt[a:]] or [len(alt)])
        masse = "" if z.get("tabelle_weg") else "\n".join(MASSBLOCK.findall(alt[a:k])); rest = MASSBLOCK.sub("", alt[a:k])         # die Grössentabelle bleibt unter dem neuen Text stehen
        if not z.get("tabelle_weg") and (re.search(r"<(?:table|img|iframe|video)\b", rest, re.I) or masse and "<div" in rest):
            return alt, "Tabelle oder Bild im alten Kopf"
        neu = alt[:a] + (MARKE if MARKE in alt[a:k] else "") + baue(z, fest(alt[a:k], z)) + "\n" + (masse + "\n" if masse else "") + alt[k:]
    if z.get("zusatz") and z["zusatz"] not in H.unescape(neu):                            # ein Satz am Ende des Textkopfs, der alte Text bleibt (31.12.2026: «Abgebildet ist Schwarz …»)
        b = BALKEN.match(neu); a = b.end() if b else 0
        k = min([neu.index(e, a) for e in ENDEN if e in neu[a:]] or [neu.index(e, a) for e in ENDEN_CH if e in neu[a:]] or [len(neu)])
        neu = neu[:k].rstrip() + f'\n<p>{H.escape(z["zusatz"], quote=False)}</p>\n' + neu[k:]
    for x, y in z.get("ersetzen") or []:
        if x not in neu and (re.search(r"\w{3}", y) and y in neu if y else bool(z.get("kopf")) and OHNE(baue(z, fest(alt, z))) in OHNE(alt)):   # schon ersetzt (ein kurzer Ersatz wie «.» beweist nichts); eine Streichung gilt nur als erledigt, wenn auch der neue Kopf schon steht
            continue
        if neu.count(x) != 1:
            return alt, f"«{x[:40]}» {neu.count(x)}× gefunden"
        neu = neu.replace(x, y)
    if z.get("fakten"):
        neu, grund = fakten_aendern(neu, z["fakten"])
        if grund: return alt, grund
    return neu, ""


def fakten_aendern(text, F):
    """→ (Text, Grund). Zeilen im Block «Produktdetails» nach Stichwort ändern oder streichen; ist danach keine Zeile mehr da, fällt der ganze Block weg."""
    m = re.search(r'<div class="ls-produktdetails"[^>]*>.*?</div>', text, re.S) or re.search(r'<div class="ls-fakten"[^>]*>.*?</div>', text, re.S) or re.search(r'<div class="ls-feed-details"[^>]*>.*?</div>', text, re.S)       # ls-fakten = ältere Tabelle «Technische Daten»
    if not m: return text, ""                                                             # ohne Block gibt es nichts zu berichtigen, der Text darüber stimmt trotzdem
    b = m.group(0)
    for name, wert in F.items():
        n_klar = H.escape(name, quote=False); n = re.escape(n_klar); w = H.escape(str(wert).strip(), quote=False)
        muster = (rf"(\s*<li>\s*<strong>{n}:?</strong>:?\s*)(.*?)(</li>)", rf"(\s*<tr>\s*<th[^>]*>{n}:?</th>\s*<td[^>]*>)(.*?)(</td>\s*</tr>)")
        T = [x for r in muster for x in re.finditer(r, b, re.S)]
        if not T:
            if w and name not in ("Farbe", "Farben", "Muster", "Grösse", "Grössen"): b = re.sub(r"(\s*)(</ul>|</tbody>|</table>)", lambda x: (f"\n<li>\n<strong>{n_klar}:</strong> {w}</li>" if x.group(2) == "</ul>" else f"\n<tr>\n<th>{n_klar}</th>\n<td>{w}</td>\n</tr>") + x.group(0), b, count=1)   # geprüfter Wert, die Zeile fehlt (z. B. vom Reiniger gestrichen) → ergänzen; Farbe, Muster und Grösse stehen schon in der Auswahl
            continue                                                                    # sonst: schon gestrichen
        if len(T) > 1: return text, f"«{name}» steht {len(T)}× unter Produktdetails"
        x = T[0]; b = b[:x.start()] + ((x.group(1).rstrip() + (" " if x.group(1).rstrip().endswith("</strong>") else "") + w + x.group(3)) if w else "") + b[x.end():]
    if not re.search(r"<li\b|<tr\b", b): b = ""
    return text[:m.start()] + b + text[m.end():], ""


def pruefe(z):
    f = []
    if len(z.get("titel") or "") > 70: f.append(f"Titel {len(z['titel'])}")
    if len(z.get("seo_titel") or "") > 55: f.append(f"Suchtitel {len(z['seo_titel'])}")
    if len(z.get("seo_text") or "") > 160: f.append(f"Suchtext {len(z['seo_text'])}")
    t = " ".join([z.get("titel") or "", z.get("zusatz") or "", baue(z) if z.get("kopf") else "", z.get("seo_titel") or "", z.get("seo_text") or "", *map(str, (z.get("fakten") or {}).values())])
    if "ß" in t: f.append("ß")
    if re.search(r"\s[–—]\s", t): f.append("Gedankenstrich")
    if re.search(r"\b(?:hochwertig|perfekt|ideal|sorgt für|unverzichtbar|zuverlässig)", t, re.I): f.append("Floskel")
    if re.search(r"\bPP[\s\u00a0\u202f\u2010-\u2013-]*(?:baumwoll|cotton)", t, re.I): f.append("«PP-Baumwolle» ist Kunstfaserwatte")
    return f


def marke(t, ohne=None):
    """Suchtitel OHNE Shop-Zusatz: Google nimmt ihn als Produkttitel, und das Theme hängt « – LuxeStyle» selbst an (GOOGLE-TITEL-2112.md).
    29.12.2026: Hier stand der Zusatz fest im Code, darum trugen 465 schon bereinigte Artikel ihn nach den ChatGPT-Lieferungen wieder.
    Dieselbe Weiche wie die Importer (seo_titel_grenze.MARKE): ohne reparierten Autopiloten auf main genau EINE Marke am Ende."""
    kern = re.sub(r"(?:\s*[|–-]\s*LuxeStyle(?:\s*CH)?)+\s*$", "", t).strip()
    return kern if (not SHOP_MARKE if ohne is None else ohne) else kern + " | LuxeStyle CH"


def lauf(zeilen, gql, scharf, melde=print):
    n = {"geschrieben": 0, "offen": 0, "gleich": 0, "von Hand": 0, "Fehler": 0}
    for z in zeilen:
        g = "gid://shopify/Product/" + str(z["id"]).split("/")[-1]
        p = gql(FRAGE, {"i": g})["product"]
        if not p or p["status"] != "ACTIVE" or any(t.endswith("-nicht-live") for t in p["tags"]):
            n["von Hand"] += 1; melde(f"  ↷ {z['id']} nicht aktiv"); continue
        text, grund = neuer_text(p["descriptionHtml"], z); f = pruefe(z)
        if grund or f:
            n["von Hand"] += 1; melde(f"  ↷ {z['id']} {p['title'][:50]}: {grund or ', '.join(f)}"); continue
        soll = {"title": z.get("titel") or p["title"], "descriptionHtml": text,
                "seo": {"title": marke(z["seo_titel"]) if z.get("seo_titel") else p["seo"]["title"], "description": z.get("seo_text") or p["seo"]["description"]}}
        norm = (lambda h: OHNE(H.unescape(h or ""))) if z.get("nur_tags") else (lambda h: re.sub(r"\s+", "", H.unescape(re.sub(r"<[^>]+>", "", h or ""))))   # nur_tags: der Text bleibt gleich, nur das HTML ändert sich
        such = lambda q: q["seo"]["title"] or q["title"]                                       # Suchtitel = Produkttitel speichert Shopify als null
        gleich = lambda q: q["title"] == soll["title"] and norm(q["descriptionHtml"]) == norm(text) and such(q) == such(soll) and q["seo"]["description"] == soll["seo"]["description"]
        if gleich(p):
            n["gleich"] += 1; continue
        melde(f"  {'→' if scharf else '·'} {z['id']} {p['title'][:60]} ⇒ {soll['title']}")
        if not scharf:
            n["offen"] += 1; continue
        with SCHLOSS, open(SICHER, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "vorher": p}, ensure_ascii=False) + "\n")
        r = gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}", {"p": {"id": g, **soll}})["productUpdate"]
        ok = not r["userErrors"] and gleich(gql(FRAGE, {"i": g})["product"])
        n["geschrieben" if ok else "Fehler"] += 1
        if not ok: melde(f"    ⚠️ {r['userErrors'] or 'Rücklesen weicht ab'}")
    return n


def gleichzeitig(zeilen, gql, scharf, worker, melde=print):
    """Mehrere Artikel gleichzeitig; alle Zeilen EINES Artikels bleiben beim selben Arbeiter und in ihrer Reihenfolge."""
    teile = [[] for _ in range(max(1, worker))]
    wer = {}
    for z in zeilen:
        teile[wer.setdefault(str(z["id"]).split("/")[-1], len(wer) % len(teile))].append(z)
    with ThreadPoolExecutor(len(teile)) as ex:
        E = list(ex.map(lambda t: lauf(t, gql, scharf, melde), teile))
    return {k: sum(e[k] for e in E) for k in E[0]}


def zurueck(ids, gql):
    letzte = {}
    for l in open(SICHER, encoding="utf-8"):
        p = json.loads(l)["vorher"]; letzte[p["id"].split("/")[-1]] = p
    for i in ids:
        p = letzte.get(i)
        print(i, gql("mutation($p:ProductUpdateInput!){productUpdate(product:$p){userErrors{message}}}", {"p": {k: p[k] for k in ("id", "title", "descriptionHtml", "seo")}})["productUpdate"]["userErrors"] or "zurück" if p else "keine Sicherung")


def selbsttest():
    F, n = [], 0

    def ok(name, x):
        nonlocal n
        n += 1
        if not x: F.append(name)
    vier = ("Ring", "Ring | LuxeStyle CH", "Ring – LuxeStyle", "Ring | LuxeStyle CH | LuxeStyle CH")
    ok("ohne Shop-Zusatz", [marke(t, True) for t in vier] == ["Ring"] * 4)
    ok("alte Form: Marke einmal", [marke(t, False) for t in vier] == ["Ring | LuxeStyle CH"] * 4)
    ok("Marke im Titel bleibt", marke("LuxeStyle Tasche", True) == "LuxeStyle Tasche" and marke("LuxeStyle Tasche", False) == "LuxeStyle Tasche | LuxeStyle CH")
    ZA = '<p class="ls-liefer">L</p><p>Alt & gut.</p><ul><li>a</li></ul><div class="ls-produktdetails"><ul><li><strong>Material:</strong> x</li></ul></div>'; zn = neuer_text(ZA, {"zusatz": "Abgebildet ist Rot & Blau."})[0]
    ok("Zusatz steht vor dem Faktenblock, der alte Text bleibt", zn.index("Alt & gut.") < zn.index("Abgebildet ist Rot &amp; Blau.") < zn.index("ls-produktdetails") and neuer_text(zn, {"zusatz": "Abgebildet ist Rot & Blau."})[0] == zn)
    z = {"id": "1", "kopf": "Neu.", "punkte": ["a"], "wissen": [["SIM", "nötig"]]}
    fakten, kasten, versand = '<div class="ls-produktdetails"><p>F</p></div>', '<div style="background:#f7faf7;">S</div>', "<h3>Versand &amp; Lieferung</h3><p>V</p>"
    for name, ende in (("Fakten", fakten + kasten), ("Kasten", kasten), ("Versand", versand), ("Schweizer Lager", "<h4>Details</h4><ul><li>M</li></ul><h4>Warum bei LuxeStyle kaufen?</h4>"), ("Schweizer Lager ohne Details", "<h4>Warum bei LuxeStyle kaufen?</h4><p>⚠️</p>"),
                       ("Faktenblock schlägt altes Details", fakten + "<h4>Details</h4>")):
        t, g = neuer_text("<p>Alt</p><ul><li>x</li></ul>" + ende, z)
        ok(name, not g and "Alt" not in t and t.endswith(ende) and t.startswith("<p>Neu.</p>") and "<li>a</li>" in t and "<strong>SIM:</strong> nötig" in t)
    ok("ohne Ende ganzer Text", neuer_text("<p>Alt</p>", {"kopf": "Neu."})[0].strip() == "<p>Neu.</p>")
    w = "<!-- lx-wasser-1612 --><p>Wasserschutz: 3 ATM</p>"
    ok("Wasserabsatz und Marke bleiben", neuer_text(MARKE + "<p>Alt</p>" + w + "<ul><li>x</li></ul>" + fakten, z)[0] == MARKE + "<p>Neu.</p>" + w + baue(z)[len("<p>Neu.</p>"):] + "\n" + fakten)
    ok("eigener Wassersatz ersetzt den alten", neuer_text("<p>Alt</p>" + w + fakten, {"kopf": "Wasserschutz: keiner."})[0] == "<p>Wasserschutz: keiner.</p>\n" + fakten)
    ok("Streichung nach Lauf mit Wasserabsatz gilt als erledigt", neuer_text("<p>Neu.</p>" + w + "\n" + kasten, {"kopf": "Neu.", "ersetzen": [["<li>L</li>", ""]]})[1] == "")
    b = '<p class="ls-liefer" data-tier="direkt">Lieferzeit</p>\n'
    ok("Balken bleibt", neuer_text(b + "<p>Alt</p>" + kasten, {"kopf": "Neu."})[0] == b + "<p>Neu.</p>\n" + kasten)
    tab = "<p>Alt</p><table><tr><td>S</td></tr></table>" + kasten
    ok("Tabelle hält an", neuer_text(tab, z)[1] and neuer_text(tab, z)[0] == tab)
    lx = '<!-- lx-groesse-v1 --><div class="lx-groesse" style="m">\n<h4>Grössentabelle in cm</h4>\n<div style="o"><table><tr><td>M</td></tr>\n</table></div>\n<p style="k">Masse laut Hersteller.</p>\n</div>'
    ls = '<div class="ls-masstabelle">\n<h4>📏 Masse dieses Modells (cm)</h4>\n<table><tr><td>S</td></tr></table>\n<p>Umfang</p>\n</div><!--/ls-masstabelle-->'
    h4 = '<h4>📏 Grössentabelle (cm)</h4><table border="1"><tr><td>L</td></tr></table>'
    for name, block in (("lx", lx), ("ls", ls), ("h4", h4)):
        n1 = neuer_text("<p>Alt</p>" + block + "<p>Rest</p>" + fakten, z)
        ok(f"Grössentabelle {name} bleibt", n1[1] == "" and n1[0].count(block) == 1 and "Alt" not in n1[0] and "Rest" not in n1[0] and n1[0].index("Neu.") < n1[0].index(block) < n1[0].index(fakten))
        ok(f"Grössentabelle {name}: zweiter Lauf gleich", neuer_text(n1[0], z) == n1)
        ok(f"Grössentabelle {name} gewollt weg", block not in neuer_text("<p>Alt</p>" + block + fakten, {**z, "tabelle_weg": True})[0])
    ok("Grössentabelle neben fremdem Kasten hält an", neuer_text("<p>Alt</p>" + lx + "<div>Kundenfoto</div>" + fakten, z)[1])
    ok("Grössentabelle neben anderer Tabelle hält an", neuer_text("<p>Alt</p>" + lx + "<table><tr><td>Akku</td></tr></table>" + fakten, z)[1])
    af = '<!-- ls-fakten-v1 --><div class="ls-fakten" style="m">\n<h4>Technische Daten</h4>\n<table>\n<tr>\n<th>Material</th>\n<td>Andere</td>\n</tr>\n</table>\n</div><!-- /ls-fakten-v1 -->'
    ok("ältere Tabelle «Technische Daten» bleibt", neuer_text("<p>Alt</p>" + af + kasten, z)[0].endswith("\n" + af + kasten))
    ok("ältere Tabelle: Wert berichtigen", "<td>Holz</td>" in fakten_aendern(af, {"Material": "Holz"})[0])
    ok("Tabelle gewollt weg", not neuer_text(tab, {**z, "tabelle_weg": True})[1])
    ok("Tabelle im Faktenblock stört nicht", not neuer_text("<p>Alt</p>" + fakten.replace("<p>F</p>", "<table></table>"), z)[1])
    ok("ersetzen", neuer_text("<li>700 ml</li>", {"ersetzen": [["700 ml", "700 mAh"]]})[0] == "<li>700 mAh</li>")
    ok("ersetzen nur eindeutig", neuer_text("a a", {"ersetzen": [["a", "b"]]})[1])
    ok("ersetzen schon getan", neuer_text("<li>700 mAh</li>", {"ersetzen": [["700 ml", "700 mAh"]]}) == ("<li>700 mAh</li>", ""))
    ok("kurzer Ersatz gilt nicht als erledigt", neuer_text("<p>Hier. Da, mit 110 V.</p>", {"ersetzen": [[", mit 110\u202fV.", "."]]})[1])
    weg = {"kopf": "Neu.", "ersetzen": [["<li>L</li>", ""]]}
    ok("streichen", neuer_text("<p>Alt</p>" + kasten + "<li>L</li>", weg) == ("<p>Neu.</p>\n" + kasten, ""))
    ok("streichen schon getan", neuer_text("<p>Neu.</p>\n" + kasten, weg)[1] == "")
    ok("streichen: Stelle fehlt beim ersten Lauf", neuer_text("<p>Alt</p>" + kasten, weg)[1])
    fb = '<div class="ls-produktdetails">\n<h4>Produktdetails</h4>\n<ul>\n<li>\n<strong>Material:</strong> Glas</li>\n<li>\n<strong>Gewicht:</strong> ca. 180 g</li>\n</ul>\n</div>' + kasten
    ok("Fakt ändern", fakten_aendern(fb, {"Material": "Keramik"}) == (fb.replace("Glas", "Keramik"), ""))
    ok("Fakt streichen", fakten_aendern(fb, {"Gewicht": ""}) == (fb.replace("\n<li>\n<strong>Gewicht:</strong> ca. 180 g</li>", ""), ""))
    ok("Fakt schon gestrichen", fakten_aendern(fb, {"Muster": ""}) == (fb, "") and fakten_aendern(kasten, {"Muster": ""}) == (kasten, ""))
    mk = fakten_aendern(fb, {"Leistung": "Karo & Punkt"})
    ok("Fakt fehlt: Zeile kommt ans Ende der Liste", mk[1] == "" and mk[0].count("<strong>Leistung:</strong> Karo &amp; Punkt</li>") == 1 and mk[0].index("Leistung") > mk[0].index("Material") and mk[0].index("Leistung") < mk[0].index("</ul>", mk[0].index("ls-produktdetails")))
    ok("Farbe wird nicht ergänzt", fakten_aendern(fb, {"Farbe": "Rot"}) == (fb, ""))
    ok("Fakt ergänzen: zweiter Lauf ändert nichts", fakten_aendern(mk[0], {"Leistung": "Karo & Punkt"}) == mk)
    ok("Fakt ohne Block: nichts erfinden, Text trotzdem schreiben", fakten_aendern(kasten, {"Muster": "Karo"}) == (kasten, ""))
    ok("letzte Zeile weg = Block weg", fakten_aendern(fb, {"Gewicht": "", "Material": ""}) == (kasten, ""))
    ok("Fakt mit Sonderzeichen", fakten_aendern(fb, {"Material": "Holz & Metall"})[0].count("Holz &amp; Metall") == 1)
    tb = '<div class="ls-produktdetails"><table><tr>\n<th style="a">Farbe</th>\n<td style="b">Rot</td>\n</tr><tr><th>Akku</th><td>5 mAh</td></tr></table></div>'
    fd = '<div class="ls-feed-details">\n<h4>Produktdetails</h4>\n<ul>\n<li>\n<strong>Grösse:</strong> S, M</li>\n<li>\n<strong>Material:</strong> Leder</li>\n</ul>\n</div>'       # 30.12.2026: dritte, ältere Form des Blocks
    ok("ältester Block: Wert berichtigen", "<strong>Material:</strong> PU-Leder" in fakten_aendern(fd, {"Material": "PU-Leder"})[0]); ok("ältester Block: Zeile weg", "Material" not in fakten_aendern(fd, {"Material": ""})[0] and "Grösse" in fakten_aendern(fd, {"Material": ""})[0])
    ok("Fakt in Tabelle", fakten_aendern(tb, {"Farbe": "Blau", "Akku": ""})[0] == tb.replace("Rot", "Blau").replace("<tr><th>Akku</th><td>5 mAh</td></tr>", ""))
    ok("Fakt mit neuem Kopf", neuer_text("<p>Alt</p>" + fb, {"kopf": "Neu.", "fakten": {"Material": "Keramik"}}) == ("<p>Neu.</p>\n" + fb.replace("Glas", "Keramik"), ""))
    ok("Fakt zweiter Lauf", neuer_text("<p>Neu.</p>\n" + fb.replace("Glas", "Keramik"), {"kopf": "Neu.", "fakten": {"Material": "Keramik"}})[0] == "<p>Neu.</p>\n" + fb.replace("Glas", "Keramik"))
    ok("Material im Kopf bleibt unberührt", "<li><strong>Material:</strong> Glas</li>" in neuer_text("<ul><li><strong>Material:</strong> Glas</li></ul>" + fb, {"fakten": {"Material": "Keramik"}})[0])
    ok("Prüfung", pruefe({"titel": "x" * 71}) and pruefe({"seo_titel": "x" * 56}) and pruefe({"seo_text": "x" * 161}) and pruefe({"kopf": "Mit Straß"}) and pruefe({"kopf": "Gut – und schön"}) and pruefe({"kopf": "Ideal für dich"}) and not pruefe({"titel": "Gut", "kopf": "10–20 Werktage", "seo_titel": "Gut", "seo_text": "Gut"}))
    S = {"1": {"id": "gid://shopify/Product/1", "title": "Alt", "status": "ACTIVE", "tags": [], "descriptionHtml": "<p>Alt</p>" + kasten, "seo": {"title": "A", "description": "B"}},
         "2": {"id": "gid://shopify/Product/2", "title": "Alt", "status": "ACTIVE", "tags": ["x-nicht-live"], "descriptionHtml": "", "seo": {"title": "A", "description": "B"}}}
    schrieb = []

    def gql(q, v):
        if "productUpdate" in q:
            schrieb.append(v); a = S[v["p"]["id"].split("/")[-1]]; a.update({k: w for k, w in v["p"].items() if k != "id"})
            if a["seo"]["title"] == a["title"]: a["seo"] = {**a["seo"], "title": None}      # wie Shopify: Suchtitel = Produkttitel wird null
            return {"productUpdate": {"userErrors": []}}
        return {"product": json.loads(json.dumps(S.get(v["i"].split("/")[-1])))}
    global SICHER
    alt, SICHER = SICHER, os.devnull
    Z = [{"id": "1", "titel": "Neu", "kopf": "Neu.", "seo_titel": "Neu"}, {"id": "2", "kopf": "Neu."}, {"id": "3", "kopf": "Neu."}]
    still = lambda *a: None
    ok("Probelauf schreibt nicht", lauf(Z, gql, False, still)["offen"] == 1 and not schrieb)
    r = lauf(Z, gql, True, still)
    ok("schreibt, überspringt gesperrte und fehlende", r["geschrieben"] == 1 and r["von Hand"] == 2 and len(schrieb) == 1 and S["1"]["seo"] == {"title": None if marke("Neu") == "Neu" else marke("Neu"), "description": "B"})
    ok("Suchtitel null = Produkttitel: zweiter Lauf schreibt nichts", lauf(Z[:1], gql, True, still)["gleich"] == 1 and len(schrieb) == 1)
    ok("zweiter Lauf tut nichts", lauf(Z, gql, True, still)["gleich"] == 1 and len(schrieb) == 1)
    S["1"]["title"] = "Alt"
    ok("Rücklesen meldet Abweichung", lauf(Z[:1], lambda q, v: {"productUpdate": {"userErrors": []}} if "productUpdate" in q else gql(q, v), True, still)["Fehler"] == 1)
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        SICHER = os.path.join(d, "s.jsonl")
        S2 = {str(i): {"id": f"gid://shopify/Product/{i}", "title": "Alt", "status": "ACTIVE", "tags": [], "descriptionHtml": "<p>" + str(i) * 9000 + "</p>" + kasten, "seo": {"title": "A", "description": "B"}} for i in range(1, 31)}
        folge = []

        def gql2(q, v):
            if "productUpdate" in q:
                k = v["p"]["id"].split("/")[-1]; time.sleep(0.08 if v["p"]["title"] == "T7" else 0); folge.append((k, v["p"]["title"])); S2[k].update({a: w for a, w in v["p"].items() if a != "id"}); return {"productUpdate": {"userErrors": []}}
            time.sleep(0.001); return {"product": json.loads(json.dumps(S2.get(v["i"].split("/")[-1])))}
        Z2 = [{"id": "7", "titel": t, "kopf": "Neu."} for t in ("T7", "T7b")] + [{"id": str(i), "titel": f"T{i}", "kopf": "Neu."} for i in range(1, 31) if i != 7]
        r2 = gleichzeitig(Z2, gql2, True, 4, still)
        ok("gleichzeitig: alle geschrieben", r2["geschrieben"] == 31 and all(S2[str(i)]["title"] == ("T7b" if i == 7 else f"T{i}") for i in range(1, 31)))
        ok("gleichzeitig: gleicher Artikel in Reihenfolge", [t for k, t in folge if k == "7"] == ["T7", "T7b"])
        L2 = open(SICHER, encoding="utf-8").read().splitlines()
        ok("gleichzeitig: jede Sicherungszeile lesbar", len(L2) == 31 and all(json.loads(l)["vorher"]["title"] for l in L2))
    SICHER = alt
    print(f"texte_von_hand Selbsttest: {n - len(F)}/{n}", *F)
    return not F


def main():
    if "--selbsttest" in sys.argv:
        return 0 if selbsttest() else 1
    from kaufwille_zeile import gql
    if "--zurueck" in sys.argv:
        zurueck(sys.argv[sys.argv.index("--zurueck") + 1].split(","), gql); return 0
    zeilen = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
    scharf = os.environ.get("SCHARF") == "1"
    os.makedirs(os.path.dirname(SICHER), exist_ok=True)
    with open("/tmp/lock_produkttext.lock", "w") as s:
        if scharf: fcntl.flock(s, fcntl.LOCK_EX)
        n = gleichzeitig(zeilen, gql, scharf, int(os.environ.get("WORKER") or 1))
    print("TEXTE VON HAND:", ", ".join(f"{v} {k}" for k, v in n.items() if v) or "nichts")
    return 1 if n["Fehler"] else 0


if __name__ == "__main__":
    sys.exit(main())
