# Werbebilder und Heilaussagen — 1.1.2027

Folgearbeit zu `dropship/codex-befunde-0101/`. Dort hat ChatGPT 76 Befunde gemeldet; hier wird
behoben, was ich **am Bild selbst nachgeprüft** habe.

## Wie die Bilder geprüft wurden
Die Storefront (`/products/<handle>.js`) antwortete den ganzen Tag mit HTTP 429, das CDN
(`cdn.shopify.com`) dagegen nicht. Die Bild-Adressen kommen aus der Admin-API
(`media(first:25)`), geladen wird mit `curl -A "Mozilla/5.0" "<url>&width=640"`, angesehen als
Kontaktbogen (`montage -label <nr> … -tile 3x2`). **61 Bilder einzeln angesehen.**

## Was sich dabei zeigte
ChatGPTs Lesung ist **nicht zuverlässig** — mindestens drei Befunde waren falsch:

| Produkt | ChatGPT meldete | Was wirklich im Bild steht |
|---|---|---|
| Farbmischer für Tattoofarben | «nur US-Netzteile» | Netzteil mit **zwei runden Stiften = Eurostecker** |
| Rückenkissen | «wirbt mit Schmerzlinderung» | «Innovative Precision Support Design» — keine Heilaussage |
| Mini-Heizlüfter | Fremdstecker | Im Bild steckt das Gerät in einer **Schuko-Steckdose** |

Umgekehrt fanden sich **weitere Werbebilder, die ChatGPT nicht gemeldet hat** (beim Porenreiniger
zwei zusätzliche, beim Kopfmassagegerät drei, beim Kollagen-Set eines). Darum nennt `plan.json`
je Produkt alle Bilder, nicht nur die gemeldeten.

## Was dieser Lauf macht
**Bilder lösen** (9 Stück in 5 Produkten) mit `fileUpdate { referencesToRemove }` — die Datei
bleibt unter *Inhalt > Dateien* erhalten, nur die Verknüpfung zum Produkt fällt weg.
Rücknahme über `referencesToAdd` plus `productReorderMedia` stellt auch die Reihenfolge her.

**Texte entschärfen**: Produkttexte mit Heilaussagen (`Heilung`, `Therapie`, `lindert` …).
Der Plan-Teil `texte` ist zunächst leer — erst ein Prüflauf zeigt die Sätze, dann werden die
Ersetzungen eingetragen. So steht nie eine geratene Formulierung im Plan.

## Sperren (fail closed)
* Ein Produkt darf **nie ohne Bild** zurückbleiben.
* Die Zahl der bleibenden Bilder muss `bleiben` im Plan entsprechen — sonst Abbruch vor dem Schreiben.
* Eine Bildnummer, die es nicht gibt, gilt als veralteter Plan (Ausnahme: der Lauf erkennt an der
  Sicherung, dass er schon einmal lief, und meldet «schon erledigt» statt Fehler).
* Nach jeder Textersetzung wird geprüft, dass **kein** Wirkungswort übrig bleibt.
* Jede Änderung wird frisch zurückgelesen und gegen das Soll verglichen.

## Bedienung
Workflow **«Werbebilder und Heilaussagen 01.01.2027»**, Handstart.
Modi `pruefen` (Vorgabe, schreibt nichts) · `schreiben` · `zurueck`.
Teil `beides` · `bilder` · `texte`. Sicherung liegt als Artefakt des Laufs, 90 Tage.

Regeln: `lib.mjs` · Prüfungen: `test.mjs` (50, in `deploy-check`) · Mutationsprobe **15 von 15**.

## Offen, nicht hier behoben
**Elf Geräte mit fremdem Netzstecker im eigenen Produktbild** (US oder UK), darunter
Gesichtssauna, Warmluftstyler, Paraffinbad, Luftbefeuchter, zwei Nagellampen, Funkklingel.
Bei zwei Produkten zeigt der Lieferant beide Ausführungen, im Shop gibt es aber keine Wahl.
Das ist ein Entscheid des Besitzers und braucht zuerst eine Messung beim Lieferanten (CJ),
welche Ausführung in die Schweiz geht. Werkzeug dafür: `automation/stecker_cj_bereinigen.mjs`.

## Steckermessung (eigener Lauf, nur lesen)
`dropship/stecker-0101/messen.mjs` + Workflow **«Steckermessung bei CJ 01.01.2027»**.
Fragt für alle **28 aktiven Produkte mit Steckerbefund** beim Lieferanten nach, welche
Ausführungen es gibt und ob eine europäische darunter ist. Erkennung am CJ-Variantenschlüssel
(`automation/lib/stecker_cj.mjs`, 90 Prüfungen), nicht am Shop-Text — der Auswahl-Lauf hatte aus
«White-US | Pink-US» früher einmal «Weiss | Rosa» gemacht, der Stecker stand dann nirgends mehr.
Der Lauf schreibt nichts. Ergebnis als Artefakt `messung.json`.

Erst danach lässt sich entscheiden: Variante nachziehen, Produkt zurückstellen oder nichts tun.

## Ergebnis 1.1.2027

**Bilder, LIVE 53182094459:** 9 Bilder gelöst (Porenreiniger 3, Kopfmassagegerät 2,
Gesichtspflege-Set 2, Rückenkissen 1, ARGB-Streifen 1), je Produkt frisch zurückgelesen.
Gegenprobe 53187488393: fünf von fünf «schon erledigt».

**Texte, LIVE 53187677425:** zwei Halskragen ohne «ungestörte Heilung», zurückgelesen
«kein Wirkungswort mehr».

**Rücknahme:** Modus `zurueck`, Teil `bilder` oder `texte`. Die Sicherung liegt in
`sicherung.json` im Repo, nicht nur im Artefakt — der Workflow kopiert sie zu Beginn
jedes Laufs als Startwert.

**Drei Fehler, die erst der Betrieb zeigte:**
1. Nach dem Löschen zeigen die Bildnummern des Plans auf andere, gesunde Bilder. Ein
   zweiter Schreiblauf hätte beim Rückenkissen ein echtes Produktfoto gelöst; gehalten
   hat nur die Restzahl-Sperre.
2. Der Workflow las die Sicherung nur aus dem Temp-Ordner, nie die im Repo. Darum konnte
   die Erledigt-Prüfung nichts erkennen.
3. Der Plan nannte die Ersetzungen `paare`, der Code liest `ersetzungen`. Die Ersetzung
   lief ins Leere, und der Lauf meldete es als inhaltliche Ablehnung — ein leerer Plan
   gilt jetzt als Planfehler und sagt das.
