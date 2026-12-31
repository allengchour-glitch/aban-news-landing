"""Projektregister und statische Prüfung der öffentlichen Einstiege ohne Netzaufrufe."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote

BEFUNDE = {
    'gefunden': 'Einstieg im Quelltext gefunden',
    'abweichung': 'Einstieg weicht vom Register ab',
    'unbekannt': 'Quellenprüfung unvollständig',
}

PROJEKTE = [
    ('kits', 'KI-Starter-Kits', 'Shop', 'produkt', '/shop', 'Kauflink', 'Stripe · Branchen-Kits und Bundle', 'Katalog, Preis und geschützte Lieferung je Kit abgleichen.'),
    ('finanzen', 'Finanz- und Alltagspakete', 'Shop', 'produkt', '/finanz-kompass-schweiz', 'Kauflink', 'Stripe · Finanz-Kompass', 'Kaufziel des Rechners mit dem Shop und der geschützten Lieferung abgleichen.'),
    ('cockpit', 'Business-Cockpit', 'Entwicklerbüro', 'entwicklung', '/business-cockpit', 'Kauflink', 'Lemon Squeezy · Pro einmalig', 'Freischaltung der Cockpit-Extras mit der Einmallizenz prüfen.'),
    ('studio', 'KI-Studio', 'Entwicklerbüro', 'entwicklung', '/ki-studio', 'Kauflink', 'Lemon Squeezy · Monats- und Jahresabo', 'Beide Pro-Abos, Lizenzfreischaltung und Modellbetrieb getrennt prüfen.'),
    ('monitor', 'Sichtbarkeits-Monitor', 'Entwicklerbüro', 'integration', '/ki-sichtbarkeit-monitor', 'Kauflink', 'Stripe · Monatsabo', 'Zuordnung zum Abo, Reportlauf und tatsächliche Lieferung einzeln nachweisen.'),
    ('audit', 'Sichtbarkeits-Workbook', 'Entwicklerbüro', 'zahlung', '/ki-sichtbarkeit-audit', 'Kauflink', 'Stripe · Workbook einmalig', 'Eigenen Kaufweg und geschützte Workbook-Lieferung prüfen. Pro-Report getrennt halten.'),
    ('sichtbarkeit', 'Sichtbarkeits-Komplettpaket', 'Shop', 'zahlung', '/ki-sichtbarkeit-paket', 'Anfrage', 'E-Mail zum Komplettpaket', 'Eigenen Checkout, Download und Monitor-Einrichtung zuordnen und prüfen.'),
    ('notfall', 'Notfall-Ordner', 'Shop', 'zahlung', '/notfall-ordner', 'Anfrage', 'E-Mail zum PDF', 'Eigenen Kaufweg und geschützte PDF-Lieferung vor Automatisierung prüfen.'),
    ('automation', 'Automationen für Unternehmen', 'Entwicklerbüro', 'automation', '/ki-automation', 'Anfrage', 'Formular für eine E-Mail', 'Einen Pilot mit Firmenwissen und Entwurfsprüfung vorbereiten. Zugang und Abnahme sind offen.'),
    ('services', 'Websites, Shops und Texte', 'Entwicklerbüro', 'produkt', '/leistungen', 'Anfrage', 'E-Mail zu Leistungen', 'Anfrage, Leistungsumfang und Übergabe aufeinander abstimmen.'),
    ('buecher', 'Bücher und Trilogie', 'Social Media', 'redaktion', '/buch', 'Gratis', 'PDF und ePub', 'Kostenlose Buchformate und Lesewege zur Trilogie prüfen.'),
    ('newsletter', 'Newsletter und Gratis-Werkzeuge', 'Social Media', 'marketing', '/', 'Gratis', 'Newsletter-Anmeldung', 'Passende eigene Produkte aus Ratgebern und Werkzeugen erreichbar machen und Wirkung messen.'),
    ('luxestyle', 'LuxeStyle', 'Shop', 'sortiment', '/luxestyle', 'Weiterleitung', 'Externer Shop · luxestyle.ch', 'Kaufhindernisse im bestehenden Shop-Ablauf prüfen. Keine parallelen Publisher starten.'),
    ('marktplatz', 'Marktplatz und Affiliate-Angebote', 'Social Media', 'marketing', '/marktplatz', 'Weiterleitung', 'Suche und Angebotsseiten', 'Ziele der Angebotssuche prüfen und Provisionen getrennt nachweisen.'),
]


def katalog():
    return [dict(zip(('id','name','buero','rolle','pfad','gruppe','verkaufsweg','naechster'), p),
                 messung='Käufe, Lieferung und Ertrag sind nicht durch einen Link bestätigt.') for p in PROJEKTE]


def aufgaben(projekte=None):
    for p in katalog() if projekte is None else projekte:
        abweichung = p.get('pruefung') in ('abweichung', 'unbekannt')
        yield dict(id='verbund_'+p['id'], titel=p['name']+': Verkaufsweg prüfen',
                   rolle=p['rolle'], buero=p['buero'],
                   grund=('Zuerst Seitenquelle und Ziel mit dem Register abgleichen. ' if abweichung else '') + p['naechster'],
                   prioritaet=1 if abweichung else 2 if p['gruppe']=='Anfrage' and p['rolle']=='zahlung' else 4)


class Seite(HTMLParser):
    """Nur Merkmale aus Elementen lesen. Texte, Kommentare und JSON-LD zählen nicht."""
    def __init__(self, html):
        super().__init__()
        self.elemente = []
        self.form = None
        self.inline = False
        self.shopkataloge = []
        self.code = ''
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = {key: value or '' for key, value in attrs}
        if tag == 'form':
            self.form = a.get('id')
        if tag == 'script':
            self.inline = 'src' not in a and a.get('type', '') in ('', 'text/javascript', 'module')
            if self.inline and a.get('id') == 'shop-katalog':
                self.shopkataloge.append(len(self.code))
        if 'hidden' not in a and 'disabled' not in a:
            a['_formular'] = self.form
            self.elemente.append((tag, a))

    def handle_data(self, data):
        if self.inline:
            self.code += ohne_kommentare(data) + '\n'

    def handle_endtag(self, tag):
        if tag == 'script':
            self.inline = False
        if tag == 'form':
            self.form = None

    def hat(self, tag, **werte):
        return any(t == tag and all(a.get(k) == v for k, v in werte.items()) for t, a in self.elemente)

    def ziel(self, ident):
        treffer = [a.get('href', '') for t, a in self.elemente if t == 'a' and a.get('id') == ident]
        return treffer[0] if len(treffer) == 1 else ''


def ohne_kommentare(code):
    # Die Prüfung sucht statische Merkmale in unseren Skripten, kein JavaScript-Lauf.
    return re.sub(r'/\*.*?\*/|^[ \t]*//.*?$', '', code, flags=re.S | re.M)


def eintraege(root, datei, name):
    # Nur den vorhandenen einfachen Konfigurationsstil lesen. JavaScript nie ausführen.
    quelle = (root / 'js' / datei).read_text(encoding='utf-8')
    objekt = 'ABAN_PAY' if datei == 'pay-config.js' else 'ABAN_CHECKOUT'
    quelle = ohne_kommentare(quelle)
    if '/*' in quelle or '*/' in quelle:
        raise ValueError('Unvollständiger Kommentar in Konfiguration.')
    if not re.fullmatch(r'\s*window\.' + objekt + r'\s*=\s*\{[^{}]*\};\s*', quelle, re.S):
        raise ValueError('Konfigurationsobjekt nicht eindeutig.')
    return re.findall(r'^\s*' + name + r'\s*:\s*"([^"\n]*)"\s*,?\s*(?://.*)?$', quelle, re.M)


def eintrag(root, datei, name):
    werte = eintraege(root, datei, name)
    if len(werte) != 1:
        raise ValueError('Konfiguration fehlt oder ist mehrdeutig.')
    return werte[0]


def produkte(root):
    katalog = json.loads((root / 'data/shop-products.json').read_text(encoding='utf-8'))
    if not isinstance(katalog, list) or not all(isinstance(p, dict) and isinstance(p.get('slug'), str)
                                               and isinstance(p.get('buy'), str) for p in katalog):
        raise ValueError('Shop-Katalog unlesbar.')
    return katalog


def stripe(ziel):
    return bool(re.fullmatch(r'https://buy\.stripe\.com/[A-Za-z0-9]+', ziel))


def shop_ersatz(s, liste):
    """Die eingebetteten Karten müssen schon vor der Netzantwort verfügbar sein."""
    if len(s.shopkataloge) != 1 or s.hat('script', src='/js/shop-config.js'):
        return False
    code = s.code[s.shopkataloge[0]:]
    daten = re.match(r'\s*window\.ABAN_SHOP\s*=\s*(\[.*?\]);\s*$', code, re.M)
    if not daten or json.loads(daten[1]) != liste:
        return False
    laden = code.find('ersatz=kaufkarten(window.ABAN_SHOP)', daten.end())
    anzeigen = code.find('render(ersatz)', daten.end())
    abruf = code.find("fetch('/data/shop-products.json'", daten.end())
    return 0 <= laden < anzeigen < abruf


def workbook_einstieg(root, s, html):
    """Nur den öffentlichen Katalogweg prüfen, keine Aussage über Zahlungen oder Dateien."""
    liste = produkte(root)
    treffer = [k for k in liste if k['slug'] == 'ki-sichtbarkeit-audit']
    if len(treffer) != 1 or not stripe(treffer[0]['buy']):
        return False
    workbook = treffer[0]
    kennung = workbook['buy'].rsplit('/', 1)[1]

    # Bei Stripe belegen auch Kampagnenlinks dieselbe Kennung.
    def belegt(wert):
        m = re.fullmatch(r'https://buy\.stripe\.com(?::443)?/([A-Za-z0-9]+)/?(?:[?#].*)?', wert.strip(), re.I)
        return m and m[1] == kennung

    # Der Seitenclient sperrt ein Ziel auch bei Kollision mit dem Monitor
    # oder einem anderen Eintrag der zentralen Konfiguration.
    if (any(k is not workbook and belegt(k['buy']) for k in liste)
            or any(map(belegt, eintraege(root, 'checkout-config.js', r'[A-Z0-9_]+')))):
        return False
    if not (s.hat('script', id='workbook-produkt', type='application/ld+json')
            and s.hat('div', **{'class':'buybox'}) and s.hat('div', **{'class':'price'})
            and s.hat('a', href='/shop#kit-ki-sichtbarkeit-audit') and s.hat('button', type='button', id='erneut')):
        return False
    try:
        produkt, = re.findall(r'<script\b[^>]*\sid="workbook-produkt"[^>]*>(.*?)</script>', html, re.S)
        sichtbar, = re.findall(r'<div class="price">\s*([^<]+)<small>', html)
        angebot = json.loads(produkt)['offers']
        preis = angebot['price']
        if not isinstance(preis, str) or not re.fullmatch(r'[0-9]{1,9}(?:\.[0-9]{2})?', preis):
            return False
        if (angebot['priceCurrency'] != 'EUR' or float(preis) <= 0
                or sichtbar.strip() != preis + ' €' or workbook.get('price') != '€' + preis):
            return False
    except (ValueError, KeyError, TypeError):
        return False
    return all(teil in s.code for teil in (
        'document.getElementById("buybtn")', "fetch('/data/shop-products.json'",
        "x.slug==='ki-sichtbarkeit-audit'", 'if(treffer.length===1)scharf(treffer[0].buy,treffer[0].price,l)',
        'if(!preisPasst(p))return', 'b.href=u;', 'erneut.addEventListener("click",pruefen)',
    ))


def lemon(ziel):
    return bool(re.fullmatch(r'https://abannews\.lemonsqueezy\.com/checkout/buy/[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}(?:\?[^\s]*)?', ziel))


def studio_links(root):
    keys = ('PRO_MONTHLY_URL', 'PRO_YEARLY_URL', 'PREMIUM_MONTHLY_URL', 'PREMIUM_YEARLY_URL')
    links = [eintrag(root, 'pay-config.js', k).split('?')[0] for k in keys]
    cockpit = Seite((root / 'business-cockpit.html').read_text(encoding='utf-8'))
    links.append(cockpit.ziel('buy').split('?')[0])
    if not all(map(lemon, links[:2])) or any(links.count(u) != 1 for u in links[:2]):
        return False
    code = ohne_kommentare((root / 'js/ki-studio.js').read_text(encoding='utf-8'))
    return all(teil in code for teil in ('window.ABAN_PAY', 'm = pay.PRO_MONTHLY_URL', 'y = pay.PRO_YEARLY_URL',
                                        "['proBuyMonthly2', m]", "['proBuyYearly', y]", 'el.href = p[1]'))


def einstieg(root, p):
    """Abgleich mit dem erwarteten Weg. Änderungen brauchen eine erneute fachliche Prüfung."""
    ident = p['id']
    html = (root / ((p['pfad'][1:] or 'index') + '.html')).read_text(encoding='utf-8')
    s = Seite(html)
    if ident in ('kits', 'finanzen'):
        liste = produkte(root)
        links = {k['slug']: k['buy'] for k in liste}
        if len(links) != len(liste) or len(set(links.values())) != len(liste):
            return False
        if ident == 'finanzen':
            if not (s.ziel('kompass-kauf') == '/shop.html#kit-finanz-kompass'
                    and s.hat('a', id='kompass-kauf', **{'data-rechner-kauf': 'Finanz-Kompass'})
                    and s.hat('script', src='/js/kit-preis.js') and stripe(links.get('finanz-kompass', ''))):
                return False
            client = ohne_kommentare((root / 'js/kit-preis.js').read_text(encoding='utf-8'))
            return ('/data/shop-products.json' in client and 'a[data-rechner-kauf]' in client
                    and 'rechnerKauf(kasten, kurzname, liste)' in client and 'a.href = p.buy' in client)
        quelle = (root / 'js/shop-config.js').read_text(encoding='utf-8')
        return (s.hat('div', id='shop') and shop_ersatz(s, liste) and 'p.buy?' in s.code
                and stripe(links.get('alle-kits', '')) and all(map(stripe, links.values()))
                and quelle.count('window.ABAN_SHOP = ') == 1
                and json.loads(quelle.split('window.ABAN_SHOP = ', 1)[-1].strip().removesuffix(';')) == liste)
    if ident == 'cockpit':
        ziel = s.ziel('buy')
        if not lemon(ziel):
            return False
        return all(ziel.split('?')[0] != eintrag(root, 'pay-config.js', k).split('?')[0]
                   for k in ('PRO_MONTHLY_URL', 'PRO_YEARLY_URL', 'PREMIUM_MONTHLY_URL', 'PREMIUM_YEARLY_URL'))
    if ident == 'studio':
        return (s.hat('a', id='proBuyMonthly2') and s.hat('a', id='proBuyYearly')
                and s.hat('script', src='/js/pay-config.js') and s.hat('script', src='/js/ki-studio.js')
                and studio_links(root))
    if ident == 'sichtbarkeit':
        # Das Paket braucht Dateien und einen befristeten Monitorzugang.
        # Ein einzelner Link darf die Anfrage nicht in einen Kauf umwandeln.
        return (eintrag(root, 'checkout-config.js', 'PAKET_BUY_URL') == ''
                and not s.hat('script', src='/js/checkout-config.js')
                and 'PAKET_BUY_URL' not in s.code
                and s.hat('textarea', id='pakettext', readonly='')
                and unquote(s.ziel('buybtn')).startswith(
                    'mailto:hallo@abannews.com?subject=KI-Sichtbarkeit Komplett-Paket&body='))
    if ident in ('monitor', 'audit', 'notfall'):
        key = {'monitor':'MONITOR_ABO_URL', 'audit':'AUDIT_BUY_URL', 'notfall':'NOTFALL_BUY_URL'}[ident]
        if 'ABAN_CHECKOUT.' + key not in s.code:
            return False
        extern = s.hat('script', src='/js/checkout-config.js')
        if ident == 'audit' and s.hat('script', **{'data-checkout-config': ''}):
            # Im Seitenbau ersetzt die geprüfte öffentliche Konfiguration den externen Abruf.
            config = (root / 'js/checkout-config.js').read_text(encoding='utf-8')
            block = f'<script data-checkout-config>\n{config}</script>'
            if (extern or html.count('<script data-checkout-config>') != 1
                    or block not in html or html.index(block) >= html.find('window.ABAN_CHECKOUT.' + key)):
                return False
        elif not extern:
            return False
        wert = eintrag(root, 'checkout-config.js', key)
        if ident == 'monitor':
            return (s.ziel('buybtn') == '#' and 'b.href=MONITOR_ABO_URL' in s.code and stripe(wert)
                    and all(k['buy'] != wert for k in produkte(root)))
        betreff = {'notfall':'Der Notfall-Ordner', 'audit':'KI-Sichtbarkeits-Audit'}[ident]
        if wert or not unquote(s.ziel('buybtn')).startswith('mailto:hallo@abannews.com?subject=' + betreff + '&body='):
            return False
        return ident != 'audit' or workbook_einstieg(root, s, html)
    if ident == 'automation':
        return (s.hat('form', id='f') and s.hat('button', id='send', type='submit', _formular='f')
                and 'f.addEventListener("submit"' in s.code and 'mailto:hallo@abannews.com?subject=' in s.code
                and 'window.location.href=url' in s.code)
    if ident == 'services':
        return any(t == 'a' and a.get('href','').startswith('mailto:hallo@abannews.com?subject=Anfrage%20Leistungen') for t,a in s.elemente)
    if ident == 'buecher':
        return all(s.hat('a', href='/downloads/anti-hype-ebook.' + ext) for ext in ('pdf', 'epub'))
    if ident == 'newsletter':
        return (s.hat('form', id='signup', action='https://abannews.beehiiv.com/subscribe')
                and s.hat('input', type='email', name='email', _formular='signup')
                and s.hat('button', type='submit', _formular='signup'))
    if ident == 'luxestyle':
        return s.hat('a', href='https://luxestyle.ch')
    if ident == 'marktplatz':
        return s.hat('input', id='q', type='search') and s.hat('button', id='go') and any(
            s.hat('a', href=pfad) for pfad in ('/angebote-suche.html', '/angebote-suche'))
    return False


def pruefen(root):
    projekte = katalog()
    for p in projekte:
        try:
            p['pruefung'] = 'gefunden' if einstieg(Path(root), p) else 'abweichung'
        except (OSError, ValueError, AssertionError, RecursionError):  # HTMLParser kann bei defekten Deklarationen abbrechen.
            p['pruefung'] = 'unbekannt'
    return projekte
