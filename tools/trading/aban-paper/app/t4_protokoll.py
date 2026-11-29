"""Originale T4-v2-Definitionen festhalten, lokal generieren und offline prüfen."""
import hashlib
import json
import os
import subprocess
import tempfile
import urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/'t4-protocol-manifest.json'
ROUNDTRIP='''import json,sys
from decimal import Decimal
sys.path.insert(0,sys.argv[1])
from t4.v2 import service_pb2
from t4.v2.auth import auth_pb2
from t4.v2.common import price_pb2
assert 'access_token' in auth_pb2.LoginRequest.DESCRIPTOR.fields_by_name
assert 'id_token' in auth_pb2.LoginRequest.DESCRIPTOR.fields_by_name
m=service_pb2.ClientMessage();m.heartbeat.timestamp=123456
assert service_pb2.ClientMessage.FromString(m.SerializeToString()).heartbeat.timestamp==123456
m=service_pb2.ClientMessage();m.login_request.api_key='OFFLINE_TEST_ONLY'
assert service_pb2.ClientMessage.FromString(m.SerializeToString()).WhichOneof('payload')=='login_request'
d=price_pb2.Decimal(value='-123.1234567890123456789')
assert Decimal(price_pb2.Decimal.FromString(d.SerializeToString()).value)==Decimal('-123.1234567890123456789')
reader_ok=False
try:
    sys.path.insert(0,sys.argv[2])
    from t4_leseadapter import ReadOnlyDecoder
    from t4.v2.common import enums_pb2
    reader=ReadOnlyDecoder(service_pb2,enums_pb2)
    empty=service_pb2.ServerMessage();empty.login_response.SetInParent()
    assert reader.decode(empty.SerializeToString())['accepted'] is False
    snapshot=service_pb2.ServerMessage();snapshot.account_update.account_id='OFFLINE_TEST'
    snapshot.account_update.balance=123.25
    assert reader.decode(snapshot.SerializeToString())['balance']==123.25
    reader_ok=True
except Exception:
    pass
print(json.dumps({'roundTrip':True,'readerCodec':reader_ok}))
'''


class ProtocolError(RuntimeError):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None


def manifest():
    return json.loads(MANIFEST.read_text())


def matches(root, specification):
    expected={**{'source/'+name:meta for name,meta in specification['source'].items()},
              **{'python/'+name:meta for name,meta in specification['generated'].items()}}
    if root.is_symlink() or not root.is_dir():
        return False
    for path in root.rglob('*'):
        if path.is_symlink() or path.is_file() and path.relative_to(root).as_posix() not in expected:
            return False
    for name,meta in expected.items():
        path=root/name
        if not path.is_file() or path.stat().st_size!=meta['bytes'] or hashlib.sha256(path.read_bytes()).hexdigest()!=meta['sha256']:
            return False
    return True


def protocol_status(python, root):
    specification=manifest()
    result={'ready':False,'commit':specification['commit'],'sourceFiles':len(specification['source']),
            'generatedFiles':len(specification['generated']),'detail':'Offizielle v2-Dateien noch nicht vollständig installiert.'}
    if not matches(root,specification):
        return result
    try:
        probe=subprocess.run([str(python),'-I','-B','-c',ROUNDTRIP,str(root/'python'),str(ROOT)],capture_output=True,text=True,timeout=10,check=True)
        if json.loads(probe.stdout).get('roundTrip') is not True:
            raise ValueError('Lokaler Protokolltest fehlgeschlagen.')
        result.update(ready=True,readerCodec=json.loads(probe.stdout).get('readerCodec') is True,detail='Originaldateien und generierte Module per SHA-256 bestätigt; binärer Offline-Rundlauf bestanden.')
    except Exception:
        result['detail']='Dateiprüfung bestanden, lokaler Protokolltest jedoch nicht bestätigt.'
    return result


def prepare_protocol(python, root):
    specification=manifest()
    if protocol_status(python,root)['ready']:
        return
    root.parent.mkdir(parents=True,exist_ok=True)
    if root.is_symlink():
        raise ProtocolError('Protokollordner ist eine Verknüpfung; keine Dateien ersetzt.')
    opener=urllib.request.build_opener(NoRedirect())
    with tempfile.TemporaryDirectory(prefix='t4-protocol-',dir=root.parent) as temporary:
        staging=Path(temporary)
        for name,meta in specification['source'].items():
            url='https://raw.githubusercontent.com/CTS-Futures/t4-api-tools/'+specification['commit']+'/proto/'+name
            try:
                with opener.open(url,timeout=10) as response:
                    raw=response.read(meta['bytes']+1)
            except Exception:
                raise ProtocolError('Offizielle T4-Dateien nicht erreichbar. Keine Protokollinstallation bestätigt.') from None
            if len(raw)!=meta['bytes'] or hashlib.sha256(raw).hexdigest()!=meta['sha256']:
                raise ProtocolError('Originaldatei stimmt nicht mit dem festgelegten SHA-256-Stand überein.')
            target=staging/'source'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
        generated=staging/'python';generated.mkdir()
        command=[str(python),'-I','-m','grpc_tools.protoc','-I'+str(staging/'source'),'--python_out='+str(generated)]
        try:
            subprocess.run(command+[str(staging/'source'/name) for name in specification['source']],capture_output=True,timeout=30,check=True)
        except Exception:
            raise ProtocolError('T4-Nachrichtengenerierung fehlgeschlagen. Lokale Compilerpakete prüfen.') from None
        if not matches(staging,specification):
            raise ProtocolError('Generierte T4-Dateien weichen vom geprüften Stand ab; nichts installiert.')
        for section in ('source','python'):
            names=specification['source' if section=='source' else 'generated']
            for name in names:
                target=root/section/name
                if any(parent.is_symlink() for parent in target.parents if parent!=root.parent):
                    raise ProtocolError('Verknüpfung im Protokollpfad; Installation abgebrochen.')
                target.parent.mkdir(parents=True,exist_ok=True)
                os.replace(staging/section/name,target)
    if not protocol_status(python,root)['ready']:
        raise ProtocolError('Abschließender Protokolltest nicht bestanden; kein Verbindungsstart.')
