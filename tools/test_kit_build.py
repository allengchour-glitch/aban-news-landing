"""Geschützten Paketbau mit lokalen Vorlagen und Testwerten prüfen. Kein Netz oder Stripe."""
from contextlib import redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import sys
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("kit_bau_test", ROOT / "automation/build_kit_zips.py")
bau = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bau)
produktbau = sys.modules[bau.build_bundle.__module__]


def demo_branche(root, slug, lang, title="Demo"):
    pdf = root / produktbau.branchen_pdf(slug, lang)
    pdf.parent.mkdir(parents=True, exist_ok=True)
    pdf.write_bytes(b"%PDF-1.4\nNUR TEST " + slug.encode() + b"\n%%EOF\n")
    return {"slug": slug, "title": title}


def demo_textpaket(slug):
    if slug == 'prompt-bibliothek':
        zeilen = [f'{i}. **Test** Text {i}' for i in range(1, 42)]
        return ('> 100+ erprobte Prompts zum Testen.\n\n' + '\n'.join(zeilen)
                + '\n## Bonus\n1. **Regel** Zusatz\n')
    zeilen = [f'**{gruppe}{i} Test**\n> Text {i}'
              for gruppe, zahl in zip('ABCDE', (3, 5, 3, 2, 3)) for i in range(1, zahl + 1)]
    return '> 40 sofort nutzbare Vorlagen zum Testen.\n\n' + '\n'.join(zeilen) + '\n- Tipp\n'


