---
tags: [falle, teuer-gelernt]
quelle: GEDAECHTNIS-JOURNAL.md Welle 1 (07.12.2026)
gelernt: 2026-12-07
---
# Tag entfernen allein haelt nicht - alle Schreiber lesen dieselbe Regeldatei

07.12.2026 Welle 1 (E9): zwei aufblasbare Erwachsenen-Puppen standen in «Kinder & Baby» und auf Kinderkanaelen. Tags entfernen haette nur bis zum naechsten Lauf gehalten: kategorie_rein_2.py (Aufseher, 24 h) zaehlt den Typ «Spielzeug & Spiele» als Kern und setzt kat-kinder-baby neu, shop_kanal_luecke.mjs zieht die Shop-App nach, beide Importer vergeben die Tags beim Anlegen. Loesung: EINE Regeldatei (automation/erwachsenen_puppe.regex), die alle Schreiber lesen, plus Wache --pruefen. Regel: bei jeder Klassen-Korrektur zuerst fragen «wer setzt es wieder?» und die Regel an der Quelle aller Schreiber verankern; Test mit Mutationsprobe. Latente Falle dabei: Skripte, die engine_keepalive nach /tmp spiegelt, finden Nachbardateien (.regex) nicht - Pfad-Rueckfall auf das Repo.

Verwandt: [[Hypothese-mit-Datum]]
