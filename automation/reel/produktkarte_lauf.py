#!/usr/bin/env python3
"""produktkarte_lauf.py — wartende Reels (status ready, cjreel-*) nachträglich mit der Produktkarte versehen (27.12.2026).

Neue Reels bekommen die Karte schon im Motor (reel/schnitt_motor.mjs). Dieses Skript holt die Karte für Reels nach, die vorher
gebaut wurden: Live-Produkt aus Shopify (aktiv? Preis wie in der Caption?), Video vom CDN, Karte (reel/produktkarte.py),
Meisterwerk-Tor mit PREIS_SOLL, dann die BESTEHENDE CDN-Datei ersetzen (gleicher Dateiname → Doppelpost-Sperre bleibt) und die
neue Adresse in die Zeile schreiben — nur, wenn sie noch «ready» ist (queue_csv, Lost-Update-Lehre).
Schon geplante Beiträge in Metricool behalten ihre alte Adresse und damit das alte Video.

  python3 automation/reel/produktkarte_lauf.py            → Trockenlauf: rendert nach /tmp/produktkarte, ändert nichts
  SCHARF=1 python3 automation/reel/produktkarte_lauf.py   → CDN + Zeile + Ledger social/_produktkarte.tsv
  MAX=20 (Vorgabe 20) · NUR=<id>
"""
import hashlib, concurrent.futures as cf
import csv
import datetime
import json
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HIER))
os.chdir(REPO)
sys.path[:0] = [HIER, os.path.join(REPO, 'automation')]
import reel_neu_rendern as rn      # noqa: E402  (cdn_ersetzen, zeile_ersetzen — erprobt seit 05.10.)

SCHARF = os.environ.get('SCHARF') == '1'
MAX = int(os.environ.get('MAX', '20'))
LEDGER = 'social/_produktkarte.tsv'
ARBEIT = '/tmp/produktkarte'
CDN = re.compile(r'^https://cdn\.shopify\.com/')


def preis_text(p):
    a, b = float(p['minVariantPrice']['amount']), float(p['maxVariantPrice']['amount'])
    return ('ab ' if b > a + 0.005 else '') + f'CHF {a:.2f}'


def caption_preis(cap):
    """Erster CHF-Betrag der Caption, der nicht die Versand-Schwelle ist: («ab CHF 18.90», ab?)."""
    for z in cap.split('\n'):
        m = re.match(r'\s*(ab )?CHF (\d{1,4}\.\d{2})\b', z)
        if m:
            return (m[1] or '') + 'CHF ' + m[2]
    return ''


def betrag(s):
    return re.sub(r'[^0-9.]', '', s or '')


def erledigt():
    if not os.path.exists(LEDGER):
        return set()
    return {z.split('\t')[1] for z in open(LEDGER, encoding='utf-8') if z.count('\t') >= 3 and z.split('\t')[2] == 'ja'}


def merken(rid, ja, a='', b='', c=''):
    neu = not os.path.exists(LEDGER)
    with open(LEDGER, 'a', encoding='utf-8') as f:
        if neu:
            f.write('zeit\tid\tkarte\tbeginn_s\tdauer_s\tbild_oder_grund\n')
        f.write('\t'.join([datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), rid, 'ja' if ja else 'nein',
                           str(a), str(b), re.sub(r'\s+', ' ', str(c))[:220]]) + '\n')


def produkt(handle):
    import heilversprechen_wache as hw
    r = hw.gql('''query($h:String!){ productByIdentifier(identifier:{handle:$h}){ id title status priceRangeV2{ minVariantPrice{amount} maxVariantPrice{amount} }
        media(first:10){ nodes{ mediaContentType ... on MediaImage { image{ url width height } } } } } }''', {'h': handle})
    return (r.get('data') or {}).get('productByIdentifier') if isinstance(r, dict) else None


