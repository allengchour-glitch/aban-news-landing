"""Isolierter USD-M-Testnetzadapter; keine Produktionsadresse und kein Key-Fallback.

WS: https://developers.binance.com/docs/derivatives/usds-margined-futures/websocket-api-general-info
REST: https://developers.binance.com/docs/derivatives/usds-margined-futures/general-info

Die aktuelle WS-Dokumentation nennt testnet.binancefuture.com, die REST-
Dokumentation inzwischen demo-fapi.binance.com. Beide Umgebungen werden hier
ausdrücklich NICHT gemischt: REST bleibt auf demselben Testnetzhost wie WS.
Dessen REST-Kompatibilität und neue Demo-Keys wurden nicht online geprüft.
Fehlt eine benötigte Route, bricht der Adapter ab; es gibt keinen Host-Fallback.

Accountprüfungen kosten zusätzliche REST-Latenz. Dies ist kein HFT-Adapter.
Kontomodi und kontoweite Fremdaufträge werden spätestens alle 30 s geprüft;
Positionen und Aufträge des Symbols vor jeder Mutation. Für den Zeitraum
zwischen Vollprüfungen ist exklusiver Zugriff auf das Testkonto erforderlich.
Snapshots sind mehrere Abfragen, keine atomare Garantie gegen fremde Akteure.
Ein ausschließlich hierfür verwendetes Testkonto ist deshalb Voraussetzung.
"""
from __future__ import annotations

import asyncio
from collections.abc import Callable
from contextlib import suppress
from decimal import Decimal, InvalidOperation
from email.utils import parsedate_to_datetime
import hashlib
import hmac
import itertools
import json
import math
import re
import time
from urllib.parse import urlencode

import aiohttp
from yarl import URL

from .orders import OPEN, TERMINAL, BrokerRejected, BrokerUnknown, Order, OrderState, Snapshot
from .risk import Instrument

REST_BASE = "https://testnet.binancefuture.com"
WS_URL = "wss://testnet.binancefuture.com/ws-fapi/v1"
REQUEST_TIMEOUT = 10.0
MAX_BODY = 1024 * 1024
_ID = re.compile(r"[.A-Za-z0-9_:/-]{1,36}\Z")
_SYMBOL = re.compile(r"[A-Z0-9]{3,24}\Z")
_REST_WEIGHTS = {
    ("GET", "/fapi/v1/exchangeInfo"): 1,
    ("GET", "/fapi/v1/positionSide/dual"): 30,
    ("GET", "/fapi/v1/multiAssetsMargin"): 30,
    ("GET", "/fapi/v2/account"): 5,
    ("GET", "/fapi/v1/openOrders"): 40,
    ("GET", "/fapi/v1/openAlgoOrders"): 40,
    ("GET", "/fapi/v1/order"): 1,
    ("DELETE", "/fapi/v1/order"): 1,
    ("POST", "/fapi/v1/order"): 1,
}


def _number(value, *, positive=False, signed=False):
    if not isinstance(value, str) or len(value) > 100:
        raise BrokerUnknown("Ungültige numerische Testnetzantwort.")
    try:
        result = Decimal(value)
        if not result.is_finite() or result.adjusted() > 30 or result.as_tuple().exponent < -30:
            raise InvalidOperation
        if positive and result <= 0 or not signed and result < 0:
            raise InvalidOperation
        return result
    except (InvalidOperation, ValueError):
        raise BrokerUnknown("Ungültige numerische Testnetzantwort.") from None


def _client_id(value):
    if not isinstance(value, str) or _ID.fullmatch(value) is None:
        raise BrokerRejected("Ungültige Client-Order-ID.")
    return value


class _Bucket:
    """Begrenztes Warten; normale Arbeit lässt Reserve für Abgleich/Schließen."""

    def __init__(self, rate, capacity, reserve):
        self.rate, self.capacity, self.reserve = rate, capacity, reserve
        self.tokens = float(capacity)
        self.updated = time.monotonic()
        self.lock = asyncio.Lock()

    async def take(self, cost, *, recovery=False):
        deadline = time.monotonic() + REQUEST_TIMEOUT
        while True:
            async with self.lock:
                now = time.monotonic()
                self.tokens = min(self.capacity, self.tokens + (now - self.updated) * self.rate)
                self.updated = now
                needed = cost + (0 if recovery else self.reserve)
                if self.tokens >= needed:
                    self.tokens -= cost
                    return
                delay = (needed - self.tokens) / self.rate
            if time.monotonic() + delay > deadline:
                raise BrokerUnknown("Lokales Anfragelimit erreicht; zuerst Zustand abgleichen.")
            await asyncio.sleep(delay)


