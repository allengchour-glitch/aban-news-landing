#!/usr/bin/env python3
# Runde 6 (03.12.2026): Workflow-Ergebnis (workflow_ergebnis.json = Schreiber + unabhängiger Skeptiker je Gruppe) → spezifikation.json für schreiben.py.
# Regeln: überspringen, was der Schreiber übersprungen hat (< 10 ACTIVE); bei Urteil AENDERN gilt der Ersatz des Skeptikers Feld für Feld;
# VERWERFEN (kam diesmal nicht vor) liesse den Handle weg. Belege + Begründungen wandern nach belege.json (Spurenakte).
# «rueck_zusatz»: Satz, den schreiben.py an die Rückgabe-Antwort hängt — nur dort, wo ACTIVE-Titel nach Vorgaben angefertigt werden
# (am 03.12. gegen die Live-Titel gemessen: malen-nach-zahlen-sets 2 von 161, kreuz-schmuck 3 von 34, wanddeko 1 von 92); Wortlaut folgt der
# REFUND_POLICY («Ausgenommen sind Artikel, die nach deinen Vorgaben angefertigt werden …») und dem Baustein RUECK_PERSONAL.
import json, os, re, sys
D = os.path.dirname(os.path.abspath(__file__)) + '/'
RES = json.load(open(D + 'workflow_ergebnis.json', encoding='utf-8'))
ZUSATZ = {
    'malen-nach-zahlen-sets': "Sets, die nach deinen Vorgaben angefertigt werden, etwa mit eigenem Motiv oder deinem Namen, sind von der 30-Tage-Rückgabe ausgenommen, ausser bei einem Mangel oder einer Falschlieferung.",
    'kreuz-schmuck': "Personalisierter Schmuck, etwa mit Initialen, ist von der 30-Tage-Rückgabe ausgenommen, ausser bei einem Mangel oder einer Falschlieferung.",
    'wanddeko': "Personalisierte Bilder sind von der 30-Tage-Rückgabe ausgenommen, ausser bei einem Mangel oder einer Falschlieferung.",
}
spec, belege, skips = {}, {}, {}
for g in RES:
    urteile = {u['handle']: u for u in ((g.get('skeptiker') or {}).get('urteile') or [])}
    for b in (g.get('schreiber') or {}).get('bloecke') or []:
        h = b['handle']; u = urteile.get(h)
        if u is None:
            sys.exit(f'{h}: kein Skeptiker-Urteil — nicht übernehmen')
        if b.get('skip'):
            skips[h] = b.get('skip_grund', ''); continue
        if u['urteil'] == 'VERWERFEN':
            skips[h] = 'Skeptiker: VERWERFEN — ' + u['begruendung'][:200]; continue
        e = {k: b[k] for k in ('f1', 'a1', 'nomen', 'pf', 'rk', 'rf', 'stecker', 'groesse', 'extra')}
        if u['urteil'] == 'AENDERN':
            for k, v in (u.get('ersatz') or {}).items():
                assert k in e, (h, 'unbekanntes Ersatzfeld', k)
                e[k] = v
        if h in ZUSATZ: e['rueck_zusatz'] = ZUSATZ[h]
        assert 'ß' not in json.dumps(e, ensure_ascii=False), h + ': Eszett'
        assert 'kost' in e['pf'].lower(), h + ': Preisfrage ohne «kost»'
        assert e['rk'] in ('std', 'schmuck', 'personal'), h
        spec[h] = e
        belege[h] = {'urteil': u['urteil'], 'belege_schreiber': b.get('belege', ''), 'begruendung_skeptiker': u['begruendung'], 'ersatz': u.get('ersatz')}
json.dump(spec, open(D + 'spezifikation.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump({'belege': belege, 'uebersprungen': skips}, open(D + 'belege.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(spec), 'Blöcke in spezifikation.json;', len(skips), 'übersprungen:', ', '.join(skips))
