"""Reine USD-M-Demo-Risikorechnung; keine Orders und keine eigene Persistenz."""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, DecimalException, ROUND_CEILING, ROUND_FLOOR, localcontext
import math
import re
from typing import Literal

D=Decimal
ZERO=D('0')
ONE=D('1')
BPS=D('10000')


@dataclass(frozen=True)
class Quote:
    symbol:str
    bid:Decimal
    ask:Decimal
    bid_qty:Decimal
    ask_qty:Decimal
    event_ms:int
    received_at:float


@dataclass(frozen=True)
class Instrument:
    symbol:str
    tick_size:Decimal
    step_size:Decimal
    min_qty:Decimal
    min_notional:Decimal


@dataclass(frozen=True)
class RiskConfig:
    risk_fraction:Decimal=D('.01')
    daily_drawdown:Decimal=D('.03')
    max_notional:Decimal=D('100')
    max_spread_bps:Decimal=D('5')
    max_quote_age:float=2.0
    fee_rate:Decimal=D('.0005')
    slippage_bps:Decimal=D('2')


@dataclass(frozen=True)
class TradePlan:
    side:Literal['BUY','SELL']
    quantity:Decimal
    entry:Decimal
    stop:Decimal
    target:Decimal
    limit:Decimal


@dataclass(frozen=True)
class Drawdown:
    day:str
    high:Decimal
    latched:bool


def _finite_decimal(value):
    # Berechnete ATR-/Equity-Werte dürfen viele Nachkommastellen haben. Höchstens
    # 28 signifikante Stellen und Größenordnung 10**-18 bis unter 10**19 zulassen.
    if not isinstance(value,Decimal) or not value.is_finite():return False
    _,digits,_=value.as_tuple()
    digits=list(digits)
    while digits and digits[-1]==0:
        digits.pop()
    return not digits or (len(digits)<=28 and -18<=value.adjusted()<=18)


def _decimal(value,minimum=ZERO,*,strict=False):
    return (_finite_decimal(value)
            and (value>minimum if strict else value>=minimum))


def _clock(value):
    if type(value) not in (int,float):return False
    try:return math.isfinite(value) and value>=0
    except (OverflowError,ValueError):return False


def _symbol(value):
    return isinstance(value,str) and re.fullmatch(r'[A-Z0-9]{3,24}',value) is not None


def _config(config):
    return (isinstance(config,RiskConfig)
            and _decimal(config.risk_fraction,strict=True) and config.risk_fraction<=D('.01')
            and _decimal(config.daily_drawdown,strict=True) and config.daily_drawdown<ONE
            and _decimal(config.max_notional,strict=True)
            and _decimal(config.max_spread_bps) and config.max_spread_bps<BPS
            and _clock(config.max_quote_age) and config.max_quote_age>0
            and _decimal(config.fee_rate) and config.fee_rate<ONE
            and _decimal(config.slippage_bps) and config.slippage_bps<BPS)


def quote_fresh(quote:Quote,now:float,config:RiskConfig)->bool:
    """Monotone Empfangszeit prüfen; ein großer Spread allein ist kein Altersfehler."""
    return bool(_config(config) and isinstance(quote,Quote) and _symbol(quote.symbol)
                and _decimal(quote.bid,strict=True) and _decimal(quote.ask,strict=True)
                and quote.ask>=quote.bid
                and _decimal(quote.bid_qty,strict=True) and _decimal(quote.ask_qty,strict=True)
                and type(quote.event_ms) is int and quote.event_ms>=0
                and _clock(quote.received_at) and _clock(now)
                and 0<=now-quote.received_at<=config.max_quote_age)


def _step(value,step,rounding=ROUND_FLOOR):
    return (value/step).to_integral_value(rounding=rounding)*step


