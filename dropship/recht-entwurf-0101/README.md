# Rechtsrisiko auf Entwurf — 1.1.2027

Stellt einzelne Produkte wegen eines Rechts- oder Sicherheitsrisikos auf **ENTWURF**.
**Gelöscht wird nie.** Status und Tags von vorher liegen in `sicherung.json`, der Schritt
ist mit `modus=zurueck` vollständig umkehrbar.

## Befehl
Workflow **«Rechtsrisiko auf Entwurf 01.01.2027»**, Handstart, Modi
`pruefen` (Trockenlauf, Vorgabe) / `schreiben` / `zurueck`.

## Im Plan (`plan.json`)
Arbeits-Tag `recht-marke-0101`.

- **Ladegerät für Elektrowerkzeug-Akku** (`gid://shopify/Product/15495025525121`):
  alle sechs Produktbilder zeigen Modellnummer **DCB104** und die Gestaltung einer fremden
  Marke; das Produkt ist keine Originalware. Google sperrt es zusätzlich wegen Werbetext
  im Bild, und es gibt kein sauberes Ersatzbild → siehe `dropship/gmc-overlay-0101/`.

**Nicht im Plan:** das Silikon-Yoga-Rad. Dessen Bilder tragen nur Farbwörter neben dem
Produkt, keine fremde Marke — es bleibt, wie es ist.

## Prüfung
`node dropship/recht-entwurf-0101/test.mjs` (16 Prüfungen), läuft auch in `deploy-check`.
