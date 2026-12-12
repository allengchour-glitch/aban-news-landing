"""Offline-Gegenproben. Es wird keine URL an IndexNow oder Shopify geschickt."""
import contextlib
import datetime
import importlib.util
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

BASE = 'https://luxestyle.ch'
FR = BASE + '/fr/pages/last-minute-geschenkideen-2026'
FR_PRODUKT = BASE + '/fr/products/rucksack-clarity-transparent-fgabo36032'
ALT = BASE + '/products/alter-artikel'
HEUTE = datetime.date.today().isoformat()


class IndexNowTest(unittest.TestCase):
    def setUp(self):
        block = patch('urllib.request.urlopen', side_effect=AssertionError('Netz im Test'))
        block.start()
        self.addCleanup(block.stop)
        pfad = Path(__file__).resolve().parent
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        ziel = Path(tmp.name) / 'automation'
        ziel.mkdir()
        daten = Path(tmp.name) / 'dropship'
        daten.mkdir()
        (daten / '_indexnow_key.txt').write_text('offline-test', encoding='utf8')
        for f in ('indexnow_melden.py', 'indexnow_netz.py'):
            shutil.copyfile(pfad / f, ziel / f)
        self.addCleanup(setattr, sys, 'path', sys.path[:])
        spec = importlib.util.spec_from_file_location('ix_offline', ziel / 'indexnow_melden.py')
        self.ix = importlib.util.module_from_spec(spec)
        shop = Mock()
        shop.gql.side_effect = AssertionError('Shopify im Test aufgerufen')
        with patch.dict(sys.modules, {'seo_autopilot': shop}):
            sys.modules.pop('indexnow_netz', None)
            spec.loader.exec_module(self.ix)
        self.ix.melden = Mock(return_value=(200, ''))
        self.ix.protokoll = Mock()
        self.ix.stand_schreiben = Mock()
        self.ix.chatgpt_vorrang = lambda: set()
        self.urls = [BASE + '/products/p' + str(i) for i in range(1120)]
        self.ix.kandidaten = lambda: [(2, u, 'p', '') for u in self.urls]
        self.ledger = Path(self.ix.LEDGER)
        self.ledger.write_text(''.join(u + '\t' + HEUTE + '\n' for u in self.urls + [
            FR, FR_PRODUKT, ALT, ALT + '?variant=1', BASE + '/it/pages/prova',
            BASE + '/collections/x#anker', 'https://example.org/products/alt'
        ]), encoding='utf8')

    def lauf(self, *args):
        with patch.object(sys, 'argv', ['indexnow_melden.py', *args]), contextlib.redirect_stdout(io.StringIO()):
            try:
                self.ix.main()
            except SystemExit as e:
                self.assertEqual(e.code, 0)

    def test_nur_abgedeckte_ziele_entfernen(self):
        self.lauf()
        self.ix.melden.assert_called_once_with([ALT])
        self.assertEqual(self.ix.ledger()[ALT], 'entfernt-' + HEUTE)
        for u in [FR, FR_PRODUKT]:
            self.assertEqual(self.ix.ledger()[u], HEUTE)
        self.lauf()
        self.ix.melden.assert_called_once()

    def test_de_routen(self):
        urls = [BASE + '/' + route for route in ('products/p', 'pages/p', 'blogs/b/a', 'collections/c')]
        self.ledger.write_text(''.join(u + '\t' + HEUTE + '\n' for u in self.urls + urls), encoding='utf8')
        self.lauf()
        self.ix.melden.assert_called_once_with(sorted(urls))

    def test_trocken_heisst_kein_versand(self):
        vorher = self.ledger.read_bytes()
        for args in [('--probe', '--trocken'), ('--trocken', '--probe'), ('--urls', FR, '--trocken'), ('--trocken',)]:
            self.lauf(*args)
        self.ix.melden.assert_not_called()
        self.ix.protokoll.assert_not_called()
        self.ix.stand_schreiben.assert_not_called()
        self.assertEqual(self.ledger.read_bytes(), vorher)

    def test_echte_probe_weiter_moeglich(self):
        self.lauf('--probe')
        self.ix.melden.assert_called_once_with([BASE + '/'])

    def test_kleine_stichprobe(self):
        self.urls = self.urls[:300]
        self.lauf()
        self.ix.melden.assert_not_called()

    def test_ohne_entfernt(self):
        self.lauf('--ohne-entfernt')
        self.ix.melden.assert_not_called()

    def test_manuelle_fr_meldung_bleibt_erhalten(self):
        self.lauf('--urls', FR, FR)
        self.ix.melden.assert_called_once_with([FR])
        self.ix.melden.reset_mock()
        self.lauf()
        self.ix.melden.assert_called_once_with([ALT])

    def test_zusatzpfade_auslassen(self):
        extras = ['/blogs/magazin', '/blogs/aktuell/tagged/tag', '/collections/x/products/y',
                  '/products/p/', '/fr/collections/b', '/products/', '/pages/hilfe#versand']
        self.ledger.write_text(''.join(u + '\t' + HEUTE + '\n' for u in self.urls + [BASE + p for p in extras]),
                               encoding='utf8')
        self.lauf()
        self.ix.melden.assert_not_called()

    def test_fehler_entfernt_nichts(self):
        self.ix.melden.return_value = (403, '')
        vorher = self.ledger.read_bytes()
        with patch.object(sys, 'argv', ['indexnow_melden.py']), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(SystemExit, 'HTTP 403'):
                self.ix.main()
        self.assertEqual(self.ledger.read_bytes(), vorher)
        self.assertEqual(self.ix.stand_schreiben.call_args.kwargs['http'], 403)
        self.assertNotIn('fertig', self.ix.stand_schreiben.call_args.kwargs)

    def test_teilereignis_bestaetigte_behalten(self):
        self.ix.melden.side_effect = [(202, ''), (403, '')]
        neu = BASE + '/products/neu'
        self.urls.append(neu)
        with patch.object(sys, 'argv', ['indexnow_melden.py']), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(SystemExit, 'HTTP 403'):
                self.ix.main()
        self.assertEqual(self.ix.ledger()[neu], HEUTE)
        self.assertEqual(self.ix.ledger()[ALT], HEUTE)
        self.assertEqual(self.ix.stand_schreiben.call_args.kwargs['gemeldet'], 1)
        self.assertEqual(self.ix.stand_schreiben.call_args.kwargs['http'], 403)


if __name__ == '__main__':
    unittest.main()
