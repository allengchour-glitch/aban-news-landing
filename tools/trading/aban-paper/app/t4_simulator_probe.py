"""Einmalige T4-v2-Simulator-Leseprobe; ohne --connect keine Verbindung.

Quelle: https://docs.t4login.com/doku.php?id=developers:apiv2:connecting
AccountSubscribe/Snapshot: verifizierte offizielle account.proto im lokalen Manifest.
Kein Dauerbetrieb, keine Orders, keine vollständige Kontobewertung.
"""
import argparse
import asyncio
import json
import logging
import os
from pathlib import Path
import sys
import time

from t4_leseadapter import ReadOnlyDecoder, identifier
from t4_vorbereiten import runtime_directory, setup_status

ENDPOINT='wss://wss-sim.t4login.com/v2'
TIMEOUT=35
MAX_FRAME=4*1024*1024
KEY='T4_SIM_API_KEY'
USER_FIELDS={'firm':'T4_SIM_FIRM','username':'T4_SIM_USERNAME','password':'T4_SIM_PASSWORD',
             'app_name':'T4_SIM_APP_NAME','app_license':'T4_SIM_APP_LICENSE'}
ALLOWED_SEND=frozenset(('login_request','heartbeat','account_subscribe'))


class ProbeError(ValueError):
    pass


def credentials(env):
    key=env.get(KEY,'');fields={name:env.get(variable,'') for name,variable in USER_FIELDS.items()}
    values=[key,*fields.values()]
    if any(not isinstance(value,str) or len(value)>8192 or '\x00' in value for value in values):
        raise ProbeError('CREDENTIAL_FORMAT_INVALID')
    if key and any(fields.values()):raise ProbeError('SELECT_ONE_AUTHENTICATION_METHOD')
    if key:return {'api_key':key}
    if all(fields.values()):return fields
    raise ProbeError('SIMULATOR_CREDENTIALS_REQUIRED')


def load_protocol():
    directory=runtime_directory()
    if Path(sys.prefix).resolve()!=directory.resolve() or sys.prefix==sys.base_prefix:
        raise ProbeError('RUN_WITH_VERIFIED_T4_RUNTIME_PYTHON')
    state=setup_status()
    if not all(state.get(key) is True for key in ('runtimeReady','schemaReady','offlineReaderReady')):
        raise ProbeError('VERIFIED_LOCAL_T4_PREPARATION_REQUIRED')
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(directory/'t4-protocol/python'))
    from t4.v2 import service_pb2
    from t4.v2.common import enums_pb2
    return service_pb2,enums_pb2


async def send_readonly(socket,message):
    if message.WhichOneof('payload') not in ALLOWED_SEND:raise ProbeError('OUTBOUND_MESSAGE_REFUSED')
    await socket.send(message.SerializeToString())


