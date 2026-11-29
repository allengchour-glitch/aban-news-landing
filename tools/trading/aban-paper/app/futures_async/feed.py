"""Öffentliche USD-M-Futures-Streams; keine Schlüssel, Konten oder Orders.

Quelle für getrennte Routen (geprüft 21.11.2026):
https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/ws-streams/public
https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/ws-streams/market
"""
from __future__ import annotations

import asyncio
from contextlib import AsyncExitStack
from dataclasses import dataclass
from decimal import Decimal
from email.utils import parsedate_to_datetime
import json
import math
import random
import re
import time
from typing import Awaitable, Callable

from websockets.asyncio.client import connect
from websockets.exceptions import ConnectionClosed, InvalidStatus

from .risk import Quote

# SETZUNGEN: begrenzte Nachrichten, Rückstau und maximal akzeptiertes Datenalter.
MAX_FRAME_BYTES = 16384
QUEUE_SIZE = 32
MAX_QUOTE_AGE_MS = 2000
MAX_CANDLE_AGE_MS = 5000
FUTURE_TOLERANCE_MS = 1000
MINUTE_MS = 60000


@dataclass(frozen=True)
class Candle:
    symbol: str
    open_ms: int
    close_ms: int
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal


class FeedUnavailable(RuntimeError):
    """Die feste öffentliche Quelle wurde abgewiesen; kein Ausweichendpunkt."""


class _Reconnect(RuntimeError):
    def __init__(self, message: str, retry_after: float = 0):
        self.retry_after = retry_after
        super().__init__(message)


class _ConsumerError(Exception):
    def __init__(self, error: Exception):
        self.error = error


class _InvalidFrame(ValueError):
    pass


class _PublicConnect(connect):
    def process_redirect(self, exc):
        # Ein fremder Host oder anderer Pfad darf den fest gewählten Feed nicht ersetzen.
        return exc


def stream_urls(symbol: str, *, testnet: bool = False) -> tuple[str, str]:
    if not isinstance(symbol, str) or not re.fullmatch(r'[A-Z0-9]{2,20}(?:USDT|USDC)', symbol):
        raise ValueError('Ungültiges USD-M-Symbol.')
    name = symbol.lower()
    if testnet:
        # Testnet-Basis aus der offiziellen USD-M-Dokumentation; keine Ausweichroute.
        return (f'wss://stream.binancefuture.com/ws/{name}@bookTicker',
                f'wss://stream.binancefuture.com/ws/{name}@kline_1m')
    return (f'wss://fstream.binance.com/public/ws/{name}@bookTicker',
            f'wss://fstream.binance.com/market/ws/{name}@kline_1m')


def _integer(value, *, minimum=0):
    if type(value) is not int or not minimum <= value <= 9223372036854775807:
        raise _InvalidFrame('Ungültige Ganzzahl im Kursstrom.')
    return value


def _decimal(value, *, zero=False):
    if not isinstance(value, str) or not re.fullmatch(r'(?:0|[1-9][0-9]{0,20})(?:\.[0-9]{1,18})?', value):
        raise _InvalidFrame('Ungültiger Dezimalwert im Kursstrom.')
    result = Decimal(value)
    if result < 0 or (not zero and result == 0):
        raise _InvalidFrame('Kurs oder Liquidität nicht bestätigt.')
    return result


