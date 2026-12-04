#!/usr/bin/env python3
"""Streetwear ganz nach oben auf die Startseite (04.12.2026, Betreiber «weiter verbessern, das in startseite rein»).

Vorher: Streetwear-Reihe als fünfte Reihe unter dem Hero (nach «Trends entdecken», dem Saison-Block, Weihnachten, Winter) mit vier Karten; auf dem Handy
liegen davor 16 Einkaufswelt-Kacheln (acht Doppelreihen). Jetzt:
  1. ERSTE Kachel in «Was passt zu dir?»: «Streetwear und Grafik», zwei Spalten breit (Handy: volle Breite), Bild = Collage der Sammlung (kollage_stand.json).
  2. Streetwear-Reihe DIREKT unter «Trends entdecken» (vor dem Saison-Block «Winterzeit. Geschenkzeit.»), acht statt vier Karten (Handy: seitlich wischen,
     Desktop: zwei Reihen à vier), Fenster 16 aus startseite-pool-streetwear, alle vier Stunden ein anderes (snippets/lx-edit-streetwear.liquid, neu).
  3. Die alte Zeile `streetwear|streetwear-grafik|streetwear` fliegt aus lx_edit_groups (sonst käme die Reihe doppelt).
Dazu der Sprachschlüssel luxe_home.categories.streetwear (de/fr/en).

  python3 dropship/streetwear-0412/oben.py              Trockenlauf: Anker prüfen, Unterschiede zeigen (Vorgabe)
  LIVE=1 python3 dropship/streetwear-0412/oben.py       Sicherung nach theme_backup/*.vor-streetwear-oben-0412, Schreiben, Rücklesen
  ZURUECK=1 LIVE=1 python3 …                            spielt die Sicherung zurück und löscht das Snippet — nur, wenn der Abschnitt noch GENAU unserer Fassung entspricht
"""
import json, os, re, sys, time, hashlib

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import importlib.util
_spec = importlib.util.spec_from_file_location("th", os.path.join(HIER, "theme.py"))
th = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(th)   # gql, hole, schreiben, sha, THEME

REPO = th.REPO
LIVE, ZURUECK = th.LIVE, th.ZURUECK
MARKE = "vor-streetwear-oben-0412"
LIQUID = "sections/luxe-edit-home.liquid"
SNIP_NEU = "snippets/lx-edit-streetwear.liquid"
LOCALES = {
    "locales/de.json": "Streetwear und Grafik",
    "locales/fr.json": "Streetwear et graphisme",
    "locales/en.default.json": "Streetwear and graphics",
}

# ---------------------------------------------------------------- neues Snippet
SNIPPET = """{%- comment -%}LX-STREETWEAR-OBEN-0412 (Betreiber «weiter verbessern, das in startseite rein», 04.12.2026): Streetwear-Reihe DIREKT unter «Trends entdecken» statt als fünfte Reihe weiter unten, acht statt vier Karten (Handy: seitlich wischen, Desktop: zwei Reihen à vier). Karten aus startseite-pool-streetwear (Fenster 16, Start wie lx-rot-start, alle vier Stunden ein anderes), gleiche Karte und gleiches Markup wie die Bereichs-Reihen in luxe-edit-home (id lx-edit-streetwear bleibt). Parameter: stops (Sperrliste lx_trend_stops), sid (section.id). Rückbau: ZURUECK=1 LIVE=1 python3 dropship/streetwear-0412/oben.py (Sicherung theme_backup/*.vor-streetwear-oben-0412).{%- endcomment -%}
{%- assign lx_sw_collection = collections['streetwear-grafik'] -%}
{%- assign lx_sw_pool = collections['startseite-pool-streetwear'] -%}
{%- assign lx_sw_win = 16 -%}
{%- assign lx_sw_show = 8 -%}
{%- assign lx_sw_slot = 'now' | date: '%s' | plus: 0 | divided_by: 14400 -%}
{%- assign lx_sw_count = 0 -%}
{%- capture lx_sw_cards -%}
  {%- if lx_sw_pool != blank and lx_sw_pool.products_count >= lx_sw_win -%}
    {%- assign lx_sw_n = lx_sw_pool.products_count | at_most: 50 -%}
    {%- capture lx_sw_start -%}{%- render 'lx-rot-start', slot: lx_sw_slot, n: lx_sw_n -%}{%- endcapture -%}
    {%- assign lx_sw_start = lx_sw_start | plus: 0 -%}
    {%- assign lx_sw_rest = lx_sw_win | minus: lx_sw_n | plus: lx_sw_start -%}
    {%- for lx_sw_p in lx_sw_pool.products offset: lx_sw_start limit: lx_sw_win -%}
      {%- if lx_sw_count < lx_sw_show -%}
        {%- capture lx_sw_ok -%}{%- render 'lx-rot-ok', p: lx_sw_p, stops: stops -%}{%- endcapture -%}
        {%- if lx_sw_ok != blank -%}{%- assign lx_sw_count = lx_sw_count | plus: 1 -%}{%- render 'lx-edit-karte', p: lx_sw_p, sid: sid -%}{%- endif -%}
      {%- endif -%}
    {%- endfor -%}
    {%- if lx_sw_rest > 0 -%}
      {%- for lx_sw_p in lx_sw_pool.products limit: lx_sw_rest -%}
        {%- if lx_sw_count < lx_sw_show -%}
          {%- capture lx_sw_ok -%}{%- render 'lx-rot-ok', p: lx_sw_p, stops: stops -%}{%- endcapture -%}
          {%- if lx_sw_ok != blank -%}{%- assign lx_sw_count = lx_sw_count | plus: 1 -%}{%- render 'lx-edit-karte', p: lx_sw_p, sid: sid -%}{%- endif -%}
        {%- endif -%}
      {%- endfor -%}
    {%- endif -%}
  {%- endif -%}
{%- endcapture -%}
{%- if lx_sw_count > 0 and lx_sw_collection != blank -%}
  <section class="lx-product-edit lx-section" id="lx-edit-streetwear" aria-labelledby="lx-edit-title-streetwear-{{ sid }}">
    <div class="lx-section-heading"><div><p class="lx-eyebrow">{{ 'luxe_home.extra.streetwear_eyebrow' | t }}</p><h2 id="lx-edit-title-streetwear-{{ sid }}">{{ 'luxe_home.extra.streetwear_heading' | t }}</h2></div><a class="lx-text-link" href="{{ lx_sw_collection.url }}">{{ 'luxe_home.extra.all' | t }}<svg class="lx-arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6"/></svg></a></div>
    <p class="lx-edit-product-intro">{{ 'luxe_home.extra.streetwear_intro' | t }}</p><p class="lx-edit-product-hint">{{ 'luxe_home.trends.swipe' | t }}</p>
    <div class="lx-edit-product-grid" style="--lx-edit-columns:4" tabindex="0" role="region" aria-label="{{ 'luxe_home.extra.streetwear_heading' | t | escape }}">{{ lx_sw_cards }}</div>
  </section>
{%- endif -%}
"""

