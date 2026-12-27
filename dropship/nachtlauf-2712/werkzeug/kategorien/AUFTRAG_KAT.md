# Auftrag: falsche Kategorien finden (nur Vorschläge, NICHTS in den Shop schreiben)

Shop LuxeStyle, Schweiz. Arbeitsordner: /tmp/claude-0/s/427061884732/scratchpad/kat (vor JEDEM Befehl `cd` dorthin).

## Eingabe
`pruef.txt`: je Zeile «Nummer | Name des Artikels | heutige Kategorie» (Shopify-Kategorien, englisch). Alle Zeilen sind nur VERDÄCHTIG: Für viele stimmt die Kategorie trotzdem (eine Hundejacke gehört zu den Tieren, ein Fitnessband zu den Activity Monitors).
`liste.txt`: alle Kategorien, die der Shop benutzt: «Kategorie | Anzahl | Beispiel».

## Aufgabe
Lies jede Zeile. Ist die heutige Kategorie klar falsch (ein Hemd unter Nail Care, eine Geldbörse unter Fitness, ein Abtropfgestell unter Camera, Damenkleid unter Party Supplies), nenne die richtige Kategorie aus `liste.txt`, genau so geschrieben, möglichst die passende Unterkategorie.
- Stimmt die Kategorie im Grossen: Zeile weglassen. Feine Unterschiede (Backpacks gegen Laptop Backpacks) interessieren nicht.
- Entscheide nach dem Namen. Ist der Name zu ungenau (man weiss nicht, was es ist): in die Liste «unsicher», nicht raten.
- Kinderkleidung gehört zu Baby & Children's Clothing, Tierkleidung zu Pet Apparel, Kostüme zu Costumes & Accessories, Uhrenarmbänder zu Watch Accessories/Watch Bands (such in der Liste), Handyhüllen zu Mobile Phone Cases.

## Ausgabe
`ziel.json`: [{"i":Nummer,"ziel":"genaue Kategorie aus liste.txt"}] nur für falsche; `unsicher.json`: [Nummer, …].
Arbeite in Blöcken von etwa 250 Zeilen und lies wirklich jede Zeile selbst, keine Wortregeln. Am Schluss mit python3 prüfen: jedes «ziel» steht genau so in liste.txt und ist nicht gleich der heutigen Kategorie.

## Grenzen
Nur lesen und Dateien in diesem Ordner anlegen. Kein Schreiben in den Shop, kein git, keine weiteren Unteragenten.

## Antwort
Höchstens 6 Zeilen: wie viele falsch, wie viele unsicher, fünf auffällige Beispiele.
