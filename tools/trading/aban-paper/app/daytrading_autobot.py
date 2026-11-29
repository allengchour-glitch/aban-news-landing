"""Dauerhafter Papierdienst. Nur öffentliche Spotdaten; niemals Broker/Schlüssel/Orders."""
from __future__ import annotations
import json
import hashlib
import math
import os
import re
from pathlib import Path
import shutil
import socket
import sqlite3
import subprocess
import threading
from contextlib import closing
import time
import urllib.error
import urllib.parse
import urllib.request
from email.utils import parsedate_to_datetime
from daytrading_markets import SUPPORTED_SYMBOLS
from daytrading_performance import performance_report, validated_trade
from daytrading_hold import PaperHold

HIER = Path(__file__).resolve().parent
SYMBOLS = ('BTCUSDT', 'ETHUSDT')
PAPER_SYMBOLS = SYMBOLS + ('SOLUSDT','BNBUSDT','XRPUSDT','DOGEUSDT')
DEFAULT_DB = HIER.parents[2] / 'data' / 'daytrading-autobot' / 'papier.sqlite3'
HOLD_ACTIONS = frozenset(('hold-enable', 'hold-disable', 'hold-profit-on', 'hold-profit-off'))
CONTROL_ACTIONS = HOLD_ACTIONS | {'start', 'pause', 'stop', 'full-paper', 'paper-wallet'}


def ms():
    return int(time.time() * 1000)


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(',', ':'))


class SystemdWatchdog:
    """Meldet ausgeführte Arbeitsschritte des Papier-Workers an systemd."""
    def __init__(self, address: str, interval_seconds: float):
        self.address = address
        self.interval_seconds = interval_seconds
        self.last_notification: float | None = None

    @classmethod
    def from_environment(cls) -> SystemdWatchdog | None:
        address = os.environ.get('NOTIFY_SOCKET', '')
        timeout = os.environ.get('WATCHDOG_USEC', '')
        pid = os.environ.get('WATCHDOG_PID')
        if not (hasattr(socket, 'AF_UNIX') and len(address) > 1 and address[0] in '/@'):
            return None
        if pid is not None and pid != str(os.getpid()):
            return None
        if not re.fullmatch(r'[0-9]{1,20}', timeout) or not 0 < int(timeout) < 2**64:
            return None
        if address.startswith('@'):
            address = '\0' + address[1:]
        # Der Worker prüft an jedem Fortschrittspunkt, verschickt aber nur zum Halbintervall.
        return cls(address, int(timeout) / 2_000_000)

    def checkpoint(self):
        now = time.monotonic()
        if self.last_notification is not None and now - self.last_notification < self.interval_seconds:
            return
        try:
            with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as sender:
                sender.setblocking(False)
                sender.sendto(b'WATCHDOG=1', self.address)
        except (OSError, ValueError):
            # Nach einem vorübergehenden Fehler am nächsten Arbeitsschritt erneut versuchen.
            return
        self.last_notification = now


