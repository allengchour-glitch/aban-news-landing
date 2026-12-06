#!/usr/bin/env python3
"""Setzt entwurf/hero.html (statischer Entwurf für den Prüfrahmen) aus _css.html + _markup.html + _lis.html zusammen.

hero.html ist die Quelle des <style>-Blocks im Snippet: `python3 ../bauen_snippet.py .` (aus diesem Ordner) übernimmt den CSS-Block BYTE FÜR BYTE.
Prüfen: node tools/hero_rahmen/render.mjs dropship/titelbild-neu-0612/entwurf/hero.html /tmp/hero_pruef --g=390x664x2,1440x900x1 [--serif="DejaVu Serif"]
Varianten (fr/en/leer) für die Gegenprobe: python3 varianten.py
"""
import pathlib
hier = pathlib.Path(__file__).resolve().parent
css = (hier / '_css.html').read_text(encoding='utf-8')
lis = (hier / '_lis.html').read_text(encoding='utf-8')
markup = (hier / '_markup.html').read_text(encoding='utf-8').replace('{{LIS}}', lis)
(hier / 'hero.html').write_text(css + markup, encoding='utf-8')
print('hero.html', len(css + markup), 'Zeichen')
