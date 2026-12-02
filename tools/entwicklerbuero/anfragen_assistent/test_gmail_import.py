import base64
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from email import policy
from email.parser import BytesParser
from gmail_import import importieren, MAX_BYTES, MAX_EXPORT
from email_antworter import verarbeiten
from test_email_antworter import Schreibprobe


class GmailImportTest(unittest.TestCase):
    mail = (b'From: kunde@example.invalid\r\nTo: buero@example.invalid\r\n'
            b'Subject: Kontakt\r\nMessage-ID: <demo@example.invalid>\r\n'
            b'Content-Type: text/plain; charset=utf-8\r\n\r\nWie erreiche ich Sie?\r\n')

    def row(self, mid='demo-id'):
        return {'id': mid, 'raw': base64.urlsafe_b64encode(self.mail).decode().rstrip('=')}

    def run_import(self, root, rows):
        p = root/'export.json'
        p.write_text(json.dumps(rows))
        return importieren(p, root/'import')

    def test_bytegleich_und_bestehende_firmenwissen_kette(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            r = self.run_import(root, self.row())
            self.assertEqual((root/'import/gmail-0001.eml').read_bytes(), self.mail)
            self.assertEqual(r['ergebnisse'], [{'gmail_id':'demo-id','quelldatei':'gmail-0001.eml'}])
            faq = root/'faq.json'
            faq.write_text(json.dumps({'faq':[{'stichwoerter':['Kontakt'],'antwort':'Bitte telefonisch anfragen.'}]}))
            report = verarbeiten(root/'import',root/'pruefen','Demo','buero@example.invalid',faq)
            self.assertEqual((report['gelesen'],report['entwuerfe'],report['versendet']), (1,1,0))
            reply = BytesParser(policy=policy.default).parsebytes((root/'pruefen/antwort-0001.eml').read_bytes())
            self.assertEqual(reply['X-Unsent'],'1')
            self.assertIn('Bitte telefonisch anfragen.',reply.get_content())
            self.assertEqual(report['ergebnisse'][0]['quelldatei'],'gmail-0001.eml')

    def test_defekter_stapel_ohne_teilausgabe(self):
        for bad in [None,{}, {'id':'x','raw':'%%%kein-base64'}, {'id':'x','raw':''}, {'id':'x','raw':'A'}, {'id':'\n','raw':'WA'}]:
            with self.subTest(bad=bad),tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)
                with self.assertRaises(ValueError):self.run_import(root,[self.row(),bad])
                self.assertFalse((root/'import').exists())

    def test_doppelte_kennung_abgewiesen(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            with self.assertRaises(ValueError):self.run_import(root,[self.row(),self.row()])
            self.assertFalse((root/'import').exists())

    def test_kennung_wird_nicht_zum_pfad(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);r=self.run_import(root,self.row('../../fremd'))
            self.assertTrue((root/'import/gmail-0001.eml').is_file())
            self.assertFalse((root.parent/'fremd').exists())
            self.assertEqual(r['ergebnisse'][0]['gmail_id'],'../../fremd')

    def test_bestehende_ausgabe_bleibt_unveraendert(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'import').mkdir();(root/'import/behalten').write_text('Demo')
            with self.assertRaises(ValueError):self.run_import(root,self.row())
            self.assertEqual((root/'import/behalten').read_text(),'Demo')

    def test_leerer_und_zu_grosser_stapel(self):
        for rows in [[],[self.row(str(i)) for i in range(101)]]:
            with tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)
                with self.assertRaises(ValueError):self.run_import(root,rows)
                self.assertFalse((root/'import').exists())

    def test_zu_grosse_exportdatei_ohne_ausgabe(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);p=root/'export.json';p.write_text(' '*(MAX_EXPORT+1))
            with self.assertRaises(ValueError):importieren(p,root/'import')
            self.assertFalse((root/'import').exists())

    def test_zu_grosse_mail_ohne_ausgabe(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);r=self.row();r['raw']=base64.urlsafe_b64encode(b'x'*(MAX_BYTES+1)).decode().rstrip('=')
            with self.assertRaises(ValueError):self.run_import(root,r)
            self.assertFalse((root/'import').exists())

    def vorbereiten(self, root):
        mails = [self.mail.replace(b'<demo@example.invalid>', f'<demo-{n}@example.invalid>'.encode())
                 .replace(b'To: buero@example.invalid', f'Reply-To: antwort-{n}@example.invalid\r\nTo: buero@example.invalid'.encode())
                 for n in (1, 2)]
        source, faq = root/'export.json', root/'faq.json'
        source.write_text(json.dumps([{'id': f'demo-{n}', 'raw': base64.urlsafe_b64encode(raw).decode().rstrip('=')}
                                      for n, raw in enumerate(mails, 1)]), encoding='utf-8')
        faq.write_text(json.dumps({'faq': [{'stichwoerter': ['Kontakt'], 'antwort': 'Bitte telefonisch anfragen.'}]}), encoding='utf-8')
        return source, mails, faq

    def import_und_entwuerfe_pruefen(self, root, out, report, mails, faq):
        self.assertEqual((report['importiert'], report['postfach_abgerufen'], report['versendet']), (2, False, 0))
        self.assertEqual(report['ergebnisse'], [{'gmail_id': f'demo-{n}', 'quelldatei': f'gmail-{n:04d}.eml'} for n in (1, 2)])
        self.assertEqual(json.loads((out/'import.json').read_text(encoding='utf-8')), report)
        for n, raw in enumerate(mails, 1):
            self.assertEqual((out/f'gmail-{n:04d}.eml').read_bytes(), raw)
        drafts = root/'pruefen'
        result = verarbeiten(out, drafts, 'Erfundener Demobetrieb', 'buero@example.invalid', faq)
        self.assertEqual((result['gelesen'], result['entwuerfe'], result['versendet']), (2, 2, 0))
        for n in (1, 2):
            reply = BytesParser(policy=policy.default).parsebytes((drafts/f'antwort-{n:04d}.eml').read_bytes())
            self.assertEqual(reply['To'].addresses[0].addr_spec, f'antwort-{n}@example.invalid')
            self.assertEqual(reply['In-Reply-To'], f'<demo-{n}@example.invalid>')
            self.assertEqual(reply['X-Unsent'], '1')
            self.assertIn('Bitte telefonisch anfragen.', reply.get_content())
            self.assertIsNone(reply['Cc'])
            self.assertIsNone(reply['Bcc'])
            self.assertEqual(list(reply.iter_attachments()), [])

    def test_schreibfehler_bereinigt_ausgabe_und_erlaubt_manuellen_neustart(self):
        original_open = Path.open
        for name in ('gmail-0001.eml', 'gmail-0002.eml', 'import.json'):
            for teilweise in (False, True):
                with self.subTest(datei=name, teilweise=teilweise), tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    source, mails, faq = self.vorbereiten(root)
                    out = root/'import'
                    vorher, wissen_vorher = source.read_bytes(), faq.read_bytes()
                    getroffen = []
                    def oeffnen(pfad, mode='r', *args, **kwargs):
                        datei = original_open(pfad, mode, *args, **kwargs)
                        if pfad == out/name and mode in ('w', 'wb', 'xb'):
                            getroffen.append(mode)
                            return Schreibprobe(datei, fehler=True, teilweise=teilweise)
                        return datei
                    with patch.object(Path, 'open', new=oeffnen):
                        with self.assertRaisesRegex(OSError, 'Schreiben unterbrochen'):
                            importieren(source, out)
                    self.assertEqual(len(getroffen), 1)
                    self.assertEqual(source.read_bytes(), vorher)
                    self.assertEqual(faq.read_bytes(), wissen_vorher)
                    self.assertFalse(out.exists())
                    report = importieren(source, out)
                    self.import_und_entwuerfe_pruefen(root, out, report, mails, faq)
                    self.assertEqual(source.read_bytes(), vorher)
                    self.assertEqual(faq.read_bytes(), wissen_vorher)

    def test_berichtserialisierungsfehler_erzeugt_keine_teilausgabe(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, _, faq = self.vorbereiten(root)
            vorher, wissen_vorher = source.read_bytes(), faq.read_bytes()
            with patch('gmail_import.json.dumps', side_effect=ValueError('Demo: Serialisierung unterbrochen')):
                with self.assertRaisesRegex(ValueError, 'Serialisierung unterbrochen'):
                    importieren(source, root/'import')
            self.assertEqual(source.read_bytes(), vorher)
            self.assertEqual(faq.read_bytes(), wissen_vorher)
            self.assertFalse((root/'import').exists())

    def test_vorhandene_datei_und_symlinks_bleiben_unveraendert(self):
        for art in ('datei', 'symlink', 'defekter_symlink'):
            with self.subTest(art=art), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                source, _, faq = self.vorbereiten(root)
                vorher, wissen_vorher = source.read_bytes(), faq.read_bytes()
                out, ziel = root/'import', root/'anderer-ordner'
                if art == 'datei':
                    out.write_bytes(b'Vorhandene Datei')
                else:
                    if art == 'symlink':
                        ziel.mkdir()
                        (ziel/'behalten').write_bytes(b'Fremder Inhalt')
                    out.symlink_to(ziel, target_is_directory=True)
                with self.assertRaises((ValueError, OSError)):
                    importieren(source, out)
                if art == 'datei':
                    self.assertEqual(out.read_bytes(), b'Vorhandene Datei')
                else:
                    self.assertTrue(out.is_symlink())
                    self.assertEqual(out.readlink(), ziel)
                    if art == 'symlink':
                        self.assertEqual((ziel/'behalten').read_bytes(), b'Fremder Inhalt')
                    else:
                        self.assertFalse(ziel.exists())
                self.assertEqual(source.read_bytes(), vorher)
                self.assertEqual(faq.read_bytes(), wissen_vorher)

    def test_eingeschobene_fremde_datei_wird_nicht_ersetzt_oder_bereinigt(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, _, faq = self.vorbereiten(root)
            vorher, wissen_vorher = source.read_bytes(), faq.read_bytes()
            out, original_open, getroffen = root/'import', Path.open, []
            def oeffnen(pfad, mode='r', *args, **kwargs):
                if pfad == out/'gmail-0001.eml' and mode in ('wb', 'xb') and not getroffen:
                    getroffen.append(mode)
                    (out/'gmail-0002.eml').write_bytes(b'Fremde Datei erhalten')
                return original_open(pfad, mode, *args, **kwargs)
            with patch.object(Path, 'open', new=oeffnen):
                with self.assertRaises(OSError):
                    importieren(source, out)
            self.assertEqual(len(getroffen), 1)
            self.assertEqual((out/'gmail-0002.eml').read_bytes(), b'Fremde Datei erhalten')
            self.assertEqual(sorted(p.name for p in out.iterdir()), ['gmail-0002.eml'])
            self.assertEqual(source.read_bytes(), vorher)
            self.assertEqual(faq.read_bytes(), wissen_vorher)

    def test_ausgetauschter_ausgabeordner_bleibt_zur_manuellen_pruefung_erhalten(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, mails, faq = self.vorbereiten(root)
            vorher, wissen_vorher = source.read_bytes(), faq.read_bytes()
            out, verschoben, original_open, getroffen = root/'import', root/'verschoben', Path.open, []
            def oeffnen(pfad, mode='r', *args, **kwargs):
                if pfad == out/'gmail-0002.eml' and mode in ('wb', 'xb') and not getroffen:
                    getroffen.append(mode)
                    out.rename(verschoben)
                    out.mkdir()
                    (out/'gmail-0001.eml').write_bytes(b'Fremder Ersatzinhalt')
                    raise OSError('Demo: Ausgabeordner ausgetauscht')
                return original_open(pfad, mode, *args, **kwargs)
            with patch.object(Path, 'open', new=oeffnen):
                with self.assertRaisesRegex(OSError, 'Ausgabeordner ausgetauscht'):
                    importieren(source, out)
            self.assertEqual(len(getroffen), 1)
            self.assertEqual((out/'gmail-0001.eml').read_bytes(), b'Fremder Ersatzinhalt')
            self.assertEqual(sorted(p.name for p in out.iterdir()), ['gmail-0001.eml'])
            self.assertEqual((verschoben/'gmail-0001.eml').read_bytes(), mails[0])
            self.assertEqual(sorted(p.name for p in verschoben.iterdir()), ['gmail-0001.eml'])
            self.assertEqual(source.read_bytes(), vorher)
            self.assertEqual(faq.read_bytes(), wissen_vorher)


if __name__=='__main__':unittest.main()
