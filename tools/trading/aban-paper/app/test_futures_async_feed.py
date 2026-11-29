"""USD-M-Streamprüfung mit künstlichen Frames; keine Börsenverbindung."""
import asyncio
from contextlib import AsyncExitStack
from decimal import Decimal
from email.utils import formatdate
import json
import unittest
from unittest.mock import AsyncMock, patch

from websockets.datastructures import Headers
from websockets.exceptions import InvalidStatus
from websockets.http11 import Response

from futures_async import feed

BASE = 1800000000000  # SETZUNG: exakt auf einer UTC-Minutengrenze.


def book(event=BASE + 200, update=1, **changes):
    value={'e':'bookTicker','E':event,'T':event,'s':'BTCUSDT','u':update,
           'b':'100.00','a':'100.01','B':'3.000','A':'4.000','st':1}
    value.update(changes)
    return json.dumps(value)


def candle(opened=BASE + 60000, event=None, closed=True, **changes):
    end=opened+59999
    value={'e':'kline','E':end+1 if event is None else event,'s':'BTCUSDT',
           'k':{'s':'BTCUSDT','i':'1m','x':closed,'t':opened,'T':end,
                'o':'100','h':'102','l':'99','c':'101','v':'10.5'}}
    value['k'].update(changes)
    return json.dumps(value)