# ---------------------------------------------------------------- Änderungen am Abschnitt (Anker müssen genau einmal vorkommen)
A_KACHEL_ALT = "{% assign lx_home_categories = 'selbst-gestalten-1|design,"
A_KACHEL_NEU = "{% assign lx_home_categories = 'streetwear-grafik|streetwear,selbst-gestalten-1|design,"
A_SIZES_ALT = "{% if lx_standard_home %}{% assign lx_world_sizes = '(max-width: 760px) calc((100vw - 40px) / 2), (max-width: 1440px) calc((100vw - 112px) / 4), 410px' %}{% endif %}"
A_SIZES_NEU = (A_SIZES_ALT + "\n                {% if lx_parts[1] == 'streetwear' %}{% assign lx_world_sizes = '(max-width: 760px) calc(100vw - 40px), (max-width: 1440px) calc((100vw - 112px) / 2), 820px' %}{% endif %}")
A_STYLE_ANKER = '    <section class="lx-worlds lx-section{% if lx_standard_home %} lx-worlds--photo-grid{% endif %}" id="lx-worlds"'
STYLE = ('    <style>/* LX-STREETWEAR-OBEN-0412: grosses Streetwear-Feld als erste Kachel in «Was passt zu dir?» (zwei Spalten breit, Handy volle Breite) */'
         '.lx-home.lx-browse-home .lx-worlds--photo-grid .lx-category-tile[data-category-handle="streetwear-grafik"]{grid-column:span 2;aspect-ratio:2.7/1}'
         '.lx-home.lx-browse-home .lx-worlds--photo-grid .lx-category-tile[data-category-handle="streetwear-grafik"]::after{background:linear-gradient(180deg,rgba(41,39,34,0) 60%,rgba(41,39,34,.55) 82%,rgba(41,39,34,.9) 100%)}'
         '@media (max-width:760px){.lx-home.lx-browse-home .lx-worlds--photo-grid .lx-category-tile[data-category-handle="streetwear-grafik"]{aspect-ratio:2/1}}</style>\n')
A_REIHE_ANKER = "    {% assign lx_winter_collection = collections['winter-kaelte'] %}"
A_REIHE_NEU = "    {% render 'lx-edit-streetwear', stops: lx_trend_stops, sid: section.id %}\n" + A_REIHE_ANKER
A_GRUPPE_ALT = "winter|winter-kaelte|winter,streetwear|streetwear-grafik|streetwear,dresses|damen-kleider|kleider,"
A_GRUPPE_NEU = "winter|winter-kaelte|winter,dresses|damen-kleider|kleider,"


def einmal(s, anker, name):
    n = s.count(anker)
    if n != 1: sys.exit(f"ABBRUCH: Anker «{name}» kommt {n}× vor (erwartet 1)")