class DemoBroker:
    """Nur explizite Testnetz-Zugangsdaten; keine Umgebungsvariablen werden gelesen."""

    def __init__(self, api_key: str, api_secret: str, symbol: str):
        if (not isinstance(api_key, str) or not re.fullmatch(r"[A-Za-z0-9]{8,256}", api_key)
                or not isinstance(api_secret, str) or not re.fullmatch(r"[A-Za-z0-9]{8,256}", api_secret)
                or not isinstance(symbol, str) or _SYMBOL.fullmatch(symbol) is None):
            raise BrokerRejected("Explizite gültige Testnetz-Zugangsdaten und Symbol erforderlich.")
        self._key, self._secret, self.symbol = api_key, api_secret.encode(), symbol
        self._session = self._ws = self._reader_task = None
        self._pending = {}
        self._ids = itertools.count(1)
        self._sent_ids = set()
        self._unresolved_ids = set()
        self._send_lock = asyncio.Lock()
        self._mutation_lock = asyncio.Lock()
        self._rest_bucket = _Bucket(30, 400, 80)
        self._order_bucket = _Bucket(1, 8, 2)
        self._ws_bucket = _Bucket(10, 20, 5)
        self._cooldown_until = 0.0
        self._instrument = None
        self._filters = None
        self._scope_valid_until = 0.0

    async def __aenter__(self):
        if self._session is not None:
            raise BrokerRejected("Adapter ist bereits geöffnet.")
        trace = aiohttp.TraceConfig()

        async def reject_redirect(*_):
            raise BrokerRejected("Weiterleitung des festen Testnetzhosts abgewiesen.")

        trace.on_request_redirect.append(reject_redirect)
        self._session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT), trust_env=False,
            cookie_jar=aiohttp.DummyCookieJar(), trace_configs=[trace],
        )
        # aiohttp wiederholt sonst z.B. DELETE bei abgerissenen Keepalive-Verbindungen.
        # Ohne diese explizit abschaltbare Transportfunktion bleibt der Adapter zu.
        if not hasattr(self._session, "_retry_connection"):
            await self.close()
            raise BrokerRejected("aiohttp ohne abschaltbare Transportwiederholung nicht unterstützt.")
        self._session._retry_connection = False
        try:
            await self.instrument()
            await self.snapshot()
            await self._connect_ws()
            return self
        except (BrokerUnknown, BrokerRejected):
            await self.close()
            raise
        except asyncio.CancelledError:
            await self.close()
            raise
        except Exception:
            await self.close()
            raise BrokerUnknown("Testnetzverbindung nicht bestätigt; keine Orderfreigabe.") from None

    async def __aexit__(self, *_):
        await self.close()

    async def close(self):
        self._fail_pending()
        if self._reader_task is not None:
            self._reader_task.cancel()
            with suppress(asyncio.CancelledError):
                await self._reader_task
            self._reader_task = None
        if self._ws is not None:
            await self._ws.close()
            self._ws = None
        if self._session is not None:
            await self._session.close()
            self._session = None

    def _fail_pending(self):
        for future in tuple(self._pending.values()):
            if not future.done():
                future.set_exception(BrokerUnknown("Testnetzantwort fehlt; nicht erneut senden."))

    async def _connect_ws(self):
        if self._ws_alive():
            return
        if self._unresolved_ids:
            raise BrokerRejected("Ungeklärte Client-ID zuerst abgleichen; neuer Auftrag nicht gesendet.")
        if self._session is None:
            raise BrokerRejected("Testnetzadapter nicht geöffnet; Auftrag nicht gesendet.")
        self._check_cooldown()
        if self._reader_task is not None:
            self._reader_task.cancel()
            with suppress(asyncio.CancelledError):
                await self._reader_task
        if self._ws is not None:
            await self._ws.close()
        try:
            self._ws = await asyncio.wait_for(self._session.ws_connect(
                WS_URL, autoping=True, max_msg_size=MAX_BODY,
            ), REQUEST_TIMEOUT)
            self._reader_task = asyncio.create_task(self._reader(), name="futures-demo-reader")
        except asyncio.CancelledError:
            raise
        except Exception:
            raise BrokerRejected("Testnetz-WebSocket nicht erreichbar; Auftrag nicht gesendet.") from None

    def _check_cooldown(self):
        if time.monotonic() < self._cooldown_until:
            raise BrokerUnknown("Testnetz-Drosselung aktiv; auch Schließaufträge warten.")

    def _cooldown(self, value=None, minimum: float = 60.0):
        seconds = minimum
        try:
            if type(value) in (float, int):
                seconds = max(seconds, value / 1000 - time.time())
            elif isinstance(value, str):
                try:
                    seconds = max(seconds, float(value))
                except ValueError:
                    seconds = max(seconds, parsedate_to_datetime(value).timestamp() - time.time())
        except (ValueError, TypeError, OverflowError):
            pass
        if not math.isfinite(seconds):
            seconds = minimum
        self._cooldown_until = max(self._cooldown_until, time.monotonic() + seconds)

    def _sign_ws(self, params):
        values = dict(params, apiKey=self._key, timestamp=int(time.time() * 1000), recvWindow=5000)
        payload = "&".join(f"{key}={values[key]}" for key in sorted(values))
        values["signature"] = hmac.new(self._secret, payload.encode(), hashlib.sha256).hexdigest()
        return values

    @staticmethod
    def _provider_error(status, data, *, missing_ok=False):
        error = data.get("error", data) if isinstance(data, dict) else {}
        code = error.get("code") if isinstance(error, dict) else None
        if missing_ok and code == -2013:
            return None
        # Duplicate-ID kann eine zuvor angenommene Order betreffen.
        message = error.get("msg", "") if isinstance(error, dict) else ""
        ambiguous = (code in (-1006, -1007, -2011, -4111, -4116)
                     or isinstance(message, str) and "duplicate" in message.lower())
        if status >= 500 or status in (418, 429) or ambiguous:
            raise BrokerUnknown("Testnetz-Ausführung unklar; per Client-ID abgleichen.")
        raise BrokerRejected(f"Testnetzanfrage abgewiesen (Code {code if type(code) is int else status}).")

    async def _rest(self, method, path, params=None, *, recovery=False, missing_ok=False):
        if (method, path) not in _REST_WEIGHTS:
            raise BrokerRejected("Testnetzroute nicht freigegeben.")
        if self._session is None:
            raise BrokerUnknown("Testnetzadapter ist nicht geöffnet.")
        self._check_cooldown()
        cost = _REST_WEIGHTS[method, path]
        if path in ("/fapi/v1/openOrders", "/fapi/v1/openAlgoOrders") and params and params.get("symbol"):
            cost = 1
        await self._rest_bucket.take(cost, recovery=recovery)
        self._check_cooldown()
        values = dict(params or {})
        headers = {}
        if path != "/fapi/v1/exchangeInfo":
            values.update(timestamp=int(time.time() * 1000), recvWindow=5000)
            headers["X-MBX-APIKEY"] = self._key
        query = urlencode(sorted(values.items()))
        if headers:
            query += "&signature=" + hmac.new(self._secret, query.encode(), hashlib.sha256).hexdigest()
        try:
            url = URL(REST_BASE + path + "?" + query, encoded=True)
            async with self._session.request(method, url,
                                             headers=headers, allow_redirects=False) as response:
                if response.status in (418, 429):
                    self._cooldown(response.headers.get("Retry-After"), 300.0 if response.status == 418 else 60.0)
                if 300 <= response.status < 400:
                    raise BrokerRejected("Weiterleitung des festen Testnetzhosts abgewiesen.")
                body = bytearray()
                async for chunk in response.content.iter_chunked(65536):
                    body.extend(chunk)
                    if len(body) > MAX_BODY:
                        raise BrokerUnknown("Testnetzantwort überschreitet Größenlimit.")
                data = json.loads(body)
                if not 200 <= response.status < 300:
                    return self._provider_error(response.status, data, missing_ok=missing_ok)
                if isinstance(data, dict) and type(data.get("code")) is int and data["code"] < 0:
                    return self._provider_error(400, data, missing_ok=missing_ok)
                return data
        except (BrokerUnknown, BrokerRejected):
            raise
        except asyncio.CancelledError:
            raise
        except Exception:
            raise BrokerUnknown("Testnetz-REST-Antwort fehlt; keine automatische Wiederholung.") from None

    def _ws_alive(self):
        return (self._ws is not None and not self._ws.closed and self._reader_task is not None
                and not self._reader_task.done())

    async def _reader(self):
        try:
            async for message in self._ws:
                if message.type != aiohttp.WSMsgType.TEXT:
                    if message.type in (aiohttp.WSMsgType.ERROR, aiohttp.WSMsgType.CLOSED):
                        break
                    continue
                if len(message.data.encode()) > MAX_BODY:
                    break
                data = json.loads(message.data)
                if not isinstance(data, dict) or type(data.get("status")) is not int:
                    break
                if data["status"] in (418, 429):
                    detail = data.get("error", {})
                    self._cooldown(detail.get("retryAfter") if isinstance(detail, dict) else None,
                                   300.0 if data["status"] == 418 else 60.0)
                future = self._pending.get(data.get("id"))
                if future is not None and not future.done():
                    future.set_result(data)
        except asyncio.CancelledError:
            raise
        except Exception:
            pass  # Keine Rohfehler mit signierten Parametern ausgeben.
        finally:
            self._fail_pending()

    async def _request(self, method, params, *, missing_ok=False, before_send=None):
        self._check_cooldown()
        await self._ws_bucket.take(1, recovery=method != "order.place" or params.get("reduceOnly") == "true")
        self._check_cooldown()
        if not self._ws_alive() or len(self._pending) >= 32:
            raise BrokerUnknown("Testnetz-WebSocket nicht bereit; Zustand zuerst abgleichen.")
        request_id = f"request-{next(self._ids):012d}"
        future = asyncio.get_running_loop().create_future()
        self._pending[request_id] = future
        try:
            async with asyncio.timeout(REQUEST_TIMEOUT):
                async with self._send_lock:
                    self._check_cooldown()
                    if before_send is not None and not before_send():
                        raise BrokerRejected("Futures-Kurs vor Orderversand veraltet.")
                    await self._ws.send_json({"id": request_id, "method": method,
                                              "params": self._sign_ws(params)})
                data = await future
            if not 200 <= data["status"] < 300:
                return self._provider_error(data["status"], data, missing_ok=missing_ok)
            if "result" not in data:
                raise BrokerUnknown("Unvollständige Testnetzantwort; Zustand abgleichen.")
            return data["result"]
        except (BrokerUnknown, BrokerRejected):
            raise
        except asyncio.CancelledError:
            raise
        except Exception:
            raise BrokerUnknown("Testnetz-Orderantwort fehlt; nicht erneut senden.") from None
        finally:
            self._pending.pop(request_id, None)
            if not future.done():
                future.cancel()
            elif not future.cancelled():
                future.exception()

    async def instrument(self) -> Instrument:
        if self._instrument is not None:
            return self._instrument
        data = await self._rest("GET", "/fapi/v1/exchangeInfo")
        try:
            symbols = [item for item in data["symbols"] if item["symbol"] == self.symbol]
            if len(symbols) != 1:
                raise ValueError
            item = symbols[0]
            if (item["status"] != "TRADING" or item["contractType"] != "PERPETUAL"
                    or item["quoteAsset"] != "USDT" or item["marginAsset"] != "USDT"):
                raise ValueError
            filters = {entry["filterType"]: entry for entry in item["filters"]}
            if len(filters) != len(item["filters"]):
                raise ValueError
            price, lot, market = (filters[name] for name in ("PRICE_FILTER", "LOT_SIZE", "MARKET_LOT_SIZE"))
            instrument = Instrument(self.symbol, _number(price["tickSize"], positive=True),
                                    _number(lot["stepSize"], positive=True),
                                    _number(lot["minQty"], positive=True),
                                    _number(filters["MIN_NOTIONAL"]["notional"]))
            self._filters = {
                "limit_max": _number(lot["maxQty"], positive=True),
                "market_step": _number(market["stepSize"], positive=True),
                "market_min": _number(market["minQty"], positive=True),
                "market_max": _number(market["maxQty"], positive=True),
                "price_min": _number(price["minPrice"]), "price_max": _number(price["maxPrice"], positive=True),
            }
            if (instrument.min_qty > self._filters["limit_max"]
                    or self._filters["market_min"] > self._filters["market_max"]
                    or self._filters["price_min"] > self._filters["price_max"]):
                raise ValueError
            self._instrument = instrument
            return instrument
        except (KeyError, TypeError, ValueError):
            raise BrokerRejected("Testnetzinstrument oder Mengenfilter nicht unterstützt.") from None

    async def snapshot(self) -> Snapshot:
        broad = time.monotonic() >= self._scope_valid_until
        if broad:
            mode, assets_mode, account, orders, algo = await asyncio.gather(*(
                self._rest("GET", path, recovery=True) for path in (
                    "/fapi/v1/positionSide/dual", "/fapi/v1/multiAssetsMargin", "/fapi/v2/account",
                    "/fapi/v1/openOrders", "/fapi/v1/openAlgoOrders")))
        else:
            account, orders, algo = await asyncio.gather(
                self._rest("GET", "/fapi/v2/account", recovery=True),
                self._rest("GET", "/fapi/v1/openOrders", {"symbol": self.symbol}, recovery=True),
                self._rest("GET", "/fapi/v1/openAlgoOrders", {"symbol": self.symbol}, recovery=True))
        try:
            if broad and (mode.get("dualSidePosition") is not False or assets_mode.get("multiAssetsMargin") is not False):
                raise BrokerRejected("Dediziertes One-Way-Testkonto mit Single-Asset-Modus erforderlich.")
            if account.get("canTrade") is not True or not isinstance(orders, list) or not isinstance(algo, list):
                raise ValueError
            if algo:
                raise BrokerRejected("Bedingte Fremdaufträge vorhanden; Testkonto zuerst manuell bereinigen.")
            positions = account["positions"]
            own = []
            for row in positions:
                amount = _number(row["positionAmt"], signed=True)
                if row["symbol"] == self.symbol:
                    own.append(row)
                elif amount != 0:
                    raise BrokerRejected("Position eines anderen Symbols im Testkonto; keine Mutation.")
            if len(own) != 1 or own[0]["positionSide"] != "BOTH" or own[0]["isolated"] is not True:
                raise BrokerRejected("Konfiguriertes Testnetzsymbol muss One-Way und isoliert sein.")
            usdt = []
            for asset in account["assets"]:
                if asset["asset"] == "USDT":
                    usdt.append(asset)
                elif _number(asset["walletBalance"], signed=True) != 0:
                    raise BrokerRejected("Weitere Sicherheiten im Testkonto; nur USDT unterstützt.")
            if len(usdt) != 1:
                raise ValueError
            ids = []
            for row in orders:
                if row["symbol"] != self.symbol or row["positionSide"] != "BOTH":
                    raise BrokerRejected("Fremdauftrag im Testkonto; keine Mutation.")
                client_id = _client_id(row["clientOrderId"])
                if row["status"] not in OPEN or client_id in ids:
                    raise ValueError
                ids.append(client_id)
            result = Snapshot(_number(usdt[0]["marginBalance"], signed=True),
                              _number(own[0]["positionAmt"], signed=True), tuple(ids))
            if broad:
                self._scope_valid_until = time.monotonic() + 30
            return result
        except (KeyError, TypeError, ValueError, AttributeError):
            raise BrokerUnknown("Kontoprüfung unvollständig; keine Orderfreigabe.") from None

    def _state(self, data, client_id, *, quantity=None):
        try:
            if (data["symbol"] != self.symbol or data["clientOrderId"] != client_id
                    or data["status"] not in OPEN | TERMINAL):
                raise ValueError
            executed = _number(data["executedQty"])
            if "origQty" in data and executed > _number(data["origQty"]):
                raise ValueError
            if quantity is not None and executed > quantity:
                raise ValueError
            return OrderState(client_id, data["status"], executed)
        except (KeyError, TypeError, ValueError):
            raise BrokerUnknown("Orderantwort passt nicht zur Anfrage; Zustand abgleichen.") from None

    def _validate_order(self, order, snapshot):
        if (not isinstance(order, Order) or order.symbol != self.symbol or order.side not in ("BUY", "SELL")
                or type(order.reduce_only) is not bool or not isinstance(order.quantity, Decimal)
                or not order.quantity.is_finite() or order.quantity <= 0):
            raise BrokerRejected("Ungültiger Testnetzauftrag.")
        _client_id(order.client_id)
        instrument, filters = self._instrument, self._filters
        if instrument is None or filters is None:
            raise BrokerRejected("Instrumentprüfung fehlt.")
        market = order.limit is None
        if market:
            if not order.reduce_only or order.tif is not None:
                raise BrokerRejected("MARKET ist ausschließlich zum Reduce-only-Schließen freigegeben.")
            step, minimum, maximum = (filters[key] for key in ("market_step", "market_min", "market_max"))
        else:
            if (order.tif not in ("IOC", "FOK", "GTX") or not isinstance(order.limit, Decimal)
                    or not order.limit.is_finite() or not filters["price_min"] <= order.limit <= filters["price_max"]
                    or order.limit <= 0 or order.limit % instrument.tick_size != 0):
                raise BrokerRejected("Limitpreis oder IOC/FOK/GTX ungültig.")
            step, minimum, maximum = instrument.step_size, instrument.min_qty, filters["limit_max"]
            if not order.reduce_only and order.quantity * order.limit < instrument.min_notional:
                raise BrokerRejected("Testnetzauftrag unterschreitet Mindestnotional.")
        if order.quantity < minimum or order.quantity > maximum or order.quantity % step != 0:
            raise BrokerRejected("Menge verletzt LOT_SIZE bzw. MARKET_LOT_SIZE; manuell abgleichen.")
        if order.reduce_only and (snapshot.position == 0 or order.quantity > abs(snapshot.position)
                or order.side != ("SELL" if snapshot.position > 0 else "BUY")):
            raise BrokerRejected("Reduce-only-Auftrag passt nicht zur vorhandenen Position.")
        if not order.reduce_only and (snapshot.position != 0 or snapshot.open_orders):
            raise BrokerRejected("Neue Einstiege benötigen ein flaches Testkonto ohne offene Orders.")

    async def place(self, order: Order, *, before_send: Callable[[], bool] | None = None) -> OrderState:
        async with self._mutation_lock:
            if not isinstance(order, Order):
                raise BrokerRejected("Ungültiger Testnetzauftrag.")
            _client_id(order.client_id)
            if order.client_id in self._sent_ids:
                raise BrokerUnknown("Client-ID bereits gesendet; ausschließlich lookup verwenden.")
            await self.instrument()
            await self._order_bucket.take(1, recovery=order.reduce_only)
            account = await self.snapshot()
            self._validate_order(order, account)
            self._check_cooldown()
            params = {"symbol": self.symbol, "side": order.side, "positionSide": "BOTH",
                      "type": "MARKET" if order.limit is None else "LIMIT",
                      "quantity": format(order.quantity, "f"), "newClientOrderId": order.client_id,
                      "reduceOnly": "true" if order.reduce_only else "false", "newOrderRespType": "RESULT"}
            if order.limit is not None:
                params.update(price=format(order.limit, "f"), timeInForce=order.tif)
            ws_ready = self._ws_alive()
            if not ws_ready and (not order.reduce_only or order.limit is not None):
                await self._connect_ws()
                ws_ready = True
            if before_send is not None and not before_send():
                raise BrokerRejected("Futures-Kurs vor Orderversand veraltet.")
            self._sent_ids.add(order.client_id)
            self._unresolved_ids.add(order.client_id)
            try:
                if ws_ready:
                    gate = {"before_send": before_send} if before_send is not None else {}
                    result = await self._request("order.place", params, **gate)
                else:
                    result = await self._rest("POST", "/fapi/v1/order", params, recovery=True)
                result_state = self._state(result, order.client_id, quantity=order.quantity)
            except BrokerRejected:
                self._unresolved_ids.discard(order.client_id)
                raise
            self._unresolved_ids.discard(order.client_id)
            return result_state

    async def lookup(self, client_id: str) -> OrderState | None:
        """None bedeutet nicht gefunden, NICHT Beweis einer nie ausgeführten Order."""
        _client_id(client_id)
        params = {"symbol": self.symbol, "origClientOrderId": client_id}
        if self._ws_alive():
            result = await self._request("order.status", params, missing_ok=True)
        else:
            result = await self._rest("GET", "/fapi/v1/order", params, recovery=True, missing_ok=True)
        if result is None:
            return None
        result_state = self._state(result, client_id)
        self._unresolved_ids.discard(client_id)
        return result_state

    async def cancel(self, client_id: str) -> OrderState:
        _client_id(client_id)
        async with self._mutation_lock:
            account = await self.snapshot()
            if client_id not in account.open_orders:
                existing = await self.lookup(client_id)
                if existing is not None and existing.status in TERMINAL:
                    return existing
                raise BrokerRejected("Client-ID nicht als offener Auftrag bestätigt; kein Cancel gesendet.")
            params = {"symbol": self.symbol, "origClientOrderId": client_id}
            self._unresolved_ids.add(client_id)
            try:
                if self._ws_alive():
                    result = await self._request("order.cancel", params)
                else:
                    result = await self._rest("DELETE", "/fapi/v1/order", params, recovery=True)
                result_state = self._state(result, client_id)
            except BrokerRejected:
                self._unresolved_ids.discard(client_id)
                raise
            self._unresolved_ids.discard(client_id)
            return result_state