class EinzelpaketFrischTest(unittest.TestCase):
    def test_entfernte_quellinhalte_bleiben_nicht_im_neuen_paket(self):
        for lang in ('de', 'en'):
            with self.subTest(lang=lang), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                curated = root / 'content/packs' / lang / 'demo'
                curated.mkdir(parents=True)
                (curated / 'AKTUELL.txt').write_text('NEUE DEMOVORLAGE')
                (curated / 'ALT.txt').write_text('ENTFERNTE DEMOVORLAGE')
                extra = root / 'zusatz'
                extra.mkdir()
                (extra / 'DEMO.txt').write_text('ALTER ZUSATZ')
                (curated / 'INHALT.json').write_text(json.dumps({'ordner': {'zusatz': 'zusatz'}}))
                with patch.object(produktbau, 'REPO', root):
                    first = produktbau.build_single('demo', lang, require_curated=True)
                    with zipfile.ZipFile(first) as z:
                        self.assertEqual(z.read('zusatz/DEMO.txt').decode(), 'ALTER ZUSATZ')
                        self.assertIn('ALT.txt', z.namelist())
                    (curated / 'ALT.txt').unlink()
                    (curated / 'INHALT.json').unlink()
                    archive = produktbau.build_single('demo', lang, require_curated=True)
                with zipfile.ZipFile(archive) as z:
                    self.assertIsNone(z.testzip())
                    self.assertEqual(set(z.namelist()), {'AKTUELL.txt', 'LIESMICH.txt'})
                    self.assertEqual(z.read('AKTUELL.txt').decode(), 'NEUE DEMOVORLAGE')
                self.assertFalse((archive.with_suffix('') / 'ALT.txt').exists())
                self.assertFalse((archive.with_suffix('') / 'zusatz').exists())
                self.assertFalse(list(archive.parent.glob('.pack-bau-*')))

    def test_entferntes_optionales_pdf_bleibt_nicht_im_generierten_paket(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pdf = root / 'downloads/branchen/ki-schnellstart-demo.pdf'
            pdf.parent.mkdir(parents=True)
            pdf.write_bytes(b'NUR DEMO-PDF')
            with patch.object(produktbau, 'REPO', root), patch.object(produktbau, 'gen_prompts', return_value='DEMO'):
                produktbau.build_single('demo', require_curated=False)
                pdf.unlink()
                archive = produktbau.build_single('demo', require_curated=False)
            with zipfile.ZipFile(archive) as z:
                self.assertEqual(set(z.namelist()), {'prompts.md', 'checkliste.md', 'LIESMICH.txt'})

    def test_baufehler_erhaelt_vorheriges_paket_und_archiv(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            curated = root / 'content/packs/de/demo'
            curated.mkdir(parents=True)
            (curated / 'DEMO.txt').write_text('ALTER DEMOSTAND')
            with patch.object(produktbau, 'REPO', root):
                archive = produktbau.build_single('demo', require_curated=True)
                before = archive.read_bytes()
                (curated / 'DEMO.txt').write_text('NEUER DEMOSTAND')
                (curated / 'INHALT.json').write_text(json.dumps({'ordner': {'zusatz': 'fehlt'}}))
                with self.assertRaises(FileNotFoundError):
                    produktbau.build_single('demo', require_curated=True)
            self.assertEqual(archive.read_bytes(), before)
            self.assertEqual((archive.with_suffix('') / 'DEMO.txt').read_text(), 'ALTER DEMOSTAND')
            self.assertFalse(list(archive.parent.glob('.pack-bau-*')))

    def test_archiv_uebernahmefehler_stellt_paketordner_wieder_her(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            curated = root / 'content/packs/de/demo'
            curated.mkdir(parents=True)
            (curated / 'DEMO.txt').write_text('ALTER DEMOSTAND')
            with patch.object(produktbau, 'REPO', root):
                archive = produktbau.build_single('demo', require_curated=True)
                before = archive.read_bytes()
                (curated / 'DEMO.txt').write_text('NEUER DEMOSTAND')
                replace = Path.replace
                def fail_archive(path, target):
                    if target == archive:
                        raise OSError('NUR TEST: Archiv nicht schreibbar')
                    return replace(path, target)
                with patch.object(Path, 'replace', fail_archive), self.assertRaises(OSError):
                    produktbau.build_single('demo', require_curated=True)
            self.assertEqual(archive.read_bytes(), before)
            self.assertEqual((archive.with_suffix('') / 'DEMO.txt').read_text(), 'ALTER DEMOSTAND')
            self.assertFalse(list(archive.parent.glob('.pack-bau-*')))


class KuratiertePflichtquelleTest(unittest.TestCase):
    """Produktzuordnung und vollständige Quellen mit rein erfundenen Paketen prüfen."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / 'data').mkdir()
        (self.root / 'automation').mkdir()

    def katalog(self, lang, rows, path=None):
        path = path or self.root / 'data' / ('kit-catalog-en.json' if lang == 'en' else 'kit-catalog.json')
        path.write_text(json.dumps(rows))
        return path

    def altstand(self, slug, lang):
        pack = self.root / 'downloads/packs' / (lang if lang != 'de' else '') / slug
        pack.mkdir(parents=True)
        (pack / 'BEHALTEN.txt').write_bytes(b'NUR ERFUNDENER ALTER PAKETSTAND')
        archive = Path(str(pack) + '.zip')
        with zipfile.ZipFile(archive, 'w') as z:
            z.writestr('BEHALTEN.txt', 'NUR ERFUNDENER ALTER PAKETSTAND')
        return pack, archive, archive.read_bytes()

    def unveraendert(self, pack, archive, vorher):
        self.assertEqual(archive.read_bytes(), vorher)
        self.assertEqual({p.name for p in pack.iterdir()}, {'BEHALTEN.txt'})
        self.assertEqual((pack / 'BEHALTEN.txt').read_bytes(), b'NUR ERFUNDENER ALTER PAKETSTAND')
        self.assertFalse(list(pack.parent.glob('.pack-bau-*')))

    def test_unbrauchbare_pflichtquelle_stoppt_ohne_generischen_ersatz(self):
        for lang in ('de', 'en'):
            for zustand in ('fehlt', 'leer', 'nullbyte', 'datei', 'leeres-inhalt'):
                with self.subTest(lang=lang, zustand=zustand):
                    slug = 'demo-' + lang + '-' + zustand
                    self.katalog(lang, [{'slug': slug, 'standalone': True}])
                    curated = self.root / 'content/packs' / lang / slug
                    curated.parent.mkdir(parents=True, exist_ok=True)
                    if zustand == 'datei':
                        curated.write_text('NUR DEMO, KEIN QUELLVERZEICHNIS')
                    elif zustand != 'fehlt':
                        curated.mkdir()
                        if zustand == 'nullbyte':
                            (curated / 'LEER.txt').write_bytes(b'')
                        elif zustand == 'leeres-inhalt':
                            (curated / 'INHALT.json').write_text('{"ordner":{},"dateien":{}}')
                    pack, archive, vorher = self.altstand(slug, lang)
                    with patch.object(produktbau, 'REPO', self.root), patch.object(produktbau, 'gen_prompts', return_value='UNERLAUBTER DEMOFALLBACK') as generieren:
                        with self.assertRaises((ValueError, FileNotFoundError)):
                            produktbau.build_single(slug, lang)
                        generieren.assert_not_called()
                    self.unveraendert(pack, archive, vorher)

    def test_anleitung_oder_fremde_datei_ersetzt_keine_produktdatei(self):
        for slug, datei in (
                ('ki-sichtbarkeit-audit', 'ki-sichtbarkeit-audit.html'),
                ('budget-plan', 'budget-plan.html'),
                ('hochzeits-budget', 'Hochzeits-Budget.xlsx'),
                ('strategie-pruefstand', 'daytrading_test.py'),
                ('vorlagen-set', 'vorlagen.md'),
                ('prompt-bibliothek', 'prompts.md'),
                ('notfall-ordner', 'notfall-ordner.pdf')):
            with self.subTest(slug=slug):
                self.katalog('de', [{'slug': slug, 'standalone': True}])
                if slug == 'hochzeits-budget':
                    self.demo_hochzeit()
                quelle = self.root / 'content/packs/de' / slug
                quelle.mkdir(parents=True)
                for name in ('LIESMICH.txt', 'ANLEITUNG.md', 'checkliste.md', 'fremd.html',
                             'notfall-ordner-leseprobe.pdf', 'hochzeits-budget.html',
                             'meine_regel.py', 'pruefstand.py'):
                    (quelle / name).write_text('TEST')
                pack, archiv, vorher = self.altstand(slug, 'de')
                with patch.object(produktbau, 'REPO', self.root):
                    for inhalt in (None, b'', b'  \n'):
                        if inhalt is not None:
                            (quelle / datei).write_bytes(inhalt)
                        with self.assertRaises(ValueError):
                            produktbau.build_single(slug)
                        self.unveraendert(pack, archiv, vorher)
                    (quelle / datei).write_bytes(b'ERFUNDENES PRODUKT')
                    if slug in ('vorlagen-set', 'prompt-bibliothek', 'notfall-ordner'):
                        # Echte Formularfelder prüft die separate private Lieferprobe.
                        with self.assertRaises(ValueError):
                            produktbau.build_single(slug)
                        self.unveraendert(pack, archiv, vorher)
                        continue
                    erwartet = b'ERFUNDENES PRODUKT'
                    if slug == 'hochzeits-budget':
                        with self.assertRaises(ValueError):
                            produktbau.build_single(slug)
                        self.unveraendert(pack, archiv, vorher)
                        original = ROOT / 'content/packs/de/hochzeits-budget' / datei
                        shutil.copyfile(original, quelle / datei)
                    if slug == 'budget-plan':
                        self.demo_budgetplan()
                        erwartet = b'<script>BUDGET</script>'
                    with zipfile.ZipFile(produktbau.build_single(slug)) as z:
                        if slug == 'hochzeits-budget':
                            self.assertEqual(z.read('hochzeits-budget.html'), b'<script>HOCHZEIT</script>')
                            self.pruefe_hochzeitstabelle(z.read(datei))
                            self.assertEqual((quelle / datei).read_bytes(), original.read_bytes())
                        else:
                            self.assertEqual(z.read(datei), erwartet)
                            self.assertEqual((quelle / datei).read_bytes(), b'ERFUNDENES PRODUKT')

    def test_textpakete_zaehlen_nur_nutztexte_und_erhalten_den_letzten_stand(self):
        for slug, datei, umfang, letzte, doppelt in (
                ('prompt-bibliothek', 'prompts.md', '41 Prompts', '41. **Test** Text 41', '40. **Test** Text 41'),
                ('vorlagen-set', 'vorlagen.md', '16 Vorlagen', '**E3 Test**\n> Text 3', '**E2 Test**\n> Text 3')):
            with self.subTest(slug=slug):
                self.katalog('de', [{'slug': slug, 'standalone': True}])
                quelle = self.root / 'content/packs/de' / slug
                quelle.mkdir(parents=True)
                (quelle / 'checkliste.md').write_text('DEMO')
                text = demo_textpaket(slug)
                pack, archiv, vorher = self.altstand(slug, 'de')
                with patch.object(produktbau, 'REPO', self.root):
                    kopf, rest = text.split('\n', 1)
                    for defekt in (rest, kopf + '\n' + text, text.replace(letzte, ''),
                                   text.replace(letzte, doppelt), text.replace(letzte, letzte.split(' Text')[0])):
                        (quelle / datei).write_text(defekt)
                        with self.assertRaises(ValueError):
                            produktbau.build_single(slug)
                        self.unveraendert(pack, archiv, vorher)
                    (quelle / datei).write_text(text)
                    with zipfile.ZipFile(produktbau.build_single(slug)) as z:
                        ergebnis = z.read(datei).decode()
                    self.assertEqual(ergebnis, '> ' + umfang + ' zum Testen.\n' + text.split('\n', 1)[1])
                    self.assertEqual((quelle / datei).read_text(), text)
                for name in ('kit-catalog', 'shop-products'):
                    daten = json.loads((ROOT / 'data' / (name + '.json')).read_text())
                    [produkt] = [p for p in daten if p['slug'] == slug]
                    self.assertTrue(produkt['desc'].startswith(umfang + ' '), name)

    def pruefe_hochzeitstabelle(self, daten):
        with zipfile.ZipFile(io.BytesIO(daten)) as x:
            budget = ET.fromstring(x.read('xl/worksheets/sheet1.xml'))
            plan = ET.fromstring(x.read('xl/worksheets/sheet2.xml'))
            stile = ET.fromstring(x.read('xl/styles.xml'))
            for adresse in ('O11', 'O12'):
                formel = budget.findtext(f".//{{*}}c[@r='{adresse}']/{{*}}f")
                self.assertTrue(formel.startswith('IF(O10>35,"Siehe App",'))
            for zeile in (12, 51):
                formel = budget.findtext(f".//{{*}}c[@r='H{zeile}']/{{*}}f")
                self.assertIn('ROUND(', formel)
            for zeile in (6, 40):
                self.assertIn('ROUNDUP(', plan.findtext(f".//{{*}}c[@r='G{zeile}']/{{*}}f"))
            formate = stile.find('{*}cellXfs')
            geld = stile.find(".//{*}numFmt[@numFmtId='164']")
            self.assertIn('#,##0.00', geld.get('formatCode'))
            for adresse, fmt in [('B4', '3'), ('O8', '3'), ('E12', '10'), ('O11', '164')]:
                zelle = budget.find(f".//{{*}}c[@r='{adresse}']")
                self.assertEqual(formate[int(zelle.get('s'))].get('numFmtId'), fmt)

    def test_hochzeitstabelle_erneut_bauen_und_unbekannte_formeln_sperren(self):
        original = ROOT / 'content/packs/de/hochzeits-budget/Hochzeits-Budget.xlsx'
        datei = self.root / 'hochzeit.xlsx'
        shutil.copyfile(original, datei)
        produktbau.hochzeit_tabelle(datei)
        vorher = datei.read_bytes()
        produktbau.hochzeit_tabelle(datei)
        self.assertEqual(datei.read_bytes(), vorher)

        with zipfile.ZipFile(original) as quelle, zipfile.ZipFile(datei, 'w') as ziel:
            for eintrag in quelle.infolist():
                daten = quelle.read(eintrag)
                if eintrag.filename == 'xl/worksheets/sheet1.xml':
                    daten = daten.replace(b'D51*MIN(1,MAX(0,N(E51)))', b'0')
                ziel.writestr(eintrag, daten)
        vorher = datei.read_bytes()
        with self.assertRaisesRegex(ValueError, 'H51'):
            produktbau.hochzeit_tabelle(datei)
        self.assertEqual(datei.read_bytes(), vorher)

    def demo_hochzeit(self):
        quellen = self.root / 'tools/hochzeit'
        quellen.mkdir(parents=True)
        (quellen / 'engine.js').write_text('HOCHZEIT')
        (quellen / 'hochzeits-budget.src.html').write_text('<script>/*ENGINE*/</script>')

    def test_gaesteliste_in_vorschau_und_hochzeitsplan(self):
        tools = ROOT / 'tools'
        html, engine = produktbau.plan_bauen(tools, 'hochzeits-budget')
        seite = ROOT / 'hochzeit-budget-rechner.html'
        self.assertIn('/*ENGINE-START*/\n' + engine + '\n/*ENGINE-END*/', seite.read_text())
        for zone in ('Europe/Zurich', 'America/New_York'):
            with self.subTest(zeitzone=zone):
                env = dict(os.environ, TZ=zone)
                subprocess.run(['node', tools / 'hochzeit/test_engine.js'], env=env, check=True, timeout=15)
                subprocess.run(['node', tools / 'hochzeit/test_anzeige.mjs', seite],
                               input=html, text=True, env=env, check=True, timeout=15)

    def demo_budgetplan(self):
        quellen = self.root / 'tools/budget'
        quellen.mkdir(parents=True)
        (quellen / 'engine.js').write_text('BUDGET')
        (quellen / 'budget-plan.src.html').write_text('<script>/*ENGINE*/</script>')

    def test_budget_app_und_oeffentliche_rechner(self):
        tools = ROOT / 'tools'
        for slug, seite in [('budget-plan', 'budget-rechner-schweiz.html'),
                            ('finanz-kompass', 'finanz-kompass-schweiz.html')]:
            html, engine = produktbau.plan_bauen(tools, slug)
            self.assertIn(engine, html)
            self.assertIn('/*ENGINE-START*/\n' + engine + '\n/*ENGINE-END*/', (ROOT / seite).read_text())
            modul = 'budget' if slug == 'budget-plan' else 'kompass'
            subprocess.run(['node', tools / modul / 'test_anzeige.mjs'], input=html,
                           text=True, check=True, timeout=15)
        subprocess.run(['node', tools / 'budget/test_engine.js'], check=True, timeout=15)
        subprocess.run(['node', tools / 'kompass/test_engine.js'], check=True, timeout=15)

    def demo_schuldenplan(self):
        quellen = self.root / 'tools/schulden'
        quellen.mkdir(parents=True)
        (quellen / 'engine.js').write_text('DEMO')
        (quellen / 'schulden-plan.src.html').write_text('<script>/*ENGINE*/</script>')
        return quellen

    def test_monatsplan_export_nach_dem_leeren(self):
        html, _ = produktbau.plan_bauen(ROOT / 'tools', 'schulden-plan')
        subprocess.run(['node', ROOT / 'tools/schulden/test_export.mjs'],
                       input=html, text=True, check=True, timeout=15)

    def test_schuldenplan_erneuern_ohne_die_quelle_zu_aendern(self):
        slug = 'schulden-plan'
        self.katalog('de', [{'slug': slug, 'standalone': True}])
        quellen = self.demo_schuldenplan()
        quelle = self.root / 'content/packs/de' / slug
        quelle.mkdir(parents=True)
        (quelle / 'ANLEITUNG.md').write_text('HILFE')
        app = quelle / 'schulden-plan.html'
        pack, archiv, vorher = self.altstand(slug, 'de')
        with patch.object(produktbau, 'REPO', self.root):
            with self.assertRaises(ValueError):
                produktbau.build_single(slug)
            app.write_text('ALTER STAND')
            for engine, vorlage in [('', '/*ENGINE*/'), ('DEMO', 'leer'), ('DEMO', '/*ENGINE*/' * 2)]:
                (quellen / 'engine.js').write_text(engine)
                (quellen / 'schulden-plan.src.html').write_text(vorlage)
                with self.assertRaises(ValueError):
                    produktbau.build_single(slug)
                self.unveraendert(pack, archiv, vorher)
            (quellen / 'schulden-plan.src.html').write_text('<script>/*ENGINE*/</script>')
            with zipfile.ZipFile(produktbau.build_single(slug)) as z:
                self.assertEqual(z.read(app.name), b'<script>DEMO</script>')
            self.assertEqual(app.read_text(), 'ALTER STAND')

    def test_finanz_kompass_braucht_auch_die_zugesagten_teilpakete(self):
        self.demo_schuldenplan()
        self.demo_budgetplan()
        self.demo_hochzeit()
        for name in ('mietzins', 'kompass'):
            ordner = self.root / 'tools' / name
            ordner.mkdir()
            (ordner / 'engine.js').write_text(name.upper())
        (ordner / 'kompass.src.html').write_text('<script>/*ENGINES*/</script>')
        slug = 'finanz-kompass'
        self.katalog('de', [{'slug': slug, 'standalone': True}])
        self.katalog('en', [])
        quelle = self.root / 'content/packs/de' / slug
        quelle.mkdir(parents=True)
        (quelle / 'finanz-kompass.html').write_text('TEST')
        (quelle / 'ANLEITUNG.md').write_text('TEST')
        (quelle / 'LIESMICH.txt').write_text('TEST')
        kits = self.root / 'downloads/kits'
        kits.mkdir(parents=True)
        (kits / 'vorher.zip').write_bytes(b'ALT')
        with patch.object(produktbau, 'REPO', self.root), patch.object(bau, 'REPO', self.root), \
             patch.object(bau, 'KITS', kits), patch.dict(os.environ, {'DOWNLOAD_SALT': 'nur-demo'}, clear=True), \
             redirect_stdout(io.StringIO()) as ausgabe:
            self.assertEqual(bau.main(), 1)
            self.assertEqual([p.read_bytes() for p in kits.iterdir()], [b'ALT'])
            self.assertNotIn('nur-demo', ausgabe.getvalue())
            self.assertNotIn(str(self.root), ausgabe.getvalue())
            # Ein lesbares Manifest ohne eine zugesagte Excel-Vorlage reicht ebenfalls nicht.
            (self.root / 'demo').write_bytes(b'TEST')
            dateien = {name: 'demo' for name in produktbau.PFLICHTDATEIEN_DE[slug] if '/' in name}
            budget = '1 Budget/Budget-Plan-Anleitung.pdf'
            schulden = '3 Schulden/Schulden-Plan-Anleitung.pdf'
            for ziel, produkt in ((budget, 'budget-plan'), (schulden, 'schulden-plan')):
                pfad = Path('content/etsy') / produkt / 'dateien' / Path(ziel).name
                (self.root / pfad).parent.mkdir(parents=True)
                (self.root / pfad).write_bytes(b'%PDF-1.4\nTEST ' + produkt.encode() + b'\n%%EOF\n')
                dateien[ziel] = str(pfad)
            excel = '1 Budget/Budget-Plan-Schweiz.xlsx'
            del dateien[excel]
            manifest = quelle / 'INHALT.json'
            manifest.write_text(json.dumps({'dateien': dateien}))
            self.assertEqual(bau.main(), 1)
            self.assertEqual([p.read_bytes() for p in kits.iterdir()], [b'ALT'])
            hochzeit_excel = '4 Bonus Hochzeit/Hochzeits-Budget.xlsx'
            dateien[hochzeit_excel] = 'hochzeit.xlsx'
            shutil.copyfile(ROOT / 'content/packs/de/hochzeits-budget/Hochzeits-Budget.xlsx',
                            self.root / 'hochzeit.xlsx')
            dateien[excel] = 'demo.xlsx'
            manifest.write_text(json.dumps({'dateien': dateien}))
            # Abweichende Arbeitsmappe oder leere Budget-Engine stoppen vor dem Austausch.
            blatt = 'xl/worksheets/sheet1.xml'
            vorlage = self.root / 'demo.xlsx'
            sparplan = 'SUMIF(D13:D42,"Sparen",F13:F42)'
            for formel in ('FEHLER', sparplan + '+MAX(B47,0)'):
                with zipfile.ZipFile(vorlage, 'w') as x:
                    x.writestr(blatt, '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                               '<sheetData><row r="51"><c r="A51"><is><t>Sparen (inkl. Überschuss)</t></is></c>'
                               f'<c r="B51"><f>{formel}</f></c></row><row r="55">'
                               '<c r="A55"><is><t>Monate bis zum Ziel</t></is></c></row></sheetData></worksheet>')
                    x.writestr('behalten.txt', b'UNVERAENDERT')
                if formel == 'FEHLER':
                    self.assertEqual(bau.main(), 1)
                    self.assertEqual([p.read_bytes() for p in kits.iterdir()], [b'ALT'])
            vorher = vorlage.read_bytes()
            engine = self.root / 'tools/budget/engine.js'
            engine.write_text('')
            self.assertEqual(bau.main(), 1)
            self.assertEqual([p.read_bytes() for p in kits.iterdir()], [b'ALT'])
            engine.write_text('BUDGET')
            hochzeit = self.root / 'tools/hochzeit/engine.js'
            hochzeit.write_text('')
            self.assertEqual(bau.main(), 1)
            self.assertEqual([p.read_bytes() for p in kits.iterdir()], [b'ALT'])
            hochzeit.write_text('HOCHZEIT')
            # Richtige Namen und eine gültige ZIP-Prüfsumme reichen nicht aus.
            for falsch in ({budget: dateien[schulden], schulden: dateien[budget]},
                           {schulden: dateien[budget]}, {budget: 'demo'}):
                manifest.write_text(json.dumps({'dateien': {**dateien, **falsch}}))
                self.assertEqual(bau.main(), 1)
                self.assertEqual([p.read_bytes() for p in kits.iterdir()], [b'ALT'])
            manifest.write_text(json.dumps({'dateien': dateien}))
            self.assertEqual(bau.main(), 0)
            neu, = kits.iterdir()
            with zipfile.ZipFile(neu) as z:
                for ziel in (budget, schulden):
                    self.assertEqual(z.read(ziel), (self.root / dateien[ziel]).read_bytes())
                with zipfile.ZipFile(io.BytesIO(z.read(excel))) as x:
                    self.assertIn(f'<f>MAX(0,{sparplan}+B47)</f>', x.read(blatt).decode())
                    self.assertEqual(x.read('behalten.txt'), b'UNVERAENDERT')
                self.assertEqual(z.read('1 Budget/budget-plan.html'), b'<script>BUDGET</script>')
                self.assertEqual(z.read('3 Schulden/schulden-plan.html'), b'<script>DEMO</script>')
                self.pruefe_hochzeitstabelle(z.read(hochzeit_excel))
                self.assertEqual(z.read('4 Bonus Hochzeit/hochzeits-budget.html'), b'<script>HOCHZEIT</script>')
                self.assertEqual(z.read('finanz-kompass.html'), b'<script>BUDGET\nDEMO\nMIETZINS\nKOMPASS</script>')
            self.assertEqual(vorlage.read_bytes(), vorher)

    def test_einzelprodukt_wird_nicht_zur_branche_oder_zum_bundle(self):
        slug = 'budget-plan'
        with patch.object(produktbau, 'REPO', self.root), patch.object(produktbau, 'gen_prompts') as prompts:
            with self.assertRaisesRegex(ValueError, 'Eigenständiges Produkt'):
                produktbau.build_single(slug, require_curated=False)
            prompts.assert_not_called()
            for bundle, mitglied in ((slug, 'branche'), ('alle-kits', slug)):
                with self.assertRaisesRegex(ValueError, 'Eigenständiges Produkt'):
                    produktbau.build_bundle(bundle, [mitglied])

    def test_kuratierte_dateien_und_manifest_zusatz_bleiben_bytegleich(self):
        for lang in ('de', 'en'):
            with self.subTest(lang=lang):
                slug = 'demo-' + lang
                self.katalog(lang, [{'slug': slug, 'standalone': True}])
                curated = self.root / 'content/packs' / lang / slug
                curated.mkdir(parents=True)
                (curated / 'DEMO.bin').write_bytes(b'\x00NUR DEMO\xff')
                (curated / 'LIESMICH.txt').write_text('NUR KURATIERTE DEMOANLEITUNG')
                (self.root / 'zusatz.txt').write_bytes(b'NUR ZUSATZ')
                (curated / 'INHALT.json').write_text(json.dumps({'dateien': {'unterordner/zusatz.txt': 'zusatz.txt'}}))
                with patch.object(produktbau, 'REPO', self.root), patch.object(produktbau, 'gen_prompts') as generieren:
                    archive = produktbau.build_single(slug, lang)
                    generieren.assert_not_called()
                with zipfile.ZipFile(archive) as z:
                    self.assertEqual(z.read('DEMO.bin'), b'\x00NUR DEMO\xff')
                    self.assertEqual(z.read('LIESMICH.txt'), b'NUR KURATIERTE DEMOANLEITUNG')
                    self.assertEqual(z.read('unterordner/zusatz.txt'), b'NUR ZUSATZ')
                    self.assertNotIn('INHALT.json', z.namelist())
                    self.assertNotIn('prompts.md', z.namelist())
                    self.assertIsNone(z.testzip())

    def test_generisches_branchenpaket_bleibt_ausdruecklich_moeglich(self):
        for lang in ('de', 'en'):
            with self.subTest(lang=lang), patch.object(produktbau, 'REPO', self.root), \
                 patch.object(produktbau, 'gen_prompts', return_value='NUR DEMOPROMPTS') as generieren:
                archive = produktbau.build_single('generisch-' + lang, lang, require_curated=False)
                generieren.assert_called_once()
                with zipfile.ZipFile(archive) as z:
                    self.assertEqual(z.read('prompts.md'), b'NUR DEMOPROMPTS')
                    self.assertIn('checkliste.md', z.namelist())

    def test_direktaufruf_leitet_pflicht_aus_richtiger_sprache_ab(self):
        self.katalog('de', [demo_branche(self.root, 'demo', 'de')])
        self.katalog('en', [{'slug': 'demo', 'standalone': True}])
        with patch.object(produktbau, 'REPO', self.root), patch.object(produktbau, 'gen_prompts', return_value='NUR DEMOPROMPTS') as generieren:
            archive = produktbau.build_single('demo', 'de')
            self.assertTrue(archive.is_file())
            with self.assertRaises((ValueError, FileNotFoundError)):
                produktbau.build_single('demo', 'en')
            generieren.assert_called_once()

    def test_unlesbarer_standardkatalog_ist_keine_erlaubnis_zum_fallback(self):
        for lang in ('de', 'en'):
            for inhalt in (None, 'KEIN JSON', '{}', '[null]'):
                with self.subTest(lang=lang, inhalt=inhalt):
                    path = self.root / 'data' / ('kit-catalog-en.json' if lang == 'en' else 'kit-catalog.json')
                    path.unlink(missing_ok=True)
                    if inhalt is not None:
                        path.write_text(inhalt)
                    with patch.object(produktbau, 'REPO', self.root), patch.object(produktbau, 'gen_prompts', return_value='UNERLAUBTER DEMOFALLBACK') as generieren:
                        with self.assertRaises((ValueError, FileNotFoundError)):
                            produktbau.build_single('demo', lang)
                        generieren.assert_not_called()

    def test_direktaufruf_verlangt_eindeutige_eigene_katalogzuordnung(self):
        for lang in ('de', 'en'):
            for rows in ([], [{'slug': 'anderes-produkt'}],
                         [{'slug': 'demo', 'standalone': True}, {'slug': 'demo', 'standalone': False}]):
                with self.subTest(lang=lang, rows=rows):
                    self.katalog(lang, rows)
                    slug = 'demo'
                    pack = self.root / 'downloads/packs' / (lang if lang != 'de' else '') / slug
                    if not pack.exists():
                        pack, archive, vorher = self.altstand(slug, lang)
                    else:
                        archive = Path(str(pack) + '.zip')
                        vorher = archive.read_bytes()
                    with patch.object(produktbau, 'REPO', self.root), \
                         patch.object(produktbau, 'gen_prompts', return_value='UNERLAUBTER DEMOFALLBACK') as generieren:
                        with self.assertRaises(ValueError):
                            produktbau.build_single(slug, lang)
                        generieren.assert_not_called()
                    self.unveraendert(pack, archive, vorher)

    def test_cli_stoppt_bei_fehlender_oder_doppelter_zuordnung_vor_dem_ersten_paket(self):
        for lang, slug in [('de', 'notfall-ordner'), ('en', 'emergency-binder')]:
            pack, archiv, vorher = self.altstand(slug, lang)
            for treffer in ([], [{'slug': slug}, {'slug': slug, 'standalone': True}]):
                with self.subTest(lang=lang, treffer=len(treffer)):
                    self.katalog(lang, [{'slug': 'branche'}, *treffer])
                    argv = ['build_product_pack.py', '--lang', lang, '--slugs', 'branche,' + slug]
                    with patch.object(produktbau, 'REPO', self.root), patch.object(sys, 'argv', argv), \
                         patch.object(produktbau, 'gen_prompts', return_value='DEMO') as generieren, \
                         redirect_stdout(io.StringIO()):
                        with self.assertRaisesRegex(ValueError, 'nicht eindeutig'):
                            produktbau.main()
                    generieren.assert_not_called()
                    self.assertFalse((pack.parent / 'branche.zip').exists())
                    self.unveraendert(pack, archiv, vorher)

    def test_cli_verwendet_pflicht_aus_ausdruecklich_gewaehltem_katalog(self):
        for lang in ('de', 'en'):
            with self.subTest(lang=lang):
                self.katalog(lang, [{'slug': 'demo', 'standalone': False}])
                custom = self.katalog(lang, [{'slug': 'demo', 'standalone': True}], self.root / 'gewaehlt.json')
                pack, archive, vorher = self.altstand('demo', lang)
                argv = ['build_product_pack.py', '--lang', lang, '--slugs', 'demo', '--catalog', str(custom)]
                with patch.object(produktbau, 'REPO', self.root), patch.object(sys, 'argv', argv), \
                     patch.object(produktbau, 'gen_prompts', return_value='UNERLAUBTER DEMOFALLBACK') as generieren:
                    with self.assertRaises((ValueError, FileNotFoundError)):
                        produktbau.main()
                    generieren.assert_not_called()
                self.unveraendert(pack, archive, vorher)

    def test_cli_kann_generische_zuordnung_abweichend_vom_standard_waehlen(self):
        for lang in ('de', 'en'):
            with self.subTest(lang=lang):
                self.katalog(lang, [{'slug': 'demo', 'standalone': True}])
                custom = self.katalog(lang, [demo_branche(self.root, 'demo', lang)], self.root / 'gewaehlt-generisch.json')
                argv = ['build_product_pack.py', '--lang', lang, '--slugs', 'demo', '--catalog', str(custom)]
                with patch.object(produktbau, 'REPO', self.root), patch.object(sys, 'argv', argv), \
                     patch.object(produktbau, 'gen_prompts', return_value='NUR DEMOPROMPTS'), redirect_stdout(io.StringIO()):
                    self.assertEqual(produktbau.main(), 0)
                archive = self.root / 'downloads/packs' / (lang if lang != 'de' else '') / 'demo.zip'
                with zipfile.ZipFile(archive) as z:
                    self.assertEqual(z.read('prompts.md'), b'NUR DEMOPROMPTS')

    def test_gesperrtes_produkt_wird_direkt_abgewiesen_und_in_cli_uebersprungen(self):
        for lang in ('de', 'en'):
            with self.subTest(lang=lang):
                slug = 'gesperrt-' + lang
                self.katalog(lang, [{'slug': slug, 'standalone': True, 'available': False}])
                pack, archive, vorher = self.altstand(slug, lang)
                argv = ['build_product_pack.py', '--lang', lang, '--slugs', slug]
                with patch.object(produktbau, 'REPO', self.root), \
                     patch.object(produktbau, 'gen_prompts', return_value='UNERLAUBTER DEMOFALLBACK') as generieren:
                    with self.assertRaises(ValueError):
                        produktbau.build_single(slug, lang)
                    with patch.object(sys, 'argv', argv), redirect_stdout(io.StringIO()):
                        with self.assertRaises(ValueError):
                            produktbau.main()
                    generieren.assert_not_called()
                self.katalog(lang, [{'slug': slug, 'standalone': True, 'available': False},
                                    demo_branche(self.root, 'freigegeben', lang)])
                with patch.object(produktbau, 'REPO', self.root), \
                     patch.object(produktbau, 'gen_prompts', return_value='NUR FREIGEGEBENE DEMOPROMPTS') as generieren, \
                     patch.object(sys, 'argv', argv[:-1] + [slug + ',freigegeben']), redirect_stdout(io.StringIO()):
                    self.assertEqual(produktbau.main(), 0)
                    generieren.assert_called_once()
                self.unveraendert(pack, archive, vorher)

    def test_cli_teilmenge_ersetzt_kein_gesamtpaket(self):
        for lang, prefix in [('de', ''), ('en', 'en-')]:
            with self.subTest(lang=lang), patch.object(produktbau, 'REPO', self.root), \
                 patch.dict(sys.modules, {'gemini_text': None}), redirect_stdout(io.StringIO()):
                eins, zwei, bundle = (prefix + name for name in ('eins', 'zwei', 'alle-kits'))
                katalog = self.katalog(lang, [
                    demo_branche(self.root, eins, lang), demo_branche(self.root, zwei, lang),
                    {'slug': bundle, 'bundle': True}, {'slug': 'extra', 'standalone': True},
                    {'slug': 'gesperrt', 'available': False},
                ], self.root / 'auswahl.json')
                pack, archiv, vorher = self.altstand(bundle, lang)

                def bauen(*auswahl):
                    argv = ['build_product_pack.py', '--lang', lang, '--catalog', str(katalog),
                            '--slugs', ','.join(auswahl)]
                    with patch.object(sys, 'argv', argv):
                        return produktbau.main()

                for auswahl in [(eins, bundle), (bundle,), (eins, eins, bundle), (eins, zwei, eins, bundle)]:
                    with self.assertRaises(ValueError):
                        bauen(*auswahl)
                    self.unveraendert(pack, archiv, vorher)
                    self.assertFalse((pack.parent / (eins + '.zip')).exists())
                self.assertEqual(bauen(eins), 0)
                self.unveraendert(pack, archiv, vorher)
                self.assertEqual(bauen(bundle, zwei, 'gesperrt', eins), 0)
                with zipfile.ZipFile(archiv) as z:
                    self.assertEqual({name.split('/')[0] for name in z.namelist()},
                                     {eins, zwei, 'LIESMICH.txt'})
                # Ein gesperrter Doppeleintrag darf eine aktive Branche nicht ausblenden.
                vorher = archiv.read_bytes()
                zeilen = json.loads(katalog.read_text(encoding='utf-8'))
                self.katalog(lang, zeilen + [{'slug': zwei, 'available': False}], katalog)
                with self.assertRaises(ValueError):
                    bauen(eins, bundle)
                self.assertEqual(archiv.read_bytes(), vorher)

    def test_branchenumfang_in_beiden_shops(self):
        # Echte Katalogauswahl, Test-PDFs und der gemeinsame Textsatz ohne Netzzugriff.
        for lang, suffix, seite, umfang, gemeinsam in (
            ('de', '', 'shop.html', '19 Branchen-PDFs', 'dieselben 5 Prompts'),
            ('en', '-en', 'en/shop.html', '19 industry PDFs', 'same 5 prompts'),
        ):
            with self.subTest(lang=lang):
                katalog = json.loads((ROOT / 'data' / f'kit-catalog{suffix}.json').read_text())
                produkte = [p for p in katalog if p.get('available', True) and not p.get('standalone')]
                [bundle] = [p for p in produkte if p.get('bundle')]
                branchen = [p['slug'] for p in produkte if not p.get('bundle')]
                self.assertEqual(len(branchen), 19)
                for slug in branchen:
                    demo_branche(self.root, slug, lang)
                ziel = self.root / lang
                ziel.mkdir()
                with patch.object(produktbau, 'REPO', self.root), patch.dict(sys.modules, {'gemini_text': None}), \
                     redirect_stdout(io.StringIO()):
                    bau.build_for(self.katalog(lang, produkte), lang, 'nur-demo', ziel)
                texte, listen = set(), set()
                with zipfile.ZipFile(ziel / (bau.dl_hash(bundle['slug'], 'nur-demo') + '.zip')) as z:
                    self.assertEqual(sum(n.endswith('.pdf') for n in z.namelist()), len(branchen))
                    for slug in branchen:
                        titel, text = z.read(slug + '/prompts.md').decode().split('\n', 1)
                        self.assertNotRegex(titel, r'(?i)erprobte|proven')
                        self.assertEqual(re.findall(r'^(\d+)\. \*\*', text, re.M), list('12345'))
                        liste = z.read(slug + '/checkliste.md')
                        self.assertEqual(len(re.findall(rb'^- \[ \] ', liste, re.M)), 5)
                        texte.add(text)
                        listen.add(liste)
                self.assertEqual((len(texte), len(listen)), (1, 1))
                self.assertIn(umfang, bundle['desc'])
                self.assertIn(gemeinsam, bundle['desc'])
                html = (ROOT / seite).read_text()
                # Nur den bereits im passenden Ratgeber frei verlinkten Spickzettel zeigen.
                probe = '/' + produktbau.branchen_pdf('handwerker', lang).as_posix()
                ratgeber = (ROOT / seite).with_name('ki-fuer-handwerker.html').read_text()
                self.assertIn(f'href="{probe}"', ratgeber)
                self.assertIn(f'href="{probe}"', html)
                self.assertFalse(re.search(r'(?i)(?:erprobte|proven) (?:copy-paste )?prompts', html))
                daten = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
                [suchliste] = [d for d in map(json.loads, daten) if d.get('@type') == 'ItemList']
                angaben = {z['item']['name']: z['item']['description'] for z in suchliste['itemListElement']}
                export = json.loads((ROOT / 'data' / f'shop-products{suffix}.json').read_text())
                karten = {p['slug']: p['desc'] for p in export}
                for p in produkte:
                    self.assertEqual(angaben[p['title']], p['desc'])
                    self.assertEqual(karten[p['slug']], p['desc'])

    def test_katalogtitel_spickzettel_und_wiederanlauf_beider_sprachen(self):
        kits = self.root / 'downloads/kits'
        with patch.object(produktbau, 'REPO', self.root), patch.object(bau, 'REPO', self.root), \
             patch.object(bau, 'KITS', kits), patch.dict(os.environ, {'DOWNLOAD_SALT': 'nur-demo'}, clear=True), \
             patch.dict(sys.modules, {'gemini_text': None}), redirect_stdout(io.StringIO()):
            for lang, slug, title, label, datei in (
                ('de', 'aerzte', 'KI-Starter-Kit für Ärzte & Praxen', 'Ärzte & Praxen', 'ki-schnellstart-aerzte.pdf'),
                ('en', 'en-aerzte', 'AI Starter Kit for Doctors & Practices', 'Doctors & Practices', 'en/ki-quickstart-aerzte.pdf'),
            ):
                with self.subTest(lang=lang):
                    bundle = 'bundle-' + lang
                    rows = [demo_branche(self.root, slug, lang, title), {'slug': bundle, 'bundle': True}]
                    self.katalog('de', rows if lang == 'de' else [])
                    self.katalog('en', rows if lang == 'en' else [])
                    pdf = self.root / 'downloads/branchen' / datei
                    original = pdf.read_bytes()
                    self.assertEqual(bau.main(), 0)
                    vorher = {p.name: p.read_bytes() for p in kits.iterdir()}
                    for defekt in (None, b'', b'HTML statt PDF', original[:-6]):
                        if defekt is None:
                            pdf.unlink()
                        else:
                            pdf.write_bytes(defekt)
                        self.assertEqual(bau.main(), 1)
                        self.assertEqual({p.name: p.read_bytes() for p in kits.iterdir()}, vorher)
                        with patch.object(sys, 'argv', ['build_product_pack.py', '--lang', lang, '--slugs', slug]):
                            with self.assertRaises((FileNotFoundError, ValueError)):
                                produktbau.main()
                    neu = original.replace(b'NUR TEST', b'NEUER TEST')
                    pdf.write_bytes(neu)
                    self.assertEqual(bau.main(), 0)
                    for key, prefix in [(slug, ''), (bundle, slug + '/')]:
                        with zipfile.ZipFile(kits / (bau.dl_hash(key, 'nur-demo') + '.zip')) as z:
                            self.assertEqual(z.read(prefix + pdf.name), neu)
                            anleitung = z.read(prefix + 'LIESMICH.txt').decode()
                            self.assertTrue(anleitung.startswith(title + ' — '))
                            self.assertIn(pdf.name, anleitung)
                            self.assertIn(label, z.read(prefix + 'prompts.md').decode().splitlines()[0])

    def test_gesperrtes_produkt_fehlt_im_echten_bundle_und_im_freigegebenen_satz(self):
        for lang in ('de', 'en'):
            with self.subTest(lang=lang):
                blocked = 'gesperrt-' + lang
                members = ['branche-eins-' + lang, 'branche-zwei-' + lang]
                bundle = 'bundle-' + lang
                rows = [demo_branche(self.root, m, lang) for m in members] + [
                    {'slug': blocked, 'standalone': True, 'available': False}, {'slug': bundle, 'bundle': True}]
                self.katalog('de', rows if lang == 'de' else [])
                self.katalog('en', rows if lang == 'en' else [])
                pack, archive, vorher = self.altstand(blocked, lang)
                kits = self.root / 'downloads/kits'; kits.mkdir(parents=True, exist_ok=True)
                blocked_zip = kits / (bau.dl_hash(blocked, 'nur-demo-salt') + '.zip')
                blocked_zip.write_bytes(b'NUR ALTER GESPERRTER DEMOSTAND')
                (kits / 'notiz.txt').write_text('NUR DEMONOTIZ')
                with patch.object(produktbau, 'REPO', self.root), patch.object(bau, 'REPO', self.root), \
                     patch.object(bau, 'KITS', kits), patch.object(bau, 'build_single', side_effect=produktbau.build_single), \
                     patch.object(produktbau, 'gen_prompts', return_value='NUR BRANCHENDEMOPROMPTS') as generieren, \
                     patch.dict(os.environ, {'DOWNLOAD_SALT': 'nur-demo-salt'}, clear=True), redirect_stdout(io.StringIO()):
                    self.assertEqual(bau.main(), 0)
                    self.assertEqual(generieren.call_count, 2)
                expected = {bau.dl_hash(s, 'nur-demo-salt') + '.zip' for s in members + [bundle]}
                self.assertEqual({p.name for p in kits.glob('*.zip')}, expected)
                self.assertFalse(blocked_zip.exists())
                self.assertEqual((kits / 'notiz.txt').read_text(), 'NUR DEMONOTIZ')
                with zipfile.ZipFile(kits / (bau.dl_hash(bundle, 'nur-demo-salt') + '.zip')) as z:
                    self.assertEqual({name.split('/')[0] for name in z.namelist()}, set(members) | {'LIESMICH.txt'})
                    self.assertIsNone(z.testzip())
                self.unveraendert(pack, archive, vorher)
                self.assertFalse(list((self.root / 'automation').glob('.kit-bau-*')))

    def test_gesperrte_altausgabe_wird_nicht_aus_fehlgeschlagenem_satz_entfernt(self):
        for lang in ('de', 'en'):
            with self.subTest(lang=lang):
                blocked = 'gesperrt-' + lang
                rows = [demo_branche(self.root, 'branche-' + lang, lang), {'slug': blocked, 'standalone': True, 'available': False},
                        {'slug': 'defekte-pflichtquelle-' + lang, 'standalone': True}]
                self.katalog('de', rows if lang == 'de' else [])
                self.katalog('en', rows if lang == 'en' else [])
                kits = self.root / 'downloads/kits'; kits.mkdir(parents=True, exist_ok=True)
                for name, content in ((bau.dl_hash(blocked, 'nur-demo-salt') + '.zip', b'NUR GESPERRTER ALTSTAND'),
                                      ('aktiver-altstand.zip', b'NUR ANDERER ALTSTAND'), ('notiz.txt', b'NUR DEMONOTIZ')):
                    (kits / name).write_bytes(content)
                before = {p.name: p.read_bytes() for p in kits.iterdir()}
                with patch.object(produktbau, 'REPO', self.root), patch.object(bau, 'REPO', self.root), \
                     patch.object(bau, 'KITS', kits), patch.object(bau, 'build_single', side_effect=produktbau.build_single), \
                     patch.object(produktbau, 'gen_prompts', return_value='NUR BRANCHENDEMOPROMPTS'), \
                     patch.dict(os.environ, {'DOWNLOAD_SALT': 'nur-demo-salt'}, clear=True), redirect_stdout(io.StringIO()):
                    self.assertEqual(bau.main(), 1)
                self.assertEqual({p.name: p.read_bytes() for p in kits.iterdir()}, before)
                self.assertFalse(list((self.root / 'automation').glob('.kit-bau-*')))

    def test_deploy_mit_echtem_produktbauer_stoppt_ohne_generischen_ersatz(self):
        for lang in ('de', 'en'):
            for zustand in ('fehlt', 'leer', 'nullbyte', 'nur-anleitung'):
                with self.subTest(lang=lang, zustand=zustand):
                    slug = 'eigen-' + lang + '-' + zustand
                    self.katalog('de', [demo_branche(self.root, 'branche', 'de')] + ([{'slug': slug, 'standalone': True}] if lang == 'de' else []))
                    self.katalog('en', [{'slug': slug, 'standalone': True}] if lang == 'en' else [])
                    curated = self.root / 'content/packs' / lang / slug
                    if zustand != 'fehlt':
                        curated.mkdir(parents=True)
                        if zustand == 'nullbyte':
                            (curated / 'LEER.txt').write_bytes(b'')
                        if zustand == 'nur-anleitung':
                            (curated / 'LIESMICH.txt').write_text('DEMO')
                            (curated / 'ANLEITUNG.md').write_text('DEMO')
                    pack, archive, vorher = self.altstand(slug, lang)
                    kits = self.root / 'downloads/kits'
                    kits.mkdir(parents=True, exist_ok=True)
                    (kits / 'bisher.zip').write_bytes(b'NUR ALTER GESCHUETZTER DEMOSTAND')
                    (kits / 'notiz.txt').write_bytes(b'NUR DEMONOTIZ')
                    stdout = io.StringIO()
                    with patch.object(produktbau, 'REPO', self.root), patch.object(bau, 'REPO', self.root), \
                         patch.object(bau, 'KITS', kits), patch.object(bau, 'build_single', side_effect=produktbau.build_single), \
                         patch.object(produktbau, 'gen_prompts', return_value='NUR BRANCHENDEMOPROMPTS') as generieren, \
                         patch.dict(os.environ, {'DOWNLOAD_SALT': 'nur-demo-salt'}, clear=True), redirect_stdout(stdout):
                        self.assertEqual(bau.main(), 1)
                        generieren.assert_called_once()  # Nur das vorher gebaute Branchenkit.
                    self.unveraendert(pack, archive, vorher)
                    self.assertEqual({p.name for p in kits.iterdir()}, {'bisher.zip', 'notiz.txt'})
                    self.assertEqual((kits / 'bisher.zip').read_bytes(), b'NUR ALTER GESCHUETZTER DEMOSTAND')
                    self.assertEqual((kits / 'notiz.txt').read_bytes(), b'NUR DEMONOTIZ')
                    self.assertFalse(list((self.root / 'automation').glob('.kit-bau-*')))
                    self.assertNotIn('nur-demo-salt', stdout.getvalue())
                    self.assertNotIn(str(self.root), stdout.getvalue())


class BundleVollstaendigTest(unittest.TestCase):
    def test_fehlendes_mitglied_stoppt_vor_bestehendem_bundle(self):
        for lang in ('de', 'en'):
            with self.subTest(lang=lang), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                packs = root / 'downloads/packs' / (lang if lang != 'de' else '')
                (packs / 'vorhanden').mkdir(parents=True)
                (packs / 'vorhanden/DEMO.txt').write_text('NUR-TESTDATEN')
                (packs / 'bundle').mkdir()
                (packs / 'bundle/ALT.txt').write_text('VORHERIGER-TESTSTAND')
                (packs / 'bundle.zip').write_bytes(b'ALTES-TESTARCHIV')
                with patch.object(produktbau, 'REPO', root):
                    with self.assertRaises(ValueError):
                        produktbau.build_bundle('bundle', ['vorhanden', 'fehlt'], lang)
                self.assertEqual((packs / 'bundle/ALT.txt').read_text(), 'VORHERIGER-TESTSTAND')
                self.assertEqual((packs / 'bundle.zip').read_bytes(), b'ALTES-TESTARCHIV')

    def test_leere_mitgliedsliste_ist_kein_lieferpaket(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(produktbau, 'REPO', Path(tmp)):
            with self.assertRaises(ValueError):
                produktbau.build_bundle('bundle', [])
            self.assertFalse((Path(tmp) / 'downloads').exists())

    def test_vollstaendiges_bundle_enthaelt_alle_mitglieder(self):
        for lang in ('de', 'en'):
            with self.subTest(lang=lang), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                packs = root / 'downloads/packs' / (lang if lang != 'de' else '')
                for member in ('eins', 'zwei'):
                    (packs / member).mkdir(parents=True)
                    (packs / member / 'DEMO.txt').write_text('NUR-TESTDATEN-' + member)
                with patch.object(produktbau, 'REPO', root):
                    archive = produktbau.build_bundle('bundle', ['eins', 'zwei'], lang)
                with zipfile.ZipFile(archive) as z:
                    self.assertIsNone(z.testzip())
                    for member in ('eins', 'zwei'):
                        self.assertEqual(z.read(member + '/DEMO.txt').decode(), 'NUR-TESTDATEN-' + member)
                    self.assertIn('2', z.read('LIESMICH.txt').decode())


class KitBauTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name in ("data", "automation", "fixtures", "downloads/kits"):
            (self.root / name).mkdir(parents=True)
        self.kits = self.root / "downloads/kits"
        (self.kits / "bisher.zip").write_bytes(b"erfundener vorheriger Stand")
        (self.kits / "behalten.txt").write_text("erfundene Notiz")
        self.catalog([{"slug": "demo"}], [])

    def catalog(self, de, en):
        for lang, rows in [("", de), ("-en", en)]:
            if isinstance(rows, list):
                for row in rows:
                    if isinstance(row, dict) and isinstance(row.get("slug"), str) and row["slug"]:
                        row.setdefault("title", "Demo")
            (self.root / f"data/kit-catalog{lang}.json").write_text(json.dumps(rows))

    def archive(self, slug, lang, members=None, **kwargs):
        out = self.root / "fixtures" / (lang + "-" + slug + ".zip")
        with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_STORED) as z:
            if members:
                z.writestr("LIESMICH.txt", "TEST-BUNDLE")
            for member in members or [slug]:
                demo_branche(self.root, member, lang)
                pdf = self.root / produktbau.branchen_pdf(member, lang)
                prefix = member + "/" if members else ""
                z.write(pdf, prefix + pdf.name)
                for name in ("prompts.md", "checkliste.md", "LIESMICH.txt"):
                    z.writestr(prefix + name, "NUR-ERFUNDENE-TESTDATEN")
        return out

    def run_build(self, single=None, bundle=None, salt=" demo-salt\n"):
        stdout = io.StringIO()
        with patch.object(bau, "REPO", self.root), patch.object(bau, "KITS", self.kits), \
             patch.object(bau, "build_single", side_effect=single or self.archive), \
             patch.object(bau, "build_bundle", side_effect=bundle or (lambda s, members, lang: self.archive(s, lang, members))), \
             patch.dict(os.environ, {"DOWNLOAD_SALT": salt}, clear=True), redirect_stdout(stdout):
            rc = bau.main()
        self.assertFalse(list((self.root / "automation").glob(".kit-bau-*")))
        return rc, stdout.getvalue()

    def old_unchanged(self):
        self.assertEqual((self.kits / "bisher.zip").read_bytes(), b"erfundener vorheriger Stand")
        self.assertEqual({p.name for p in self.kits.iterdir()}, {"bisher.zip", "behalten.txt"})

    def test_ohne_salt_kein_bau_und_keine_loeschung(self):
        def forbidden(*args, **kwargs):
            self.fail("Paketbau ohne Salt")
        self.assertEqual(self.run_build(single=forbidden, salt="  ")[0], 0)
        self.old_unchanged()

    def test_vollstaendiger_bau_ersetzt_nur_zip_satz(self):
        self.catalog([{"slug": "demo"}], [{"slug": "en-demo"}])
        rc, log = self.run_build()
        self.assertEqual(rc, 0)
        expected = {bau.dl_hash(s, "demo-salt") + ".zip" for s in ["demo", "en-demo"]}
        self.assertEqual({p.name for p in self.kits.glob("*.zip")}, expected)
        self.assertTrue((self.kits / "behalten.txt").exists())
        for p in self.kits.glob("*.zip"):
            with zipfile.ZipFile(p) as z:
                self.assertIsNone(z.testzip())
        self.assertIn("2 Kit-ZIP(s)", log)

    def test_bundle_kommt_nach_einzelpaketen_ohne_standalone_im_bundle(self):
        self.catalog([{"slug": "bundle", "bundle": True}, {"slug": "demo"}, {"slug": "eigen", "standalone": True}], [])
        order = []
        def single(slug, lang, *, require_curated=None, kit_title=None):
            self.assertEqual(require_curated, slug == 'eigen')
            self.assertEqual(kit_title, None if require_curated else "Demo")
            order.append(slug)
            return self.archive(slug, lang)
        def bundle(slug, members, lang):
            self.assertEqual(order, ["demo", "eigen"])
            self.assertEqual(members, ["demo"])
            return self.archive(slug, lang, members)
        self.assertEqual(self.run_build(single=single, bundle=bundle)[0], 0)

    def test_lesbares_bundle_mit_vertauschter_oder_fehlender_datei_stoppt(self):
        self.catalog([{"slug": "demo"}, {"slug": "bundle", "bundle": True}], [])
        def abweichung(slug, members, lang):
            pfad = self.archive(slug, lang, members)
            with zipfile.ZipFile(pfad) as z:
                dateien = {name: z.read(name) for name in z.namelist()}
            if ersatz is None:
                del dateien["demo/ki-schnellstart-demo.pdf"]
            elif ersatz == b"ZUSATZ":
                dateien["gesperrt/prompts.md"] = ersatz
            else:
                dateien["demo/prompts.md"] = ersatz
            with zipfile.ZipFile(pfad, "w") as z:
                for name, daten in dateien.items():
                    z.writestr(name, daten)
            return pfad
        for ersatz in [None, b" ", b"PROMPTS EINER ANDEREN BRANCHE", b"ZUSATZ"]:
            with self.subTest(ersatz=ersatz):
                self.assertEqual(self.run_build(bundle=abweichung)[0], 1)
                self.old_unchanged()
        self.assertEqual(self.run_build()[0], 0)

    def test_fehler_nach_erster_zip_gibt_keinen_teilbestand_frei(self):
        self.catalog([{"slug": "demo"}, {"slug": "kaputt"}], [])
        def single(slug, lang, **kwargs):
            if slug == "kaputt":
                raise RuntimeError("NICHT-IN-LOGS-SCHREIBEN")
            return self.archive(slug, lang)
        rc, log = self.run_build(single=single)
        self.assertEqual(rc, 1)
        self.old_unchanged()
        self.assertNotIn("NICHT-IN-LOGS-SCHREIBEN", log)
        self.assertNotIn("demo-salt", log)

    def test_en_fehler_nach_de_bau_behaelt_alten_satz(self):
        self.catalog([{"slug": "demo"}], [{"slug": "en-demo"}])
        def single(slug, lang, **kwargs):
            if lang == "en":
                raise OSError("nur Test")
            return self.archive(slug, lang)
        self.assertEqual(self.run_build(single=single)[0], 1)
        self.old_unchanged()

    def test_fehlender_katalog_ist_keine_erfolgreiche_teilmenge(self):
        (self.root / "data/kit-catalog-en.json").unlink()
        self.assertEqual(self.run_build()[0], 1)
        self.old_unchanged()

    def test_kaputte_und_leere_kataloge_sind_keine_freigabe(self):
        for rows in [[], {}, [None], [{"slug": ""}], [{"slug": 123}]]:
            with self.subTest(rows=rows):
                self.catalog(rows, [])
                self.assertEqual(self.run_build()[0], 1)
                self.old_unchanged()

    def test_doppelte_slugs_innerhalb_oder_zwischen_sprachen(self):
        for de, en in [([{"slug": "demo"}, {"slug": "demo"}], []), ([{"slug": "demo"}], [{"slug": "demo"}])]:
            with self.subTest(de=de, en=en):
                self.catalog(de, en)
                self.assertEqual(self.run_build()[0], 1)
                self.old_unchanged()

    def test_nicht_zip_und_leeres_archiv_werden_abgewiesen(self):
        for empty in [False, True]:
            with self.subTest(empty=empty):
                p = self.root / "fixtures/defekt.zip"
                if empty:
                    with zipfile.ZipFile(p, "w"):
                        pass
                else:
                    p.write_bytes(b"keine ZIP")
                self.assertEqual(self.run_build(single=lambda *args, **kwargs: p)[0], 1)
                self.old_unchanged()

    def test_lesbares_zip_ohne_produktdatei_erhaelt_letzten_satz(self):
        p = self.root / "fixtures/nur-hilfe.zip"
        for methode in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
            for inhalt in ({"demo/": b""}, {"demo.txt": b""}, {"demo.txt": b" \n\t"},
                           {"LIESMICH.txt": b"Hilfe", "demo.txt": b""},
                           {"demo/AnLeiTung.md": b"Hilfe", "CHECKLISTE.md": b"Check", "README.md": b"Hilfe"}):
                with self.subTest(methode=methode, dateien=list(inhalt)):
                    with zipfile.ZipFile(p, "w", compression=methode) as z:
                        for name, daten in inhalt.items():
                            z.writestr(name, daten)
                        self.assertIsNone(z.testzip())
                    self.assertEqual(self.run_build(single=lambda *args, **kwargs: p)[0], 1)
                    self.old_unchanged()
        with zipfile.ZipFile(p, "a", compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr("demo/inhalt.txt", b" Test")
        self.assertEqual(self.run_build(single=lambda *args, **kwargs: p)[0], 0)
        self.assertEqual(next(self.kits.glob("*.zip")).read_bytes(), p.read_bytes())
        self.assertFalse((self.kits / "bisher.zip").exists())

    def test_falsche_crc_wird_vor_der_uebernahme_erkannt(self):
        p = self.archive("demo", "de")
        data = p.read_bytes()
        self.assertIn(b"NUR-ERFUNDENE-TESTDATEN", data)
        p.write_bytes(data.replace(b"NUR-ERFUNDENE-TESTDATEN", b"XUR-ERFUNDENE-TESTDATEN"))
        self.assertEqual(self.run_build(single=lambda *args, **kwargs: p)[0], 1)
        self.old_unchanged()

    def test_browsergrenze_gilt_fuer_die_summe_der_eintraege(self):
        p = self.archive("demo", "de")
        with zipfile.ZipFile(p) as z:
            gesamt = sum(i.file_size for i in z.infolist())
        with patch.object(bau, 'MAX_ENTPACKT', gesamt - 1):
            self.assertEqual(self.run_build(single=lambda *args, **kwargs: p)[0], 1)
            self.old_unchanged()
        with patch.object(bau, 'MAX_ENTPACKT', gesamt):
            self.assertEqual(self.run_build(single=lambda *args, **kwargs: p)[0], 0)

    def test_archivkommentar_stoppt_den_bau_vor_der_uebernahme(self):
        p = self.archive("demo", "de")
        with zipfile.ZipFile(p, 'a') as z:
            z.comment = b'Kein Kit-Format'
        self.assertEqual(self.run_build(single=lambda *args, **kwargs: p)[0], 1)
        self.old_unchanged()

    def test_uebernahmefehler_bricht_ab_ohne_alte_dateien_zu_loeschen(self):
        with patch.object(Path, "replace", side_effect=OSError("nur Test")):
            self.assertEqual(self.run_build()[0], 1)
        self.old_unchanged()


class DeploySperreTest(unittest.TestCase):
    def test_sichtbarkeit_nur_leseproben_und_angebotsseiten_im_deploy(self):
        source = (ROOT / 'build-pages.sh').read_text()
        kopieren = source[source.index('tar -cf - '):source.index('# Pflicht-Checks')]
        privat = ('generate_sichtbarkeit_buch.py', '__pycache__/generate_sichtbarkeit_buch.cpython-311.pyc',
                  'downloads/ki-sichtbarkeit-buch.pdf', 'downloads/ki-sichtbarkeit-buch-en.pdf',
                  'downloads/ki-sichtbarkeit-buch.epub', 'downloads/ki-sichtbarkeit-buch-en.epub',
                  'downloads/ki-sichtbarkeit-buch.zip', 'downloads/notfall-ordner.pdf',
                  'downloads/notfall-ordner.zip', 'downloads/emergency-binder.pdf',
                  'downloads/emergency-binder.zip', 'downloads/finanz-kompass.zip',
                  'downloads/Budget-Plan-Anleitung.pdf', 'downloads/Schulden-Plan-Anleitung.pdf')
        frei = ('downloads/ki-sichtbarkeit-buch-sample.pdf', 'downloads/ki-sichtbarkeit-buch-en-sample.pdf',
                'ki-sichtbarkeit-buch.html', 'ki-sichtbarkeit-paket.html',
                'emergency-binder.html', 'downloads/emergency-binder-preview.pdf')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            site = root / '_site'
            site.mkdir()
            for name in privat + frei:
                pfad = root / name
                pfad.parent.mkdir(exist_ok=True, parents=True)
                pfad.write_bytes(b'DEMO')
            subprocess.run(['bash', '-eo', 'pipefail', '-c', kopieren], cwd=root,
                           check=True, capture_output=True, timeout=10)
            for name in frei:
                self.assertEqual((site / name).read_bytes(), b'DEMO')
            self.assertEqual([name for name in privat if (site / name).exists()], [])
            # Auch nach dem Kopieren versehentlich ergänzte Dateien müssen den Bau stoppen.
            sperre = source[source.index('# Der Generator und lokal'):source.index('# downloads/packs/ =')]
            def pruefen():
                return subprocess.run(['bash', '-eu', '-c', sperre], cwd=root,
                                      capture_output=True, timeout=10).returncode
            self.assertEqual(pruefen(), 0)
            for name in privat:
                ziel = site / name
                ziel.parent.mkdir(exist_ok=True, parents=True)
                ziel.write_bytes(b'DEMO')
                self.assertNotEqual(pruefen(), 0)
                ziel.unlink()
            self.assertEqual(pruefen(), 0)

    def test_website_enthaelt_nur_die_oeffentliche_leseprobe(self):
        # Echter Kopierschritt, auch lokal ignorierte Dateien liegen im Arbeitsverzeichnis.
        source = (ROOT / 'build-pages.sh').read_text()
        start = source.index('tar -cf - ')
        ende = source.index('# Pflicht-Checks', start)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / '_site').mkdir()
            for datei in ('produkt-imperium/generate_notfallordner.py',
                          'produkt-imperium/ausgabe/notfall-ordner.pdf',
                          'downloads/notfall-ordner-leseprobe.pdf', 'notfall-ordner.html'):
                pfad = root / datei
                pfad.parent.mkdir(exist_ok=True, parents=True)
                pfad.write_bytes(b'DEMO')
            subprocess.run(['bash', '-eo', 'pipefail', '-c', source[start:ende]], cwd=root,
                           check=True, capture_output=True, timeout=10)
            self.assertFalse((root / '_site/produkt-imperium').exists())
            for datei in ('downloads/notfall-ordner-leseprobe.pdf', 'notfall-ordner.html'):
                self.assertEqual((root / '_site' / datei).read_bytes(), b'DEMO')

    def prefix(self):
        source = (ROOT / "build-pages.sh").read_text()
        marker = "# Seitensuche-Index"
        self.assertIn(marker, source)
        return source.split(marker, 1)[0] + "\nprintf WEITER > weiter\n"

    def test_hauptseite_braucht_pakete_vor_dem_austausch(self):
        workflow = (ROOT / ".github/workflows/cf-deploy-mainsite.yml").read_text()
        [befehl] = [zeile.strip()[5:] for zeile in workflow.splitlines()
                    if zeile.strip().startswith("run: bash build-pages.sh")]
        for ziel, args, extra in (
            ("Direktupload", shlex.split(befehl), {}),
            ("Pages", ["bash", "build-pages.sh"], {"CF_PAGES_BRANCH": "main"}),
        ):
            with self.subTest(ziel=ziel), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "build-pages.sh").write_text(self.prefix())
                (root / "automation").mkdir()
                (root / "automation/build_kit_zips.py").write_text("pass")
                (root / "_site").mkdir()
                alt = root / "_site/stand"
                alt.write_text("alt")
                for salt in (None, "", " \t ", "nur-demo"):
                    env = {"PATH": os.environ["PATH"], **extra}
                    if salt is not None:
                        env["DOWNLOAD_SALT"] = salt
                    lauf = subprocess.run(args, cwd=root, env=env, capture_output=True, timeout=10)
                    bereit = salt == "nur-demo"
                    self.assertEqual(lauf.returncode == 0, bereit)
                    self.assertEqual((root / "weiter").exists(), bereit)
                    self.assertEqual(alt.exists(), not bereit)
                    self.assertNotIn(b"nur-demo", lauf.stdout + lauf.stderr)

    def test_vorschau_kopiert_keine_alten_kit_dateien(self):
        text = (ROOT / "build-pages.sh").read_text()
        kopieren = text[text.index("# Portabel"):text.index("# Pflicht-Checks")]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paket = root / "downloads/kits/demo.zip"
            paket.parent.mkdir(parents=True)
            paket.write_bytes(b"DEMO")
            (root / "shop.html").touch()
            for salt in ("nur-demo", ""):
                env = {"PATH": os.environ["PATH"], "DOWNLOAD_SALT": salt, "CF_PAGES_BRANCH": "vorschau"}
                (root / "_site").mkdir(exist_ok=True)
                subprocess.run(["bash", "-euo", "pipefail", "-c", kopieren],
                               cwd=root, env=env, check=True, capture_output=True, timeout=10)
                self.assertTrue((root / "_site/shop.html").is_file())
                self.assertEqual((root / "_site/downloads/kits/demo.zip").is_file(), bool(salt))
                self.assertEqual(paket.read_bytes(), b"DEMO")
                shutil.rmtree(root / "_site")

    def test_shell_darf_einen_fehlgeschlagenen_paketbau_nicht_verschlucken(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bin_dir = root / "bin"
            bin_dir.mkdir()
            python = bin_dir / "python3"
            python.write_text('#!/bin/sh\nif [ "$*" = "-I -B automation/build_kit_zips.py" ]; then exit 17; fi\nexit 0\n')
            python.chmod(0o700)
            proc = subprocess.run([shutil.which("bash"), "-c", self.prefix()], cwd=root,
                env={"PATH": str(bin_dir) + os.pathsep + os.environ["PATH"], "DOWNLOAD_SALT": "nur-demo"}, capture_output=True, timeout=10)
            self.assertEqual(proc.returncode, 17, proc.stderr)
            self.assertIn(b"Paketbau gestoppt", proc.stderr)
            self.assertFalse((root / "weiter").exists())

    def test_python_fehlend_blockiert_nur_mit_konfiguriertem_salt(self):
        for salt in ["nur-demo", ""]:
            with self.subTest(salt=bool(salt)), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                bin_dir = root / "bin"
                bin_dir.mkdir()
                for cmd in ["rm", "mkdir"]:
                    (bin_dir / cmd).symlink_to(shutil.which(cmd))
                proc = subprocess.run([shutil.which("bash"), "-c", self.prefix()], cwd=root,
                    env={"PATH": str(bin_dir), "DOWNLOAD_SALT": salt}, capture_output=True, timeout=10)
                self.assertEqual(proc.returncode, 1 if salt else 0, proc.stderr)
                self.assertEqual((root / "weiter").exists(), not bool(salt))


if __name__ == "__main__":
    unittest.main()
