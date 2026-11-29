"""Echte installierte T4-v2-Definitionen verwenden, ausschließlich künstliche Binärnachrichten."""
import importlib.util
import json
import sys
import unittest
from pathlib import Path
import t4_protokoll as P
from t4_leseadapter import ReadOnlyDecoder, ReadError


class ReadAdapterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=Path(__file__).resolve().parent/'.venv-t4/t4-protocol'
        try: available=importlib.util.find_spec('google.protobuf') is not None
        except ModuleNotFoundError: available=False
        if not available or not root.is_dir():
            raise unittest.SkipTest('Isolierte Laufzeit und verifiziertes T4-Protokoll erforderlich.')
        if not P.matches(root,P.manifest()):
            raise AssertionError('Vorhandene Protokollinstallation stimmt nicht mit dem Manifest überein.')
        previous=sys.dont_write_bytecode;sys.dont_write_bytecode=True
        cls.addClassCleanup(setattr,sys,'dont_write_bytecode',previous)
        sys.path.insert(0,str(root/'python'))
        from t4.v2 import service_pb2
        from t4.v2.common import enums_pb2
        cls.service=service_pb2;cls.enums=enums_pb2

    def setUp(self):
        self.reader=ReadOnlyDecoder(self.service,self.enums)

    def frame(self,kind):
        envelope=self.service.ServerMessage();getattr(envelope,kind).SetInParent();return envelope

    def decode(self,message):
        return self.reader.decode(message.SerializeToString())

    def test_empty_login_is_not_success(self):
        self.assertFalse(self.decode(self.frame('login_response'))['accepted'])

    def test_login_redacts_sessions_tokens_and_provider_errors(self):
        message=self.frame('login_response');login=message.login_response
        login.session_id='PRIVATE_SESSION';login.authentication_token.token='PRIVATE_TOKEN'
        login.error_message='PRIVATE_ERROR';login.accounts.add(account_id='TEST_ACCOUNT')
        result=self.decode(message)
        self.assertTrue(result['accepted']);self.assertEqual(result['accountIds'],['TEST_ACCOUNT'])
        self.assertNotIn('PRIVATE',json.dumps(result))
        login.result=self.enums.LOGIN_RESULT_UNAUTHORIZED
        self.assertFalse(self.decode(message)['accepted'])

    def test_duplicate_account_identity_is_rejected(self):
        message=self.frame('login_response')
        message.login_response.accounts.add(account_id='A');message.login_response.accounts.add(account_id='A')
        with self.assertRaises(ReadError):self.decode(message)

    def test_missing_and_explicit_optional_zero_are_distinct(self):
        message=self.frame('account_profit');message.account_profit.account_id='A'
        self.assertIsNone(self.decode(message)['upl'])
        message.account_profit.upl=0
        self.assertEqual(self.decode(message)['upl'],0)

    def test_proto3_nonoptional_zero_is_not_reported_as_confirmed_balance(self):
        message=self.frame('account_update');message.account_update.account_id='A'
        self.assertIsNone(self.decode(message)['balance'])
        message.account_update.balance=12.25
        self.assertEqual(self.decode(message)['balance'],12.25)

    def test_nonfinite_money_fails_closed(self):
        for value in (float('nan'),float('inf')):
            message=self.frame('account_update');message.account_update.account_id='A';message.account_update.balance=value
            with self.assertRaises(ReadError):self.decode(message)

    def test_position_preserves_exact_negative_price(self):
        message=self.frame('account_position');position=message.account_position
        position.account_id='A';position.exchange_id='EX';position.contract_id='CT';position.market_id='M'
        position.average_open_price.value='-123.1234567890123456789'
        self.assertEqual(self.decode(message)['average_open_price'],'-123.1234567890123456789')
        self.assertIsNone(self.decode(message)['buys'])

    def test_invalid_price_or_identity_is_rejected(self):
        message=self.frame('market_details');market=message.market_details
        market.market_id='M';market.exchange_id='EX';market.contract_id='CT';market.point_value.value='Infinity'
        with self.assertRaises(ReadError):self.decode(message)
        market.point_value.value='5.0';market.market_id=''
        with self.assertRaises(ReadError):self.decode(message)

    def test_foreign_account_inside_snapshot_is_rejected(self):
        message=self.frame('account_snapshot');message.account_snapshot.account_id='A'
        item=message.account_snapshot.messages.add().account_update;item.account_id='B';item.balance=123
        with self.assertRaises(ReadError):self.decode(message)

    def test_snapshot_reports_unsupported_items_without_order_assumptions(self):
        message=self.frame('account_snapshot');snapshot=message.account_snapshot;snapshot.account_id='A'
        item=snapshot.messages.add().account_update;item.account_id='A';item.balance=123
        snapshot.messages.add().order_status.SetInParent()
        result=self.decode(message)
        self.assertEqual(result['items'][0]['balance'],123)
        self.assertEqual(result['unsupportedMessages'],['order_status'])

    def test_depth_retains_delay_and_partial_book_semantics(self):
        message=self.frame('market_depth');depth=message.market_depth;depth.market_id='M';depth.delayed=True
        depth.bids.add(volume=0).price.value='12.5'
        result=self.decode(message)
        self.assertTrue(result['delayed']);self.assertEqual(result['bids'][0]['volume'],0)
        self.assertEqual(result['offers'],[])

    def test_snapshot_delay_propagates_and_foreign_market_rejected(self):
        message=self.frame('market_snapshot');snapshot=message.market_snapshot
        snapshot.market_id='M';snapshot.delayed=True
        item=snapshot.messages.add().market_depth;item.market_id='M'
        self.assertTrue(self.decode(message)['items'][0]['delayed'])
        item.market_id='OTHER'
        with self.assertRaises(ReadError):self.decode(message)

    def test_source_time_kept_and_invalid_timestamp_rejected(self):
        message=self.frame('market_depth');depth=message.market_depth;depth.market_id='M'
        self.assertIsNone(self.decode(message)['time'])
        depth.time.seconds=1000;depth.time.nanos=123000000
        self.assertEqual(self.decode(message)['time'],1000123)
        depth.time.nanos=-1
        with self.assertRaises(ReadError):self.decode(message)

    def test_corrupt_empty_and_text_frames_rejected(self):
        for raw in (b'',b'\xff',b'\x08\x01','text',b'0'*(4*1024*1024+1)):
            with self.assertRaises(ReadError):self.reader.decode(raw)


if __name__=='__main__':unittest.main()
