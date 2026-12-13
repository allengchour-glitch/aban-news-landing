"""Lokale Prüfung der Vorauswahl im Shop. Keine HTTP-Anfragen, kein Schreiben."""
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

def check(card, lang, body):
    from lxml import html
    root = html.fromstring(body)
    def first(xpath):
        values = root.xpath(xpath)
        if not values:
            raise ValueError("Feld fehlt")
        return values[0]
    loc = ('/fr' if lang == 'fr' else '') + card['href'].split('?')[0]
    if root.get('lang', '').split('-')[0] != lang:
        raise ValueError('Sprache')
    if first('//link[@rel="canonical"]/@href') != 'https://luxestyle.ch' + loc:
        raise ValueError('Anderes Ziel')
    if first('//meta[@property="og:price:currency"]/@content') != 'CHF':
        raise ValueError('Währung')
    if first('//meta[@property="og:price:amount"]/@content') != card['price']:
        return 'Preis'
    if first('//main//input[@ref="variantId"]/@value') != card['id']:
        return 'Variante'
    pic = first('//main//img[contains(@class,"product-media__image")]/@src')
    if urlsplit(pic).path.split('/')[-1] != urlsplit(card['url']).path.split('/')[-1]:
        return 'Variantenfoto'
    sel = [' '.join(label.text_content().split()) for label in root.xpath(
        '//main//variant-picker//label[.//input[@checked]]')]
    if not sel:
        raise ValueError('Auswahl fehlt')
    if sel != card['selected'][lang]:
        return 'Auswahltext'
    btn = first('//main//form[contains(@action,"/cart/add")]//button[@name="add"]')
    if btn.get('disabled') is not None or btn.get('aria-disabled') == 'true':
        return 'Schaltfläche'
    return 'OK'

def main(folder):
    data = json.loads(Path(__file__).with_name('ziele.json').read_text(encoding='utf8'))
    if len(data) != 8 or len(set(c['id'] for c in data)) != 8:
        raise ValueError('Referenz unvollständig')
    status = 0
    for idx, card in enumerate(data):
        for lang in ('de', 'fr'):
            filename = folder / (str(idx) + lang + '.html')
            try:
                result = check(card, lang, filename.read_text(encoding='utf8'))
                if result != 'OK':
                    status = max(status, 1)
            except Exception as err:
                result = 'UNBEKANNT ' + type(err).__name__
                status = 2
            print(filename.name, card['id'], result)
    return status

if __name__ == '__main__':
    try:
        sys.exit(main(Path(sys.argv[1])))
    except Exception as err:
        print('UNBEKANNT', type(err).__name__, file=sys.stderr)
        sys.exit(2)
