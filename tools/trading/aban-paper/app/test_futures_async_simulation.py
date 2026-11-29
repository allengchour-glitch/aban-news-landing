"""Deterministische Papierausführung ohne Brokerzugang."""
import asyncio
from decimal import Decimal as D
from pathlib import Path
import tempfile
import unittest
from futures_async.orders import BrokerRejected, BrokerUnknown, Order
from futures_async.risk import Quote
from futures_async.simulation import PaperBroker


def quote(event=1000, bid='100', ask='101', bid_qty='2', ask_qty='2'):
    return Quote('BTCUSDT', D(bid), D(ask), D(bid_qty), D(ask_qty), event, 1.0)


def order(identifier='a', quantity='1', side='BUY', limit='102', tif='IOC', reduce_only=False):
    return Order(identifier, 'BTCUSDT', side, D(quantity), None if limit is None else D(limit), tif, reduce_only)


class PaperTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'paper.sqlite3'
        self.broker = PaperBroker(self.path, 'BTCUSDT', D('1000'), D('0.001'), D('0'))
        await self.broker.__aenter__()
        await self.broker.quote(quote())

    async def asyncTearDown(self):
        await self.broker.__aexit__(None, None, None)
        self.temp.cleanup()

    async def test_fees_executable_mark_and_reduction(self):
        await self.broker.place(order())
        state = await self.broker.snapshot()
        self.assertEqual((state.position, state.equity), (D('1'), D('998.899')))
        await self.broker.quote(quote(1001, bid='110', ask='111'))
        self.assertEqual((await self.broker.snapshot()).equity, D('1008.899'))
        closed = await self.broker.place(order('close', '9', 'SELL', None, None, True))
        self.assertEqual(closed.executed, D('1'))
        state = await self.broker.snapshot()
        self.assertEqual((state.position, state.equity), (D('0'), D('1008.789')))

    async def test_fok_rejects_without_consuming_depth(self):
        with self.assertRaises(BrokerRejected):
            await self.broker.place(order('fok', '3', tif='FOK'))
        self.assertEqual((await self.broker.lookup('fok')).status, 'REJECTED')
        result = await self.broker.place(order('next', '2', tif='FOK'))
        self.assertEqual((result.status, result.executed), ('FILLED', D('2')))

    async def test_ioc_partial_and_depth_shared(self):
        result = await self.broker.place(order('partial', '3'))
        self.assertEqual((result.status, result.executed), ('CANCELED', D('2')))
        self.assertEqual((await self.broker.place(order('empty'))).executed, D('0'))
        self.assertEqual((await self.broker.snapshot()).open_orders, ())

    async def test_gtx_post_only_later_event_partial_and_cancel(self):
        with self.assertRaises(BrokerRejected):
            await self.broker.place(order('cross', limit='101', tif='GTX'))
        self.assertEqual((await self.broker.place(order('rest', '3', limit='99', tif='GTX'))).status, 'NEW')
        await self.broker.quote(quote(1000, bid='98', ask='99', ask_qty='10'))
        self.assertEqual((await self.broker.lookup('rest')).executed, D('0'))
        await self.broker.quote(quote(1001, bid='98', ask='99', ask_qty='1'))
        result = await self.broker.lookup('rest')
        self.assertEqual((result.status, result.executed), ('PARTIALLY_FILLED', D('1')))
        self.assertEqual((await self.broker.snapshot()).open_orders, ('rest',))
        self.assertEqual((await self.broker.cancel('rest')).status, 'CANCELED')
        await self.broker.quote(quote(1002, bid='98', ask='99', ask_qty='10'))
        self.assertEqual((await self.broker.lookup('rest')).executed, D('1'))

    async def test_gtx_expires_before_post_downtime_cross(self):
        await self.broker.place(order('expired', '1', limit='99', tif='GTX'))
        await self.broker.invalidate_quote()
        await self.broker.quote(quote(6000, bid='98', ask='99'))
        state = await self.broker.lookup('expired')
        self.assertEqual((state.status, state.executed), ('CANCELED', D('0')))
        self.assertEqual((await self.broker.snapshot()).position, D('0'))
        # Direkt vor der 5-Sekunden-Grenze bleibt eine spätere Ausführung möglich.
        await self.broker.place(order('valid', '1', limit='98', tif='GTX'))
        await self.broker.quote(quote(10999, bid='97', ask='98'))
        self.assertEqual((await self.broker.lookup('valid')).status, 'FILLED')

    async def test_idempotency_concurrent_and_restart(self):
        values = await asyncio.gather(*(self.broker.place(order('same')) for _ in range(8)))
        self.assertTrue(all(s.executed == D('1') for s in values))
        self.assertEqual((await self.broker.snapshot()).position, D('1'))
        with self.assertRaises(BrokerRejected):
            await self.broker.place(order('same', '2'))
        await self.broker.__aexit__(None, None, None)
        self.broker = PaperBroker(self.path, 'BTCUSDT', D('1000'), D('0.001'), D('0'))
        await self.broker.__aenter__()
        self.assertEqual((await self.broker.place(order('same', '1.0'))).executed, D('1'))
        with self.assertRaises(BrokerUnknown):
            await self.broker.snapshot()
        await self.broker.quote(quote(1000))
        with self.assertRaises(BrokerUnknown):
            await self.broker.snapshot()
        await self.broker.quote(quote(1003))
        self.assertEqual((await self.broker.snapshot()).position, D('1'))
        self.assertIsNone(await self.broker.lookup('unknown'))

    async def test_reduce_only_never_opens_or_flips(self):
        self.assertEqual((await self.broker.place(order('nothing', '1', 'SELL', None, None, True))).executed, D('0'))
        await self.broker.place(order('short', '1', 'SELL', '99'))
        state = await self.broker.snapshot()
        self.assertEqual((state.position, state.equity), (D('-1'), D('998.9')))
        self.assertEqual((await self.broker.place(order('reduce', '100', 'BUY', None, None, True))).executed, D('1'))
        self.assertEqual((await self.broker.snapshot()).position, D('0'))
        with self.assertRaises(BrokerRejected):
            await self.broker.place(order('market', limit=None, tif=None))

    async def test_slippage_adverse_and_limit_not_violated(self):
        await self.broker.__aexit__(None, None, None)
        self.broker = PaperBroker(Path(self.temp.name) / 'slip.sqlite3', 'BTCUSDT', D('1000'), D('0.001'), D('10'))
        await self.broker.__aenter__()
        await self.broker.quote(quote())
        self.assertEqual((await self.broker.place(order('limit', limit='101'))).executed, D('0'))
        await self.broker.place(order('entry'))
        self.assertEqual((await self.broker.snapshot()).equity, D('998.797899'))
        await self.broker.place(order('close', '1', 'SELL', None, None, True))
        self.assertEqual((await self.broker.snapshot()).equity, D('998.597999'))

    async def test_invalid_input_configuration_and_invalidation(self):
        with self.assertRaises(BrokerRejected):
            await self.broker.place(order(quantity='NaN'))
        with self.assertRaises(ValueError):
            await self.broker.quote(quote(bid='105', ask='100'))
        other = PaperBroker(self.path, 'BTCUSDT', D('999'), D('0.001'), D('0'))
        with self.assertRaises(ValueError):
            await other.__aenter__()
        await self.broker.place(order())
        await self.broker.invalidate_quote()
        with self.assertRaises(BrokerUnknown):
            await self.broker.snapshot()
        with self.assertRaises(BrokerUnknown):
            await self.broker.place(order('new'))
        with self.assertRaises(BrokerUnknown):
            await self.broker.cancel('missing')


if __name__ == '__main__':
    unittest.main()
