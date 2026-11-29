"""Mehr gleichzeitige Papier-Trades, ausschließlich im lokalen 100-USDT-Profil."""
import argparse
import copy
import json
import math
import re
import subprocess
import sys
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

BASE = 'http://127.0.0.1:8781'
PROFILE = 'scalping-aggressiv-v1'


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def request(opener, action=None, token=None):
    headers = {'Origin': BASE}
    body = None
    if action is not None:
        headers.update({'Content-Type': 'application/json', 'X-Autobot-Token': token})
        body = json.dumps(action).encode('utf-8')
    req = urllib.request.Request(BASE + '/api/autobot' + ('/control' if body else ''), data=body, headers=headers)
    with opener.open(req, timeout=3) as response:
        raw = response.read(1024 * 1024 + 1)
    if len(raw) > 1024 * 1024:
        raise ValueError('Statusantwort zu groß.')
    data = json.loads(raw, parse_constant=lambda _: (_ for _ in ()).throw(ValueError('Ungültige Statuszahl.')))
    return paper_status(data)


def paper_status(data):
    settings = data.get('settings', {}) if isinstance(data, dict) else {}
    execution = settings.get('execution', {}) if isinstance(settings, dict) else {}
    if not (isinstance(data, dict) and isinstance(settings, dict) and isinstance(execution, dict)
            and data.get('available') is True and data.get('paperOnly') is True
            and data.get('profile') == PROFILE and settings.get('format') == 'aban-paper-settings'
            and settings.get('profile') == PROFILE and settings.get('paperOnly') is True
            and settings.get('amount') == 100 and execution.get('privateOrders') is False):
        raise ValueError('Kein bestätigter 100-USDT-Papierdienst; nichts weiter starten.')
    return data


def service_settings(status):
    """Feste Freigabegrenzen des vorhandenen Dienstes vor jeder Änderung bestätigen."""
    paper_status(status)
    settings = status['settings']
    limits, parallel, markets = settings.get('limits'), status.get('parallel'), settings.get('markets')
    if (not isinstance(limits, dict) or not isinstance(parallel, dict)
            or type(limits.get('maxPositions')) is not int or not 1 <= limits['maxPositions'] <= 8
            or type(parallel.get('maxPositions')) is not int or parallel['maxPositions'] != limits['maxPositions']
            or any(type(source.get(key)) not in (int, float) or source[key] != expected
                   for source in (limits, parallel) for key, expected in (('maxAmount', 800), ('maxStopRisk', 12)))
            or type(parallel.get('entryAmount')) not in (int, float) or parallel['entryAmount'] != 100
            or type(limits.get('maxPositionsByAmount')) is not int
            or limits['maxPositionsByAmount'] != limits['maxPositions']
            or not isinstance(markets, list) or not 2 <= len(markets) <= 20
            or any(not isinstance(s, str) or not re.fullmatch(r'[A-Z0-9]{2,16}USDT', s) for s in markets)
            or len(set(markets)) != len(markets) or not {'BTCUSDT', 'ETHUSDT'}.issubset(markets)
            or any(type(status.get(key)) is not bool for key in ('desiredRunning', 'running', 'continuousAnalysis'))
            or type(settings.get('continuousAnalysis')) is not bool
            or settings['continuousAnalysis'] != status['continuousAnalysis']):
        raise ValueError('Bestehende Papiergrenzen oder Steuerzustände nicht bestätigt.')
    return settings


def service_maximum(opener, status):
    """Nur vorhandenen Dienst konfigurieren; keine Kurse, Browser, Prozesse oder Kontoresets."""
    initial = service_settings(status)
    expected = copy.deepcopy(initial)
    expected['continuousAnalysis'] = True
    expected['limits']['maxPositions'] = 8
    expected['limits']['maxPositionsByAmount'] = 8
    expected_json = json.dumps(expected, sort_keys=True, separators=(',', ':'), allow_nan=False)
    already = (status['desiredRunning'] is True and status['continuousAnalysis'] is True
               and initial['limits']['maxPositions'] == 8)

    def verify(candidate):
        actual = json.dumps(service_settings(candidate), sort_keys=True, separators=(',', ':'), allow_nan=False)
        if actual != expected_json or candidate['desiredRunning'] is not True:
            raise ValueError('Papier-Maximum oder unveränderte Einstellungen nicht bestätigt.')

    if not already:
        token = status.get('controlToken')
        if not isinstance(token, str) or not re.fullmatch(r'[A-Za-z0-9_-]{32,128}', token):
            raise ValueError('Lokaler Steuerschlüssel fehlt oder ist ungültig.')
        verify(request(opener, {'action': 'full-paper'}, token))
    # Unabhängige Rücklesung; unklare Schreibantworten werden niemals wiederholt.
    final = request(opener)
    verify(final)
    result = {'ok': True, 'paperOnly': True, 'profile': PROFILE, 'changed': not already,
              'desiredRunning': True, 'running': final['running'], 'continuousAnalysis': True,
              'amount': 100, 'maxPositions': 8, 'maxAmount': 800, 'maxStopRisk': 12,
              'markets': list(final['settings']['markets'])}
    print(json.dumps(result, separators=(',', ':'), allow_nan=False))
    return 0


