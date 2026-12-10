# Entscheidungen

## M1

Das Teilprojekt läuft separat von den produktiven Node-Werkzeugen. Der Python-Client übernimmt deren Regeln für GraphQL-Kosten und liefert Bulk-Zeilen fortlaufend. Die Kommandozeile nutzt standardmässig einen simulierten Shopify-Transport.

## M2

Die lokale Datenbank und das Archiv liegen im gewählten Arbeitsordner unter `.luxestyle-growth/`. Der Zustand einer neuen Datei wird beim Undo durch Archivieren wiederhergestellt. Bei zwischenzeitlichen Änderungen stoppt der Rückweg vor dem Überschreiben.

## M3

Die Angebotsanalyse liefert eine gemeinsame, deterministische Fokusauswahl. Der Bericht ist ein einzelnes Schreibziel. Das Lesen vieler Eingabedatensätze verbraucht das Schreiblimit nicht. Folgekanäle zählen erzeugte Inhalte oder exportierte Produkte.

## M4

Redaktionelle Vorlagen liegen im Python-Paket, damit installierte Wheels sie auch ausserhalb eines Git-Checkouts finden. Der Verweis `templates/` im Projekt führt zur selben Quelle. Fehlende Pflichtvariablen brechen das Rendering ab. HTML-Inhalte werden vor der Ausgabe maskiert.

## M5

Jede Quelldatei ist genau einem Markt und einem Ziel zugeordnet. Nur freigegebene Varianten für diesen Markt kommen hinein. Eine fehlende GTIN wird mit belegter Marke und Hersteller-MPN überbrückt. Eine eigene SKU ist keine Hersteller-MPN. Nur die bestätigte Nichtvergabe erlaubt `identifier_exists=false` beziehungsweise die vom Ziel verlangte Darstellung. Ungeklärte Fälle stehen in der Fehlerliste.

## M6

Die Willkommens-, Abbruch- und Rückgewinnungsserien werden lokal als Spezifikation und responsives HTML erzeugt. Der Betreiber kann die Entwürfe in Klaviyo prüfen. Einwilligung und Kaufstatus sind vor jedem einzelnen manuellen Einsatz erneut zu prüfen. Anlassdaten sind freiwillig. Rabattversprechen benötigen eine separat belegte Kalkulation.

## M7

Social-Entwürfe bleiben bis zur manuellen Prüfung von Bild, Film und Rechten als Draft markiert. Instagram und TikTok erhalten eigene UTM-Parameter. In Captions führt der Aufruf über das bestätigte Bio-Ziel. Eine Lücke wird im Kalender ausgewiesen, falls eine Wiederholung im Sperrzeitraum oder ein unbelegter Beitrag nötig wäre.

## M8

Die Berechnung erstellt eine lokale Rabattcode-Spezifikation. Das Konzept beschränkt die Einlösung auf das kalkulierte Sortiment, den ersten bezahlten Kauf und belegte, unterschiedliche Haushalte. Der Betreiber gibt die tatsächlichen Einmalkennungen frei. Rohwerte für den Adressabgleich sind ausschliesslich für den lokalen Vergleich vorgesehen.

## M9

Der private Bearbeitungsstand einer Einladung liegt in der lokalen SQLite. Ausserhalb der Datenbank erscheinen lediglich zusammengefasste Angaben und die Anleitung zum manuellen BCC-Versand. Ein erneuter Lauf darf einen offenen Vorgang weder duplizieren noch als versandt werten.

## M10

Öffentliche Organisationsseiten und die Eignung für eine Zusammenarbeit werden manuell geprüft. Recherchevorlagen enthalten keine gesammelten persönlichen Adressen. Der Betreiber entscheidet für jeden Entwurf und jede Plattform einzeln. Der Standort Belp belegt die Unternehmensadresse. Eine Berechtigung für ein Google-Unternehmensprofil erfordert einen zusätzlichen Beleg für persönlichen Kundenkontakt.

## M11

Kampagnen werden ausschliesslich als lokale Textdateien vorbereiteter Anzeigen ausgegeben. Jeder Entwurf enthält den pausierten Status und den Freigabehinweis. Der Break-even-ROAS ergibt sich aus nachvollziehbarem Nettoumsatz und Deckungsbeitrag vor Werbung. Ein unvollständiger Kostennachweis lässt den konkreten Budgetvorschlag offen.

## M12

Kanalumsatz basiert auf bezahlten Nettowarenwerten und freigegebenen Einstiegsdaten. Ohne Tracking-Einwilligung trägt der Umsatz zur nicht zugeordneten Summe bei. Ein bekannter Nullbetrag bei den Kosten und eine fehlende Kostenangabe haben unterschiedliche Bedeutungen. Experimentvarianten werden vor der Auswertung mit Hypothese, binärer Zielgrösse, Enddatum und Mindeststichprobe festgelegt. Die Berechnung nutzt anonyme Summen.

## M13

Der Wochenbericht verwendet sieben Kalendertage bis zum Datenstand in Europe/Zurich. Besucheranteile setzen eine belegte gemeinsame Kohorte mit Einwilligung voraus. Die historische Wiederkäuferquote ist als solche bezeichnet. Bereits gespeicherte Feeddateien werden bevorzugt geprüft. Social und E-Mail zeigen den Umfang der lokalen Entwürfe.

## M14

GitHub Actions erhält Leserechte für den Code. Ein Kalenderlauf erzeugt einen Bericht aus den synthetischen Daten, der manuelle Beispiellauf erfordert eine exakte Bestätigung. Private Daten werden lokal ausgewertet. Ein Widerruf durch eine Person gilt für alle ihre offenen Einladungen. Für eine spätere Freigabe braucht es einen neuen, belegten Double-Opt-in. Unbekannte frühere Dateiinhalte erscheinen im Diff maskiert. Die Rückstellung verwendet den exakten Vorzustand aus SQLite.