def _decode(raw):
    if not isinstance(raw, (str, bytes)) or len(raw) > MAX_FRAME_BYTES:
        raise _InvalidFrame('Kursnachricht zu groß oder ungültig.')
    if isinstance(raw, str) and len(raw.encode('utf-8')) > MAX_FRAME_BYTES:
        raise _InvalidFrame('Kursnachricht zu groß.')
    try:
        value = json.loads(raw, parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
    except (ValueError, UnicodeError, RecursionError):
        raise _InvalidFrame('Kursnachricht nicht lesbar.') from None
    if not isinstance(value, dict):
        raise _InvalidFrame('Kursnachricht ist kein Objekt.')
    if value.get('e') == 'serverShutdown':
        raise _Reconnect('Anbieter kündigt eine neue Verbindung an.')
    return value


class StreamState:
    """Nur eine Session: keine Quote und keine Kerze über einen Reconnect retten."""
    def __init__(self, symbol: str, session_ms: int):
        stream_urls(symbol)
        self.symbol = symbol
        self.session_ms = _integer(session_ms, minimum=1)
        self.first_open_ms = ((session_ms + MINUTE_MS - 1) // MINUTE_MS) * MINUTE_MS
        self.quote_event = 0
        self.quote_update = -1
        self.candle_event = 0
        self.last_open_ms = None

    def _event(self, value, kind, wall_ms, received_at, monotonic_now, max_age):
        if value.get('e') != kind or value.get('s') != self.symbol:
            raise _InvalidFrame('Symbol oder Nachrichtentyp stimmt nicht überein.')
        if 'st' in value and (type(value['st']) is not int or value['st'] != 1):
            raise _InvalidFrame('Kein bestätigter USD-M-Markt.')
        event = _integer(value.get('E'), minimum=1)
        if not all(type(v) in (int, float) and math.isfinite(v) for v in (received_at, monotonic_now, wall_ms)):
            raise _InvalidFrame('Lokale Zeit nicht bestätigt.')
        if event < self.session_ms or event < wall_ms - max_age or event > wall_ms + FUTURE_TOLERANCE_MS:
            return None
        if not 0 <= monotonic_now - received_at <= max_age / 1000:
            return None
        return event

    def quote(self, raw, received_at, wall_ms, monotonic_now) -> Quote | None:
        value = _decode(raw)
        event = self._event(value, 'bookTicker', wall_ms, received_at, monotonic_now, MAX_QUOTE_AGE_MS)
        if event is None:
            return None
        update = _integer(value.get('u'))
        transaction = _integer(value.get('T'), minimum=1)
        if transaction > event or transaction < max(self.session_ms, wall_ms - MAX_QUOTE_AGE_MS):
            return None
        if event < self.quote_event or update <= self.quote_update:
            return None
        bid, ask = _decimal(value.get('b')), _decimal(value.get('a'))
        bid_qty, ask_qty = _decimal(value.get('B')), _decimal(value.get('A'))
        if bid >= ask:
            raise _InvalidFrame('Gekreuzter oder gesperrter Geld-/Briefkurs.')
        self.quote_event, self.quote_update = event, update
        return Quote(symbol=self.symbol, bid=bid, ask=ask, bid_qty=bid_qty, ask_qty=ask_qty,
                     event_ms=event, received_at=received_at)

    def candle(self, raw, received_at, wall_ms, monotonic_now) -> Candle | None:
        value = _decode(raw)
        event = self._event(value, 'kline', wall_ms, received_at, monotonic_now, MAX_CANDLE_AGE_MS)
        if event is None or event < self.candle_event:
            return None
        k = value.get('k')
        if not isinstance(k, dict) or k.get('s') != self.symbol or k.get('i') != '1m' or type(k.get('x')) is not bool:
            raise _InvalidFrame('Minutenkerze nicht bestätigt.')
        self.candle_event = event
        if not k['x']:
            return None
        opened, closed = _integer(k.get('t')), _integer(k.get('T'))
        if opened % MINUTE_MS or closed != opened + MINUTE_MS - 1 or closed > event:
            raise _InvalidFrame('Kerzenzeitraum nicht bestätigt.')
        if opened < self.first_open_ms or closed < wall_ms - MAX_CANDLE_AGE_MS or closed > wall_ms:
            return None
        if self.last_open_ms is not None:
            if opened <= self.last_open_ms:
                return None
            if opened != self.last_open_ms + MINUTE_MS:
                raise _Reconnect('Lücke in der Minutenreihe; neue Session ohne Nachholeinstieg.')
        o, h, l, c = (_decimal(k.get(name)) for name in ('o', 'h', 'l', 'c'))
        volume = _decimal(k.get('v'), zero=True)
        if not l <= min(o, c) <= max(o, c) <= h:
            raise _InvalidFrame('Preise der Minutenkerze widersprechen sich.')
        self.last_open_ms = opened
        return Candle(self.symbol, opened, closed, o, h, l, c, volume)


def retry_after_seconds(headers, now=None, minimum=60.):
    """HTTP-Wartefrist nicht durch einen alternativen Marktendpunkt umgehen."""
    now = time.time() if now is None else now
    value = headers.get('Retry-After') if headers else None
    try:
        delay = float(value)
        if not math.isfinite(delay) or delay < 0:
            raise ValueError()
    except (TypeError, ValueError, OverflowError):
        try:
            delay = parsedate_to_datetime(value).timestamp() - now
            if not math.isfinite(delay):
                raise ValueError()
        except (TypeError, ValueError, OverflowError, AttributeError):
            delay = minimum
    return max(minimum, delay)


async def _callback(fn, value):
    try:
        await fn(value)
    except Exception as error:
        # OSError/TimeoutError aus dem Verbraucher sind keine Transportstörung.
        raise _ConsumerError(error) from error


async def _reader(ws, kind, queue):
    try:
        async for raw in ws:
            item = (kind, raw, time.monotonic())
            try:
                queue.put_nowait(item)
            except asyncio.QueueFull:
                raise _Reconnect('Kursrückstau; neue Session statt alter Handelssignale.') from None
    except (ConnectionClosed, OSError, TimeoutError):
        raise _Reconnect('Öffentlicher Kursstrom unterbrochen.') from None
    raise _Reconnect('Öffentlicher Kursstrom beendet.')


async def _connect(stack, url):
    try:
        return await stack.enter_async_context(_PublicConnect(
            url, open_timeout=10, close_timeout=5, ping_interval=20, ping_timeout=20,
            max_size=MAX_FRAME_BYTES, max_queue=1, compression=None, proxy=None))
    except InvalidStatus as error:
        status = error.response.status_code
        if status in (418, 429):
            wait = retry_after_seconds(error.response.headers, minimum=300. if status == 418 else 60.)
            raise _Reconnect('Anbieter-Wartefrist für öffentliche Streams.', wait) from None
        if 500 <= status <= 599:
            raise _Reconnect('Öffentliche Quelle vorübergehend nicht verfügbar.') from None
        raise FeedUnavailable(f'Öffentlicher Stream abgewiesen (HTTP {status}); keine andere Route versucht.') from None
    except (ConnectionClosed, OSError, TimeoutError):
        raise _Reconnect('Verbindung zur öffentlichen Quelle fehlgeschlagen.') from None


async def _session(symbol, on_quote, on_candle, *, testnet=False):
    async with AsyncExitStack() as stack:
        book_url, candle_url = stream_urls(symbol, testnet=testnet)
        book_ws = await _connect(stack, book_url)
        candle_ws = await _connect(stack, candle_url)
        state = StreamState(symbol, int(time.time() * 1000))
        queue = asyncio.Queue(maxsize=QUEUE_SIZE)
        readers = [asyncio.create_task(_reader(book_ws, 'quote', queue)),
                   asyncio.create_task(_reader(candle_ws, 'candle', queue))]
        last_quote_received = None
        getting = None
        try:
            while True:
                # Erst Transport prüfen: bei Ausfall kein weiteres gepuffertes Signal ausgeben.
                for reader in readers:
                    if reader.done():
                        reader.result()
                now = time.monotonic()
                if last_quote_received is not None and now - last_quote_received > MAX_QUOTE_AGE_MS / 1000:
                    await _callback(on_quote, None)
                    last_quote_received = None
                getting = asyncio.create_task(queue.get())
                done, _ = await asyncio.wait([getting, *readers], timeout=1, return_when=asyncio.FIRST_COMPLETED)
                if any(reader in done for reader in readers):
                    for reader in readers:
                        if reader in done:
                            reader.result()
                if getting not in done:
                    getting.cancel()
                    await asyncio.gather(getting, return_exceptions=True)
                    getting = None
                    continue
                kind, raw, received_at = getting.result()
                getting = None
                try:
                    parsed = getattr(state, kind)(raw, received_at, int(time.time() * 1000), time.monotonic())
                except _InvalidFrame:
                    raise _Reconnect('Kursnachricht nicht bestätigt; Session zurückgesetzt.') from None
                if parsed is not None:
                    if kind == 'quote':
                        await _callback(on_quote, parsed)
                        last_quote_received = received_at
                    else:
                        await _callback(on_candle, parsed)
        finally:
            tasks = readers + ([getting] if getting is not None else [])
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)


async def run_feed(symbol: str, on_quote: Callable[[Quote | None], Awaitable[None]],
                   on_candle: Callable[[Candle], Awaitable[None]], *, testnet: bool = False) -> None:
    """Bis zum Abbruch laufen; Verbraucherfehler unverändert nach außen geben.

    ``on_quote(None)`` verwirft die Symbolquote und die Signalkontinuität.
    Nach Neuverbindung wird erst die nächste vollständig beobachtete 1m-Kerze
    ausgegeben. Es gibt keinen historischen REST-Nachholabruf.
    """
    stream_urls(symbol, testnet=testnet)
    failures = 0
    try:
        await _callback(on_quote, None)
        while True:
            started = time.monotonic()
            try:
                await _session(symbol, on_quote, on_candle, testnet=testnet)
            except _Reconnect as error:
                await _callback(on_quote, None)
                failures = 0 if time.monotonic() - started >= 60 else min(failures + 1, 6)
                base = max(error.retry_after, min(60., 2. ** failures))
                await asyncio.sleep(base + random.uniform(0, min(5., base * .1)))
            except asyncio.CancelledError:
                await _callback(on_quote, None)
                raise
    except _ConsumerError as error:
        raise error.error from None
