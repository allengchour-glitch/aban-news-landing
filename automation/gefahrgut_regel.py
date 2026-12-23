#!/usr/bin/env python3
"""gefahrgut_regel.py — Gefahrgut-/Rechtsrisiko-Ware (17.12.2026, Folgeaufgabe 34; Bericht dropship/GEFAHRGUT-WERKZEUG-1712.md).

ANLASS: Neuimporte aus der CJ-Kategorie «Werkzeug & Heimwerken» (07.12.) — ein Butan-Feuerzeug, eine offene
1-W-Lasergravurmaschine, zwei Kettensägen. GEMESSEN 17.12.: 4 von 4 Brennstoff-Feuerzeugen haben bei CJ KEINE
Versandlinie CN→CH (freightCalculate leer); Lasergravierer 16 Linien; Akku-Kettensäge 1 (Sensitive Pro).

REGEL (EINE Quelle automation/data/gefahrgut_regel.json, JS-Zwilling gefahrgut_regel.mjs für die Importer):
  verbrenner            Benzin-/2-Takt-Motorgerät                 → sperre (Kraftstoffreste, UN3528)
  brennstoff_nachfuell  Butangas, Kartusche, Feuerzeugbenzin      → sperre
  brennstoff_feuerzeug  Feuerzeug/Brenner ohne Elektro-Wort       → sperre; «stark» mit Brennstoff-Beleg (Butan, Kerosin,
                        Flamme, Sturm, Jet, nachfüllbar …), sonst «verdacht» (Standard-Feuerzeug ist gasbetrieben).
                        USB-/Lichtbogen-/Plasma-Feuerzeuge = Gerät mit eingebautem Akku (Akku-Regel erlaubt sie).
  laser_hand            handgeführter/akkubetriebener Gravierer   → sperre (BAG: = Laserpointer, V-NISSG-Verbot)
  laser_geraet          stationärer offener Gravierer/Schneider   → google (Tag google-kanal-laser-klasse4, nicht bewerben)
  haut_entferner        Muttermal-/Warzen-Entferner, Plasma-Stift → sperre (23.12.2026: 10 aktive, «schmerzfrei»; Gesundheitsrisiko)
  NICHT in der Regel: Kettensägen (Säge ≠ Klinge, ist_handklinge bleibt False; Akku-Kettensäge = Gerät mit Akku).

AUFRUF
  python3 automation/gefahrgut_regel.py --selbsttest   Kanarien + Mutationsprobe (Exit 1 bei Abweichung/unbewachter Bedingung)
  python3 automation/gefahrgut_regel.py --wache        Aktive Ware per Shopify-Titelsuche, Titel + Beschreibung live gelesen,
        SCHREIBT NIE. Exit 0 = still, 2 = ⚠️ (aktive Sperr-Ware «stark», Laser ohne Google-Tag, Sperr-Tag aktiv = Ping-Pong),
        3 = Messung unmöglich.
"""
import json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HIER, 'data', 'gefahrgut_regel.json'), encoding='utf-8'))
KANARIEN = R['kanarien']
SCHUTZ = ['feuerzeug', 'feuerzeug_nicht', 'elektrisch', 'brennstoff_beleg', 'brennstoff_stark', 'nachfuell', 'nachfuell_nicht',
          'verbrenner', 'laser_geraet', 'laser_nicht', 'laser_frei', 'laser_hand',
          'haut_entferner', 'haut_entferner_nicht']
NIE = re.compile(r'(?!x)x')
SPERR_TAGS = sorted({k['tag'] for k in R['klassen'].values() if k['stufe'] == 'sperre'})
GOOGLE_TAG = R['klassen']['laser_geraet']['tag']


def bau(aus=frozenset()):
    return {k: (NIE if k in aus else re.compile(R[k], re.I)) for k in SCHUTZ}


RX = bau()


def _urteil(klasse, stufe):
    k = R['klassen'][klasse]
    return {'klasse': klasse, 'stufe': stufe, 'aktion': k['stufe'], 'tag': k['tag'], 'grund': k['grund']}


def gefahrgut(titel, en='', text='', rx=None):
    rx = rx or RX
    kopf = ((titel or '') + ' \n ' + (en or '')).lower()
    alles = kopf + ' \n ' + re.sub(r'<[^>]+>', ' ', text or '').lower()
    if rx['haut_entferner'].search(kopf) and not rx['haut_entferner_nicht'].search(kopf):
        return _urteil('haut_entferner', 'stark')
    if rx['verbrenner'].search(kopf):
        return _urteil('verbrenner', 'stark')
    if rx['nachfuell'].search(kopf) and not rx['nachfuell_nicht'].search(kopf):
        return _urteil('brennstoff_nachfuell', 'stark')
    if rx['feuerzeug'].search(kopf) and not rx['feuerzeug_nicht'].search(kopf):
        if not rx['elektrisch'].search(kopf) or rx['brennstoff_stark'].search(kopf):
            return _urteil('brennstoff_feuerzeug', 'stark' if rx['brennstoff_beleg'].search(alles) else 'verdacht')
    if rx['laser_geraet'].search(kopf) and not rx['laser_nicht'].search(kopf) and not rx['laser_frei'].search(kopf):
        return _urteil('laser_hand', 'stark') if rx['laser_hand'].search(kopf) else _urteil('laser_geraet', 'google')
    return {'klasse': '', 'stufe': '', 'aktion': '', 'tag': '', 'grund': ''}


