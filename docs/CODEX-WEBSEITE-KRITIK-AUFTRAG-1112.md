# Auftrag an Codex: Optische Kritik an luxestyle.ch · 11.12.2026

Betreiber 11.12.: «codex kritik holen für webseite, aber nur optisch».

## Rahmen (hart)
- **Nur ansehen und kritisieren.** Nichts im Shop, im Theme, in Produkten oder im Repo-Code ändern. Kein Schreiben in Shopify.
- **Nur Optik:** Layout, Abstände, Schrift, Farben, Bilder, Reihenfolge der Blöcke, Lesbarkeit, Knopf-Grösse, Wirkung auf dem Handy. Kein SEO, keine Preise/Texte-Inhalte, keine Technik.
- Handy zuerst (390 × 844 px), danach Desktop 1440 px.

## Seiten (je 1 Blick von oben nach unten)
1. Startseite `https://luxestyle.ch/`
2. Eine Kollektion mit vielen Produkten, z. B. `/collections/neu-eingetroffen`, und eine kleine, z. B. `/collections/kuscheldecken-winter`
3. Eine Produktseite mit Varianten, z. B. `/products/tasse-zum-selbstgestalten`, und eine einfache, z. B. `/products/luxestyle-gutschein`
4. Warenkorb (Produkt einlegen) und Kasse-Beginn
5. Ein Ratgeber-Beitrag, z. B. `/blogs/ratgeber/geschenke-fuer-kaffeeliebhaber`

## Wie ansehen
- Öffentliche Seite mit einem Browser ausserhalb dieses Containers ansehen (unsere Container-IP bekommt eine alte Cache-Kopie; siehe `CLAUDE.md` «Storefront nicht prüfbar»). Nach Änderungen im Shop gilt nur, was ein echter Besucher sieht.
- Cookie-Banner annehmen, bevor du urteilst.
- Screenshots in Bildschirmhöhen (nicht als 21'000-px-Bild); Messgeräte `tools/seiten_blick.mjs`, `tools/shop_conversion.mjs` dürfen für Zahlen helfen, die Kritik bleibt optisch.

## Abgabe
Datei `dropship/codex-social/antwort/CODEX-WEBSEITE-KRITIK-1112.md` mit:
1. **Gesamteindruck** in 3 Sätzen (wirkt das wie ein vertrauenswürdiger Schweizer Shop? ja/nein, warum).
2. **Höchstens 10 Befunde**, nach Wirkung sortiert. Je Befund: Seite · was stört (1 Satz) · Wie es besser aussähe (1 Satz) · Handy oder Desktop · Aufwand klein/mittel/gross.
3. **Was gut ist** (höchstens 3 Punkte, damit es nicht kaputtgeht).
4. Screenshot-Dateien daneben unter `dropship/codex-social/antwort/webseite-kritik-1112/`.

Der Betreiber bekommt von Claude höchstens 3 Zeilen; die Datei ist der Beleg. Umgesetzt wird nichts, bevor der Betreiber entscheidet.
