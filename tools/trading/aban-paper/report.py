#!/usr/bin/env python3
"""Tagesauswertung aus einem SQLite-Leseschnappschuss; keine Botsteuerung."""
from __future__ import annotations
import argparse
from contextlib import contextmanager
from datetime import date, datetime, time as day_time, timedelta, timezone
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import time
from zoneinfo import ZoneInfo

PROFILE = 'scalping-aggressiv-v1'
ZONE = ZoneInfo('Europe/Zurich')
DEFAULT_APP = Path('/opt/aban-paper/current')
DEFAULT_DB = Path('/var/lib/aban-paper/scalping-aggressiv-v1.sqlite3')
DEFAULT_OUTPUT = Path('/var/lib/aban-paper/reports')
MAX_ROWS = 200000
MAX_SECONDS = 20
MAX_READ_BYTES = 64*1024*1024
HASH = re.compile(r'[a-f0-9]{64}')


class ReportError(RuntimeError):
    """Nur feste Codes; keine Rohdaten oder SQL-Fehlermeldungen veröffentlichen."""


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def decode(raw):
    if not isinstance(raw, str) or len(raw.encode('utf-8')) > 8 * 1024 * 1024:
        raise ReportError('PAYLOAD_INVALID')
    try:
        return json.loads(raw, parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
    except (ValueError, RecursionError):
        raise ReportError('PAYLOAD_INVALID') from None


def day_window(selected=None, now=None):
    now = datetime.now(timezone.utc) if now is None else now
    if now.tzinfo is None:
        raise ReportError('CLOCK_INVALID')
    last = now.astimezone(ZONE).date() - timedelta(days=1)
    try:
        chosen = date.fromisoformat(selected) if selected is not None else last
    except (ValueError, TypeError):
        raise ReportError('DATE_INVALID') from None
    if chosen > last:
        raise ReportError('DAY_NOT_COMPLETE')
    start = datetime.combine(chosen, day_time(), ZONE).astimezone(timezone.utc)
    end = datetime.combine(chosen + timedelta(days=1), day_time(), ZONE).astimezone(timezone.utc)
    return chosen.isoformat(), int(start.timestamp()*1000), int(end.timestamp()*1000), chosen == last


def load_performance(app):
    source = Path(app).resolve() / 'daytrading_performance.py'
    if not source.is_file():
        raise ReportError('PERFORMANCE_MODULE_MISSING')
    # Ausschließlich reine Berichtsfunktionen; PaperService wird niemals importiert.
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(source.parent))
    try:
        spec = importlib.util.spec_from_file_location('_aban_daily_performance', source)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.pop(0)


@contextmanager
def read_snapshot(database, seconds=MAX_SECONDS):
    path = Path(database).resolve()
    if not path.is_file():
        raise ReportError('DATABASE_MISSING')
    deadline = time.monotonic() + seconds
    connection = sqlite3.connect(path.as_uri()+'?mode=ro', uri=True, timeout=2)
    try:
        connection.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 8*1024*1024)
        connection.execute('PRAGMA query_only=ON')
        connection.execute('PRAGMA busy_timeout=2000')
        connection.set_progress_handler(lambda: int(time.monotonic() > deadline), 1000)
        connection.execute('BEGIN')
        yield connection, deadline
    finally:
        connection.rollback()
        connection.close()


def check_deadline(deadline):
    if time.monotonic() > deadline:
        raise ReportError('REPORT_TIME_LIMIT')


def check_configuration(raw, fingerprint):
    if not isinstance(fingerprint, str) or not HASH.fullmatch(fingerprint):
        raise ReportError('CONFIGURATION_REFERENCE_INVALID')
    if hashlib.sha256(raw.encode('utf-8')).hexdigest() != fingerprint:
        raise ReportError('CONFIGURATION_HASH_MISMATCH')
    data = decode(raw)
    if not isinstance(data, dict) or data.get('format') != 'aban-paper-settings' or data.get('profile') != PROFILE or data.get('paperOnly') is not True:
        raise ReportError('CONFIGURATION_PROFILE_INVALID')
    if not finite(data.get('amount')) or data['amount'] != 100 or data.get('initialPaperCashPerAccount') != 10000:
        raise ReportError('CONFIGURATION_AMOUNT_INVALID')
    if not isinstance(data.get('execution'), dict) or data['execution'].get('privateOrders') is not False:
        raise ReportError('CONFIGURATION_ORDERS_INVALID')
    if not isinstance(data.get('costs'), dict) or not finite(data['costs'].get('feePerSide')) or not 0 <= data['costs']['feePerSide'] < 1:
        raise ReportError('CONFIGURATION_COSTS_INVALID')
    return data


