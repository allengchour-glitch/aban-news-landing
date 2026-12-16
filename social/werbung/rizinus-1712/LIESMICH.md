# Rizinusöl-Wickel — zwei Werbeschnitte (17.12.2026)

Für später/Ads. **Nicht gepostet, nicht in `automation/reels_seed.csv`.**
Produkt: `gid://shopify/Product/16592643817863` (rizinusol-wickel-wiederverwendbar-bauch-nacken), Preise live aus Shopify
am 16.12. 23:10 UTC gelesen: Bauchwickel ab **CHF 16.90** (Knöpfe 17.90), Nackenwickel 16.90, Set Bauch + Nacken **CHF 22.90**.

| Datei | Hook (ab Bild 0) | Musik | Länge | Ton | Jury |
|---|---|---|---|---|---|
| `rizinus_a_abendritual.mp4` | «Abends Zeit für dich» | `luxe-premium.wav` (Einstieg 35,67 s) | 14,0 s, 1080×1920, 30 fps | −14,3 LUFS, TP −2,7 | 8,83 bestanden |
| `rizinus_b_set.mp4` | «Set Bauch + Nacken / CHF 22.90» | `luxe-epic-glamour.wav` (Einstieg 43,17 s) | 14,0 s, 1080×1920, 30 fps | −14,3 LUFS, TP −3,2 | 9,17 bestanden |

Kontaktbogen: `kontaktbogen_a_abendritual.jpg`, `kontaktbogen_b_set.jpg` (erste Sekunde in 6 Bildern + 1 Bild/s).

## Aufbau
- 0,0–1,2 s: drei harte Schnitte à 0,4 s — Bild 0 = Nahaufnahme des angelegten Bauchwickels (A) bzw. Kundin mit Wickel,
  dann die Set-Teile (B); Hook bis 3 s.
- Danach Dias à 1,8–2,2 s mit Ken Burns und je einer Faktenzeile **nur aus der Produktbeschreibung** (ohne Folie/Handtuch,
  wiederverwendbar, Knöpfe · Klett · Gummiband, Farben, Set). Keine Heil-/Medizinaussage.
- Schluss 3 s: Karte mit Foto, Name, Preisen, **luxestyle.ch**, «Rizinusöl nicht enthalten · TWINT · Klarna».
- Alle Texte in der Meta-Anzeigenzone (y 269–1248), kein Voiceover, keine fremden Logos/Preise
  (`automation/reel/fremdmarke.py`: beide Exit 0, 0 Marken, 0 Fremdpreis).
- Hook A bewusst nicht «30 Min.»: die Dauer steht nirgends in der Produktbeschreibung.

## Quelle der Bilder
Nur Shopify-Produktmedien des Produkts (30 Bilder, kein Video). CJ hat für dieses Produkt **kein Video**
(`dropship/_cj_reel_kein_video.txt`: CJYD169874501AZ, 30.09.) → CJ nicht gefragt, nichts bezahlt.
Verwendet (Medien-Reihenfolge): 0, 1 (Kundin mit Wickel), 2 + 3 (eigene Info-Grafiken), 4, 9, 10, 16, 26.
Katalog-Freisteller: Weiss → Creme (#F3ECE4), Lifestyle-Fotos auf unscharfem Grund.

## Neu bauen
```bash
# Bilder 00..29.jpg in Shopify-Medienreihenfolge nach DIR laden, Preise vorher live lesen
python3 social/werbung/rizinus-1712/bauen.py DIR social/werbung/rizinus-1712 --preis-bauch 16.90 --preis-set 22.90
```
Vor einer Anzeige: Preise erneut gegen Shopify prüfen (eingebrannt sind 16.90 / 22.90).
