"""Offline-Nachrichtenparser für T4 v2; kein Transport und keine Orderfunktion."""
from decimal import Decimal, InvalidOperation
import math


class ReadError(ValueError):
    pass


def decimal_text(value):
    if not isinstance(value,str) or not value or len(value)>128:
        raise ReadError('Dezimalwert nicht bestätigt.')
    try:
        parsed=Decimal(value)
        if not parsed.is_finite():
            raise ReadError('Dezimalwert nicht endlich.')
    except InvalidOperation:
        raise ReadError('Dezimalwert nicht lesbar.') from None
    return value


def identifier(value):
    if not isinstance(value,str) or not value or len(value)>256 or any(ord(c)<32 for c in value):
        raise ReadError('Zuordnung fehlt oder ist ungültig.')
    return value


def present_numbers(message,names):
    # Proto3-Zahlen ohne Feldpräsenz können null oder nicht geliefert sein.
    # Ohne bestätigte Semantik nicht als gemessenen Kontowert ausgeben.
    present={field.name for field,_ in message.ListFields()}
    result={}
    for name in names:
        value=getattr(message,name)
        if not math.isfinite(value):
            raise ReadError('Zahlenwert nicht endlich.')
        result[name]=value if name in present else None
    return result


def timestamp(message,field):
    if not message.HasField(field):
        return None
    value=getattr(message,field)
    if not -62135596800<=value.seconds<=253402300799 or not 0<=value.nanos<1000000000:
        raise ReadError('Börsenzeit außerhalb des gültigen Bereichs.')
    return value.seconds*1000+value.nanos//1000000


class ReadOnlyDecoder:
    def __init__(self,service,enums):
        self.service=service
        self.enums=enums

    def decode(self,raw):
        if not isinstance(raw,bytes) or not 0<len(raw)<=4*1024*1024:
            raise ReadError('Binärer Nachrichtenrahmen fehlt oder ist zu groß.')
        try:
            envelope=self.service.ServerMessage.FromString(raw)
        except Exception:
            raise ReadError('T4-Nachricht nicht lesbar.') from None
        kind=envelope.WhichOneof('payload')
        if kind is None:
            raise ReadError('Kein bekanntes Nachrichtenfeld enthalten.')
        return self._message(kind,getattr(envelope,kind))

    def _message(self,kind,message):
        if kind=='login_response':
            accounts=[identifier(a.account_id) for a in message.accounts]
            if len(accounts)!=len(set(accounts)):
                raise ReadError('Doppelte Kontozuordnung.')
            return {'type':kind,'accepted':message.result==self.enums.LOGIN_RESULT_SUCCESS and bool(message.session_id),
                    'resultCode':message.result,'accountIds':accounts}
        if kind=='heartbeat':
            return {'type':kind,'timestamp':message.timestamp}
        if kind in ('account_snapshot','market_snapshot'):
            key='account_id' if kind=='account_snapshot' else 'market_id'
            owner=identifier(getattr(message,key));items=[]
            for entry in message.messages:
                nested=entry.WhichOneof('payload')
                if nested is None:
                    raise ReadError('Schnappschuss enthält unbekannte Nachricht.')
                value=self._message(nested,getattr(entry,nested))
                if key in value and value[key]!=owner:
                    raise ReadError('Fremde Zuordnung im Schnappschuss.')
                if kind=='market_snapshot' and 'delayed' in value:
                    value['delayed']=bool(message.delayed or value['delayed'])
                items.append(value)
            return {'type':kind,key:owner,'items':items,'unsupportedMessages':[i['messageType'] for i in items if i['type']=='unsupported'],
                    'delayed':bool(getattr(message,'delayed',False)),'dueToConnection':message.due_to_connection}
        if kind in ('account_update','account_position','account_profit'):
            value={'type':kind,'account_id':identifier(message.account_id)}
            if kind=='account_update':
                value.update(present_numbers(message,('balance','rpl','margin','day_margin','full_margin','fees_and_commissions')))
            elif kind=='account_profit':
                value.update(present_numbers(message,('upl','rpl','day_upl','day_rpl','available_cash')))
                value['updateTime']=timestamp(message,'update_time')
            else:
                value.update(market_id=identifier(message.market_id),exchange_id=identifier(message.exchange_id),
                             contract_id=identifier(message.contract_id))
                value.update(present_numbers(message,('rpl','margin','fees_and_commissions','buys','sells','overnight_position')))
                value['average_open_price']=decimal_text(message.average_open_price.value) if message.HasField('average_open_price') else None
            return value
        if kind=='market_details':
            return {'type':kind,'market_id':identifier(message.market_id),'exchange_id':identifier(message.exchange_id),
                    'contract_id':identifier(message.contract_id),'expiry_date':message.expiry_date,'disabled':message.disabled,
                    'point_value':decimal_text(message.point_value.value) if message.HasField('point_value') else None,
                    'min_price_increment':decimal_text(message.min_price_increment.value) if message.HasField('min_price_increment') else None}
        if kind=='market_depth':
            def levels(lines):
                if len(lines)>10000:
                    raise ReadError('Zu viele Buchzeilen.')
                return [{'price':decimal_text(line.price.value),'volume':line.volume} for line in lines]
            return {'type':kind,'market_id':identifier(message.market_id),'delayed':message.delayed,'mode':message.mode,
                    'time':timestamp(message,'time'),'depth_levels':message.depth_levels,'depth_buffer':message.depth_buffer,
                    'bids':levels(message.bids),'offers':levels(message.offers)}
        if kind=='market_subscribe_reject':
            return {'type':kind,'market_id':identifier(message.market_id),'mode':message.mode}
        # Nicht unterstützte Nachrichten werden sichtbar, nicht in Konto-/Orderwerte umgedeutet.
        return {'type':'unsupported','messageType':kind}
