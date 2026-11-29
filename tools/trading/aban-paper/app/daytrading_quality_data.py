"""Öffentliche Forschungsdaten laden, ohne Konto, Schlüssel, Orders oder automatische Wiederholungen."""
import argparse
import hashlib
import json
import math
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

ENDPOINT = 'https://data-api.binance.vision/api/v3/klines'
SYMBOLS = ('BTCUSDT', 'ETHUSDT')


def validate(rows, start, end):
    if len(rows) != (end - start) // 60000:
        raise ValueError('Minutenanzahl unvollständig')
    for i, row in enumerate(rows):
        if not isinstance(row, list) or len(row) < 7:
            raise ValueError('Kerze unvollständig')
        t, o, h, l, c = map(float, row[:5])
        if t != start + i * 60000 or float(row[6]) != t + 59999 or not all(math.isfinite(v) and v > 0 for v in (o,h,l,c)) or h < max(o,l,c) or l > min(o,c):
            raise ValueError('Ungültige oder unterbrochene Minutenkerzen')
    return rows


def load(start, end, fetch=None, pause=time.sleep):
    fetch = fetch or download
    if start % 60000 or end % 60000 or end <= start or end - start > 60 * 86400000:
        raise ValueError('Gültiges Fenster bis höchstens 60 Tage nötig')
    markets = {}
    for symbol in SYMBOLS:
        rows, cursor, batches = [], start, 0
        while cursor < end:
            part = fetch(symbol, cursor, end)
            if not isinstance(part, list) or not part:
                raise ValueError('Keine Fortsetzung der Kursdaten')
            if len(part) > 1000:
                raise ValueError('Zu große Kursantwort')
            for row in part:
                if not isinstance(row, list) or len(row) < 7 or int(row[0]) != cursor or int(row[6]) != cursor + 59999:
                    raise ValueError('Lücke, Dublette oder falscher Zeitstempel')
                if cursor >= end:
                    raise ValueError('Antwort außerhalb des Zeitfensters')
                rows.append(row); cursor += 60000
            batches += 1
            if batches % 10 == 0:
                print(symbol + ': ' + str(len(rows)) + ' Minuten geladen', flush=True)
            pause(.25)
        markets[symbol] = validate(rows, start, end)
        print(symbol + ': ' + str(len(rows)) + ' lückenlose Minuten geprüft', flush=True)
    return markets


def download(symbol, start, end):
    if symbol not in SYMBOLS:
        raise ValueError('Unbekannter Markt')
    query = urllib.parse.urlencode({'symbol':symbol,'interval':'1m','startTime':start,'endTime':end-1,'limit':1000})
    try:
        with urllib.request.urlopen(urllib.request.Request(ENDPOINT + '?' + query, headers={'User-Agent':'aban-paper-research/1.0'}), timeout=12) as response:
            raw = response.read(2097153)
        if len(raw) > 2097152:
            raise ValueError('Kursantwort zu groß')
        return json.loads(raw)
    except urllib.error.HTTPError as error:
        if error.code in (418,429):
            raise RuntimeError('Binance drosselt: Lauf beendet, keine Wiederholung. Retry-After: ' + str(error.headers.get('Retry-After') or 'unbekannt')) from error
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output'); parser.add_argument('--days', type=int, default=32)
    args = parser.parse_args()
    if not 1 <= args.days <= 60:
        raise ValueError('1 bis 60 Tage erlaubt')
    end = datetime.now(timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0)
    start = end - timedelta(days=args.days)
    # Vor Netzwerkzugriff gegen versehentliches Überschreiben reservieren; bei Fehlern keine Teildaten als gültig hinterlassen.
    import os
    output = open(args.output, 'x', encoding='utf-8')
    try:
        markets = load(int(start.timestamp()*1000), int(end.timestamp()*1000))
        data = {'source':ENDPOINT,'fetched_at':datetime.now(timezone.utc).isoformat(),'from':start.isoformat(),'to':end.isoformat(),
                'to_exclusive':True,'interval':'1m','markets':markets}
        data['sha256_markets'] = hashlib.sha256(json.dumps(markets,separators=(',',':')).encode()).hexdigest()
        json.dump(data,output,separators=(',',':'),allow_nan=False); output.write('\n'); output.close()
        print('Forschungsdatei fertig: '+args.output,flush=True)
    except BaseException:
        output.close(); os.unlink(args.output); raise


if __name__ == '__main__':
    main()