async def read_session(socket,protocol,enums,auth,account_id=None,clock=time.time):
    """Nur ein Login, ein Kontoabo und Heartbeats; keine Wiederholung nach Fehlern."""
    reader=ReadOnlyDecoder(protocol,enums)
    login=protocol.ClientMessage()
    for key,value in auth.items():setattr(login.login_request,key,value)
    login.login_request.price_format=enums.PRICE_FORMAT_DECIMAL
    await send_readonly(socket,login)
    last_heartbeat=time.monotonic();selected=None;acknowledged=False;total=0
    for _ in range(128):
        if time.monotonic()-last_heartbeat>=20:
            heartbeat=protocol.ClientMessage();heartbeat.heartbeat.timestamp=int(clock()*1000)
            await send_readonly(socket,heartbeat);last_heartbeat=time.monotonic()
        wait=max(0.001,20-(time.monotonic()-last_heartbeat))
        try:raw=await asyncio.wait_for(socket.recv(),timeout=wait)
        except asyncio.TimeoutError:
            heartbeat=protocol.ClientMessage();heartbeat.heartbeat.timestamp=int(clock()*1000)
            await send_readonly(socket,heartbeat);last_heartbeat=time.monotonic();continue
        if not isinstance(raw,bytes) or not 0<len(raw)<=MAX_FRAME:raise ProbeError('BINARY_FRAME_INVALID')
        total+=len(raw)
        if total>8*1024*1024:raise ProbeError('SESSION_DATA_LIMIT')
        try:envelope=protocol.ServerMessage.FromString(raw)
        except Exception:raise ProbeError('BINARY_FRAME_INVALID') from None
        kind=envelope.WhichOneof('payload')
        if kind=='heartbeat':continue
        if kind=='login_response':
            if selected is not None:raise ProbeError('UNEXPECTED_LOGIN_RESPONSE')
            result=reader.decode(raw)
            if not result['accepted']:raise ProbeError('SIMULATOR_LOGIN_REJECTED')
            accounts=result['accountIds']
            if account_id is None:
                if len(accounts)!=1:raise ProbeError('SELECT_ONE_AUTHORIZED_SIMULATOR_ACCOUNT')
                selected=accounts[0]
            elif account_id in accounts:selected=account_id
            else:raise ProbeError('SIMULATOR_ACCOUNT_NOT_AUTHORIZED')
            request=protocol.ClientMessage()
            request.account_subscribe.subscribe=enums.ACCOUNT_SUBSCRIBE_TYPE_ALL_UPDATES
            request.account_subscribe.account_id.append(selected)
            await send_readonly(socket,request)
        elif kind=='account_subscribe_response':
            if selected is None:raise ProbeError('UNEXPECTED_SUBSCRIPTION_RESPONSE')
            response=envelope.account_subscribe_response
            if not response.success or response.errors:raise ProbeError('ACCOUNT_SUBSCRIPTION_REJECTED')
            acknowledged=True
        elif kind=='account_snapshot':
            if not acknowledged:raise ProbeError('ACCOUNT_SUBSCRIPTION_NOT_CONFIRMED')
            snapshot=reader.decode(raw)
            if snapshot['account_id']!=selected:raise ProbeError('ACCOUNT_SNAPSHOT_MISMATCH')
            return {'result':'SIMULATOR_SNAPSHOT_RECEIVED','loginConfirmed':True,'accountSnapshotReceived':True,
                    'snapshotMessages':len(snapshot['items']),'unsupportedMessages':len(snapshot['unsupportedMessages']),
                    'accountDataComplete':False,'marketDataConfirmed':False}
        elif selected is None:raise ProbeError('LOGIN_RESPONSE_REQUIRED')
    raise ProbeError('SESSION_MESSAGE_LIMIT')


async def connect_once(protocol,enums,auth,account_id):
    from websockets.asyncio.client import connect
    class FixedSimulator(connect):
        def process_redirect(self,error):return error
    logger=logging.getLogger('aban.t4.simulator-probe');logger.disabled=True
    async def run():
        async with FixedSimulator(ENDPOINT,proxy=None,open_timeout=10,close_timeout=2,
                                  max_size=MAX_FRAME,max_queue=4,compression=None,ping_interval=None,logger=logger) as socket:
            return await read_session(socket,protocol,enums,auth,account_id)
    try:return await asyncio.wait_for(run(),timeout=TIMEOUT)
    except asyncio.TimeoutError:raise ProbeError('SIMULATOR_PROBE_TIMEOUT') from None


def main(argv=None,env=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--connect',action='store_true',help='Einmaliger Simulatorlogin und Konto-Leseprobe mit lokalen T4_SIM_* Variablen')
    args=parser.parse_args(argv);env=os.environ if env is None else env
    base={'format':'aban-t4-simulator-probe','environment':'simulator','endpoint':ENDPOINT,
          'ordersEnabled':False,'connected':False,'connectionClosed':True,'accountDataComplete':False,
          'marketDataConfirmed':False,'checkedAt':int(time.time()*1000)}
    try:
        try:auth=credentials(env)
        except ProbeError:
            if args.connect:raise
            auth=None
        if not args.connect:return {**base,'result':'NOT_CONNECTED','credentialsConfigured':auth is not None,
            'requiredEnvironment':[KEY,'or',*USER_FIELDS.values()],'optionalAccountSelector':'T4_SIM_ACCOUNT_ID'}
        account_id=env.get('T4_SIM_ACCOUNT_ID') or None
        if account_id is not None:
            try:identifier(account_id)
            except ValueError:raise ProbeError('SIMULATOR_ACCOUNT_FORMAT_INVALID') from None
        protocol,enums=load_protocol()
        return {**base,**asyncio.run(connect_once(protocol,enums,auth,account_id))}
    except ProbeError as error:return {**base,'result':'FAILED','code':str(error)}
    except Exception:return {**base,'result':'FAILED','code':'SIMULATOR_CONNECTION_OR_MESSAGE_NOT_CONFIRMED'}


if __name__=='__main__':
    report=main();print(json.dumps(report,ensure_ascii=False));sys.exit(1 if report['result']=='FAILED' else 0)
