#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""fr_suchleiste_0312.py — Suchleiste am Handy zweisprachig (03.12.2026, Landeseiten-QA «weiter»; Marke LX-FR-SUCHE-0312).

BEFUND (Sichtung der französischen Startseite im echten Browser): Der Rahmen der Seite ist französisch («Bien vivre. Acheter malin.», «Tes univers», Bottom-Nav), nur die klebrige Suchleiste
direkt unter dem Kopf sagt «Wonach suchst du? / Suchen». Sie steht am Handy auf JEDER Seite im ersten Bildschirm (`sections/header-group.json` → Section `lux_searchbar`, Setting `custom_liquid`).
Beim Lesen des Quelltexts zeigte sich mehr: die Vorschlagsliste holt IMMER `/search/suggest.json` (deutsch), nennt «Kategorien», «Produkte», «Alle Ergebnisse anzeigen →» und verlinkt `/search?q=…`
statt `/fr/search?q=…` — wer auf /fr tippt, bekommt deutsche Vorschläge und landet auf der deutschen Seite.

WAS ES TUT (nur diese eine Setting-Zeichenkette; JSON-Struktur und der Rest der Datei bleiben, Muster `weihnachten_banner_0312.py`):
  · Vorspann `lx_fr` (request.locale.iso_code == 'fr') + Marke
  · Platzhalter, aria-label, Knopf: «Que cherchez-vous ?» / «Recherche» / «Rechercher» (deutsch unverändert)
  · JS: Texte aus `T` («Catégories», «Produits», «Voir tous les résultats»), Vorschlags-Endpunkt `routes.predictive_search_url` statt festem `/search/suggest`, Links über `routes.search_url`
    (deutsch: genau dieselben Adressen wie vorher — `/search/suggest` + `.json?q=`, `/search`)

  python3 automation/fr_suchleiste_0312.py              # Trockenlauf
  SCHARF=1 python3 automation/fr_suchleiste_0312.py     # sichern (theme_backup/), schreiben (md5-Fenster), geduldig zurücklesen
  SCHARF=1 python3 automation/fr_suchleiste_0312.py --zurueck   # Rückbau
  python3 automation/fr_suchleiste_0312.py --pruefen    # eine Zeile «FR-SUCHLEISTE: …» (nur lesen)
  python3 automation/fr_suchleiste_0312.py --selbsttest # ohne Netz (inkl. Liquid-Nachbildung und `node --check` beider Sprachfassungen)
Rückweg ohne Skript: Sicherung theme_backup/sections__header-group.json.vor-fr-suche-0312 per themeFilesUpsert zurückschreiben.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)

HG = "sections/header-group.json"
SEK = "lux_searchbar"
MARKE = "LX-FR-SUCHE-0312"
SICH = os.path.join(REPO, "theme_backup", "sections__header-group.json.vor-fr-suche-0312")
FIXTURE = os.path.join(REPO, "dropship", "fr-suche-0312", "fixture_custom_liquid_vorher.txt")

VORSPANN = "{%- assign lx_fr = false -%}{%- if request.locale.iso_code == 'fr' -%}{%- assign lx_fr = true -%}{%- endif -%}<!-- " + MARKE + ": Texte und Vorschlags-Endpunkt je Sprache -->\n"
T_DEF = ("\n  var T={kat:{% if lx_fr %}\"Catégories\"{% else %}\"Kategorien\"{% endif %},prod:{% if lx_fr %}\"Produits\"{% else %}\"Produkte\"{% endif %},"
         "alle:{% if lx_fr %}\"Voir tous les résultats\"{% else %}\"Alle Ergebnisse anzeigen\"{% endif %},suche:{{ routes.search_url | json }},sug:{{ routes.predictive_search_url | json }}};")