def plan_trade(quote:Quote,instrument:Instrument,config:RiskConfig,equity:Decimal,
               stop_distance:Decimal,side:Literal['BUY','SELL'],now:float)->TradePlan|None:
    """Menge höchstens 1 % modelliertes Kontorisiko; Ziel brutto 2R.

    BUY steigt auf Ask ein und schützt unter Bid, SELL auf Bid und über Ask.
    stop_distance ist die positive Distanz ab dem gegenüberliegenden Buchkurs;
    der Spread gehört dadurch zum Verlustweg. Tickrundung, adverse Slippage
    und Gebühren beider Seiten werden vor der Mengenabrundung berücksichtigt.
    limit ist der gestresste, tickgerechte Ausführungspreis; entry bleibt nominal.
    Ein Stop begrenzt keine tatsächlichen Kurslücken; dies bleibt eine Simulation.
    """
    if (not quote_fresh(quote,now,config) or not isinstance(instrument,Instrument)
            or instrument.symbol!=quote.symbol or not _symbol(instrument.symbol)
            or not all(_decimal(value,strict=True) for value in
                       (instrument.tick_size,instrument.step_size,instrument.min_qty))
            or not _decimal(instrument.min_notional) or not _decimal(equity,strict=True)
            or not _decimal(stop_distance,strict=True) or side not in ('BUY','SELL')):
        return None
    try:
        with localcontext() as ctx:
            ctx.prec=256
            midpoint=(quote.ask+quote.bid)/D('2')
            if (quote.ask-quote.bid)/midpoint*BPS>config.max_spread_bps:return None
            if side=='BUY':
                entry=_step(quote.ask,instrument.tick_size,ROUND_CEILING)
                stop=_step(quote.bid-stop_distance,instrument.tick_size)
                target=entry+D('2')*(entry-stop)
            else:
                entry=_step(quote.bid,instrument.tick_size)
                stop=_step(quote.ask+stop_distance,instrument.tick_size,ROUND_CEILING)
                target=entry-D('2')*(stop-entry)
            if (min(entry,stop,target)<=ZERO
                    or not (stop<entry<target if side=='BUY' else target<entry<stop)):
                return None
            slip=config.slippage_bps/BPS
            stressed_entry=entry*(ONE+slip if side=='BUY' else ONE-slip)
            limit=_step(stressed_entry,instrument.tick_size,ROUND_CEILING if side=='BUY' else ROUND_FLOOR)
            if not (stop<limit<target if side=='BUY' else target<limit<stop):return None
            stressed_stop=stop*(ONE-slip if side=='BUY' else ONE+slip)
            loss=(limit-stressed_stop if side=='BUY' else stressed_stop-limit)
            loss+=config.fee_rate*(limit+stressed_stop)
            if loss<=ZERO:return None
            risk_budget=equity*config.risk_fraction
            cap_price=max(entry,limit)
            top_quantity=quote.ask_qty if side=='BUY' else quote.bid_qty
            quantity=_step(min(risk_budget/loss,config.max_notional/cap_price,top_quantity),instrument.step_size)
            # Auch bei Rundung direkt auf einer Budgetgrenze niemals darüber liegen.
            if quantity*loss>risk_budget or quantity*cap_price>config.max_notional:
                quantity-=instrument.step_size
            if (quantity<instrument.min_qty or quantity<=ZERO
                    or quantity*limit<instrument.min_notional
                    or quantity*loss>risk_budget or quantity*cap_price>config.max_notional
                    or quantity>top_quantity):return None
            return TradePlan(side,quantity,entry,stop,target,limit)
    except (DecimalException,ArithmeticError,ValueError):
        return None


def _day(value):
    if not isinstance(value,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',value):return False
    try:return date.fromisoformat(value).isoformat()==value
    except ValueError:return False


def update_drawdown(previous:Drawdown|None,day:str,equity:Decimal,config:RiskConfig)->Drawdown:
    """UTC-Tag vom Aufrufer; einmal gesetzte Sperre bleibt bis zum manuellen Reset.

    Der Aufrufer persistiert den Rückgabewert atomar vor einer neuen Order.
    Tageswechsel und Erholung entsperren nicht. Ungültige oder rückläufige
    Zustände werden abgewiesen, statt eine bestehende Sperre zurückzusetzen.
    """
    negative_equity=isinstance(equity,Decimal) and equity.is_finite() and equity<ZERO
    if not _config(config) or not _day(day) or not (_finite_decimal(equity) or negative_equity):
        raise ValueError('Ungültiger Drawdown-Eingang; keine Risikoentscheidung.')
    if previous is not None:
        if (not isinstance(previous,Drawdown) or not _day(previous.day)
                or not _decimal(previous.high) or type(previous.latched) is not bool or day<previous.day):
            raise ValueError('Ungültiger Drawdown-Zustand; keine automatische Rücksetzung.')
    try:
        with localcontext() as ctx:
            ctx.prec=256
            latched=previous.latched if previous is not None else False
            high=max(previous.high,equity) if previous is not None and previous.day==day else max(ZERO,equity)
            if high==ZERO or equity<=high*(ONE-config.daily_drawdown):latched=True
            return Drawdown(day,high,latched)
    except DecimalException:
        raise ValueError('Drawdown nicht berechenbar; keine Risikoentscheidung.') from None
