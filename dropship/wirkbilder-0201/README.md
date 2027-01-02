# Heil- und Wirkversprechen in Produktbildern (2.1.2027)

## Die Lücke, die das schliesst
Am 27.12.2026 wurden 192 Beauty-Geräte von Wirkversprechen befreit — **in Titeln und
Texten**. In den **Bildern** standen sie weiter, und dort liest sie niemand mit: ein
Lieferantenfoto ist für jedes Textwerkzeug eine undurchsichtige Datei. Aufgefallen ist es als
Nebenbefund beim Augenmassagegerät («Reduce swelling and lighten wrinkles»), und es blieb
ungemessen — bis die Texterkennung aus `dropship/bildtext-0201/` da war.

## GEMESSEN: Stichprobe von 400 Beauty- und Gesundheitsartikeln
5 993 aktive Artikel fallen in diesen Bereich (Titel, Produktart oder Tag), zusammen
32 984 Bilder. Davon 400 zufällig gewählt (feste Mischung), bis 6 Bilder je Artikel gelesen
und gegen eine Liste von Wirk- und Heilwörtern geprüft.

| | |
|---|---:|
| geprüfte Artikel | 400 |
| **Artikel mit Wirkwort im Bild** | **33 (8,3 %)** |
| davon mit **hartem** Wort (therapy, treatment, acne, relieve, detox …) | 19 |
| betroffene Bilder | 30 |

Häufigste Wörter: collagen 14 · repair 9 · relieve 8 · acne 8 · wrinkles 8 · whitening 7 ·
detox 6 · anti-aging 5 · lifting 5 · treatment 5 · therapy 5.
**Hochgerechnet rund 500 Artikel** im Beauty-Bereich — eine Schätzung aus 400, keine
Vollzählung.

## ✅ LIVE: sechs Bilder in drei Produkten gelöst
Die stärksten Fälle selbst angesehen und entfernt:

| Produkt | entfernt | was darauf stand |
|---|---:|---|
| Gesichtsmasken Totes-Meer-Schlamm | 3 | «CAN SOLVE THESE PROBLEMS … ACNE», «ANTI AGING & DETOX & ANTI ACNE» |
| Gesichtspflegegerät EMS/RF/LED | 2 | «dilute acne, relieve acne», «whitening and freckle remove», «improve skin immunity» (dieselbe Grafik doppelt) |
| Kopfmassagegerät | 1 | «Level one relieves fatigue», «Deep relaxation helps with falling asleep» |

Vor dem Lösen geprüft: **kein Zielbild hing an einer Ausführung**, und jedes Produkt behält
mindestens zwei echte Produktfotos (2, 3 und 2). Die Dateien bleiben unter *Inhalt > Dateien*;
entfernt ist nur die Verknüpfung. Zurückgelesen: 3 von 3 «schon erledigt».
Rücknahme: `loesen.mjs zurueck`.

## Bewusst stehen gelassen
«Relieve dry skin», «minimize wrinkles», «brightening» auf Kosmetik sind im Handel übliche
kosmetische Aussagen. Entfernt wurde, was eine **Krankheit oder einen Zustand zu beheben
verspricht** (Akne, Ermüdung, Einschlafen) — dort endet Kosmetikwerbung.
«Collagen» ist meist eine Zutat, kein Versprechen; «slim» stand einmal für eine **PS4 Slim**.

## 🚨 Die Messung unterzählt, sie überzählt nicht
Bei grosser, fetter Werbeschrift auf farbigen Flächen liest Tesseract oft nur ein bis zwei
Wörter (geprüft an einer Tafel mit fünf Zeilen: `--psm 3/6/11/12`, Negativ und Graustufen
fanden keine mehr). Die **Textfläche** statt der Wortzahl fängt diese Fälle (8 % gegen 42 %
bei einem sauberen und einem Werbebild) — aber auch sie hat blinde Flecken.
→ **Die 8,3 % sind eine Untergrenze.**

## Offen
Rund 500 Artikel dürften betroffen sein. Jeder Treffer braucht einen Blick: ein Bild zu lösen
ist nur richtig, wenn danach noch echte Produktfotos übrig bleiben.