# (Name, alt, neu) — jede «alt»-Zeichenkette muss GENAU einmal vorkommen (fail-closed)
ERSETZUNGEN = [
    ("Platzhalter", 'placeholder="Wonach suchst du?"', 'placeholder="{% if lx_fr %}Que cherchez-vous ?{% else %}Wonach suchst du?{% endif %}"'),
    ("aria Suche", 'aria-label="Suche"', 'aria-label="{% if lx_fr %}Recherche{% else %}Suche{% endif %}"'),
    ("aria Knopf", 'aria-label="Suchen"', 'aria-label="{% if lx_fr %}Rechercher{% else %}Suchen{% endif %}"'),
    ("Knopftext", '>Suchen</button>', '>{% if lx_fr %}Rechercher{% else %}Suchen{% endif %}</button>'),
    ("JS-Texte", "if(!inp||!box)return;", "if(!inp||!box)return;" + T_DEF),
    ("Kategorien", '>Kategorien</div>', ">'+T.kat+'</div>"),
    ("Produkte", '>Produkte</div>', ">'+T.prod+'</div>"),
    ("Alle Ergebnisse", '>Alle Ergebnisse anzeigen &rarr;</a>', ">'+T.alle+' &rarr;</a>"),
    ("Link Vorschlag", "href=\"/search?q='+encodeURIComponent(x.text)", "href=\"'+T.suche+'?q='+encodeURIComponent(x.text)"),
    ("Link alle", "href=\"/search?q='+encodeURIComponent(inp.value.trim())", "href=\"'+T.suche+'?q='+encodeURIComponent(inp.value.trim())"),
    ("Vorschlags-Abruf", "fetch('/search/suggest.json?q='+", "fetch(T.sug+'.json?q='+"),
]


def zerlegen(raw):
    i = raw.find("{", raw.find("*/") if "*/" in raw else 0)
    return raw[:i], json.loads(raw[i:])


def stand(cl):
    """'alt' (nichts gepatcht, alle Anker genau einmal) · 'neu' (Marke da und alle neuen Stücke da) · sonst ValueError."""
    if MARKE in cl:
        fehlt = [n for n, a, b in ERSETZUNGEN if cl.count(b) != 1]
        if fehlt or not cl.startswith(VORSPANN):
            raise ValueError("halb gepatcht oder verändert: " + ", ".join(fehlt or ["Vorspann"]))
        return "neu"
    falsch = [f"{n}×{cl.count(a)}" for n, a, b in ERSETZUNGEN if cl.count(a) != 1]
    if falsch:
        raise ValueError("Anker nicht genau einmal: " + ", ".join(falsch))
    return "alt"


def patch(cl):
    if stand(cl) == "neu":
        return cl
    for n, a, b in ERSETZUNGEN:
        cl = cl.replace(a, b, 1)
    return VORSPANN + cl


def unpatch(cl):
    if stand(cl) == "alt":
        return cl
    cl = cl[len(VORSPANN):]
    for n, a, b in ERSETZUNGEN:
        cl = cl.replace(b, a, 1)
    return cl


def datei_aendern(raw, zurueck=False):
    """(neuer Dateiinhalt, Meldung) — ändert NUR settings.custom_liquid der Section lux_searchbar."""
    kopf, j = zerlegen(raw)
    s = (j.get("sections") or {}).get(SEK)
    if not s or not isinstance((s.get("settings") or {}).get("custom_liquid"), str):
        raise ValueError(f"Section {SEK} oder ihr custom_liquid fehlt")
    cl = s["settings"]["custom_liquid"]
    neu = unpatch(cl) if zurueck else patch(cl)
    if neu == cl:
        return raw, "nichts zu tun"
    s["settings"]["custom_liquid"] = neu
    return kopf + json.dumps(j, ensure_ascii=False, indent=2), ("zurückgebaut" if zurueck else "gepatcht")


def liquid_nachbilden(cl, fr):
    """Sehr kleine Liquid-Nachbildung nur für diese Zeichenkette: if/else/endif auf lx_fr, assign/if-Vorspann, routes-Ausgaben, search.terms."""
    cl = re.sub(r"\{%-? assign lx_fr = (true|false) -?%\}", "", cl)
    cl = re.sub(r"\{%-? if request\.locale\.iso_code == 'fr' -?%\}", "", cl)
    cl = cl.replace("{%- endif -%}<!-- " + MARKE, "<!-- " + MARKE)  # Vorspann-endif
    cl = re.sub(r"\{% if lx_fr %\}(.*?)\{% else %\}(.*?)\{% endif %\}", lambda m: m.group(1) if fr else m.group(2), cl, flags=re.S)
    root = "/fr" if fr else ""
    cl = cl.replace("{{ routes.search_url | json }}", json.dumps(root + "/search")).replace("{{ routes.predictive_search_url | json }}", json.dumps(root + "/search/suggest"))
    cl = cl.replace("{{ routes.search_url }}", root + "/search").replace("{{ search.terms | escape }}", "")
    return cl


