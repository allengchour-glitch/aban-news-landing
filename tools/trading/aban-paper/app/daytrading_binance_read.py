"""Opt-in: echte Binance-Spot-Daten lesen; keinerlei Ordermethoden."""
import hashlib
import hmac
import json
import math
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from decimal import Decimal
from email.utils import parsedate_to_datetime


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def number(value):
    text = str(value)
    if len(text) > 64 or not Decimal(text).is_finite() or Decimal(text) < 0:
        raise ValueError('Ungültiger Betrag.')
    return text


def failure(error):
    if isinstance(error, urllib.error.HTTPError):
        code=None
        try:
            raw=error.read(4097)
            if len(raw)<=4096:
                body=json.loads(raw)
                code=body.get('code') if isinstance(body,dict) else None
        except Exception:
            pass
        finally:
            error.close()
        if error.code in (418,429):
            return 'rate-limit','Binance begrenzt die Abrufe. Wartefrist einhalten.'
        if code == -1021:
            return 'clock','Binance hat den Zeitstempel abgelehnt. Lokale Uhr und Verbindungsverzögerung prüfen.'
        if code == -1022:
            return 'signature','Binance hat die Signatur abgelehnt. Lokales Schlüsselpaar prüfen.'
        if error.code in (401,403) or code in (-2014,-2015):
            return 'access','Binance hat den Lesezugriff abgelehnt. Schlüssel, Leserechte und erlaubte IP prüfen.'
        if error.code == 451:
            return 'restricted','Binance meldet eine Zugriffsbeschränkung. Verfügbarkeit für deinen Standort prüfen.'
        return 'http','Binance-Konto momentan nicht erreichbar. Später erneut abrufen.'
    if isinstance(error,(urllib.error.URLError,TimeoutError,ConnectionError)):
        return 'network','Binance-Verbindung fehlgeschlagen. Netzwerk und lokale Verbindung prüfen.'
    return 'response','Binance-Kontoantwort nicht vollständig bestätigt. Keine Kontowerte übernommen.'


class BinanceRead:
    def __init__(self, enabled=False, env=None, opener=None):
        env = os.environ if env is None else env
        self.enabled = enabled
        self.key = env.get('BINANCE_READ_API_KEY', '')
        self.secret = env.get('BINANCE_READ_API_SECRET', '')
        self.opener = opener or urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
        self.lock = threading.Lock()
        self.cached = None
        self.next_read = 0

    def _get(self, path, params=None, signed=False):
        if path not in ('/api/v3/time', '/api/v3/account', '/api/v3/openOrders', '/api/v3/myTrades'):
            raise ValueError('Nur freigegebene Leseendpunkte.')
        params = dict(params or {})
        if signed:
            params.update(timestamp=self.server_time + int((time.monotonic()-self.synced)*1000), recvWindow=5000)
        query = urllib.parse.urlencode(params)
        if signed:
            query += '&signature=' + hmac.new(self.secret.encode(), query.encode(), hashlib.sha256).hexdigest()
        req = urllib.request.Request('https://api.binance.com'+path+('?' + query if query else ''),
                                     headers={'X-MBX-APIKEY': self.key} if signed else {}, method='GET')
        with self.opener.open(req, timeout=4) as response:
            raw = response.read(2*1024*1024+1)
        if len(raw)>2*1024*1024:
            raise ValueError('Antwort zu groß.')
        return json.loads(raw)

    def snapshot(self):
        base = {'mode':'binance-live-spot-readonly', 'ordersEnabled':False, 'scope':['BTCUSDT','ETHUSDT']}
        if not self.enabled:
            return {**base,'available':False,'error':'Live-Kontoanzeige nicht aktiviert (--binance-live-anzeige).'}
        if not self.key or not self.secret:
            return {**base,'available':False,'error':'Lokale BINANCE_READ_API_KEY und BINANCE_READ_API_SECRET fehlen.'}
        with self.lock:
            if self.cached is not None and time.monotonic()<self.next_read:
                return self._cached_response()
            try:
                started = int(time.time()*1000)
                sync=self._get('/api/v3/time')
                if type(sync.get('serverTime')) is not int or sync['serverTime']<=0:
                    raise ValueError('Börsenzeit unbekannt.')
                self.server_time=sync['serverTime']; self.synced=time.monotonic()
                account=self._get('/api/v3/account',signed=True)
                balances=[]
                for row in account['balances']:
                    free,locked=number(row['free']),number(row['locked'])
                    asset=row['asset']
                    if not isinstance(asset,str) or not asset.isalnum() or len(asset)>30:
                        raise ValueError('Asset unbekannt.')
                    if Decimal(free)+Decimal(locked)>0:
                        balances.append({'asset':asset,'free':free,'locked':locked})
                orders=[]; trades=[]
                for symbol in base['scope']:
                    for path,target,fields in (
                        ('/api/v3/openOrders',orders,('price','origQty','executedQty')),
                        ('/api/v3/myTrades',trades,('price','qty','commission'))):
                        rows=self._get(path,{'symbol':symbol,**({'limit':20} if target is trades else {})},signed=True)
                        for row in rows:
                            if row.get('symbol')!=symbol:
                                raise ValueError('Markt falsch zugeordnet.')
                            item={'symbol':symbol,**{field:number(row[field]) for field in fields}}
                            if target is orders:
                                if row['side'] not in ('BUY','SELL') or not isinstance(row['type'],str):
                                    raise ValueError('Order unbekannt.')
                                item.update(side=row['side'],type=row['type'])
                            else:
                                if type(row['isBuyer']) is not bool or type(row['time']) is not int:
                                    raise ValueError('Ausführung unbekannt.')
                                item.update(side='BUY' if row['isBuyer'] else 'SELL',time=row['time'],commissionAsset=row['commissionAsset'])
                            target.append(item)
                self.cached={**base,'available':True,'requestedAt':started,'receivedAt':int(time.time()*1000),
                             'balances':balances,'openOrders':orders,'recentTrades':sorted(trades,key=lambda x:x['time'],reverse=True),
                             'note':'Spot-Bestände; keine Futures/Short-Positionen. Letzte 20 Ausführungen je Markt, kein vollständiger Gewinnbericht.'}
                self.next_read=time.monotonic()+30
            except Exception as error:
                wait=30
                if isinstance(error,urllib.error.HTTPError) and error.code in (418,429):
                    wait=300
                    retry=str(error.headers.get('Retry-After','') if error.headers else '').strip()
                    try:
                        candidate=int(retry) if retry.isdigit() else int(parsedate_to_datetime(retry).timestamp()-time.time())
                        if not 0<=candidate<=8640000000000:
                            raise ValueError('Wartefrist nicht darstellbar.')
                        wait=max(60,candidate)
                    except (ValueError,TypeError,OverflowError):
                        pass
                error_code,message=failure(error)
                self.next_read=time.monotonic()+wait
                self.cached={**base,'available':False,'error':message,'errorCode':error_code,
                             'retryAfterSeconds':wait}
            return self._cached_response()

    def _cached_response(self):
        remaining=max(0,math.ceil(self.next_read-time.monotonic()))
        return {**self.cached, **({'retryAfterSeconds':remaining} if not self.cached['available'] else {'nextRefreshAfterSeconds':remaining})}
