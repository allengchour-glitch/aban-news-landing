#!/usr/bin/env python3
"""Eigenständigen systemd-Papierdienst installieren; bestehende Webdienste unberührt."""
import fcntl
import hashlib
import json
import os
from pathlib import Path,PurePosixPath
import pwd
import re
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import time
import urllib.request

MARKER='# Managed by ABAN paper installer'
ROOT=Path('/opt/aban-paper')
DATA=Path('/var/lib/aban-paper')
UNIT=Path('/etc/systemd/system/aban-paper.service')


def verified_payload(bundle):
    manifest=json.loads((bundle/'manifest.json').read_text())
    if manifest.get('format')!='aban-paper-cloud' or manifest.get('version')!=1:raise ValueError('Unbekanntes Paketformat.')
    commit=manifest.get('commit','')
    if not re.fullmatch('[0-9a-f]{40}',commit):raise ValueError('Ungültiger Programmstand.')
    files=manifest.get('files')
    if not isinstance(files,dict) or not files:raise ValueError('Paketliste fehlt.')
    for name,digest in files.items():
        relative=PurePosixPath(name)
        if relative.is_absolute() or '..' in relative.parts or '\\' in name or not name.startswith('app/') or not re.fullmatch('[0-9a-f]{64}',digest):raise ValueError('Ungültiger Paketpfad.')
        path=bundle/relative
        if path.is_symlink() or any(p.is_symlink() for p in path.parents if p!=bundle.parent) or not path.is_file():raise ValueError('Paketdatei fehlt oder ist verlinkt.')
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError('Paketprüfsumme stimmt nicht.')
    actual={p.relative_to(bundle).as_posix() for p in (bundle/'app').rglob('*') if p.is_file()}
    if actual!=set(files):raise ValueError('Nicht bestätigte Dateien im Programmpaket.')
    for needed in ('daytrading_start.py','daytrading_cloud_init.py','daytrading_autobot.py'):
        if 'app/'+needed not in files:raise ValueError('Pflichtdatei fehlt.')
    return manifest


def verify_release(release,manifest):
    """Bestehende Version vollständig prüfen, einschließlich unerwarteter Dateien."""
    if release.is_symlink() or not release.is_dir():raise RuntimeError('Versionsordner ist verlinkt oder fehlt.')
    expected={str(PurePosixPath(name).relative_to('app')):digest for name,digest in manifest['files'].items()}
    actual=set()
    for path in release.rglob('*'):
        if path.is_symlink():raise RuntimeError('Versionsordner enthält einen Link.')
        if path.is_file():
            name=path.relative_to(release).as_posix();actual.add(name)
            if name not in expected or hashlib.sha256(path.read_bytes()).hexdigest()!=expected[name]:
                raise RuntimeError('Bestehende Version verändert; nicht überschreiben.')
    if actual!=set(expected):raise RuntimeError('Bestehende Version unvollständig; nicht überschreiben.')


def prepare_release(bundle,manifest,root=ROOT):
    """Kopierfehler hinterlassen keine halb installierte Version."""
    releases=root/'releases'
    if root.is_symlink() or releases.is_symlink():raise RuntimeError('Zielverzeichnis ist verlinkt.')
    releases.mkdir(parents=True,exist_ok=True)
    root.chmod(0o755);releases.chmod(0o755)
    marker=root/'MANAGED'
    if marker.is_symlink():raise RuntimeError('Verwaltungsdatei ist verlinkt.')
    marker.write_text('ABAN paper-only\n');marker.chmod(0o644)
    release=releases/manifest['commit']
    if release.exists() or release.is_symlink():
        verify_release(release,manifest)
        return release
    with tempfile.TemporaryDirectory(prefix='.install-',dir=releases) as temporary:
        staged=Path(temporary)/'payload';staged.mkdir(mode=0o755)
        # Bootstrap verwendet umask077; Dienstbenutzer muss das Release betreten können.
        staged.chmod(0o755)
        for name in manifest['files']:
            target=staged/PurePosixPath(name).relative_to('app')
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(bundle/name,target);target.chmod(0o644)
        for path in staged.rglob('*'):
            if path.is_dir():path.chmod(0o755)
        verify_release(staged,manifest)
        os.replace(staged,release)
    return release


def wait_for_service(timeout=45):
    """HTTP-Antwort bestätigt Betriebsbereitschaft, keine Marktdaten oder Gewinne."""
    deadline=time.monotonic()+timeout
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    while time.monotonic()<deadline:
        active=subprocess.run(['systemctl','is-active','--quiet','aban-paper.service'],
                              stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=5).returncode==0
        if active:
            try:
                with opener.open('http://127.0.0.1:8781/api/autobot',timeout=3) as response:
                    raw=response.read(1024*1024+1)
                    if len(raw)>1024*1024:raise ValueError('Antwort zu groß.')
                    status=json.loads(raw)
                if (status.get('available') is True and status.get('paperOnly') is True
                        and status.get('profile')=='scalping-aggressiv-v1'):
                    return
            except (OSError,ValueError,AttributeError):pass
        time.sleep(1)
    raise RuntimeError('Papierdienst nicht betriebsbereit bestätigt. systemctl status aban-paper prüfen; Installation nicht erneut starten.')


