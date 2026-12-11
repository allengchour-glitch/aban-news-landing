# Auftrag an Codex: Kritik an luxestyle.ch (alles, Schwerpunkt Unterkategorien) · 11.12.2026

Betreiber 11.12.: «codex kritik holen für webseite», zuerst «nur optisch», dann erweitert auf «alles», **«hauptsach unterkategorien besser»**.

## Rahmen (hart)
- **Nur ansehen und kritisieren.** Nichts im Shop, im Theme, in Produkten oder im Repo-Code ändern. Kein Schreiben in Shopify.
- **Jetzt alles erlaubt zu beurteilen:** Optik (Layout, Abstände, Schrift, Farben, Bilder, Reihenfolge, Lesbarkeit, Knopf-Grösse, Handy), Texte, Bedienbarkeit, Vertrauen, Kaufweg. Nur beurteilen, nicht umsetzen.
- **SCHWERPUNKT Unterkategorien (60 % der Kritik):** Wie findet eine Besucherin von «Damen» zu «Damenschuhe → Stiefel»? Beurteile: (a) Hauptmenü und mobiles Menü (Tiefe, Beschriftung, Reihenfolge, Platz), (b) Kategorie-Seiten: werden Unterkategorien als Kacheln/Chips oben gezeigt oder muss man scrollen?, (c) Brotkrumen und «zurück zur Oberkategorie», (d) Filter und Sortierung (Reihenfolge, Verständlichkeit, Handy), (e) doppelte oder verwirrende Kategorien (z. B. «Damenschuhe», «Damen-Schuhe», «Schuhe»: gleiche Sache mehrfach?), (f) zu grosse Kategorien (> 5'000 Produkte ohne Unterteilung), (g) leere oder fast leere Unterkategorien.
- Kein SEO und keine Preise; Technik nur, wenn sie die Navigation sichtbar stört.
- Handy zuerst (390 × 844 px), danach Desktop 1440 px.

## Seiten (je 1 Blick von oben nach unten)
1. Startseite `https://luxestyle.ch/`
2. Kollektionen und ihre Unterkategorien: `/collections/damen-mode`, `/collections/damenschuhe` (und `/collections/damen-schuhe`, `/collections/schuhe`), `/collections/schuhe-stiefel`, `/collections/schmuck-uhren`, `/collections/beauty-pflege`, `/collections/neu-eingetroffen`; dazu eine kleine, z. B. `/collections/kuscheldecken-winter`. Auch das Hauptmenü auf dem Handy.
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
2. **Höchstens 12 Befunde**, davon mindestens 7 zu Unterkategorien/Navigation, nach Wirkung sortiert. Je Befund: Seite · was stört (1 Satz) · Wie es besser aussähe (1 Satz) · Handy oder Desktop · Aufwand klein/mittel/gross.
3. **Was gut ist** (höchstens 3 Punkte, damit es nicht kaputtgeht).
4. Screenshot-Dateien daneben unter `dropship/codex-social/antwort/webseite-kritik-1112/`.

Zusätzlich ein **Soll-Bild der Kategorie-Struktur** (Baum: Oberkategorie → Unterkategorien, höchstens 3 Ebenen, mit Namen), damit Claude danach Menüs und Kollektionen gezielt umbauen kann.

Der Betreiber bekommt von Claude höchstens 3 Zeilen; die Datei ist der Beleg. Umgesetzt wird nichts, bevor der Betreiber entscheidet.
