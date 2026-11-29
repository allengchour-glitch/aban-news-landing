#!/usr/bin/env python3
"""Privates Papierpaket einmal laden, prüfen und auf Hetzner installieren."""
import argparse
import fcntl
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import select
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import zipfile

REMOTE = 'gdrive:ABAN-Papiersteuerung/ABAN-Hetzner-Paper.zip'
HOLD_REMOTE = 'gdrive:ABAN-Serverautomation/ABAN-BINANCE-DAUERPOSITION-v1.zip'
PROFIT_REMOTE = 'gdrive:ABAN-Serverautomation/ABAN-BINANCE-GEWINNMITNAHME-v1.zip'
QUOTE_REMOTE = 'gdrive:ABAN-Serverautomation/ABAN-BINANCE-KURSPRUEFUNG-v1.zip'
MARKET_ANALYSIS_REMOTE = 'gdrive:ABAN-Serverautomation/ABAN-BINANCE-MARKTANALYSE-v1.zip'
DASHBOARD_REMOTE = 'gdrive:ABAN-Serverautomation/ABAN-BINANCE-HANDELSDASHBOARD-v1.zip'
BUDGET_REMOTE = 'gdrive:ABAN-Serverautomation/ABAN-BINANCE-PAPIERBUDGET-v1.zip'
LIQUIDITY_REMOTE = 'gdrive:ABAN-Serverautomation/ABAN-BINANCE-LIQUIDITAET-v1.zip'
WALLET_REMOTE = 'gdrive:ABAN-Serverautomation/ABAN-BINANCE-PAPIERKONTO-v1.zip'
FILL_REMOTE = 'gdrive:ABAN-Serverautomation/ABAN-BINANCE-PAPIERFUELLUNG-v1.zip'
WORK = Path('/run/aban-backup')
MAX_DOWNLOAD = 32 * 1024 * 1024
MAX_EXPANDED = 128 * 1024 * 1024
MAX_FILE = 16 * 1024 * 1024
MAX_ENTRIES = 4096
PREFIX = 'ABAN-Hetzner-Paper'


class SetupError(RuntimeError):
    pass


def sha256_argument(value):
    if not re.fullmatch(r'[a-fA-F0-9]{64}', value):
        raise argparse.ArgumentTypeError('Die vollständige SHA256 des bestätigten Pakets ist erforderlich.')
    return value.lower()


def download(command, target, timeout=180, max_bytes=MAX_DOWNLOAD):
    """Ein einzelner Stream mit Zeit- und Größenlimit; keine lokalen Voll-Logs."""
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    deadline = time.monotonic() + timeout
    size = 0
    try:
        fd = process.stdout.fileno()
        os.set_blocking(fd, False)
        with Path(target).open('xb') as out:
            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise SetupError('Download dauert zu lange. Verbindung und Drive-Anmeldung prüfen.')
                if not select.select([fd], [], [], min(1, remaining))[0]:
                    continue
                chunk = os.read(fd, min(65536, max_bytes + 1 - size))
                if not chunk:
                    break
                size += len(chunk)
                if size > max_bytes:
                    raise SetupError('Paket überschreitet die erlaubte Downloadgröße.')
                out.write(chunk)
        if process.wait(timeout=max(.1, deadline - time.monotonic())) != 0:
            raise SetupError('Download nicht bestätigt. Drive-Anmeldung und Paketnamen prüfen.')
        if not size:
            raise SetupError('Download ist leer.')
    except subprocess.TimeoutExpired:
        raise SetupError('Downloadprozess endet nicht rechtzeitig.') from None
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()
        process.stdout.close()


def verify_archive(path, expected):
    if Path(path).stat().st_size > MAX_DOWNLOAD:
        raise SetupError('Paket ist zu groß.')
    with Path(path).open('rb') as stream:
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(65536), b''):
            digest.update(chunk)
    if digest.hexdigest() != sha256_argument(expected):
        raise SetupError('Paketprüfsumme stimmt nicht. Installer wurde nicht gestartet.')


