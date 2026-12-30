"""Einmalig TURN für die Produktion einrichten. Keine Zugangsdaten ausgeben."""
import json
import os
import re
from urllib import request, error


class OhneUmleitung(Exception):
    pass


class KeineUmleitung(request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def api(method, path, body=None):
    token = os.environ['CLOUDFLARE_API_TOKEN']
    account = os.environ['CLOUDFLARE_ACCOUNT_ID']
    if not token or not re.fullmatch('[a-fA-F0-9]{32}', account):
        raise OhneUmleitung('Cloudflare-Zugang fehlt.')
    url = 'https://api.cloudflare.com/client/v4/accounts/' + account + path
    req = request.Request(url, method=method, headers={
        'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'},
        data=None if body is None else json.dumps(body).encode())
    try:
        with request.build_opener(KeineUmleitung).open(req, timeout=20) as response:
            data = json.load(response)
        if data.get('success'):
            return data['result']
    except error.HTTPError as exc:
        raise OhneUmleitung(f'{method} {path}: HTTP {exc.code}. Berechtigungen prüfen.') from None
    except (OSError, ValueError, KeyError):
        pass
    raise OhneUmleitung(f'{method} {path}: Ergebnis unklar. Cloudflare prüfen.')


def main():
    projekt = '/pages/projects/abannews'
    keys = '/calls/turn_keys'
    name = 'abannews-arcade'
    felder = {'TURN_KEY_ID', 'TURN_KEY_API_TOKEN'}

    def vorhanden():
        prod = api('GET', projekt)['deployment_configs']['production']
        return felder.intersection(prod.get('env_vars') or {})

    alt = vorhanden()
    if alt == felder:
        print('Beide Einträge bereits vorhanden. Keine Änderung.')
        if os.environ.get('LIVE') != '1':
            liste = api('GET', keys)
            print('TURN lesbar. Schlüssel vorhanden:', bool(liste))
        return
    if alt:
        raise OhneUmleitung('Unvollständige Konfiguration. Keine Änderung.')
    if any(k.get('name') == name for k in api('GET', keys)):
        raise OhneUmleitung('Schlüssel vorhanden. Keine Kopie angelegt.')
    if os.environ.get('LIVE') != '1':
        print('Trockenlauf: Pages und TURN lesbar. Einrichtung fehlt.')
        return
    neu = api('POST', keys, {'name': name})
    if not neu.get('uid') or not neu.get('secret'):
        raise OhneUmleitung('Antwort unvollständig. TURN im Dashboard prüfen.')
    eintraege = {
        'TURN_KEY_ID': {'type': 'secret_text', 'value': neu['uid']},
        'TURN_KEY_API_TOKEN': {'type': 'secret_text', 'value': neu['secret']},
    }
    api('PATCH', projekt, {'deployment_configs': {'production': {'env_vars': eintraege}}})
    if vorhanden() != felder:
        raise OhneUmleitung('Speicherung nicht bestätigt. Cloudflare prüfen.')
    print('Beide Einträge bestätigt. Hauptseite neu veröffentlichen.')


if __name__ == '__main__':
    try:
        main()
    except OhneUmleitung as exc:
        raise SystemExit(str(exc)) from None
