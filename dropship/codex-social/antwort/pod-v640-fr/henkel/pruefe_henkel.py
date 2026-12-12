"""Offline-Vergleich des Sprachpatches mit dem bestehenden Tassenprüfer. Keine Fremdaufrufe."""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

if not __debug__:
    raise SystemExit('Tests ohne -O ausführen.')
HIER = Path(__file__).resolve().parent
args = argparse.ArgumentParser()
args.add_argument("pruefer", type=Path)
args.add_argument("foto", type=Path)
opts = args.parse_args()
sys.path.insert(0, str(opts.pruefer.resolve()))
os.environ["GIT_NO_LAZY_FETCH"] = "1"
from pruefen import DE, EN, FR, QUELLE, original
from pruefen642 import pruefe
from vorschau import html, kandidat, pruefsumme

foto = opts.foto.read_bytes()
basis = original(QUELLE)
vorher = kandidat("6.4.0")
port = kandidat("6.4.2")
pruefsumme(port, "66e54d346e2887f635f557155d1f2e4d539c4a5331654e83c8a1a7fc76ae9adb")
with tempfile.TemporaryDirectory(dir=HIER) as tmp:
    pfad = Path(tmp) / QUELLE
    pfad.parent.mkdir(parents=True)
    pfad.write_bytes(basis)
    patch = HIER / 'fr-640-konsolidiert.patch'
    subprocess.run(["git", "apply", "--check", patch], cwd=tmp, check=True)
    subprocess.run(["git", "apply", patch], cwd=tmp, check=True)
    subprocess.run(["node", "--check", pfad], check=True)
    neu = pfad.read_bytes()
    pruefsumme(neu, "d7a83dc2673679cdae7810dac4047456e80097acc363d05df6a0bc871e2a7d9c")
    subprocess.run(["git", "apply", "--reverse", patch], cwd=tmp, check=True)
    assert pfad.read_bytes() == basis
assert len(vorher.splitlines()) == len(neu.splitlines())
assert sum(x != y for x,y in zip(vorher.splitlines(), neu.splitlines())) == 2
print('Patch, Syntax, Rücknahme und zwei geänderte Zeilen gegenüber dem bisherigen Sprachentwurf bestätigt.')
print('6.4.0 Sprachentwurf', hashlib.sha256(neu).hexdigest())
print('6.4.2 Entwurf unverändert', hashlib.sha256(port).hexdigest())

de = 'Das Motiv läuft rund um das Gefäss. Halte den Bereich am Henkel frei.'
fr = 'Le motif fait le tour du récipient. Laissez libre la zone près de l’anse.'
en = 'The design wraps around the vessel. Keep the area near the handle free.'

def hinweis(browser, code, lang, breite, erwartet):
    text = html(code, foto).replace('locale:"fr-CH"', f'locale:"{lang}"')
    with browser.new_context(viewport={"width": breite, "height": 844}, service_workers='block', offline=True) as ctx:
        ctx.route('**/*', lambda r: r.abort())
        page = ctx.new_page()
        page.set_default_timeout(4000)
        page.set_content(text)
        feld = page.locator('.lsp6').first
        feld.get_by_text(erwartet, exact=True).first.wait_for()
        inhalt = feld.inner_text()
        assert all((s in inhalt) == (s == erwartet) for s in (de,fr,en))

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
    try:
        hinweis(browser, vorher, 'fr-CH', 390, de)
        hinweis(browser, port, 'fr-CH', 390, fr)
        print('Gegenprobe bestätigt. Frühere 6.4.0-Fassung auf FR mit deutschem Hinweis, 6.4.2-Entwurf französisch.')
        for lang,texte,breite,satz in [('fr-CH',FR,390,fr),('fr',FR,390,fr),('de-CH',DE,390,de),('en',EN,390,en),('fr-CH',FR,1280,fr)]:
            hinweis(browser, neu, lang, breite, satz)
            referenz = pruefe(browser, basis, foto, lang, EN if lang=='en' else DE, breite)
            versuch = pruefe(browser, neu, foto, lang, texte, breite)
            assert referenz == versuch, lang
            print(f'{lang} {breite} px · Hinweis, Druck-PNG, Fotopixel, Bestellwerte, lokaler Entwurf bestätigt.')
    finally:
        browser.close()