def wallet_status(status):
    settings = service_settings(status)
    wallet = status.get('wallet')
    funded = settings['execution'].get('sharedPaperWalletInitial')
    if wallet is None and 'wallet' in status and funded is None:
        return None
    if not isinstance(wallet, dict) or wallet.get('initialCapital') != 1000:
        raise ValueError('Papierkonto nicht bestätigt.')
    committed = wallet.get('committed')
    if (type(committed) not in (int, float) or not math.isfinite(committed) or committed < 0
            or not math.isclose(committed, status['parallel']['amount'], abs_tol=1e-7)):
        raise ValueError('Gebundener Papiereinsatz nicht bestätigt.')
    if wallet.get('state') == 'waiting' and funded is None and committed > 0 and all(
            key in wallet and wallet[key] is None for key in ('activatedAt', 'balance', 'available', 'realizedNet')):
        return wallet
    balance, available, realized = (wallet.get(key) for key in ('balance', 'available', 'realizedNet'))
    fee = settings.get('costs', {}).get('feePerSide')
    if (wallet.get('state') == 'active' and funded == 1000 and type(wallet.get('activatedAt')) is int
            and wallet['activatedAt'] >= 0 and fee == .0005
            and all(type(value) in (int, float) and math.isfinite(value) for value in (balance, available, realized))
            and math.isclose(balance, 1000 + realized, abs_tol=1e-7)
            and math.isclose(available, balance - committed * (1 + fee), abs_tol=1e-7)):
        return wallet
    raise ValueError('Kontobuchung nicht bestätigt.')


def service_wallet(opener, status):
    already = wallet_status(status) is not None
    if not already:
        token = status.get('controlToken')
        if not isinstance(token, str) or not re.fullmatch(r'[A-Za-z0-9_-]{32,128}', token):
            raise ValueError('Lokaler Steuerschlüssel fehlt oder ist ungültig.')
        if wallet_status(request(opener, {'action': 'paper-wallet'}, token)) is None:
            raise ValueError('Papierkonto wurde nicht angefordert.')
    final = request(opener)
    wallet = wallet_status(final)
    if wallet is None or final['settings']['markets'] != status['settings']['markets']:
        raise ValueError('Papierkonto oder Marktstand nicht bestätigt.')
    fields = ('state', 'initialCapital', 'activatedAt', 'balance', 'committed', 'available', 'realizedNet')
    print(json.dumps({'ok': True, 'paperOnly': True, 'changed': not already, 'desiredRunning': final['desiredRunning'],
                      'wallet': {key: wallet[key] for key in fields}}, separators=(',', ':'), allow_nan=False))
    return 0


def hold_status(status):
    hold = status.get('dauerposition')
    if not (isinstance(hold, dict) and type(hold.get('enabled')) is bool
            and type(hold.get('hasPosition')) is bool
            and hold.get('state') in ('off', 'waiting', 'open', 'closing')
            and hold.get('symbol') == 'BTCUSDT' and hold.get('amount') == 100):
        raise ValueError('Dauerposition wird von diesem Papierdienst nicht bestätigt.')
    return hold


def profit_status(status):
    hold = hold_status(status)
    if not (type(hold.get('takeProfitEnabled')) is bool
            and type(hold.get('takeProfitNet')) in (int, float) and hold['takeProfitNet'] == .25):
        raise ValueError('Netto-Gewinnmitnahme wird von diesem Papierdienst nicht bestätigt.')
    return hold


