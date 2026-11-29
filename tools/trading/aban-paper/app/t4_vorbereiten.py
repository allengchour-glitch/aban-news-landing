"""Isolierte T4-Vorbereitung ohne Login, Verbindung oder Handelsfunktion."""
import argparse
import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
import venv
from pathlib import Path
from t4_protokoll import protocol_status, prepare_protocol, ProtocolError

ROOT=Path(__file__).resolve().parent
VENV=ROOT/'.venv-t4'
SERVER_RUNTIME=Path('/var/lib/aban-paper/t4-runtime')
SIMULATOR='wss://wss-sim.t4login.com/v2'
EXPECTED={'websockets':'16.1.1','protobuf':'7.36.2','grpcio-tools':'1.85.1','grpcio':'1.85.1','setuptools':'84.2.1','typing_extensions':'4.16.0'}
PROBE='''import json,sys
from importlib.metadata import version
import websockets
import grpc_tools.protoc
from google.protobuf.struct_pb2 import Struct
message=Struct();message.update({'check':'local'})
if Struct.FromString(message.SerializeToString())['check']!='local':
    raise RuntimeError('Lokaler Protobuf-Test fehlgeschlagen.')
print(json.dumps({'packages':{name:version(name) for name in ('websockets','protobuf','grpcio-tools','grpcio','setuptools','typing_extensions')},
                 'pythonVersion':'.'.join(map(str,sys.version_info[:3])),
                 'isolated':sys.prefix!=sys.base_prefix,'prefix':sys.prefix}))
'''


class PreparationError(RuntimeError):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None


def setup_context():
    platform='windows' if sys.platform=='win32' else 'linux' if sys.platform.startswith('linux') else 'other'
    server=platform=='linux' and ROOT.parent==Path('/opt/aban-paper/releases') and re.fullmatch(r'[0-9a-f]{40}',ROOT.name) is not None
    if server:
        hint='Auf dem Hetzner-Server PLUS500-VORBEREITEN.sh ausführen. Dies installiert nur die lokale Laufzeit; keine Brokeranmeldung.'
    elif platform=='windows':
        hint='Im Projektordner broker-vorbereiten.bat starten.'
    else:
        hint='Im Projektordner python3 -B t4_vorbereiten.py --installieren ausführen.'
    return {'platform':platform,'setupMode':'server' if server else 'local','setupHint':hint}


def runtime_directory():
    # Installierte Releases bleiben unveränderlich; keine Pfade aus Umgebung oder CWD.
    return SERVER_RUNTIME if setup_context()['setupMode']=='server' else VENV


def verify_runtime_path(directory):
    if any(path.is_symlink() for path in (directory,*directory.parents)) or directory.exists() and not directory.is_dir():
        raise PreparationError('T4-Laufzeitordner ist verlinkt oder kein Verzeichnis. Keine Änderung ausgeführt.')



def interpreter(directory=None):
    directory=runtime_directory() if directory is None else directory
    return directory/('Scripts/python.exe' if sys.platform=='win32' else 'bin/python')