def check_disk(path='/opt',minimum=512*1024*1024):
    # SETZUNG: freie Reserve vor Code-/Datenbankinstallation, keine Wachstumsgarantie.
    if shutil.disk_usage(path).free<minimum:raise RuntimeError('Weniger als512MiB frei. Zuerst Speicherbelegung prüfen; keine Projekte automatisch löschen.')


def service_unit(python,node_dir):
    # Festes Loopback-Interface im Servercode; kein öffentlicher HTTP-Port.
    return f'''{MARKER}
[Unit]
Description=ABAN scalping paper bot
After=network-online.target
Wants=network-online.target
StartLimitIntervalSec=300
StartLimitBurst=5

[Service]
Type=simple
User=aban-paper
Group=aban-paper
WorkingDirectory=/var/lib/aban-paper
StateDirectory=aban-paper
StateDirectoryMode=0750
Environment="PATH={node_dir}:/usr/local/bin:/usr/bin:/bin"
Environment=PYTHONDONTWRITEBYTECODE=1
Environment=PYTHONUNBUFFERED=1
ExecStartPre={python} -B /opt/aban-paper/current/daytrading_cloud_init.py --db /var/lib/aban-paper/scalping-aggressiv-v1.sqlite3
ExecStart={python} -B /opt/aban-paper/current/daytrading_start.py --kein-browser --autobot-profil scalping-aggressiv-v1 --autobot-db /var/lib/aban-paper/scalping-aggressiv-v1.sqlite3 --port 8781
Restart=on-failure
RestartSec=15
NotifyAccess=main
WatchdogSec=3min
WatchdogSignal=SIGKILL
KillSignal=SIGINT
KillMode=mixed
TimeoutStopSec=25
UMask=0077
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes
RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6
CapabilityBoundingSet=

[Install]
WantedBy=multi-user.target
'''


def run(command):subprocess.run(command,check=True)


