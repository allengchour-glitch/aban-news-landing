"""Offline-Protokolltests: ausschließlich synthetische Zugangsdaten und Antworten."""
import asyncio
from decimal import Decimal as D
import hashlib
import hmac
import json
import time
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch
from urllib.parse import parse_qs, urlsplit

import aiohttp
from yarl import URL

from futures_async import demo
from futures_async.orders import BrokerRejected, BrokerUnknown, Order, Snapshot


def exchange_info():
    return {"symbols": [{"symbol": "BTCUSDT", "status": "TRADING", "contractType": "PERPETUAL",
        "quoteAsset": "USDT", "marginAsset": "USDT", "filters": [
            {"filterType": "PRICE_FILTER", "tickSize": "0.1", "minPrice": "1", "maxPrice": "1000000"},
            {"filterType": "LOT_SIZE", "stepSize": "0.001", "minQty": "0.001", "maxQty": "10"},
            {"filterType": "MARKET_LOT_SIZE", "stepSize": "0.002", "minQty": "0.002", "maxQty": "5"},
            {"filterType": "MIN_NOTIONAL", "notional": "5"}]}]}


def account_responses():
    return {
        "/fapi/v1/positionSide/dual": {"dualSidePosition": False},
        "/fapi/v1/multiAssetsMargin": {"multiAssetsMargin": False},
        "/fapi/v2/account": {"canTrade": True,
            "assets": [{"asset": "USDT", "marginBalance": "100.25", "walletBalance": "100"}],
            "positions": [{"symbol": "BTCUSDT", "positionSide": "BOTH", "positionAmt": "0.006", "isolated": True}]},
        "/fapi/v1/openOrders": [], "/fapi/v1/openAlgoOrders": [],
    }


def state(client_id="client-1", status="NEW", executed="0", quantity="0.006"):
    return {"symbol": "BTCUSDT", "clientOrderId": client_id, "status": status,
            "executedQty": executed, "origQty": quantity}


def order(client_id="client-1", **changes):
    values = dict(client_id=client_id, symbol="BTCUSDT", side="BUY", quantity=D("0.006"),
                  limit=D("50000.1"), tif="IOC", reduce_only=False)
    values.update(changes)
    return Order(**values)


class FakeWS:
    def __init__(self):
        self.closed = False
        self.sent = []
        self.queue = asyncio.Queue()
        self.send_error = None

    def __aiter__(self):
        return self

    async def __anext__(self):
        item = await self.queue.get()
        if item is None:
            raise StopAsyncIteration
        return SimpleNamespace(type=aiohttp.WSMsgType.TEXT, data=json.dumps(item))

    async def send_json(self, data):
        self.sent.append(data)
        if self.send_error:
            raise self.send_error

    async def close(self):
        self.closed = True
        self.queue.put_nowait(None)

    def answer(self, index, result=None, **fields):
        self.queue.put_nowait(dict(id=self.sent[index]["id"], status=200, result=result, **fields))


class FakeResponse:
    def __init__(self, data, status=200, headers=None, raw=None):
        self.status, self.headers = status, headers or {}
        self.raw = json.dumps(data).encode() if raw is None else raw
        self.content = self

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        pass

    async def iter_chunked(self, _):
        for offset in range(0, len(self.raw), 128):
            yield self.raw[offset:offset + 128]


class FakeSession:
    def __init__(self, response):
        self.response = response
        self.requests = []
        self._retry_connection = True
        self.closed = False
        self.ws = FakeWS()

    def request(self, method, url, **kwargs):
        self.requests.append((method, url, kwargs))
        return self.response

    async def close(self):
        self.closed = True

    async def ws_connect(self, url, **kwargs):
        self.ws_url, self.ws_kwargs = url, kwargs
        return self.ws


class DemoTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.broker = demo.DemoBroker("TESTKEY12345678", "TESTSECRET12345678", "BTCUSDT")
        self.addAsyncCleanup(self.broker.close)

    async def ready(self):
        with patch.object(self.broker, "_rest", AsyncMock(return_value=exchange_info())):
            await self.broker.instrument()
        self.broker.snapshot = AsyncMock(return_value=Snapshot(D("100"), D("0"), ()))
        self.broker._order_bucket.take = AsyncMock()
        ws = FakeWS()
        self.broker._ws = ws
        self.broker._reader_task = asyncio.create_task(self.broker._reader())
        return ws

    async def sent(self, ws, count=1):
        for _ in range(1000):
            if len(ws.sent) >= count:
                return
            await asyncio.sleep(0)
        self.fail("Fake-Anfrage wurde nicht gesendet")

    async def test_websocket_multiplex_single_reader_and_signed_native_types(self):
        ws = await self.ready()
        first = asyncio.create_task(self.broker.lookup("lookup-1"))
        second = asyncio.create_task(self.broker.lookup("lookup-2"))
        await self.sent(ws, 2)
        self.assertEqual([r["id"] for r in ws.sent], ["request-000000000001", "request-000000000002"])
        params = dict(ws.sent[0]["params"])
        signature = params.pop("signature")
        payload = "&".join(f"{key}={params[key]}" for key in sorted(params))
        expected = hmac.new(b"TESTSECRET12345678", payload.encode(), hashlib.sha256).hexdigest()
        self.assertEqual(signature, expected)
        self.assertIs(type(params["timestamp"]), int)
        self.assertIs(type(params["recvWindow"]), int)
        ws.answer(1, state("lookup-2", "FILLED", "0.006"))
        ws.answer(0, state("lookup-1"))
        self.assertEqual((await second).executed, D("0.006"))
        self.assertEqual((await first).client_id, "lookup-1")
        self.assertEqual(self.broker._pending, {})

    async def test_place_ioc_fok_gtx_decimal_strings_and_no_implicit_rounding(self):
        ws = await self.ready()
        for index, tif in enumerate(("IOC", "FOK", "GTX")):
            task = asyncio.create_task(self.broker.place(order(f"order-{index}", tif=tif)))
            await self.sent(ws, index + 1)
            request = ws.sent[index]
            self.assertEqual(request["method"], "order.place")
            self.assertEqual(request["params"]["quantity"], "0.006")
            self.assertEqual(request["params"]["price"], "50000.1")
            self.assertEqual(request["params"]["reduceOnly"], "false")
            self.assertEqual(request["params"]["timeInForce"], tif)
            ws.answer(index, state(f"order-{index}"))
            self.assertEqual((await task).status, "NEW")

    async def test_timeout_never_resends_or_falls_back_and_repeated_id_is_unknown(self):
        ws = await self.ready()
        self.broker._rest = AsyncMock()
        with patch.object(demo, "REQUEST_TIMEOUT", 0.01):
            with self.assertRaises(BrokerUnknown):
                await self.broker.place(order())
        with self.assertRaises(BrokerUnknown):
            await self.broker.place(order())
        self.assertEqual(len(ws.sent), 1)
        self.broker._rest.assert_not_awaited()
        self.assertEqual(self.broker._pending, {})

    async def test_disconnect_pending_unknown_then_read_reconciles_without_resend(self):
        ws = await self.ready()
        task = asyncio.create_task(self.broker.place(order()))
        await self.sent(ws)
        ws.queue.put_nowait(None)
        with self.assertRaises(BrokerUnknown):
            await task
        self.broker._rest = AsyncMock(return_value=state(status="FILLED", executed="0.006"))
        result = await self.broker.lookup("client-1")
        self.assertEqual(result.executed, D("0.006"))
        self.assertEqual(self.broker._rest.call_args.args[:2], ("GET", "/fapi/v1/order"))
        self.assertEqual(len(ws.sent), 1)

    async def test_explicit_rejection_duplicate_and_server_errors_classified(self):
        for status_code, error, exception in (
            (400, {"code": -1102, "msg": "Bad parameter SECRET"}, BrokerRejected),
            (400, {"code": -2010, "msg": "Duplicate order sent."}, BrokerUnknown),
            (400, {"code": -4116, "msg": "duplicate"}, BrokerUnknown),
            (503, {"code": -1000, "msg": "SECRET URL"}, BrokerUnknown),
            (400, {"code": -1007, "msg": "Timeout"}, BrokerUnknown),
            (400, {"code": -2011, "msg": "Unknown order"}, BrokerUnknown),
        ):
            with self.subTest(status=status_code, error=error["code"]):
                with self.assertRaises(exception) as raised:
                    self.broker._provider_error(status_code, {"error": error})
                self.assertNotIn("SECRET", str(raised.exception))

    async def test_lookup_not_found_none_but_cancel_not_found_unknown(self):
        self.assertIsNone(self.broker._provider_error(400, {"code": -2013}, missing_ok=True))
        with self.assertRaises(BrokerRejected):
            self.broker._provider_error(400, {"code": -2013})
        with self.assertRaises(BrokerUnknown):
            self.broker._provider_error(400, {"code": -2011})

    async def test_rest_signature_and_fixed_host_no_redirect(self):
        session = FakeSession(FakeResponse(state()))
        self.broker._session = session
        await self.broker.lookup("client-1")
        method, url, options = session.requests[0]
        self.assertEqual(method, "GET")
        self.assertEqual(urlsplit(str(url)).netloc, "testnet.binancefuture.com")
        self.assertFalse(options["allow_redirects"])
        self.assertEqual(options["headers"], {"X-MBX-APIKEY": "TESTKEY12345678"})
        payload, signature = urlsplit(str(url)).query.rsplit("&signature=", 1)
        self.assertEqual(signature, hmac.new(b"TESTSECRET12345678", payload.encode(), hashlib.sha256).hexdigest())
        self.assertEqual(parse_qs(payload)["origClientOrderId"], ["client-1"])
        session.response = FakeResponse({}, 302, {"Location": "https://fapi.binance.com"})
        with self.assertRaises(BrokerRejected):
            await self.broker.lookup("client-2")
        self.assertEqual(len(session.requests), 2)

    async def test_signed_rest_client_id_escape_survives_aiohttp_url_normalization(self):
        self.broker._session = FakeSession(FakeResponse(state("abc:1/2")))
        await self.broker.lookup("abc:1/2")
        # aiohttp übergibt die URL an YARL. Bereits als encoded markierte URLs
        # behalten ihre signierten Bytes; Strings würden %3A/%2F normalisieren.
        wire_query = URL(self.broker._session.requests[0][1]).raw_query_string
        payload, signature = wire_query.rsplit("&signature=", 1)
        self.assertIn("origClientOrderId=abc%3A1%2F2", payload)
        self.assertEqual(signature, hmac.new(b"TESTSECRET12345678", payload.encode(), hashlib.sha256).hexdigest())

    async def test_rest_route_allowlist_never_changes_account_settings(self):
        for method, path in (("POST", "/fapi/v1/leverage"), ("POST", "/fapi/v1/marginType"),
                             ("POST", "/fapi/v1/positionSide/dual"), ("GET", "https://fapi.binance.com")):
            with self.assertRaises(BrokerRejected):
                await self.broker._rest(method, path)

    async def test_rate_limit_rest_blocks_ws_and_emergency_no_bypass(self):
        ws = await self.ready()
        self.broker.snapshot.return_value = Snapshot(D("100"), D("0.006"), ())
        self.broker._session = FakeSession(FakeResponse({"code": -1003}, 429, {"Retry-After": "120"}))
        with self.assertRaises(BrokerUnknown):
            await self.broker._rest("GET", "/fapi/v1/order")
        self.assertGreater(self.broker._cooldown_until - time.monotonic(), 119)
        with self.assertRaises(BrokerUnknown):
            await self.broker.lookup("client-1")
        with self.assertRaises(BrokerUnknown):
            await self.broker.place(order(limit=None, tif=None, reduce_only=True, side="SELL"))
        self.assertEqual(ws.sent, [])
        self.assertEqual(len(self.broker._session.requests), 1)

    async def test_websocket_418_cooldown_blocks_rest_recovery(self):
        ws = await self.ready()
        task = asyncio.create_task(self.broker.lookup("client-1"))
        await self.sent(ws)
        ws.queue.put_nowait({"id": ws.sent[0]["id"], "status": 418,
                            "error": {"code": -1003, "retryAfter": int((time.time() + 180) * 1000)}})
        with self.assertRaises(BrokerUnknown):
            await task
        self.assertGreater(self.broker._cooldown_until - time.monotonic(), 179)
        self.broker._session = FakeSession(FakeResponse(state()))
        with self.assertRaises(BrokerUnknown):
            await self.broker._rest("GET", "/fapi/v1/order", recovery=True)
        self.assertEqual(self.broker._session.requests, [])

    async def test_snapshot_exact_usdt_equity_and_global_standard_and_algo_orders(self):
        values = account_responses()
        values["/fapi/v1/openOrders"] = [dict(state(), positionSide="BOTH")]
        rest = AsyncMock(side_effect=lambda method, path, **kwargs: values[path])
        self.broker._rest = rest
        snapshot = await self.broker.snapshot()
        self.assertEqual(snapshot, Snapshot(D("100.25"), D("0.006"), ("client-1",)))
        self.assertEqual(len(rest.await_args_list), 5)
        for call in rest.await_args_list:
            self.assertEqual(len(call.args), 2)  # Kein Symbolfilter: Fremdaufträge sichtbar.

    async def test_account_fail_closed_foreign_positions_orders_algo_modes_collateral(self):
        cases = []
        for key, field, value in (("/fapi/v1/positionSide/dual", "dualSidePosition", True),
                                  ("/fapi/v1/positionSide/dual", "dualSidePosition", "false"),
                                  ("/fapi/v1/multiAssetsMargin", "multiAssetsMargin", True)):
            data = account_responses()
            data[key][field] = value
            cases.append(data)
        data = account_responses()
        data["/fapi/v2/account"]["positions"][0]["isolated"] = False
        cases.append(data)
        data = account_responses()
        data["/fapi/v2/account"]["positions"].append({"symbol": "ETHUSDT", "positionAmt": "-0.1"})
        cases.append(data)
        data = account_responses()
        data["/fapi/v1/openOrders"] = [dict(state(), symbol="ETHUSDT", positionSide="BOTH")]
        cases.append(data)
        data = account_responses()
        data["/fapi/v1/openAlgoOrders"] = [{"symbol": "BTCUSDT", "algoId": 1}]
        cases.append(data)
        data = account_responses()
        data["/fapi/v2/account"]["assets"].append({"asset": "USDC", "walletBalance": "1"})
        cases.append(data)
        for data in cases:
            with self.subTest(data=data):
                self.broker._rest = AsyncMock(side_effect=lambda method, path, **kwargs: data[path])
                with self.assertRaises(BrokerRejected):
                    await self.broker.snapshot()

    async def test_malformed_account_no_permission(self):
        values = account_responses()
        values["/fapi/v2/account"]["canTrade"] = "true"
        self.broker._rest = AsyncMock(side_effect=lambda method, path, **kwargs: values[path])
        with self.assertRaises(BrokerUnknown):
            await self.broker.snapshot()

    async def test_negative_equity_reaches_circuit_and_broad_checks_expire(self):
        values = account_responses()
        values["/fapi/v2/account"]["assets"][0]["marginBalance"] = "-0.25"
        self.broker._rest = AsyncMock(side_effect=lambda method, path, *args, **kwargs: values[path])
        self.assertEqual((await self.broker.snapshot()).equity, D("-0.25"))
        self.broker._rest.reset_mock()
        await self.broker.snapshot()
        calls = self.broker._rest.await_args_list
        self.assertEqual(len(calls), 3)
        self.assertEqual(calls[1].args[2], {"symbol": "BTCUSDT"})
        self.assertEqual(calls[2].args[2], {"symbol": "BTCUSDT"})
        self.broker._scope_valid_until = 0
        self.broker._rest.reset_mock()
        await self.broker.snapshot()
        self.assertEqual(self.broker._rest.await_count, 5)

    async def test_entry_existing_position_or_order_is_rejected_before_send(self):
        ws = await self.ready()
        for snapshot in (Snapshot(D("100"), D("0.001"), ()), Snapshot(D("100"), D("0"), ("other",))):
            self.broker.snapshot.return_value = snapshot
            with self.assertRaises(BrokerRejected):
                await self.broker.place(order())
        self.assertEqual(ws.sent, [])

    async def test_reconnect_only_after_old_unknown_id_was_found_no_order_resend(self):
        ws = await self.ready()
        task = asyncio.create_task(self.broker.place(order()))
        await self.sent(ws)
        ws.queue.put_nowait(None)
        with self.assertRaises(BrokerUnknown):
            await task
        session = FakeSession(FakeResponse(state(status="EXPIRED")))
        self.broker._session = session
        with self.assertRaises(BrokerRejected):
            await self.broker.place(order("new-id"))
        self.assertFalse(hasattr(session, "ws_url"))
        self.assertEqual((await self.broker.lookup("client-1")).status, "EXPIRED")
        new_task = asyncio.create_task(self.broker.place(order("new-id")))
        await self.sent(session.ws)
        session.ws.answer(0, state("new-id"))
        self.assertEqual((await new_task).client_id, "new-id")
        self.assertEqual(len(ws.sent), 1)
        self.assertEqual(len(session.ws.sent), 1)

    async def test_reconnect_failure_is_definite_unsent_rejection(self):
        ws = await self.ready()
        ws.queue.put_nowait(None)
        await self.broker._reader_task
        session = FakeSession(FakeResponse({}))
        session.ws_connect = AsyncMock(side_effect=RuntimeError("SECRET URL"))
        self.broker._session = session
        with self.assertRaises(BrokerRejected) as raised:
            await self.broker.place(order())
        self.assertNotIn("SECRET", str(raised.exception))
        self.assertNotIn("client-1", self.broker._sent_ids)
        self.assertEqual(session.requests, [])

    async def test_instrument_decimal_filters_and_invalid_market(self):
        data = exchange_info()
        self.broker._rest = AsyncMock(return_value=data)
        instrument = await self.broker.instrument()
        self.assertEqual(instrument.step_size, D("0.001"))
        self.assertEqual(self.broker._filters["market_step"], D("0.002"))
        await self.broker.instrument()
        self.broker._rest.assert_awaited_once()
        other = demo.DemoBroker("TESTKEY12345678", "TESTSECRET12345678", "BTCUSDT")
        data["symbols"][0]["marginAsset"] = "USDC"
        other._rest = AsyncMock(return_value=data)
        with self.assertRaises(BrokerRejected):
            await other.instrument()

    async def test_invalid_orders_emit_no_mutation(self):
        ws = await self.ready()
        invalid = [order(quantity=D("11")), order(quantity=D("0.0001")),
                   order(limit=D("50000.11")), order(tif="GTC"), order(quantity=D("NaN")),
                   order(limit=None, tif=None), order(side="SELL", limit=None, tif="IOC", reduce_only=True),
                   order(side="SELL", quantity=D("0.003"), limit=None, tif=None, reduce_only=True),
                   order(side="BUY", limit=None, tif=None, reduce_only=True),
                   order(side="SELL", quantity=D("0.008"), limit=None, tif=None, reduce_only=True)]
        for item in invalid:
            with self.subTest(item=item):
                with self.assertRaises(BrokerRejected):
                    await self.broker.place(item)
        self.assertEqual(ws.sent, [])

    async def test_dead_ws_reduce_only_market_rest_allowed_but_limit_entry_blocked(self):
        ws = await self.ready()
        ws.queue.put_nowait(None)
        await self.broker._reader_task
        self.broker._rest = AsyncMock(return_value=state("exit-1", "FILLED", "0.006"))
        with self.assertRaises(BrokerRejected):
            await self.broker.place(order())
        self.broker.snapshot.return_value = Snapshot(D("100"), D("0.006"), ())
        result = await self.broker.place(order("exit-1", side="SELL", limit=None, tif=None, reduce_only=True))
        self.assertEqual(result.status, "FILLED")
        call = self.broker._rest.await_args
        self.assertEqual(call.args[:2], ("POST", "/fapi/v1/order"))
        self.assertEqual(call.args[2]["reduceOnly"], "true")
        self.assertEqual(call.args[2]["type"], "MARKET")
        self.assertNotIn("timeInForce", call.args[2])
        self.assertEqual(ws.sent, [])

    async def test_cancel_dead_ws_rest_only_requested_id(self):
        await self.ready()
        self.broker.snapshot.return_value = Snapshot(D("100"), D("0"), ("client-1",))
        self.broker._ws.closed = True
        self.broker._rest = AsyncMock(return_value=state(status="CANCELED"))
        result = await self.broker.cancel("client-1")
        self.assertEqual(result.status, "CANCELED")
        self.assertEqual(self.broker._rest.await_args.args,
                         ("DELETE", "/fapi/v1/order", {"symbol": "BTCUSDT", "origClientOrderId": "client-1"}))
        self.broker.snapshot.assert_awaited_once()

    async def test_cancel_timeout_does_not_fall_back(self):
        ws = await self.ready()
        self.broker.snapshot.return_value = Snapshot(D("100"), D("0"), ("client-1",))
        self.broker._rest = AsyncMock()
        with patch.object(demo, "REQUEST_TIMEOUT", 0.01):
            with self.assertRaises(BrokerUnknown):
                await self.broker.cancel("client-1")
        self.assertEqual(ws.sent[0]["method"], "order.cancel")
        self.broker._rest.assert_not_awaited()

    async def test_invalid_response_is_unknown_no_fake_fill(self):
        cases = [dict(state(), symbol="ETHUSDT"), dict(state(), clientOrderId="other"),
                 dict(state(), executedQty="NaN"), dict(state(), executedQty="1"),
                 dict(state(), status="UNKNOWN"), {}]
        for data in cases:
            with self.subTest(data=data):
                with self.assertRaises(BrokerUnknown):
                    self.broker._state(data, "client-1", quantity=D("0.006"))

    async def test_rest_body_and_raw_transport_exception_are_bounded_and_sanitized(self):
        self.broker._session = FakeSession(FakeResponse({}, raw=b"x" * (demo.MAX_BODY + 1)))
        with self.assertRaises(BrokerUnknown):
            await self.broker.lookup("client-1")
        self.broker._session.request = lambda *a, **kw: (_ for _ in ()).throw(RuntimeError("SECRET SIGNED URL"))
        with self.assertRaises(BrokerUnknown) as raised:
            await self.broker.lookup("client-1")
        self.assertNotIn("SECRET", str(raised.exception))

    async def test_context_disables_proxy_redirect_and_automatic_transport_retry(self):
        session = FakeSession(FakeResponse({}))
        with (patch.object(demo.aiohttp, "ClientSession", return_value=session) as create,
             patch.object(self.broker, "instrument", AsyncMock()),
             patch.object(self.broker, "snapshot", AsyncMock())):
            async with self.broker:
                self.assertFalse(session._retry_connection)
                self.assertFalse(create.call_args.kwargs["trust_env"])
                self.assertEqual(session.ws_url, demo.WS_URL)
                callback = create.call_args.kwargs["trace_configs"][0].on_request_redirect[0]
                with self.assertRaises(BrokerRejected):
                    await callback(None, None, None)
        self.assertTrue(session.closed)

    async def test_context_failed_preflight_never_connects_websocket(self):
        session = FakeSession(FakeResponse({}))
        with (patch.object(demo.aiohttp, "ClientSession", return_value=session),
             patch.object(self.broker, "instrument", AsyncMock()),
             patch.object(self.broker, "snapshot", AsyncMock(side_effect=BrokerRejected("Fremdposition")))):
            with self.assertRaises(BrokerRejected):
                await self.broker.__aenter__()
        self.assertTrue(session.closed)
        self.assertFalse(hasattr(session, "ws_url"))

    async def test_bucket_reserves_recovery_tokens_and_has_bounded_wait(self):
        bucket = demo._Bucket(1, 8, 2)
        await bucket.take(6)
        with patch.object(demo, "REQUEST_TIMEOUT", 0.001):
            with self.assertRaises(BrokerUnknown):
                await bucket.take(1)
        await bucket.take(1, recovery=True)
        self.assertLess(bucket.tokens, 1.1)

    async def test_constructor_no_host_override_or_secret_environment_fallback(self):
        with self.assertRaises(TypeError):
            demo.DemoBroker("TESTKEY12345678", "TESTSECRET12345678", "BTCUSDT", host="https://fapi.binance.com")
        for key, secret in (("", ""), (None, None), ("line\nbreak", "TESTSECRET12345678")):
            with self.assertRaises(BrokerRejected):
                demo.DemoBroker(key, secret, "BTCUSDT")


if __name__ == "__main__":
    unittest.main()
