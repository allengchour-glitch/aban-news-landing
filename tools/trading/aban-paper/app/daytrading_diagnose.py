"""Lokale Papierbot-Diagnose für Betrieb und Claude Code; nur lesender HTTP-Aufruf."""
import argparse
import json
import math
import time
import urllib.request
from daytrading_mehr_trades import NoRedirect, request
from daytrading_remote_analysis import remote_analysis, object_value, fresh


def counter(value):
    return value if type(value) is int and 0 <= value <= 9007199254740991 else None


def diagnose(status, now):
    """Nur erlaubte Metadaten ausgeben, nie Steuerschlüssel oder Rohfehlermeldungen."""
    status = object_value(status)
    analysis = remote_analysis(status, now)
    loop_fresh = analysis['fresh'] and fresh(object_value(status.get('health')).get('lastCheck'), now, 20000)
    symbols = object_value(status.get('settings')).get('markets', [])
    reports = object_value(object_value(status.get('analysis')).get('reports'))
    complete = bool(loop_fresh and analysis['marketCount'] and analysis['analysisFresh']
                    and set(reports) == set(symbols)
                    and all(object_value(reports[s]).get('status') == 'observed'
                            and object_value(reports[s]).get('profile') == status.get('profile')
                            for s in symbols))
    report = {'format': 'aban-paper-diagnosis', 'version': 1, 'checkedAt': now,
              'state': 'unconfirmed', 'label': 'Dienst unbestätigt',
              'nextStep': 'Papierdienst und aktuellen Status prüfen. Keinen zweiten Dienst starten.',
              'fresh': bool(loop_fresh), 'analysisFresh': bool(loop_fresh and analysis['analysisFresh']), 'analysisComplete': complete,
              'marketCount': analysis['marketCount'], 'decisionCounts': analysis['decisionCounts'],
              'openPositions': counter(object_value(status.get('parallel')).get('openPositions')),
              'closedTrades': counter(status.get('closedTrades')), 'retrySeconds': None,
              'actionsExecuted': False}
    retry = status.get('retryUntil')
    tick = fresh(status.get('lastTick'), now, 20000)
    health = object_value(status.get('health'))
    if status.get('available') is not True or status.get('paperOnly') is not True:
        report['fresh'] = report['analysisFresh'] = report['analysisComplete'] = False
        return report
    if health.get('state') == 'stopped':
        report.update(state='stopped', label='Papierdienst angehalten',
                      nextStep='Ursache im Dienststatus prüfen. Gespeicherte Pause beibehalten.')
    elif type(retry) in (int, float) and math.isfinite(retry) and 0 < retry-now <= 86400000:
        report.update(state='provider-wait', label='Anbieter-Wartefrist aktiv',
                      retrySeconds=math.ceil((retry-now)/1000),
                      nextStep='Wartefrist ablaufen lassen. Danach Datenfrische erneut prüfen; keinen Sofortabruf erzwingen.')
    elif status.get('error') or object_value(status.get('incident')).get('active') is True:
        report.update(state='fault', label='Störung gemeldet',
                      nextStep='Dienstübersicht prüfen. Erholung erst mit frischen Kursen und bestätigter Analyse annehmen.')
    elif not tick or not loop_fresh or not analysis['marketCount']:
        pass
    elif status.get('pendingClosures') and counter(status.get('pendingClosures')) is not None:
        report.update(state='closing', label='Papierausstieg ausstehend',
                      nextStep='Frischen Ausstiegskurs abwarten; vorgemerkt bedeutet noch nicht geschlossen.')
    elif status.get('desiredRunning') is False:
        report.update(state='paused', label='Neue Einstiege pausiert',
                      nextStep='Pause bleibt gespeichert. Offene Positionen und Kursalter in der Übersicht prüfen.')
    elif status.get('running') is not True:
        report.update(state='starting', label='Start vorgemerkt',
                      nextStep='Nächsten bestätigten Datenzyklus abwarten; noch keine laufende Ausführung bestätigt.')
    elif not complete or analysis['decisionCounts']['unknown']:
        report.update(state='analysis-wait', label='Analyse noch nicht vollständig bestätigt',
                      nextStep='Datenzyklus und betroffene Märkte prüfen. Unbekannte Entscheidungen sind keine Einstiegssignale.')
    else:
        report.update(state='observing', label='Papierbot beobachtet und prüft',
                      nextStep='Signale und Filter entscheiden über Einstiege. Mehr Prüfungen garantieren keine Trades.')
    if report['state'] in ('stopped', 'provider-wait', 'fault', 'unconfirmed'):
        report['analysisFresh'] = report['analysisComplete'] = False
    return report


def main(argv=None, fetch=None, clock=lambda: int(time.time()*1000)):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true', help='Begrenzten Bericht für lokale Werkzeuge ausgeben')
    args = parser.parse_args(argv)
    try:
        if fetch is None:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
            status = request(opener)
        else:
            status = fetch()
        report = diagnose(status, clock())
    except Exception:
        report = diagnose(None, clock())
        report.update(state='unreachable', label='Papierdienst nicht bestätigt',
                      nextStep='Auf Hetzner systemctl status aban-paper prüfen. Keine zweite Instanz starten.')
    if args.json:
        print(json.dumps(report, ensure_ascii=False, allow_nan=False))
    else:
        print(report['label']);print(report['nextStep'])
        if report['retrySeconds'] is not None:
            print('Anbieter-Wartefrist: noch', report['retrySeconds'], 'Sekunden.')
        print('Märkte:', report['marketCount'], '| offene Papierpositionen:',
              report['openPositions'] if report['openPositions'] is not None else 'unbekannt')
        print('Diese Diagnose hat keine Steuerbefehle ausgeführt.')
    return 0 if report['state'] in ('paused', 'observing') else 1 if report['state'] == 'unreachable' else 2


if __name__ == '__main__':
    raise SystemExit(main())
