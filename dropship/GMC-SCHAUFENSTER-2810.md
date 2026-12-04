# Google-Schaufenster: Merchant-Center-Quote einhalten (28.10.2026)

Marken: **GEMESSEN** = hier selbst gemessen (Befehl/Zahl), **QUELLE** = fremde Angabe mit Fundort, **SETZUNG** = gewählte Schwelle, **unbekannt** = nicht gemessen.

## Der Befund

Der Besitzer zeigte am 28.10.2026 das Merchant Center («Products › Needs attention»): **«Shopping ads quota limit reached (outside of CSS program)»** und **«Over capacity for Shopping ads (in CSS program)»**, je 236 000 Produkte (60 %). Betroffene Artikel sind «Limited», laufen also nicht in Shopping-Anzeigen. Für Google Ads hat der Besitzer noch CHF 58 (Angabe des Besitzers).

- QUELLE Google Merchant Center Help «Understanding quotas in Google Merchant Center» (support.google.com/merchants/answer/16564100, abgerufen 28.10.2026): Standardgrenze **150 000 Artikel je Bereich** (Anzeigen in CSS-Ländern, Anzeigen ausserhalb, kostenlose Einträge). Erhöhung nur bei mindestens 80 % Auslastung, unter 20 % abgelehnten/ausstehenden Artikeln, ohne Sperre und bei ausreichender Leistung. Für überzählige Artikel nennt Google: «remove products you no longer intend to sell or advertise» (answer/14968709).
- **Ein Artikel ist eine Variante, nicht ein Produkt.**
- GEMESSEN 28.10.2026 (Bulk-Abfrage, 56 618 aktive Produkte): auf dem Kanal «Google & YouTube» (`gid://shopify/Publication/302872297857`) liegen **54 745 Produkte mit 514 931 Varianten**, also das 3,4-fache der Grenze. 20 433 davon tragen `mm-google-shopping.excluded_destination = ["Shopping_ads"]` (207 114 Varianten); 778 sind Fortura/CH-Lager. Die nächtlichen Auswahl-Läufe fügen laufend Varianten hinzu.
- unbekannt: wie genau das Merchant Center zählt (der Bildschirm nennt 236 000 = 60,1 %, das ergibt rund 393 000 Artikel, die Shopify-Lesung 514 931 Varianten). Ob die Google-App das Ausschlussfeld beachtet, ist unbelegt. Die Regel unten hängt von beidem nicht ab: sie nimmt Produkte vom Kanal.

## Die Lösung: ein Schaufenster unter der Grenze

`automation/gmc_schaufenster.mjs` (Logik und Begründung: `automation/lib/gmc_schaufenster.mjs`, 159 Tests der Regel, 44 des Ablaufs mit Attrappen-Shop, der nur liefert, was die Abfragen des Werkzeugs verlangen) hält die Zahl der Varianten auf dem Kanal unter einem **Budget von 78 000** (SETZUNG seit 16.11.2026, vorher 90 000; Grenze 150 000, der Rest ist Platz für das Wachstum der Auswahl-Läufe bis zum nächsten Lauf; Abschnitt «Nachbesserung 16.11.2026»).

| Stufe | Wer | Regel |
|---|---|---|
| nie | Sperrtag (`lib/kanal_sperren.mjs`), keine Google-Kategorie, `cj-ausgelistet`, `bild-zu-klein`, offene Prüf-Tags (`PRUEF_TAGS`: `stecker-unklar`, `versand-pruefen`, `lieferumfang-unklar` …), schwach bewertet (höchstens 3,8 Sterne bei mindestens 3 Stimmen, wie `rating_guard.mjs`), Lizenzname im Titel (`LIZENZ` aus `gmc_feed_item.mjs`, wie im Feed, dazu `LIZENZ_PLUS`: Pikachu, Garfield, Pingu, Wednesday, Morticia, Patrick Star, Zelda), Variantenzahl unbekannt | gilt vor allem anderen, auch vor Fortura und «bewährt» |
| 1 | Fortura/CH-Lager (Tags `fortura`, `ch-lager`) | immer, auch mit Ausschlussfeld (aber nie gegen eine «nie»-Zeile: GEMESSEN 52 Fortura-Produkte gehen, 41 davon wegen `bild-zu-klein`; die Bilder zu ersetzen holt sie über `aufnehmen` zurück) |
| 0 | **bewährt**: in einer bezahlten, nicht stornierten/erstatteten Bestellung, oder mindestens 4 Sterne bei mindestens 3 Bewertungen (`reviews.rating`/`rating_count`) | immer, auch mit Ausschlussfeld, ohne Kategorie-Deckel |
| 0 | **Nachfrage/Anlass** (seit 04.12.2026): eines der Tags `nachfrage-liebling` (Warenkorb/Kasse) oder `google-behalten` (Google-Besuch, Anlass) | immer, auch mit Ausschlussfeld, ohne Kategorie-Deckel; allein über diese Tags höchstens 8 000 Varianten; jede «nie»-Zeile schlägt auch sie |
| 2 | Marge A oder B (Tags `mengenrabatt-a`/`-b`) | immer, ausser mit Ausschlussfeld |
| 3 | der Rest ohne Ausschlussfeld | bis das Budget voll ist; wenige Varianten zuerst; je Google-Kategorie (zwei Ebenen) höchstens 15 % des Budgets |

