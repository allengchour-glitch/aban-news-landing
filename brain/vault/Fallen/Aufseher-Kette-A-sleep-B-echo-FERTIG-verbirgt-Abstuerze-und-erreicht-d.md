---
tags: [falle, teuer-gelernt]
quelle: GEDAECHTNIS-JOURNAL.md 01.12.2026 🧹
gelernt: 2026-12-01
---
# Aufseher-Kette A && sleep && B; echo FERTIG verbirgt Abstuerze und erreicht den Messschritt nie

Der Such-Boost-Block rief 'Selbsttest && scharf && sleep 3600 && --messen; echo FERTIG' auf. (1) echo FERTIG stand hinter dem Semikolon und kam auch nach einem Throttled-Abbruch (27.11., 29.11., 01.12.: je 3 Minuten, Traceback, FERTIG) — absturz_nachholen() liest 'FERTIG nach dem Fehler' als 'nachgeholt und sauber beendet' und holte nie nach. (2) Die Messung hing an sleep 3600 im selben Prozess; der Container startet ~stündlich neu, die Kette erreichte --messen nie (Ampel 'Such-Boosts seit 40 T nicht gemessen'). Regel: ein Aufseher-Lauf ist ein kleines Skript, das FERTIG nur im Erfolgszweig schreibt (sonst 'ABBRUCH … Error'), und ein Messschritt ist ein EIGENER Lauf mit eigenem Log, den der Aufseher nach Alter des Vorlaufs startet — nie ein Schlafen in der Kette. Vorlage: automation/such_boost_lauf.sh + such_boost_messen_lauf.sh.

Verwandt: [[Hypothese-mit-Datum]]
