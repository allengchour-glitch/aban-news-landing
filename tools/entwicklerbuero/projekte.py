"""Projektfortschritt aus nachgewiesenen lokalen Bau- und Prüfschritten."""
from pathlib import Path
import stat
import zipfile
import zlib

ROOT = Path(__file__).resolve().parent
GH = 'https://github.com/allengchour-glitch/aban-news-landing'
PROJEKTE = [
    ('email', 'E-Mail-Beantworter', 'Kommunikation', 'anfragen_assistent/email_antworter.py', 'Postfach anbinden und echte Entwürfe prüfen'),
    ('kommentare', 'Kommentar-Beantworter', 'Social Media', 'anfragen_assistent/kommentar_antworter.py', 'Plattform und freigegebene FAQ verbinden'),
    ('angebote', 'Angebots-Nachfasser', 'Vertrieb', 'automationen.py', 'CRM-Quelle und Nachfassregeln eines Pilotbetriebs prüfen'),
    ('webseiten', 'Webseiten-Prüfer', 'Web & SEO', 'automationen.py', 'Kundenwebseite mit freigegebenem Prüfbereich verbinden'),
]


ASSISTENT = (
    'assistent.py', 'test_assistent.py', 'demo.csv', 'README.md',
    'email_antworter.py', 'gmail_import.py', 'test_gmail_import.py', 'pruefseite.py',
    'test_email_antworter.py', 'demo-email.eml', 'kommentar_antworter.py',
    'wissenspflege.py', 'test_wissenspflege.py', 'test_kommentar_antworter.py',
    'demo-kommentare.csv', 'demo-faq.json',
)
# Das Einzelpaket hat einen Bindestrich, das Gesamtpaket den Python-Modulnamen.
PAKETE = {
    'anfragen-assistent.zip': {
        'anfragen-assistent/' + name: ROOT / 'anfragen_assistent' / name for name in ASSISTENT
    },
    'automationen.zip': {
        **{name: ROOT / name for name in ('automationen.py', 'test_automationen.py', 'projekte.py', 'PROJEKTE.md')},
        **{'anfragen_assistent/' + name: ROOT / 'anfragen_assistent' / name for name in ASSISTENT},
    },
}


def pakete_bauen(out):
    for paket, dateien in PAKETE.items():
        with zipfile.ZipFile(Path(out) / paket, 'w', zipfile.ZIP_DEFLATED) as z:
            for name, quelle in dateien.items():
                z.write(quelle, arcname=name)


def pakete_pruefen(out):
    """Nur genau die vorgesehenen Dateien bestätigen, ohne etwas zu entpacken."""
    for paket, dateien in PAKETE.items():
        try:
            with zipfile.ZipFile(Path(out) / paket) as z:
                if len(z.infolist()) != len(dateien) or set(z.namelist()) != dateien.keys():
                    raise ValueError(f'{paket} hat nicht die erwartete Dateiliste.')
                for info in z.infolist():
                    soll = dateien[info.filename].read_bytes()
                    if (info.orig_filename != info.filename
                            or stat.S_IFMT(info.external_attr >> 16) not in (0, stat.S_IFREG)
                            or info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                            or info.file_size != len(soll) or z.read(info) != soll):
                        raise ValueError(f'{paket} stimmt nicht mit der Werkstatt überein.')
        except (zipfile.BadZipFile, EOFError, RuntimeError, zlib.error) as e:
            raise ValueError(f'{paket} ist nicht lesbar.') from e


def bericht(out, tests_ok, *, bau_bestaetigen=False):
    pakete_ok = False
    if tests_ok:
        try:
            pakete_pruefen(out)
            pakete_ok = True
        except (OSError, ValueError):
            # Die Zwischenbilanz darf offen bleiben, ein fertiger Bau nie.
            if bau_bestaetigen:
                raise
    result = []
    for ident, name, buero, code, naechstes in PROJEKTE:
        schritte = [
            {'name': 'Projekt und Umfang', 'fertig': True},
            {'name': 'Prototyp vorhanden', 'fertig': (ROOT / code).is_file()},
            {'name': 'Selbsttests bestanden', 'fertig': bool(tests_ok)},
            {'name': 'Demo und Lieferpaket gebaut', 'fertig': pakete_ok},
            {'name': 'Kundensystem angebunden', 'fertig': False},
            {'name': 'Kundenpilot abgenommen', 'fertig': False},
            {'name': 'Eigener Checkout und Lieferung geprüft', 'fertig': False},
        ]
        result.append({'id': ident, 'name': name, 'buero': buero, 'prozent': round(100 * sum(s['fertig'] for s in schritte) / len(schritte)),
                       'schritte': schritte, 'naechstes': naechstes, 'link': GH + '/blob/main/tools/entwicklerbuero/' + code,
                       'zahlung': 'Stripe-Infrastruktur vorhanden; eigener Produkt-Checkout offen',
                       'zahlung_link': GH + '/blob/main/automation/stripe_sync.py'})
    return result
