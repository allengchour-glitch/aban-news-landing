#!/usr/bin/env python3
"""Baut neu/snippets/lxh-hero.liquid aus dem geprüften Entwurf (<style>-Block unverändert) + Liquid-Markup.

Aufruf: python3 bauen_snippet.py <entwurf-ordner-mit-hero.html>
Der <style>-Block wird BYTE FÜR BYTE aus hero.html übernommen (gemessen im Prüfrahmen); das Markup ist die Liquid-Fassung desselben HTML.
Siehe MARKUP unten. Die Prüfsumme des übernommenen Blocks steht im Kopfkommentar der erzeugten Datei.
"""
import sys, re, hashlib, pathlib
hier = pathlib.Path(__file__).resolve().parent
ordner = pathlib.Path(sys.argv[1])
html = (ordner / 'hero.html').read_text(encoding='utf-8')
m = re.search(r'<style>.*?</style>', html, re.S)
assert m, 'kein <style>-Block'
style = m.group(0)
assert '{%' not in style and '{{' not in style, 'Liquid-Zeichen im CSS'
sha = hashlib.sha256(style.encode('utf-8')).hexdigest()[:16]
markup = (hier / 'markup_b2.liquid').read_text(encoding='utf-8')
kopf = ("{%- comment -%}\n"
        "  snippets/lxh-hero.liquid — Titelbild «Dunkel und Licht», Fassung 2 (Betreiber 06.12.2026 «weiter alles titelbild neu und besser machen»).\n"
        "  Aufruf: render-Tag mit den Argumenten settings (= section.settings) und locale_root (= lx_locale_root) in sections/luxe-edit-home.liquid; Einstellung hero_version\n"
        "  Ohne Video, ohne JavaScript; Bilder über image_url mit passender Breite; Produkte = Einstellung lxh_products (nur VERÖFFENTLICHTE erscheinen, ein\n"
        "  Entwurfs-Produkt fällt von selbst heraus). Texte: luxe_home.hero.* (de/fr/en). Rückweg: hero_version = alt oder apply.mjs ZURUECK=1.\n"
        f"  CSS-Block unverändert aus dem geprüften Entwurf übernommen (SHA-256 {sha}…).\n"
        "{%- endcomment -%}\n")
aus = hier / 'neu/snippets/lxh-hero.liquid'
aus.write_text(kopf + style + '\n' + markup, encoding='utf-8')
print('geschrieben', aus, len(style), 'Zeichen CSS, SHA', sha)
