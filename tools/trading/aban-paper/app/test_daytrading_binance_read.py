"""Binance-Lesezugriff offline prüfen, keine Schlüssel und keine Börsenanfragen."""
import io
import json
import unittest
import urllib.error
from unittest.mock import Mock, patch
from daytrading_binance_read import BinanceRead, NoRedirect, number


def responses():
    trade={'symbol':'BTCUSDT','price':'100','qty':'1','commission':'0.1','commissionAsset':'USDT','isBuyer':True,'time':1000}
    order={'symbol':'BTCUSDT','price':'99','origQty':'1','executedQty':'0','side':'BUY','type':'LIMIT'}
    return [{'serverTime':100000},{'balances':[{'asset':'BTC','free':'0.123456789012345678','locked':'0'},{'asset':'USDT','free':'0','locked':'0'}]},[order],[trade],[],[]]


class BinanceReadTest(unittest.TestCase):
    def client(self, data=None):
        opener=Mock()
        opener.open.side_effect=[io.BytesIO(json.dumps(x).encode()) for x in (responses() if data is None else data)]
        return BinanceRead(True,{'BINANCE_READ_API_KEY':'FAKE-KEY','BINANCE_READ_API_SECRET':'FAKE-SECRET'},opener),opener

    def test_disabled_or_missing_keys_never_connect(self):
        for enabled in (False,True):
            opener=Mock()
            self.assertFalse(BinanceRead(enabled,{},opener).snapshot()['available'])
            opener.open.assert_not_called()

    def test_only_get_fixed_host_and_signed_private_reads(self):
        client,opener=self.client()
        result=client.snapshot()
        self.assertTrue(result['available']);self.assertFalse(result['ordersEnabled'])
        self.assertEqual(result['balances'][0]['free'],'0.123456789012345678')
        self.assertEqual(result['recentTrades'][0]['side'],'BUY')
        for i,call in enumerate(opener.open.call_args_list):
            req=call.args[0]
            self.assertEqual(req.get_method(),'GET')
            self.assertTrue(req.full_url.startswith('https://api.binance.com/api/v3/'))
            self.assertEqual('signature=' in req.full_url,i>0)
            self.assertNotIn('FAKE-SECRET',req.full_url)
        self.assertNotIn('FAKE',json.dumps(result))
        self.assertEqual(client.snapshot(),result)
        self.assertEqual(opener.open.call_count,6)

    def test_order_endpoints_impossible(self):
        client,opener=self.client()
        with self.assertRaises(ValueError):client._get('/api/v3/order')
        opener.open.assert_not_called()

    def test_partial_failure_hides_all_values_and_secrets(self):
        client,opener=self.client()
        opener.open.side_effect=[io.BytesIO(b'{"serverTime":1000}'),RuntimeError('FAKE-SECRET')]
        result=client.snapshot()
        self.assertFalse(result['available']);self.assertNotIn('balances',result)
        self.assertNotIn('FAKE',json.dumps(result))
        client.snapshot();self.assertEqual(opener.open.call_count,2)

    def test_throttle_respected(self):
        client,opener=self.client()
        opener.open.side_effect=urllib.error.HTTPError('secret-url',429,'private',{'Retry-After':'900'},None)
        result=client.snapshot()
        self.assertEqual(result['retryAfterSeconds'],900)
        client.snapshot();self.assertEqual(opener.open.call_count,1)

    def test_retry_remaining_decreases_without_new_request(self):
        client,opener=self.client()
        opener.open.side_effect=urllib.error.HTTPError('private',429,'private',{'Retry-After':'900'},None)
        with patch('daytrading_binance_read.time.monotonic',return_value=100):
            self.assertEqual(client.snapshot()['retryAfterSeconds'],900)
        with patch('daytrading_binance_read.time.monotonic',return_value=200):
            self.assertEqual(client.snapshot()['retryAfterSeconds'],800)
        self.assertEqual(opener.open.call_count,1)

    def test_unrepresentable_retry_never_crashes_handler(self):
        client,opener=self.client()
        opener.open.side_effect=urllib.error.HTTPError('private',429,'private',{'Retry-After':'9'*400},None)
        self.assertFalse(client.snapshot()['available'])
        self.assertEqual(client.snapshot()['retryAfterSeconds'],300)

    def test_wrong_symbol_and_invalid_amount_fail_closed(self):
        for value in ('NaN','Infinity','-1','bad'):
            with self.assertRaises(Exception):number(value)
        data=responses();data[2][0]['symbol']='OTHER'
        client,_=self.client(data)
        self.assertFalse(client.snapshot()['available'])

    def test_old_success_not_returned_after_error(self):
        client,opener=self.client();self.assertTrue(client.snapshot()['available'])
        client.next_read=0;opener.open.side_effect=TimeoutError()
        self.assertFalse(client.snapshot()['available'])
        self.assertNotIn('balances',client.cached)

    def test_failure_categories_without_raw_details(self):
        cases=[(400,-1021,'clock'),(400,-1022,'signature'),(401,-2015,'access'),(403,None,'access'),(451,None,'restricted'),(503,None,'http')]
        for status,code,expected in cases:
            with self.subTest(status=status,code=code):
                client,opener=self.client()
                body=io.BytesIO(json.dumps({'code':code,'msg':'FAKE-SECRET private details'}).encode())
                opener.open.side_effect=urllib.error.HTTPError('signed-private-url',status,'private',{},body)
                result=client.snapshot()
                self.assertEqual(result['errorCode'],expected)
                self.assertNotIn('FAKE',json.dumps(result));self.assertNotIn('signed-private-url',json.dumps(result))
                self.assertTrue(body.closed)

    def test_network_error_is_distinct(self):
        client,opener=self.client();opener.open.side_effect=TimeoutError('secret detail')
        result=client.snapshot()
        self.assertEqual(result['errorCode'],'network');self.assertNotIn('secret detail',json.dumps(result))

    def test_valid_http_date_and_invalid_retry(self):
        for header,expected in [('Thu, 01 Jan 1970 00:20:00 GMT',200),('bad',300),('-9',300),(' 900 ',900)]:
            client,opener=self.client()
            opener.open.side_effect=urllib.error.HTTPError('private',429,'private',{'Retry-After':header},None)
            with patch('daytrading_binance_read.time.time',return_value=1000):
                self.assertEqual(client.snapshot()['retryAfterSeconds'],expected)

    def test_expired_cache_reads_only_when_requested(self):
        client,opener=self.client()
        with patch('daytrading_binance_read.time.monotonic',return_value=100):
            self.assertTrue(client.snapshot()['available'])
        self.assertEqual(opener.open.call_count,6)
        opener.open.side_effect=[io.BytesIO(json.dumps(x).encode()) for x in responses()]
        with patch('daytrading_binance_read.time.monotonic',return_value=131):
            self.assertTrue(client.snapshot()['available'])
        self.assertEqual(opener.open.call_count,12)

    def test_no_redirects(self):
        self.assertIsNone(NoRedirect().redirect_request(None,None,302,'',{},'https://other.invalid'))


if __name__=='__main__':unittest.main()
