# Tore: «mach du alle aufgaben für mich» (Betreiber 06.12.2026 ~22:30 UTC) — ich_jetzt-Inventar Welle 1

Prüfen: `python3 tools/tore.py dropship/tore/alle-aufgaben-0612.md` (liest die Prüfer-Urteile in dropship/alle-aufgaben-0612/welle1_ergebnis.json und welle2_ergebnis.json; die Hauptsitzung schreibt die Datei nach dem Workflow).
Ein Tor gilt nur, wenn Ausführung «erledigt» UND der unabhängige Prüfer «bestaetigt» sagt.

- [ ] T1: Bank-/Inhaber-Angaben stehen nicht mehr im Arbeitszweig; Entwurfs-PR gegen main liegt vor
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle1_ergebnis.json'))};x=d.get('bankdaten_public_main');print('TOR-OK' if x and x['status']=='erledigt' and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T2: Zehn Preisfehler-Produkte: Varianten über 3× Einkaufspreis gesenkt, Rücklesen gleich, Vorher-Stand gesichert
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle1_ergebnis.json'))};x=d.get('neu_preisfehler_varianten');print('TOR-OK' if x and x['status']=='erledigt' and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T3: Smart-Armband zeigt kein Bild mit Gesundheitsaussage mehr an erster Stelle (oder offen mit Grund)
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle1_ergebnis.json'))};x=d.get('smart_armband_gesundheitsbild');print('TOR-OK' if x and x['status']=='erledigt' and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T4: Datenschutzerklärung: leere Telefonstelle weg, «Belp» gross, Rest des Textes byte-gleich
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle1_ergebnis.json'))};x=d.get('datenschutz_kontaktabsatz');print('TOR-OK' if x and x['status']=='erledigt' and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T5: Erwachsenen-Puppen nicht mehr in Kinder-Zuordnung und Kinder-Kanälen
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle1_ergebnis.json'))};x=d.get('qa_e9_kinderspielzeug_kanaele');print('TOR-OK' if x and x['status']=='erledigt' and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T6: Lieferzeit der Druckware auf allen genannten Seiten ehrlich (7–14 oder 10–20 Werktage) und Wächter ohne neue Funde
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle1_ergebnis.json'))};x=d.get('qa_e6_lieferzeit_druck');print('TOR-OK' if x and x['status']=='erledigt' and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T7: «Ohrclip» in den Titeln korrigiert, wo das Foto etwas anderes zeigt
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle1_ergebnis.json'))};x=d.get('qa_e7_ohrclip_titel');print('TOR-OK' if x and x['status']=='erledigt' and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T8: Sicherungsliste der Erinnerungen liegt vor (TSV ohne Prompt-Text im Repo, Volltext privat) und alle drei Lücken sind belegt
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle1_ergebnis.json'))};x=d.get('reminder_session_bindung');print('TOR-OK' if x and x['status']=='erledigt' and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T9: 13 Bot-Quittungen und überholte Reihen-Aufträge geschlossen («verworfen», nichts gelöscht)
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle1_ergebnis.json'))};x=d.get('bot_quittungen_13_laufend');print('TOR-OK' if x and x['status']=='erledigt' and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T10: Importer überspringen Preisspannen ab 5×, Syntax und Trockenlauf grün, Selbsttest mit Gegenprobe
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle1_ergebnis.json'))};x=d.get('preis_ausreisser_importer_filter');print('TOR-OK' if x and x['status']=='erledigt' and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T11: Google-Ads-Ziel «YouTube channel subscriptions» ist nicht mehr primär, «Kauf» bleibt primär (zurückgelesen)
    PRUEFUNG: python3 -c "import json;x=json.load(open('dropship/alle-aufgaben-0612/eigene_ergebnisse.json')).get('youtube_ziel');print('TOR-OK' if x and x.get('status') in ('erledigt','belegt_abgelehnt') else 'OFFEN '+str(x and x.get('status')))"
    ERWARTET: TOR-OK
- [ ] T12: Zoho sendet als info@luxestyle.ch (Selbstmail an dieselbe Adresse, im Gesendet-Ordner zurückgelesen)
    PRUEFUNG: python3 -c "import json;x=json.load(open('dropship/alle-aufgaben-0612/eigene_ergebnisse.json')).get('zoho_selbsttest');print('TOR-OK' if x and x.get('status') in ('erledigt','belegt_abgelehnt') else 'OFFEN '+str(x and x.get('status')))"
    ERWARTET: TOR-OK
- [ ] T13: Stunden-Routine (Keepalive) ist an oder die Ablehnung ist belegt
    PRUEFUNG: python3 -c "import json;x=json.load(open('dropship/alle-aufgaben-0612/eigene_ergebnisse.json')).get('keepalive');print('TOR-OK' if x and x.get('status') in ('erledigt','belegt_abgelehnt') else 'OFFEN '+str(x and x.get('status')))"
    ERWARTET: TOR-OK
