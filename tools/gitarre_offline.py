"""Erzeugt die Liste öffentlicher Dateien für die Offline-Version des Gitarrenstudios."""
import argparse
from hashlib import sha256
from pathlib import Path
import json
import re

# Nur öffentliche Kursmedien, keine hochgeladenen Rohdateien oder Steuerdateien.
DATEI = re.compile(
    r'gitarrenstudio-(?:assets|kurs)/(?:(?:tipps|ue5|material|downloads)/)?'
    r'[A-Za-z0-9_][A-Za-z0-9_.-]*\.(?:js|css|json|webmanifest|woff2|webp|png|jpg|svg|mp3|mp4|pdf|txt)'
)
LISTE = 'gitarrenstudio-assets/offline.json'


def paket(ort):
    dateien = []

    def eintrag(pfad, url):
        inhalt = pfad.read_bytes()
        if not 0 < len(inhalt) <= 25 * 1024 * 1024:
            raise ValueError(f'Leere oder zu grosse Datei {url}')
        dateien.append({'url': '/' + url, 'bytes': len(inhalt), 'sha256': sha256(inhalt).hexdigest()})

    for name in ('gitarrenstudio', 'gitarrenstudio-song'):
        eintrag(ort / (name + '.html'), name)
    for name in ('gitarrenstudio-assets', 'gitarrenstudio-kurs'):
        ordner = ort / name
        if not ordner.is_dir() or ordner.is_symlink():
            raise ValueError(f'Kein Kursordner {name}')
        for pfad in sorted(ordner.rglob('*')):
            url = pfad.relative_to(ort).as_posix()
            if url != LISTE and DATEI.fullmatch(url) and pfad.is_file() and not pfad.is_symlink():
                eintrag(pfad, url)
    version = sha256(json.dumps(dateien, separators=(',', ':')).encode()).hexdigest()[:20]
    return {'version': version, 'bytes': sum(d['bytes'] for d in dateien),
            'count': len(dateien), 'files': dateien}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ordner', nargs='?', type=Path, default=Path(__file__).resolve().parents[1])
    ort = parser.parse_args().ordner.resolve()
    daten = paket(ort)
    ziel = ort / LISTE
    ziel.write_text(json.dumps(daten, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f"Gitarrenstudio offline · {daten['count']} Dateien · {daten['bytes']} Bytes · {daten['version']}")


if __name__ == '__main__':
    main()
