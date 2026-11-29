"""Ein Einstieg für dauerhaftes Papier-Scalping; keine privaten Orders."""
import ctypes
import os
from pathlib import Path
import subprocess
import sys
import time
import threading
from daytrading_drive_control import configure,DATA
from daytrading_autobot import SingleOwner,DEFAULT_DB
import urllib.error
import urllib.request
from daytrading_mehr_trades import request, NoRedirect, PROFILE


def ensure_free():
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    try:request(opener)
    except urllib.error.URLError as error:
        reason=error.reason
        if isinstance(reason,ConnectionRefusedError) or isinstance(reason,OSError) and reason.errno in (111,10061):return
        raise RuntimeError('Dienststatus unklar; keine zweite Instanz starten.') from None
    raise RuntimeError('Auf Port8781 läuft bereits ein Papierdienst. Bisheriges Serverfenster zuerst mit Strg+C beenden.')


def prevent_sleep(enabled):
    # Nur während dieses Prozesses; kein geänderter Energiesparplan, Bildschirm darf ausgehen.
    if os.name=='nt':
        if not ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (1 if enabled else 0)):
            raise RuntimeError('Windows-Wachhalten nicht bestätigt. Energiesparmodus am PC prüfen.')


def saved_account_exists():
    path=DEFAULT_DB.with_name(PROFILE+'.sqlite3')
    # Auch unvollständige SQLite-Dateien nicht als Erlaubnis zum Zurücksetzen behandeln.
    return any(p.exists() for p in (path,path.with_name(path.name+'-wal'),path.with_name(path.name+'-journal')))


def supervise(spawn=subprocess.Popen,probe=ensure_free,wait=time.sleep,clock=time.monotonic,saved_account=saved_account_exists):
    first=True;failures=0
    while True:
        probe()
        command=[sys.executable,str(Path(__file__).with_name('daytrading_start.py')),
                 '--autobot-profil',PROFILE,'--port','8781']
        if first:
            if not saved_account():command+=['--breiter-markt','--papier-maximum']
        else:command+=['--kein-browser']
        first=False
        started=clock();child=spawn(command)
        try:code=child.wait()
        except KeyboardInterrupt:
            # Dasselbe Konsolenfenster: Strg+C erreicht auch den Papier-Server.
            try:child.wait(timeout=10)
            except subprocess.TimeoutExpired:
                child.terminate();child.wait(timeout=10)
            return 0
        if code==0:return 0  # Bewusstes Beenden wird nie rückgängig gemacht.
        if clock()-started>=300:failures=0
        failures+=1
        if failures>=5:raise RuntimeError('Fünf schnelle Serverabbrüche. Dauerstarter angehalten; Fehler im Fenster prüfen.')
        delay=min(60,15*failures)
        print(f'Papier-Server abgebrochen. Neustart in {delay}s; gespeicherte Pause/Stopps bleiben erhalten.')
        wait(delay)


def main():
    stop=threading.Event();remote_thread=None;owner=None
    try:
        DATA.mkdir(parents=True,exist_ok=True)
        owner=SingleOwner(str(DATA/'dauerstarter.lock'))
        ensure_free()
        remote=configure()
        if remote:
            remote_thread=remote.start(stop)
            print('Drive-Papiersteuerung eingerichtet; Verbindungsstand in ABAN-STATUS.json prüfen.')
        prevent_sleep(True)
        print('DAUER-SCALPING · NUR PAPIER · 100 USDT je Trade · gespeicherte Pause und Positionsgrenze bleiben erhalten')
        print('Browser darf geschlossen werden. Zum Beenden Strg+C in diesem Fenster.')
        return supervise()
    except KeyboardInterrupt:return 0
    except Exception as error:
        print(str(error) if isinstance(error,RuntimeError) else 'Start nicht bestätigt. Serverfenster und installierte Python-/Node-Version prüfen.')
        return 1
    finally:
        stop.set()
        if remote_thread:remote_thread.join(timeout=7)
        if owner:owner.close()
        try:prevent_sleep(False)
        except Exception:pass


if __name__=='__main__':sys.exit(main())