def enable_hold(opener, status, *, profit=False):
    """Vorhandenen Dienst steuern; keine neue Instanz, Datenbank oder Browser."""
    validate = profit_status if profit else hold_status
    hold = validate(status)  # Alle benötigten Features vor dem ersten POST prüfen.
    if type(status.get('desiredRunning')) is not bool:
        raise ValueError('Startzustand des Papierdienstes fehlt.')
    token = status.get('controlToken')
    if not isinstance(token, str) or not token:
        raise ValueError('Lokaler Steuerschlüssel fehlt.')
    if status['desiredRunning'] is False:
        status = request(opener, {'action': 'start'}, token)
        hold = validate(status)
        if status.get('desiredRunning') is not True:
            raise ValueError('Start des Papierdienstes nicht bestätigt.')
    if not profit or hold['enabled'] is False:
        status = request(opener, {'action': 'hold-enable'}, token)
        hold = validate(status)
    if status.get('desiredRunning') is not True or hold['enabled'] is not True:
        raise ValueError('Dauerposition nicht aktiviert; aktuellen Dienststatus prüfen.')
    if profit and hold['takeProfitEnabled'] is False:
        status = request(opener, {'action': 'hold-profit-on'}, token)
        hold = validate(status)
    if profit and (status.get('desiredRunning') is not True or hold['enabled'] is not True
                   or hold['takeProfitEnabled'] is not True):
        raise ValueError('Netto-Gewinnmitnahme nicht aktiviert; aktuellen Dienststatus prüfen.')
    result = {'ok': True, 'paperOnly': True, 'enabled': True,
              'state': hold['state'], 'hasPosition': hold['hasPosition'],
              'symbol': 'BTCUSDT', 'amount': 100}
    if profit:
        result.update(takeProfitEnabled=True, takeProfitNet=.25)
    print(json.dumps(result, separators=(',', ':')))
    return 0


def run(dauerposition=False, gewinnmitnahme=False, nur_dienst=False, papierkonto=False):
    if sum(bool(mode) for mode in (dauerposition, gewinnmitnahme, nur_dienst, papierkonto)) > 1:
        raise ValueError('Nur einen Aktivierungsmodus gleichzeitig wählen.')
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    try:
        status = request(opener)
    except urllib.error.URLError as error:
        if dauerposition or gewinnmitnahme or nur_dienst or papierkonto:
            raise RuntimeError('Bestehender Papierdienst nicht erreichbar; keine neue Instanz gestartet.') from None
        reason = error.reason
        if not (isinstance(reason, ConnectionRefusedError) or
                isinstance(reason, OSError) and reason.errno in (111, 10061)):
            raise RuntimeError('Dienst nicht eindeutig erreichbar; keine zweite Instanz gestartet.') from None
        return subprocess.run([sys.executable, str(Path(__file__).with_name('daytrading_start.py')),
                               '--daueranalyse', '--papier-maximum', '--autobot-profil', PROFILE, '--port', '8781'], check=False).returncode
    if nur_dienst:
        return service_maximum(opener, status)
    if papierkonto:
        return service_wallet(opener, status)
    if dauerposition or gewinnmitnahme:
        return enable_hold(opener, status, profit=gewinnmitnahme)
    token = status.get('controlToken')
    if not isinstance(token, str) or not token:
        raise ValueError('Lokaler Steuerschlüssel fehlt.')
    started = request(opener, {'action': 'full-paper'}, token)
    if not (started.get('desiredRunning') is True and started.get('continuousAnalysis') is True
            and started['settings'].get('continuousAnalysis') is True
            and started.get('parallel',{}).get('maxPositions') == 8
            and started['settings'].get('limits', {}).get('maxPositions') == 8):
        raise ValueError('Papier-Maximum nicht bestätigt; Dienststatus und Serverversion prüfen.')
    print('Papier-Maximum angefordert: Daueranalyse AN, bis zu 8 Positionen à 100 USDT, nur bei passenden Signalen.')
    webbrowser.open(BASE)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--dauerposition', action='store_true', help='BTC-Papierposition im vorhandenen Dienst aktivieren')
    mode.add_argument('--gewinnmitnahme', action='store_true', help='Netto-Gewinnmitnahme bei 0,25 Papier-USDT aktivieren')
    mode.add_argument('--nur-dienst', action='store_true', help='Vorhandenen Papierdienst auf sein bestehendes Maximum setzen; kein Browser oder Prozessstart')
    mode.add_argument('--papierkonto', action='store_true', help='Gemeinsames Konto mit 1.000 Papier-USDT beim bestehenden Dienst anfordern')
    args = parser.parse_args(argv)
    try:
        return run(dauerposition=args.dauerposition, gewinnmitnahme=args.gewinnmitnahme,
                   nur_dienst=args.nur_dienst, papierkonto=args.papierkonto)
    except Exception:
        if args.dauerposition or args.gewinnmitnahme or args.nur_dienst or args.papierkonto:
            error = ('PAPIERKONTO_NICHT_BESTAETIGT' if args.papierkonto else
                     'PAPIER_MAXIMUM_NICHT_BESTAETIGT' if args.nur_dienst else
                     'GEWINNMITNAHME_NICHT_BESTAETIGT' if args.gewinnmitnahme else 'DAUERPOSITION_NICHT_BESTAETIGT')
            print(json.dumps({'ok': False, 'paperOnly': True, 'error': error}, separators=(',', ':')))
        else:
            print('Start nicht vollständig bestätigt. Aktuellen Status auf 127.0.0.1:8781 prüfen; keine automatische Wiederholung.')
        return 1


if __name__ == '__main__':
    sys.exit(main())
