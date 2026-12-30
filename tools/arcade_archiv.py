"""Nur die Veröffentlichung ändern. Quellseiten und Spielstände bleiben erhalten."""
from pathlib import Path
from urllib.parse import urlsplit
import json
import re
import sys

seiten = set("""aether-run arcade-app kritzelblitz lebenspfad menschheit minigolf
neon-abyss neon-colossus neon-dungeon neon-duo neon-flug neon-jump neon-jump-kampagne
neon-park neon-racer neon-realm neon-survivor neon-wildnis neon-zusammen nexus-wacht
prisma-rallye rift-rush spiele spiele-duell tempel-kampagne traumhaus versteck
wort-des-tages wortbruecke""".split())
seiten.update(p.with_suffix('').as_posix() for p in Path('minispiele').glob('*.html'))


def archiviert(url):
    pfad = urlsplit(url).path.strip('/').removesuffix('.html')
    return pfad in seiten or pfad == 'minispiele'


def ausnahmen():
    # Nur Arcade-eigene Dateien. Gemeinsame Bibliotheken und aban3d.js bleiben verfügbar.
    for name in """spiele-dev minispiele manifest.webmanifest traumhaus.webmanifest og-arcade.jpg
    js/arcade* js/duo-* js/freundesraum.js js/koop-wechsel.js js/meisterspur.js js/mp.js
    js/spielmenue.js js/sternpass.js js/traumhaus-* js/aether-run js/arena-nexus
    js/dungeon-trials js/kritzelblitz js/lebenspfad js/minigolf js/minispiele-mix
    js/neon-* js/nexus-wacht js/parcours js/prisma-* js/tempel-zwei js/versteck js/wildnis
    assets/arcade assets/kritzelblitz assets/menschheit assets/minigolf assets/minispiele
    assets/minispiele-mix assets/neon-flug assets/neon-jump assets/nexus-wacht
    assets/prisma-rallye assets/rift-rush assets/spiele assets/spiele-arcade.webp
    assets/tempel-zwei assets/traumhaus audio/arcade audio/neon-* audio/nexus-wacht
    audio/prisma-rallye audio/rift-rush audio/tempel icons/arcade*""".split():
        print('./' + name)
    for name in sorted(seiten):
        print('./' + name + '.html')


def veroeffentlichen():
    ziel = Path('_site')
    hinweis = Path(__file__).with_name('arcade_offline.html.in').read_text()
    for name in sorted(seiten):
        datei = ziel / (name + '.html')
        datei.parent.mkdir(parents=True, exist_ok=True)
        datei.write_text(hinweis)
    for name in ['index.html', 'online-tools.html']:
        p = ziel / name
        def behalten(m):
            return '' if archiviert(m[1]) else m[0]
        html = re.sub(r'<a\b[^>]*?href="([^"]+)"[^>]*>.*?</a>', behalten, p.read_text(), flags=re.S)
        p.write_text(html.replace('Märkte, Spiele und das Gitarrenstudio', 'Märkte und das Gitarrenstudio'))
    datenschutz = ziel / 'datenschutz.html'
    if datenschutz.exists():
        text = datenschutz.read_text()
        def ohne_spielelink(m):
            return m[2] + ' (archiviert)' if archiviert(m[1]) else m[0]
        datenschutz.write_text(re.sub(r'<a\b[^>]*?href="([^"]+)"[^>]*>(.*?)</a>', ohne_spielelink, text, flags=re.S))
    for p in (ziel / 'data').glob('site-index*.json'):
        eintraege = json.loads(p.read_text())
        p.write_text(json.dumps([e for e in eintraege if not archiviert(e['u'])], ensure_ascii=False, separators=(',', ':')))
    p = ziel / 'sitemap.xml'
    def behalten_url(m):
        loc = re.search(r'<loc>(.*?)</loc>', m[0])
        return '' if loc and archiviert(loc[1]) else m[0]
    p.write_text(re.sub(r'<url>.*?</url>', behalten_url, p.read_text(), flags=re.S))
    print(f'Aban Arcade archiviert. {len(seiten)} Seiten mit Offline-Hinweis.')


if __name__ == '__main__':
    if sys.argv[1:] == ['--ausnahmen']:
        ausnahmen()
    else:
        veroeffentlichen()
