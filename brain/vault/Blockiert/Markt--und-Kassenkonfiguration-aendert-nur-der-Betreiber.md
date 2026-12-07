---
tags: [erledigt, markt, liechtenstein]
quelle: Journal 2026-09-19 · 🇱🇮 Die Änderung ist nicht durchgegangen
gelernt: 2026-09-22
---
# Markt- und Kassenkonfiguration ändert nur der Betreiber

**ERLEDIGT — Gegenmessung 06.12.: Markt = CH + LI, Zone Liechtenstein CHF 14.90.**

Gemessen 06.12.2026 23:55 UTC bis 07.12.2026 00:40 UTC über die Admin-API (nur lesend): `markets` → «Switzerland» (Handle `ch`), Status ACTIVE, Regionen [CH, LI]; `deliveryProfiles` → «Allgemeines Profil» hat die Zone «Liechtenstein» [LI] mit der aktiven Methode «Standard Liechtenstein» zu CHF 14.90 (neben «Domestic» CH: Standard CHF 7.00 und Kostenloser Versand). Die damalige Lücke (CH 2 Versandoptionen, LI 0) ist geschlossen. Freigabe und Änderung per API am 09.10. («ändere per api», CLAUDE.md); Rechtstexte und die Wächter `liefergebiet_text_wache.py` und `versand_transit_wache.py` seit 10.10. Gemessen wurde die Konfiguration, kein Warenkorb im Land LI (`cartCreate @inContext` braucht die Storefront-API).

## Stand 22.09.2026 (Historie — überholt)

Der Shop verspricht in 13 sichtbaren Texten Lieferung nach Liechtenstein; gemessen mit cartCreate @inContext(country: LI): CH 2 Versandoptionen, LI 0 (CH-Kanarienvogel lief zuerst). marketUpdate mit regions [CH, LI] wurde von der Sicherungsschicht als «Modify Shared Resources» abgelehnt — dasselbe über ein anderes Werkzeug zu tun wäre eine Umgehung. Weg: COWORK-BEFEHL Punkt 5 mit Admin-Links und der Warnung, dass die Länderliste ERSETZT wird, Alternative «LI streichen». Die Wache liechtenstein_gesperrt() prüft den Zustand (Marktregionen), nicht eine Quittungsdatei, und schweigt bei kaputter Abfrage — nichts gemessen heisst nicht alles gut.

Verwandt: [[Hypothese-mit-Datum]]
