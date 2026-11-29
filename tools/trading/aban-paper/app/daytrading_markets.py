"""Öffentliche Spot-Marktauswahl: keine Anmeldung und keine Orders."""
import json
import math
import time
import urllib.parse
import urllib.request
import urllib.error
from email.utils import parsedate_to_datetime

BASE_SYMBOLS=('BTCUSDT','ETHUSDT')
MORE_SYMBOLS=BASE_SYMBOLS+('SOLUSDT','BNBUSDT','XRPUSDT','DOGEUSDT')
SUPPORTED_SYMBOLS=MORE_SYMBOLS+('ADAUSDT','AVAXUSDT','LINKUSDT','DOTUSDT','LTCUSDT','BCHUSDT','TRXUSDT','XLMUSDT','NEARUSDT','UNIUSDT','ATOMUSDT','AAVEUSDT','SHIBUSDT','SUIUSDT')
MIN_VOLUME=10_000_000  # SETZUNG: USDT-Umsatz der letzten 24 Stunden, kein Gewinnfilter.


class MarketScanThrottle(RuntimeError):
    def __init__(self,header=None):
        now=time.time()*1000
        try:
            seconds=float(header)
            if not math.isfinite(seconds) or seconds<0:raise ValueError()
            deadline=now+seconds*1000
        except (ValueError,TypeError):
            try:deadline=parsedate_to_datetime(header).timestamp()*1000
            except (ValueError,TypeError,AttributeError,OverflowError):deadline=now+120000
        self.retry_until=max(now+1000,deadline) if math.isfinite(deadline) and deadline<=8640000000000000 else now+120000
        super().__init__('Marktscan gedrosselt. Anbieter-Wartefrist gilt auch für bekannte Papiermärkte.')


def select_markets(exchange,tickers,limit=12,now=None):
    now=time.time()*1000 if now is None else now
    if type(limit) is not int or not 2<=limit<=20:raise ValueError('Ungültige Marktgrenze.')
    if not isinstance(exchange,dict) or not isinstance(exchange.get('symbols'),list) or not isinstance(tickers,list):
        raise ValueError('Öffentliche Marktliste nicht bestätigt.')
    active=set()
    for item in exchange['symbols']:
        if not isinstance(item,dict):continue
        symbol=item.get('symbol')
        if symbol in SUPPORTED_SYMBOLS and item.get('status')=='TRADING' and item.get('quoteAsset')=='USDT' and item.get('isSpotTradingAllowed') is True:
            active.add(symbol)
    volumes={}
    for item in tickers:
        if not isinstance(item,dict):continue
        symbol=item.get('symbol')
        if symbol not in active:continue
        stamp=item.get('closeTime')
        if type(stamp) not in (int,float) or not math.isfinite(stamp) or not 0<=now-stamp<=120000:continue
        if symbol in volumes:raise ValueError('Doppelte Umsatzdaten.')
        try:volume=float(item['quoteVolume'])
        except (KeyError,ValueError,TypeError):continue
        if math.isfinite(volume) and volume>=MIN_VOLUME:volumes[symbol]=volume
    if any(s not in volumes for s in BASE_SYMBOLS):raise ValueError('BTC-/ETH-Marktdaten oder Mindestumsatz nicht bestätigt.')
    ranked=sorted((s for s in volumes if s not in BASE_SYMBOLS),key=lambda s:(-volumes[s],s))
    return BASE_SYMBOLS+tuple(ranked[:limit-2])


def _get(route):
    request=urllib.request.Request('https://data-api.binance.vision/api/v3/'+route,headers={'User-Agent':'ABAN-Paper-Market-Scan/1'})
    try:
        with urllib.request.urlopen(request,timeout=15) as response:
            data=response.read(16*1024*1024+1)
    except urllib.error.HTTPError as error:
        if error.code in (418,429):raise MarketScanThrottle(error.headers.get('Retry-After') if error.headers else None) from None
        raise RuntimeError('Öffentliche Marktauswahl nicht erreichbar. Kein Marktwechsel.') from None
    except (OSError,TimeoutError):raise RuntimeError('Öffentliche Marktauswahl nicht erreichbar. Kein Marktwechsel.') from None
    if len(data)>16*1024*1024:raise ValueError('Marktdaten zu groß.')
    return json.loads(data,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('Ungültige Zahl.')))


def discover_markets():
    exchange=_get('exchangeInfo')
    # Offizielle Einzelabfrage für die tatsächlich verfügbaren Kandidaten.
    candidates=[s for s in SUPPORTED_SYMBOLS if any(isinstance(x,dict) and x.get('symbol')==s for x in exchange.get('symbols',[]))]
    if not candidates:raise ValueError('Keine bestätigten Kandidaten.')
    query=urllib.parse.urlencode({'symbols':json.dumps(candidates,separators=(',',':'))})
    return select_markets(exchange,_get('ticker/24hr?'+query))