def js_pruefen(cl, fr):
    r = liquid_nachbilden(cl, fr)
    m = re.search(r"<script>(.*?)</script>", r, re.S)
    if not m:
        return "kein <script>"
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
        f.write(m.group(1))
        p = f.name
    try:
        res = subprocess.run(["/opt/node22/bin/node", "--check", p], capture_output=True, text=True, timeout=30)
        return "" if res.returncode == 0 else (res.stderr or res.stdout)[:300]
    finally:
        os.unlink(p)


def selbsttest():
    f, n = [], [0]

    def gleich(name, ist, soll):
        n[0] += 1
        if ist != soll:
            f.append(f"{name}: {str(ist)[:120]!r} ≠ {str(soll)[:120]!r}")
    orig = open(FIXTURE, encoding="utf-8").read()
    gleich("Fixture ist ungepatcht", stand(orig), "alt")
    neu = patch(orig)
    gleich("nach patch: Zustand neu", stand(neu), "neu")
    gleich("zweiter patch ändert nichts", patch(neu), neu)
    gleich("unpatch = Original (zeichengenau)", unpatch(neu), orig)
    gleich("Marke genau einmal", neu.count(MARKE), 1)
    gleich("Liquid: if/endif ausgeglichen", (len(re.findall(r"\{%-? if ", neu)), len(re.findall(r"\{%-? endif -?%\}", neu))), (len(re.findall(r"\{%-? if ", neu)), len(re.findall(r"\{%-? if ", neu))))
    de, fr = liquid_nachbilden(neu, False), liquid_nachbilden(neu, True)
    for s in ("Wonach suchst du?", 'aria-label="Suche"', 'aria-label="Suchen"', ">Suchen</button>", 'kat:"Kategorien"', 'prod:"Produkte"', 'alle:"Alle Ergebnisse anzeigen"', 'suche:"/search"', 'sug:"/search/suggest"'):
        gleich(f"DE-Fassung enthält {s}", s in de, True)
    for s in ("Que cherchez-vous ?", 'aria-label="Recherche"', 'aria-label="Rechercher"', ">Rechercher</button>", 'kat:"Catégories"', 'prod:"Produits"', 'alle:"Voir tous les résultats"', 'suche:"/fr/search"', 'sug:"/fr/search/suggest"'):
        gleich(f"FR-Fassung enthält {s}", s in fr, True)
    for s in ("Wonach", "Suchen", "Kategorien", "Produkte", "Alle Ergebnisse"):
        gleich(f"FR-Fassung ohne «{s}»", s in fr, False)
    gleich("DE-Abruf-URL wie vorher", re.search(r"sug:\"([^\"]+)\"", de).group(1) + ".json?q=", "/search/suggest.json?q=")
    gleich("Original-Abruf-URL zur Gegenprobe", "fetch('/search/suggest.json?q='+" in orig, True)
    gleich("Abruf im neuen Code: T.sug + «.json?q=»", ("fetch(T.sug+'.json?q='+" in de, "fetch(T.sug+'.json?q='+" in fr), (True, True))
    gleich("keine festen /search-Links mehr im JS", (neu.count('href="/search?q='), neu.count("fetch('/search/suggest")), (0, 0))
    gleich("JS-Syntax DE (node --check)", js_pruefen(neu, False), "")
    gleich("JS-Syntax FR (node --check)", js_pruefen(neu, True), "")
    gleich("JS-Syntax Original (Gegenprobe der Prüfung)", js_pruefen(orig, False), "")
    # Fail-closed
    for name, kaputt in (("Anker fehlt", orig.replace('placeholder="Wonach suchst du?"', 'placeholder="x"')), ("Anker doppelt", orig + ">Suchen</button>"),
                         ("halb gepatcht", VORSPANN + orig)):
        try:
            patch(kaputt)
            gleich(f"fail-closed: {name}", "kein Fehler", "ValueError")
        except ValueError:
            gleich(f"fail-closed: {name}", "ValueError", "ValueError")
    # Dateiebene: nur lux_searchbar ändert sich
    datei = "/* kopf */\n" + json.dumps({"sections": {SEK: {"type": "custom-liquid", "settings": {"custom_liquid": orig, "andere": 1}}, "x": {"type": "y"}}, "order": [SEK, "x"]}, ensure_ascii=False, indent=2)
    d2, m1 = datei_aendern(datei)
    k2, j2 = zerlegen(d2)
    gleich("Datei: gepatcht", m1, "gepatcht")
    gleich("Datei: fremde Teile unverändert", (j2["sections"]["x"], j2["sections"][SEK]["settings"]["andere"], k2), ({"type": "y"}, 1, "/* kopf */\n"))
    d3, m2 = datei_aendern(d2)
    gleich("Datei: zweiter Lauf nichts zu tun", (m2, d3 == d2), ("nichts zu tun", True))
    d4, m3 = datei_aendern(d2, zurueck=True)
    gleich("Datei: Rückbau = Ausgangsstruktur", zerlegen(d4)[1], zerlegen(datei)[1])
    try:
        datei_aendern('/* x */\n{"sections":{"a":{"type":"b"}}}')
        gleich("fail-closed: Section fehlt", "kein Fehler", "ValueError")
    except ValueError:
        gleich("fail-closed: Section fehlt", "ValueError", "ValueError")
    print("SELBSTTEST " + ("FEHLER:\n  " + "\n  ".join(f) if f else f"OK ({n[0]} Prüfungen)"))
    return 1 if f else 0


