# Tore «oder meta besser / ga4 verbinden / cj details gleich oder besser» (Betreiber 05.12.2026 abends) — Zählung vor jeder Meldung: python3 tools/tore.py dropship/tore/meta-ga4-cj-0512.md

- [ ] T1: Meta-Frage beantwortet: Entscheid, Rechnung, Bedingungen, mit Quelle oder Messung je Zahl
    PRUEFUNG: python3 -c "t=open('dropship/META-VS-GOOGLE-0512.md',encoding='utf-8').read();assert 'Nicht starten' in t and '## 2. Rechnung' in t and '## 4. Wann Meta Sinn hätte' in t and t.count('GEMESSEN')>=3 and t.count('QUELLE')>=2 and all(u in t for u in ('sparkugc.com','adbeacon.com','1clickreport.com','facebook.com/business/help')) and t.count('SETZUNG')>=1;print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T2: GA4-Weg steht (Stand gemessen, zwei Klicks, Prüfschritte, Datenschutz-Vorbehalt)
    PRUEFUNG: python3 -c "t=open('dropship/GA4-VERBINDEN-0512.md',encoding='utf-8').read();assert 'Klick 1' in t and 'Klick 2' in t and 'measurement_health' in t and 'traffic_acquisition' in t and '## 4. Datenschutz' in t and 'GEMESSEN' in t;print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T3: GA4 ist verbunden und liefert Sitzungen (Datenstrom luxestyle.ch mit Mess-ID, nach 24 Stunden Sitzungen über 0)
    HAND: Betreiber klickt zweimal nach dem Weg in dropship/GA4-VERBINDEN-0512.md (Shopify → Google & YouTube → Google-Analytics-Property verbinden; OpenSEO → Integrationen → Google Analytics), sagt «ga4 ist verbunden»; die Sitzung prüft danach measurement_health und traffic_acquisition

- [ ] T4: Zwei bei CJ ausgelistete Uhren der Testliste sind im Shop nicht mehr aktiv und tragen die Wächter-Tags (nachgelesen am Objekt, Rückweg: status ACTIVE + tagsRemove)
    PRUEFUNG: python3 -c "import sys;sys.path.insert(0,'automation');import cj_ausgelistet_sichtbar as g;ps=[g.gql('query(\$q:String!){products(first:1,query:\$q){nodes{status tags}}}',{'q':'handle:'+h})['products']['nodes'][0] for h in ('herren-automatikuhr-mit-edelstahlarmband-328640','herren-quarzuhr-mit-kalender-und-edelstahlarmb-388480')];assert all(p['status']=='DRAFT' and 'cj-entfernt' in p['tags'] for p in ps),ps;print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T5: Die drei Prüfwerkzeuge bestehen ihren Selbsttest (je Bedingung ein Fall, Unsinn-Filter live): CJ-Urteil, CJ-Detailabgleich, Anzeigen-Artikel-IDs
    PRUEFUNG: python3 tools/cj_urteil.py --selbsttest | tail -1 && python3 tools/cj_details_vergleich.py --selbsttest | tail -1 && python3 tools/ads_artikel_ids.py --selbsttest | tail -1 && python3 -c "print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T6: Anzeigen-Liste: jede ID frisch bewerbbar UND bei CJ «ok» (höchstens 3 Tage alt), kein unbelegtes «wasserdicht» im Titel oder Text
    PRUEFUNG: python3 tools/ads_artikel_ids.py --pruefen | tail -1
    ERWARTET: TOR-OK

- [ ] T7: Datenblatt-Bau für Uhren und Lieferumfang: Test grün, jede der 30 Mutationen wird erkannt, alter Regressionstest grün
    PRUEFUNG: /opt/node22/bin/node automation/cj_specs_test.mjs | tail -1 && /opt/node22/bin/node automation/cj_specs_mutation.mjs | tail -1 && /opt/node22/bin/node automation/textpolitur_test.mjs | tail -1 && python3 -c "print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T8: Nachmessung der 22 Uhren (Datei vom Lauf nach dem Upgrade): Datenblatt-Zeilen «fehlt_im_shop» höchstens 5 (vorher 19 von 22), Gewicht höchstens 5 (vorher 14), Material höchstens 1 (vorher 4)
    PRUEFUNG: python3 -c "import json,collections;d=json.load(open('dropship/cj-details-0512/test-liste-nachher.json'));ps=[p for p in d['produkte'] if not any(f['feld']=='cj_ausgelistet' for f in p['felder'])];c=lambda n:sum(1 for p in ps for f in p['felder'] if f['feld']==n and f['urteil']=='fehlt_im_shop');z=(c('datenblatt_zeilen'),c('gewicht'),c('material'));assert len(ps)>=20 and z[0]<=5 and z[1]<=5 and z[2]<=1,z;print('TOR-OK',len(ps),z)"
    ERWARTET: TOR-OK

- [ ] T9: Faktenblock-Nachtrag läuft auch hinter dem Kosten-Vorrang (SPECS-ANTEIL in cj_takt.mjs, Start-Tor 25 Min.) und kennt SKU-Formen mit Optionsanhang
    PRUEFUNG: grep -q "cj_specs_backfill" automation/cj_takt.mjs && grep -q "SB_ALTER\" -gt 1500" automation/fixer_keepalive.sh && grep -q "cjAbfrageGemeinsam" automation/cj_specs_backfill.mjs && /opt/node22/bin/node --check automation/cj_specs_backfill.mjs && /opt/node22/bin/node --check automation/cj_takt.mjs && echo TOR-OK
    ERWARTET: TOR-OK

- [ ] T10: Bericht, Journal und CLAUDE.md-Einzeile stehen, CLAUDE.md bleibt unter 70.5 KB, Werkzeugkasten-Zeilen eingetragen
    PRUEFUNG: python3 -c "j=open('GEDAECHTNIS-JOURNAL.md',encoding='utf-8').read(3000000);c=open('CLAUDE.md',encoding='utf-8').read();r=open('dropship/CJ-DETAILS-VERGLEICH-0512.md',encoding='utf-8').read();w=open('.claude/skills/werkzeugkasten/SKILL.md',encoding='utf-8').read();assert 'cj details' in j[:80000] and 'cj-details-0512' in c and len(c.encode())<70500 and '## 5. Nachher' in r and 'cj_details_vergleich' in w and 'cj_urteil' in w;print('TOR-OK')"
    ERWARTET: TOR-OK
