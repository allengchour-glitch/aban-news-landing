# DE-Test: unabhängige Prüfung (17.12.2026)

Der Prüfer hat alles selbst gemessen und die Bauberichte nicht übernommen. Er hat nichts in Shopify geschrieben, CJ nicht aufgerufen, keine Mail gesendet und nichts committet.

## 1. Kann jemand aus DE kaufen? NEIN

- Admin `markets`: «Deutschland (Test)» `de-test` hat Status **DRAFT** und `enabled:false`, Region [DE], EUR. «Switzerland» `ch` ist **ACTIVE** mit [CH, LI]. Weitere Märkte gibt es nicht, auch kein «International».
- `shop.enabledPresentmentCurrencies` = [CHF].
- `shop.shipsToCountries` enthält DE. Das kommt von alten Lieferzonen (General «International» ROW 15.00, Gelato-Profile «DE Zone»/«EU Zone») und war schon vor dem Lauf so. Ohne aktiven Markt ist DE an der Kasse nicht wählbar.
- Storefront-Probe (`de_storefront_probe.py`, eigener Lauf): Im DE-Kontext kommen CH/CHF, `availableCountries` [CH, LI] und Markt `ch`. Ein DE-Warenkorb hat Menge 0 (MERCHANDISE_OUT_OF_STOCK), Summe 0.00 und **keine Versandoption**.
- DE-Katalog 228744364423 ist DRAFT. Die Publikation 412380397959 hat `autoPublish:false` und 0 Produkte. Preisliste 54021292423: EUR, +19 %, 0 Festpreise. Der Tag `markt-de-test` steht an 0 Produkten.

## 2. CH/LI unverändert: JA

- General profile: Domestic CH «Standard» 4.90 (0–49.99) aktiv und «Kostenloser Versand» ab 50 aktiv; die beiden alten 45er-Regeln sind inaktiv. Liechtenstein «Standard Liechtenstein» 14.90, International ROW 15.00.
- Abgleich der ersten 10 Lieferprofile mit `sicherung/deliveryProfiles_alle_vorher.json`: 111 von 111 Tarifen sind gleich. Die 7 «Unterschiede» sind Gelato-«Worldwide Zone»-Tarife. Die Sicherung hat nur 15 Zonen je Profil gelesen und diese Zonen deshalb gar nicht erfasst. Das ist eine Lücke der Sicherung, keine Änderung im Shop. **Offen:** Die Sicherung ist bei Profilen mit mehr als 15 Zonen unvollständig.
- Storefront: Ein CH-Korb mit CHF 199.90 ergibt «Kostenloser Versand» 0.00 (CH 4.90 und LI 14.90 belegt der Bauer, der Tarif steht im Admin).

## 3. Code

- `markt_de_sortiment.py --selbsttest`: SELBSTTEST OK. `cj_order_engine.py --selbsttest`: SELBSTTEST OK (alle CH-Altfälle und 8 DE-Fälle).
- Diff `cj_order_engine.py` gelesen. Der CH/LI-Pfad bleibt gleich: Der DE-Block läuft nur bei `countryCodeV2 == "DE"`, und die Drohnen-/Standard-Linienwahl bleibt bei `de_steuer is None` unverändert. `LAENDER.get(land, DE_LAND)` ergibt für CH/LI dieselben Werte. Der Test prüft, dass ein CH-Body kein `iossType` trägt. DE ohne Schalter wird gemeldet und nicht an CJ geschickt (Test grün).
- Mutationsproben (danach zurückgesetzt, Prüfsummen beider Dateien danach wieder OK):
  - Preisgrenze «unter-chf20» entfernt: Selbsttest wird ROT («FEHL NEIN unter-chf20»).
  - `iossType` 1 zugelassen: Engine-Selbsttest wird ROT.
  - EUR-150-Grenze entfernt: Engine-Selbsttest wird ROT.
- Hinweis: Die Wertgrenze vergleicht den Gesamtbetrag inkl. Versand in CHF mit 150 × 0.9326. Das ist strenger als IOSS (dort zählt nur der Warenwert) und deshalb unbedenklich.