def _gql():
    from kaufwille_zeile import gql
    return gql


def lesen(th):
    n = _gql()('query($i:ID!){theme(id:$i){files(filenames:["%s"]){nodes{filename checksumMd5 body{... on OnlineStoreThemeFileBodyText{content}}}}}}' % HG, {"i": th})["theme"]["files"]["nodes"][0]
    return n["body"]["content"], n["checksumMd5"]


def schreiben(th, inhalt):
    r = _gql()("mutation($id:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){themeFilesUpsert(themeId:$id,files:$files){upsertedThemeFiles{filename} userErrors{field message}}}",
               {"id": th, "files": [{"filename": HG, "body": {"type": "TEXT", "value": inhalt}}]})["themeFilesUpsert"]
    if r["userErrors"]:
        raise SystemExit(f"userErrors {r['userErrors']}")


def main(argv):
    if "--selbsttest" in argv:
        return selbsttest()
    from main_theme import gid
    if "--pruefen" in argv:
        try:
            raw, md5 = lesen(gid())
            cl = zerlegen(raw)[1]["sections"][SEK]["settings"]["custom_liquid"]
            print(f"FR-SUCHLEISTE: {'live (Marke ' + MARKE + ')' if MARKE in cl else 'nicht live (nur Deutsch)'} · Datei md5 {md5[:8]}")
            return 0
        except Exception as e:  # noqa: BLE001
            print(f"FR-SUCHLEISTE: unklar ({type(e).__name__}: {str(e)[:80]})")
            return 1
    zur = "--zurueck" in argv
    scharf = os.environ.get("SCHARF") == "1"
    th = gid(frisch=True)
    raw, md5 = lesen(th)
    try:
        neu, meld = datei_aendern(raw, zurueck=zur)
    except ValueError as e:
        print(f"ABBRUCH (fail-closed): {e}")
        return 3
    kopf0, j0 = zerlegen(raw)
    print("Theme", th, "| Datei md5", md5, "|", meld, "| Neu-Serialisierung formatgleich:", json.dumps(j0, ensure_ascii=False, indent=2) == raw[len(kopf0):])
    if neu == raw:
        return 0
    if not scharf:
        print("TROCKEN — SCHARF=1 schreibt")
        return 0
    _, md5_2 = lesen(th)
    if md5_2 != md5:
        print(f"ABBRUCH: Datei hat sich geändert ({md5} → {md5_2}) — erneut starten")
        return 4
    if not os.path.exists(SICH):
        open(SICH, "w", encoding="utf-8").write(raw)
        print("Sicherung:", os.path.relpath(SICH, REPO))
    schreiben(th, neu)
    ok, md5_3 = False, md5
    for _ in range(8):
        time.sleep(2.5)
        raw3, md5_3 = lesen(th)
        cl3 = zerlegen(raw3)[1]["sections"][SEK]["settings"]["custom_liquid"]
        ok = (MARKE not in cl3) if zur else (MARKE in cl3)
        if ok:
            break
    print(("RÜCKGELESEN ✓" if ok else "⚠️ RÜCKLESEN FEHLT") + f" md5 {md5} → {md5_3}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
