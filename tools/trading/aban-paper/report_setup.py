#!/usr/bin/env python3
"""Täglichen reinen Papier-Lesebericht einrichten; ohne --apply nur prüfen."""
import argparse
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import pwd
import re
import shlex
import stat
import subprocess
import sys
import tempfile
import time

ROOT=Path('/opt/aban-paper')
DATA=Path('/var/lib/aban-paper')
DB=DATA/'scalping-aggressiv-v1.sqlite3'
REVIEW=ROOT/'review'
REPORTER=REVIEW/'readonly_report.py'
REPORTS=DATA/'reports'
UNITS=Path('/etc/systemd/system')
SERVICE='aban-paper-review.service'
TIMER='aban-paper-review.timer'
BOT='aban-paper.service'
MARKER='# Managed by ABAN daily paper report installer'
ROOT_UID=0
MAX_SOURCE=256*1024
MAX_REPORT=1024*1024


class SetupError(RuntimeError):pass


def sha256_argument(value):
    if not re.fullmatch('[0-9a-fA-F]{64}',value):raise argparse.ArgumentTypeError('Vollständige Reporter-SHA256 erforderlich.')
    return value.lower()


def regular_bytes(path,limit,uid):
    path=Path(path)
    if any(p.is_symlink() for p in (path,*path.parents)):raise SetupError('SYMLINK_REFUSED')
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(fd,'rb') as stream:
        info=os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid!=uid or info.st_mode&0o022:raise SetupError('FILE_OWNER_OR_MODE_UNKNOWN')
        if info.st_size>limit:raise SetupError('FILE_TOO_LARGE')
        raw=stream.read(limit+1)
        if len(raw)>limit:raise SetupError('FILE_TOO_LARGE')
        return raw


def verified_source(path,digest):
    raw=regular_bytes(path,MAX_SOURCE,ROOT_UID)
    if hashlib.sha256(raw).hexdigest()!=sha256_argument(digest):raise SetupError('REPORTER_HASH_MISMATCH')
    compile(raw,'readonly_report.py','exec')
    return raw


def systemctl(*args):
    return subprocess.run(['systemctl',*args],capture_output=True,text=True,timeout=150,check=True)


def active(name):
    result=subprocess.run(['systemctl','is-active','--quiet',name],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10)
    if result.returncode not in (0,3,4):raise SetupError('UNIT_STATE_UNKNOWN')
    return result.returncode==0


def enabled(name):
    result=subprocess.run(['systemctl','is-enabled',name],capture_output=True,text=True,timeout=10)
    return result.returncode==0 and result.stdout.strip()=='enabled'


def review_running():
    result=subprocess.run(['systemctl','show',SERVICE,'--property=LoadState,ActiveState,FragmentPath'],
                          capture_output=True,text=True,timeout=10,check=True)
    values=dict(line.split('=',1) for line in result.stdout.splitlines() if '=' in line)
    if values.get('LoadState')=='not-found':return False
    if values.get('LoadState')!='loaded' or values.get('FragmentPath')!=str(UNITS/SERVICE):
        raise SetupError('EXISTING_REVIEW_SERVICE_UNKNOWN')
    state=values.get('ActiveState')
    if state in ('active','activating','reloading','deactivating'):return True
    if state in ('inactive','failed'):return False
    raise SetupError('REVIEW_SERVICE_STATE_UNKNOWN')


def completed_date():
    return (datetime.fromtimestamp(time.time(),ZoneInfo('Europe/Zurich')).date()-timedelta(days=1)).isoformat()


def argv(value):
    match=re.search(r'argv\[\]=(.*?) ;',value)
    if not match:raise SetupError('BOT_COMMAND_UNKNOWN')
    return shlex.split(match.group(1))


