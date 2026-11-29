"""Forschungsdownload prüfen: ohne Netzwerk, Konto oder Aufträge."""
import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch
import daytrading_quality_data as D
T=1800000000000

def rows(start,end):
    return [[t,100,101,99,100,1,t+59999] for t in range(start,end,60000)]

class DataTests(unittest.TestCase):
    def test_pagination_is_complete_for_both_fixed_markets(self):
        calls=[]
        def fetch(symbol,start,end):
            calls.append((symbol,start));return rows(start,min(end,start+5*60000))
        with patch('builtins.print'):
            result=D.load(T,T+12*60000,fetch=fetch,pause=lambda _:None)
        self.assertEqual(set(result),{'BTCUSDT','ETHUSDT'});self.assertTrue(all(len(r)==12 for r in result.values()));self.assertEqual(len(calls),6)

    def test_gap_duplicate_and_bad_ohlc_are_rejected(self):
        good=rows(T,T+3*60000)
        for data in [good[1:],good+[good[-1]],[[T,100,90,99,100,1,T+59999]]]:
            with self.assertRaises(ValueError):D.validate(data,T,T+len(data)*60000)
        with self.assertRaises(ValueError):D.load(T,T+3*60000,fetch=lambda *args:good[1:],pause=lambda _:None)

    def test_no_data_and_oversized_window_fail(self):
        with self.assertRaises(ValueError):D.load(T,T+60000,fetch=lambda *args:[],pause=lambda _:None)
        with self.assertRaises(ValueError):D.load(T,T+61*86400000,fetch=lambda *args:[],pause=lambda _:None)

    def test_rate_limit_ends_without_retry(self):
        error=urllib.error.HTTPError(D.ENDPOINT,429,'rate',{'Retry-After':'600'},None)
        with patch.object(D.urllib.request,'urlopen',side_effect=error) as mocked:
            with self.assertRaisesRegex(RuntimeError,'keine Wiederholung'):D.download('BTCUSDT',T,T+60000)
            self.assertEqual(mocked.call_count,1)

    def test_existing_file_not_overwritten_and_no_download_started(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'existing.json';output.write_text('vorher')
            with patch('sys.argv',['collector',str(output)]),patch.object(D,'load') as load:
                with self.assertRaises(FileExistsError):D.main()
                load.assert_not_called()
            self.assertEqual(output.read_text(),'vorher')

    def test_failed_download_leaves_no_valid_looking_partial_file(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'failed.json'
            with patch('sys.argv',['collector',str(output)]),patch.object(D,'load',side_effect=ValueError('Lücke')):
                with self.assertRaises(ValueError):D.main()
            self.assertFalse(output.exists())

if __name__=='__main__':unittest.main()
