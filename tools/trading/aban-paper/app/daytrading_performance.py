"""Reiner Abschlussbericht aus einem konsistenten Papierjournal-Schnappschuss."""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import math
from daytrading_markets import SUPPORTED_SYMBOLS
import re

SYMBOLS=('BTCUSDT','ETHUSDT')
PAPER_SYMBOLS=SYMBOLS+('SOLUSDT','BNBUSDT','XRPUSDT','DOGEUSDT')
STRATEGIES=('cross','breakout','pullback','reversion')
HISTORY_DAYS=366
try:ZURICH=ZoneInfo('Europe/Zurich')
except ZoneInfoNotFoundError:ZURICH=None


def finite(value):
    if type(value) not in (int,float):return False
    try:return math.isfinite(value)
    except OverflowError:return False


def positive(value):
    return finite(value) and value>0


def local_day(milliseconds,zone):
    if not finite(milliseconds) or milliseconds<0:
        raise ValueError('Berichtszeit nicht bestätigt.')
    try:return datetime.fromtimestamp(milliseconds/1000,timezone.utc).astimezone(zone).date()
    except (ValueError,OverflowError,OSError):raise ValueError('Berichtszeit außerhalb des Kalenderbereichs.') from None


class ClosedHistory:
    """Höchstens 366 lokale Tage; ältere Abschlüsse nur als Übertrag sammeln."""
    def __init__(self,created_at):
        self.zone=ZURICH
        self.end=local_day(created_at,self.zone or timezone.utc)
        self.floor=self.end-timedelta(days=HISTORY_DAYS-1)
        self.first=None
        self.opening={'count':0,'net':0.,'fees':0.}
        self.days={}

    def add(self,trade):
        if self.zone is None:return
        day=local_day(trade['closed'],self.zone)
        self.first=day if self.first is None else min(self.first,day)
        target=self.opening if day<self.floor else self.days.setdefault(day,{'count':0,'net':0.,'fees':0.})
        target['count']+=1;target['net']+=trade['net'];target['fees']+=trade['fees']
        if not finite(target['net']) or not finite(target['fees']):
            raise ValueError('Tagesergebnis enthält einen Zahlenüberlauf.')

    def finish(self,journal_complete,cash_matched):
        complete=journal_complete and cash_matched and self.zone is not None
        result={'format':'aban-paper-closed-history','version':1,'timezone':'Europe/Zurich',
                'scope':'closed-trades-only','complete':complete,'maxDays':HISTORY_DAYS,
                'startDate':None,'endDate':None,'openingNet':None,'openingCount':None,'openingFees':None,
                'days':[],'months':[],
                'reason':None if complete else 'journal-incomplete' if not journal_complete else 'cash-unreconciled' if not cash_matched else 'timezone-unavailable',
                'zeroDaysMean':'no-recorded-closed-trades'}
        if not complete:return result
        start=max(self.floor,self.first or self.end)
        cumulative=self.opening['net'];months={};days=[]
        for offset in range((self.end-start).days+1):
            day=start+timedelta(days=offset)
            value=self.days.get(day,{'count':0,'net':0.,'fees':0.})
            cumulative+=value['net']
            if not finite(cumulative):raise ValueError('Gewinnverlauf enthält einen Zahlenüberlauf.')
            days.append({'date':day.isoformat(),**value,'cumulativeNet':cumulative})
            month=day.strftime('%Y-%m')
            target=months.setdefault(month,{'month':month,'count':0,'net':0.,'fees':0.,'cumulativeNet':cumulative,
                                            'partial':day.day!=1 or month==self.end.strftime('%Y-%m')})
            target['count']+=value['count'];target['net']+=value['net'];target['fees']+=value['fees']
            target['cumulativeNet']=cumulative
            if not finite(target['net']) or not finite(target['fees']):
                raise ValueError('Monatsergebnis enthält einen Zahlenüberlauf.')
        result.update(startDate=start.isoformat(),endDate=self.end.isoformat(),
                      openingNet=self.opening['net'],openingCount=self.opening['count'],openingFees=self.opening['fees'],
                      days=days,months=list(months.values()))
        return result


def bucket(symbol=None,strategy=None):
    return {'symbol':symbol,'strategy':strategy,'count':0,'wins':0,'losses':0,'flat':0,'knownNet':0.,
            'knownFees':0.,'positiveNet':0.,'negativeNet':0.,'holdingMs':0.,'worstTrade':None,'bestTrade':None,
            'lossStreak':0,'maxLossStreak':0,'missingEntrySettings':0,'firstEntry':None,'lastExit':None}