**Warum Stufe 0 (Prüfer «Auswahl», 28.10., von einem zweiten Prüfer nachgestellt):** ohne sie wären 7 von 14 verkauften Produkten auf Google (Hängematte, Midikleid, Blumenkleid, Leinen-Set, Gemüseschneider, LED-Wasserwellen-Leuchte, Jeanskleid) und 971 von 1 993 mit mindestens 4 Sternen abgewählt worden, zu 904 allein wegen des Ausschlussfelds (die Regel verlangt zusätzlich mindestens 3 Stimmen: GEMESSEN 1 425 Produkte auf Google, davon 643 mit Ausschlussfeld). Ob der Kanal diese Verkäufe gebracht hat, ist nicht belegt (Herkunft laut Shopify: Google-Suche, direkt, ChatGPT); Stufe 0 ist ein Qualitäts- und Nachfragehinweis, kein Umsatzbeleg. **Die Bewertungen sind importierte CJ-Käuferbewertungen** (GEMESSEN: bei allen 7 778 sichtbaren Bewertungen `verified_buyer:false`, 99 % der Stufe-0-Produkte zählen nur über sie, nicht über Bestellungen); `reviews.rating`/`rating_count` und das Widget-Metafeld stammen vom selben Programm und stimmen in 100 % überein (2 076 von 2 076), sind also keine unabhängige Bestätigung. Bestellungen mit Teilerstattung zählen mit allen Positionen. Die Bestellungen liest das Werkzeug selbst (`orders`, nur lesen) und vergleicht die gelesene Zahl mit `ordersCount`: stimmt sie nicht (Shopify liefert ältere Bestellungen als 60 Tage nur mit dem Recht `read_all_orders`), bricht ein Schreiblauf ab. GEMESSEN 28.10.: 29 von 29 Bestellungen gelesen, 18 bezahlte Produkte, 14 davon auf Google (die anderen vier waren nie dort), 0 im Abwahl-Plan.

**Bewusst NICHT gesperrt:** `auto-entwurf-0926` (die Charge vom 26.09. ist die einzige Entwurfs-Familie ohne harten Grund, 30 aktive Produkte, mehrere verkauft). Ein Prüfer hatte es vorgeschlagen; am Plan nachgemessen (3 verkaufte Produkte wären gegangen) und verworfen.

GEMESSEN im Trockenlauf gegen den echten Shop (nur lesen, 28.10.2026, 56 618 aktive Produkte, 29 Bestellungen, Bewertungsfelder bei 2 076 Produkten): **27 931 Produkte gehen vom Kanal** (Ausschlussfeld 19 689, Kategorie-Deckel 7 934, Lieferbarkeit/Bild 100, Prüf-Tag 80, ohne Google-Kategorie 43, schwach bewertet 38, Sperrtag 31, Lizenzname 16); im Schaufenster bleiben Stufe 0: 1 438 Produkte / 12 231 Varianten, Stufe 1: 769 / 809, Stufe 2: 2 054 / 7 029, Stufe 3: 22 634 / 64 011. Die Varianten auf Google sinken von **514 931 auf 83 897** (Budget 90 000, Quote 150 000). Der Deckel je Google-Kategorie (15 % des Budgets = 13 500 Varianten) greift bei Schuhen, Kleidung und Schmuck; die Mode im Schaufenster sinkt dadurch von rund 34 % auf rund 18–22 % der Google-Produkte (Prüfer «Auswahl»: der Hauptteil kommt vom Budget, nicht vom Deckel). 6 087 Varianten Budget bleiben als Polster frei (Prüfer «daten»: 647 Produkte mit 7 173 Varianten, die man behalten würde, etwa Weihnachtsware, gehen durch den Deckel; Option des Besitzers: Budget auf rund 95 000 oder Deckel getrennt je Mode-Kategorie).

Gegenprobe «bestellt»: 0 der 18 bezahlten Produkte stehen im Abwahl-Plan (14 liegen auf Google und bleiben, 4 waren nie dort).

## Ablauf und Sicherheit

1. `node automation/gmc_schaufenster.mjs` (Vorgabe `PHASE=plan`, nur lesen): Zahlen, Gründe, Beispiele auf beiden Seiten, Plan nach `/tmp/gmc_schaufenster_plan.json`.
2. `LIVE=1 PHASE=abwaehlen [ONLY=handle,handle] [MAX=n|alle]`: `publishableUnpublish`, 10 je Anfrage. Nur mit der Freigabedatei `dropship/GMC-SCHAUFENSTER-FREI.txt` (löschen = Stopp). Das Manifest `dropship/gmc_schaufenster_manifest.jsonl` bekommt vor jedem Aufruf eine Zeile `ab-versucht` (ein Absturz verliert nichts); ein Produkt gilt erst nach frischem Rücklesen als abgewählt.
3. `PHASE=pruefen`: liest frisch und vergleicht mit Manifest und Plan (Exit 3 bei Abweichung).
4. **Rücknahme:** `LIVE=1 PHASE=aufnehmen` stellt zurück, was das Werkzeug abgewählt hat und was wieder passt (nie ein Produkt ohne Manifest-Eintrag, nie eines mit Sperrtag). `LIVE=1 PHASE=zuruecksetzen` ist die volle Rücknahme: alles zurück, was das Werkzeug abgewählt hat (ausser Sperrtag), auch Produkte mit Ausschlussfeld oder ausserhalb des Budgets.
5. Ein Plan mit Fehlern (unter 1 000 Zeilen, unter 500 Schaufenster-Produkten, über 140 000 Varianten danach, über 2 % unklare Zeilen, über 70 % abzuwählen, über 5 % ohne Google-Kategorie) schreibt nichts. Drosselung wird nie umgangen (Exit 4, der nächste Lauf macht idempotent weiter).
6. Der Publish-Guard (`INCLUDE_GOOGLE` aus) und `kanal_sperren.mjs` ziehen Google nicht nach, abgewählte Produkte kommen also nicht von selbst zurück.

