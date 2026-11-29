"""Begrenzte Diagnose für Papierstatus; keine Parameteränderung oder Ausführung."""
import math
from daytrading_markets import SUPPORTED_SYMBOLS

RULES=('cross','breakout','pullback','reversion')
CHECKS=('causal','spread','volume','cost-atr','volatility','trend','net-rr','stress-rr')

def finite_number(value):
    try:return type(value) in (int,float) and math.isfinite(value)
    except OverflowError:return False


def fresh(stamp,now,age):
    return finite_number(stamp) and 0<=now-stamp<=age


def object_value(value):
    return value if isinstance(value,dict) else {}


def records(value):
    # Eine beschädigte Liste nicht teilweise als vollständigen Befund ausgeben.
    return value if isinstance(value,list) and all(isinstance(item,dict) for item in value) else []


def remote_analysis(status,now):
    status=object_value(status);health=object_value(status.get('health'))
    desired=status.get('desiredRunning');running=status.get('running')
    controls_valid=type(desired) is bool and type(running) is bool
    healthy=controls_valid and fresh(status.get('lastTick'),now,20000) and health.get('state')=='recent' and not status.get('error')
    mode='unconfirmed' if not healthy else 'paused' if desired is False else 'running' if desired is True and running is True else 'start-pending'
    if healthy and status.get('pendingClosures',0):mode='close-pending'
    markets=object_value(status.get('settings')).get('markets',[])
    if not isinstance(markets,list) or not 2<=len(markets)<=20 or any(type(s) is not str or s not in SUPPORTED_SYMBOLS for s in markets) or len(set(markets))!=len(markets):markets=[]
    analysis=object_value(status.get('analysis'))
    recent=healthy and status.get('analysisFresh') is True and fresh(analysis.get('createdAt'),now,10000) and analysis.get('profile')==status.get('profile')
    counts={key:0 for key in ('open','close-pending','paused','start-pending','risk-blocked','no-signal','profile-blocked','candidate','next-candle','unknown')}
    failed={key:0 for key in CHECKS};rows=[]
    for symbol in markets:
        for rule in RULES:
            matches=[b for b in records(status.get('books')) if b.get('symbol')==symbol and b.get('strategy')==rule]
            book=matches[0] if len(matches)==1 else None
            state='unknown';failures=[]
            if healthy and book:
                if book.get('pendingClose'):state='close-pending'
                elif book.get('position'):state='open'
                elif desired is False:state='paused'
                elif running is not True:state='start-pending'
                elif recent:
                    gates=[b for b in records(analysis.get('books')) if b.get('symbol')==symbol and b.get('strategy')==rule]
                    gate=gates[0] if len(gates)==1 else None
                    report=object_value(object_value(analysis.get('reports')).get(symbol))
                    candidates=[c for c in records(report.get('candidates')) if c.get('strategy')==rule]
                    candidate=candidates[0] if len(candidates)==1 else None
                    matched=gate and type(gate.get('gate')) is str and gate.get('trades')==book.get('trades') and gate.get('seen')==book.get('seen')
                    if matched:
                        if gate['gate']:state='risk-blocked'
                        elif report.get('status')=='observed' and report.get('profile')==status.get('profile') and candidate:
                            side=candidate.get('side')
                            if side is None and 'side' in candidate:state='no-signal'
                            elif side in ('long','short'):
                                candle=candidate.get('candle');seen=book.get('seen')
                                if finite_number(candle) and finite_number(seen) and candle<=seen:
                                    state='next-candle'
                                else:
                                    state='candidate' if status.get('profile')=='standard' or candidate.get('status')=='research-only' else 'profile-blocked'
                                if state=='profile-blocked':
                                    failures=sorted({c.get('id') for c in records(candidate.get('checks')) if c.get('passed') is False and c.get('id') in CHECKS})
            counts[state]+=1
            for check in failures:failed[check]+=1
            rows.append({'symbol':symbol,'strategy':rule,'state':state,'failedChecks':failures})
    return {'fresh':bool(healthy),'mode':mode,'running':running if type(running) is bool else None,
            'continuousAnalysis':status.get('continuousAnalysis') if type(status.get('continuousAnalysis')) is bool else None,
            'marketCount':len(markets),'analysisFresh':bool(recent),'decisionCounts':counts,
            'failedCheckCounts':failed,'decisions':rows}
