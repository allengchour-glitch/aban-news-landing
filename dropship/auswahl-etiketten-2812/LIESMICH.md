# Fehlende Farb- und Grössenwahl: Etiketten ohne bezahlte KI übersetzen

**Wann:** Die Ampel in `engine_keepalive.sh` zeigt «AUSWAHL-LAUF: ⚠️ … ohne Übersetzungs-KI übersprungen».
Grund ist leeres Guthaben bei den Übersetzungs-KIs. Der nächtliche Lauf auf GitHub (`auswahl-lauf.yml`, Branch `main`) meldet trotzdem «success».
Eine Claude-Sitzung übersetzt die Lieferanten-Etiketten dann selbst. Beide Umbau-Werkzeuge lesen die Übersetzungstabelle zuerst.

## Ablauf (Rohdaten bleiben ausserhalb des Repos, sie enthalten Lieferantenpreise)
1. `export ARBEIT=<Arbeitsordner>`; frischer Export `/tmp/versprechen_export.jsonl` muss da sein.
2. Ernte: `python3 automation/auswahl_nachruesten_ernte.py 0 2` und `… 1 2` im Hintergrund (rund 10 Artikel je Minute, Wiederaufnahme von selbst).
3. `python3 automation/auswahl_etiketten.py offen`, dann `… stapel 130` (130 Artikel je Stapel).
4. Workflow `etiketten-uebersetzen` mit `{"ordner": ARBEIT, "nrs": [1,2,3,4]}`: je Stapel eine Übersetzerin und eine unabhängige Gegenleserin (Regeln: `REGELN.md`).
5. Ergebnis lesen: Markenfälle, Auslassungen, unsichere Werte. Danach `… pruefen N` und `… uebernehmen N [--ohne 3,7] [--marke-ok 24]`.
6. `… messung`, dann Probelauf: `KI=tabelle MESSUNG=$ARBEIT/messung.jsonl MANUELL_TAGE=0 NUR_CACHE=1 CAP=3000 BERICHT=$ARBEIT/bericht.md python3 automation/auswahl_nachruesten.py`.
   Die Pläne lesen. Achten auf «Modell 1, 2, 3» bei Technik, unglaubhafte Längen und Mengen, Titel, die nur einen Wert nennen.
7. Scharf: derselbe Aufruf mit `SCHARF=1 MAX_FEHLER=3`, unter `flock /tmp/lock_auswahl.lock`. Danach drei Artikel im Shop ansehen.

## Was dabei schon schiefging
- «AirPods 1 2» / «AirPods Pro 3» und «MSATA 30/60/120» wurden zu «Modell 1/2/3». Seither gibt es `BEDEUTUNG` in `auswahl_werte.py`: Passform und Kapazität werden nie nummeriert.
- «1x-1M … 12x-1M» (Muster 1 bis 12, je ein Meter) stand als «1 Stück … 12 Stück» für je CHF 21.90 im Shop. Seither hält `mass_unbelegt` an, wenn eine doppelte Länge oder
  Menge weder teurer noch schwerer ist.
- Falsche Einheiten in schon gebauten Auswahlen berichtigt täglich `automation/einheiten_wache.py`, fremde Länderfassungen entfernt `automation/chinesische_fassung.py --scharf`.
