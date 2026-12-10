# Auftrag für die lokale Claude-Sitzung auf dem PC (Stand 10.12.2026)

Betreiber-Wort: «krasse Automation und Kundengewinnung, egal wie». Das gilt innerhalb dieser Grenzen. Der Shop ist LuxeStyle CH (luxestyle.ch).

## Vorab (2 Minuten)
1. Im Ordner `aban-news-landing`: `git fetch origin claude/luxestyle-status-tztnn1` und `git checkout claude/luxestyle-status-tztnn1`, dann `git pull`.
2. Lies `CLAUDE.md` (Regeln und Stand), danach `dropship/AUTONOMER-MODUS.md` §9 und §10.
3. Die Cloud-Sitzung (Sonnet) im Drosselmodus macht Messen und Shop-Pflege. Du auf dem PC hast, was sie nicht hat: den eingeloggten Browser (Brave/Chrome) und mehr Rechenzeit. Nutze genau das.

## Harte Grenzen (nie überschreiten, auch nicht bei «egal wie»)
- Keine Zahlungen, keine Werbebudgets erhöhen, keine Kreditkarte benutzen.
- Keine gekauften oder erfundenen Bewertungen, keine Fake-Konten, kein Massen-Spam an Gruppen, Foren oder Fremde, keine Werbung in Kommentaren fremder Beiträge.
- Keine Mails an Kunden ohne Einwilligung und ohne den Betreiber. Fortura-Mails nur an info@fortura.ch.
- Keine Creator-Anfragen und keine Videos mit eigenem Gesicht (Betreiber 06.10.).
- Social: nur Videos und Karussells, keine Einzelbilder, keine Bild-Storys (`dropship/_social_formate_aus.txt`). Nie dasselbe Produkt oder Video doppelt posten (Ledger `automation/reels_seed.csv`, `post_guard.mjs`).
- Keine Heilversprechen, keine Klingen/Waffen, kein «Swiss made», kein «wasserdicht» ohne Beleg.
- Persönliche Daten (Kundennamen, Adressen, Mails) nie ins Repo, nie in Berichte.
- Kein `git stash`, kein Force-Push. Pushe nur auf `claude/luxestyle-status-tztnn1`.

## Aufgaben, nach Wirkung sortiert
Miss vorher, ändere, miss nachher (Skill `messgeraet-zuerst`). Jede Aufgabe: Ergebnis in einer Zeile in `dropship/pc-1012/BERICHT.md`.

1. **Preisvergleich und Marktplätze:** prüfe, wo LuxeStyle kostenlos gelistet werden kann (toppreise.ch, Google Shopping ist schon da, Preisvergleichsportale der Schweiz). Melde den Shop dort an, wenn es gratis ist und der Feed-Weg klar ist. Der Feed kommt aus Shopify.
2. **Google Unternehmensprofil:** in Opus Growth steht «Aufmerksamkeit nötig». Öffne das Profil im Browser, behebe, was Google verlangt, und lege 1 Beitrag pro Woche mit einem Angebot an (nur belegte Preise).
3. **TikTok, Pinterest, YouTube Shorts per Browser:** die Videos in `automation/reels_seed.csv` mit Status `ready` über den Browser hochladen, wo die API fehlt (TikTok Studio: tiktok.com/tiktokstudio/upload). Ledger sofort nachführen. Hashtags und Hooks aus `automation/SECOND-BRAIN.md`.
4. **Warenkorb-Abbrecher:** die Klaviyo-Abläufe «Abandoned Checkout · 1 Std» und «Warenkorb-Erinnerung · 4 Std» sind live. Prüfe im Klaviyo-Konto, ob Mails wirklich rausgehen (Sendungen, Öffnungsrate) und ob der Betreff und der Text überzeugen. Verbessere Text und Zeitpunkt, nichts Neues an Kundenlisten senden.
5. **Landeseiten für Anzeigen:** miss mit `tools/shop_conversion.mjs --standard` die Kaufstrecke auf dem Handy und behebe das grösste Hindernis (Ladezeit, fehlende Versandinfo, Zahlarten). Nur Theme-Änderungen mit Sicherung und Rücklesen.
6. **Automation:** finde die drei Handgriffe, die der Betreiber noch täglich macht (Index-Anträge in der Search Console, Social-Uploads, Klickliste-Haken) und baue für jeden ein Browser-Skript mit Playwright, das mit dem eingeloggten Profil läuft. Test an einem Fall, dann Meldung.
7. **Messung:** richte in `tools/` ein Skript ein, das täglich eine Zeile liefert: Besucher, Warenkörbe, Käufe, Quellen. Quellen: Shopify, GA4 (Property 561291627), Google Ads, Microsoft Ads. Kauf-Pixel «LuxeStyle Kaufmessung» ist seit 10.12. live; prüfe, ob `purchase` bei der nächsten Bestellung in GA4 ankommt.

## Abschluss
Schreibe `dropship/pc-1012/BERICHT.md` (je Aufgabe: gemacht / nicht gemacht / warum, mit Vorher-Nachher-Zahl), committe und pushe. Antworte dem Betreiber in höchstens 3 Zeilen und nenne, was nur er tun kann.