def bauen(z, p):
    """Karte + Tor für eine Zeile (ohne Shopify-Schreiben). → (id, Datei|None, Meldung, Einzelheiten)"""
    rid = z['id']; pid = rid[len('cjreel-'):]
    alt, neu = f'{ARBEIT}/{pid}.alt.mp4', f'{ARBEIT}/{pid}.mp4'
    pt = preis_text(p['priceRangeV2']); cp = caption_preis(z['caption'])
    if betrag(cp) != betrag(pt):                       # nur der Betrag zählt: «CHF 17.90» und «ab CHF 17.90» sind derselbe Preis, gezeigt wird die Live-Form
        return rid, None, f'Preis der Caption «{cp}» ≠ live «{pt}»', {}
    r = subprocess.run(['curl', '-sS', '-L', '--fail', '--max-time', '90', '-o', alt, z['video_url']], capture_output=True, text=True)
    if r.returncode:
        return rid, None, 'Video nicht ladbar', {}
    bilder = [m['image']['url'] for m in p['media']['nodes'] if m.get('image') and min(m['image']['width'] or 0, m['image']['height'] or 0) >= 600]
    if not bilder:
        return rid, None, 'kein Shopbild ab 600 px', {}
    # Der scharfe Lauf nimmt das Ergebnis des Trockenlaufs, wenn Video, Titel, Preis, Bilder und Zeichen-Code gleich sind (spart ~1 min je Reel)
    code = open(os.path.join(HIER, 'produktkarte.py'), 'rb').read()
    marke = hashlib.sha256(json.dumps([z['video_url'], p['title'], pt, bilder[:6]]).encode() + code).hexdigest(); beleg = f'{ARBEIT}/{pid}.json'
    try:
        b = json.load(open(beleg, encoding='utf-8'))
        if b['marke'] == marke and hashlib.sha256(open(neu, 'rb').read()).hexdigest() == b['datei']:
            return rid, neu, 'ok', b['j']
    except Exception:
        pass
    args = [sys.executable, os.path.join(HIER, 'produktkarte.py'), '--reel', alt, '--titel', p['title'], '--preis', pt, '--out', neu]
    for b in bilder[:6]:
        args += ['--bild', b]
    r = subprocess.run(args, capture_output=True, text=True, timeout=300)
    try:
        j = json.loads(r.stdout.strip().split('\n')[-1])
    except Exception:
        return rid, None, 'produktkarte.py ohne Ergebnis: ' + r.stderr[-160:], {}
    if not j.get('ok'):
        return rid, None, j.get('grund') or ' · '.join(j.get('verstoesse', [])), j
    t = subprocess.run([sys.executable, 'automation/meisterwerk_tor.py', neu], capture_output=True, text=True, timeout=300,
                       env={**os.environ, 'PREIS_SOLL': betrag(pt)})
    if t.returncode:
        return rid, None, 'Meisterwerk-Tor: ' + t.stdout.strip()[-200:], j
    f = subprocess.run([sys.executable, os.path.join(HIER, 'fremdmarke.py'), neu, '--karte'], capture_output=True, text=True, timeout=300)
    try:
        v = json.loads(f.stdout.strip().split('\n')[-1])
    except Exception:
        v = {}
    if f.returncode == 5:
        return rid, None, f"SPERRE fremdmarke-skip: {', '.join(v.get('marken') or []) or 'Fremdpreis'}", j
    if f.returncode == 6:
        return rid, None, f"SPERRE anderes-produkt-skip: Film «{v.get('film')}» ≠ Shopbild «{v.get('shopbild')}»", j
    if f.returncode:
        return rid, None, f"Marken-/Produktprüfung ohne Urteil ({str(v.get('grund') or f.stderr[-120:])[:140]})", j
    json.dump({'marke': marke, 'datei': hashlib.sha256(open(neu, 'rb').read()).hexdigest(), 'j': j}, open(beleg, 'w', encoding='utf-8'))
    return rid, neu, 'ok', j


def main():
    os.makedirs(ARBEIT, exist_ok=True)
    fertig = erledigt()
    zeilen = [r for r in csv.DictReader(open('automation/reels_seed.csv', encoding='utf-8')) if r['status'] == 'ready' and r['id'].startswith('cjreel-')
              and CDN.match(r['video_url'] or '') and r['id'] not in fertig and (not os.environ.get('NUR') or r['id'] == os.environ['NUR'])][:MAX]
    print(f'{len(zeilen)} wartende Reels ohne Karte · {"SCHARF" if SCHARF else "Trockenlauf"}', flush=True)
    auftraege = []
    for z in zeilen:
        m = re.search(r'luxestyle\.ch/products/([a-z0-9-]+)', z['caption'])
        p = produkt(m[1]) if m else None
        if not p or p['status'] != 'ACTIVE':
            print(f"  – {z['id']}: {'Produkt nicht gefunden' if not p else 'Status ' + p['status']}", flush=True); continue
        auftraege.append((z, p))
    ok = 0
    with cf.ThreadPoolExecutor(3) as ex:
        for f in cf.as_completed([ex.submit(bauen, z, p) for z, p in auftraege]):
            try:
                rid, neu, was, j = f.result()
            except Exception as e:
                print(f'  – Fehler: {str(e)[:160]}', flush=True); continue
            if not neu:
                print(f'  – {rid}: {was}', flush=True)
                if SCHARF and was.startswith('SPERRE '):         # Hausregel verletzt: das Reel darf nicht mehr raus
                    n = rn.zeile_ersetzen(rid, 'ready', was.split()[1].rstrip(':'), None); print(f'      aus der Warteschlange genommen: {n}', flush=True)
                if SCHARF and was.startswith('kein '):
                    merken(rid, False, c=was)
                continue
            if not SCHARF:
                ok += 1; print(f"  ✓ {rid}: Karte ab {j['beginn_s']} s ({j['dauer_s']} s) → {neu}", flush=True); continue
            z = next(z for z, _ in auftraege if z['id'] == rid)
            try:
                url = rn.cdn_ersetzen(rid, rid[len('cjreel-'):], neu, z['video_url'])
                n = rn.zeile_ersetzen(rid, 'ready', 'ready', None, url)
                merken(rid, True, j['beginn_s'], j['dauer_s'], j['bild'])
                ok += 1; print(f"  ✅ {rid}: CDN ersetzt{'' if n else ' · ⚠️ Zeile nicht mehr ready, Adresse nicht nachgetragen'}", flush=True)
            except Exception as e:
                print(f'  ✗ {rid}: CDN-Ersatz gescheitert ({str(e)[:160]}) — altes Video bleibt', flush=True)
    print(f'FERTIG: {ok} von {len(zeilen)}')


if __name__ == '__main__':
    main()
