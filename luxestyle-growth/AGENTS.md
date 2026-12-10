# Regeln für die Growth Engine

- Ohne `--apply` nur Plan und Diff auf stdout. Standardgrenze 250 betroffene Elemente für den gesamten schreibenden Lauf. Vor dem Schreiben prüfen.
- Shopify über versionierte, fest registrierte Abfragen und Bulk für Kataloge lesen. Anzeigen, Kontakt, Versand, Veröffentlichung, Zahlungen, Budget, Aufladung und Löschungen sind gesperrt. Geplante Jobs laufen trocken.
- Lokal schreiben, Vorzustand protokollieren und Undo anbieten. Keine Geheimnisse oder privaten Daten in Git, Dateien, Logs und Berichten. Private Zuordnungen ausschliesslich in lokaler SQLite.
- Marketing benötigt dokumentierten Double-Opt-in mit Zeitpunkt und Quelle. Abmeldungen beachten. Jede Mail enthält Abmeldung und Impressum. Outreach und Einladungen sind manuelle Entwürfe.
- de-CH, CHF und nur CH/LI. Publizierbare Fakten benötigen Belege. Keine künstliche Verknappung, erfundenen Bewertungen oder Vergütung für Rezensionen.
- Alle acht Schutz-Tags sperren das Produkt für die Fokusliste. Die Tagwerte sind bei Massenaktionen geschützt. Kanalgrenzen und Bildfreigaben berücksichtigen.
- Jeden Meilenstein mit pytest, ruff und strengem mypy prüfen und einzeln committen. Ausschliesslich synthetische Fixtures und simulierte Transporte für die Abnahme verwenden.
