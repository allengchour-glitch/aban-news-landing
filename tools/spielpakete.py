"""Versionierte Medienpakete für Android. Keine Webseiten oder Skripte."""
from pathlib import Path
import hashlib
import io
import json
import sys
import zipfile


def gruppen():
    for root in ('models', 'audio', 'textures', 'assets/rift-rush', 'assets/menschheit/v2'):
        files = []
        size = 0
        for f in sorted(Path(root).rglob('*')):
            if 'stl' in f.parts or f.is_symlink() or not f.is_file():
                continue
            if f.suffix.lower() not in {'.glb', '.webp', '.mp3', '.ogg', '.jpg', '.png', '.hdr', '.wav'}:
                continue
            if f.name == 'hero0.webp' or root.endswith('/v2') and f.suffix != '.mp3':
                continue
            length = f.stat().st_size
            if files and (files[-1].parent != f.parent or size + length > 5*1024**2 or root == 'audio'):
                yield files
                size, files = 0, []
            files.append(f)
            size += length
        if files:
            yield files


def bauen(dest):
    dest.mkdir(parents=True, exist_ok=True)
    index = {}
    for files in gruppen():
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w') as archive:
            for f in files:
                archive.writestr(zipfile.ZipInfo(str(f)), f.read_bytes(), zipfile.ZIP_DEFLATED, 3)
        data = buf.getvalue()
        if len(data) > 24*1024**2:
            raise ValueError(files)
        key = hashlib.sha256(data).hexdigest()
        (dest / (key + '.zip')).write_bytes(data)
        index.update({str(f): key for f in files})
    (dest / 'index.json').write_text(json.dumps(index, sort_keys=True))
    print(len(index), 'Android-Mediendateien')


if __name__ == '__main__':
    bauen(Path(sys.argv[1]))
