#!/usr/bin/env python3
"""schriften.py — Schriften von Fontshare für Reel-Ebenen, zur LAUFZEIT geholt (27.12.2026, Betreiber: «add fontshare»).

LIZENZ (ITF Free Font License 2.0 vom 17.08.2026, gelesen 27.12.2026 auf fontshare.com/licenses/itf-ffl):
  * erlaubt: kostenlos, auch gewerblich, ausdrücklich in «Digital Advertising, Social Media, Video»;
  * verboten: die Schriftdateien weitergeben oder auf «publicly accessible servers» / in ein «repository» legen, verändern,
    in ein anderes Format wandeln oder zuschneiden (Subsetting).
  Unser Repo ist öffentlich → die Dateien liegen NUR in /tmp/fontshare (Ordner per FONTSHARE_ORDNER), nie unter automation/
  oder social/. Dieses Modul lehnt einen Zielordner im Repo ab. Das fertige Video darf überall hin.

Benutzung:  from schriften import pfad;  pfad('anzeige', 700) → '/tmp/fontshare/clash-display-700.ttf' oder None
            None = nicht geladen/geprüft → der Aufrufer nimmt Inter Display (automation/reel/fonts/, OFL) wie bisher.
            python3 automation/reel/schriften.py            → holt alle Schnitte, eine Zeile je Datei
            python3 automation/reel/schriften.py --selbsttest

Falle (27.12. gemessen): die CSS-Antwort der Fontshare-API hängt an JEDE Anfrage zusätzlich «Satoshi» an. Wer nur nach dem
Schnitt (font-weight) greift, überschreibt Clash Display 500/700 mit Satoshi. Darum zählt nur der Block mit dem erwarteten
Familiennamen, und der Name wird danach IN der Datei gegengeprüft (getname).
"""
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# rolle → (Kennung in der API, Familienname in der Datei, Schnitte)
ROLLEN = {
    'anzeige': ('clash-display', 'Clash Display', (600, 700)),     # Hook, Preis
    'text': ('general-sans', 'General Sans', (500, 600)),          # Titel, Fusszeile
}
# Alles, was unsere Ebenen drucken: Umlaute, Französisch, Guillemets, Preis- und Trennzeichen
PFLICHTZEICHEN = "ABCÄÖÜabcäöüéèàçêô«»–·’0123456789CHF.,&%×"
API = 'https://api.fontshare.com/v2/css?f[]={kennung}@{schnitte}&display=swap'
_CACHE = {}


def ordner():
    o = os.path.abspath(os.environ.get('FONTSHARE_ORDNER', '/tmp/fontshare'))
    if os.path.commonpath([o, REPO]) == REPO:
        raise RuntimeError('Fontshare-Dateien dürfen nicht ins öffentliche Repo (ITF FFL §02): ' + o)
    return o


def _curl(url, ziel, frist=25):
    r = subprocess.run(['curl', '-sS', '-g', '--fail', '--max-time', str(frist), '-o', ziel, url], capture_output=True, text=True)
    return r.returncode == 0 and os.path.isfile(ziel) and os.path.getsize(ziel) > 0


def _bild(f, z):
    im = Image.new('L', (160, 160), 0)
    ImageDraw.Draw(im).text((20, 20), z, font=f, fill=255)
    return im.tobytes()


def fehlende_zeichen(datei, zeichen=PFLICHTZEICHEN):
    """Zeichen, die diese Datei nicht hat: sie sehen gleich aus wie ein garantiert unbekanntes Zeichen (.notdef) oder leer."""
    f = ImageFont.truetype(datei, 80)
    leer = {_bild(f, chr(0xE123)), _bild(f, chr(0x10FFFF)), _bild(f, ' ')}
    return [z for z in zeichen if _bild(f, z) in leer]


# Clash Display Bold trägt in der Datei selbst den Familiennamen «false» (Fehler des Herausgebers, gemessen 27.12.2026).
NAMENSFEHLER = {'Clash Display': 'false'}


def pruefen(datei, familie):
    """True, wenn die Datei eine TrueType-Schrift der erwarteten Familie mit allen Pflichtzeichen ist."""
    try:
        with open(datei, 'rb') as h:
            if h.read(4) not in (b'\x00\x01\x00\x00', b'OTTO'):
                return False
        name = (ImageFont.truetype(datei, 20).getname()[0] or '').lower()
        if not (name.startswith(familie.lower()) or name == NAMENSFEHLER.get(familie)):
            return False
        return not fehlende_zeichen(datei)
    except Exception:
        return False


def css_adressen(css, familie):
    """{Schnitt: Adresse der .ttf} — nur Blöcke der erwarteten Familie (die API liefert ungefragt weitere mit)."""
    aus = {}
    for block in re.findall(r'@font-face\s*\{(.*?)\}', css, re.S):
        fam = re.search(r"font-family:\s*['\"]([^'\"]+)", block)
        gew = re.search(r'font-weight:\s*(\d+)', block)
        ttf = re.search(r"url\(['\"]?((?:https?:)?//cdn\.fontshare\.com/[^'\")]+\.ttf)", block)
        kursiv = re.search(r'font-style:\s*italic', block)
        if fam and gew and ttf and not kursiv and fam[1] == familie:
            u = ttf[1]
            aus[int(gew[1])] = u if u.startswith('http') else 'https:' + u
    return aus