class SingleOwner:
    """OS-Sperre bleibt bei Prozessabsturz nicht künstlich besetzt."""
    def __init__(self, path):
        self.file = open(path, 'a+b')
        try:
            if os.name == 'nt':
                import msvcrt
                self.file.seek(0)
                if not self.file.read(1):
                    self.file.write(b'0'); self.file.flush()
                self.file.seek(0)
                msvcrt.locking(self.file.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            self.file.close()
            raise RuntimeError('Dieser Papierdienst läuft bereits für dieselbe Datenbank.') from error

    def close(self):
        if self.file.closed:
            return
        if os.name == 'nt':
            import msvcrt
            self.file.seek(0); msvcrt.locking(self.file.fileno(), msvcrt.LK_UNLCK, 1)
        self.file.close()


class MarketQuoteError(ValueError):
    """Teilweise gültige Kurse dürfen Positionen schützen, keine Einstiege freigeben."""
    def __init__(self, quotes):
        super().__init__('Öffentliche Sammelkurse nicht vollständig bestätigt.')
        self.quotes = quotes


class MarketData:
    def __init__(self):
        self.retry_until = 0

    def _request(self, route):
        now = ms()
        if now < self.retry_until:
            raise RuntimeError('Binance-Abkühlpause aktiv; keine erneute Anfrage.')
        request = urllib.request.Request('https://data-api.binance.vision/api/v3/' + route,
                                         headers={'User-Agent': 'aban-paper-service/1.0'})
        try:
            with urllib.request.urlopen(request, timeout=3) as response:
                raw = response.read(262145)
            received = ms()
            if len(raw) > 262144:
                raise ValueError('Öffentliche Antwort ist zu groß.')
            data = json.loads(raw, parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Ungültige Zahl.')))
        except urllib.error.HTTPError as error:
            if error.code in (418, 429):
                value = (error.headers.get('Retry-After', '') if error.headers else '').strip()
                try:
                    if not re.fullmatch(r'[0-9]+',value):
                        raise ValueError('Ungültige Sekundenfrist')
                    seconds=float(value)
                    deadline=ms()+seconds*1000
                    if not math.isfinite(deadline) or deadline>8640000000000000:
                        raise ValueError('Ungültige Frist')
                except (ValueError, OverflowError):
                    try:
                        deadline = parsedate_to_datetime(value).timestamp() * 1000
                    except (ValueError, TypeError, OverflowError, OSError):
                        deadline = ms() + 300000
                self.retry_until = max(self.retry_until, ms() + 60000, deadline)
            raise RuntimeError('Öffentliche Binance-Daten momentan nicht verfügbar (HTTP %s).' % error.code) from None
        return data, now, received

    @staticmethod
    def _quote(data, symbol, requested, received):
        if not isinstance(data, dict) or data.get('symbol') != symbol:
            raise ValueError('Falsches Kurssymbol.')
        if any(isinstance(data.get(key), bool) for key in ('bidPrice', 'askPrice')):
            raise ValueError('Ungültiger Buchkurs.')
        bid, ask = float(data['bidPrice']), float(data['askPrice'])
        if not all(math.isfinite(x) and x > 0 for x in (bid, ask)) or ask < bid:
            raise ValueError('Ungültiger Buchkurs.')
        quote = {'bid': bid, 'ask': ask, 'time': received, 'bookRequestedAt': requested}
        for key in ('bidQty', 'askQty'):
            raw = data.get(key)
            if type(raw) not in (str, int, float):
                continue
            try:
                quantity = float(raw)
            except (ValueError, OverflowError):
                continue
            if math.isfinite(quantity) and quantity >= 0:
                quote[key] = quantity
        return quote

    def get_quotes(self, symbols):
        if (not isinstance(symbols, (tuple, list)) or not 1 <= len(symbols) <= 20
                or any(symbol not in SUPPORTED_SYMBOLS for symbol in symbols) or len(set(symbols)) != len(symbols)):
            raise ValueError('Ungültige öffentliche Sammelabfrage.')
        query = urllib.parse.urlencode({'symbols': encode(list(symbols))})
        data, requested, received = self._request('ticker/bookTicker?' + query)
        if not isinstance(data, list) or len(data) > 20:
            raise MarketQuoteError({})
        quotes, counts, invalid = {}, {}, False
        for item in data:
            symbol = item.get('symbol') if isinstance(item, dict) else None
            if not isinstance(symbol, str) or symbol not in symbols:
                invalid = True
                continue
            counts[symbol] = counts.get(symbol, 0) + 1
            try:
                quotes[symbol] = self._quote(item, symbol, requested, received)
            except (ValueError, TypeError, KeyError, OverflowError):
                invalid = True
        for symbol, count in counts.items():
            if count != 1:
                quotes.pop(symbol, None)
                invalid = True
        if invalid or set(quotes) != set(symbols):
            raise MarketQuoteError(quotes)
        return {symbol: quotes[symbol] for symbol in symbols}

    def get(self, symbol, kind):
        if symbol not in SUPPORTED_SYMBOLS or kind not in ('quote', 'bars'):
            raise ValueError('Unbekannte öffentliche Datenabfrage.')
        route = ('ticker/bookTicker?symbol=' + symbol if kind == 'quote' else
                 'klines?symbol=' + symbol + '&interval=1m&limit=30')
        data, requested, received = self._request(route)
        if kind == 'quote':
            return self._quote(data, symbol, requested, received)
        if not isinstance(data, list) or len(data) < 22:
            raise ValueError('Kerzen fehlen.')
        return data


class PaperService:
    def __init__(self, db_path=None, fetch=None, clock=ms, node=None, profile='standard', continuous=None, more_coins=False, symbols=None):
        if profile not in ('standard','scalping-v1','scalping-aggressiv-v1','scalping-risiko-v1'):
            raise ValueError('Unbekanntes Papierprofil.')
        if continuous is not None and type(continuous) is not bool:
            raise ValueError('Ungültiger Analysemodus.')
        if type(more_coins) is not bool:raise ValueError('Ungültige Markterweiterung.')
        self.symbols = PAPER_SYMBOLS if more_coins else SYMBOLS
        if symbols is not None:
            if not isinstance(symbols,(list,tuple)) or not 2<=len(symbols)<=20 or len(set(symbols))!=len(symbols) or any(s not in SUPPORTED_SYMBOLS for s in symbols) or any(s not in symbols for s in SYMBOLS):raise ValueError('Ungültige Papiermärkte.')
            self.symbols=tuple(symbols)
        self.profile = profile
        if db_path is None:
            db_path = DEFAULT_DB if profile == 'standard' else DEFAULT_DB.with_name(profile+'.sqlite3')
        self.node = node or shutil.which('node')
        if not self.node:
            raise RuntimeError('Für den Papier-Autobot wird Node.js ab Version 22.7 benötigt. Das Browserkonto funktioniert weiterhin.')
        version = subprocess.run([self.node, '--version'], capture_output=True, text=True, timeout=5)
        match = re.fullmatch(r'v(\d+)\.(\d+)\.[^\s]+', version.stdout.strip())
        if version.returncode or not match or tuple(map(int, match.groups())) < (22, 7):
            raise RuntimeError('Bitte Node.js ab Version 22.7 installieren, dann den Papierdienst neu starten.')
        self.clock = clock
        self.market_data = MarketData()
        self.fetch = fetch or self.market_data.get
        self.fetch_quotes = self.market_data.get_quotes if fetch is None else None
        self.lock = threading.RLock()
        self.quit = threading.Event()
        self.thread = None
        self._watchdog = None
        self.markets = {}
        self.last_bars = None
        self.market_turn = 0
        self.error = ''
        self.last_tick = None
        self.analysis_live = False
        path = Path(db_path).resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path=path
        self.owner = SingleOwner(str(path) + '.lock')
        try:
            self.db = sqlite3.connect(path, check_same_thread=False)
            self.db.execute('PRAGMA journal_mode=WAL')
            self.db.execute('PRAGMA synchronous=FULL')
            self.db.executescript('''CREATE TABLE IF NOT EXISTS state
                (id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT NOT NULL, desired INTEGER NOT NULL);
                CREATE TABLE IF NOT EXISTS journal
                (id INTEGER PRIMARY KEY, time INTEGER NOT NULL, type TEXT NOT NULL, payload TEXT NOT NULL);
                CREATE INDEX IF NOT EXISTS journal_by_type ON journal(type);
                CREATE TABLE IF NOT EXISTS configurations (hash TEXT PRIMARY KEY,payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS service_incident (id INTEGER PRIMARY KEY CHECK(id=1),payload TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS analysis_settings (id INTEGER PRIMARY KEY CHECK(id=1),enabled INTEGER NOT NULL);
                CREATE TABLE IF NOT EXISTS analysis_state (id INTEGER PRIMARY KEY CHECK(id=1),payload TEXT NOT NULL,cycles INTEGER NOT NULL);
                CREATE TABLE IF NOT EXISTS execution_settings (id INTEGER PRIMARY KEY CHECK(id=1), max_positions INTEGER NOT NULL);
                CREATE TABLE IF NOT EXISTS profile_meta (id INTEGER PRIMARY KEY CHECK(id=1), profile TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS runtime (id INTEGER PRIMARY KEY CHECK(id=1), retry_until REAL NOT NULL);''')
            retry = self.db.execute('SELECT retry_until FROM runtime WHERE id=1').fetchone()
            self.market_data.retry_until = retry[0] if retry else 0
            row = self.db.execute('SELECT payload,desired FROM state WHERE id=1').fetchone()
            stored_profile = self.db.execute('SELECT profile FROM profile_meta WHERE id=1').fetchone()
            previous = stored_profile[0] if stored_profile else ('standard' if row else profile)
            if previous != profile:
                raise RuntimeError('Dieses Konto gehört zu einem anderen Profil. Separate Datenbank verwenden.')
            self.hold = PaperHold(self.db) if profile == 'scalping-aggressiv-v1' else None
            with self.db:
                self.db.execute('INSERT OR IGNORE INTO profile_meta VALUES(1,?)', (profile,))
            settings = self.db.execute('SELECT max_positions FROM execution_settings WHERE id=1').fetchone()
            self.max_positions = settings[0] if settings else 8
            analysis_setting=self.db.execute('SELECT enabled FROM analysis_settings WHERE id=1').fetchone()
            self.continuous=continuous if continuous is not None else bool(analysis_setting[0]) if analysis_setting else False
            previous_analysis=self.db.execute('SELECT payload,cycles FROM analysis_state WHERE id=1').fetchone()
            self.analysis=json.loads(previous_analysis[0]) if previous_analysis else None
            self.analysis_cycles=previous_analysis[1] if previous_analysis else 0
            previous_incident=self.db.execute('SELECT payload FROM service_incident WHERE id=1').fetchone()
            self.incident=json.loads(previous_incident[0]) if previous_incident else None
            self.error=self.incident['reason'] if self.incident and self.incident['active'] else ''
            self.arena = json.loads(row[0]) if row else None
            if self.arena:
                stored=tuple(dict.fromkeys(b['symbol'] for b in self.arena['books']))
                self.symbols=tuple(dict.fromkeys(stored+self.symbols))
            self.desired = bool(row[1]) if row else False
            result = self._engine('pause' if row else 'init')
            self._save(result, 'restart' if row else 'created')
        except Exception:
            if hasattr(self, 'db'):
                self.db.close()
            self.owner.close()
            raise

    def _worker_checkpoint(self):
        if self._watchdog is not None and self.thread is threading.current_thread() and not self.quit.is_set():
            self._watchdog.checkpoint()

    def _fetch_market(self, symbol, kind):
        try:
            return self.fetch(symbol, kind)
        finally:
            self._worker_checkpoint()

    def _engine(self, action, symbol=None, markets=None):
        data = {'action': action, 'symbols': self.symbols, 'now': self.clock(), 'arena': self.arena,
                'markets': self.markets if markets is None else markets, 'symbol': symbol, 'profile': self.profile,
                'maxPositions': self.max_positions, 'continuous': self.continuous,
                'requireEntryLiquidity': self.fetch_quotes is not None}
        result = subprocess.run([self.node, str(HIER / 'daytrading_autobot_step.js')],
                                input=encode(data), text=True, encoding='utf-8', capture_output=True, timeout=8)
        if result.returncode:
            # Keine stderr-/Umgebungsinhalte in die Oberfläche übernehmen.
            raise RuntimeError('Papierberechnung abgelehnt: Zustand, Kursalter oder Kerzen prüfen.')
        decoded = json.loads(result.stdout)
        self._worker_checkpoint()
        return decoded

    def _save(self, result, kind=None, incident=None):
        arena = result['arena']
        settings=result['settings']
        canonical=json.dumps(settings,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':'))
        settings_hash=hashlib.sha256(canonical.encode('utf-8')).hexdigest()
        old_seq = self.arena['sequence'] if self.arena else 0
        events = sorted((e for e in arena['events'] if e['seq'] > old_seq), key=lambda e: e['seq'])
        with self.db:
            self.db.execute('INSERT OR IGNORE INTO configurations VALUES(?,?)',(settings_hash,canonical))
            archived=self.db.execute('SELECT payload FROM configurations WHERE hash=?',(settings_hash,)).fetchone()
            if not archived or archived[0]!=canonical:
                raise RuntimeError('Konfigurationsarchiv widerspricht dem Parameter-Fingerabdruck. Dienst prüfen.')
            if incident is not None:
                self.db.execute('INSERT OR REPLACE INTO service_incident VALUES(1,?)',(encode(incident),))
            self.db.execute('INSERT OR REPLACE INTO analysis_settings VALUES(1,?)',(int(self.continuous),))
            if result.get('analysis') is not None:
                self.db.execute('INSERT OR REPLACE INTO analysis_state VALUES(1,?,?)',(encode(result['analysis']),self.analysis_cycles+1))
            self.db.execute('INSERT OR REPLACE INTO execution_settings VALUES(1,?)',(self.max_positions,))
            self.db.execute('INSERT OR REPLACE INTO runtime VALUES(1,?)', (self.market_data.retry_until,))
            for event in events:
                payload = {**event,'settingsHash':settings_hash}
                if 'symbol' in event:
                    book = next(b for b in arena['books'] if b['symbol'] == event['symbol'] and b['strategy'] == event['strategy'])
                    if event['type']=='entry' and book['account']['position']:
                        book['account']['position']['entrySettingsHash']=settings_hash
                    payload['position'] = book['account']['position']
                    if event['type'] == 'exit':
                        payload['trade'] = book['account']['trades'][0]
                        payload['entrySettingsHash']=payload['trade'].get('entrySettingsHash')
                self.db.execute('INSERT INTO journal(time,type,payload) VALUES(?,?,?)',
                                (event['time'], event['type'], encode(payload)))
            if kind:
                payload={'desiredRunning':self.desired,'profile':self.profile,'maxPositions':self.max_positions,'settingsHash':settings_hash}
                if incident is not None:
                    payload['incident']=incident
                    payload['message']=('Wiederhergestellt · ' if kind=='recovered' else 'Störung · ')+incident['reason']
                self.db.execute('INSERT INTO journal(time,type,payload) VALUES(?,?,?)',(self.clock(),kind,encode(payload)))
            self.db.execute('INSERT OR REPLACE INTO state VALUES(1,?,?)', (encode(arena), int(self.desired)))
        # Erst nach erfolgreichem Commit darf sich der Arbeitsspeicher ändern.
        self.arena = arena
        self.settings=settings
        self.settings_hash=settings_hash
        self.parallel = result['parallel']
        self.wallet = result.get('wallet')
        self.daily_risk = result.get('dailyRisk')
        if incident is not None:
            self.incident=incident
        if result.get('analysis') is not None:
            self.analysis=result['analysis']
            self.analysis_cycles+=1
            self.analysis_live=True
        self._worker_checkpoint()

    def set_parallelism(self, count):
        if type(count) is not int or not 1 <= count <= 8:
            raise ValueError('Parallelgrenze muss zwischen 1 und 8 liegen.')
        with self.lock:
            if self.quit.is_set():
                raise RuntimeError('Dienst angehalten.')
            previous = self.max_positions
            try:
                self.max_positions = count
                self._save(self._engine('init'),'parallel-limit')
            except Exception:
                self.max_positions = previous
                raise
        return self.status()

    def command(self, action):
        if action not in CONTROL_ACTIONS:
            raise ValueError('Unbekannte Steuerung.')
        with self.lock:
            if self.quit.is_set():
                raise RuntimeError('Dienst ist angehalten; kein neuer Start möglich.')
            if action == 'paper-wallet':
                if not self.wallet:
                    self._save(self._engine('paper-wallet', markets={}), 'command-paper-wallet')
                return self.status()
            if action in HOLD_ACTIONS:
                if self.hold is None:
                    raise ValueError('Die Dauerposition gehört zum 100-USDT-Papierprofil.')
                if action in ('hold-enable', 'hold-disable'):
                    self.hold.set_enabled(action == 'hold-enable')
                else:
                    self.hold.set_take_profit(action == 'hold-profit-on')
                return self.status()
            # Ein erneut gesendeter Startwunsch darf laufende Bücher nicht pausieren
            # oder ihren Kerzenstand neu setzen. Auch Störungen/Schließungen bleiben bestehen.
            if action=='start' and self.desired:
                return self.status()
            if action=='full-paper' and self.desired and self.max_positions==8 and self.continuous:
                return self.status()
            previous = (self.desired,self.max_positions,self.continuous)
            try:
                if action == 'stop' and self.hold is not None:
                    self.hold.set_enabled(False)
                self.desired = action in ('start','full-paper')
                if action=='full-paper':
                    self.max_positions=8
                    self.continuous=True
                self._save(self._engine('stop' if action == 'stop' else 'pause'), 'command-' + action)
            except Exception:
                self.desired,self.max_positions,self.continuous = previous
                raise
            self.last_bars = None
        return self.status()

    def _fault(self, message):
        with self.lock:
            old=self.incident
            changed=not old or not old['active'] or old['reason']!=message
            incident={'active':True,'reason':message,'startedAt':old['startedAt'] if old and old['active'] else self.clock(),
                      'changedAt':self.clock(),'recoveredAt':None} if changed else None
            self._save(self._engine('pause'),'fault' if changed else None,incident)
            self.error=message
            self.last_bars=None

    def _analysis_complete(self,result):
        reports=result.get('analysis',{}).get('reports',{}) if result else {}
        return set(reports)==set(self.symbols) and all(r.get('status')=='observed' for r in reports.values())

    def _batch_quotes(self):
        try:
            quotes = self.fetch_quotes(self.symbols)
            complete = isinstance(quotes, dict) and set(quotes) == set(self.symbols)
        except MarketQuoteError as error:
            quotes, complete = error.quotes, False
        except Exception:
            return {}, False
        finally:
            self._worker_checkpoint()
        if not isinstance(quotes, dict):
            return {}, False
        return {symbol: quotes[symbol] for symbol in self.symbols if symbol in quotes}, complete

    def cycle(self):
        with self.lock:
            holding = self.hold is not None and self.hold.has_position
            active = self.continuous or self.desired or holding or any(b['account']['position'] for b in self.arena['books'])
        if not active:
            self.last_tick = self.clock()
            return
        if self.last_tick is not None and self.clock()<self.last_tick:
            self._fault('Systemuhr läuft rückwärts. Keine Ausführung vor dem letzten bestätigten Zeitpunkt; Zeit prüfen.')
            return
        errors = []
        if self.last_tick is not None and self.clock() - self.last_tick > 20000:
            with self.lock:
                self._save(self._engine('pause'))
                self.last_bars = None
        quotes, batch_complete = None, True
        if self.fetch_quotes is not None:
            quotes, batch_complete = self._batch_quotes()
            if not batch_complete:
                errors.append('Öffentliche Sammelkurse nicht vollständig bestätigt.')
        # Jede frische Quote sofort schützen und festschreiben, bevor Kerzen abgerufen werden.
        for symbol in self.symbols:
            try:
                q = quotes[symbol] if quotes is not None else self._fetch_market(symbol, 'quote')
                with self.lock:
                    candidate = {**self.markets, symbol: {**self.markets.get(symbol, {}), 'quote': q}}
                    self._save(self._engine('quote', symbol, candidate))
                    self.markets = candidate
                    if symbol == 'BTCUSDT' and self.hold is not None:
                        now = self.clock()
                        self.hold.apply_quote(q, now, self.desired and batch_complete and now >= self.market_data.retry_until)
            except Exception:
                errors.append(symbol + ': Kurs fehlt oder Berechnung/Speicherung fehlgeschlagen.')
        with self.lock:
            desired = self.desired
        if errors:
            self._fault(' '.join(errors))
            return
        if (desired or self.continuous) and self.last_bars != self.clock() // 60000:
            requested_minute=self.clock()//60000
            # Nicht nachträglich die während eines Ausfalls verpassten Signale ausführen.
            if self.fetch_quotes is not None:
                bars = {}
                for symbol in self.symbols:
                    try:
                        bars[symbol] = self._fetch_market(symbol, 'bars')
                    except Exception:
                        errors.append(symbol + ': Neue Kerzen/Kurse fehlen.')
                        if self.clock() < self.market_data.retry_until:
                            break
                if not errors:
                    # Ein gemeinsamer Ausführungskurs erst NACH Empfang aller Kerzen.
                    quotes, complete = self._batch_quotes()
                    if not complete:
                        errors.append('Neue Sammelkurse nicht vollständig bestätigt.')
                    for symbol in self.symbols:
                        if symbol not in quotes:
                            continue
                        try:
                            with self.lock:
                                candidate = {**self.markets, symbol: {'quote': quotes[symbol], 'rows': bars[symbol]}}
                                self._save(self._engine('quote', symbol, candidate))
                                self.markets = candidate
                        except Exception:
                            errors.append(symbol + ': Neue Kerzen/Kurse fehlen.')
            else:
                for symbol in self.symbols:
                    try:
                        rows = self._fetch_market(symbol, 'bars')
                        # Eigene Fetch-Fixtures behalten die bisherige Einzelabfrage-Reihenfolge.
                        q = self._fetch_market(symbol, 'quote')
                        with self.lock:
                            candidate = {**self.markets, symbol: {'quote': q, 'rows': rows}}
                            self._save(self._engine('quote', symbol, candidate))
                            self.markets = candidate
                    except Exception:
                        errors.append(symbol + ': Neue Kerzen/Kurse fehlen.')
            if errors:
                self._fault(' '.join(errors))
                return
            with self.lock:
                self._engine('validate')
                recovery_ready=not (self.incident and self.incident['active']) or self._analysis_complete(self._engine('scan'))
                if self.desired and recovery_ready:
                    if not self.arena['running']:
                        self._save(self._engine('arm'))
                    else:
                        order=self.symbols[self.market_turn:]+self.symbols[:self.market_turn]
                        for symbol in order:
                            self._save(self._engine('bars', symbol))
                        self.market_turn=(self.market_turn+1)%len(self.symbols)
                # Nur Minuten als geladen markieren, für die alle Märkte wirklich eine geschlossene Kerze lieferten.
                received_minute=min((max(int(float(r[6])) for r in self.markets[s]['rows'] if float(r[6])<self.clock())+1)//60000 for s in self.symbols)
                self.last_bars=min(requested_minute,received_minute)
        with self.lock:
            result=self._engine('scan') if self.markets and all(self.markets.get(symbol,{}).get('rows') for symbol in self.symbols) else None
            complete = self._analysis_complete(result)
            if self.incident and self.incident['active'] and complete:
                incident={**self.incident,'active':False,'recoveredAt':self.clock()}
                self._save(result or self._engine('init'),'recovered',incident)
            elif result is not None:
                self._save(result)
            self.error = self.incident['reason'] if self.incident and self.incident['active'] else ''
            self.last_tick = self.clock()

    def status(self):
        with self.lock:
            now = self.clock()
            # Keine neue Node-Instanz pro Browser-Poll; unverarbeitete Kurse nie als gültig behaupten.
            books = []
            net, fees, trades, unknown = 0, 0, 0, 0
            for b in self.arena['books']:
                a, p = b['account'], b['account']['position']
                value = a['cash'] - 10000
                q = self.markets.get(b['symbol'], {}).get('quote')
                fresh = q and 0 <= now - q['bookRequestedAt'] <= 10000 and 0 <= now - q['time'] <= 10000
                open_net = 0
                closed_net = value + (p['amount'] * 0.0005 if p else 0)
                if p:
                    if fresh:
                        price = q['bid'] if p['side'] == 'long' else q['ask']
                        open_net = ((price - p['entry']) * p['quantity'] * (1 if p['side'] == 'long' else -1)
                                    - price * p['quantity'] * 0.0005 - p['amount'] * 0.0005)
                        value = closed_net + open_net
                    else:
                        value = None; open_net = None; unknown += 1
                if value is not None:
                    net += value
                fees += b['totals']['fees'] + (p['amount'] * 0.0005 if p else 0)
                trades += b['totals']['count']
                books.append({'symbol': b['symbol'], 'strategy': b['strategy'], 'net': value,
                              'position': p, 'pendingClose': b['pendingClose'], 'openNet': open_net, 'closedNet': closed_net,
                              'quote': dict(q) if fresh else None, 'seen': b['seen'], 'trades': b['totals']['count'], 'decision': b['lastDecision']})
            events = self.db.execute('SELECT id,time,type,payload FROM journal ORDER BY id DESC LIMIT 30').fetchall()
            count, last_id = self.db.execute('SELECT COUNT(*),COALESCE(MAX(id),0) FROM journal').fetchone()
            filtered = self.db.execute("SELECT COUNT(*) FROM journal WHERE type='filter'").fetchone()[0]
            market_health = {}
            for symbol in self.symbols:
                q = self.markets.get(symbol, {}).get('quote')
                stamps = [b['seen'] for b in self.arena['books'] if b['symbol']==symbol and b['seen'] is not None]
                market_health[symbol] = {'bookRequestedAt': q['bookRequestedAt'] if q else None,
                                         'signalCandle': max(stamps) if stamps else None}
            heartbeat_age = None if self.last_tick is None else now-self.last_tick
            health = {'serverTime': now, 'lastCheck': self.last_tick,
                      'state': 'stopped' if self.quit.is_set() else 'waiting' if heartbeat_age is None else
                               'delayed' if heartbeat_age<0 or heartbeat_age>20000 else 'recent',
                      'markets': market_health, 'filteredSignals': filtered}
            analysis_age = None if self.analysis is None else now-self.analysis['createdAt']
            analysis_fresh = self.analysis_live and analysis_age is not None and 0<=analysis_age<=10000 and self.last_tick is not None and 0<=now-self.last_tick<=20000 and not self.error and not self.quit.is_set()
            daily_risk = self.daily_risk
            if daily_risk and daily_risk['day'] != time.strftime('%Y-%m-%d', time.gmtime(now / 1000)):
                daily_risk = None
            return {'available': True, 'paperOnly': True, 'profile': self.profile, 'health':health, 'wallet': self.wallet,
                    'dailyRisk': dict(daily_risk) if daily_risk else None,
                    'dauerposition': self.hold.status(self.markets.get('BTCUSDT', {}).get('quote'), now) if self.hold is not None else None,
                    'settings':json.loads(encode(self.settings)),'settingsHash':self.settings_hash,
                    'continuousAnalysis':self.continuous,'analysis':self.analysis,'analysisCycles':self.analysis_cycles,'analysisFresh':analysis_fresh, 'parallel':dict(self.parallel), 'desiredRunning': self.desired,
                    'incident':dict(self.incident) if self.incident else None,
                    'running': self.arena['running'], 'pendingClosures': sum(b['pendingClose'] for b in self.arena['books']), 'lastTick': self.last_tick, 'error': self.error,
                    'retryUntil': self.market_data.retry_until, 'net': None if unknown else net,
                    'fees': fees, 'closedTrades': trades, 'books': books, 'journalCount': count,
                    'journalLastId': last_id,
                    'events': [{'id': r[0], 'time': r[1], 'type': r[2], 'data': json.loads(r[3])} for r in events]}

    def configuration(self, fingerprint):
        if not isinstance(fingerprint,str) or not re.fullmatch(r'[a-f0-9]{64}',fingerprint):
            raise ValueError('Ungültiger Konfigurationsfingerabdruck.')
        with self.lock:
            row=self.db.execute('SELECT payload FROM configurations WHERE hash=?',(fingerprint,)).fetchone()
            if row and hashlib.sha256(row[0].encode('utf-8')).hexdigest()!=fingerprint:
                raise RuntimeError('Gespeicherte Konfiguration stimmt nicht mit ihrem Fingerabdruck überein.')
            return {'settingsHash':fingerprint,'settings':json.loads(row[0])} if row else None

    def performance(self):
        # Eigener WAL-Leseschnappschuss: keine lange Handelssperre und keine Änderungen.
        started=time.monotonic()
        with closing(sqlite3.connect(self.db_path.as_uri()+'?mode=ro',uri=True,timeout=2)) as reader:
            try:
                reader.execute('BEGIN')
                through=reader.execute('SELECT COALESCE(MAX(id),0) FROM journal').fetchone()[0]
                state=json.loads(reader.execute('SELECT payload FROM state WHERE id=1').fetchone()[0])
                expected={(b['symbol'],b['strategy']):b['totals']['count'] for b in state['books']}
                expected_net={}
                configurations={}
                for book in state['books']:
                    account=book['account'];position=account['position'];fee=0
                    if position:
                        fingerprint=position.get('entrySettingsHash')
                        if fingerprint not in configurations:
                            row=reader.execute('SELECT payload FROM configurations WHERE hash=?',(fingerprint,)).fetchone() if isinstance(fingerprint,str) else None
                            if row and hashlib.sha256(row[0].encode('utf-8')).hexdigest()!=fingerprint:
                                raise RuntimeError('Konfiguration im Abschlussbericht unbestätigt.')
                            configurations[fingerprint]=json.loads(row[0]) if row else None
                        configuration=configurations[fingerprint]
                        fee=configuration['costs']['feePerSide']*position['amount'] if configuration else None
                    expected_net[(book['symbol'],book['strategy'])]=account['cash']+fee-self.settings['initialPaperCashPerAccount'] if fee is not None else None
                cursor=reader.execute("SELECT id,payload FROM journal WHERE type='exit' AND id<=? ORDER BY id",(through,))
                def events():
                    while True:
                        rows=cursor.fetchmany(500)
                        if not rows:return
                        if time.monotonic()-started>8:raise RuntimeError('Abschlussbericht zu groß für die Online-Auswertung.')
                        for journal_id,payload in rows:yield journal_id,json.loads(payload)
                return performance_report(events(),expected,self.profile,self.clock(),through,expected_net)
            finally:
                reader.rollback()

    def trade_page(self,before=None,through=None):
        for value in (before,through):
            if value is not None and (type(value) is not int or not 0<=value<=9223372036854775807):
                raise ValueError('Ungültige Abschlussseite.')
        with closing(sqlite3.connect(self.db_path.as_uri()+'?mode=ro',uri=True,timeout=2)) as reader:
            try:
                reader.execute('BEGIN')
                last=reader.execute('SELECT COALESCE(MAX(id),0) FROM journal').fetchone()[0]
                through=last if through is None else through
                if through>last:raise ValueError('Journalstand nicht mehr vorhanden. Neu laden.')
                cursor=through if before is None else min(through,before-1)
                rows=reader.execute("SELECT id,time,payload FROM journal WHERE type='exit' AND id<=? ORDER BY id DESC LIMIT 51",(cursor,)).fetchall()
                total=reader.execute("SELECT COUNT(*) FROM journal WHERE type='exit' AND id<=?",(through,)).fetchone()[0]
                state=json.loads(reader.execute('SELECT payload FROM state WHERE id=1').fetchone()[0])
                expected=sum(b['totals']['count'] for b in state['books'])
                items=[]
                for journal_id,stamp,raw in rows[:50]:
                    try:
                        payload=json.loads(raw);trade=validated_trade(payload)
                        items.append({'id':journal_id,'time':stamp,'valid':True,'trade':trade})
                    except (ValueError,TypeError,KeyError):
                        items.append({'id':journal_id,'time':stamp,'valid':False,'trade':None,'issue':'Abschlussdaten nicht bestätigt.'})
                return {'format':'aban-paper-trades','paperOnly':True,'profile':self.profile,'throughId':through,
                        'createdAt':self.clock(),'totalRecords':total,'expectedClosedAtRead':expected,
                        'items':items,'nextBefore':items[-1]['id'] if len(rows)>50 else None}
            finally:reader.rollback()

    def journal_page(self, after=0):
        with self.lock:
            rows = self.db.execute('SELECT id,time,type,payload FROM journal WHERE id>? ORDER BY id LIMIT 500', (after,)).fetchall()
            return {'events': [{'id': r[0], 'time': r[1], 'type': r[2], 'data': json.loads(r[3])} for r in rows],
                    'nextAfter': rows[-1][0] if rows else after}

    def start_thread(self):
        def loop():
            self._watchdog = SystemdWatchdog.from_environment()
            while not self.quit.is_set():
                self._worker_checkpoint()
                try:
                    self.cycle()
                except Exception:
                    try:
                        self._fault('Dienstfehler: Einstiege pausiert; Datenbank und Berechnung prüfen.')
                    except Exception:
                        self.error = 'Speicher-/Berechnungsfehler: Dienst angehalten. Schutz kann nicht bestätigt werden.'
                        self.quit.set()
                self._worker_checkpoint()
                self.quit.wait(5)
        self.thread = threading.Thread(target=loop, name='papier-autobot', daemon=True)
        self.thread.start()

    def close(self):
        self.quit.set()
        if self.thread:
            self.thread.join()  # Laufende begrenzte Abrufe/Commits abschließen, Sperre bis dahin behalten.
        self.db.close()
        self.owner.close()