def empty_metrics():
    return dict(closedTrades=None, wins=None, losses=None, flat=None, closedNet=None,
                modeledClosedFees=None, winRate=None, meanNet=None, profitFactor=None)


def metrics(trades):
    count=len(trades)
    net=sum(t['net'] for t in trades)
    fees=sum(t['fees'] for t in trades)
    positive=sum(max(0, t['net']) for t in trades)
    negative=sum(max(0, -t['net']) for t in trades)
    if not all(finite(v) for v in (net, fees, positive, negative)):
        raise ReportError('METRICS_OVERFLOW')
    ratio=positive/negative if negative else None
    return dict(closedTrades=count, wins=sum(t['net']>0 for t in trades), losses=sum(t['net']<0 for t in trades),
                flat=sum(t['net']==0 for t in trades), closedNet=net, modeledClosedFees=fees,
                winRate=sum(t['net']>0 for t in trades)/count if count else None,
                meanNet=net/count if count else None, profitFactor=ratio if ratio is None or finite(ratio) else None)


def cost_sensitivity(samples=(), *, confirmed=False, booked_net=None):
    """Zusatzkosten auf feste Ausführungen; keine neue Signal-/Portfoliosimulation."""
    result={'mode':'fixed-fills-extra-cost','confirmed':False,'closedTrades':None,
            'bookedNet':booked_net,'turnover':None,'extraCost':None,'stressedNet':None,
            'meanStressedNet':None,'configuredExtraSlippageBpsPerSide':[],
            'breakEvenExtraBpsPerSide':None,'assessment':'unconfirmed'}
    if not confirmed or not finite(booked_net) or any(rate is None for _,rate in samples):
        return result
    turnover=0.;extra=0.;rates=set()
    for trade,rate in samples:
        if not finite(rate) or not 0<=rate<=.01:
            return result
        notional=trade['amount']+trade['exit']*trade['quantity']
        if not finite(notional) or notional<=0:
            raise ReportError('COST_SENSITIVITY_OVERFLOW')
        turnover+=notional;extra+=notional*rate;rates.add(rate*10000)
    stressed=booked_net-extra
    if not all(finite(value) for value in (turnover,extra,stressed)):
        raise ReportError('COST_SENSITIVITY_OVERFLOW')
    count=len(samples)
    margin=booked_net/turnover*10000 if count and booked_net>0 and turnover>0 else None
    result.update(confirmed=True,closedTrades=count,turnover=turnover,extraCost=extra,stressedNet=stressed,
                  meanStressedNet=stressed/count if count else None,
                  configuredExtraSlippageBpsPerSide=sorted(rates),
                  breakEvenExtraBpsPerSide=margin if margin is not None and finite(margin) and margin>0 else None,
                  assessment='no-trades' if not count else 'booked-not-positive' if booked_net<=0
                  else 'cost-sensitive' if stressed<=0 else 'positive-under-assumption')
    return result


def rolling_evidence(first_day, start, end_day, end, first_stamp, reconciled, samples, by_strategy):
    confirmed=reconciled and (bool(samples) or first_stamp is not None and first_stamp<end)
    def summarize(group):
        values=metrics([trade for trade,_ in group]) if confirmed else empty_metrics()
        return {'metrics':values,'costSensitivity':cost_sensitivity(group, confirmed=confirmed,
                                                                   booked_net=values['closedNet'])}

    result={'scope':'recorded-closed-paper-trades','windowStartDate':first_day,'windowEndDateInclusive':end_day,'windowStartMs':start,
            'windowEndMs':end,'windowEndExclusive':True,
            'journalStartsAtOrBeforeWindow':first_stamp is not None and first_stamp<=start}
    try:
        return {**result,'metricsConfirmed':confirmed,**summarize(samples),
                'byStrategy':{strategy:summarize(group) for strategy,group in sorted(by_strategy.items())}}
    except ReportError as error:
        return {**result,'metricsConfirmed':False,'metrics':empty_metrics(),
                'costSensitivity':cost_sensitivity(),'byStrategy':{},'issue':str(error)}