def safe_extract(path, destination):
    """Vor jedem Schreiben gesamten Dateisatz prüfen; nur normale Dateien zulassen."""
    destination = Path(destination)
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        if not entries or len(entries) > MAX_ENTRIES:
            raise SetupError('Ungültige Anzahl von Paketdateien.')
        names = {}
        total = 0
        for entry in entries:
            name = entry.filename
            relative = PurePosixPath(name)
            canonical = relative.as_posix() + ('/' if entry.is_dir() else '')
            if (entry.orig_filename != name or name != canonical or '\\' in name or ':' in name
                    or any(ord(c) < 32 for c in name) or relative.is_absolute()
                    or '..' in relative.parts or not relative.parts or relative.parts[0] != PREFIX):
                raise SetupError('Ungültiger Pfad im Paket.')
            key = relative.as_posix()
            if key in names:
                raise SetupError('Doppelter Pfad im Paket.')
            names[key] = entry.is_dir()
            mode = stat.S_IFMT(entry.external_attr >> 16)
            if mode not in (0, stat.S_IFDIR if entry.is_dir() else stat.S_IFREG):
                raise SetupError('Paket enthält Links oder besondere Dateitypen.')
            if entry.flag_bits & 1:
                raise SetupError('Verschlüsselte ZIP-Dateien sind kein Programmpaket.')
            if entry.file_size < 0 or entry.file_size > MAX_FILE or (entry.is_dir() and entry.file_size):
                raise SetupError('Ungültige Dateigröße im Paket.')
            total += entry.file_size
            if total > MAX_EXPANDED:
                raise SetupError('Entpacktes Paket ist zu groß.')
            if not entry.is_dir() and not (key in {f'{PREFIX}/install.py', f'{PREFIX}/manifest.json',
                                                    f'{PREFIX}/README.md'} or key.startswith(f'{PREFIX}/app/')):
                raise SetupError('Unbekannte Datei außerhalb des Programms.')
        for name in names:
            for parent in PurePosixPath(name).parents:
                if names.get(parent.as_posix()) is False:
                    raise SetupError('Datei und Verzeichnis kollidieren im Paket.')
        if any(names.get(f'{PREFIX}/{name}') is not False for name in ('install.py', 'manifest.json')):
            raise SetupError('Installer oder Manifest fehlt.')
        # Frisches privates Verzeichnis: auch vorhandene Links werden nicht übernommen.
        destination.mkdir(mode=0o700)
        for entry in entries:
            target = destination / entry.filename
            if entry.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(entry) as source, target.open('xb') as out:
                shutil.copyfileobj(source, out, length=65536)
    return destination / PREFIX


def install_bundle(archive, digest, destination, run=subprocess.run):
    verify_archive(archive, digest)
    bundle = safe_extract(archive, destination)
    result = run([sys.executable, '-B', str(bundle / 'install.py')], cwd=bundle, timeout=300, check=False)
    if result.returncode != 0:
        raise SetupError('Installer hat keinen erfolgreichen Abschluss bestätigt. Seine Meldung oben prüfen.')


def package_remote(package):
    """Nur feste private Paketnamen; kein frei wählbarer Downloadpfad."""
    if package == 'standard':
        return REMOTE
    if package == 'dauerposition':
        return HOLD_REMOTE
    if package == 'gewinnmitnahme':
        return PROFIT_REMOTE
    if package == 'kurspruefung':
        return QUOTE_REMOTE
    if package == 'marktanalyse':
        return MARKET_ANALYSIS_REMOTE
    if package == 'handelsdashboard':
        return DASHBOARD_REMOTE
    if package == 'papierbudget':
        return BUDGET_REMOTE
    if package == 'liquiditaet':
        return LIQUIDITY_REMOTE
    if package == 'papierkonto':
        return WALLET_REMOTE
    if package == 'papierfuellung':
        return FILL_REMOTE
    raise SetupError('Unbekannte Paketauswahl.')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sha256', required=True, type=sha256_argument)
    parser.add_argument('--paket', choices=('standard', 'dauerposition', 'gewinnmitnahme', 'kurspruefung',
                                           'marktanalyse', 'handelsdashboard', 'papierbudget', 'liquiditaet',
                                           'papierkonto', 'papierfuellung'),
                        default='standard')
    args = parser.parse_args(argv)
    remote = package_remote(args.paket)
    if sys.platform != 'linux' or os.geteuid() != 0:
        raise SetupError('Im verbundenen Hetzner-Terminal als root ausführen.')
    os.umask(0o077)
    config = WORK / 'rclone.conf'
    if not (WORK / 'rclone').is_file() or not os.access(WORK / 'rclone', os.X_OK):
        raise SetupError('rclone im RAM fehlt. Bestehende Drive-Einrichtung prüfen.')
    if config.is_symlink() or not config.is_file() or config.stat().st_uid != 0 or config.stat().st_mode & 0o077:
        raise SetupError('Private root-Drive-Konfiguration fehlt oder Rechte sind zu weit.')
    if shutil.disk_usage('/var/tmp').free < 512 * 1024 * 1024:
        raise SetupError('Weniger als 512 MiB frei. Keine Dateien wurden gelöscht.')
    fd = os.open('/run/aban-paper-setup.lock', os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'w') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise SetupError('Einrichtungsprozess läuft bereits. Keinen zweiten starten.') from None
        with tempfile.TemporaryDirectory(prefix='aban-paper-setup-', dir='/var/tmp') as folder:
            temp = Path(folder)
            archive = temp / 'paper.zip'
            print('1/3: Privates Papierpaket wird geladen.', flush=True)
            download([str(WORK / 'rclone'), '--config', str(config), '--cache-dir', str(temp / 'cache'),
                      '--temp-dir', str(temp), '--contimeout', '10s', '--timeout', '30s', '--retries', '1',
                      'cat', remote], archive)
            print('2/3: Prüfsumme und Paketinhalt werden geprüft.', flush=True)
            install_bundle(archive, args.sha256, temp / 'unpacked')
            print('3/3: Installer erfolgreich beendet. Papierdienst über SSH-Tunnel öffnen.', flush=True)


if __name__ == '__main__':
    try:
        main()
    except (SetupError, OSError, ValueError, zipfile.BadZipFile, subprocess.TimeoutExpired) as error:
        message = str(error) if isinstance(error, SetupError) else 'Lokale Datei-, Paket- oder Zeitprüfung fehlgeschlagen.'
        print('Einrichtung nicht bestätigt: ' + message, file=sys.stderr, flush=True)
        sys.exit(1)
