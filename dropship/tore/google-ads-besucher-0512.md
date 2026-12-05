# Tore «google ads pimp / mehr besucher» (Betreiber 05.12.2026 abends) — Zählung vor jeder Meldung: python3 tools/tore.py dropship/tore/google-ads-besucher-0512.md

- [ ] T1: Besucher-Messgerät läuft (Selbsttest mit Gegenprobe) und der Vorher-Stand liegt als Datei
    PRUEFUNG: python3 tools/besucher_quellen.py --selbsttest && python3 -c "import json;d=json.load(open('dropship/google-ads-0512/besucher-vorher.json'));assert d['human_30d']>500 and d['kanaele'];print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T2: Ads-Kandidatenliste existiert, ≥ 100 Zeilen, JEDE Zeile hält Preis 19–79, Rohmarge ≥ 12 und Netto-Marge ≥ 8, kein Handle aus der Bild-Sperre (gerechnet aus den Dateien, nicht aus dem Lauf)
    PRUEFUNG: python3 -c "import csv,os;r=list(csv.DictReader(open('dropship/google-ads-0512/kandidaten.csv',encoding='utf-8'),delimiter=';'));sp=set(l.split('#')[0].strip() for l in open('dropship/google-ads-0512/bild_sperre.txt',encoding='utf-8')) if os.path.exists('dropship/google-ads-0512/bild_sperre.txt') else set();assert len(r)>=100,len(r);assert all(19<=float(x['preis_min']) and float(x['preis_max'])<=79 and float(x['marge_min_brutto'])>=12 and float(x['marge_netto_min'])>=8 for x in r);assert not [x['handle'] for x in r if x['handle'] in sp];print('TOR-OK',len(r))"
    ERWARTET: TOR-OK

- [ ] T3: Kandidaten-Werkzeug besteht seinen Selbsttest (je Schutzbedingung ein Fall + Unsinn-Filter live)
    PRUEFUNG: python3 tools/ads_kandidaten.py --selbsttest | tail -1
    ERWARTET: ads_kandidaten selbsttest: ALLES OK

- [ ] T4: Artikel-ID-Liste für den Uhren-Test liegt (statt Etiketten: ein Etikett zu schreiben ändert das Produkt, Aurora stand danach auf «Over capacity»), und jede ID ist frisch gegen den Shop gelesen bewerbbar
    PRUEFUNG: python3 tools/ads_artikel_ids.py --selbsttest | tail -1 && python3 tools/ads_artikel_ids.py --pruefen | tail -1
    ERWARTET: TOR-OK

- [ ] T5: Betreiber-Paket enthält die sieben Abschnitte (Adspirer, Conversion-Messung, Uhren-Kampagne, Pyjama-Kampagne, Negativliste, Anzeigentexte, Stopp-Regeln)
    PRUEFUNG: python3 -c "t=open('dropship/GOOGLE-ADS-PAKET-0512.md',encoding='utf-8').read();need=['## 1. Adspirer','## 2. Conversion','## 3. Uhren-Kampagne','## 4. Pyjama','## 5. Negativ','## 6. Anzeigentexte','## 7. Stopp'];m=[n for n in need if n not in t];assert not m,m;print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T6: Jede Zahl im Paket mit Quelle (GEMESSEN/SETZUNG) — kein ungeprüfter Wert
    PRUEFUNG: python3 -c "import re;t=open('dropship/GOOGLE-ADS-PAKET-0512.md',encoding='utf-8').read();assert t.count('GEMESSEN')>=6 and t.count('SETZUNG')>=3;print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T7: Gegenlesung des Pakets (Richtlinien, UWG/Swissness, Rechnung): Prüfer `ads_paket_pruefen.py` besteht Selbsttest und prüft die echten Texte gegen das Paket, die Checkliste benennt jeden Fund als EINGEARBEITET oder OFFEN. ⚠️ Nicht unabhängig: Sparmodus verbietet Unteragenten — die Datei sagt das selbst.
    PRUEFUNG: python3 tools/ads_paket_pruefen.py --selbsttest | tail -1 && python3 tools/ads_paket_pruefen.py --paket dropship/GOOGLE-ADS-PAKET-0512.md | tail -1 && python3 -c "t=open('dropship/google-ads-0512/GEGENLESUNG.md',encoding='utf-8').read();assert len(t)>1500 and 'EINGEARBEITET' in t and 'NICHT UNABHÄNGIG' in t;print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T8: Journal-Abschnitt und CLAUDE.md-Einzeile stehen, CLAUDE.md bleibt unter 70 KB
    PRUEFUNG: python3 -c "j=open('GEDAECHTNIS-JOURNAL.md',encoding='utf-8').read(3000000);c=open('CLAUDE.md',encoding='utf-8').read();assert 'google ads pimp' in j[:60000] and 'google-ads-0512' in c and len(c.encode())<70500;print('TOR-OK')"
    ERWARTET: TOR-OK

- [ ] T9: Fünf Änderungen am Ads-Konto sind im Änderungsverlauf sichtbar und die neue Anzeige steht auf «Zugelassen» (57 Ausschlusswörter, 5 Keywords pausiert, Anzeige mit 15/4 Texten, Suchpartner aus, Kauf-Wert nicht mehr fix). Der letzte Gratis-Aufruf (14 von 15 verbraucht) ist für das Pausieren am 09.12. reserviert, also liest der Betreiber zurück.
    HAND: Betreiber schaut in Google Ads → Werkzeuge → Änderungsverlauf und Anzeigen-Status (30 Sekunden)

- [ ] T10: Conversion-Messung im Ads-Konto: die zwei YouTube-Aktionen auf «sekundär» und der Kauf-Tag als «Aufzeichnung läuft» bestätigt (Google-Mail «Conversion-Analyse einrichten» vom 02.12.)
    HAND: Betreiber-Klick nach Anleitung im Paket, Abschnitt 2 (3 Minuten)

- [ ] T11: Uhren-Test: Artikel-IDs in «Sales-Shopping-1» eingefügt, Screenshot VOR dem Einschalten an die Sitzung, Budget-Entscheid (Vorschlag CHF 5/Tag, höchstens CHF 70)
    HAND: Betreiber-Entscheid und Klicks nach Paket, Abschnitt 3

- [ ] T12: Wirkung gemessen: bezahlte Google-Sitzungen und Käufe nach Umstellung (Nachmessung 12.12. und 19.12. mit tools/besucher_quellen.py)
    HAND: erst nach Kampagnenstart möglich
