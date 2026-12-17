# Shopify-Seite für Google Ads «pimpen» (17.12.2026)

Umfang: die 16 beworbenen Produkte aus «Bessere Produkte 1712» (9) und «Schmuck 1712» (7, nach Prüferkorrektur). Nur Produktdaten im Shop geändert. Kein Kanal-Publish, keine Sperrliste, kein Google-Ads-Schreibzugriff, keine Preisänderung, kein Commit/Push. Sicherung vorher: `dropship/sicherung/ads-pimp-1712-vorher.json`. Alle Änderungen zurückgelesen (SEO-Titel 16/16, Metafelder, Alt-Texte, Bildreihenfolge Stichprobe).

## Hebel (gemessen)
Der Feed-Titel ist bei diesem Shop der Shopify-SEO-Titel plus Variantenname (Beleg GAQL `shopping_product`, DE, 16/16). Vorher bei 11 von 16 Titeln «… | LuxeStyle CH» (Markenanhang), beim Rizinusöl-Wickel stand sogar ein Preis («ab CHF 16.90») im Titel. Darum wurde der SEO-Titel auf «Produktart + Merkmal» gesetzt (58–96 Zeichen, ohne Marke/Preis). Produkttitel im Shop blieben unverändert.
Nachmessung Feed: Google hatte die neuen Titel direkt nach dem Schreiben noch nicht übernommen (GAQL zeigte noch den alten Titel). Erneut prüfen nach der nächsten Feed-Synchronisation.

## Je Produkt: vorher → Änderung
| Produkt | Feed-Titel vorher | SEO-/Feed-Titel nachher (+ Variante) | Weitere Änderung |
|---|---|---|---|
| Katzengeschirr | «Katzengeschirr im Westen-Stil \| LuxeStyle CH» (29 Z.) | «Katzengeschirr mit Leine, Westen-Stil für kleine Katzen, nicht dehnbar» (70) | Alt Bild 1 war «Bild 5», jetzt beschrieben; label ads-1712 |
| Ladestation | «Magnetische 3-in-1-Ladestation \| LuxeStyle CH» | «Qi2 Ladestation 3-in-1 magnetisch für Smartphone, Kopfhörer und Smartwatch, 15 W» (80) | Bild 1 war Verpackung mit Fremdmarke und englischem Text, jetzt Freisteller (6. Bild) vorn; Alt; label |
| Cargohose | «… mit vielen Taschen für Outdoor» + Grösse | «Herren Cargohose «Trail» mit vielen Taschen, Outdoor-Hose im American-Stil, unifarben» (84) | Alt; label |
| Damen-Smartwatch | «… Bluetooth-Telefonie \| LuxeStyle CH» | «Damen Smartwatch mit Bluetooth-Telefonie, 1,2 Zoll AMOLED, Herzfrequenz und Schlafüberwachung» (93) | Alt; label |
| Rizinusöl-Wickel | «… kaufen · Bauch & Nacken ab CHF 16.90» (Preis im Titel) | «Rizinusöl-Wickel wiederverwendbar für Bauch und Nacken, Stoff mit Knöpfen, Klett oder Gummiband» (95) | Alt; label (siehe Entscheid 1) |
| Plüsch Sennenhund | «… 70 cm \| LuxeStyle CH» | «Plüschtier Berner Sennenhund 70 cm, liegender Stoffhund, ab 3 Jahren» (68) | Metafelder: age_group kids, material Plüsch (fehlten); Alt; label |
| Buchstaben-Set | «Buchstaben-Formen-Set für Epoxidharz \| LuxeStyle CH» | «Silikonform Buchstaben und Zahlen für Epoxidharz, Set mit 10 Schlüsselringen und 100 Schraubösen» (96) | Alt war «Bild 3»; label |
| Fitness-Tracker | «… «ActiveBand» – Herzfrequenz & Schritte» | «Fitness-Tracker Armband mit Herzfrequenz, Schrittzähler und Touch-Display» (73) | Alt; label (siehe Entscheid 4) |
| Senioren-Smartwatch | «… mit GPS und 4G \| LuxeStyle CH» | «Senioren-Smartwatch mit GPS und 4G, Silikonarmband, 1,3 Zoll Touchscreen» (72) | Alt; label |
| Ohrstecker | «Vergoldete Ohrstecker mit bunten Strasssteinen» (SEO leer) | «Ohrstecker mit bunten Strasssteinen, vergoldetes Kupfer, Damen-Ohrschmuck» (73) | material «Kupfer, vergoldet» (fehlte; Text stützt es); Alt; label |
| Fusskette | «… aus Edelstahl \| LuxeStyle CH» | «Fusskette Damen doppellagig aus Edelstahl, goldfarben, 24 cm mit 5 cm Verlängerung» (82) | color Gold (Text); Alt; label |
| Tennis-Armband | «… schwarzen Zirkonia \| LuxeStyle CH» + Länge | «Tennis-Armband aus Edelstahl mit schwarzen Zirkonia, Herren-Armband» (67) | gender female → male (Text «für Männer», Bild Männerhandgelenk); Alt; label |
| Perlenring | «… Süsswasserperle \| LuxeStyle CH» | «Damenring mit Süsswasserperle, verstellbar, goldfarben, aus Kupfer» (66) | color Goldfarben (Text); Alt; label |
| Perlenkette Schleife | «… Schleifendesign \| LuxeStyle CH Modell 1» | «Perlenkette mit Schleife, Damen-Halskette im Schleifendesign» (60) | Bild 1 zeigte Kette OHNE Perlen, jetzt Perlenkette mit Schleife vorn; Alt; label |
| Wolframstahl-Ring | «… Bambusmuster \| LuxeStyle CH No 5» | «Wolframstahl-Ring mit Bambusmuster, goldfarben, 8 mm breit» (58) | material Stahl → Wolframstahl, color Goldfarben; Alt; label |
| Kubanische Gliederkette | «Kubanische Gliederkette \| LuxeStyle CH Gold / 7 Zoll» | «Kubanische Gliederkette mit Zirkonia-Schmetterlingen, Armband oder Halskette, Gold oder Silber» (94) | material «Messing (Kupferlegierung)» (CJ-Text); Alt; label |

