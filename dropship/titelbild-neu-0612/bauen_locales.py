#!/usr/bin/env python3
"""Baut neu/locales/{de,fr,en.default}.json aus vor/locales/* (Titelbild neu, 06.12.2026).

Fügt dem Objekt luxe_home.hero neue Schlüssel hinzu (nach «pause»; alles andere bleibt Byte für Byte gleich).
Geschützte Leerzeichen (U+00A0) stehen als \\u00a0 im JSON: Übersetzungen ohne «_html» werden von Shopify maskiert, «&nbsp;» würde sichtbar.
"""
import json, pathlib, re
hier = pathlib.Path(__file__).resolve().parent
NB = '\\u00a0'
TEXTE = {
  'de.json': {
    'sub': 'Mode, Wohnen, Geschenke und mehr.',
    'cta_gifts': 'Geschenke entdecken',
    'code_text': 'auf deine erste Bestellung mit Code',
    'trust_1': f'Schweizer Shop · TWINT · Klarna{NB}(Rechnung)',
    'trust_2': f'30{NB}Tage Rückgabe (ausser selbst gestaltete Artikel)',
    'ab': 'ab',
    'products_label': 'Ausgewählte Produkte',
  },
  'fr.json': {
    'sub': 'Mode, maison, cadeaux et bien plus.',
    'cta_gifts': 'Découvrir les cadeaux',
    'code_text': 'sur ta première commande avec le code',
    'trust_1': f'Boutique suisse · TWINT · Klarna{NB}(facture)',
    'trust_2': f'30{NB}jours de retour (sauf articles personnalisés)',
    'ab': 'dès',
    'products_label': 'Produits sélectionnés',
  },
  'en.default.json': {
    'sub': 'Fashion, home, gifts and more.',
    'cta_gifts': 'Discover gifts',
    'code_text': 'off your first order with code',
    'trust_1': f'Swiss shop · TWINT · Klarna{NB}(invoice)',
    'trust_2': f'30-day returns (except personalised items)',
    'ab': 'from',
    'products_label': 'Selected products',
  },
}
for datei, kv in TEXTE.items():
    s = (hier / 'vor/locales' / datei).read_text(encoding='utf-8')
    m = re.search(r'(\n      "pause": "[^"\n]*")\n    \},', s)
    assert m and len(re.findall(r'\n      "pause": "', s)) == 1, (datei, 'Anker «pause» nicht eindeutig')
    zeilen = ',\n'.join(f'      "{k}": "{v}"' for k, v in kv.items())
    neu = s[:m.end(1)] + ',\n' + zeilen + s[m.end(1):]
    json.loads(neu[neu.index('{'):].replace('\\u00a0', '\\u00a0'))     # gültiges JSON? (Kommentarkopf abgeschnitten)
    (hier / 'neu/locales' / datei).write_text(neu, encoding='utf-8')
    print('geschrieben', datei, len(s), '→', len(neu))
