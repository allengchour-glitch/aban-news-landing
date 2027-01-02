# Wo der Kauf stecken bleibt: die meistbesuchten Produktseiten geprüft (2.1.2027)

Auftrag: nach der Bildbereinigung den nächsten Hebel für Verkäufe suchen, in den bekannten
Grenzen (keine neuen Automationen, keine Preise, kein Werbebudget, keine weiteren Mails).

Ausgangspunkt war der Trichterbefund vom selben Tag: der Kauf bricht **nach** dem Warenkorb
ab (`dropship/trichter-0201/README.md`). Also habe ich drei Verdächtige nacheinander geprüft.

## 1. Versandkosten an der Kasse — Null-Befund
**Verdacht:** Der Warenkorb verspricht CHF 4.90 und gratis ab 50, an der Kasse kommt etwas
dazu. Das wäre genau der Abbruch zwischen Korb und Kasse.

**GEMESSEN** über `deliveryProfiles`: Es gibt 20 Versandprofile. Normale Ware hängt im
**General profile**, Zone Schweiz: `Standard CHF 4.90` bis CHF 49.99, darüber
`Kostenloser Versand`. Zwei alte Regeln «gratis ab 45» liegen daneben und sind **aus**.
Eine Stichprobe von zehn zufälligen aktiven Produkten: alle zehn im General profile.
Liechtenstein CHF 14.90, übrige Welt CHF 15.

Die 16 Gelato-Druckprofile tragen für die Schweiz teils hohe Sätze (gerahmte Leinwand gross
**CHF 48.47**), haben aber **0 Ausführungen** — sie greifen nirgends.

→ **An der Kasse kommt keine Überraschung.** Der Versand ist nicht der Abbruchgrund.

## 2. Die zwölf meistbesuchten Produktseiten ohne Warenkorb — kein Mangel gefunden
Zwölf Seiten mit zweistelligem echtem Besuch und **null** Warenkorb in 90 Tagen, jede
einzeln geprüft auf Titel, Beschreibung, Bildzahl, Preis, Auswahl, Kaufbarkeit und die
beiden SEO-Felder.

**Befund: keiner davon hat einen erkennbaren Mangel.** Die Titel beschreiben die Ware, die
Texte sind vollständig und auf Deutsch, die Auswahl ist lesbar (Grössen, Farben im Klartext),
jede Ausführung ist kaufbar, die SEO-Texte nennen Masstabelle, Lieferzeit und Rückgaberecht.

Ein einziger Schönheitsfehler: die Adresse `hundelange-aus-braunem-faux-mink-wolle-601600`
gehört zu einem «Hundepullover mit Norwegermuster». Die Adresse stammt aus dem Import und
ist **bewusst nicht geändert**, weil jede Adressänderung bestehende Links bricht und ChatGPT
der beste Verkaufskanal ist (derselbe Entscheid wie bei den 141 Adress-Fossilien).

→ Das deckt sich mit der Durchsicht der Korbartikel: **die Produktseiten sind nicht das
Problem.** 29 Menschen sehen einen einwandfreien Hundepullover und legen ihn nicht in den Korb.

## 3. Die Lieferzeit im ersten Satz — Fläche gemessen, Wirkung nicht messbar
**GEMESSEN** über alle 65 722 aktiven Beschreibungen:

| | |
|---|---:|
| Lieferzeit-Block im **ersten Satz** | 686 |
| Lieferzeit weiter hinten im Text | 150 |
| gar keine Lieferzeit im Text | 64 886 |

Bei 686 Seiten ist das Erste, was jemand liest: «📦 Lieferzeit Schweiz: 10–20 Werktage ·
Direktversand ab Lieferantenlager». Das klingt nach einem Conversion-Killer — **aber die
Daten geben es nicht her**:

| Gruppe | Seiten | Besuche | Körbe | Korbquote |
|---|---:|---:|---:|---:|
| Block vorn | 22 | 143 | 1 | 0,70 % |
| Block hinten | 24 | 192 | 5 | 2,60 % |
| ohne Block | 917 | 2 847 | 26 | 0,91 % |

**1 Korb gegen 5 gegen 26 beweist nichts.** Ein Unterschied dieser Grösse entsteht bei
solchen Zahlen durch Zufall. Darum sind die 686 Texte **nicht angefasst** worden: eine
Massenänderung auf Verdacht verstösst gegen die eigene Regel, und die Angabe selbst ist
ehrlich und gehört auf die Seite.

## 🚨 Der eigentliche Fund: Shopifys Menschen-Filter hält Roboter für Menschen
`human_or_bot_session = 'human'` soll die Programme herausfiltern. **GEMESSEN, 90 Tage:**

| | Sitzungen | Körbe | Kasse | Kauf | Korbquote |
|---|---:|---:|---:|---:|---:|
| «Menschen» gesamt | 31 157 | 177 | 98 | 39 | 0,57 % |
| «Menschen» Schweiz | 23 257 | 163 | 88 | 37 | 0,70 % |
| **ChatGPT (Vergleich)** | **1 594** | **95** | **44** | **14** | **6,0 %** |

Eine Korbquote von 0,7 % ist für echte Menschen unmöglich; 5 bis 8 % sind normal, und der
ChatGPT-Kanal liefert genau das. **Der Filter lässt also den grössten Teil der Programme
durch.** Rechnet man von den Körben zurück (163 Körbe bei 6 %), stehen hinter den 23 257
Schweizer «Menschen» rund **2 700 echte Besuche in 90 Tagen, also etwa 30 am Tag**.