class ParserTests(unittest.TestCase):
    def state(self):
        return feed.StreamState('BTCUSDT',BASE+100)

    def test_current_official_routes_are_separate_and_symbols_do_not_escape(self):
        self.assertEqual(feed.stream_urls('BTCUSDT'),(
            'wss://fstream.binance.com/public/ws/btcusdt@bookTicker',
            'wss://fstream.binance.com/market/ws/btcusdt@kline_1m'))
        for invalid in ('btcusdt','BTCUSD_PERP','../BTCUSDT','BTCUSDT?streams=x','BTCUSDT\n',None,[],'A'*100+'USDT'):
            with self.assertRaises(ValueError):feed.stream_urls(invalid)
        self.assertEqual(feed.stream_urls('BTCUSDT', testnet=True), (
            'wss://stream.binancefuture.com/ws/btcusdt@bookTicker',
            'wss://stream.binancefuture.com/ws/btcusdt@kline_1m'))

    def test_decimal_quote_monotonic_received_at_and_event_order(self):
        state=self.state()
        q=state.quote(book(),10.,BASE+250,10.05)
        self.assertEqual(q.bid,Decimal('100.00'));self.assertEqual(q.ask_qty,Decimal('4.000'))
        self.assertEqual(q.received_at,10.);self.assertEqual(q.event_ms,BASE+200)
        self.assertIsNone(state.quote(book(update=1),10.,BASE+250,10.05))
        self.assertIsNone(state.quote(book(BASE+199,2),10.,BASE+250,10.05))
        self.assertIsNotNone(state.quote(book(BASE+200,2),10.,BASE+250,10.05))

    def test_pre_session_delayed_future_and_queued_quotes_never_become_fresh(self):
        for raw,received,wall,monotonic in (
            (book(BASE+99),10.,BASE+250,10.1),
            (book(BASE+200),10.,BASE+2201,10.1),
            (book(BASE+4000),10.,BASE+250,10.1),
            (book(BASE+200),10.,BASE+250,12.001),
            (book(BASE+200),11.,BASE+250,10.1),
            (book(BASE+200,T=BASE+99),10.,BASE+250,10.1),
        ):
            self.assertIsNone(self.state().quote(raw,received,wall,monotonic))

    def test_malformed_crossed_or_wrong_market_quotes_are_rejected(self):
        cases=[{'b':'NaN'},{'a':'Infinity'},{'b':True},{'B':'0'},{'A':'-1'},
               {'b':'101'},{'a':'100.00'},{'s':'ETHUSDT'},{'st':2},{'st':True},
               {'u':True},{'E':True},{'b':'1e999999'},{'B':'1'*100}]
        for changes in cases:
            with self.assertRaises(feed._InvalidFrame):self.state().quote(book(**changes),10.,BASE+250,10.1)
        for raw in ('[]','{}','{"e":NaN}','['*1000,'x'*(feed.MAX_FRAME_BYTES+1)):
            with self.assertRaises(feed._InvalidFrame):self.state().quote(raw,10.,BASE+250,10.1)

    def test_only_fully_observed_closed_bars_once_and_gap_resets_session(self):
        state=self.state()
        self.assertIsNone(state.candle(candle(BASE,event=BASE+60000),10.,BASE+60000,10.1))
        partial=candle(BASE+60000,event=BASE+61000,closed=False)
        self.assertIsNone(state.candle(partial,11.,BASE+61000,11.1))
        full=candle()
        parsed=state.candle(full,12.,BASE+120000,12.1)
        self.assertEqual(parsed.close,Decimal('101'));self.assertEqual(parsed.volume,Decimal('10.5'))
        self.assertIsNone(state.candle(full,12.,BASE+120000,12.1))
        self.assertIsNotNone(state.candle(candle(BASE+120000),13.,BASE+180000,13.1))
        with self.assertRaises(feed._Reconnect):state.candle(candle(BASE+240000),14.,BASE+300000,14.1)

    def test_late_out_of_order_nonclosed_and_impossible_ohlc_never_trigger(self):
        self.assertIsNone(self.state().candle(candle(),10.,BASE+126000,10.1))
        state=self.state()
        self.assertIsNone(state.candle(candle(BASE+120000,event=BASE+120500,closed=False),10.,BASE+120500,10.1))
        self.assertIsNone(state.candle(candle(),11.,BASE+120500,11.1))
        for changes in ({'x':1},{'i':'5m'},{'s':'ETHUSDT'},{'h':'98'},{'v':'-1'},
                        {'t':BASE+60001},{'T':BASE+119000},{'o':'NaN'}):
            with self.assertRaises(feed._InvalidFrame):
                self.state().candle(candle(**changes),10.,BASE+120000,10.1)

    def test_new_session_never_keeps_old_quote_or_candle_watermark(self):
        old=self.state();self.assertIsNotNone(old.quote(book(),10.,BASE+250,10.1))
        new=feed.StreamState('BTCUSDT',BASE+300)
        self.assertIsNone(new.quote(book(),10.,BASE+350,10.1))
        self.assertIsNotNone(new.quote(book(BASE+301,update=1),11.,BASE+350,11.1))

    def test_retry_after_date_duration_and_redirect_not_followed(self):
        self.assertEqual(feed.retry_after_seconds({'Retry-After':'900'},now=1000),900)
        self.assertEqual(feed.retry_after_seconds({'Retry-After':formatdate(1800,usegmt=True)},now=1000),800)
        for value in (None,'NaN','Infinity','-5','0','nonsense'):
            self.assertEqual(feed.retry_after_seconds({'Retry-After':value},now=1000),60)
        error=InvalidStatus(Response(302,'Redirect',Headers({'Location':'wss://example.org'})))
        self.assertIs(feed._PublicConnect.process_redirect(None,error),error)


class FakeSocket:
    def __init__(self):self.messages=asyncio.Queue()
    def __aiter__(self):return self
    async def __anext__(self):
        value=await self.messages.get()
        if isinstance(value,Exception):raise value
        return value


