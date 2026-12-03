#!/usr/bin/env python3
"""Maschineller Vorab-Scan der Landeseiten-Messdaten (nur lesen).
Zweiter Blick neben den Augen der Prüfer: zählt objektiv messbare Auffälligkeiten.
Aufruf: python3 vorab_scan.py [--json]   (nur Ordner mit DONE)"""
import json, os, sys, collections
from urllib.parse import urlparse

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HIER, 'out')
LISTE = {j['slug']: j for j in json.load(open(os.path.join(HIER, 'seiten.json')))['jobs']}


def laden(p):
    try:
        return json.load(open(p))
    except Exception:
        return None


def pfad(u):
    return urlparse(u).path.rstrip('/') or '/'


flags = collections.defaultdict(list)  # flag -> [(seite, viewport, detail)]
gesehen = 0
for batch in sorted(os.listdir(OUT)):
    for slug in sorted(os.listdir(os.path.join(OUT, batch))):
        dir_ = os.path.join(OUT, batch, slug)
        if not os.path.exists(os.path.join(dir_, 'DONE')):
            continue
        job = LISTE.get(slug) or {}
        url = job.get('url', slug)
        gesehen += 1
        ist_produkt = bool(job.get('kaufweg'))
        ist_fr = job.get('pfad', '').startswith('/fr')
        for vp, datei in (('handy', 'm.json'), ('desktop', 'd.json')):
            m = laden(os.path.join(dir_, datei))
            if not m:
                flags['MESSDATEI FEHLT'].append((slug, vp, datei))
                continue
            if m.get('status') != 200:
                flags['STATUS≠200'].append((slug, vp, str(m.get('status'))))
            end = m.get('endUrl') or ''
            if end and pfad(end) != pfad(url):
                flags['WEITERLEITUNG'].append((slug, vp, pfad(url) + ' → ' + pfad(end)))
            if (m.get('ladezeitMs') or 0) > 8000:
                flags['LADEZEIT>8s'].append((slug, vp, str(m.get('ladezeitMs'))))
            ansichten = (('erstbesucherin', m.get('erstbesucherin') or {}), ('mitWahl', m.get('mitWahl') or {})) if vp == 'handy' else (('mitWahl', m),)
            for ansicht, a in ansichten:
                tag = '' if ansicht == 'mitWahl' else ' (ohne Cookie-Wahl)'
                if a.get('ueberlauf'):
                    flags['SEITWÄRTS-SCROLLEN' + tag].append((slug, vp, f"scrollW {a.get('scrollW')} > innerW {a.get('innerW')}"))
                if a.get('ragend'):
                    flags['ELEMENTE RAGEN ÜBER RAND' + tag].append((slug, vp, f"{len(a['ragend'])}× z. B. {json.dumps(a['ragend'][:2], ensure_ascii=False)[:140]}"))
                if (a.get('kaputteBilderZahl') or 0) > 0:
                    flags['KAPUTTE BILDER' + tag].append((slug, vp, f"{a.get('kaputteBilderZahl')}× {json.dumps(a.get('kaputteBilder', [])[:2], ensure_ascii=False)[:140]}"))
                if a.get('leckstellen'):
                    flags['TEMPLATE-RESTE' + tag].append((slug, vp, json.dumps(a['leckstellen'][:3], ensure_ascii=False)[:160]))
                if a.get('sprachVerdacht'):
                    flags['SPRACHVERDACHT' + tag].append((slug, vp, json.dumps(a['sprachVerdacht'], ensure_ascii=False)[:160]))
                if a.get('ueberlagerungPaare'):
                    flags['ÜBERLAGERUNG FESTER ELEMENTE' + tag].append((slug, vp, json.dumps(a['ueberlagerungPaare'], ensure_ascii=False)[:120]))
                h1 = a.get('h1') or []
                if len(h1) != 1:
                    flags['H1-ZAHL≠1' + tag].append((slug, vp, f"{len(h1)}× {h1[:3]}"))
                ml = a.get('metaLaenge') or 0
                if ml == 0 or ml > 165:
                    flags['META-BESCHREIBUNG LÄNGE' + tag].append((slug, vp, str(ml)))
                if ist_fr and a.get('lang') not in ('fr', 'fr-CH'):
                    flags['FR-SEITE MIT lang≠fr' + tag].append((slug, vp, str(a.get('lang'))))
                if (a.get('bilderOhneAlt') or 0) > 3:
                    flags['BILDER OHNE ALT (>3)' + tag].append((slug, vp, str(a.get('bilderOhneAlt'))))
                if ist_produkt:
                    if not a.get('preise'):
                        flags['PRODUKT OHNE PREIS' + tag].append((slug, vp, ''))
                    kk = a.get('kaufKnopf') or {}
                    if not kk.get('text') or kk.get('aus'):
                        flags['KAUFKNOPF FEHLT/AUS' + tag].append((slug, vp, json.dumps(kk, ensure_ascii=False)[:100]))
                    if not a.get('lieferText'):
                        flags['KEIN LIEFERTEXT' + tag].append((slug, vp, ''))
            g = (m.get('gescrollt') or {}).get('ueberlagerungPaare') if vp == 'handy' else m.get('gescrolltUeberlagerungPaare')
            if g:
                flags['ÜBERLAGERUNG NACH SCROLLEN'].append((slug, vp, json.dumps(g, ensure_ascii=False)[:120]))
            l = m.get('leistung') or {}
            if (l.get('lcp') or 0) > 4000:
                flags['LCP>4s'].append((slug, vp, str(l.get('lcp'))))
            if (l.get('cls') or 0) > 0.1:
                flags['CLS>0,1'].append((slug, vp, str(l.get('cls'))))
            LAERM = ('Failed to fetch', 'bugsnag', 'shop.app/pay/hop', 'marketingAllowed', 'monorail', 'ERR_BLOCKED_BY_RESPONSE', 'ERR_FAILED', 'Request failed with status 0', 'trekkie', 'shopify-perf-kit', 'web-pixels')
            pr = [x for x in (m.get('probleme') or []) if not any(l in json.dumps(x, ensure_ascii=False) for l in LAERM)]
            if pr:
                flags['KONSOLE/NETZ-PROBLEME'].append((slug, vp, f"{len(pr)}× " + json.dumps(pr[:2], ensure_ascii=False)[:200]))
        if ist_produkt:
            k = laden(os.path.join(dir_, 'kaufweg.json'))
            if not k:
                flags['KAUFWEG-DATEI FEHLT'].append((slug, 'handy', ''))
            else:
                kk = k.get('kaufKnopf') or {}
                if not kk.get('sichtbar'):
                    flags['KAUFWEG: Knopf nicht sichtbar'].append((slug, 'handy', json.dumps(kk, ensure_ascii=False)[:100]))
                if k.get('verdecktDurch'):
                    flags['KAUFWEG: Knopf verdeckt'].append((slug, 'handy', json.dumps(k['verdecktDurch'], ensure_ascii=False)[:120]))
                v, n = (k.get('warenkorbVorher') or {}), (k.get('warenkorbNachher') or {})
                if (n.get('n') or 0) <= (v.get('n') or 0):
                    flags['KAUFWEG: nichts im Warenkorb gelandet'].append((slug, 'handy', f"{v} → {n} · auswahl {k.get('auswahl')} · schritte {json.dumps(k.get('schritte'), ensure_ascii=False)[:120]}"))
                ws = k.get('warenkorbSeite') or {}
                if (n.get('n') or 0) > 0 and not ws.get('hatKassenknopf'):
                    flags['KAUFWEG: kein Kassenknopf im Warenkorb'].append((slug, 'handy', ''))
                if k.get('probleme'):
                    flags['KAUFWEG: Probleme'].append((slug, 'handy', json.dumps(k['probleme'][:2], ensure_ascii=False)[:200]))

if '--json' in sys.argv:
    print(json.dumps({k: v for k, v in flags.items()}, ensure_ascii=False))
    sys.exit(0)
print(f'{gesehen} Seiten mit DONE gelesen · {sum(len(v) for v in flags.values())} Auffälligkeiten in {len(flags)} Klassen\n')
for fl in sorted(flags, key=lambda x: (-len(flags[x]), x)):
    eintraege = flags[fl]
    seiten = sorted({e[0] for e in eintraege})
    print(f'## {fl} — {len(eintraege)} Treffer auf {len(seiten)} Seiten')
    for slug, vp, det in eintraege[:6]:
        print(f'   {slug} [{vp}] {det}')
    if len(eintraege) > 6:
        print(f'   … +{len(eintraege) - 6} weitere')