custom_label_0 = `ads-1712` gesetzt bei allen 16 (vorher bei 0). Variantennamen im Feed: kein Rohcode gefunden (Farbe/Grösse/Länge/Zoll, deutsch); «Modell 1–5» bei der Perlenkette bleibt, weil kein Variantenbild verknüpft ist und die Modelle nicht belegbar benannt werden können.

## Bilder, Preis, Landeseite
- Bilder: alle 16 haben ≥3 (kleinster Satz Plüsch 3, übrige 5–12). Alt-Texte waren überall gesetzt, aber generisch/falsch nummeriert; erste Bilder jetzt beschrieben. Erstes Bild auf hellem Grund ohne Fremdtext: Plüsch, Ring, Kette, Uhr, Ladestation (neu) ok. Lifestyle/dunkel: Cargohose, Wickel, Fusskette, Tennis-Armband (kein Wasserzeichen). Wolframring: Gravur «Tungsten Carbide» im Bild und nur 513 px.
- Preis vs. Benchmark: nur Befund. Nur der Plüsch hat einen Google-Benchmark (CHF 91.90 gegen 98.54, 0,93×, günstiger); für die übrigen 15 gibt es keinen (Stand 16.12.). Keine Preisänderung.
- Landeseite: Versand/Rückgabe/Zahlarten-Kasten («Sorglos shoppen», 10–20 Werktage, 30 Tage Rückgabe, TWINT/Klarna) steht bei 14 von 16 im Text. Ohne Kasten: Cargohose (nur Lieferzeit-Zeile), Fitness-Tracker (eigene kürzere Zeile). Kaufleiste/Zahlarten sind Theme-Sache und wurden nicht geändert. Bildgewicht: Bilder 800–1920 px über Shopify-CDN, unauffällig; Broken-Resource-Prüfung der Katzengeschirr-Seite ohne Treffer.

