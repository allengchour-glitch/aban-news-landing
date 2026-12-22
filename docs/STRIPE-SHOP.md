# Stripe-Shop und geschützte Downloads

## Vorhandenen Kaufweg nur lesen

Unter **Actions → Stripe-Shop (autonom) → Run workflow** den Branch
`main` wählen. Die beiden Lesemodi verwenden den Job `pruefen`.

- `workbook-pruefen` bleibt die Vorgabe für das deutsche Audit-Workbook.
- `kaufziele-pruefen` liest die Zahlungslinks mit ihren Kaufpositionen.
  Der Test vergleicht alle verlinkten Angebote beider Shop-Exporte.
  Leere Kaufziele zählen nicht mit. Beide Sprachen müssen vertreten sein.

Im Lauf den gewählten Prüfschritt öffnen. Die Meldung muss die Rückkehr
bestätigen. Bei der Gesamtprüfung die Anzahl je Sprache mit dem Shop
vergleichen. Der jeweils andere Prüfschritt und der Job `shop` müssen
übersprungen sein. Beide Lesemodi lassen Preise und Links unverändert.
Sie bauen keine Pakete und starten kein Deployment.

Bei einer Störung die Ursache klären und danach denselben Lesemodus
erneut wählen. Für eine alte Ausführung vor Einführung der Moduswahl
keinen Wiederholungslauf starten. Dieser würde den alten Abgleich ausführen.

Im Projektordner prüft `python3 -B tools/shop_selfcheck.py` die lokalen
Kataloge und die gespeicherten Zuordnungen ohne Netz. Für einen bestimmten
Artikel lässt sich zusätzlich die aktuelle Stripe-Antwort prüfen.

```sh
python3 -B tools/shop_selfcheck.py --stripe-link ki-sichtbarkeit-audit
python3 -B tools/shop_selfcheck.py --stripe-kaufziele
```

Der Aufruf verwendet den vorhandenen Lesezugang aus `STRIPE_API_KEY`.
Er liest ausschließlich Zahlungslinks. Fehlt im älteren Status die Link-ID,
sucht er zuerst nach der exakten Shopadresse. Die Prüfung umfasst Aktivität
im Live-Modus, Kaufposition, Einmalpreis, Währung, Paketkennung und
sprachlich passende Rückkehrseite mit Bestellkennung. Shopdateien und Konto
bleiben unverändert. Eine Zahlung oder Zustellung ist damit nicht belegt.

Die Gesamtprüfung ordnet die Antworten anhand der exakten Shopadresse
zu und vergleicht vorhandene Link-IDs. Sie prüft auch die Folgeseiten
auf doppelte Treffer. SETZUNG Nach höchstens 20 Seiten zu je 100 Einträgen
endet der Abruf. Sind weitere Seiten angekündigt, bleibt das Ergebnis offen.

| Exitcode | Bedeutung beim Lesetest |
| --- | --- |
| 0 | Alle ausgewählten Kaufziele stimmen mit der Stripe-Antwort überein. |
| 1 | Eine Prüfung ist fehlgeschlagen. Die gemeldete Zuordnung kontrollieren. |
| 2 | Der Quellenabruf ist offen. Nach Klärung des Zugangs oder Ende der Störung denselben Lesemodus erneut ausführen. |

Bei Drosselung stoppt der Abruf. Für die Prüfung keinen schreibenden
Shop-Abgleich starten und keine Schlüssel in die Kommandozeile eintragen.

## Wie es funktioniert
1. Nur mit der ausdrücklichen Auswahl `shop-abgleichen` kann ein neuer
   Handlauf von `stripe-shop.yml` Produkte, Preise und Links anlegen
   oder ersetzen. `automation/stripe_sync.py` prüft die
   Stripe-Antwort vor der Übernahme eines neuen Links und vor dem Abschalten
   des bisherigen Links. Bei einer Abweichung bleibt der alte Status erhalten.
   Den schon angelegten Link vor einem erneuten schreibenden Lauf im Konto prüfen.
2. Auch ohne Schlüssel schreibt der Abgleich lokale Exporte. Bestehende
   Angebote mit unverändertem Preis werden dabei nicht erneut bei Stripe gelesen.
3. Der Seitenbau erzeugt die geschützten ZIPs. Der Shop zeigt die eingebetteten
   Karten und lädt den aktuellen Katalog nach.
4. Nach der Rückkehr prüft `functions/api/kit-download.js` die Zahlung,
   die Paketkennung der Sitzung und die Verfügbarkeit der Datei.

## Voraussetzungen

Der Abgleich und die Download-Funktion benötigen Zugriff auf dasselbe
Stripe-Konto. Paketbau und Download-Funktion benötigen denselben
`DOWNLOAD_SALT`. Zugangsdaten bleiben in der jeweiligen Umgebung.
Beim Einzelcheck genügt lesender Zugriff auf die Zahlungslinks.

## Ehrlich
- Auslieferung ist **soft-gated**: Download-Link wird erst nach verifizierter Zahlung gezeigt, der
  Dateiname ist gehasht/unrätbar. Hartes DRM gibt es bei statischem Hosting nicht — für €12-Kits ok.
  Maximale Sicherheit später: Dateien in Cloudflare R2 + signierte URLs (Ausbau).
- Stripe ist **kein** Merchant of Record → bei dir (CH, MwSt-frei) unkritisch; bei EU-Umsatzschwellen
  ggf. später Steuer prüfen. Lemon Squeezy (MoR) bleibt die Alternative, wenn du das auslagern willst.
- Stripe-Gebühr ~1.5–2.9 % + fix pro Transaktion.

## Prüfung der Auslieferung

Im Seitenbau gleicht `python3 -B tools/shop_selfcheck.py --deploy` bei
vorhandenem `DOWNLOAD_SALT` die ZIP-Zuordnungen mit der fertigen Ausgabe
ab. Die Rückkehrseiten lassen sich mit `node functions/_kit_download.test.mjs`
und simulierten Zahlungsantworten prüfen.