def book_liquidity_coverage(payload, kind, stamp, performance):
    """Bestätigte Abdeckung einer einzelnen Papierbuchung durch die beste Preisstufe."""
    observation=payload.get('bookLiquidity')
    if not isinstance(observation,dict):return None
    entry=kind=='entry'
    if entry:
        position=payload.get('position')
        if (not isinstance(position,dict) or position.get('symbol')!=payload.get('symbol')
                or position.get('strategy')!=payload.get('strategy')
                or position.get('symbol') not in performance.SUPPORTED_SYMBOLS
                or position.get('strategy') not in performance.STRATEGIES):
            return None
    else:
        try:position=performance.validated_trade(payload)
        except (ValueError,TypeError,KeyError,OverflowError):return None
    side=position.get('side')
    time_key,price_key=('time','entry') if entry else ('closed','exit')
    if (side not in ('long','short') or not performance.finite(position.get(time_key))
            or position[time_key]!=stamp):
        return None
    expected_side='buy' if (kind,side) in (('entry','long'),('exit','short')) else 'sell'
    actual_price,actual_quantity,entry_amount=(position.get(k) for k in (price_key,'quantity','amount'))
    price,quantity,notional,amount=(observation.get(k) for k in ('price','quantity','notional','amount'))
    if (observation.get('side')!=expected_side
            or type(observation.get('covered')) is not bool
            or not all(performance.positive(v) for v in (actual_price,actual_quantity,entry_amount,price,amount))
            or not all(performance.finite(v) and v>=0 for v in (quantity,notional))):
        return None
    actual_notional=float(actual_price)*actual_quantity
    visible_notional=float(price)*quantity
    if ((entry and not math.isclose(actual_notional,entry_amount,rel_tol=1e-8))
            or not math.isclose(actual_price,price,rel_tol=1e-8)
            or not math.isclose(entry_amount if entry else actual_notional,amount,rel_tol=1e-8)
            or not math.isclose(visible_notional,notional,rel_tol=1e-8)):
        return None
    covered=quantity>=(entry_amount if entry else actual_notional)/actual_price
    return covered if observation['covered']==covered else None


def entry_liquidity_filter(payload, performance):
    details=payload.get('filterDetails')
    checks=details.get('checks') if isinstance(details,dict) else None
    if not isinstance(checks,list) or not any(isinstance(check,dict) and check.get('id')=='book-liquidity'
            and check.get('passed') is False for check in checks):
        return None
    evidence=payload.get('entryLiquidity')
    if (not isinstance(evidence,dict) or 'remainingQuantity' not in evidence
            or evidence.get('side') not in ('buy','sell') or not performance.positive(evidence.get('requiredAmount'))):
        return 'unconfirmed'
    remaining=evidence['remainingQuantity']
    if remaining is None:return 'missing'
    return 'exhausted' if performance.finite(remaining) and remaining>=0 else 'unconfirmed'


