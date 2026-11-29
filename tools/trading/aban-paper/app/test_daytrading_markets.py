"""Marktscan und Anlageklassen: künstliche Daten, keine Börse."""
import unittest
from unittest.mock import patch
from daytrading_markets import select_markets,SUPPORTED_SYMBOLS,discover_markets
from daytrading_catalog import market_catalog
from test_daytrading_autobot import ServiceFixture
from daytrading_autobot import PaperService

T=1800000000000

def fixture():
    exchange={'symbols':[dict(symbol=s,status='TRADING',quoteAsset='USDT',isSpotTradingAllowed=True) for s in SUPPORTED_SYMBOLS]}
    tickers=[dict(symbol=s,quoteVolume=str(20_000_000+i*1_000_000),closeTime=T) for i,s in enumerate(SUPPORTED_SYMBOLS)]
    return exchange,tickers

class SelectionTests(unittest.TestCase):
    def test_liquidity_ranking_and_exclusions(self):
        exchange,tickers=fixture()
        selected=select_markets(exchange,tickers,now=T)
        self.assertEqual(len(selected),12);self.assertEqual(selected[:2],('BTCUSDT','ETHUSDT'))
        self.assertEqual(selected[2],'SUIUSDT')
        exchange['symbols'][-1]['status']='HALT'
        exchange['symbols'][-2]['isSpotTradingAllowed']=False
        tickers[-3]['quoteVolume']='NaN';tickers[-4]['quoteVolume']='1'
        tickers[-5]['closeTime']=T-120001
        selected=select_markets(exchange,tickers,now=T)
        for symbol in SUPPORTED_SYMBOLS[-5:]:self.assertNotIn(symbol,selected)

    def test_missing_base_stale_future_and_duplicates_fail(self):
        exchange,tickers=fixture()
        for stamp in (T-120001,T+1,None):
            tickers[0]['closeTime']=stamp
            with self.assertRaises(ValueError):select_markets(exchange,tickers,now=T)
        exchange,tickers=fixture();tickers.append(tickers[0])
        with self.assertRaises(ValueError):select_markets(exchange,tickers,now=T)

    def test_throttling_not_retried(self):
        with patch('daytrading_markets._get',side_effect=RuntimeError('Gedrosselt')) as request:
            with self.assertRaises(RuntimeError):discover_markets()
            self.assertEqual(request.call_count,1)

    def test_failed_startup_scan_preserves_monitoring_and_pauses_entries(self):
        import daytrading_start as S
        old=S.Seite.autobot
        try:
            with patch('sys.argv',['daytrading_start.py','--breiter-markt','--papier-maximum','--kein-browser','--ohne-umfeldquellen']), patch.object(S,'discover_markets',side_effect=RuntimeError('Gedrosselt')), patch.object(S,'PaperService') as constructor, patch.object(S,'ThreadingHTTPServer'), patch('builtins.print'):
                constructor.return_value.market_data.retry_until=0
                S.main()
                service=constructor.return_value
                service.command.assert_called_once_with('pause')
                service.start_thread.assert_called_once()
                self.assertIsNone(constructor.call_args.kwargs['symbols'])
        finally:S.Seite.autobot=old;S.Seite.market_scan_error=None

    def test_http_throttle_preserves_provider_wait_without_retry(self):
        import urllib.error
        import daytrading_markets as M
        error=urllib.error.HTTPError('https://data-api.binance.vision',429,'wait',{'Retry-After':'300'},None)
        with patch.object(M.urllib.request,'urlopen',side_effect=error) as request, patch.object(M.time,'time',return_value=T/1000):
            with self.assertRaises(M.MarketScanThrottle) as result:M._get('exchangeInfo')
            self.assertEqual(result.exception.retry_until,T+300000)
            self.assertEqual(request.call_count,1)

    def test_catalog_never_claims_stock_or_futures_connection(self):
        catalog=market_catalog(('BTCUSDT',))
        self.assertEqual(len(catalog['items']),31)
        for item in catalog['items']:
            self.assertFalse(item['ordersEnabled'])
            if item['category']!='krypto':self.assertEqual(item['state'],'missing-feed')
        self.assertEqual(next(i for i in catalog['items'] if i['symbol']=='BTCUSDT')['state'],'configured')

class ExpandedServiceTests(ServiceFixture):
    def test_twenty_markets_persist_and_report_without_dropping_books(self):
        self.trade();old=self.service.arena['books'][0]['account']
        self.service.close()
        self.service=PaperService(self.path,fetch=self.f.fetch,clock=lambda:self.f.now,symbols=SUPPORTED_SYMBOLS)
        self.assertEqual(len(self.service.arena['books']),80)
        self.assertEqual(self.service.arena['books'][0]['account'],old)
        self.assertEqual(len(self.service.performance()['books']),80)
        self.service.close()
        self.service=PaperService(self.path,fetch=self.f.fetch,clock=lambda:self.f.now)
        self.assertEqual(self.service.symbols,SUPPORTED_SYMBOLS)
