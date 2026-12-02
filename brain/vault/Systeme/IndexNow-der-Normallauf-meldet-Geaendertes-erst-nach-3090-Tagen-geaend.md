---
tags: [system]
quelle: automation/indexnow_melden.py --urls
gelernt: 2026-12-02
---
# IndexNow: der Normallauf meldet Geändertes erst nach 30/90 Tagen — geänderte Seiten sofort mit --urls melden (02.12.2026)

indexnow_melden.py meldet Seiten erst nach WIEDER_TAGE (Kollektionen/Artikel 30 T, Produkte 90 T) erneut; updatedAt taugt nicht als Auslöser, weil Preislauf und Bestandsabgleich täglich zehntausende Produkte anfassen. Wer gezielt Seiten ändert (Titel, Text, Entwurf), ruft python3 automation/indexnow_melden.py --urls products/<handle> collections/<handle> auf (Ledger-Eintrag wie im Normallauf). Google nutzt IndexNow nicht; für Google bleibt nur der Betreiber-Klick 'Indexierung beantragen' (~10/Tag, inspect_urls liefert die Direktlinks mit je Abruf wechselndem id-Token). Kandidaten vor dem Anbieten per Admin-API auf ACTIVE/veröffentlicht prüfen (2 von 5 Runde-4-Kandidaten waren DRAFT).

Verwandt: [[Hypothese-mit-Datum]]