def build_report(database=DEFAULT_DB, app=DEFAULT_APP, selected=None, now=None, max_rows=MAX_ROWS, seconds=MAX_SECONDS):
    real_clock=now is None
    now=datetime.now(timezone.utc) if now is None else now
    chosen, start, end, latest=day_window(selected, now)
    report={'format':'aban-paper-daily-report','version':1,'readOnly':True,'paperOnly':True,
            'profile':PROFILE,'createdAt':int(now.timestamp()*1000),'reportDate':chosen,'timezone':'Europe/Zurich',
            'windowStartUtc':datetime.fromtimestamp(start/1000, timezone.utc).isoformat(),
            'windowEndUtc':datetime.fromtimestamp(end/1000, timezone.utc).isoformat(),
            'windowStartMs':start,'windowEndMs':end,'windowEndExclusive':True,'isLatestCompletedDay':latest,
            'throughJournalId':None,'status':'unknown','metricsConfirmed':False,'metrics':empty_metrics(),
            'costSensitivity':cost_sensitivity(),'bookLiquidity':None,'rolling7Days':None,
            'observedValidClosedTrades':None,'entryConfigurations':[],'currentConfiguration':None,'issues':[],
            'verification':{'journalReconciled':False,'stateCashReconciled':False,'entryConfigurationsVerified':False},
            'coverage':{'firstJournalAt':None,'lastJournalAt':None,'continuousOperationConfirmed':False},
            'limits':{'feesAlreadyIncludedInNet':True,'openPositionsIncluded':False,'equityDrawdownComputed':False,
                      'independentProfitabilityConfirmed':False,'liveTradingEnabled':False}}
    issues=[]
    def issue(code):
        if code not in issues and len(issues)<20:issues.append(code)
    try:
        performance=load_performance(app)
        with read_snapshot(database, seconds) as (reader, deadline):
            through, rows=reader.execute('SELECT COALESCE(MAX(id),0),COUNT(*) FROM journal').fetchone()
            report['throughJournalId']=through
            # MAX/COUNT fixieren den SQLite-Schnappschuss. Erst danach endet die
            # erlaubte Ereigniszeit; ein Commit während des Modulimports ist gültig.
            if real_clock:
                snapshot_now=datetime.now(timezone.utc)
                chosen,start,end,latest=day_window(selected,snapshot_now)
                report.update(createdAt=int(snapshot_now.timestamp()*1000),reportDate=chosen,
                    windowStartMs=start,windowEndMs=end,isLatestCompletedDay=latest,
                    windowStartUtc=datetime.fromtimestamp(start/1000,timezone.utc).isoformat(),
                    windowEndUtc=datetime.fromtimestamp(end/1000,timezone.utc).isoformat())
            if rows>max_rows:raise ReportError('JOURNAL_ROW_LIMIT')
            profile=reader.execute('SELECT profile FROM profile_meta WHERE id=1').fetchone()
            if not profile or profile[0]!=PROFILE:raise ReportError('DATABASE_PROFILE_INVALID')
            row=reader.execute('SELECT payload FROM state WHERE id=1').fetchone()
            state=decode(row[0]) if row else None
            if not isinstance(state,dict) or not isinstance(state.get('books'),list):raise ReportError('STATE_INVALID')
            books=state['books']
            expected={};expected_net={};configurations={}
            def configuration(fingerprint):
                if not isinstance(fingerprint,str) or not HASH.fullmatch(fingerprint):raise ReportError('CONFIGURATION_REFERENCE_INVALID')
                if fingerprint not in configurations:
                    if len(configurations)>=512:raise ReportError('CONFIGURATION_LIMIT')
                    check_deadline(deadline)
                    stored=reader.execute('SELECT payload FROM configurations WHERE hash=?',(fingerprint,)).fetchone()
                    if not stored:raise ReportError('CONFIGURATION_MISSING')
                    configurations[fingerprint]=check_configuration(stored[0],fingerprint)
                return configurations[fingerprint]
            exits=[];last_payload=None;first_stamp=None;last_stamp=None;read_bytes=0
            liquidity={kind:dict(journalEvents=0,observed=0,insufficient=0,missingOrUnconfirmed=0)
                       for kind in ('entry','exit')}
            entry_filters=dict(journalEvents=0,missing=0,exhausted=0,unconfirmed=0)
            for journal_id, stamp, kind, raw in reader.execute('SELECT id,time,type,payload FROM journal WHERE id<=? ORDER BY id',(through,)):
                check_deadline(deadline)
                read_bytes+=len(raw.encode('utf-8'))
                if read_bytes>MAX_READ_BYTES:raise ReportError('JOURNAL_BYTE_LIMIT')
                payload=decode(raw)
                if not isinstance(payload,dict) or not finite(stamp) or stamp<0 or stamp>report['createdAt']:
                    raise ReportError('JOURNAL_EVENT_INVALID')
                first_stamp=stamp if first_stamp is None else min(first_stamp,stamp)
                last_stamp=stamp if last_stamp is None else max(last_stamp,stamp)
                last_payload=payload
                if kind=='exit':exits.append((journal_id,payload))
                if not start<=stamp<end:continue
                if kind=='filter':
                    reason=entry_liquidity_filter(payload,performance)
                    if reason is not None:
                        entry_filters['journalEvents']+=1
                        entry_filters[reason]+=1
                elif kind in liquidity:
                    bucket=liquidity[kind]
                    bucket['journalEvents']+=1
                    covered=book_liquidity_coverage(payload,kind,stamp,performance)
                    if covered is None:bucket['missingOrUnconfirmed']+=1
                    else:
                        bucket['observed']+=1
                        bucket['insufficient']+=not covered
            report['coverage'].update(firstJournalAt=first_stamp,lastJournalAt=last_stamp)
            if not last_payload:raise ReportError('CURRENT_CONFIGURATION_UNKNOWN')
            fingerprint=last_payload.get('settingsHash')
            current=configuration(fingerprint)
            current_markets=current.get('markets')
            if not isinstance(current_markets,list) or not 2<=len(current_markets)<=20 or not all(isinstance(s,str) and s in performance.SUPPORTED_SYMBOLS for s in current_markets) or len(current_markets)!=len(set(current_markets)) or not {'BTCUSDT','ETHUSDT'}<=set(current_markets):
                raise ReportError('CURRENT_CONFIGURATION_INVALID')
            settings=reader.execute('SELECT max_positions FROM execution_settings WHERE id=1').fetchone()
            continuous=reader.execute('SELECT enabled FROM analysis_settings WHERE id=1').fetchone()
            if not settings or type(settings[0]) is not int or not 1<=settings[0]<=8 or not isinstance(current.get('limits'),dict) or type(current['limits'].get('maxPositions')) is not int or current['limits']['maxPositions']!=settings[0] or not continuous or type(current.get('continuousAnalysis')) is not bool or int(current['continuousAnalysis'])!=continuous[0]:
                raise ReportError('CURRENT_CONFIGURATION_MISMATCH')
            for book in books:
                if not isinstance(book,dict):raise ReportError('STATE_BOOK_INVALID')
                key=(book['symbol'],book['strategy'])
                if key in expected:raise ReportError('STATE_BOOK_DUPLICATE')
                expected[key]=book['totals']['count']
                account=book['account'];position=account['position'];fee=0
                if not finite(account['cash']):raise ReportError('STATE_CASH_INVALID')
                if position is not None:
                    if not isinstance(position,dict) or not finite(position.get('amount')) or position['amount']<=0:raise ReportError('STATE_POSITION_INVALID')
                    try:
                        entry_config=configuration(position.get('entrySettingsHash'))
                        if not isinstance(entry_config.get('markets'),list) or key[0] not in entry_config['markets'] or position['amount']!=entry_config['amount']:
                            raise ReportError('OPEN_CONFIGURATION_POSITION_MISMATCH')
                        fee=entry_config['costs']['feePerSide']*position['amount']
                    except ReportError as error:issue(str(error));fee=None
                expected_net[key]=account['cash']+fee-current['initialPaperCashPerAccount'] if fee is not None else None
            if set(current_markets)!={key[0] for key in expected}:raise ReportError('CURRENT_MARKETS_MISMATCH')
            report['currentConfiguration']={'settingsHash':fingerprint,'verified':True,'amount':current['amount'],
                                            'markets':current_markets,'maxPositions':settings[0]}
            full=performance.performance_report(iter(exits),expected,PROFILE,report['createdAt'],through,expected_net)
            check_deadline(deadline)
            report['verification']['journalReconciled']=full['complete']
            report['verification']['stateCashReconciled']=full['limits']['stateCashReconciled']
            if not full['complete']:issue('FULL_JOURNAL_RECONCILIATION_FAILED')
            daily=[];daily_stress=[];grouped={};all_references=True
            rolling=[];rolling_strategies={};rolling_start=None
            report_day=date.fromisoformat(chosen)
            if report_day.toordinal()>7:
                first_day=report_day-timedelta(days=6)
                rolling_start=int(datetime.combine(first_day,day_time(),ZONE).timestamp()*1000)
            for _,payload in exits:
                check_deadline(deadline)
                try:trade=performance.validated_trade(payload)
                except (ValueError,TypeError,KeyError):continue
                if trade['closed']>report['createdAt']:raise ReportError('FUTURE_TRADE')
                reference=trade.get('entrySettingsHash');valid=False
                try:
                    entry_config=configuration(reference)
                    configured_markets=entry_config.get('markets')
                    modeled_fees=(trade['amount']+trade['exit']*trade['quantity'])*entry_config['costs']['feePerSide']
                    if not isinstance(configured_markets,list) or trade['symbol'] not in configured_markets or trade['amount']!=entry_config['amount'] or not finite(modeled_fees) or abs(trade['fees']-modeled_fees)>max(1,abs(modeled_fees))*1e-8:
                        raise ReportError('ENTRY_CONFIGURATION_TRADE_MISMATCH')
                    outer=payload.get('entrySettingsHash')
                    if outer is not None and outer!=reference:raise ReportError('ENTRY_CONFIGURATION_MISMATCH')
                    valid=True
                except ReportError as error:issue(str(error));all_references=False
                is_daily=start<=trade['closed']<end
                is_rolling=rolling_start is not None and rolling_start<=trade['closed']<end
                if not (is_daily or is_rolling):continue
                rate=None
                if valid:
                    assumption=entry_config['costs'].get('stressSlippagePerSide')
                    if finite(assumption) and 0<=assumption<=.01:rate=assumption
                    elif is_daily:issue('COST_SENSITIVITY_ASSUMPTION_UNCONFIRMED')
                if is_rolling:
                    sample=(trade,rate)
                    rolling.append(sample)
                    rolling_strategies.setdefault(trade['strategy'],[]).append(sample)
                if not is_daily:continue
                daily.append(trade)
                daily_stress.append((trade,rate))
                safe_hash=reference if isinstance(reference,str) and HASH.fullmatch(reference) else None
                grouped.setdefault((trade['symbol'],trade['strategy'],safe_hash,valid),[]).append((trade,rate))
            report['observedValidClosedTrades']=len(daily)
            report['verification']['entryConfigurationsVerified']=all_references
            report['metricsConfirmed']=full['complete']
            report['metrics']=metrics(daily) if full['complete'] else empty_metrics()
            report['costSensitivity']=cost_sensitivity(daily_stress,confirmed=full['complete'],booked_net=report['metrics']['closedNet'])
            report['entryConfigurations']=[{'symbol':symbol,'strategy':strategy,'entrySettingsHash':ref,'configurationVerified':valid,
                'metrics':metrics([trade for trade,_ in samples]) if full['complete'] else empty_metrics(),
                'costSensitivity':cost_sensitivity(samples,confirmed=full['complete'],
                    booked_net=sum(trade['net'] for trade,_ in samples) if full['complete'] else None),
                'observedValidClosedTrades':len(samples)} for (symbol,strategy,ref,valid),samples in sorted(grouped.items(),key=lambda item:str(item[0]))]
            report['status']='complete' if full['complete'] and all_references and not issues else 'partial'
            report['bookLiquidity']={'scope':'recorded-journal-events',**liquidity,'entryFilters':entry_filters}
            if rolling_start is not None:
                report['rolling7Days']=rolling_evidence(first_day.isoformat(),rolling_start,chosen,end,first_stamp,
                                                       full['complete'],rolling,rolling_strategies)
    except ReportError as error:
        issue(str(error));report.update(status='unknown',metricsConfirmed=False,metrics=empty_metrics(),costSensitivity=cost_sensitivity(),entryConfigurations=[],currentConfiguration=None)
    except (sqlite3.Error,ValueError,TypeError,KeyError,IndexError,AttributeError,OverflowError,RecursionError,OSError,ImportError):
        issue('READ_SNAPSHOT_FAILED');report.update(status='unknown',metricsConfirmed=False,metrics=empty_metrics(),costSensitivity=cost_sensitivity(),entryConfigurations=[],currentConfiguration=None)
    report['issues']=issues
    return report