## Wiederholung als Workflow (`.github/workflows/gmc-schaufenster.yml`)

- **Täglich 04:41 UTC, nur lesen:** ohne Dauerfreigabe prüft der Zeitplan (`PHASE=pruefen`) und schreibt nichts. Zeigt Google wieder Produkte ausserhalb des Schaufensters, endet der Job mit Exit 5 (rot) und sagt es in der Zusammenfassung.
- **Schreiben im Zeitplan nur mit einer zweiten Datei:** `dropship/GMC-SCHAUFENSTER-TAEGLICH-FREI.txt` (Dauerfreigabe des Besitzers, löschen = Stopp) UND `GMC-SCHAUFENSTER-FREI.txt`. Die Freigabe vom 28.10.2026 («aber zuerst merchant fix») galt dem einmaligen Lauf. **Die Dauerfreigabe gibt es seit dem 28.10.2026 (Besitzer: «dauerfreigabe ja»), die Datei wurde nach dem geprüften vollen Lauf angelegt.** Der Zeitplan wählt dann jede Nacht nur ab (`abwaehlen`, `MAX=alle`) und nimmt nie zurück; wer ein abgewähltes Produkt zurückhaben will, nimmt es von Hand mit `aufnehmen`/`zuruecksetzen` auf. Stopp = die Datei löschen und einen laufenden Lauf in Actions abbrechen.
- **Von Hand** (Actions → «Google-Schaufenster», `workflow_dispatch`): `plan`, `pruefen` ohne Freigabe; `abwaehlen`, `aufnehmen`, `zuruecksetzen` nur mit `GMC-SCHAUFENSTER-FREI.txt`. Nach jedem schreibenden Lauf liest der Workflow 2 Minuten später frisch nach (die Anzeige hinkt rund eine Minute hinterher) und legt das Manifest mit Union-Merge zurück ins Repo.
- Test: `automation/gmc_schaufenster_workflow_test.mjs` (45 Prüfungen: führt den Modus-Schritt in bash gegen Attrappen-Dateien aus und den Schritt «Manifest committen» in einem Wegwerf-Repo mit lokalem Origin; Mutationsprobe 12 von 12 plus 6 von 6 erkannt).
- **Zweitmeinung Codex (GPT-6.1 Sol, 28.10.2026, 3 Dateien), 2 Funde, beide am echten Code nachgestellt und behoben:** (1) `git add` mit der Fehlerliste, die es nach einem fehlerfreien Lauf nicht gibt, brach mit Exit 128 ab und das Manifest blieb ohne Commit (jetzt wird nur hinzugefügt, was da ist); (2) die Freigabedatei wurde nur beim Start geprüft, «löschen = Stopp» galt nicht mitten im Lauf (jetzt vor jedem Stück, Exit 4; Test «Freigabe nach dem ersten Stück gelöscht», Lauf-Test 47 Prüfungen). Auf GitHub Actions sieht ein Lauf nur seine Kopie der Datei: dort stoppt «Run abbrechen».

## Offen / Entscheide