## 4. Sortiment-Plan (Stichproben)

- 10 zufällige «ja»-Zeilen (alle Mode): Titel, Gruppe, Preis ≥ 20, leichteste Variante ≤ 500 g und die ,90-Rundung stimmen. 3 davon live gegengelesen (ACTIVE, Preis und Gewicht gleich).
- Zusätzlich alle 8 Gadgets, 8 Uhren und 6 Schmuckstücke geprüft. Die Uhren sind alle Automatik-Uhren oder Armbänder ab CHF 30.
- **Fehlgriffe / fraglich:**
  - «Antiker Bronze Drache mit Kugel» läuft als `gadget`, ist aber Deko. Die schwerste Variante wiegt **3'520 g**; die Regel prüft nur die leichteste. Das gehört zu den 1'156 Fällen mit einer Variante über 500 g (Betreiber-Entscheid).
  - «Hunde-Baumwolljacke» steht als Mode im Plan. Das ist Tierbekleidung; passt sie in den Test?
  - Nintendo-Switch-Zubehör (Grip, Hülle, Tasche) ist als Gadget dabei. Eigentlich ohne Strom, liegt aber nahe an der Konsolen-Sperre.
- 10 zufällige «nein» aus der Stichprobe: Alle sind zu Recht ausgeschlossen. Die Grundnamen sind teils schief, das schadet aber nicht, weil der Ausschluss vorsichtig wirkt: «Faltenreduzierende Maske» und «Doppelhaken für Perücken» laufen unter `heikel-tabak` (zusätzlich `gruppe`), «Shapewear-Taillengürtel» unter `erotik` (zusätzlich `ueber-500g`).

## 5. Recherche: 5 Behauptungen nachgeprüft

| Behauptung | Quelle (selbst geöffnet) | Urteil |
|---|---|---|
| Pauschalzoll EUR 3 je Warenposition ab 01.07.2026, auch bei IOSS | BMF AT 3-euro-zoll.html; EU-Kommission «EU Customs Reform» (befristet bis 01.07.2028) | bestätigt |
| EUR 2 «Union Handling Fee» je Warenposition seit 01.11.2026, nicht erstattbar | BMF AT (gleiche Seite); EU-Kommission | bestätigt |
| Widerrufsbutton Pflicht seit 19.06.2026, zweistufig, Eingangsbestätigung | IHK Rheinhessen | bestätigt |
| Nicht-EU-Händler brauchen für IOSS einen in der EU ansässigen Vermittler | EU-Kommission OSS «Register to OSS» / OSS-Seite | bestätigt |
| LUCID kostenlos; Ausland ohne Niederlassung → Bevollmächtigter nötig | verpackungsregister.org | bestätigt, **aber:** Die Seite spricht jetzt von «Hersteller im Sinne der **PPWR**» (Registrierung bis 12.08.2026). Die Recherche argumentiert mit dem VerpackG. Nachtrag in `erkundung_recht.md` §3 gesetzt. |

## 6. Selbst behoben

- `erkundung_recht.md` §3: Nachtrag zur PPWR (siehe oben). Sonst nichts geändert.

## Offen (nicht vom Prüfer zu lösen)

- Gewichtsregel: Die schwerste Variante wird nicht begrenzt (1'156 Produkte, z. B. der Drache mit 3'520 g). Betreiber-Entscheid oder Varianten über 500 g ausschliessen.
- Gruppenzuordnung «gadget» für Deko sowie Tier- und Konsolenzubehör schärfen.
- Shopify rundet EUR-Preise automatisch, aber nicht unbedingt auf ,90. Für die ,90-Regel braucht es Festpreise, oder die Rundungsregel des Markts muss vor dem Start geprüft werden.
- `sicherung/deliveryProfiles_alle_vorher.json` hat nur 15 Zonen je Profil gelesen. Für den Rückweg vollständig neu sichern.
- Telefon-Rückfall und `cj_nachfrage_queue.py` (fest «Switzerland») sind für DE ungeklärt (Bauer hat das selbst vermerkt).
