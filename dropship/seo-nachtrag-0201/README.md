# Google-Titel für 9 398 Produktseiten nachgetragen (2.1.2027)

## Worum es geht
Der Titel, den Google in der Trefferliste zeigt (`seo.title`), fehlte bei einem Siebtel des
Katalogs. Dann nimmt Google den Produkttitel ohne Zusatz — ohne Shop-Namen, ohne Land.
Die Beschreibung (`seo.description`) war fast überall schon vorhanden und ist **unverändert
geblieben**: das Werkzeug ergänzt nur das fehlende Feld.

## 🚨 Zuerst: die Zahl «15 986» ist KEIN Mass
Eine Bulk-Abfrage meldet `seo.title` bei **15 986** aktiven Produkten als leer. Davon waren
**9 334 echt offen.** Der Unterschied: **Shopify speichert keinen SEO-Titel, der dem
Produkttitel gleicht** — es liefert dann `null` zurück, obwohl alles richtig ist.
Die einzige gültige Regel steht in `automation/lib/seo_titel.mjs` als `seoOffen()`. Sie wird
hier **benutzt, nicht nachgebaut**. Am 23.10.2026 hat eine Nachbildung 3 009 fertige Produkte
als Lücke gemeldet.

## Das Werkzeug
`nachtragen.mjs`, zwei Modi:

    node dropship/seo-nachtrag-0201/nachtragen.mjs messen
    node dropship/seo-nachtrag-0201/nachtragen.mjs schreiben [anzahl] [ab]

`messen` liest den ganzen Katalog per Bulk-Abfrage und legt die Lücke in
`/tmp/seo_luecke.json` ab. `schreiben` arbeitet diese Liste ab und merkt sich die Stelle in
`/tmp/seo_zeiger.txt`, damit ein zweiter Start nicht wieder vorn beginnt.

**Warum nicht `automation/seo-optimizer.mjs`?** Der blättert den Katalog Seite für Seite
durch und müsste für 9 334 Treffer rund 66 000 Produkte lesen. Dieser Lauf liest die Lücke
einmal und schreibt dann gezielt: rund 150 Produkte je Minute, gut eine Stunde für alles.

## Vor dem Schreiben geprüft: stimmen die Zusagen im Text?
Die erzeugte Beschreibung verspricht bei manchen Produkten «Gratis-Versand ab CHF 50,
30 Tage Rückgabe. Jetzt –10% mit Code WELCOME10.» Bevor 9 334 Seiten das tragen:

| Zusage | geprüft am 2.1.2027 |
|---|---|
| Gratis-Versand ab CHF 50 | ✅ in Shopify gemessen (27.12.2026) |
| 30 Tage Rückgabe | ✅ live im Shop |
| Code WELCOME10 −10 % | ✅ **ACTIVE bis 31.12.2027**, live abgefragt |

## GEMESSEN: das Ergebnis
| Lauf | offen nach `seoOffen()` | vollständig gelesen |
|---|---:|---|
| vorher | 9 334 | ja |
| nach dem Hauptlauf | 64 | ja |
| nach den Nachzüglern | **0** | ja |

Geschrieben: 9 334 + 64 = **9 398**, davon **0 Fehler**. Die Beschreibung blieb überall
stehen, wo schon eine stand (das Modul sendet beide Felder, weil `ProductInput.seo` ein
**Ersetzen** ist, und füllt das vorhandene unverändert wieder ein).

## 🚨 64 Nachzügler — und warum ich die Ursache nicht abschliessend kenne
Der Hauptlauf meldete «9 309 ok, 0 Fehler», die Gegenprobe fand trotzdem 64 Produkte weiter
offen. Einzeln nachgefragt: `seo.title` war dort wirklich `null`, der Bulk hatte also recht.
Ein Diagnoselauf zeigte, dass Schreiben und Speichern einwandfrei gehen (nach 3, 30 und 90
Sekunden stand der Titel).

Die 64 liegen in der alten Liste auf den Positionen 0–23 und in Gruppen bis 216 — genau dem
Bereich, den ein **vorzeitig abgebrochener erster Lauf** bearbeitet hatte. Dessen Ausgabe ging
beim Abbruch verloren (`| tail` gibt bei einem Abbruch nichts aus), darum sind seine
Fehlermeldungen nicht mehr lesbar. **Das ist eine Vermutung, kein Befund.**

→ **Lehre: ein langer Schreiblauf gehört in eine Protokolldatei, nicht durch `tail`.**
Wird er abgebrochen, ist sonst genau das weg, was man zur Ursachensuche braucht.
→ **Lehre: «0 Fehler» am Ende eines Laufs ersetzt die Gegenprobe nicht.** Erst die zweite
Vollmessung hat die 64 gefunden.