- **Wirkung im Merchant Center** ist von hier nicht messbar (kein Zugang): nach dem Lauf braucht Google Stunden bis Tage. Der Besitzer schickt dann den Screenshot «Needs attention» und «All products» (Zahl der Artikel).
- **Wiederholung:** die Auswahl-Läufe fügen Varianten hinzu (rund 9 500 je Nacht bei Volllast, QUELLE CLAUDE.md 26.10.). Ein Prüfer rechnete: ohne Wiederholung ist die Quote nach etwa 12–13 Tagen wieder erreicht; mit einem Lauf nach 7 Tagen bleiben rund 29 000 Varianten Reserve (Gegenrechnung des zweiten Prüfers). Mindestens wöchentlich `PHASE=plan`, dann `abwaehlen`/`aufnehmen`, besser täglich nach dem Auswahl-Lauf (21:50 UTC; der Plan allein kostet eine Minute und schreibt nichts). Noch kein Workflow. Neue Produkte landen trotz `autoPublish=false` weiter auf dem Kanal (GEMESSEN: 820 von 824 seit 20.10.); wer sie dorthin legt, ist unbekannt.
- **Anzeigen mit CHF 58:** erst nach dem Lauf und nach einer Messung im Merchant Center sinnvoll (Standard-Shopping-Kampagne auf Stufe 1 und 2). Ein Label (`custom_label_0`) für die Stufen ist ein möglicher Folgeschritt; ob die Google-App das Metafeld liest, ist unbelegt.
- Das Ausschlussfeld: **wer es schreibt, ist unbekannt** (Oktober-Produkte tragen es nachträglich, in Schüben von Sekunden, Stunden nach der Anlage). Gemessen am Preis: bei neuen Produkten tragen es alle mit Mindestpreis bis CHF 18.90 und keines ab CHF 19.90, also eine Preisregel eines Stapels ausserhalb des Repos. Es schliesst laut Google nur Shopping-Anzeigen aus (QUELLE support.google.com/merchants/answer/6324486); `Free_listings` ist ein eigener Wert, der hier nicht gesetzt ist. Dieses Werkzeug behandelt es trotzdem als «weg vom Kanal» (spart Platz für Produkte, die Anzeigen bekommen können). **Entscheid des Besitzers, Standard «bleibt so»:** 4 424 günstige Marge-A/B-Produkte (14 035 Varianten) tragen das Feld und gehen mit; sie in den kostenlosen Einträgen zu halten würde Stufe 3 um rund 5 700 Varianten verdrängen. Der Lauf ist über das Manifest umkehrbar.
- **Offen (klein):** `social-pause-halloween` (31 Produkte) gilt hier als Sperrtag und geht vom Kanal; `aufnehmen` holt sie nach Halloween zurück, sobald das Tag entfernt ist. Das Werkzeug liest nur Titel, keine Beschreibungen (3 weitere echte Lizenz-Treffer stehen nur im Beschreibungstext, zum Beispiel `roll-leine-fur-hunde-021568`). Die Feed-Regel `RISIKO` (baby/kinder/schwimmring …) gilt hier nicht: 495 Produkte, «kinder» ist sehr breit; Entscheid des Besitzers, ob der Kanal sie übernehmen soll. Ob Fortura-Plüschtiere mit Figurenlizenz verkauft werden dürfen, ist unbekannt; sie gehen vorsichtshalber vom Kanal. Tags ohne bekannte Wirkung (`gfeed-nachpruefen-2909`, `hype-bild-schwach`) sperren nichts. Zwei Holster-Produkte und zwei Signal-Detektoren ohne Policy-Tag bleiben (unbekannt, ob Google sie beanstandet).

## Test an fünf Produkten (28.10.2026, 19:26 UTC, LIVE)

`ONLY=` fünf Handles, je ein Grund: `induktionsheizspulen-zubehor-fur-handgerate-604300` (Ausschlussfeld), `minions-hd-uberwachungskamera-mit-nachtsicht-436288` (Lizenzname), `multifunktionaler-manueller-massageroller-851904` (schwach bewertet), `wickelunterlage-aus-baumwolle-609500` (keine Google-Kategorie), `jumpsuit-mit-blazer-kragen-damen-chic-uni-sommer-2026` (Kategorie-Deckel, 8 Varianten).
- Die App (Client-Credentials) darf den Kanal «Google & YouTube» verlassen und wieder betreten: 5 von 5 `publishableUnpublish` ohne `userErrors`; `zuruecksetzen` für `induktionsheizspulen-…` brachte das Produkt zurück (`publishedOnPublication` true, ACTIVE, weiter 7 Kanäle). GEMESSEN. (Antwort der Prüfer-Frage «darf die App das?»)
- **Frisch lesen hinkt hinterher:** `PHASE=pruefen` direkt danach meldete 514 925 Varianten und «1 Produkt noch auf Google» (das mit 8 Varianten); etwa eine Minute später 514 917 = 514 931 − 14 und 0 Defekte. Ein «Defekt» direkt nach einem Lauf ist darum erst nach ein bis zwei Minuten und einer zweiten Prüfung ein Befund.
- Die Produktseiten im Onlineshop liefern weiter HTTP 200 (4 von 4 abgewählten geprüft); die Mutation berührt nur den einen Kanal.
- Stand danach: vier Produkte (alle ausser `induktionsheizspulen-…`) sind vom Kanal, das Manifest `dropship/gmc_schaufenster_manifest.jsonl` hat 6 Zeilen (5 × `ab-versucht`, 1 × `auf`). Rückgängig: `LIVE=1 PHASE=zuruecksetzen`.
- Der volle Lauf wurde in diesem Stand vom Berechtigungssystem der Sitzung blockiert und nicht umgangen; der Besitzer gab ihn danach frei (Abschnitt unten).

## Voller Lauf (28.10.2026, LIVE)