→ **Wer `human_or_bot_session` als Mass nimmt, misst weiterhin Maschinen.** Verlässlich sind
nur Warenkörbe, Bestellungen und Sitzungen mit `utm_source`.

## Was daraus folgt
Der Engpass ist nicht die einzelne Produktseite, sondern die Zahl echter Besucher. Arbeit an
einer Seite, die 29 Menschen im Quartal sieht, kann rechnerisch keinen Umsatz bewegen.
Die Hebel mit Wirkung liegen bei Reichweite (ChatGPT-Sichtbarkeit, Google, Kategorien), nicht
bei weiterer Politur einzelner Artikel.

## Zwei eigene Messfehler, beide selbst gefunden
1. **Im HTML gesucht statt im Text.** Die erste Messung des Lieferzeit-Blocks meldete
   135 Produkte statt 836, weil HTML-Tags mitten im Satz den Ausdruck zerschnitten. Auffällig
   wurde es erst, weil 5 von 12 Seiten meiner Stichprobe den Block trugen — 5 von 12 passt
   nicht zu 135 von 65 722. → **Ein Ergebnis, das der Stichprobe widerspricht, ist ein
   Befund über das Messgerät.**
2. **Eine Bot-Schutzseite für den Shop gehalten.** Der Abruf von vier Produktseiten meldete
   viermal «keine Lieferzeit auf der Seite». Tatsächlich kam jedes Mal Cloudflares
   «Verifying your connection» mit 132 Zeichen Text zurück. → **Vor jeder Aussage über eine
   abgerufene Seite prüfen, ob der eigene Produktname darin vorkommt.**

---

# Nachtrag: die Zahl an einer zweiten Quelle geprüft (und korrigiert)
Die «rund 30 echte Besuche am Tag» oben waren **aus der ChatGPT-Quote zurückgerechnet**,
also aus einer einzigen Quelle. Gegenprobe über die Korbquote **je Kanal** (Schweiz, 90 Tage):

| Kanal | Sitzungen | Körbe | Quote | Käufe |
|---|---:|---:|---:|---:|
| `search` (organische Suche) | 858 | 36 | **4,2 %** | 8 |
| `utm_source = chatgpt.com` | 1 506 | 90 | **6,0 %** | 14 |
| `utm_source = google` | 336 | 10 | 3,0 % | 3 |
| `direct` | 249 507 | 134 | 0,05 % | 30 |
| `social` | 41 798 | 1 | 0,002 % | 0 |

Die organische Suche hat mit 4,2 % eine **unabhängige, plausible Menschenquote** — sie
bestätigt die Methode, ohne von ChatGPT abzuleiten. Rechnet man die echten Anteile unter
`direct` dazu (134 Körbe und 30 Käufe sind echte Wiederkehrer, ertrunken in Maschinen),
kommt man auf grob **4 000 bis 5 000 echte Besuche in 90 Tagen, also 45 bis 55 am Tag**.

→ **Korrektur: «rund 30 am Tag» war zu niedrig.** Die Grössenordnung und die Folgerung
bleiben. Nebenbefund: `social` bringt mit 41 798 Sitzungen **einen einzigen Warenkorb** und
keinen Kauf — das ist praktisch reiner Robotverkehr.

Die Search Console wäre die sauberste dritte Quelle, ist aus einer Sitzung aber nicht
erreichbar: `GOOGLE_SEARCH_CONSOLE_CREDENTIALS` liegt nur als GitHub-Secret und wird vom
Workflow `buero-tagespflege.yml` für **abannews.com** benutzt, nicht für luxestyle.ch.

# 🚨 Für die Seitenfabrik: Kategorien bringen Körbe, Produktseiten bringen Käufe
GEMESSEN, 90 Tage, `utm_source = 'chatgpt.com'` nach `landing_page_type`:

| Einstieg | Sitzungen | Körbe | Korbquote | Käufe | Korb → Kauf |
|---|---:|---:|---:|---:|---:|
| Kategorie | 812 | 50 | 6,2 % | **4** | 8 % |
| Produktseite | 697 | 40 | 5,7 % | **10** | **25 %** |
| Startseite | 72 | 5 | 6,9 % | 0 | 0 % |

Beide Einstiege füllen gleich oft den Korb, aber wer auf einer **Produktseite** landet,
kauft **dreimal so oft**. Wer aus einer Kategorie kommt, stöbert noch.

Die stärksten einzelnen Kategorien sind trotzdem beachtlich: `punk-gothic-schmuck` 12
Besuche → 4 Körbe, `personalisierte-ketten` 13 → 4, `damen-jacken-kunstfell` 18 → 4,
`kochutensilien-sets` 11 → 2. Das sind genau die engen, benannten Nischen, nach denen die
Seitenfabrik (`dropship/wachstum/README.md`) sucht.

**Mein erster Eindruck war das Gegenteil** — ich sah in der Einzelseiten-Liste nur die
Spitzen der Kategorien und übersah, dass die vielen Produktseiten mit je einem Korb
zusammen mehr Käufe tragen. → Eine Rangliste zeigt die Spitze, nicht die Summe.

Diese Arbeit gehört den wöchentlichen Läufen einer anderen Sitzung (Dienstag Seitenfabrik
LuxeStyle, Donnerstag ChatGPT-Sichtbarkeit). Hier ist nur gemessen und weitergegeben, nichts
gebaut.
