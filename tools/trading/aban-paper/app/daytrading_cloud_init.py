"""Neue Cloud-Papierdatenbank einmalig vorbereiten; Neustarts respektieren Pause/Stop."""
import argparse
from pathlib import Path
from daytrading_autobot import PaperService
from daytrading_markets import discover_markets


def initialize(path,discover=discover_markets,service_type=PaperService):
    path=Path(path)
    if path.exists():return 'Bestehende Papierdatenbank bleibt unverändert.'
    selected=None;scan_failed=False;retry=0
    try:selected=discover()
    except Exception as error:
        scan_failed=True;retry=getattr(error,'retry_until',0)
    service=service_type(path,profile='scalping-aggressiv-v1',continuous=True,symbols=selected)
    try:
        if scan_failed:
            service.market_data.retry_until=max(service.market_data.retry_until,retry)
            service.command('pause')
            return 'Marktscan nicht bestätigt; neue Einstiege pausiert. Bekannte Papierbücher bleiben überwachbar.'
        service.command('full-paper')
        return 'Neue Cloud-Papierdatenbank: Maximum/Daueranalyse vorbereitet. Keine echten Orders.'
    finally:service.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--db',type=Path,required=True)
    args=parser.parse_args();print(initialize(args.db))
