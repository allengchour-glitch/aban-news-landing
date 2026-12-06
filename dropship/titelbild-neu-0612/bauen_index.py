#!/usr/bin/env python3
"""Baut neu/templates/index.json aus vor/templates/index.json (Titelbild neu, 06.12.2026).

Fügt dem Abschnitt «luxe_home» drei Einstellungen hinzu (alles andere bleibt Byte für Byte gleich):
  hero_version     "neu"   («alt» = bisheriges Video-Karussell; Rückweg ohne Upload der Section)
  lxh_products     Handles der Titelbild-Produkte (nur veröffentlichte erscheinen)
  lxh_freisteller  Handles mit weissem Foto-Hintergrund (eines je Zeile)
Aufruf: python3 bauen_index.py <handle1,handle2,…> [freisteller1,freisteller2,…]
"""
import sys, json, pathlib
hier = pathlib.Path(__file__).resolve().parent
produkte = [h for h in (sys.argv[1] if len(sys.argv) > 1 else '').split(',') if h]
frei = [h for h in (sys.argv[2] if len(sys.argv) > 2 else '').split(',') if h]
assert produkte, 'mindestens ein Produkt-Handle'
vor = (hier / 'vor/templates/index.json').read_text(encoding='utf-8')
anker = '        "hero_campaign_image": "shopify://shop_images/luxe-hero-pc-erstbild-2911.jpg",'
assert vor.count(anker) == 1
zeilen = ['        "hero_version": "neu",',
          '        "lxh_products": [' + ', '.join(json.dumps(h) for h in produkte) + '],',
          '        "lxh_freisteller": ' + json.dumps('\n'.join(frei)) + ',']
neu = vor.replace(anker, '\n'.join(zeilen) + '\n' + anker)
# gültiges JSON? (Kommentarkopf vor der ersten Klammer abschneiden)
json.loads(neu[neu.index('{'):])
(hier / 'neu/templates/index.json').write_text(neu, encoding='utf-8')
print('geschrieben neu/templates/index.json', len(vor), '→', len(neu), 'Zeichen;', len(produkte), 'Produkte,', len(frei), 'Freisteller')