def validate_environment():
    properties=systemctl('show',BOT,'--property=User,Group,WorkingDirectory,ExecStart,ExecStartPre,LoadState,ActiveState,FragmentPath').stdout
    values=dict(line.split('=',1) for line in properties.splitlines() if '=' in line)
    expected={'User':'aban-paper','Group':'aban-paper','WorkingDirectory':str(DATA),'LoadState':'loaded',
              'ActiveState':'active','FragmentPath':str(UNITS/BOT)}
    if any(values.get(k)!=v for k,v in expected.items()):raise SetupError('EXPECTED_ACTIVE_PAPER_SERVICE_REQUIRED')
    command=argv(values.get('ExecStart',''))
    if not command or not re.fullmatch(r'/(?:usr|opt)/[A-Za-z0-9_./-]+',command[0]):raise SetupError('PYTHON_PATH_UNKNOWN')
    python=command[0]
    if command!=[python,'-B',str(ROOT/'current/daytrading_start.py'),'--kein-browser','--autobot-profil','scalping-aggressiv-v1',
                 '--autobot-db',str(DB),'--port','8781']:raise SetupError('BOT_COMMAND_UNKNOWN')
    if argv(values.get('ExecStartPre',''))!=[python,'-B',str(ROOT/'current/daytrading_cloud_init.py'),'--db',str(DB)]:raise SetupError('BOT_PRESTART_UNKNOWN')
    current=ROOT/'current'
    if not current.is_symlink():raise SetupError('CURRENT_RELEASE_UNKNOWN')
    release=current.resolve(strict=True)
    if release.parent!=ROOT/'releases' or not re.fullmatch('[0-9a-f]{40}',release.name):raise SetupError('CURRENT_RELEASE_UNKNOWN')
    for path in (ROOT,ROOT/'releases',release,DATA):
        if path.is_symlink() or not path.is_dir() or path.stat().st_mode&0o022:raise SetupError('DIRECTORY_UNKNOWN')
        if path!=DATA and path.stat().st_uid!=ROOT_UID:raise SetupError('RELEASE_OWNER_UNKNOWN')
    user=pwd.getpwnam('aban-paper')
    if user.pw_dir!=str(DATA) or not DB.is_file() or DB.is_symlink() or DB.stat().st_uid!=user.pw_uid:raise SetupError('EXISTING_PAPER_DATABASE_REQUIRED')
    return python,user


def service_unit(python):
    return f'''{MARKER}
[Unit]
Description=ABAN daily paper report (read only)

[Service]
Type=oneshot
User=aban-paper
Group=aban-paper
WorkingDirectory={DATA}
ExecStart={python} -B {REPORTER} --write
Environment=PYTHONDONTWRITEBYTECODE=1
Environment=PYTHONUNBUFFERED=1
UMask=0077
TimeoutStartSec=120
NoNewPrivileges=yes
PrivateNetwork=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectSystem=strict
ProtectHome=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectControlGroups=yes
ReadOnlyPaths={DATA} {ROOT}
ReadWritePaths={REPORTS}
CapabilityBoundingSet=
'''


def timer_unit():
    return f'''{MARKER}
[Unit]
Description=ABAN paper report daily at 00:05 Europe/Zurich

[Timer]
OnCalendar=*-*-* 00:05:00 Europe/Zurich
Persistent=true
RandomizedDelaySec=120
AccuracySec=1s
Unit={SERVICE}

[Install]
WantedBy=timers.target
'''


def preflight_targets(user):
    for name in (SERVICE,TIMER):
        unit=UNITS/name
        if unit.exists() or unit.is_symlink():
            raw=regular_bytes(unit,64*1024,ROOT_UID)
            if not raw.startswith((MARKER+'\n').encode()):raise SetupError('FOREIGN_REVIEW_UNIT_REFUSED')
        dropin=UNITS/(name+'.d')
        if dropin.exists() or dropin.is_symlink():raise SetupError('REVIEW_DROPIN_REQUIRES_CHECK')
    if REVIEW.exists() or REVIEW.is_symlink():
        if REVIEW.is_symlink() or not REVIEW.is_dir() or REVIEW.stat().st_uid!=ROOT_UID or REVIEW.stat().st_mode&0o022:raise SetupError('REVIEW_DIRECTORY_UNKNOWN')
        if regular_bytes(REVIEW/'MANAGED',1024,ROOT_UID)!=(MARKER+'\n').encode():raise SetupError('REVIEW_DIRECTORY_UNKNOWN')
    if REPORTER.exists() or REPORTER.is_symlink():regular_bytes(REPORTER,MAX_SOURCE,ROOT_UID)
    if REPORTS.exists() or REPORTS.is_symlink():
        if REPORTS.is_symlink() or not REPORTS.is_dir() or REPORTS.stat().st_uid!=user.pw_uid or stat.S_IMODE(REPORTS.stat().st_mode)!=0o700:
            raise SetupError('PRIVATE_REPORT_DIRECTORY_REQUIRED')