def holen(rolle):
    """Lädt fehlende Schnitte einer Rolle. Rückgabe {Schnitt: Pfad} der geprüften Dateien."""
    kennung, familie, schnitte = ROLLEN[rolle]
    ziel = ordner()
    os.makedirs(ziel, exist_ok=True)
    da = {g: p for g in schnitte for p in [os.path.join(ziel, f'{kennung}-{g}.ttf')] if os.path.isfile(p) and pruefen(p, familie)}
    if len(da) == len(schnitte):
        return da
    with tempfile.TemporaryDirectory(dir=ziel) as tmp:
        css = os.path.join(tmp, 'a.css')
        if not _curl(API.format(kennung=kennung, schnitte=','.join(map(str, schnitte))), css):
            return da
        with open(css, encoding='utf-8', errors='replace') as h:
            adr = css_adressen(h.read(), familie)
        for g in schnitte:
            if g in da or g not in adr:
                continue
            t = os.path.join(tmp, f'{g}.ttf')
            if _curl(adr[g], t) and pruefen(t, familie):
                p = os.path.join(ziel, f'{kennung}-{g}.ttf')
                os.replace(t, p)            # erst nach der Prüfung an den endgültigen Platz (kein halber Download)
                da[g] = p
    return da


def pfad(rolle, schnitt):
    """Pfad einer geprüften Fontshare-Schrift oder None (offline, abgelehnt, FONTSHARE=0)."""
    if os.environ.get('FONTSHARE') == '0':
        return None
    if rolle not in _CACHE:
        try:
            _CACHE[rolle] = holen(rolle)
        except Exception:
            _CACHE[rolle] = {}
    return _CACHE[rolle].get(schnitt)


def selbsttest():
    n = 0

    def ok(b, was):
        nonlocal n
        if not b:
            raise SystemExit('SELBSTTEST FEHLER: ' + was)
        n += 1
    css = ("@font-face{font-family:'Clash Display';src:url('//cdn.fontshare.com/a.woff2') format('woff2'),url('//cdn.fontshare.com/a.ttf');"
           "font-weight:700;font-style:normal}@font-face{font-family:'Satoshi';src:url('//cdn.fontshare.com/falsch.ttf');font-weight:700;"
           "font-style:normal}@font-face{font-family:'Clash Display';src:url('//cdn.fontshare.com/kursiv.ttf');font-weight:600;font-style:italic}"
           "@font-face{font-family:'Clash Display';src:url('//boese.example/x.ttf');font-weight:500;font-style:normal}")
    a = css_adressen(css, 'Clash Display')
    ok(a == {700: 'https://cdn.fontshare.com/a.ttf'}, f'angehängte Familie, Kursiv und fremder Host müssen draussen bleiben: {a}')
    ok(css_adressen(css, 'General Sans') == {}, 'unbekannte Familie')
    alt = os.environ.get('FONTSHARE_ORDNER')
    os.environ['FONTSHARE_ORDNER'] = os.path.join(REPO, 'automation', 'reel', 'fonts')
    try:
        ordner(); ok(False, 'Zielordner im Repo muss abgelehnt werden')
    except RuntimeError:
        ok(True, '')
    finally:
        os.environ.pop('FONTSHARE_ORDNER') if alt is None else os.environ.__setitem__('FONTSHARE_ORDNER', alt)
    inter = os.path.join(REPO, 'automation', 'reel', 'fonts', 'InterDisplay-Bold.otf')
    ok(not pruefen(inter, 'Clash Display'), 'falsche Familie muss durchfallen')
    ok(pruefen(inter, 'Inter'), 'richtige Familie mit allen Zeichen muss bestehen')
    ok(fehlende_zeichen(inter, 'Ä漢') == ['漢'], 'fehlendes Zeichen muss erkannt werden')
    with tempfile.TemporaryDirectory() as t:
        k = os.path.join(t, 'k.ttf')
        with open(inter, 'rb') as q, open(k, 'wb') as h:
            h.write(q.read(3000))
        ok(not pruefen(k, 'Inter'), 'halber Download muss durchfallen')
    r = subprocess.run(['git', '-C', REPO, 'ls-files', '*clash-display*', '*general-sans*', '*fontshare*.ttf', '*fontshare*.woff*'], capture_output=True, text=True)
    ok(not r.stdout.strip(), 'Fontshare-Datei liegt im Repo: ' + r.stdout)
    os.environ['FONTSHARE'] = '0'
    ok(pfad('anzeige', 700) is None, 'FONTSHARE=0 schaltet ab')
    os.environ.pop('FONTSHARE')
    print(f'schriften.py Selbsttest: {n}/{n} ok')


if __name__ == '__main__':
    if '--selbsttest' in sys.argv:
        selbsttest(); sys.exit(0)
    alle = True
    for rolle, (kennung, familie, schnitte) in ROLLEN.items():
        da = holen(rolle)
        for g in schnitte:
            alle &= g in da
            print(f"{rolle:8} {familie} {g}: {da.get(g, 'FEHLT (Inter Display springt ein)')}")
    sys.exit(0 if alle else 3)