def aendern(fn, alt):
    if fn == LIQUID:
        if "lx-edit-streetwear" in alt and "'lx-edit-streetwear'" in alt: sys.exit("ABBRUCH: Abschnitt ruft das Snippet schon auf")
        for anker, name in ((A_KACHEL_ALT, "Kachelliste"), (A_SIZES_ALT, "Kachel-Grössen"), (A_STYLE_ANKER, "Welten-Abschnitt"), (A_REIHE_ANKER, "Winter-Zuweisung"), (A_GRUPPE_ALT, "lx_edit_groups")):
            einmal(alt, anker, name)
        neu = alt.replace(A_KACHEL_ALT, A_KACHEL_NEU).replace(A_SIZES_ALT, A_SIZES_NEU)
        neu = neu.replace(A_STYLE_ANKER, STYLE + A_STYLE_ANKER).replace(A_REIHE_ANKER, A_REIHE_NEU).replace(A_GRUPPE_ALT, A_GRUPPE_NEU)
        return neu
    # Sprachdateien: Schlüssel vor «all» im Block luxe_home.categories
    label = LOCALES[fn]
    if '"streetwear":' in alt: sys.exit(f"ABBRUCH: {fn} trägt den Schlüssel schon")
    starts = [m.start() for m in re.finditer(r'"categories"\s*:\s*\{', alt)]
    if len(starts) != 1: sys.exit(f"ABBRUCH: {fn}: «categories»-Block {len(starts)}× (erwartet 1)")
    s0 = starts[0]; ende = alt.index("}", s0)
    block = alt[s0:ende]
    m = list(re.finditer(r'^([ \t]*)"all"\s*:', block, re.M))
    if len(m) != 1: sys.exit(f"ABBRUCH: {fn}: «all» im categories-Block {len(m)}× (erwartet 1)")
    ein = m[0].group(1)
    neu = alt[:s0] + block[:m[0].start()] + f'{ein}"streetwear": {json.dumps(label, ensure_ascii=False)},\n' + block[m[0].start():] + alt[ende:]
    def als_json(t): return json.loads(re.sub(r'^\s*/\*.*?\*/', '', t, count=1, flags=re.S))
    als_json(alt)
    j = als_json(neu)
    assert j["luxe_home"]["categories"]["streetwear"] == label, "Schlüssel liegt nicht unter luxe_home.categories"
    return neu


def main():
    dateien = [LIQUID] + list(LOCALES)
    sdir = os.path.join(REPO, "theme_backup")
    stand_pfad = os.path.join(HIER, "stand_oben.json")
    if ZURUECK:
        if not LIVE: sys.exit("ZURUECK braucht LIVE=1")
        stand = json.load(open(stand_pfad))
        for fn in dateien:
            if th.sha(th.hole(fn)) != stand[fn]["neu"]: sys.exit(f"ABBRUCH: {fn} hat sich seit unserer Änderung verändert (Prüfsumme) — nicht überschrieben")
        for fn in [LIQUID] + list(LOCALES):
            orig = open(os.path.join(sdir, fn.replace("/", "__") + "." + MARKE), encoding="utf-8").read()
            th.schreiben(fn, orig); print("zurückgespielt:", fn)
        d = th.gql('mutation($t:ID!,$f:[String!]!){ themeFilesDelete(themeId:$t, files:$f){ deletedThemeFiles{ filename } userErrors{ field message } } }', {"t": th.THEME, "f": [SNIP_NEU]})
        print("Snippet gelöscht:", d["data"]["themeFilesDelete"])
        return
    alt = {fn: th.hole(fn) for fn in dateien}
    neu = {fn: aendern(fn, alt[fn]) for fn in dateien}
    for fn in dateien:
        print(f"{fn}: {len(alt[fn])} → {len(neu[fn])} Zeichen ({len(neu[fn]) - len(alt[fn]):+d})")
    print(f"{SNIP_NEU}: neu, {len(SNIPPET)} Zeichen")
    if not LIVE:
        print("Trockenlauf — nichts geschrieben."); return
    os.makedirs(sdir, exist_ok=True)
    stand = {}
    for fn in dateien:
        open(os.path.join(sdir, fn.replace("/", "__") + "." + MARKE), "w", encoding="utf-8").write(alt[fn])
        stand[fn] = {"alt": th.sha(alt[fn]), "neu": th.sha(neu[fn])}
    json.dump(stand, open(stand_pfad, "w"), indent=1)
    print("Sicherung nach theme_backup/ geschrieben:", [fn.replace('/', '__') + '.' + MARKE for fn in dateien])
    # Reihenfolge: erst Snippet und Sprachschlüssel (noch unbenutzt), zuletzt der Abschnitt, der beides aufruft
    print("geschrieben:", SNIP_NEU, th.schreiben(SNIP_NEU, SNIPPET))
    for fn in LOCALES:
        print("geschrieben:", fn, th.schreiben(fn, neu[fn]))
    print("geschrieben:", LIQUID, th.schreiben(LIQUID, neu[LIQUID]))
    time.sleep(3)
    for fn in dateien:
        ok = th.hole(fn) == neu[fn]
        print("Rücklesen", fn, "gleich" if ok else "ABWEICHUNG")
        if not ok: sys.exit(2)
    print("Rücklesen", SNIP_NEU, "gleich" if th.hole(SNIP_NEU) == SNIPPET else "ABWEICHUNG")


if __name__ == "__main__":
    main()