- **Verlauf:** Start rund 19:36 UTC; um 20:26 UTC stürzte der Lauf bei 10 028 abgewählten Produkten mit `ENOSPC` ab (Platte durch Git-Reste und Prüf-Kopien voll). Das Manifest war heil (nur ein 20-Byte-Fragment am Ende, dessen Stück nie gesendet wurde, wurde entfernt). Neustart 20:30 UTC, dieselbe Freigabedatei: Varianten auf Google beim Neustart 331 467 (vorher 514 918), geplantes Ziel 83 981. Der zweite Lauf schrieb **17 907 Produkte in 5 048 s, Fehler 0, Exit 0** (Ende rund 21:54 UTC). Gründe laut Plan: `ausschluss-shopping-ads` 13 915, `kategorie-deckel` 3 718, `nicht-lieferbar-oder-bild` 99, `pruef-tag` 56, `keine-google-kategorie` 42, `schwach-bewertet` 37, `sperrtag` 26, `lizenz-titel` 14.
- **Prüfung** (`PHASE=pruefen`, 21:55 und 21:56 UTC, zweimal im Abstand einer Minute): **Varianten auf Google 84 027 (Quote 150 000), Manifest 27 931 Produkte, davon noch auf Google 0 (Defekt), nicht mehr aktiv/gelesen 0, auf Google aber nicht im Schaufenster 0**, beide Male Exit 0. Das sind 46 Varianten mehr als der Plan beim Neustart (83 981); die Ursache ist nicht untersucht (neue Varianten seit der Planung sind möglich, unbekannt).
- **Manifest** `dropship/gmc_schaufenster_manifest.jsonl`: 27 935 Zeilen (27 934 × `ab-versucht`, 1 × `auf` aus dem Test), 27 931 verschiedene Produkte, jede Zeile gültiges JSON, die sechs Zeilen aus dem Test von vorher sind enthalten. Die drei Zeilen mehr als Produkte (GEMESSEN an den Zeilen): ein Test-Produkt (`15449130926465`: abgewählt, zurückgeholt, im vollen Lauf erneut abgewählt) und zwei Produkte (`15522215592321`, `15522215625089`), deren Stück beim Absturz offen war und nach dem Neustart erneut versucht wurde; das Werkzeug zählt je Produkt.
- **Noch nicht gemessen:** die Wirkung im Merchant Center. Google verarbeitet Stunden bis Tage; der Besitzer schickt dann die Ansichten «Needs attention» und «All products».
- **Hinweis zu «Personalized advertising: personal hardships» (200 Produkte, Merchant-Center-CSV vom 28.10.):** die Datei nennt als betroffene Ziele nur dynamisches Remarketing; Shopping-Anzeigen und kostenlose Einträge sind laut Datei nicht betroffen. Hier wird deshalb nichts geändert (Empfehlung; Entscheid des Besitzers).

## Nachbesserung 16.11.2026 (M08 der Merchant-Messung vom 15.11.)

Zwei unabhängige Gegenprüfer lasen die Merchant-Massnahme M08 (Rohtext im Workflow-Journal `wf_e0e3e700-d63`). Umgesetzt:

- **Budget an einer Stelle.** Bis 15.11. setzte nur der Workflow-Schritt «Schaufenster» `BUDGET=78000` (seit 08.11. wegen 3 838 Varianten «Over capacity for Shopping ads (CSS)» bei 89 575 auf Google). Die Nachprüfung und jeder lokale Lauf rechneten mit der Vorgabe 90 000 des Codes: die Nachprüfung vom 15.11. nannte «AUFNEHMEN 1 410», und ein lokales `PHASE=aufnehmen` hätte diese Produkte zurückgeholt. Jetzt steht 78 000 nur in `automation/lib/gmc_schaufenster.mjs` (`BUDGET_VARIANTEN`). Der Workflow setzt kein Budget mehr, ein Test erzwingt das. Zurück auf 90 000: nur dort ändern.
- **Ins Budget zählt nur Erreichbares.** Ein Produkt, das nicht auf Google liegt und nie von hier abgewählt wurde, kommt nie dazu. Es belegte trotzdem Platz im Schaufenster. Gegenprüfer: 86 Produkte mit 175 Varianten. Jetzt zählen nur Produkte auf Google, Produkte mit unklarem Kanalstatus (vorsichtshalber) und Produkte aus dem Manifest. Der Bericht nennt den Rest als Zeile «ausserhalb».
- **Schranke für das Zurücklegen.** `zuruecksetzen` umgeht den Plan. Ein Handstart hätte am 15.11. alle 31 191 Manifest-Produkte zurückgelegt; am 28.10. gingen 27 931 Produkte mit rund 430 000 Varianten. Jetzt brechen `aufnehmen` und `zuruecksetzen` mit Exit 2 ab, wenn danach mehr als 140 000 Varianten auf Google lägen (`HARTE_GRENZE`). Dabei zählen auch Zeilen mit unklarem Kanalstatus mit. Der Trockenlauf meldet den Abbruch ebenso. Für `abwaehlen` gilt die Schranke nie: es nimmt nur weg und muss gerade dann laufen, wenn zu viel auf Google liegt.
- **Eine volle Rücknahme ist damit nicht mehr möglich** (GEMESSEN 16.11. im Trockenlauf: 31 086 Produkte, «danach 586 264 Varianten», Exit 2). Zurücklegen geht höchstens bis zur Grenze, mit `ONLY=` oder `MAX=` (im Workflow: Eingabe `max`). `MAX=` wählt in der Reihenfolge des Katalogs, nicht nach Stufe.
  - Vorher `dropship/GMC-SCHAUFENSTER-TAEGLICH-FREI.txt` löschen, sonst wählt der nächste Zeitplanlauf die Produkte wieder ab. Nicht `GMC-SCHAUFENSTER-FREI.txt` löschen: ohne diese Datei schreibt auch die Rücknahme nicht.
  - Liegt schon mehr als das Budget auf Google, rät die Meldung «zuerst abwaehlen».
  - Mehr zurücklegen geht nur mit dem Entscheid, `HARTE_GRENZE` anzuheben; bei mehr als 150 000 Varianten auf Google greift die Quote des Merchant Centers.
