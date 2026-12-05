# Tore «google ads pimp / mehr besucher» (Betreiber 05.12.2026 abends) — Zählung vor jeder Meldung: python3 tools/tore.py dropship/tore/google-ads-besucher-0512.md

- [ ] T1: Besucher-Messgerät läuft (Selbsttest mit Gegenprobe) und der Vorher-Stand liegt als Datei
    PRUEFUNG: python3 tools/besucher_quellen.py --selbsttest && python3 -c "import json;d=json.load(open('dropship/google-ads-0512/besucher-vorher.json'));assert d['human_30d']>500 and d['kanaele'];print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T2: Ads-Kandidatenliste existiert, ≥ 100 Zeilen, JEDE Zeile hält Preis 24–79 und Netto-Marge ≥ 8 (gerechnet aus der Datei, nicht aus dem Lauf)
    PRUEFUNG: python3 -c "import csv;r=list(csv.DictReader(open('dropship/google-ads-0512/kandidaten.csv',encoding='utf-8'),delimiter=';'));assert len(r)>=100,len(r);assert all(24<=float(x['preis_min']) and float(x['preis_max'])<=79 and float(x['marge_netto_min'])>=8 for x in r);print('TOR-OK',len(r))"
    ERWARTET: TOR-OK

- [ ] T3: Kandidaten-Werkzeug besteht seinen Selbsttest (je Schutzbedingung ein Fall + Unsinn-Filter live)
    PRUEFUNG: python3 tools/ads_kandidaten.py --selbsttest | tail -1
    ERWARTET: ads_kandidaten selbsttest: ALLES OK

- [ ] T4: Etiketten stehen im Shop (frisch gelesen) auf allen gewählten Produkten und sonst auf keinem anderen; Rückweg-Datei liegt
    PRUEFUNG: python3 tools/ads_label_setzen.py --pruefen
    ERWARTET: TOR-OK

- [ ] T5: Betreiber-Paket enthält die sieben Abschnitte (Adspirer, Conversion-Messung, Uhren-Kampagne, Pyjama-Kampagne, Negativliste, Anzeigentexte, Stopp-Regeln)
    PRUEFUNG: python3 -c "t=open('dropship/GOOGLE-ADS-PAKET-0512.md',encoding='utf-8').read();need=['## 1. Adspirer','## 2. Conversion','## 3. Uhren-Kampagne','## 4. Pyjama','## 5. Negativ','## 6. Anzeigentexte','## 7. Stopp'];m=[n for n in need if n not in t];assert not m,m;print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T6: Jede Zahl im Paket mit Quelle (GEMESSEN/SETZUNG) — kein ungeprüfter Wert
    PRUEFUNG: python3 -c "import re;t=open('dropship/GOOGLE-ADS-PAKET-0512.md',encoding='utf-8').read();assert t.count('GEMESSEN')>=6 and t.count('SETZUNG')>=3;print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T7: Unabhängige Gegenlesung des Pakets (Richtlinien, UWG, Rechnung) ist erfolgt und ihre Funde sind eingearbeitet oder benannt
    PRUEFUNG: python3 -c "t=open('dropship/google-ads-0512/GEGENLESUNG.md',encoding='utf-8').read();assert len(t)>1500 and 'EINGEARBEITET' in t;print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T8: Journal-Abschnitt und CLAUDE.md-Einzeile stehen, CLAUDE.md bleibt unter 70 KB
    PRUEFUNG: python3 -c "j=open('GEDAECHTNIS-JOURNAL.md',encoding='utf-8').read(3000000);c=open('CLAUDE.md',encoding='utf-8').read();assert 'google ads pimp' in j[:60000] and 'google-ads-0512' in c and len(c.encode())<70500;print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T9: Betreiber verbindet «Adspirer Search Ads» fertig (claude.ai → Connectors; Status heute «connect_incomplete») — erst dann kann diese Sitzungsreihe das Ads-Konto selbst lesen und steuern
    HAND: Betreiber-Klick, danach NEUE Sitzung (Werkzeuge laden nur beim Sitzungsstart)

- [ ] T10: Conversion-Messung im Ads-Konto 719-826-3241 eingerichtet (Google-Mail «Conversion-Analyse einrichten» vom 02.12. verschwindet; Shopify-App «Google & YouTube» ist mit dem Konto verknüpft)
    HAND: Betreiber-Klick nach Anleitung im Paket, Abschnitt 2

- [ ] T11: Wirkung gemessen: bezahlte Google-Sitzungen und Käufe nach Umstellung (Nachmessung 12.12. und 19.12. mit tools/besucher_quellen.py)
    HAND: erst nach Kampagnenstart möglich — Betreiber-Entscheid über Budget bleibt offen