def record(stats,trade):
    net=trade['net'];stats['count']+=1;stats['knownNet']+=net;stats['knownFees']+=trade['fees']
    stats['wins']+=net>0;stats['losses']+=net<0;stats['flat']+=net==0
    stats['positiveNet']+=max(0,net);stats['negativeNet']+=max(0,-net)
    stats['lossStreak']=stats['lossStreak']+1 if net<0 else 0
    stats['maxLossStreak']=max(stats['maxLossStreak'],stats['lossStreak'])
    stats['holdingMs']+=trade['closed']-trade['time']
    stats['worstTrade']=net if stats['worstTrade'] is None else min(stats['worstTrade'],net)
    stats['bestTrade']=net if stats['bestTrade'] is None else max(stats['bestTrade'],net)
    reference=trade.get('entrySettingsHash')
    stats['missingEntrySettings']+=not (isinstance(reference,str) and bool(re.fullmatch(r'[a-f0-9]{64}',reference)))
    stats['firstEntry']=trade['time'] if stats['firstEntry'] is None else min(stats['firstEntry'],trade['time'])
    stats['lastExit']=trade['closed'] if stats['lastExit'] is None else max(stats['lastExit'],trade['closed'])
    if any(not math.isfinite(stats[name]) for name in ('knownNet','knownFees','positiveNet','negativeNet','holdingMs')):
        raise ValueError('Abschlussbericht enthält einen Zahlenüberlauf.')


def finish(stats,complete):
    result=dict(stats)
    result['complete']=complete
    if not complete:
        for name in ('worstTrade','bestTrade','lossStreak','maxLossStreak'):result[name]=None
    result['closedNet']=stats['knownNet'] if complete else None
    result['modeledClosedFees']=stats['knownFees'] if complete else None
    result['winRate']=stats['wins']/stats['count'] if complete and stats['count'] else None
    result['meanNet']=stats['knownNet']/stats['count'] if complete and stats['count'] else None
    factor=stats['positiveNet']/stats['negativeNet'] if complete and stats['negativeNet'] else None
    result['profitFactor']=factor if factor is None or math.isfinite(factor) else None
    result['meanHoldingMinutes']=stats['holdingMs']/stats['count']/60000 if complete and stats['count'] else None
    return result


def validated_trade(payload):
    key=(payload.get('symbol'),payload.get('strategy')) if isinstance(payload,dict) else (None,None)
    trade=payload.get('trade') if isinstance(payload,dict) else None
    if key not in {(symbol,strategy) for symbol in SUPPORTED_SYMBOLS for strategy in STRATEGIES} or not isinstance(trade,dict):raise ValueError('Zuordnung oder Abschluss fehlt')
    if trade.get('symbol')!=key[0] or trade.get('strategy')!=key[1] or trade.get('side') not in ('long','short'):
        raise ValueError('Widersprüchliche Zuordnung')
    if not all(positive(trade.get(k)) for k in ('entry','exit','amount','quantity')) or not finite(trade.get('net')) or not finite(trade.get('fees')) or trade['fees']<0:
        raise ValueError('Netto, Gebühren oder Menge fehlen')
    if not all(finite(trade.get(k)) and 0<=trade[k]<=8640000000000000 for k in ('time','closed')) or trade['closed']<trade['time']:
        raise ValueError('Abschlusszeit ungültig')
    nominal=trade['entry']*trade['quantity']
    calculated=(trade['exit']-trade['entry'])*trade['quantity']*(1 if trade['side']=='long' else -1)-trade['fees']
    if not finite(nominal) or abs(nominal-trade['amount'])>max(1,trade['amount'])*1e-8 or not finite(calculated) or abs(calculated-trade['net'])>max(1,abs(calculated),abs(trade['net']))*1e-8:
        raise ValueError('Netto oder Menge widerspricht der Ausführung')
    return trade


