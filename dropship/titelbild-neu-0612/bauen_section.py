#!/usr/bin/env python3
"""Baut neu/sections/luxe-edit-home.liquid aus vor/sections/luxe-edit-home.liquid (Titelbild neu, 06.12.2026).

Änderungen (alles andere bleibt Byte für Byte gleich):
 1. oben im ersten {% liquid %}-Block: lx_hero_neu (true, ausser Einstellung hero_version = 'alt')
 2. der alte Hero-Block (Zeile «The background film …» bis zum schliessenden {% endif %} des Scroll-Starters)
    steht jetzt in {% if lx_hero_neu %}{% render 'lxh-hero' … %}{% else %} … {% endif %}
 3. Schema: Kopfzeile + hero_version (neu/alt, Vorgabe neu) + lxh_products (Produkt-Liste, nur veröffentlichte erscheinen)
    + lxh_freisteller (Handles mit weissem Foto-Hintergrund)
Rückweg 1 (ohne Upload): in templates/index.json "hero_version": "alt" setzen.
Rückweg 2: apply.mjs mit ZURUECK=1 spielt vor/ zurück.
"""
import sys, pathlib
hier = pathlib.Path(__file__).resolve().parent
vor = (hier / 'vor/sections/luxe-edit-home.liquid').read_text(encoding='utf-8')
zeilen = vor.split('\n')

def finde(prefix, ab=0, bis=None):
    treffer = [i for i in range(ab, bis if bis is not None else len(zeilen)) if zeilen[i].lstrip().startswith(prefix)]
    assert len(treffer) == 1, (prefix, treffer)
    return treffer[0]

# --- 1. Kopf: lx_hero_neu ---
k = finde("assign lx_standard_home = false", 0, 6)
assert zeilen[k + 1].strip().startswith("if template.name == 'index'") and zeilen[k + 3].strip() == 'endif'
einfuegen_kopf = [
    "  assign lx_hero_neu = true",
    "  if section.settings.hero_version == 'alt'",
    "    assign lx_hero_neu = false",
    "  endif",
]
zeilen[k + 4:k + 4] = einfuegen_kopf   # nach dem endif der lx_standard_home-Prüfung

# --- 2. Hero-Block einrahmen ---
a = finde("{% comment %}The background film is loaded by the player when the hero is in view.{% endcomment %}")
# Ende: das erste «{% endif %}» (4 Leerzeichen eingerückt) nach dem schliessenden </script> des Starters, direkt vor dem Streetwear-<style>
s = next(i for i in range(a, len(zeilen)) if zeilen[i].startswith('    <style>/* LX-STREETWEAR-OBEN-0412'))
assert zeilen[s - 1].strip() == '{% endif %}' and zeilen[s - 2].strip() == '</script>', (zeilen[s - 2], zeilen[s - 1])
ende = s - 1   # Zeile des schliessenden {% endif %}
vorne = [
    "    {% comment %}Titelbild neu (Betreiber 06.12.2026): ohne Video, Produkte mit Preis. «alt» = bisheriges Video-Karussell (Einstellung hero_version, Rückweg ohne Upload).{% endcomment %}",
    "    {% if lx_hero_neu %}",
    "      {% render 'lxh-hero', settings: section.settings, locale_root: lx_locale_root %}",
    "    {% else %}",
]
hinten = ["    {% endif %}"]
zeilen[ende + 1:ende + 1] = hinten
zeilen[a:a] = vorne

text = '\n'.join(zeilen)

# --- 3. Schema ---
alt = '    {"type":"checkbox","id":"hero_scroll_enabled","label":"t:lx_scroll_hero.enabled","default":false},'
assert text.count(alt) == 1
neu = '\n'.join([
    '    {"type":"header","content":"Titelbild (neu seit 06.12.2026)"},',
    '    {"type":"select","id":"hero_version","label":"Titelbild-Fassung","options":[{"value":"neu","label":"Neu: Produkte mit Preis, ohne Video"},{"value":"alt","label":"Alt: Video-Karussell (Rückweg)"}],"default":"neu"},',
    '    {"type":"product_list","id":"lxh_products","label":"Titelbild: Produkte (3–6; nur veröffentlichte erscheinen)","limit":6},',
    '    {"type":"textarea","id":"lxh_freisteller","label":"Titelbild: Handles der Produkte mit weissem Foto-Hintergrund (eines je Zeile)"},',
    alt,
])
text = text.replace(alt, neu)

aus = hier / 'neu/sections/luxe-edit-home.liquid'
aus.write_text(text, encoding='utf-8')
print('geschrieben', aus, len(vor), '→', len(text), 'Zeichen')