class AsyncFeedTests(unittest.IsolatedAsyncioTestCase):
    async def test_consumer_oserror_is_propagated_not_reconnected(self):
        error=OSError('synthetic consumer failure')
        seen=[]
        async def quote(value):
            seen.append(value)
            if value is not None:raise error
        async def session(symbol,on_quote,on_candle,*,testnet=False):await feed._callback(on_quote,'quote')
        with patch.object(feed,'_session',side_effect=session) as mocked,patch.object(feed.asyncio,'sleep',new_callable=AsyncMock) as sleep:
            with self.assertRaises(OSError) as caught:await feed.run_feed('BTCUSDT',quote,AsyncMock())
        self.assertIs(caught.exception,error);self.assertEqual(mocked.call_count,1);sleep.assert_not_called()
        self.assertEqual(seen,[None,'quote'])

    async def test_reconnect_invalidates_quote_before_honoring_wait(self):
        seen=[];delays=[]
        async def quote(value):seen.append(value)
        async def session(symbol,on_quote,on_candle,*,testnet=False):
            await feed._callback(on_quote,'fresh')
            raise feed._Reconnect('synthetic network',120)
        async def sleep(delay):
            delays.append(delay)
            raise asyncio.CancelledError()
        with patch.object(feed,'_session',side_effect=session),patch.object(feed.asyncio,'sleep',side_effect=sleep):
            with self.assertRaises(asyncio.CancelledError):await feed.run_feed('BTCUSDT',quote,AsyncMock())
        self.assertEqual(seen,[None,'fresh',None]);self.assertGreaterEqual(delays[0],120)

    async def test_handshake_429_shared_pause_and_403_is_fatal(self):
        class FailedConnection:
            def __init__(self,status):self.status=status
            async def __aenter__(self):
                raise InvalidStatus(Response(self.status,'test',Headers({'Retry-After':'180'})))
            async def __aexit__(self,*args):pass
        async with AsyncExitStack() as stack:
            with patch.object(feed,'_PublicConnect',return_value=FailedConnection(429)) as connect:
                with self.assertRaises(feed._Reconnect) as caught:await feed._connect(stack,feed.stream_urls('BTCUSDT')[0])
            self.assertEqual(caught.exception.retry_after,180)
            kwargs=connect.call_args.kwargs
            self.assertEqual(kwargs['max_queue'],1);self.assertEqual(kwargs['max_size'],feed.MAX_FRAME_BYTES)
            self.assertIsNone(kwargs['proxy']);self.assertNotIn('additional_headers',kwargs)
            with patch.object(feed,'_PublicConnect',return_value=FailedConnection(403)):
                with self.assertRaises(feed.FeedUnavailable):await feed._connect(stack,feed.stream_urls('BTCUSDT')[0])

    async def test_bounded_backlog_drops_pending_events_without_cancelling_consumer(self):
        sockets=[FakeSocket(),FakeSocket()];clock={'ms':BASE+100};seen=[]
        entered=asyncio.Event();release=asyncio.Event();callback_completed=asyncio.Event()
        async def connect(stack,url):return sockets[0] if '/public/' in url else sockets[1]
        async def quote(value):
            seen.append(value);entered.set()
            await release.wait();callback_completed.set()
        with patch.object(feed,'_connect',side_effect=connect),patch.object(feed,'QUEUE_SIZE',2),patch.object(feed.time,'time',side_effect=lambda:clock['ms']/1000):
            task=asyncio.create_task(feed._session('BTCUSDT',quote,AsyncMock()))
            try:
                await asyncio.sleep(.01)
                clock['ms']=BASE+200;sockets[0].messages.put_nowait(book())
                await asyncio.wait_for(entered.wait(),1)
                for index in range(2,8):sockets[0].messages.put_nowait(book(update=index))
                await asyncio.sleep(.01)
                self.assertFalse(callback_completed.is_set());release.set()
                with self.assertRaises(feed._Reconnect):await asyncio.wait_for(task,1)
                self.assertTrue(callback_completed.is_set());self.assertEqual(len(seen),1)
            finally:
                task.cancel();await asyncio.gather(task,return_exceptions=True)

    async def test_session_cancellation_clears_quote_and_preserves_cancel(self):
        seen=[];started=asyncio.Event()
        async def quote(value):seen.append(value)
        async def session(symbol,on_quote,on_candle,*,testnet=False):
            await feed._callback(on_quote,'fresh');started.set();await asyncio.Future()
        with patch.object(feed,'_session',side_effect=session):
            task=asyncio.create_task(feed.run_feed('BTCUSDT',quote,AsyncMock()))
            await asyncio.wait_for(started.wait(),1);task.cancel()
            with self.assertRaises(asyncio.CancelledError):await task
        self.assertEqual(seen,[None,'fresh',None])


if __name__=='__main__':unittest.main()
