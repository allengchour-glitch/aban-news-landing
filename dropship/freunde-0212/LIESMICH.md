# Freunde-Aktion + Trustpilot-Link (02.12.2026)

**Betreiber (wörtlich):** «trusted montieren» · «5 fr geschenk code für weiter link geben muss aber kaufen».
**Lesart (Standard, falls der Betreiber anders meint, melden):** «trusted» = Trustpilot sichtbar machen, nichts Kostenpflichtiges kaufen; «CHF 5 für beide, beide müssen kaufen».

## Was live ist (alles mit `python3 automation/freunde_trustpilot_0312.py …`, Rückweg `zurueck alles`)
| Was | Wo | Stand |
|---|---|---|
| Trustpilot-Link «Schon bestellt? Bewerte uns auf Trustpilot» | Fusszeile (`sections/footer-group.json`) | live, nofollow, lädt nichts von Dritten |
| Link «Freunde einladen: CHF 5 für beide» | Fusszeile | live |
| Code **FREUND5** | Rabatte | CHF 5 ab **CHF 55** Warenwert, einmal je Kundin, 30 Einlösungen, bis 31.03.2027, nicht kombinierbar, Geschenkkarten ohne Abzug |
| Seite `/pages/freunde-einladen` | Seiten | noindex (`seo.hidden`), Bestellnummer eintragen → persönlicher Link `…/discount/FREUND5?redirect=/pages/freundin-willkommen?utm_…&ref=<Nr>` (teilen / WhatsApp / kopieren) |
| Seite `/pages/freundin-willkommen` | Seiten | noindex, setzt das Warenkorb-Attribut «Empfohlen von» = Bestellnummer der Werbenden |
| AGB + Datenschutz | Richtlinien | Absatz «Rabatt-Codes und Freunde-Aktion» bzw. «Freunde-Aktion»; Sicherungen `agb-vorher.html`, `datenschutz-vorher.html` |

## Warum CHF 55 und nicht 35 (Warenkorb-Test `TEST.md`, ohne Zahlung)
Der Gratisversand-Tarif (ab CHF 50) rechnet **nach** dem Rabatt. Bei Mindestwert 35 wurde ein Korb über CHF 54.90 mit dem Code CHF 2 **teurer** (Versand 7.00 statt 0). Ab CHF 55 bleibt nach den CHF 5 immer ≥ 50. Sechs Fälle (A–F) bestanden: kein Fall teurer, Geschenkkarte ohne Abzug, WELCOME10 + FREUND5 nie zusammen.

## Dankeschön für die Werbende (von Hand, nie automatisch)
1. Die Zeile `FREUNDE:` in der Bestell-Ampel zeigt ⚠️ «Dankeschön fällig», sobald eine Bestellung mit FREUND5 **zugestellt**, **nicht erstattet**, **nicht storniert** ist und eine Empfehlungsnummer trägt.
2. `python3 automation/freunde_trustpilot_0312.py danke <Bestellnr. der Freundin>` prüft (andere Kunden-ID, andere Lieferadresse, höchstens 3 Codes je Person), legt mit `SCHARF=1` den persönlichen Code `DANKE-xxxxxx` an (CHF 5 ab 55, nur für die Werbende, einmal, 60 Tage) und trägt `danke-ledger.tsv` ein. **Bei der ersten Anwendung die userErrors genau lesen** (Code ist ungetestet gegen die Live-API, die Eingabe nutzt `context.customers`).
3. Mail von Hand mit dem Text aus `mail-texte.txt` (Dankeschön). Die Werbende erfährt nie, wer bestellt hat.

## Eiserne Regeln
- **Nie Code, Gutschein oder Geschenk an eine Bewertung koppeln** (Trustpilot verbietet Anreize; UWG Art. 3 Abs. 1 lit. b). Freunde-Aktion und Bewertungsbitte **nie in derselben Mail oder Seite**. Die Review-Mail V4KY2g bleibt rabattfrei.
- Wir schreiben nie Personen an, deren Adresse uns eine Kundin nennt (UWG Art. 3 Abs. 1 lit. o, nDSG). Die Seite sagt das auch.
- Code-Maximum bleibt 15 % (Betreiber-Regel): CHF 5 ab CHF 55 sind 9 %.

## Nur der Betreiber kann (je 1–2 Minuten)
1. **Trustpilot-Profil:** Land von «Vereinigte Staaten» auf «Schweiz» stellen (Einstellungen des Unternehmensprofils).
2. **Optional:** Block E aus `mail-texte.txt` in die Bestellbestätigung setzen (Shopify → Einstellungen → Benachrichtigungen → Bestellbestätigung); die API kann Benachrichtigungsvorlagen nicht ändern.
3. **Entscheid:** Soll «Trusted Shops» (ab CHF 119/Mt + EUR 99 einmalig, 12 Mt) oder das Trustpilot-Sterne-Widget (Plan Plus ab USD 319/Mt, 12 Mt) gekauft werden? Empfehlung: **nein**, mehr als die Monatsmarge (16.5 Bestellungen/Monat).

## Messen / Nachfassen
- 09.12.2026 09:07 UTC: Code-Einlösungen, Seitenaufrufe, Leck-Regel (taucht FREUND5 auf Gutscheinportalen auf? → Limit senken oder Code abschalten).
- 02.01.2027: Bilanz nach 30 Tagen (Einlösungen, Kosten CHF 5 × n, Käufe der Werbenden), Entscheid weiter/aus.

- **Nachmessung 09.12.2026 09:20 UTC:** FREUND5 ACTIVE, **0/30 Einlösungen**; beide Seiten veröffentlicht, Fusszeile mit Trustpilot- und Freunde-Link ✓ (`freunde_trustpilot_0312.py pruefen`). Leck-Suche «FREUND5 Gutschein luxestyle» (Firecrawl, Web): 0 Treffer → kein Leck. ShopifyQL `FROM sessions … landing_page_path IN (/pages/freunde-einladen, /pages/freundin-willkommen)` seit 02.12.: 0 Zeilen (keine Landungen; ein Dataset `page_views` gibt es nicht, Fusszeilen-Klicks sind nicht messbar). Befund: Aktion ruht, nichts geändert. Offen aus der Erinnerung: Trustpilot-Profil-Land (Vereinigte Staaten → Schweiz), Betreiber-Klick.
