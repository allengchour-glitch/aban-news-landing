#!/usr/bin/env python3
"""Startseiten-Reihe «Glamour & Glitzer» direkt unter die Streetwear-Reihe (05.12.2026, Betreiber «printerest sachen auch in unser shop» + «mach du alles»).

Baut auf dem Muster von dropship/streetwear-0412/oben.py auf: ein Snippet (Kopie von snippets/lx-edit-streetwear.liquid mit anderen Namen), ein Aufruf im Abschnitt
sections/luxe-edit-home.liquid direkt hinter dem Streetwear-Aufruf, drei Sprachschlüssel unter luxe_home.extra (de/fr/en.default). Fenster 16 aus startseite-pool-glamour (40 Stücke
der Stufe A), alle vier Stunden ein anderes, gleiche Karte und Sperrliste wie alle Reihen (lx-rot-ok; Messung 05.12.: 0 von 87 blockiert).

  python3 dropship/glamour-0512/startseite.py              Trockenlauf: Anker prüfen, JSON prüfen, Unterschiede zeigen (Vorgabe)
  LIVE=1 python3 dropship/glamour-0512/startseite.py       Sicherung nach theme_backup/*.vor-glamour-0512, Schreiben, Rücklesen
  ZURUECK=1 LIVE=1 python3 …                               spielt die Sicherung zurück und löscht das Snippet — nur, wenn die Dateien noch GENAU unserer Fassung entsprechen
"""
import importlib.util, json, os, re, sys, time

HIER = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("th", os.path.join(os.path.dirname(HIER), "streetwear-0412", "theme.py"))
th = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(th)   # gql, hole, schreiben, sha, THEME, REPO (prüft, dass das Theme die Rolle MAIN hat)
LIVE, ZURUECK, REPO = th.LIVE, th.ZURUECK, th.REPO
MARKE = "vor-glamour-0512"
LIQUID = "sections/luxe-edit-home.liquid"
QUELLE_SNIPPET = "snippets/lx-edit-streetwear.liquid"
SNIP_NEU = "snippets/lx-edit-glamour.liquid"
TEXTE = {
    "locales/de.json": ("Trend-Looks", "Glamour & Glitzer", "Broschen, Strass, Sterne und Schleifen – Schmuck für festliche Looks, der auffällt."),
    "locales/fr.json": ("Looks tendance", "Glamour et paillettes", "Broches, strass, étoiles et nœuds – des bijoux de fête qui se remarquent."),
    "locales/en.default.json": ("Trend looks", "Glamour and sparkle", "Brooches, rhinestones, stars and bows – festive jewellery that stands out."),
}
ANKER_AUFRUF = "    {% render 'lx-edit-streetwear', stops: lx_trend_stops, sid: section.id %}"
NEU_AUFRUF = ANKER_AUFRUF + "\n    {% render 'lx-edit-glamour', stops: lx_trend_stops, sid: section.id %}"
ANKER_SCHLUESSEL = '"streetwear_eyebrow"'


def snippet_aus(quelle):
    """Kopie des Streetwear-Snippets mit eigenen Namen: Bezeichner, Sammlung, Pool, Sprachschlüssel."""
    s = quelle
    if "lx-edit-streetwear" not in s or "startseite-pool-streetwear" not in s: sys.exit("ABBRUCH: Quell-Snippet sieht anders aus als erwartet")
    s = s.replace("lx_sw_", "lx_gl_").replace("lx-edit-streetwear", "lx-edit-glamour").replace("lx-edit-title-streetwear", "lx-edit-title-glamour")
    s = s.replace("startseite-pool-streetwear", "startseite-pool-glamour").replace("collections['streetwear-grafik']", "collections['glamour-glitzer']")
    s = s.replace("luxe_home.extra.streetwear_", "luxe_home.extra.glamour_")
    s = re.sub(r"\{%-\s*comment\s*-%\}.*?\{%-\s*endcomment\s*-%\}", "{%- comment -%}LX-GLAMOUR-0512 (Betreiber «printerest sachen auch in unser shop», 05.12.2026): Reihe «Glamour & Glitzer» direkt unter der vorherigen Trend-Reihe; Kopie der Vorgänger-Reihe mit eigenem Pool startseite-pool-glamour (40 einzeln gesichtete Stücke).{%- endcomment -%}", s, count=1, flags=re.S)
    if "streetwear" in s.lower(): sys.exit("ABBRUCH: im Snippet steht noch «streetwear»: " + s[s.lower().index("streetwear") - 40:s.lower().index("streetwear") + 40])
    return s


def aendern(fn, alt):
    if fn == LIQUID:
        if alt.count(ANKER_AUFRUF) != 1: sys.exit(f"ABBRUCH: Aufruf-Anker kommt {alt.count(ANKER_AUFRUF)}× vor (erwartet 1)")
        if "lx-edit-glamour" in alt: sys.exit("ABBRUCH: Abschnitt ruft das Glamour-Snippet schon auf")
        return alt.replace(ANKER_AUFRUF, NEU_AUFRUF)
    ey, he, ei = TEXTE[fn]
    if '"glamour_heading"' in alt: sys.exit(f"ABBRUCH: {fn} trägt die Schlüssel schon")
    m = list(re.finditer(r'^([ \t]*)"streetwear_eyebrow"\s*:', alt, re.M))
    if len(m) != 1: sys.exit(f"ABBRUCH: {fn}: «streetwear_eyebrow» {len(m)}× (erwartet 1)")
    ein = m[0].group(1)
    block = "".join(f'{ein}{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},\n' for k, v in (("glamour_eyebrow", ey), ("glamour_heading", he), ("glamour_intro", ei)))
    neu = alt[:m[0].start()] + block + alt[m[0].start():]
    def als_json(t): return json.loads(re.sub(r'^\s*/\*.*?\*/', '', t, count=1, flags=re.S))
    als_json(alt)
    j = als_json(neu)
    assert j["luxe_home"]["extra"]["glamour_heading"] == he, "Schlüssel liegt nicht unter luxe_home.extra"
    return neu


