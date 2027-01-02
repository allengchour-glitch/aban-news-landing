# Startseite: Fasnacht (bereit, noch nicht eingespielt)

Stand 02.01.2027. Besucher finden auf der Startseite heute keinen Weg zu den Kostümen. Für die Luzerner Fasnacht (4. bis 9. Februar 2027) ist der 6. Januar der späteste sichere Bestelltag, für Bern der 13. und für Basel der 17. Januar (Rechnung mit 20 Werktagen, steht so auf `/collections/kostueme-fasnacht`).

## Was das Paket ändert

- Im Titelbereich kommt vor «Geschenke entdecken» der Link «Fasnachtskostüme».
- Vor «Technik & Gadgets» erscheint eine Reihe «Kostüme für die Fasnacht» mit vier Karten. Sie wechseln alle vier Stunden.
- Beides verschwindet nach dem 5. Februar 2027 von selbst.
- Texte in Deutsch, Englisch, Französisch und Italienisch.

Die Karten kommen aus der Sammlung `startseite-pool-fasnacht` (20 Artikel ab Schweizer Lager mit gutem Bestand, vor Google versteckt). Sie ist schon angelegt und ohne die Änderung nirgends sichtbar.

## Befehle

| Schritt | Befehl |
|---|---|
| Trockenlauf | `node dropship/startseite-fasnacht-0201/apply.mjs` |
| Einspielen | `LIVE=1 node dropship/startseite-fasnacht-0201/apply.mjs` |
| Zurücknehmen | `ZURUECK=1 LIVE=1 node dropship/startseite-fasnacht-0201/apply.mjs` |
| Test | `node dropship/startseite-fasnacht-0201/apply.test.mjs` |

Das Skript verlangt jede Fundstelle genau einmal, legt vorher eine Sicherung an, liest danach zurück und nimmt nur zurück, was seither niemand geändert hat.

**Das aktive Design ändert nur der Inhaber mit einem ausdrücklichen Ja.** Gemessen in einer unveröffentlichten Kopie: Handy 390 px und PC 1280 px, Deutsch und Französisch, keine Fehler auf der Seite. Englisch und Italienisch sind im Shop nicht freigeschaltet, die Texte liegen bereit.

## Schon live, ohne Design

- `/collections/blitzversand-schweiz` (Ziel des Hinweises «Ab Schweizer Lager» ganz oben auf der Startseite) beginnt mit 16 Kostümen statt mit Gürteltaschen.
- `/collections/kostueme-fasnacht` und `/collections/kostueme-ch-lager`: Kostüme mit nur noch einem Stück stehen nicht mehr in den ersten Reihen.
- Nach der Fasnacht (ab 18. Februar): in `blitzversand-schweiz` wieder andere Ware nach vorn (`werkzeug/kategorie/vorn.mjs`).
