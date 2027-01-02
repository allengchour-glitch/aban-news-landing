# Die Marke fehlt nicht — sie steht überall auf «LuxeStyle»

Gemessen 2.1.2027, Bulk über den ganzen Katalog, direkt aus der Sitzung.
**Nichts geändert: das betrifft den Google-Kanal, und dafür gilt die Regel des Besitzers
vom 11.11. und 17.11.2026 — Massenänderungen am Google-Kanal erst nach seinem Ja.**

| | |
|---|---:|
| aktive Produkte | 65 959 |
| vollständig gelesen | ja |
| **verschiedene Marken (`vendor`) im ganzen Shop** | **2** |
| davon «LuxeStyle» | 65 958 |
| davon «SKMEI» | 1 |

## 🚨 Das berichtigt eine ältere Gedächtnisnotiz
Dort stand, den 40 meistverkauften Produkten fehle **zu 100 % die Marke**. Im Feld `vendor`
fehlt sie nirgends — sie ist überall dieselbe. Für generische Ware ohne Herstellermarke ist
das zulässig (Google erlaubt die eigene Marke, wenn man der Anbieter ist). Die Notiz meinte
also den Feed oder ein Metafeld, nicht `vendor`.
**Lehre: «fehlt» und «ist überall gleich» sehen in einer Auswertung gleich aus, verlangen
aber das Gegenteil an Abhilfe.** Vor einer Korrektur das Feld selbst zählen.

## Wo «LuxeStyle» als Marke sachlich falsch ist: 27 Produkte
Titel, die **mit einer echten Herstellermarke beginnen** — hier ist das Produkt selbst ein
Markenartikel, nicht bloss Zubehör dafür:

SKMEI 9 · NAVIFORCE 5 · WWOOR 2 · Corgeut 2 · UGREEN 2 · Baseus 1 · Zeblaze 1 · Lige 1 ·
PAGANI DESIGN 1 · CURREN 1 · HP 1 · iScan 1

Alles echte Marken, keine Fälschungen (die chinesischen Uhrenmarken verkaufen unter eigenem
Namen). **Bei HP und iScan ist Vorsicht geboten:** «HP Laptop-Netzteil» kann ein Nachbau
sein, und «iScan» ist eher der Produktname — auf dem Bild steht «ningsfor». Diese zwei gehören
geprüft, bevor man sie als Marke einträgt.

### 🚨 Warum ich nicht einfach `vendor` gesetzt habe
Nicht nur wegen der Google-Regel: **Eine echte Marke im Feed kann Angebote schlechter stellen.**
Google verlangt bei Markenartikeln eher eine GTIN, und **99,6 % aller Varianten im Shop haben
gar keine** (→ `dropship/gtin-pruefung-0201/`). Aus «LuxeStyle ohne GTIN» könnte «SKMEI ohne
GTIN» werden — und das ist die Kombination, die Google beanstandet.
**Ungemessen**, ob das hier wirklich eintritt. Messbar wäre es nur am lebenden Feed.

## Falle beim Messen: 111 «Braun» sind die Farbe
Ein Wortfilter über Titel fand 503 Produkte mit einer «Fremdmarke». Darin:
111-mal die Farbe **braun**, 16-mal «zur **Wahl**», 2-mal ein Schmuck-**Anker**, 4-mal die
«**Galaxy**-Projektorlampe». Und die grosse Mehrheit der echten Treffer ist **Zubehör für**
eine Marke («Hülle für iPhone», «Adapter für Xbox») — da ist LuxeStyle als Marke richtig.
Erst «Titel **beginnt** mit der Marke» trennte die 27 heraus.

## Frage an den Besitzer
Sollen diese 27 Produkte die echte Herstellermarke bekommen? Das macht sie bei Markensuchen
auffindbar («SKMEI Uhr»), kann aber im Google-Feed eine GTIN-Beanstandung auslösen.