def markdown(report):
    values=report['metrics']
    def shown(value):return 'unbestätigt' if value is None else str(round(value,6)) if isinstance(value,float) else str(value)
    def sensitivity_text(value):
        if not value.get('confirmed'):return 'Zusatzkostenprüfung unbestätigt.'
        if not value['closedTrades']:return 'Keine Abschlüsse im Zeitfenster; kein Kostenvorteil messbar.'
        rates='/'.join(shown(rate) for rate in value['configuredExtraSlippageBpsPerSide'])
        text='Nach zusätzlichen '+rates+' Basispunkten je Richtung: '+shown(value['stressedNet'])+' Papier-USDT netto (Zusatzkosten '+shown(value['extraCost'])+').'
        if value['assessment']=='booked-not-positive':text+=' Bereits das gebuchte Ergebnis ist nicht positiv.'
        elif value['assessment']=='cost-sensitive':text+=' Das positive gebuchte Ergebnis hält diese Zusatzkosten nicht aus.'
        else:text+=' In diesem Kostenmodell positiv; kein Gewinnnachweis.'
        if value['breakEvenExtraBpsPerSide'] is not None:
            text+=' Kostenreserve bis null: '+shown(value['breakEvenExtraBpsPerSide'])+' zusätzliche Basispunkte je Richtung.'
        return text
    lines=[f"# Papier-Tagesauswertung · {report['reportDate']}", '',
        f"Status: **{report['status']}** · ausschließlich gelesen · Papierhandel.",
        f"Zeitfenster Zürich: {report['reportDate']}; UTC {report['windowStartUtc']} bis {report['windowEndUtc']} (Ende ausgeschlossen).",
        f"Erstellt: {datetime.fromtimestamp(report['createdAt']/1000,timezone.utc).isoformat()} · Journal bis ID {report['throughJournalId']}.", '',
        f"- Geschlossene Trades: {shown(values['closedTrades'])}",
        f"- Netto der Abschlüsse: {shown(values['closedNet'])} Papier-USDT",
        f"- Darin enthaltene modellierte Gebühren: {shown(values['modeledClosedFees'])} Papier-USDT",
        f"- Gewinne / Verluste: {shown(values['wins'])} / {shown(values['losses'])}",
        f"- Gewinnanteil: {shown(None if values['winRate'] is None else values['winRate']*100)} %", '',
        'Gebühren sind bereits im Netto enthalten. Offene Positionen, Equity-Drawdown und durchgehende Betriebszeit werden nicht bestätigt.',
        'Die Auswertung verändert keine Strategie und ist kein Gewinnnachweis.', '',
        '## Zusatzkostenprüfung', '',sensitivity_text(report.get('costSensitivity',{})),
        'Annahmen aus der jeweiligen gespeicherten Einstiegskonfiguration. 5 Basispunkte entsprechen 0,05 %. Ein- und Ausstiegskurse, Mengen und Zeitpunkte bleiben fest; nur zusätzliche Kosten auf beide gehandelten Gegenwerte werden abgezogen. Gebuchte Gebühren werden nicht erneut abgezogen. Keine neue Portfolio-Nachspielung, keine offenen Positionen und kein BTC-Haltekonto.', '',
        '## Sichtbare Orderbuchmenge', '']
    liquidity=report.get('bookLiquidity')
    if liquidity is None:
        lines.append('Orderbuchbeobachtung unbestätigt.')
    else:
        for kind,label in (('entry','Einstiege'),('exit','Ausstiege')):
            row=liquidity[kind]
            lines.append(f"- {label} im Journal · {row['journalEvents']} erfasst, {row['observed']} mit bestätigtem Mengenvergleich, davon {row['insufficient']} mit zu wenig sichtbarer Menge, {row['missingOrUnconfirmed']} ohne bestätigten Vergleich.")
        filters=liquidity.get('entryFilters')
        if filters is not None:
            lines.append(f"- Einstiegssperren durch den Orderbuchfilter im Journal · {filters['journalEvents']} erfasst, davon {filters['missing']} mit fehlender Menge, {filters['exhausted']} mit zu geringer Restmenge und {filters['unconfirmed']} ohne bestätigten Grund.")
        lines+=['','Verglichen wird die sichtbare Menge am besten Geld- oder Briefkurs je Papierbuchung. Die Zählung bezieht sich auf die gelesenen Journalereignisse. Sie belegt weder die Verfügbarkeit bei einer echten Order noch eine Ausführung.']
    lines+=['','## Sieben abgeschlossene Zürcher Kalendertage','']
    rolling=report.get('rolling7Days')
    if rolling is None:
        lines.append('Sieben-Tage-Auswertung unbestätigt.')
    else:
        def period_values(group):
            values=group['metrics']
            return (f"{shown(values['closedTrades'])} Abschlüsse · {shown(values['closedNet'])} Papier-USDT netto · "
                    f"darin {shown(values['modeledClosedFees'])} Papier-USDT modellierte Gebühren. "
                    + sensitivity_text(group['costSensitivity']))

        lines.append(f"Zeitraum {rolling['windowStartDate']} bis {rolling['windowEndDateInclusive']}. "
                     + ('Das erste Journalereignis liegt am oder vor dem Beginn des Zeitfensters.'
                        if rolling['journalStartsAtOrBeforeWindow'] else 'Das erste Journalereignis liegt nach dem Beginn des Zeitfensters.'))
        lines+=['',period_values(rolling),'']
        for strategy,group in rolling['byStrategy'].items():
            lines.append(f'- {strategy} · '+period_values(group))
        if rolling.get('issue'):lines.append('Prüfhinweis '+rolling['issue'])
    lines+=['','## Einstiegskonfigurationen','']
    for group in report['entryConfigurations']:
        lines.append('- '+group['symbol']+' / '+group['strategy']+' · '+(group['entrySettingsHash'] or 'Konfiguration unbekannt')+' · '+('geprüft' if group['configurationVerified'] else 'unbestätigt')+' · Abschlüsse: '+shown(group['metrics']['closedTrades'])+' · Netto: '+shown(group['metrics']['closedNet'])+' · '+sensitivity_text(group.get('costSensitivity',{})))
    if report['issues']:lines+=['','Prüfhinweise: '+', '.join(report['issues'])]
    return '\n'.join(lines)+'\n'


