"""Öffentliche Kursbeobachtung: begrenzte Abrufe, keine Konten und keine Orders."""
import copy
import json
import math
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from email.utils import parsedate_to_datetime

from daytrading_catalog import STOCKS
from daytrading_markets import SUPPORTED_SYMBOLS

MAX_BYTES = 1024 * 1024
RANGES = {'1d': ('5m', 288), '5d': ('1h', 120), '1mo': ('1d', 31),
          '3mo': ('1d', 93), '1y': ('1d', 366)}
INSTRUMENTS = {
    symbol: {'name': symbol.removesuffix('USDT'), 'category': 'krypto',
             'source': 'Binance Spot', 'sourceSymbol': symbol,
             'referenceNote': 'Öffentlicher Spotkurs; keine Kontodaten.',
             'currency': 'USDT', 'unit': 'USDT'} for symbol in SUPPORTED_SYMBOLS
}
INSTRUMENTS.update({symbol: {'name': name, 'category': 'aktien', 'source': 'Yahoo Finance',
                           'sourceSymbol': symbol, 'referenceNote': 'Öffentliche Kursanzeige; Echtzeit nicht garantiert, Kurs kann verzögert sein. Keine Brokeranbindung.',
                           'currency': 'USD', 'unit': 'USD'} for symbol, name in STOCKS})
for _symbol, _name, _source, _category, _unit, _note in (
    ('MGC', 'Gold · Referenzkurs', 'GC=F', 'rohstoffe', 'USD / Feinunze',
     'GC=F ist eine Gold-Futures-Referenzserie, kein bestätigter Micro-Gold-Kontrakt MGC. Rollwechsel können den Verlauf beeinflussen.'),
    ('MCL', 'Öl · WTI-Referenzkurs', 'CL=F', 'rohstoffe', 'USD / Fass',
     'CL=F ist eine WTI-Futures-Referenzserie, kein bestätigter Micro-WTI-Kontrakt MCL. Rollwechsel können den Verlauf beeinflussen.'),
    ('MES', 'S&P 500 · Indexstand', '^GSPC', 'indizes', 'Punkte',
     'S&P-500-Kassaindex in Punkten, kein Preis eines MES-Futures-Kontrakts.'),
    ('MNQ', 'Nasdaq-100 · Indexstand', '^NDX', 'indizes', 'Punkte',
     'Nasdaq-100-Kassaindex in Punkten, kein Preis eines MNQ-Futures-Kontrakts.'),
):
    INSTRUMENTS[_symbol] = {'name': _name, 'category': _category, 'source': 'Yahoo Finance',
                            'sourceSymbol': _source, 'referenceNote': _note,
                            'currency': 'USD', 'unit': _unit}


def urls_for(symbol, period):
    """Nur fest definierte Symbole, Zeiträume und öffentliche Anbieter zulassen."""
    instrument, (interval, limit) = INSTRUMENTS[symbol], RANGES[period]
    if instrument['source'] == 'Binance Spot':
        root = 'https://data-api.binance.vision/api/v3/'
        return (root + 'ticker/24hr?' + urllib.parse.urlencode({'symbol': symbol}),
                root + 'klines?' + urllib.parse.urlencode({'symbol': symbol, 'interval': interval, 'limit': limit}))
    return ('https://query1.finance.yahoo.com/v8/finance/chart/' +
            urllib.parse.quote(instrument['sourceSymbol'], safe='') + '?' +
            urllib.parse.urlencode({'interval': interval, 'range': period, 'includePrePost': 'false'}),)