## Braucht Betreiber/Entscheid
1. **Rizinusöl-Wickel:** Das Produkt trägt `excluded_destination = ["Shopping_ads"]`. Dann kann es in der Shopping-Kampagne nicht ausgespielt werden, obwohl es als Produkt 5 beworben werden soll. Nicht geändert (wahrscheinlich Absicht wegen Gesundheitskategorie). Entscheid: Produkt aus der Auswahl streichen oder die Sperre aufheben (Schaufenster-Regel prüfen). Google-Kategorie «Kosmetika» passt zudem nicht zu einem Stoffwickel.
2. **Ladestation:** Alle Bilder zeigen die Marke «MAXCO» (Verpackung, Gerät) und englische Texte. Fremdmarke in der Werbung nicht belegbar freigegeben; eigene Bilder oder Produkt aus den Ads nehmen.
3. **Ohrstecker:** Bilder zeigen sieben Stücke (Stecker, Creolen, Ear Cuffs), der Titel sagt «Ohrstecker». Was geliefert wird (ein Paar? welche Form?), steht nicht im Datenblatt. Bei CJ klären, sonst Ads-Anzeige irreführend.
4. **Fitness-Tracker-Text:** Beschreibung enthält Rohdaten («Bildschirmgrösse: 1», «Akku 18 mAh», englische Farbnamen). Neu schreiben nur mit CJ-Datenblatt.
5. **Perlenkette Schleife:** «Modell 1» (35.90) ist laut Bild eine Schlangenkette ohne Perlen, Modelle 2–5 sind günstiger und teils mit Perlen. Variantenbilder verknüpfen oder Modell 1 aus den Ads nehmen.
6. **Wolframring:** Bilder 513–688 px, Fremdtext im Hauptbild: besseres Bild beim Lieferanten holen.
7. **Perlmutt-Halskette (nicht mehr in den Ads):** BVLGARI-Schachteln auf Bildern 3/4, wie im Prüferbericht (offen).
8. SEO-Titel erscheinen auch im Google-Suchergebnis; die Marke «LuxeStyle CH» fehlt dort nun. Wenn gewünscht, Markenanhang nur bei den SEO-Titeln von Nicht-Ads-Produkten behalten.

## PRÜFER (17.12.2026) — Urteil: KORRIGIERT
Live gelesen und gegen `sicherung/ads-pimp-1712-vorher.json` verglichen: alle 16 SEO-Titel, Handles (unverändert), Produkttitel (unverändert), Metafelder, Alt-Text Bild 1; 6 erste Bilder angesehen (Katzengeschirr, Ladestation, Damen-Smartwatch, Perlenkette, Fitness-Tracker, Tennis-Armband): Alt-Texte stimmen mit dem Bild überein, Perlenkette zeigt Perlen mit Schleife, Ladestation Freisteller (MAXCO nur klein am Gerät). HTML der Beschreibungen intakt (nicht angefasst, Kästen vorhanden).
Befunde und Korrekturen:
1. **SEO-Meta-Beschreibung gelöscht:** Bei 10 Produkten war die SEO-Beschreibung nach dem Schreiben leer (productUpdate mit nur seo.title leert sie); Sicherung hatte sie. Alle 10 aus der Sicherung wörtlich wiederhergestellt und zurückgelesen (Katzengeschirr, Ladestation, Cargohose, Damen-Smartwatch, Rizinusöl, Plüsch, Buchstaben-Set, Fitness-Tracker, Senioren-Smartwatch, Ohrstecker). Hinweis: Mehrere alte Texte enden abgeschnitten («Jetzt –10% mit Code…»), das war schon vorher so und ist nicht neu.
2. **Fusskette:** SEO-Titel sagte «Damen», Beschreibung und Metafeld (unisex) belegen das nicht. «Damen» aus dem SEO-Titel entfernt: «Fusskette doppellagig aus Edelstahl, goldfarben, 24 cm mit 5 cm Verlängerung».
3. **Metafeld gender:** Wolframring stand auf female, der Text sagt «Für Herren und Paare»; Kubanische Gliederkette stand auf female, der Text sagt «Unisex-Design / Damen und Herren». Beide auf unisex gesetzt und zurückgelesen.
Offen/vermerkt: Feed-Titel im Merchant Center nicht neu gemessen (Übernahme kann Stunden nachhinken, vom Bauer schon so vermerkt, kein Fehler). Entscheide 1–8 des Bauers bestätigt, keine neuen. Die Wolframring-Bildgrösse (513 px) bleibt offen.