def atomic_write(path,raw,mode=0o644):
    descriptor,name=tempfile.mkstemp(prefix='.'+path.name+'-',dir=path.parent)
    temporary=Path(name)
    try:
        with os.fdopen(descriptor,'wb') as stream:
            stream.write(raw);stream.flush();os.fsync(stream.fileno());os.fchmod(stream.fileno(),mode)
        os.replace(temporary,path)
    finally:
        if temporary.exists():temporary.unlink()


def confirmed_report(uid,since=0):
    raw=regular_bytes(REPORTS/'latest.json',MAX_REPORT,uid)
    report=json.loads(raw,parse_constant=lambda _:(_ for _ in ()).throw(SetupError('REPORT_NUMBER_INVALID')))
    if not isinstance(report,dict):raise SetupError('REPORT_NOT_CONFIRMED')
    stamp=report.get('createdAt')
    if (report.get('format')!='aban-paper-daily-report' or report.get('version')!=1
            or report.get('readOnly') is not True or report.get('paperOnly') is not True
            or report.get('status') not in ('complete','partial')
            or type(report.get('throughJournalId')) is not int or report['throughJournalId']<0
            or type(stamp) not in (int,float) or not math.isfinite(stamp)
            or not since<=stamp<=time.time()*1000+1000
            or report.get('reportDate')!=completed_date()):
        raise SetupError('REPORT_NOT_CONFIRMED')
    return {'reportDate':report['reportDate'],'createdAt':stamp,'status':report['status']}


def configure(report_file,digest,apply=False):
    raw=verified_source(report_file,digest)
    python,user=validate_environment()
    preflight_targets(user)
    desired={REPORTER:raw,UNITS/SERVICE:service_unit(python).encode(),UNITS/TIMER:timer_unit().encode()}
    matches=all(path.is_file() and regular_bytes(path,MAX_SOURCE,ROOT_UID)==content for path,content in desired.items())
    if not apply:return {'result':'DRY_RUN','sameFiles':matches,'schedule':'00:05 Europe/Zurich','readOnly':True}
    if matches and active(TIMER) and enabled(TIMER):
        try:report=confirmed_report(user.pw_uid,time.time()*1000-36*60*60*1000)
        except (SetupError,OSError,ValueError):pass
        else:return {'result':'ALREADY_CONFIGURED',**report,'readOnly':True}
    if review_running():raise SetupError('REVIEW_ALREADY_RUNNING_RETRY_AFTER_COMPLETION')
    if not REVIEW.exists():
        REVIEW.mkdir(mode=0o755);REVIEW.chmod(0o755)
        atomic_write(REVIEW/'MANAGED',(MARKER+'\n').encode())
    if not REPORTS.exists():
        REPORTS.mkdir(mode=0o700);os.chown(REPORTS,user.pw_uid,user.pw_gid)
    for path,content in desired.items():
        if not path.is_file() or regular_bytes(path,MAX_SOURCE,ROOT_UID)!=content:atomic_write(path,content)
    systemctl('daemon-reload')
    latest=REPORTS/'latest.json'
    previous=(latest.stat().st_ino,latest.stat().st_mtime_ns) if latest.is_file() else None
    started=time.time()*1000-1000
    systemctl('start',SERVICE)
    report=confirmed_report(user.pw_uid,started)
    if previous==(latest.stat().st_ino,latest.stat().st_mtime_ns):raise SetupError('FRESH_REPORT_NOT_CONFIRMED')
    systemctl('enable','--now',TIMER)
    if not active(TIMER) or not enabled(TIMER):raise SetupError('DAILY_TIMER_NOT_CONFIRMED')
    return {'result':'CONFIGURED',**report,'readOnly':True,'schedule':'00:05 Europe/Zurich'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report-file',type=Path,required=True)
    parser.add_argument('--report-sha256',type=sha256_argument,required=True)
    parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    if sys.platform!='linux' or os.geteuid()!=0:raise SetupError('ROOT_ON_HETZNER_REQUIRED')
    os.umask(0o077)
    descriptor=os.open('/run/aban-paper-review-install.lock',os.O_CREAT|os.O_WRONLY|os.O_NOFOLLOW,0o600)
    with os.fdopen(descriptor,'w') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise SetupError('REVIEW_SETUP_ALREADY_RUNNING') from None
        return configure(args.report_file,args.report_sha256,args.apply)


if __name__=='__main__':
    try:print(json.dumps(main(),ensure_ascii=False),flush=True)
    except Exception as error:
        code=str(error) if isinstance(error,SetupError) else 'REPORT_SETUP_NOT_CONFIRMED'
        print(json.dumps({'result':'FAILED','code':code}),flush=True);sys.exit(1)
