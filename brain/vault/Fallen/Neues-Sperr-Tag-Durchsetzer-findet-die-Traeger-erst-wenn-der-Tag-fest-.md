---
tags: [falle, teuer-gelernt]
quelle: Session
gelernt: 2026-12-05
---
# Neues Sperr-Tag: Durchsetzer findet die Träger erst, wenn der Tag fest in der Suchliste steht

05.12.2026, Klasse «Desinfektion/Sterilisation»: 70 Produkte wurden mit dem neuen Tag google-kanal-desinfektion versehen, der Durchsetzer lief sofort weiter (20 s Wartezeit), fand aber nur die 14 reinen Werbekanal-Träger (Suche nach dem festen Satz ALLE_WERBEKANAELE), nicht die 56 Google-Träger: kandidaten() baut seine Tag-Suche aus AUSSCHLUSS_TAGS + PRAEFIX_SUCHTAGS + dem Verzeichnis productTags, und das Verzeichnis kannte das neue Tag auch 4 Minuten später nicht (35 Suchtreffer, 0 Treffer, kein Fehler). Fix: das Tag fest in PRAEFIX_SUCHTAGS eintragen (Lauf 3: 56 gefunden). Regel für jede neue Sperr-Klasse: Tag-Name in die feste Suchliste, nicht auf das Tag-Verzeichnis oder die 20 s Wartezeit vertrauen; danach NACHMESSEN (Träger je Kanal zählen), nicht dem «0 Fehler» der Ausgabe glauben. Zweite Lehre: Texte gesperrter Klassen NICHT in die globale ERSATZ-Tabelle der heilversprechen_wache schreiben, wenn dieselbe Zeile bei anderen Produkten die Funktion beschreibt («Funktion: Sterilisation» bei UV-Boxen); stattdessen Skript je Handle mit Sicherung und Rückweg (desinfektion_texte_0512.py).

Verwandt: [[Hypothese-mit-Datum]]
