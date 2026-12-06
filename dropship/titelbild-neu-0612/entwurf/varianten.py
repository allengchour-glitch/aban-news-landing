#!/usr/bin/env python3
"""Erzeugt hero_fr.html, hero_en.html und hero_leer.html (ohne Bühne) aus hero.html — für die Gegenprobe im Prüfrahmen (Texte länger, weniger als drei Produkte)."""
import pathlib, re
hier = pathlib.Path(__file__).resolve().parent
s = (hier / 'hero.html').read_text(encoding='utf-8')
def variante(name, ers):
    t = s
    for a, b in ers:
        assert t.count(a) >= 1, (name, a)
        t = t.replace(a, b)
    (hier / f'hero_{name}.html').write_text(t, encoding='utf-8')
variante('fr', [('Mode · Wohnen · Geschenke', 'Mode · Maison · Cadeaux'), ('Schön leben.', 'Bien vivre.'), ('Schlau shoppen.', 'Acheter malin.'),
  ('Geschenke entdecken\n', 'Découvrir les cadeaux\n'), ('auf deine erste Bestellung mit Code', 'sur ta première commande avec le code'),
  ('Schweizer Shop · TWINT · Klarna&nbsp;(Rechnung)', 'Boutique suisse · TWINT · Klarna&nbsp;(facture)'),
  ('30&nbsp;Tage Rückgabe (ausser selbst gestaltete Artikel)', '30&nbsp;jours de retour (sauf articles personnalisés)'),
  ('<span class="lxh-ab">ab </span>', '<span class="lxh-ab">dès </span>'), ('>Alle Kategorien<', '>Toutes les catégories<'), ('Beliebte Produkte', 'Produits sélectionnés')])
variante('en', [('Mode · Wohnen · Geschenke', 'Fashion · Home · Gifts'), ('Schön leben.', 'Live beautifully.'), ('Schlau shoppen.', 'Shop smart.'),
  ('Geschenke entdecken\n', 'Discover gifts\n'), ('auf deine erste Bestellung mit Code', 'off your first order with code'),
  ('Schweizer Shop · TWINT · Klarna&nbsp;(Rechnung)', 'Swiss shop · TWINT · Klarna&nbsp;(invoice)'),
  ('30&nbsp;Tage Rückgabe (ausser selbst gestaltete Artikel)', '30-day returns (except personalised items)'),
  ('<span class="lxh-ab">ab </span>', '<span class="lxh-ab">from </span>'), ('>Alle Kategorien<', '>All categories<'), ('Beliebte Produkte', 'Selected products')])
leer = re.sub(r'<div class="lxh-regal">.*?</div>\n    ', '', s, flags=re.S).replace('class="lxh-hero"', 'class="lxh-hero lxh-leer"')
assert 'lxh-regal">' not in leer and 'lxh-leer' in leer
(hier / 'hero_leer.html').write_text(leer, encoding='utf-8')
print('hero_fr.html hero_en.html hero_leer.html geschrieben')
