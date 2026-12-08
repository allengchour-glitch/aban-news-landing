---
tags: [falle, teuer-gelernt]
quelle: Ausgleichskasse-Entwurf 08.12.2026
gelernt: 2026-12-08
---
# Gmail-Entwurf mit Anhängen ändern: neuer Entwurf mit Dateiverweis

update_draft entfernt Anhänge. Darum neuen Entwurf mit create_draft anlegen, Anhang als content=sha256:<64 Hex>:<absoluter Pfad>, mit download_gmail_attachment (messageId des Entwurfs, attachmentIndex) die SHA-256 gegen die lokale Datei prüfen, erst dann den alten Entwurf löschen und per list_drafts prüfen, dass genau einer bleibt. get_message/get_thread unterstützen Entwürfe nicht.

Verwandt: [[Hypothese-mit-Datum]]
