# Die ersten 30 Tage mit LuxeStyle Growth

Die Befehle zeigen standardmässig eine Vorschau mit Beispieldaten. Für die Arbeit am Shop wählst du mit `--daten` deinen geprüften lokalen SQLite-Datenstand und mit `--arbeitsordner` einen privaten Ordner. Lies den Diff, bevor du mit `--apply` Entwürfe lokal speicherst. Als Betreiber gibst du Veröffentlichungen und Kontakte einzeln frei.

## Tage 1–5 · Kostenlose Shopping-Einträge

Erstelle mit `luxestyle-growth analyse angebot` die Ausgangslage. Prüfe mit `luxestyle-growth feeds bauen --ziel alle` die geplanten Exporte für Google, Microsoft und TikTok. Speichere die geprüfte Auswahl lokal. Mit `luxestyle-growth feeds validieren --ziel alle` kontrollierst du die gespeicherten Dateien im Arbeitsordner.

**Abnahme.** Für jede exportierte Variante stimmen Bild, Variantenlink und CHF-Preis. Die Versandregeln beziehen sich auf CH und LI. Jeder ungeklärte Herstellerbezug steht im Fehlerbericht. Vor einer manuellen Übergabe an ein Merchant Center muss die Validierung der exportierten Dateien erfolgreich sein. Festgestellte und ausgeschlossene Fälle pro Ziel protokollieren.

## Tage 6–9 · Anmeldung und E-Mail-Serien

Öffne `luxestyle-growth email plan`. Prüfe zuerst Pop-up, Footer und Checkout. Jedes Einwilligungsfeld startet leer. Danach lies die drei Willkommensmails und die zwei Warenkorbmails inklusive ihrer Austrittsbedingungen.

**Abnahme.** Für alle fünf Nachrichten sind Abmeldelink und Impressum vorhanden. Bei fehlender Bestätigung, fehlender Quelle oder Widerruf bleibt der Versand gesperrt. Ein abgeschlossener Kauf beendet die Warenkorbserie. Nach der Betreiberfreigabe lassen sich bestätigte Anmeldungen im Verhältnis zu den einwilligungsbasiert erfassten Besuchen auswerten. Unbekannte Werte bleiben offen.

## Tage 10–15 · Zehn SEO-Seiten

Gruppiere Produkte mit `luxestyle-growth seo keywords`. Plane mit `luxestyle-growth seo inhalte --anzahl 10` zehn Seiten um die belegten Schweizer-Lager-Bestseller. Prüfe mit `luxestyle-growth seo sitemap-check` die internen Links und leere Kollektionen.

**Abnahme.** Prüfe für jede der zehn Seiten Fokusartikel, Variante, Originalbild, Lieferland, Metadaten und strukturierte Angaben. Bei zu wenigen geeigneten Produkten zeigt der Kapazitätsbericht die offene Anzahl. Nach manueller Veröffentlichung kannst du die URLs und später die tatsächlich gemeldeten Impressionen oder Klicks aus der Search Console getrennt erfassen.

## Tage 16–20 · Social-Kalender über 30 Tage

Erzeuge den Kalender mit `luxestyle-growth social planen --tage 30`. Gleiche die Beiträge je Kanal mit dem vorhandenen Metricool-Plan ab. Prüfe das Produkt, die Rechte am Material, das Ziel im Profil und den UTM-Link vor einem manuellen Import.

**Abnahme.** Der Kalender umfasst 30 Kalendertage. Zähle geeignete Entwürfe und offene Tage je Kanal. Die Rotation respektiert das Wiederholungsfenster. Ein Klick oder eine Ansicht belegt noch keinen Kauf.

## Tage 21–25 · Bewertungen und Vertrauen

Prüfe mit `luxestyle-growth bewertungen planen` die berechtigten Bestellungen und die Texte zur Rückgabe, Lieferung und Kontaktaufnahme. Nutze die lokale BCC-Anleitung erst nach Betreiberfreigabe. Vermerke einen tatsächlich erfolgten manuellen Versand über die private Referenz.

**Abnahme.** Für jede vorgeschlagene Einladung sind Zustellung, Wartezeit, Einwilligung und offener Einladungsstatus belegt. Ein zweiter Lauf darf keine erledigte Einladung erneut vorschlagen. Auf den Shopseiten sind Kontakt und Rückgaberegel auffindbar.

## Tage 26–30 · Empfehlung und Monatsentscheid

Prüfe `luxestyle-growth empfehlung entwurf --help` und trage für `luxestyle-growth empfehlung entwurf` die belegten Fixkosten und die variable Kostenquote ein. Prüfe beide Vorteile, Mindestbestellwert, Ablauf und Ausschluss der Kombination mit anderen Codes. Ein Start des Programms erfordert die Freigabe des Betreibers.

**Abnahme.** Ein qualifizierter erster Kauf und die Prüfung auf Selbstempfehlung gehören zum Fallnachweis. Beide Vorteile müssen die belegten Kosten und `MIN_MARGE` decken. Mit `luxestyle-growth analyse attribution` und `luxestyle-growth bericht woechentlich` vergleichst du Nettoerlös, Kosten, Neukunden und Datenlücken. Finanzielle Wirkung ist nur für die passenden Zeiträume und die erfassten Kanäle ausweisbar. Ein Werbebudget kommt erst infrage, wenn der Break-even-ROAS aus nachgewiesener Marge und Kosten belastbar ist und der Betreiber ausdrücklich zustimmt.