def kanarien_fehler(aus=frozenset()):
    rx = bau(aus) if aus else RX
    f = []
    for t, en, tx, kl, st in KANARIEN:
        u = gefahrgut(t, en, tx, rx)
        if u['klasse'] != kl or u['stufe'] != st:
            f.append((t, en, kl, st, u['klasse'], u['stufe']))
    return f


def selbsttest():
    f = kanarien_fehler()
    for t, en, kl, st, ik, ist in f:
        print(f'  ✗ «{t}» / «{en}» soll {kl or "-"}/{st or "-"}, ist {ik or "-"}/{ist or "-"}')
    tot = SCHUTZ if f else [s for s in SCHUTZ if not kanarien_fehler(frozenset([s]))]
    print(f'Kanarien {len(KANARIEN) - len(f)}/{len(KANARIEN)} · Mutationsprobe {len(SCHUTZ) - len(tot)}/{len(SCHUTZ)}'
          + (f' — unbewacht: {", ".join(tot)}' if tot else ''))
    return 1 if f or tot else 0


# Prüfer 17.12.: Shopifys Titelsuche findet *feuerzeug* NICHT in Komposita («Faltbares Sturmfeuerzeug mit Jet-Flamme» blieb aktiv
# und unsichtbar) → Komposita + Flammen-/Jet-Wörter ausdrücklich mitsuchen.
SUCHE = ('status:active AND (title:*feuerzeug* OR title:*sturmfeuerzeug* OR title:*gasfeuerzeug* OR title:*stabfeuerzeug* '
         'OR title:*jetfeuerzeug* OR title:*flamm* OR title:*jet* OR title:*anzünder* OR title:*anzuender* OR title:*torch* '
         'OR title:*lighter* OR title:*zigarrenanz* OR title:*zippo* OR title:*brenner* '
         'OR title:*butan* OR title:*kartusche* OR title:*benzin* OR title:*takt* OR title:*laser* OR title:*graviermaschine* '
         'OR title:*gravierer* OR title:*engraver* OR title:*muttermal* OR title:*leberfleck* OR title:*hautanh* OR title:*warze* '
         'OR title:*plasma* OR title:*mole* OR title:*entfernungsstift* OR title:*hautentfern*)')


def wache():
    sys.path.insert(0, HIER)
    from kaufwille_zeile import gql
    Q = '''query($c:String,$q:String){products(first:100,after:$c,query:$q){pageInfo{hasNextPage endCursor}
      nodes{id title status tags descriptionHtml}}}'''
    prod, cur = [], None
    try:
        while True:
            d = gql(Q, {'c': cur, 'q': SUCHE})['products']
            prod += d['nodes']
            if not d['pageInfo']['hasNextPage']:
                break
            cur = d['pageInfo']['endCursor']
        # Ping-Pong: aktiv MIT Sperr-Tag (ein Rückholer hat das Urteil aufgehoben)
        pp = []
        for t in SPERR_TAGS:
            pp += gql('query($q:String){products(first:50,query:$q){nodes{id title}}}',
                      {'q': f'status:active AND tag:{t}'})['products']['nodes']
    except Exception as e:
        print(f'GEFAHRGUT: unklar — Shopify {e}'[:160])
        return 3
    if not prod:
        print('GEFAHRGUT: unklar — Suche lieferte 0 aktive Kandidaten (Suche kaputt?)')
        return 3
    alarm, verd = [], []
    for p in prod:
        if p.get('status') != 'ACTIVE':
            continue
        u = gefahrgut(p['title'], '', p.get('descriptionHtml') or '')
        z = f"{p['id'].split('/')[-1]} «{p['title'][:55]}» {u['klasse']}"
        if u['aktion'] == 'sperre':
            (alarm if u['stufe'] == 'stark' else verd).append(z)
        elif u['aktion'] == 'google' and GOOGLE_TAG not in (p.get('tags') or []):
            alarm.append(z + ' ohne ' + GOOGLE_TAG)
    for p in pp:
        alarm.append(f"{p['id'].split('/')[-1]} «{p['title'][:55]}» aktiv MIT Sperr-Tag (Ping-Pong)")
    if alarm:
        print(f'GEFAHRGUT: ⚠️ {len(alarm)} aktiv trotz Regel ({len(prod)} Kandidaten geprüft, {len(verd)} Verdacht)')
        for z in alarm[:12]:
            print('  ', z)
        for z in verd[:5]:
            print('   verdacht', z)
        return 2
    print(f'GEFAHRGUT: ok — {len(prod)} aktive Kandidaten geprüft, 0 stark, {len(verd)} Verdacht')
    for z in verd[:5]:
        print('   verdacht', z)
    return 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--selbsttest' in a:
        sys.exit(selbsttest())
    if '--wache' in a:
        sys.exit(wache())
    print(__doc__)