def read_existing_unit():
    try:
        fd = os.open(UNIT, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None
    with os.fdopen(fd, 'rb') as handle:
        mode = os.fstat(handle.fileno()).st_mode
        if not stat.S_ISREG(mode):
            raise RuntimeError('Dienstdatei ist keine reguläre Datei.')
        data = handle.read()
    if not data.startswith(MARKER.encode()):
        raise RuntimeError('Fremde Dienstdatei: keine Änderung.')
    return data, stat.S_IMODE(mode)


def write_unit(data, mode=0o644):
    fd, name = tempfile.mkstemp(prefix=f'.{UNIT.name}-', dir=UNIT.parent)
    staged = Path(name)
    try:
        with os.fdopen(fd, 'wb') as handle:
            handle.write(data)
            os.fchmod(handle.fileno(), mode)
        os.replace(staged, UNIT)
    finally:
        staged.unlink(missing_ok=True)


def point_current(current, target):
    temporary = current.with_name('current.new')
    if temporary.exists() or temporary.is_symlink():
        temporary.unlink()
    temporary.symlink_to(target, target_is_directory=True)
    os.replace(temporary, current)


def activate_release(current, release, unit, previous):
    service = 'aban-paper.service'
    if previous is not None:
        run(['systemctl', 'stop', service])
    try:
        point_current(current, release)
        write_unit(unit)
        run(['systemctl', 'daemon-reload'])
        start = ['start'] if previous is not None else ['enable', '--now']
        run(['systemctl', *start, service])
        wait_for_service()
    except Exception as error:
        if previous is None:
            raise
        old_target, old_unit, old_mode = previous
        try:
            run(['systemctl', 'stop', service])
            point_current(current, old_target)
            write_unit(old_unit, old_mode)
            run(['systemctl', 'daemon-reload'])
            # Eine inaktive und entladene Unit kann bereits ohne Fehlerzustand sein.
            subprocess.run(['systemctl', 'reset-failed', service], check=False)
            run(['systemctl', 'start', service])
            wait_for_service()
        except Exception as recovery:
            raise RuntimeError(
                f'Aktualisierung fehlgeschlagen ({error}). Rückkehr zur vorherigen Version unbestätigt ({recovery}).'
            ) from recovery
        raise RuntimeError(f'Aktualisierung fehlgeschlagen ({error}). Vorherige Version wieder aktiv und erreichbar.') from error


def main():
    if sys.platform!='linux' or os.geteuid()!=0:raise RuntimeError('Auf dem Ubuntu-Server mit sudo python3 install.py ausführen.')
    if sys.version_info<(3,10):raise RuntimeError('Python>=3.10 erforderlich.')
    bundle=Path(__file__).resolve().parent;manifest=verified_payload(bundle)
    if UNIT.is_symlink():raise RuntimeError('Verlinkte Dienstdatei: keine Änderung.')
    installed_unit=read_existing_unit()
    if ROOT.is_symlink() or (ROOT/'MANAGED').is_symlink():raise RuntimeError('Verlinkter Zielordner: keine Änderung.')
    if ROOT.exists() and not (ROOT/'MANAGED').is_file():raise RuntimeError('Unbekannter Zielordner: keine Änderung.')
    node=shutil.which('node');python=shutil.which('python3')
    if not node or not python or not shutil.which('systemctl'):raise RuntimeError('Node>=22.7, Python und systemd müssen vorhanden sein. Keine globale Installation geändert.')
    for path in (node,python):
        if not re.fullmatch(r'/[A-Za-z0-9_./-]+',path) or path.startswith(('/root/','/home/')):raise RuntimeError('Systemweit lesbare Python-/Node-Installation erforderlich.')
    version=subprocess.run([node,'--version'],capture_output=True,text=True,check=True).stdout.strip()
    match=re.fullmatch(r'v(\d+)\.(\d+)\.\S+',version)
    if not match or tuple(map(int,match.groups()))<(22,7):raise RuntimeError('Node>=22.7 erforderlich; Website-Installation nicht verändern.')
    existing=installed_unit is not None
    active_result=subprocess.run(['systemctl','is-active','--quiet','aban-paper.service'],
                                 stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=5)
    if active_result.returncode not in (0,3,4):raise RuntimeError('Dienstzustand nicht bestätigt; keine Änderung.')
    active=active_result.returncode==0
    expected_unit=service_unit(python,str(Path(node).parent)).encode()
    release=ROOT/'releases'/manifest['commit']
    current=ROOT/'current'
    previous=None
    if existing:
        # Ein administrativer Stopp wird durch Paketinstallation nicht aufgehoben.
        if not active:raise RuntimeError('Bestehender Papierdienst ist angehalten. Zustand zuerst prüfen; keine Installation oder Reaktivierung erfolgt.')
        old_unit,old_mode=installed_unit
        if current.is_symlink() and current.resolve()==release and old_unit.replace(b'\r\n',b'\n').replace(b'\r',b'\n')==expected_unit:
            verify_release(release,manifest)
            wait_for_service()
            print('Diese Version läuft bereits und die Papier-API ist erreichbar. Kein Neustart; Pause und Autostart bleiben unverändert.')
            return
        enabled=subprocess.run(['systemctl','is-enabled','aban-paper.service'],capture_output=True,text=True,timeout=5)
        if enabled.returncode!=0 or enabled.stdout.strip()!='enabled':
            raise RuntimeError('Bestehender Autostart ist deaktiviert oder nicht bestätigt. Keine Aktualisierung oder Aktivierung erfolgt.')
        old_release=current.resolve()
        if (not current.is_symlink() or not old_release.is_dir() or old_release.parent!=(ROOT/'releases').resolve()
                or not re.fullmatch('[0-9a-f]{40}',old_release.name)):
            raise RuntimeError('Vorherige verwaltete Version nicht bestätigt. Keine Aktualisierung erfolgt.')
        previous=(os.readlink(current),old_unit,old_mode)
    elif active:
        raise RuntimeError('Aktiver Dienst ohne eigene lokale Dienstdatei; keine Änderung.')
    check_disk()
    if not active:
        with socket.socket() as probe:
            try:probe.bind(('127.0.0.1',8781))
            except OSError:raise RuntimeError('Port8781 bereits belegt; nichts beenden oder ersetzen.') from None
    try:
        user=pwd.getpwnam('aban-paper')
        if user.pw_dir!=str(DATA):raise RuntimeError('Benutzer aban-paper ist anderweitig belegt.')
    except KeyError:run(['useradd','--system','--user-group','--home-dir',str(DATA),'--no-create-home','--shell','/usr/sbin/nologin','aban-paper'])
    run(['runuser','-u','aban-paper','--',node,'--version'])
    release=prepare_release(bundle,manifest)
    if current.exists() and not current.is_symlink():raise RuntimeError('current ist kein Versionslink; nicht ersetzen.')
    activate_release(current, release, expected_unit, previous)
    print('Papierdienst eingerichtet und API erreichbar. Prüfen: systemctl status aban-paper --no-pager')
    print('Oberfläche nur über SSH-Tunnel: ssh -L 8781:127.0.0.1:8781 root@SERVER')
    if existing:
        print('Vorhandene Serverdatenbank und Papierhistorie werden weiter verwendet.')
    else:
        print('Neue Serverdatenbank; PC-Historie und Drive-Desktop-Steuerung wurden nicht übertragen.')


if __name__=='__main__':
    try:
        # Systemweite Installationssperre ohne Lockdatei auf der vollen Root-Partition.
        with open('/run/aban-paper-install.lock','a') as lock:
            try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:raise RuntimeError('Installation läuft bereits.') from None
            main()
    except Exception as error:print('Installation nicht bestätigt: '+str(error),file=sys.stderr);sys.exit(1)