ALLOWED_URLS = frozenset(url for symbol in INSTRUMENTS for period in RANGES for url in urls_for(symbol, period))


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def download(url):
    if url not in ALLOWED_URLS:
        raise ValueError('Quelle nicht freigegeben.')
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect())
    request = urllib.request.Request(url, headers={'User-Agent': 'ABAN-Paper-Observation/1.0', 'Accept': 'application/json'})
    with opener.open(request, timeout=7) as response:
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError('Quellantwort zu groß.')
    return json.loads(raw, parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Ungültige Zahl.')))


def number(value, *, positive=False, strings=False):
    if type(value) not in ((int, float, str) if strings else (int, float)):
        raise ValueError('Zahl nicht bestätigt.')
    result = float(value)
    if not math.isfinite(result) or (positive and result <= 0):
        raise ValueError('Zahl nicht bestätigt.')
    return result


def stamp(value, now, *, seconds=False):
    value = number(value)
    if seconds:
        value *= 1000
    if value != int(value) or not 0 < value <= now:
        raise ValueError('Zeitstempel nicht bestätigt.')
    return int(value)


def series_stats(points):
    if len(points) < 2:
        return None
    prices = [p['close'] for p in points]
    peak, drawdown = prices[0], 0.0
    for value in prices:
        peak = max(peak, value)
        drawdown = min(drawdown, (value / peak - 1) * 100)
    start, end = prices[0], prices[-1]
    return {'startPrice': start, 'lastPrice': end, 'change': end - start,
            'changePct': (end / start - 1) * 100, 'low': min(prices), 'high': max(prices),
            'maxDrawdownPct': drawdown, 'count': len(points),
            'startAt': points[0]['time'], 'endAt': points[-1]['time']}


def _points(rows, now):
    if not isinstance(rows, list) or not 1 <= len(rows) <= 1000:
        raise ValueError('Kursreihe nicht bestätigt.')
    points, seen = [], set()
    for raw_time, raw_close in rows:
        if raw_time is None or raw_close is None:
            continue
        time_ms = stamp(raw_time, now)
        if time_ms in seen:
            raise ValueError('Doppelter Zeitstempel.')
        seen.add(time_ms)
        points.append({'time': time_ms, 'close': number(raw_close, positive=True)})
    if not points:
        raise ValueError('Keine bestätigten Kurse.')
    return sorted(points, key=lambda p: p['time'])


def parse_binance(ticker, candles, symbol, now):
    if not isinstance(ticker, dict) or ticker.get('symbol') != symbol:
        raise ValueError('Markt stimmt nicht überein.')
    price = number(ticker.get('lastPrice'), positive=True, strings=True)
    opened = number(ticker.get('openPrice'), positive=True, strings=True)
    asof = stamp(ticker.get('closeTime'), now)
    if not isinstance(candles, list) or not 1 <= len(candles) <= 1000:
        raise ValueError('Kursreihe nicht bestätigt.')
    rows = []
    for row in candles:
        if not isinstance(row, list) or len(row) < 7:
            raise ValueError('Kerze nicht bestätigt.')
        rows.append((row[0], number(row[4], positive=True, strings=True)))
    points = _points(rows, now)
    return {'price': price, 'asOf': asof, 'change': price - opened,
            'changePct': (price / opened - 1) * 100, 'changeLabel': '24 Stunden',
            'marketState': 'unknown', 'delaySeconds': None}, points


def parse_yahoo(raw, symbol, period, now):
    if not isinstance(raw, dict) or not isinstance(raw.get('chart'), dict):
        raise ValueError('Quelle nicht bestätigt.')
    chart = raw['chart']
    if chart.get('error') is not None or not isinstance(chart.get('result'), list) or len(chart['result']) != 1:
        raise ValueError('Quelle nicht bestätigt.')
    result = chart['result'][0]
    meta = result.get('meta') if isinstance(result, dict) else None
    if not isinstance(meta, dict) or meta.get('symbol') != INSTRUMENTS[symbol]['sourceSymbol'] or meta.get('currency') != 'USD':
        raise ValueError('Markt oder Währung nicht bestätigt.')
    price = number(meta.get('regularMarketPrice'), positive=True)
    asof = stamp(meta.get('regularMarketTime'), now, seconds=True)
    previous = meta.get('previousClose')
    # chartPreviousClose ist bei langen Zeiträumen der Beginn der Reihe, nicht der Vortag.
    if previous is None and period == '1d':
        previous = meta.get('chartPreviousClose')
    try:
        previous = number(previous, positive=True)
    except (ValueError, TypeError, OverflowError):
        previous = None
    # Dieser öffentliche Endpunkt bestätigt keine verlässliche Verzögerungsdauer.
    # Insbesondere keine unbekannte Anbieter-Einheit als Sekunden ausgeben.
    delay = None
    # Ein fehlendes Marktzustandsfeld wird nicht aus Wochentag/Uhrzeit geraten.
    state = {'REGULAR': 'regular', 'CLOSED': 'closed'}.get(meta.get('marketState'), 'unknown')
    times = result.get('timestamp')
    indicators = result.get('indicators')
    quotes = indicators.get('quote') if isinstance(indicators, dict) else None
    closes = quotes[0].get('close') if isinstance(quotes, list) and len(quotes) == 1 and isinstance(quotes[0], dict) else None
    if not isinstance(times, list) or not isinstance(closes, list) or len(times) != len(closes):
        raise ValueError('Kursreihe nicht bestätigt.')
    points = _points([(None if t is None else number(t) * 1000, c) for t, c in zip(times, closes)], now)
    return {'price': price, 'asOf': asof, 'change': None if previous is None else price - previous,
            'changePct': None if previous is None else (price / previous - 1) * 100,
            'changeLabel': 'Zum vorherigen Börsenschluss', 'marketState': state, 'delaySeconds': delay}, points


def _retry_deadline(header, now):
    try:
        seconds = float(header)
        if not math.isfinite(seconds) or seconds < 0:
            raise ValueError()
        requested = now + seconds * 1000
    except (TypeError, ValueError, OverflowError):
        try:
            requested = parsedate_to_datetime(header).timestamp() * 1000
        except (TypeError, ValueError, AttributeError, OverflowError):
            requested = now + 900000
    if not math.isfinite(requested) or requested > 8640000000000000:
        requested = now + 900000
    return max(now + 900000, requested)


class ObservationSources:
    """Ein Abrufworker, höchstens eine wartende Auswahl; keine Polling-Endlosschleife."""
    def __init__(self, enabled=True, loader=download, clock=lambda: time.time() * 1000, schedule=None):
        self.enabled, self.loader, self.clock = enabled, loader, clock
        self.schedule = schedule or (lambda fn: threading.Thread(target=fn, daemon=True).start())
        self.lock = threading.Lock()
        self.states = {}
        self.active = None
        self.pending = None
        self.provider_retry = {'Binance Spot': 0, 'Yahoo Finance': 0}

    def _empty(self, symbol, period):
        return {'format': 'aban-market-observation', 'version': 1, 'paperOnly': True,
                'ordersEnabled': False, 'symbol': symbol, 'range': period, 'interval': RANGES[period][0],
                'servedAt': self.clock(), 'status': 'disabled' if not self.enabled else 'loading',
                'fetchedAt': None, 'nextTry': 0, 'error': None,
                'instrument': copy.deepcopy(INSTRUMENTS[symbol]), 'quote': None, 'points': [], 'stats': None}

    def get(self, symbol, period):
        if not isinstance(symbol, str) or symbol not in INSTRUMENTS or not isinstance(period, str) or period not in RANGES:
            raise ValueError('Unbekannter Markt oder Zeitraum.')
        key, launch, now = (symbol, period), False, self.clock()
        with self.lock:
            item = self.states.setdefault(key, self._empty(symbol, period))
            provider = item['instrument']['source']
            deadline = self.provider_retry[provider]
            if self.enabled and now < deadline:
                item.update(status='error', nextTry=max(item['nextTry'], deadline),
                            error='Anbieter-Wartefrist aktiv. Erneuter Abruf erst nach der angegebenen Frist.')
            elif self.enabled and now >= item['nextTry'] and key not in (self.active, self.pending):
                item.update(status='loading', error=None)
                if self.active is None:
                    self.active, launch = key, True
                else:
                    if self.pending is not None and self.pending != key:
                        old = self.states[self.pending]
                        old.update(status='ok' if old['fetchedAt'] is not None else 'error',
                                   error=None if old['fetchedAt'] is not None else 'Datenabruf ausstehend. Markt erneut auswählen.')
                    self.pending = key
            item['servedAt'] = now
            result = copy.deepcopy(item)
        if launch:
            try:
                self.schedule(self._drain)
            except Exception:
                with self.lock:
                    for waiting in (self.active, self.pending):
                        if waiting is not None:
                            self.states[waiting].update(status='error', nextTry=now + 300000,
                                                        error='Kursabruf konnte nicht gestartet werden.')
                    self.active = self.pending = None
                return self.get(symbol, period)
        return result

    def _drain(self):
        while True:
            with self.lock:
                key = self.active
            if key is None:
                return
            self._refresh(key)
            with self.lock:
                self.active, self.pending = self.pending, None
                if self.active is None:
                    return

    def _refresh(self, key):
        symbol, period = key
        provider = INSTRUMENTS[symbol]['source']
        with self.lock:
            if self.clock() < self.provider_retry[provider]:
                self.states[key].update(status='error', nextTry=self.provider_retry[provider],
                                        error='Anbieter-Wartefrist aktiv. Erneuter Abruf erst nach der angegebenen Frist.')
                return
        try:
            urls = urls_for(symbol, period)
            responses = [self.loader(url) for url in urls]
            now = self.clock()
            quote, points = (parse_binance(*responses, symbol, now) if provider == 'Binance Spot'
                             else parse_yahoo(responses[0], symbol, period, now))
            statistics = series_stats(points)
            # Auch übergroße, aber endliche Quellenwerte dürfen keine Infinity-Statistik ergeben.
            json.dumps({'quote': quote, 'stats': statistics}, allow_nan=False)
            with self.lock:
                self.states[key].update(status='ok', fetchedAt=now,
                                        nextTry=now + (30000 if provider == 'Binance Spot' else 120000),
                                        error=None, quote=quote, points=points, stats=statistics)
        except Exception as exc:
            now, deadline = self.clock(), self.clock() + 300000
            message = 'Kursdaten nicht bestätigt. Letzten Kurszeitpunkt und Quelle prüfen.'
            throttled = isinstance(exc, urllib.error.HTTPError) and exc.code in (418, 429)
            if throttled:
                deadline = _retry_deadline(exc.headers.get('Retry-After') if exc.headers else None, now)
                message = 'Anbieter-Wartefrist aktiv. Erneuter Abruf erst nach der angegebenen Frist.'
            with self.lock:
                if throttled:
                    self.provider_retry[provider] = max(self.provider_retry[provider], deadline)
                self.states[key].update(status='error', nextTry=deadline, error=message)