## Nicht angefasst: 225 Titel, die der Deutsch-Wächter blockiert
`titelDeutschGenug()` hält Produkte zurück, deren sichtbarer Titel englische Wörter trägt —
erst der Titel, dann der Google-Titel. Häufigste Wörter: wireless 74, color 56, size 43,
girl 10, red 8.
**Viele davon sind Fehlalarm:** «Wireless-Charger «QiFast» · kabellos laden» ist ein guter
deutscher Titel, und «Sticker «Good Vibes Only»» ist ein Produktname in Anführungszeichen.
Den Wächter zu lockern ist **keine Nebenarbeit**: er schützt davor, englische Titel zu
vervielfachen. Das gehört einzeln geprüft, mit Blick auf jeden Titel.

## Rücknahme
Es gibt keine, und sie wäre auch sinnlos: vorher stand an diesen Stellen **nichts**.
Ein einzelnes Produkt setzt man über den Shopify-Admin zurück.

---

# Nachtrag: der Wächter hielt 21 Produkte wegen eines Eigennamens zurück

`titelDeutschGenug()` sagt in seinem eigenen Kommentar zu, **keine Eigennamen zu beurteilen** —
tat es aber doch. Ein Produktname oder ein Aufdruck in Anführungszeichen galt als englischer
Rest:

| Titel | blockiert wegen |
|---|---|
| Lidschatten-Palette «Red Fox» | red |
| Sticker «Good Vibes Only» · 1 Stück | only |
| Halsband & Leine Set «Green Peacock» | green |
| Vater-Tochter-T-Shirt «Just a dad who loves his girl» | girl |
| Perücke mit Zöpfen «Dark Girl», schwarz | girl |

## Die Regel
Treffer **innerhalb** von Anführungszeichen zählen nicht (`«»`, `""`, `„“`, `''`).
**Aber nur, wenn ausserhalb des Zitats noch mindestens zwei Wörter stehen** — sonst könnte
man jeden englischen Lieferantentitel durch Anführungszeichen freisprechen.
«Pullover «Red»» bleibt darum blockiert, «Perücke mit Zöpfen «Dark Girl», schwarz» nicht.

## GEMESSEN
| | vorher | nachher |
|---|---:|---:|
| vom Wächter blockiert | 225 | **204** |
| davon ohne Google-Titel | — | 2 → **0 geschrieben** |

21 Titel sind frei; bei 19 davon stand der Google-Titel schon, 2 fehlten und wurden gesetzt.
Katalog danach: **0 offen**, vollständig gelesen.

## Tests und Mutationsprobe
13 neue Prüfungen in `automation/lib/seo_titel_test.mjs`, **Gegenprobe in beide Richtungen**:
sechs Eigennamen müssen durchgehen, sechs echte englische Titel müssen weiter blockieren —
darunter zwei Versuche, einen Lieferantentitel durch Anführungszeichen freizusprechen.

**Mutationsprobe 4 von 6**, und die zwei Überlebenden sind **nachweislich äquivalent**:
beide verschieben eine Zonengrenze um ein Zeichen (`m.index` statt `m.index + m[1].length`,
`i > a` statt `i >= a`). Über **alle 225** echten blockierten Titel gerechnet ändert keine der
beiden Varianten an einem einzigen Titel etwas — ein Anführungszeichen ist nie ein Buchstabe,
also kann ein Wortanfang nie genau auf der Zonengrenze liegen.
→ **Lehre: einen überlebenden Mutanten erst an echten Daten nachrechnen, bevor man ein
Testloch annimmt.** Sonst baut man eine Prüfung für einen Fall, den es nicht geben kann.

## 🛑 Nicht angefasst: 204 Titel mit etablierten Fachbegriffen — Entscheid offen
wireless 74 · color 55 · size 43 · red 7 · girl 7 · gentleman 5 · lady 4 · boy 4.
Viele sind von Hand auf Deutsch geschriebene Titel, in denen ein englischer Fachbegriff steckt:

> «Wireless-Charger «QiFast» · kabellos laden» · «Herren Plus-Size Fleece-Jacke mit Revers» ·
> «Strick-Cardigan im Color-Block-Design» · «Baby-Strampler Gentleman Kurzärmlig»

Ob «Wireless-Ladestation», «Plus-Size» und «Color-Block» im Schweizer Handel als deutsche
Produkttitel gelten, ist **eine Marktfrage, keine Messung** — und ein Beleg war hier nicht zu
holen (das Rechercheguthaben war leer). Eine Meinung von mir reicht nicht, um einen
Fail-closed-Wächter zu lockern, der auch die **Importsperre** speist
(`automation/lib/cj_import_guard.mjs`).
Dort liegen echte Fälle daneben, die wirklich englisch sind: «Multicolor Tan Red Matte Pearl
Blush Tray», «Pure Color Outdoor Kleine Tasche», «Positionierendes Print-Kleid ohne Ärmel».
**Vorschlag: erst diese wenigen Titel von Hand eindeutschen, dann neu zählen.**
