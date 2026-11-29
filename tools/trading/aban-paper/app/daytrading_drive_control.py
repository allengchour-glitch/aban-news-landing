"""Begrenzte Papiersteuerung über lokale Drive-Synchronisation, keine Shellbefehle."""
import json
import math
import os
from pathlib import Path
import tempfile
import threading
import time
import uuid
import urllib.request
from daytrading_remote_analysis import remote_analysis,object_value
from daytrading_mehr_trades import request,NoRedirect,PROFILE

HIER=Path(__file__).resolve().parent
DATA=HIER.parents[2]/'data'/'daytrading-autobot'
ACTIONS=('start','full-paper','pause','stop')


def atomic_json(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temp=None
    try:
        with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=path.parent,delete=False) as stream:
            temp=Path(stream.name);json.dump(data,stream,ensure_ascii=False,allow_nan=False);stream.flush();os.fsync(stream.fileno())
        os.replace(temp,path)
    finally:
        if temp is not None:temp.unlink(missing_ok=True)


def read_json(path):
    with Path(path).open('rb') as stream:raw=stream.read(32769)
    if len(raw)>32768:raise ValueError('Steuerdatei zu groß.')
    return json.loads(raw,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('Ungültige Zahl.')))


def command_value(data,device,last,now):
    if not isinstance(data,dict) or data.get('format')!='aban-paper-control' or type(data.get('version')) is not int or data.get('version')!=1:raise ValueError('Unbekanntes Steuerformat.')
    value=data.get('command')
    if value is None:return None
    if not isinstance(value,dict) or set(value)!={'deviceId','sequence','issuedAt','expiresAt','action'}:raise ValueError('Unbekannte Steuerfelder.')
    if value['deviceId']!=device or value['action'] not in ACTIONS:raise ValueError('Unbekanntes Gerät oder Aktion.')
    seq=value['sequence'];issued=value['issuedAt'];expires=value['expiresAt']
    if type(seq) is not int or not 0<seq<=9007199254740991:raise ValueError('Ungültige Reihenfolge.')
    if seq<=last:return None
    if any(type(t) not in (int,float) or not math.isfinite(t) for t in (issued,expires)):raise ValueError('Ungültige Zeit.')
    if not issued<=now<expires or not 0<expires-issued<=300000:raise ValueError('Steuerwunsch abgelaufen oder aus der Zukunft.')
    return value


class DriveControl:
    def __init__(self,command_path,state_path,api=None,clock=lambda:int(time.time()*1000)):
        self.path=Path(command_path);self.state_path=Path(state_path);self.clock=clock
        self.opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
        self.api=api or (lambda action=None,token=None:request(self.opener,action,token))
        if self.state_path.exists():
            self.state=read_json(self.state_path)
            uuid.UUID(self.state['deviceId'])
            if type(self.state['sequence']) is not int or self.state['sequence']<0:raise ValueError('Lokaler Steuerstand ungültig.')
        else:
            self.state={'deviceId':str(uuid.uuid4()),'sequence':0,'result':'Noch kein Fernbefehl.'}
            atomic_json(self.state_path,self.state)
        self.last_publish=0

    def poll(self):
        now=self.clock();status=None;changed=False;notice='Warte auf Papierdienst.'
        try:
            status=self.api()  # Prüft ausschließlich lokalen 100-USDT-Papierdienst.
            if not isinstance(status,dict):
                status=None
                raise ValueError('Lokaler Dienststatus ungültig.')
            if (self.state_path.parent/'DRIVE-STEUERUNG-AUS.txt').exists():notice='Drive-Steuerung lokal deaktiviert.'
            else:
                value=command_value(read_json(self.path),self.state['deviceId'],self.state['sequence'],now)
                notice='Drive-Steuerung bereit.'
                if value:
                    # Vor Senden verbrauchen: ein Absturz löst keine doppelte Wiederholung aus.
                    next_state={**self.state,'sequence':value['sequence'],'result':'Ausführung unbekannt; nicht automatisch wiederholen.'}
                    atomic_json(self.state_path,next_state);self.state=next_state;changed=True
                    action=value['action'];token=status.get('controlToken')
                    if not isinstance(token,str) or not token:raise ValueError('Lokaler Steuerschlüssel fehlt.')
                    status=self.api({'action':action},token)
                    if not isinstance(status,dict):
                        status=None
                        raise ValueError('Lokale Steuerantwort ungültig.')
                    expected=action in ('start','full-paper')
                    if status.get('desiredRunning') is not expected:raise ValueError('Steuerwunsch nicht bestätigt.')
                    if action=='full-paper' and (status.get('continuousAnalysis') is not True or object_value(status.get('parallel')).get('maxPositions')!=8):raise ValueError('Maximum nicht bestätigt.')
                    self.state={**self.state,'result':'Angenommen: '+action+'; tatsächlichen Dienst-/Positionsstand beachten.'}
                    atomic_json(self.state_path,self.state)
        except Exception:
            notice='Drive-/Dienststand nicht bestätigt. Keine automatische Befehlswiederholung.'
        if changed or now-self.last_publish>=15000:
            # Keine Steuertokens, Zugangsdaten, realen Konten oder Rohantworten synchronisieren.
            diagnostics=remote_analysis(status,now)
            fresh=diagnostics['fresh']
            finite=lambda value:value if type(value) in (int,float) and math.isfinite(value) else None
            report={'format':'aban-paper-remote-status','version':1,'deviceId':self.state['deviceId'],
                    'updatedAt':now,'paperOnly':True,'profile':PROFILE,'serviceResponded':status is not None,
                    'fresh':fresh,'diagnostics':diagnostics,'notice':notice,'acceptedSequence':self.state['sequence'],'result':self.state['result'],
                    'desiredRunning':status.get('desiredRunning') if status and type(status.get('desiredRunning')) is bool else None,
                    'openPositions':finite(object_value(status.get('parallel')).get('openPositions')) if status else None,
                    'closedTrades':finite(status.get('closedTrades')) if status else None,
                    'paperNet':finite(status.get('net')) if fresh else None}
            atomic_json(self.path.with_name('ABAN-STATUS.json'),report);self.last_publish=now

    def start(self,stop):
        def loop():
            while not stop.is_set():
                try:self.poll()
                except Exception:pass  # Drive-Ausfall darf lokale Positionsüberwachung nicht beenden.
                stop.wait(5)
        thread=threading.Thread(target=loop,daemon=True);thread.start();return thread


def configure():
    config=DATA/'drive-control-config.json'
    if config.exists():
        path=Path(read_json(config)['commandPath'])
    elif os.name=='nt':
        import tkinter
        from tkinter import filedialog
        root=tkinter.Tk();root.withdraw()
        try:selected=filedialog.askopenfilename(title='In deinem Google Drive: ABAN-Papiersteuerung / ABAN-STEUERUNG.json auswählen',filetypes=[('ABAN-Steuerdatei','*.json')])
        finally:root.destroy()
        if not selected:
            print('Drive nicht eingerichtet. Papierbot läuft nur lokal.');return None
        path=Path(selected)
        if path.name!='ABAN-STEUERUNG.json':raise ValueError('Bitte ABAN-STEUERUNG.json auswählen.')
        command_value(read_json(path),'Einrichtung',0,int(time.time()*1000))
        atomic_json(config,{'commandPath':str(path)})
    else:return None
    return DriveControl(path,DATA/'drive-control-state.json')