def performance_report(events,expected,profile,created_at,through_id,expected_net=None):
    """events = (journal-id, decoded payload), nur Exit-Ereignisse in stabiler ID-Reihenfolge."""
    history=ClosedHistory(created_at)
    symbols={key[0] for key in expected}
    if not set(SYMBOLS)<=symbols or not symbols<=set(SUPPORTED_SYMBOLS):raise ValueError('Unbekannte Berichtsmärkte.')
    keys={(symbol,strategy) for symbol in symbols for strategy in STRATEGIES}
    if set(expected)!=keys or any(type(n) is not int or n<0 for n in expected.values()):
        raise ValueError('Erwartete Abschlusszähler sind unvollständig.')
    books={key:bucket(*key) for key in sorted(keys)}
    invalid={key:0 for key in keys};unassigned=0;exit_events=0;issues=[];previous_id=0
    for journal_id,payload in events:
        if type(journal_id) is not int or journal_id<=previous_id or journal_id>through_id:
            raise ValueError('Abschlussjournal ist nicht eindeutig geordnet.')
        previous_id=journal_id;exit_events+=1
        key=(payload.get('symbol'),payload.get('strategy')) if isinstance(payload,dict) else (None,None)
        trade=payload.get('trade') if isinstance(payload,dict) else None
        try:
            trade=validated_trade(payload)
            if key not in keys:raise ValueError('Abschluss gehört nicht zum gespeicherten Marktumfang.')
            if trade['closed']>created_at:raise ValueError('Abschluss liegt nach dem Berichtszeitpunkt.')
        except (ValueError,TypeError,KeyError) as error:
            if key in books:invalid[key]+=1
            else:unassigned+=1
            if len(issues)<20:issues.append({'journalId':journal_id,'reason':str(error)})
            continue
        record(books[key],trade)
        history.add(trade)
    if expected_net is not None and set(expected_net)!=keys:raise ValueError('Kontostandsabgleich unvollständig.')
    results=[]
    for key,stats in books.items():
        ledger_complete=not invalid[key] and stats['count']==expected[key] and not unassigned
        balance=expected_net.get(key) if expected_net is not None else None
        balance_match=(abs(stats['knownNet']-balance)<=max(1,abs(balance),abs(stats['knownNet']))*1e-8) if finite(balance) else None
        complete=ledger_complete and (expected_net is None or balance_match is True)
        results.append({**finish(stats,complete),'expectedCount':expected[key],'invalidEvents':invalid[key],
                        'balanceMatched':balance_match,'expectedClosedNet':balance})
    complete=not unassigned and all(b['complete'] for b in results)
    total=bucket()
    # Summen über unabhängige Konten; keine willkürliche Verlustserie über gleichzeitige Konten behaupten.
    for stats in books.values():
        for name in ('count','wins','losses','flat','knownNet','knownFees','positiveNet','negativeNet','holdingMs','missingEntrySettings'):
            total[name]+=stats[name]
        if stats['count']:
            total['worstTrade']=stats['worstTrade'] if total['worstTrade'] is None else min(total['worstTrade'],stats['worstTrade'])
            total['bestTrade']=stats['bestTrade'] if total['bestTrade'] is None else max(total['bestTrade'],stats['bestTrade'])
            total['firstEntry']=stats['firstEntry'] if total['firstEntry'] is None else min(total['firstEntry'],stats['firstEntry'])
            total['lastExit']=stats['lastExit'] if total['lastExit'] is None else max(total['lastExit'],stats['lastExit'])
    if any(not finite(total[n]) for n in ('knownNet','knownFees','positiveNet','negativeNet','holdingMs')):
        raise ValueError('Gesamtergebnis enthält einen Zahlenüberlauf.')
    summary=finish(total,complete);summary.pop('lossStreak');summary.pop('maxLossStreak')
    summary['maxLossStreakPerBook']=max(b['maxLossStreak'] for b in results) if complete else None
    journal_complete=not unassigned and all(not invalid[key] and stats['count']==expected[key] for key,stats in books.items())
    cash_matched=expected_net is not None and all(b['balanceMatched'] is True for b in results)
    return {'format':'aban-paper-performance','version':1,'paperOnly':True,'profile':profile,'createdAt':created_at,
            'throughJournalId':through_id,'scope':'all-persisted-exit-events','complete':complete,
            'exitEvents':exit_events,'unassignedEvents':unassigned,'issues':issues,'summary':summary,'books':results,
            'history':history.finish(journal_complete,cash_matched),
            'limits':{'openPositionsIncluded':False,'equityDrawdownComputed':False,'independentProfitabilityConfirmed':False,
                      'lossStreakScope':'each-independent-paper-account','zeroNetResetsLossStreak':True,
                      'stateCashReconciled':cash_matched,
                      'feesAlreadyIncludedInNet':True,'profitFactorUsesNetTrades':True}}
