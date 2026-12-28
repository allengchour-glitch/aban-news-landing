# Tore: Deutschland live schalten (Betreiber 17.12.2026 «sauber starten»)
Format siehe tools/tore.py. DE-Markt erst aktivieren, wenn alle Tore erfüllt sind.

- [ ] T1: LUCID-Registrierungsnummer liegt vor (Eldris EPR-EYBG7U9Y) und steht in dropship/DE-TEST-1712.md
    PRUEFUNG: grep -Eq 'LUCID-Nummer: DE[0-9]{10,}' dropship/DE-TEST-1712.md && echo TOR-OK
    ERWARTET: TOR-OK
- [x] T2: EU-verantwortliche Person (GPSR) beauftragt, Adresse vorhanden (EURP-DE-20261217-PNP53X, 17.12.)
    HAND: Betreiber bezahlt GPSR-Angebot (Eldris oder EAS); Sitzung trägt die Adresse in DE-TEST-1712.md und Produktseiten ein
- [ ] T3: Steuerweg geklärt: eigene IOSS-Nummer (EAS) oder CJ-IOSS schriftlich bestätigt; dropship/_markt_de_ioss.json angelegt
    PRUEFUNG: python3 -c "import json;d=json.load(open('dropship/_markt_de_ioss.json'));assert d['iossType'] in (2,3)" && echo TOR-OK
    ERWARTET: TOR-OK
- [ ] T4: Rechtstexte DE online (Widerruf mit Button, AGB-Zusatz Versand, Impressum mit LUCID/GPSR)
    HAND: Sitzung veröffentlicht die Texte aus dropship/de-test-1712/recht/ erst nach T1–T3
- [ ] T5: Versandzone DE (EUR 5.90, gratis ab 60) angelegt, GMC-Schaufenster abgestimmt, Tags markt-de-test gesetzt (200–500 Produkte)
    HAND: Sitzung, nach T1–T4
- [ ] T6: Markt «Deutschland (Test)» ACTIVE, Testkauf-Probe mit DE-Adresse zeigt EUR-Preis inkl. MWST und Versandoption
    HAND: Sitzung, zuletzt
- [ ] T7: Sichtbarkeit DE: hreflang de-DE, DE-URLs in der Sitemap, de-auswahl indexierbar, 50 Produkte in DE-Publikation, GMC-Angebote DE/EUR (nach T6; Plan dropship/DE-SICHTBARKEIT-1712.md)
    PRUEFUNG: python3 automation/de_sichtbarkeit_pruefen.py
    ERWARTET: TOR-OK

- [x] T-AUTOPILOT: Shopify-Campaign-Autopilot-Region vor Live-Schaltung der DE/AT/FR-Märkte auf «Schweiz» stellen (sonst bewirbt er DE sofort)
    HAND: Betreiber stellt um (Marketing → Autopilot → Konfiguration → Regionen) und schickt Screenshot — ✅ Betreiber 21.12. ~09:30 UTC: «ist schon» (Schweiz + Liechtenstein)
- [ ] KLARNA-CCD2: Seit 20.11.2026 gilt in der EU die neue Verbraucherkredit-Richtlinie (Shopify-Mail Dezember 2026): Unsere eigenen Klarna-Texte müssen vor dem Start in Deutschland Klarnas Werberegeln für Deutschland entsprechen (keine eigenen Aussagen zu Raten/«0 %» ohne Pflichtangaben)
    HAND: Klarna-Texte auf Produktseite, FAQ und Mails gegen Klarnas Vorgaben für Deutschland lesen