def selbsttest():
    ok = lambda n, b: print(("✅ " if b else "❌ ") + n) or b
    quelle = ("{%- comment -%}x{%- endcomment -%}\n{%- assign lx_sw_collection = collections['streetwear-grafik'] -%}{%- assign lx_sw_pool = collections['startseite-pool-streetwear'] -%}"
              "<section id=\"lx-edit-streetwear\" aria-labelledby=\"lx-edit-title-streetwear-{{ sid }}\">{{ 'luxe_home.extra.streetwear_heading' | t }}</section>")
    s = snippet_aus(quelle)
    de = '{\n  "luxe_home": {\n    "extra": {\n      "streetwear_eyebrow": "a",\n      "streetwear_heading": "b",\n      "mens_eyebrow": "c"\n    }\n  }\n}'
    j = aendern("locales/de.json", de)
    r = [ok("Snippet: keine Streetwear-Reste", "streetwear" not in s.lower()),
         ok("Snippet: eigene Sammlung, eigener Pool, eigener Schlüssel", all(x in s for x in ("collections['glamour-glitzer']", "startseite-pool-glamour", "luxe_home.extra.glamour_heading", 'id="lx-edit-glamour"', "lx_gl_pool"))),
         ok("Sprachdatei: drei Schlüssel vor dem Streetwear-Anker, gültiges JSON", json.loads(j)["luxe_home"]["extra"]["glamour_intro"] == TEXTE["locales/de.json"][2] and j.index("glamour_eyebrow") < j.index("streetwear_eyebrow")),
         ok("Abschnitt: Aufruf kommt genau einmal, hinter dem Streetwear-Aufruf", aendern(LIQUID, "x\n" + ANKER_AUFRUF + "\ny").count("lx-edit-glamour") == 1 and aendern(LIQUID, "x\n" + ANKER_AUFRUF + "\ny").index("lx-edit-streetwear") < aendern(LIQUID, "x\n" + ANKER_AUFRUF + "\ny").index("lx-edit-glamour"))]
    print("selbsttest:", "ALLES OK" if all(r) else "FEHLER"); return 0 if all(r) else 1


def main():
    dateien = [LIQUID] + list(TEXTE)
    sdir = os.path.join(REPO, "theme_backup")
    stand_pfad = os.path.join(HIER, "stand.json")
    if ZURUECK:
        if not LIVE: sys.exit("ZURUECK braucht LIVE=1")
        stand = json.load(open(stand_pfad))
        for fn in dateien:
            if th.sha(th.hole(fn)) != stand[fn]["neu"]: sys.exit(f"ABBRUCH: {fn} hat sich seit unserer Änderung verändert (Prüfsumme) — nicht überschrieben")
        for fn in dateien:
            orig = open(os.path.join(sdir, fn.replace("/", "__") + "." + MARKE), encoding="utf-8").read()
            th.schreiben(fn, orig); print("zurückgespielt:", fn)
        d = th.gql('mutation($t:ID!,$f:[String!]!){ themeFilesDelete(themeId:$t, files:$f){ deletedThemeFiles{ filename } userErrors{ field message } } }', {"t": th.THEME, "f": [SNIP_NEU]})
        print("Snippet gelöscht:", d["data"]["themeFilesDelete"]); return
    alt = {fn: th.hole(fn) for fn in dateien}
    neu = {fn: aendern(fn, alt[fn]) for fn in dateien}
    snippet = snippet_aus(th.hole(QUELLE_SNIPPET))
    for fn in dateien: print(f"{fn}: {len(alt[fn])} → {len(neu[fn])} Zeichen ({len(neu[fn]) - len(alt[fn]):+d})")
    print(f"{SNIP_NEU}: neu, {len(snippet)} Zeichen")
    if not LIVE: print("Trockenlauf — nichts geschrieben."); return
    os.makedirs(sdir, exist_ok=True)
    stand = {}
    for fn in dateien:
        open(os.path.join(sdir, fn.replace("/", "__") + "." + MARKE), "w", encoding="utf-8").write(alt[fn])
        stand[fn] = {"alt": th.sha(alt[fn]), "neu": th.sha(neu[fn])}
    json.dump(stand, open(stand_pfad, "w"), indent=1)
    print("Sicherung nach theme_backup/ geschrieben:", [fn.replace('/', '__') + '.' + MARKE for fn in dateien])
    # erst Snippet und Sprachschlüssel (noch unbenutzt), zuletzt der Abschnitt, der beides aufruft
    print("geschrieben:", SNIP_NEU, th.schreiben(SNIP_NEU, snippet))
    for fn in TEXTE: print("geschrieben:", fn, th.schreiben(fn, neu[fn]))
    print("geschrieben:", LIQUID, th.schreiben(LIQUID, neu[LIQUID]))
    time.sleep(3)
    for fn in dateien:
        ok = th.hole(fn) == neu[fn]
        print("Rücklesen", fn, "gleich" if ok else "ABWEICHUNG")
        if not ok: sys.exit(2)
    print("Rücklesen", SNIP_NEU, "gleich" if th.hole(SNIP_NEU) == snippet else "ABWEICHUNG")


if __name__ == "__main__":
    sys.exit(selbsttest() if "--selbsttest" in sys.argv else (main() or 0))
