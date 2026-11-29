"""Öffentliche Kontextquellen: nur lesen, begrenzt und zwischengespeichert; keine Meldungen oder Orders."""
import copy
import html
import re
import threading
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse

SOURCES = {
    'coindesk': ('CoinDesk', 'news', 'https://www.coindesk.com/arc/outboundfeeds/rss/'),
    'fed': ('Federal Reserve', 'news', 'https://www.federalreserve.gov/feeds/press_monetary.xml'),
    'bls': ('BLS', 'calendar', 'https://www.bls.gov/schedule/news_release/bls.ics'),
}
MAX_BYTES = 1048576


def text(value):
    return re.sub(r'\s+', ' ', html.unescape(value or '')).strip()[:240]


def safe_link(value, source):
    try:
        u = urlparse(value)
        domain = {'coindesk': 'coindesk.com', 'fed': 'federalreserve.gov', 'bls': 'bls.gov'}[source]
        return value if u.scheme == 'https' and not u.username and (u.hostname == domain or u.hostname.endswith('.' + domain)) else ''
    except (ValueError, AttributeError):
        return ''


def parse_news(raw, source):
    if b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():
        raise ValueError('XML-Deklaration nicht unterstützt')
    root = ET.fromstring(raw)
    if root.tag != 'rss':
        raise ValueError('RSS erwartet')
    result = []
    for item in root.iter('item'):
        title = text(item.findtext('title'))
        link = safe_link((item.findtext('link') or '').strip(), source)
        try:
            date = parsedate_to_datetime(item.findtext('pubDate') or '')
            if date.tzinfo is None:
                continue
            published = int(date.timestamp() * 1000)
        except (ValueError, TypeError, OverflowError):
            continue
        if title and link:
            result.append({'title': title, 'url': link, 'publishedAt': published})
    return {'items': sorted(result, key=lambda x: x['publishedAt'], reverse=True)[:20], 'skipped': 0}


def parse_calendar(raw):
    data = raw.decode('utf-8-sig')
    if 'BEGIN:VCALENDAR' not in data:
        raise ValueError('iCalendar erwartet')
    lines = re.sub(r'\r?\n[ \t]', '', data).splitlines()
    events, current, skipped = [], None, 0
    for line in lines:
        if line == 'BEGIN:VEVENT':
            current = {}
        elif line == 'END:VEVENT' and current is not None:
            try:
                if current.get('STATUS', ('', ''))[1] == 'CANCELLED':
                    continue
                if 'RRULE' in current or 'RECURRENCE-ID' in current:
                    raise ValueError('Wiederholung nicht unterstützt')
                key, start = current['DTSTART']
                title = text(current['SUMMARY'][1].replace('\\,', ',').replace('\\n', ' '))
                if not title:
                    raise ValueError('Titel fehlt')
                tz = 'UTC' if start.endswith('Z') else re.search(r'TZID=([^;:]+)', key).group(1)
                if tz not in ('UTC', 'US-Eastern', 'US/Eastern', 'America/New_York') or not re.fullmatch(r'\d{8}T\d{6}Z?', start):
                    raise ValueError('Zeitformat ungeklärt')
                events.append({'title': title, 'start': start, 'timezone': tz, 'url': 'https://www.bls.gov/schedule/'})
            except (KeyError, AttributeError, ValueError):
                skipped += 1
            finally:
                current = None
        elif current is not None and ':' in line:
            key, value = line.split(':', 1)
            current[key.split(';', 1)[0]] = (key, value)
    if len(events) > 1000:
        raise ValueError('Zu viele Termine')
    return {'items': events, 'skipped': skipped}


def download(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'aban-paper-context/1.0'})
    with urllib.request.urlopen(req, timeout=4) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError('Quelle zu groß')
    return data


class ContextSources:
    def __init__(self, enabled=True, loader=download, clock=lambda: time.time() * 1000, schedule=None):
        self.enabled, self.loader, self.clock = enabled, loader, clock
        self.schedule = schedule or (lambda fn: threading.Thread(target=fn, daemon=True).start())
        self.lock = threading.Lock()
        self.state = {key: {'id': key, 'name': name, 'kind': kind, 'url': url, 'status': 'unknown',
                            'fetchedAt': None, 'nextTry': 0, 'items': [], 'skipped': 0, 'error': None}
                      for key, (name, kind, url) in SOURCES.items()}

    def get(self):
        now, tasks = self.clock(), []
        with self.lock:
            for key, source in self.state.items():
                if self.enabled and source['status'] != 'loading' and now >= source['nextTry']:
                    source['status'] = 'loading'
                    source['nextTry'] = now + 300000
                    tasks.append(lambda key=key: self.refresh(key))
            result = {'version': 1, 'servedAt': now, 'enabled': self.enabled, 'sources': copy.deepcopy(list(self.state.values()))}
        for task in tasks:
            self.schedule(task)
        return result

    def refresh(self, key):
        now = self.clock()
        try:
            raw = self.loader(SOURCES[key][2])
            parsed = parse_calendar(raw) if key == 'bls' else parse_news(raw, key)
            with self.lock:
                self.state[key].update(parsed, status='ok', fetchedAt=self.clock(), error=None, nextTry=self.clock() + 300000)
        except Exception as exc:
            retry = now + 300000
            if isinstance(exc, urllib.error.HTTPError) and exc.code in (418, 429):
                value = (exc.headers.get('Retry-After') or '').strip()
                try:
                    delay = float(value)
                    requested = now + delay * 1000 if delay >= 0 and delay < float('inf') else retry
                except ValueError:
                    try:
                        requested = parsedate_to_datetime(value).timestamp() * 1000
                    except (ValueError, TypeError, OverflowError):
                        requested = retry
                retry = max(now + 900000, requested)
            error = 'HTTP ' + str(exc.code) if isinstance(exc, urllib.error.HTTPError) else type(exc).__name__
            with self.lock:
                self.state[key].update(status='error', error=error, nextTry=max(self.state[key]['nextTry'], retry))
