---
tags: [falle, teuer-gelernt]
quelle: Sitzung 05.12.2026, Erinnerung Merchant-Overlay-Nachmessung
gelernt: 2026-12-05
---
# Merchant-Overlay: Original bleibt als Zusatzbild in der Galerie

Nach einem Zuschnitt oder Tausch eines Variantenbildes (google_overlay_sichtung.py anwenden) bleibt das ORIGINAL mit Text/Etikett als Zusatzbild in der Produktgalerie und geht weiter an Google (Lippenstift: 13 von 23 Galeriebildern mit Text, 02.12. korrigiert, 05.12. noch gemeldet). Regel: nach anwenden die alten Medien mit 'google_overlay_sichtung.py galerie-weg' loeschen (nie Hauptbild, nie Variantenbild, mind. 2 Bilder bleiben, Ledger dropship/_bild_werbetext_entfernt.txt). Etiketten auf weissem Grund: Methode patch statt fill (fill liest kurze Etiketten per OCR nicht). LED-Maske ohne Variantenbilder war nur ueber ein Galerie-Werbebanner gemeldet. Nachmessung 08.12. mit google_feedback_wache.py.

Verwandt: [[Hypothese-mit-Datum]]