def setup_status(directory=None):
    result={'broker':'plus500-futures','connected':False,'ordersEnabled':False,
            **setup_context(),
            'apiVersion':2,'environment':'simulator','simulatorEndpoint':SIMULATOR,
            'checkedAt':int(time.time()*1000),'runtimeReady':False,'schemaReady':False,'certified':False,
            'status':'Vorbereitung erforderlich','packages':{},'pythonVersion':None,
            'runtimeIssue':'missing-environment',
            'nextSteps':['Lokale Transport-/Protobuf-Laufzeit installieren.',
                         'T4-Simulatorzugang und offizielle v2-Protobuf-Dateien beim Anbieter beschaffen.',
                         'Leseadapter mit den offiziellen Nachrichten implementieren und im Simulator prüfen.',
                         'Live-Zugang erst nach Zertifizierung und Kontofreischaltung.']}
    target=runtime_directory() if directory is None else directory
    python=interpreter(target)
    try:verify_runtime_path(target)
    except PreparationError:result['runtimeIssue']='unsafe-runtime-path'
    if result['runtimeIssue']!='unsafe-runtime-path' and python.is_file():
        result['runtimeIssue']='probe-failed'
        try:
            probe=subprocess.run([str(python),'-I','-B','-c',PROBE],capture_output=True,text=True,timeout=10,check=True)
            report=json.loads(probe.stdout)
            if not isinstance(report,dict):
                result['runtimeIssue']='invalid-report'
            elif report.get('isolated') is not True or Path(report.get('prefix','')).resolve()!=target.resolve():
                result['runtimeIssue']='not-isolated'
            elif report.get('packages')!=EXPECTED:
                result['runtimeIssue']='wrong-packages'
            elif not isinstance(report.get('pythonVersion'),str) or re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+',report['pythonVersion']) is None:
                result['runtimeIssue']='invalid-report'
            else:
                result.update(runtimeReady=True,packages=report['packages'],pythonVersion=report['pythonVersion'],
                              runtimeIssue=None,status='Laufzeit vorbereitet · nicht verbunden')
                result['nextSteps'].pop(0)
        except subprocess.TimeoutExpired:
            result['runtimeIssue']='probe-timeout'
        except Exception:
            pass
        if not result['runtimeReady']:
            result['status']='Lokale Laufzeit nicht bestätigt · Einrichtung prüfen'
    issue=result['runtimeIssue']
    notes={'missing-environment':'Lokale Python-Umgebung fehlt.',
           'unsafe-runtime-path':'T4-Laufzeitpfad nicht bestätigt. Verzeichniszuordnung prüfen.',
           'probe-failed':'Paketimport oder Protobuf-Test fehlgeschlagen.',
           'not-isolated':'Interpreter gehört nicht zur vorgesehenen isolierten Python-Umgebung.',
           'wrong-packages':'Installierte Paketversionen entsprechen nicht dem festgelegten Stand.',
           'invalid-report':'Lokaler Prüfbericht ist unvollständig.',
           'probe-timeout':'Lokale Prüfung nach zehn Sekunden abgebrochen.'}
    result['runtimeDetail']=notes.get(issue,'Isolierter Paketimport und lokaler Protobuf-Rundlauf bestanden.')
    protocol=protocol_status(python,target/'t4-protocol') if result['runtimeReady'] else {'ready':False,'detail':'Zuerst lokale Laufzeit bestätigen.'}
    result['protocol']=protocol;result['schemaReady']=protocol['ready'];result['offlineReaderReady']=protocol.get('readerCodec') is True
    if result['schemaReady']:
        result['nextSteps'][0]='T4-Simulatorzugang und Marktdatenrechte beim Anbieter bestätigen lassen.'
    result['checks']=[
        {'id':'runtime','label':'Lokale Python-/Transport-Laufzeit','state':'ok' if result['runtimeReady'] else 'missing' if issue=='missing-environment' else 'error','detail':result['runtimeDetail']},
        {'id':'schema','label':'Offizielle T4-v2-Nachrichtendateien','state':'ok' if result['schemaReady'] else 'missing','detail':protocol['detail']},
        {'id':'reader','label':'Offline-Nachrichtenparser','state':'ok' if result['offlineReaderReady'] else 'missing','detail':'Lokaler Nachrichtentest bestanden; kein Netzwerktransport oder Brokerlogin.' if result['offlineReaderReady'] else 'Noch kein bestandener lokaler Nachrichtentest.'},
        {'id':'access','label':'T4-Simulatorzugang und Marktdatenrechte','state':'unknown','detail':'Ohne Anmeldung nicht überprüft.'},
        {'id':'adapter','label':'Konten-/Marktdatenadapter','state':'missing','detail':'Netzwerktransport und Sitzungsabgleich noch zu implementieren und im Simulator zu prüfen.'},
        {'id':'live','label':'Live-Zertifizierung und Kontofreischaltung','state':'unknown','detail':'Nicht bestätigt; keine Live-Verbindung.'}]
    return result


def verify_environment():
    target=runtime_directory()
    verify_runtime_path(target)
    if not (target/'pyvenv.cfg').is_file():
        raise PreparationError('Umgebungsdatei pyvenv.cfg fehlt. Kein pip-Aufruf; lokale Python-Umgebung prüfen.')
    code="import json,sys;print(json.dumps({'isolated':sys.prefix!=sys.base_prefix,'prefix':sys.prefix,'version':list(sys.version_info[:3])}))"
    try:
        probe=subprocess.run([str(interpreter()),'-I','-B','-c',code],capture_output=True,text=True,timeout=10,check=True)
        report=json.loads(probe.stdout)
        if report.get('isolated') is not True or Path(report['prefix']).resolve()!=target.resolve():
            raise ValueError('Falsche Umgebung.')
        version=report['version']
        if not isinstance(version,list) or len(version)!=3 or any(type(v) is not int for v in version) or tuple(version)<(3,10):
            raise ValueError('Unpassendes Python.')
    except Exception:
        raise PreparationError('Lokaler Interpreter nicht als passende isolierte Python-Umgebung ab 3.10 bestätigt. Kein pip-Aufruf.') from None