def write_report(report, output=DEFAULT_OUTPUT):
    try:
        chosen=date.fromisoformat(report['reportDate'])
        if chosen.isoformat()!=report['reportDate']:raise ValueError()
    except (ValueError,TypeError,KeyError):raise ReportError('REPORT_DATE_INVALID') from None
    folder=Path(os.path.abspath(output))
    if any(parent.is_symlink() for parent in (folder,*folder.parents)):
        raise ReportError('OUTPUT_DIRECTORY_INVALID')
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    if not folder.is_dir():raise ReportError('OUTPUT_DIRECTORY_INVALID')
    folder.chmod(0o700)
    data=json.dumps(report,ensure_ascii=False,allow_nan=False,indent=2)+'\n'
    if len(data.encode('utf-8'))>1024*1024:raise ReportError('REPORT_OUTPUT_LIMIT')
    files={f"paper-daily-{report['reportDate']}.json":data,f"paper-daily-{report['reportDate']}.md":markdown(report)}
    if report['isLatestCompletedDay']:
        files['latest.json']=data;files['latest.md']=markdown(report)
    for name,content in files.items():
        target=folder/name
        if target.is_symlink():raise ReportError('OUTPUT_FILE_INVALID')
        fd,temporary=tempfile.mkstemp(prefix='.report-',dir=folder)
        try:
            with os.fdopen(fd,'w',encoding='utf-8') as stream:
                os.fchmod(stream.fileno(),0o600);stream.write(content);stream.flush();os.fsync(stream.fileno())
            os.replace(temporary,target)
        finally:
            if os.path.exists(temporary):os.unlink(temporary)
    return folder/f"paper-daily-{report['reportDate']}.json"


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--app',type=Path,default=DEFAULT_APP)
    parser.add_argument('--db',type=Path,default=DEFAULT_DB)
    parser.add_argument('--output',type=Path,default=DEFAULT_OUTPUT)
    parser.add_argument('--date',help='Abgeschlossener Kalendertag in Europe/Zurich: YYYY-MM-DD')
    parser.add_argument('--write',action='store_true',help='Private JSON-/Markdown-Berichte atomar ablegen')
    args=parser.parse_args(argv)
    os.umask(0o077)
    try:
        report=build_report(args.db,args.app,args.date)
        if args.write:
            write_report(report,args.output)
            print('Papier-Tagesbericht '+report['reportDate']+': '+report['status']+'. Keine Handelsaktion.')
        else:print(json.dumps(report,ensure_ascii=False,allow_nan=False,indent=2))
        return 0 if report['status'] in ('complete','partial') else 2
    except (ReportError,OSError,ValueError):
        print('Tagesbericht nicht bestätigt: REPORT_START_OR_WRITE_FAILED.',file=sys.stderr)
        return 2


if __name__=='__main__':
    raise SystemExit(main())