- **Nie zurück:** Produkte mit Sperrtag und neu auch mit Negativ-Tag. Das sind von CJ ausgelistete Produkte, solche mit zu kleinem Bild und solche, deren Bild Google abgelehnt hat (`google-bild-abgelehnt`, seit 08.11.). Das betrifft am 16.11. 105 Manifest-Produkte.
- **Kanalstatus falsch gelesen:** Liest `aufnehmen` weniger als 500 Produkte auf Google (zum Beispiel nach einer geänderten Kanal-ID), bricht es ab. Ein Gegenprüfer stellte nach: mit allem auf «nicht auf Google» kämen sonst 4 671 Produkte zurück. Für `zuruecksetzen` gilt diese Sperre nicht, damit nach einem Unfall alles zurückgelegt werden kann; die Grenze gilt dort weiter.
- **Nachprüfung im Workflow:** Sie rechnet jetzt mit demselben Budget wie der Lauf. Liegt dazwischen ein neues Produkt auf Google, endet sie mit Exit 5 («noch etwas abzuwählen»). Das gibt seit 16.11. nur eine Warnung, kein roter Job; der nächste Lauf wählt das Produkt ab. Exit 3 bleibt rot: dann liegt ein abgewähltes Produkt noch auf Google.
- **Bericht:** Die Zeile «Varianten auf Google» zeigt beide Werte: mit Aufnahmen und nur mit Abwahl (so endet der Zeitplan). «zulässig» zählt nur Erreichbares. Fehlt die Manifest-Datei, warnt der Lauf.

Bewusst **nicht** umgesetzt: ausverkaufte Produkte vom Kanal nehmen (Vorschlag (b) der Messung). Gründe der Gegenprüfer:
- Die Wirkung ist klein: 112 Produkte mit 114 Varianten, 0,15 % des Budgets.
- Google zeigt diese Artikel heute ehrlich als «nicht lieferbar»; das ist keine Ablehnung.
- Ohne täglichen Rückweg blieben wieder aufgefüllte Fortura-Kostüme in der Fasnacht vom Kanal weg.
- Die Sperrseiten (Magnet, Bügeltransfer) sind am 11.11. bewusst «nicht kaufbar» statt «abgewählt».
- Die Lieferbarkeit wäre nur je Variante lesbar; eine Abkürzung über `totalInventory` trifft 79 kaufbare CJ-Produkte zu viel (GEMESSEN vom Gegenprüfer).
- Der Fortura-Bestand im Shop wird seit 10.11. nicht täglich geschrieben.

Neu prüfen erst, wenn der Fortura-Bestand täglich geschrieben wird und der Zeitplan auch `aufnehmen` fährt.

**GEMESSEN 16.11. 01:55 UTC** (nur lesend, derselbe Katalogstand für beide Fassungen: 56 495 aktive Produkte, 23 385 auf Google, 77 792 Varianten):

| | Abwählen | Aufnehmen | Varianten nach dem Lauf |
|---|---|---|---|
| alter Code mit `BUDGET=78000` | 1 | 6 | 77 820 |
| neuer Code | 0 | 28 | 78 000 |

Die alte Fassung hielt 175 Varianten im Fenster frei, die nie auf Google kommen konnten. Ausserhalb liegen 1 885 Produkte mit 5 086 Varianten.

Die 28 Rückkehrer stehen am Rand des Budgets. Ein neues kleines Produkt kann sie beim nächsten `abwaehlen` wieder hinausschieben; Gegenprüfer: die Liste wanderte vom 11.11. bis 15.11. zwischen 6 und 11 Produkten. Der Zeitplan fährt weiter nur `abwaehlen`. Zurück kommen sie nur mit einem Handstart `aufnehmen`, vorher `plan`.

Ein Rest bleibt im Zeitplan frei: Manifest-Produkte im Fenster belegen Budget, kommen ohne `aufnehmen` aber nie zurück. Heute sind es 28 Produkte mit 208 Varianten, darum endet der Zeitplan bei 77 792 statt 78 000. Ein Gegenprüfer stellte nach: bei 200 neuen Produkten bleiben rund 48 Varianten frei. Das ist bewusst so. Eine Regel je Phase würde Lauf und Nachprüfung verschieden rechnen lassen, und ein tägliches `aufnehmen` liesse Produkte an der Grenze täglich kommen und gehen.

Zwei unabhängige Prüfer lasen die erste Fassung (Linsen Korrektheit und Sicherheit, Workflow `wf_33c18dff-95f`). Kein Blocker. Sie fanden zwei wichtige und acht kleine Funde, alle oben eingearbeitet. Der wichtigste: die Tests sicherten nicht, für welche Phasen die Schranke gilt; zwei absichtliche Fehler überlebten. Dafür gibt es jetzt die Lauf-Tests 22 und 23.

Tests:
- Regel 169 Prüfungen (vorher 161).
- Ablauf 62 (vorher 47).
- Workflow 51 (vorher 45), mit einem echten Lauf des Schritts «Nachprüfen» für die Exits 0, 3 und 5.
- Mutationsprobe: 30 von 30 absichtlichen Fehlern erkannt, 0 überlebt (zwei Muster nach der letzten Änderung erneuert und einzeln nachgefahren).