def install(repair=False):
    if sys.version_info<(3,10):
        raise PreparationError('Python ab Version 3.10 erforderlich; zuerst die lokale Python-Installation aktualisieren.')
    target=runtime_directory()
    verify_runtime_path(target)
    if not interpreter(target).is_file():
        try:
            venv.EnvBuilder(with_pip=True).create(target)
        except Exception:
            raise PreparationError('Lokale Python-Umgebung nicht erstellt. Schreibrechte und Python-venv/ensurepip prüfen.') from None
    verify_environment()
    python=str(interpreter())
    ready=setup_status()['runtimeReady']
    if repair or not ready:
        try:
            subprocess.run([python,'-m','pip','--isolated','install','--force-reinstall','--disable-pip-version-check','--no-cache-dir',
                            '--index-url','https://pypi.org/simple','--only-binary=:all:',
                            '-r',str(ROOT/'t4-requirements.txt')],check=True)
        except Exception:
            raise PreparationError('Paketinstallation fehlgeschlagen. Internetzugang, Python-Version und pip der lokalen Umgebung prüfen.') from None
    else:
        print('Lokale Laufzeit bereits geprüft. Kein Paketdownload erforderlich.')
    try:
        subprocess.run([python,'-m','pip','--isolated','check'],check=True)
    except Exception:
        raise PreparationError('Paketabhängigkeiten fehlerhaft. Lokale Umgebung prüfen; Terminal nicht gestartet.') from None
    state=setup_status()
    if not state['runtimeReady']:
        raise PreparationError(state['runtimeDetail'])
    try:
        prepare_protocol(interpreter(),target/'t4-protocol')
    except ProtocolError as error:
        raise PreparationError(str(error)) from None


def start_terminal():
    if setup_context()['setupMode']=='server':
        raise PreparationError('Auf Hetzner die vorhandene Papierbot-Oberfläche über den SSH-Tunnel öffnen. Kein zweiter Terminalserver gestartet.')
    base='http://127.0.0.1:8784'
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    try:
        with opener.open(base+'/api/plus500/setup',timeout=25) as response:
            raw=response.read(32769)
        if len(raw)>32768:
            raise ValueError('Antwort zu groß.')
        state=json.loads(raw)
        if not (state.get('broker')=='plus500-futures' and state.get('apiVersion')==2 and
                state.get('connected') is False and state.get('ordersEnabled') is False):
            raise ValueError('Falscher Dienst.')
    except urllib.error.URLError as error:
        reason=error.reason
        if not (isinstance(reason,ConnectionRefusedError) or isinstance(reason,OSError) and reason.errno in (111,10061)):
            raise PreparationError('Terminal auf Port 8784 nicht eindeutig erreichbar. Keine zweite Instanz gestartet.') from None
        return subprocess.run([str(interpreter()),str(ROOT/'daytrading_start.py'),
                               '--binance-live-anzeige','--ohne-autobot','--port','8784'],check=False).returncode
    except Exception:
        raise PreparationError('Port 8784 antwortet nicht als passendes Terminal. Laufenden Dienst prüfen; nichts zusätzlich gestartet.') from None
    webbrowser.open(base+'/#plus500-setup')
    print('Vorhandenes Terminal: '+base+'/#plus500-setup · Plus500 weiterhin nicht verbunden.')
    return 0


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--installieren',action='store_true',help='Nur lokale isolierte Python-Pakete installieren')
    parser.add_argument('--reparieren',action='store_true',help='Festgelegte Pakete in geprüfter lokaler Umgebung neu installieren')
    parser.add_argument('--starten',action='store_true',help='Terminal mit Binance-Anzeige und T4-Einrichtungsstatus öffnen')
    args=parser.parse_args()
    if args.installieren or args.reparieren:
        install(repair=args.reparieren)
    state=setup_status()
    print(json.dumps(state,ensure_ascii=False,indent=2))
    if args.starten:
        if not state['runtimeReady']:
            raise PreparationError('Zuerst mit --installieren vorbereiten.')
        return start_terminal()
    return 0 if state['runtimeReady'] else 1


if __name__=='__main__':
    try:
        sys.exit(main())
    except PreparationError as error:
        print(str(error))
        sys.exit(1)
    except Exception:
        print('T4-Vorbereitung nicht vollständig. Python, Internetzugang und lokale Installation prüfen. Keine Brokerverbindung aufgebaut.')
        sys.exit(1)