- [ ] T14: Klickliste enthält nur noch Punkte, die wirklich nur der Betreiber tun kann (erledigte Karten entfernt, Seite neu veröffentlicht)
    PRUEFUNG: python3 -c "import json;x=json.load(open('dropship/alle-aufgaben-0612/eigene_ergebnisse.json')).get('klickliste');print('TOR-OK' if x and x.get('status') in ('erledigt','belegt_abgelehnt') else 'OFFEN '+str(x and x.get('status')))"
    ERWARTET: TOR-OK
- [ ] T15: Weitere dünne Kollektionstexte (Batch) ehrlich ergänzt, Wächter ohne neue Funde
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle2_ergebnis.json'))};x=d.get('seo_texte_weitere_duenne_seiten');print('TOR-OK' if x and x['status'] in ('erledigt','nicht_gemacht') and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T16: Menü: grosse Hauptkategorien feiner unterteilt (oder Trockenlauf begründet abgelehnt), Rücklesen ohne verlorene IDs
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle2_ergebnis.json'))};x=d.get('unterkategorien_6_hauptkategorien');print('TOR-OK' if x and x['status'] in ('erledigt','nicht_gemacht') and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T17: Die lastigsten Schreib-Skripte tragen die Eimer-Etikette, Selbsttests grün
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle2_ergebnis.json'))};x=d.get('eimer_schreiber_ohne_etikette');print('TOR-OK' if x and x['status'] in ('erledigt','nicht_gemacht') and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T18: FR-Kollektionstexte in Sie-Form, Übersetzungen nicht veraltet
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle2_ergebnis.json'))};x=d.get('qa_e5_fr_sie_form');print('TOR-OK' if x and x['status'] in ('erledigt','nicht_gemacht') and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T19: Nackenkissen-Bilder mit Heilaussage entfernt (Originale gesichert) oder begründet offen
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle2_ergebnis.json'))};x=d.get('qa_e10_nackenkissen_bilder');print('TOR-OK' if x and x['status'] in ('erledigt','nicht_gemacht') and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T20: Uhren: Material-Faktenzeile aus vorhandenen CJ-Daten nachgetragen (ohne CJ-Aufruf-Mehrverbrauch)
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle2_ergebnis.json'))};x=d.get('uhren_datenblatt_tempo_entscheid');print('TOR-OK' if x and x['status'] in ('erledigt','nicht_gemacht') and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T21: Werbetest A «geschenke-test» als nie gestartet vermerkt (nur Textfeld, Ampel unverändert)
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle2_ergebnis.json'))};x=d.get('werbetest_a_nie_gestartet');print('TOR-OK' if x and x['status'] in ('erledigt','nicht_gemacht') and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T22: Clarity-Befunde 2–4 und Kauf-Strecke-Bilanz nachgeführt
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle2_ergebnis.json'))};x=d.get('clarity_befunde_2_4_offen');print('TOR-OK' if x and x['status'] in ('erledigt','nicht_gemacht') and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T23: Vault-Notizen «Blockiert»: überholte geschlossen, Rest gemessen
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle2_ergebnis.json'))};x=d.get('vault_blockiert_notizen_veraltet');print('TOR-OK' if x and x['status'] in ('erledigt','nicht_gemacht') and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T24: Entscheide der Sauber-Bilanz 22.10.: Stand gemessen und das Sichere erledigt
    PRUEFUNG: python3 -c "import json;d={x['id']:x for x in json.load(open('dropship/alle-aufgaben-0612/welle2_ergebnis.json'))};x=d.get('entscheide_2210_rest_unklar');print('TOR-OK' if x and x['status'] in ('erledigt','nicht_gemacht') and x['urteil']=='bestaetigt' else 'OFFEN '+((x['status']+'/'+x['urteil']) if x else 'kein Ergebnis'))"
    ERWARTET: TOR-OK
- [ ] T25: CLAUDE.md bleibt unter 70'000 Byte
    PRUEFUNG: [ $(wc -c < CLAUDE.md) -lt 70000 ] && echo TOR-OK
    ERWARTET: TOR-OK
- [ ] T26: Alles committet und gepusht (kein verfolgtes Verzeichnis offen, nichts vor origin)
    PRUEFUNG: git fetch -q origin claude/luxestyle-status-tztnn1 && [ -z "$(git status --porcelain | grep -v '^??')" ] && [ -z "$(git log origin/claude/luxestyle-status-tztnn1..HEAD --oneline)" ] && echo TOR-OK
    ERWARTET: TOR-OK