**LIVE 16.11.2026 (nach dem Merge von PR #3173):** Handstart `plan` um 02:33 UTC: Exit 0, 0 Abwahlen, 28 Aufnahmen. Handstart `aufnehmen` um 02:36 UTC: «AUFNEHMEN: 28 von 28», «danach höchstens 78000 (jetzt 77792, unklar 0, dazu 208)», «erfolgreich 28, Fehler 0, 9 s». Die Nachprüfung zwei Minuten später: 78 000 Varianten auf Google, Defekt 0, auf Google ausserhalb des Schaufensters 0, Exit 0. Das Manifest liegt auf `main` (`1f0be3111f`, 28 Zeilen «auf»), und seine Produkte sind von 31 280 auf 31 252 gesunken. 55 Manifest-Produkte sind nicht mehr aktiv; sie werden nicht angefasst.

## Stufe «Nachfrage/Anlass» (04.12.2026)

Marken wie oben. **GEMESSEN 04.12.2026** (Katalog 57 749 aktive Produkte frisch gelesen, das Manifest von `main`, `PHASE=plan`, nichts geschrieben).

**Befund.** Die Rangfolge kannte weder Besuche noch Anlässe. Die Nachfrage-Wache (`google_nachfrage_wache.py`, ShopifyQL, nur Menschen, 120 Tage) zählte 221 Produkte mit Besuchern aus Google (Gratis-Einträge oder Suche); 202 davon sind aktiv, **109 liegen auf dem Kanal (445 Varianten), 93 nicht mehr (1 548 Varianten)**. Von den 16 meistbesuchten Produkt-Landeseiten (30 Tage, alle Quellen) lagen 6 auf Google, bei der Kollektion «Weihnachtspyjamas für die ganze Familie» 1 von 30 Produkten. Dazu 16 aktive Produkte mit Warenkorb- oder Kassen-Sitzungen (Tag `nachfrage-liebling`, `automation/nachfrage_liebling.py`), 8 davon nicht schon über Bestellung oder Bewertung geschützt (59 Varianten); der Entscheid «nachfrage-liebling als Stufe 0 ins Schaufenster» stand seit dem 27.11.2026 offen. Das LED-Wasserwellen-Licht (verkauft, Liebling) liegt NICHT wegen der Rangfolge draussen, sondern wegen des Tags `google-bild-abgelehnt`: eine «nie»-Zeile, die auch die neue Stufe nicht überstimmt.

**Regel.** Stufe 0 gilt zusätzlich für Produkte, die eines der Tags `NACHFRAGE_TAGS` tragen (`lib/gmc_schaufenster.mjs`):
- `nachfrage-liebling`: Warenkorb- oder Kassen-Sitzungen in 90 Tagen; setzt und entfernt `nachfrage_liebling.py` (läuft täglich im Aufseher).
- `google-behalten`: Google brachte Besucher (120 Tage) oder ein Anlass-Fenster läuft (zum Beispiel Valentinstag). Den Schreiber `google_behalten.py` und sein Tag-Schema («gb-…»-Begründungstags) pflegt der Betreiber-Zweig; ein Mensch darf das Tag auch von Hand setzen. Nur genau diese Schreibweise zählt.
- Die Reihenfolge in `stufe()` ist Absicht: erst alle «nie»-Gründe (Sperrtag, keine Kategorie, Negativ-Tag, Prüf-Tag, schwach bewertet, Lizenzname), dann Fortura/CH-Lager, dann bewährt, dann die Nachfrage-Tags, dann das Ausschlussfeld. Ein Nachfrage-Tag öffnet also nie, was eine «nie»-Zeile sperrt; Fortura und bewährt behalten ihre eigene Stufe (und zählen nicht gegen die Obergrenze).
- **Obergrenze 8 000 Varianten** (`NACHFRAGE_MAX_VARIANTEN`, rund 10 % des Budgets), gezählt nur für Produkte, die allein über ein Nachfrage-Tag in Stufe 0 kommen, in der Reihenfolge «wenige Varianten zuerst, dann Handle». Warum: die Stufen 0 bis 2 sind immer drin, ein Schreiber, der zu viel markiert, könnte das Budget sonst leeren. Was darüber liegt, gilt als trüge es das Tag nicht (mit Ausschlussfeld geht es vom Kanal, ohne fällt es in Stufe 2 oder 3 zurück); `plan` nennt es als `HINWEIS nachfrage-obergrenze` (kein Fehler, der Lauf geht weiter). Der heutige Bedarf: 1 830 Varianten.
- Unverändert: Budget 78 000, Deckel je Kategorie, `HARTE_GRENZE`, die Schranke für das Zurücklegen, der Zeitplan (nur `abwaehlen`), der Workflow. Neu im Bericht: «davon Nachfrage/Anlass» in der Zeile «im Schaufenster» und bei «AUFNEHMEN», dazu Beispiele und der Hinweis.

**Wirkung im Trockenlauf** (Google-Tags emuliert: alle 221 Handles mit Google-Besuch tragen `google-behalten`; `nachfrage-liebling` wie heute gesetzt):

| | main | mit der Stufe |
|---|---:|---:|
| Stufe 0 (Produkte / Varianten) | 1 449 / 12 469 | 1 638 / 14 299 |
| davon Nachfrage/Anlass | 0 | 189 / 1 830 |
| Stufe 2 | 2 056 / 10 626 | 2 035 / 10 546 |
| Stufe 3 | 19 237 / 54 282 | 18 929 / 52 532 |
| Varianten im Schaufenster | 78 000 | 78 000 |
| ABWÄHLEN (Zeitplan) | 63 | 259 (Deckel 127, Budget 89, Ausschlussfeld 43) |
| AUFNEHMEN (Handstart) | 196 | 252, davon 94 Nachfrage |

Nur mit den schon gesetzten `nachfrage-liebling`-Tags (16 aktive, 8 davon neu geschützt): 59 Varianten, AUFNEHMEN 194 statt 196 (die übrigen Lieblinge liegen schon auf Google oder passen auch ohne Tag). **Was das heisst:** die Stufe nimmt die Plätze vom Rand der Stufe 3 (196 zusätzlich abzuwählende Produkte mit zusammen 1 277 Varianten, im Schnitt 6,5; 127 davon Kleidung, wo der Kategorie-Deckel greift, 16 Schuhe; keines davon hat einen Nachfragebeleg) und gibt sie 94 Produkten zurück, bei denen Google nachweislich Besucher brachte; 109 weitere, die schon auf Google liegen, sind künftig vor dem nächtlichen Abwählen geschützt. **Belegt ist der Besuch, nicht der Kauf:** Google-Suche brachte 5 Käufe in 337 Sitzungen (30 Tage); ob die zurückgeholten Produkte kaufen, zeigt erst die Nachmessung (Erinnerung 17.12.).

**Inkraftsetzen** (Trockenlauf zuerst, nie blind):
1. PR mergen (Betreiber). Bis dahin sind die Tags wirkungslos.
2. Der Schreiber setzt `google-behalten` (Betreiber-Zweig, täglich im Aufseher).
3. Actions «Google-Schaufenster» von Hand, möglichst VOR dem ersten Zeitplanlauf nach dem Merge (04:41 UTC; sonst wählt er erst ab, was Platz machen muss, und die Rückkehr folgt am Tag danach): `plan` (Zahlen lesen: «davon Nachfrage/Anlass», ABWÄHLEN, AUFNEHMEN, kein `HINWEIS nachfrage-obergrenze`), dann `aufnehmen` mit Höchstzahl «alle» (legt nur zurück, was das Schaufenster selbst abgewählt hat; Freigabe `GMC-SCHAUFENSTER-FREI.txt`), nach zwei Minuten die automatische Nachprüfung.
4. Der Zeitplan wählt ab jetzt die Stufe-3-Ränder ab, die für die Nachfrage-Produkte Platz machen müssen (erste Nacht: rund 200 Produkte mehr als bisher).
**Rücknahme:** das Tag `google-behalten` von den Produkten entfernen (Schreiber stoppen) oder die Konstante `NACHFRAGE_TAGS` in der Bibliothek leeren; danach rechnet das Schaufenster wie vorher, ein Handstart `aufnehmen` holt zurück, was dann wieder passt.

**Grenzen (ehrlich).** Das Schaufenster liest nur Tags; ob der Schreiber richtig markiert, prüft es nicht (nur die Obergrenze fängt ein Zuviel ab). **Die Titel-Hausregeln (Kostüm/Cosplay, Tabak, Klinge, Heil-Schmuck, `google_kanal_luecke.grund`) kennt die Schaufenster-Regel nicht, nur Tags.** GEMESSEN am Katalog vom 04.12.: von den 215 Nachfrage-Kandidaten trifft sie bei 9 zu; 8 davon kämen ohnehin nicht zurück (nie auf Google abgewählt oder bleiben auf Google), bei einem würde das Tag etwas ändern: «Bunte Tierpfoten-Cosplay-Handschuhe» (Google-Besuch, Titel «Cosplay», steht im Manifest, ist im alten Plan NICHT in «aufnehmen», im neuen schon). Der Schreiber wendet die Hausregeln darum VOR dem Setzen von `google-behalten` an und setzt das Tag nie, wo sie greifen; wer das Tag von Hand setzt, trägt diese Prüfung selbst. Ein Produkt, das nicht auf Google lag und nie von hier abgewählt wurde, kommt auch mit Tag nie dazu. Anlässe (Valentinstag) brauchen Vorlauf: Google braucht nach dem Zurücklegen Stunden bis Tage, die Lieferung aus China 10 bis 20 Werktage; für Weihnachten 2026 ist es zu spät, für Valentinstag rechtzeitig, wenn die Produkte spätestens Mitte Dezember zurück sind.

Tests: Regel 213 Prüfungen (vorher 169; neu: beide Tags, jede «nie»-Zeile gegen das Tag, Reihenfolge Fortura/bewährt/Tag, Obergrenze auf der Grenze und darüber, Eingabereihenfolge, Plan mit Hinweis, Rückkehr aus dem Manifest, Gegenproben Schreibweisen und Verwandte), Lauf 71 (vorher 62; neu: Bericht, Abwählen mit Tag, Rückkehr nach dem Tag, Obergrenze im Lauf), Workflow 51 unverändert.
