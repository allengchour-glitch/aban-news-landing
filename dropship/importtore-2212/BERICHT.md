# Importtore 22.12.2026: Erotik-Textregel und Wimpernchemie

## Kurz
- **Erotik:** Die Regel liest jetzt auch Shop-Text und CJ-Beschreibung, eng auf «offener Schritt» neben einem Wäschewort. Bestand: 67'869 aktive Produkte mit Beschreibung geprüft, **0 Treffer**. Der Anlassfall 16811577442695 ist schon Entwurf und wird von Shop-Text und CJ-Text erkannt.
- **Wimpernchemie:** Die amtliche Quelle trägt die Sperre für Privatkundschaft, mit einer Einschränkung (§1). Bestand: **17 aktive Treffer**, 15 auf Entwurf gesetzt und zurückgelesen, **2 bleiben aktiv und offen** (§3).
- CJ-Aufrufe: 18 von 20.

## 1. Rechtslage (gelesen am 22.12.2026)
Quelle EU: Verordnung (EG) Nr. 1223/2009, konsolidierte Fassung 01.09.2025 (CELEX 02009R1223-20250901, Publications Office), Anhang III:

| Nr. | Wortlaut (Auszug) |
|---|---|
| 12 f) Wasserstoffperoxid | «f) Wimpernmittel — f) 2 % H2O2, enthalten oder freigesetzt — f) Nur für gewerbliche Verwendung»; Etikett: «Nur für gewerbliche Verwendung. Kontakt mit den Augen vermeiden. …» |
| 2a d) Thioglycolsäure | «d) Wimpernwellmittel — d) 11 % — d) für gewerbliche Verwendung gebrauchsfertig pH 7 bis 9,5» |
| 8b p-Phenylendiamin (gleich bei weiteren Oxidationsfarben) | «Wimpernfärbemittel … Nur für gewerbliche Verwendung.» |

Begründung in Verordnung (EU) Nr. 1197/2013, Erwägungsgrund 10: «Um jedoch jegliches Risiko im Zusammenhang mit der Selbstanwendung von Wimpernfärbemitteln durch Verbraucher zu vermeiden, sollten sie nur für die gewerbliche Verwendung zulässig sein.» Für Wimpernwellmittel sagt Verordnung (EU) 2015/1190, Erwägungsgrund 10, dasselbe.

Schweiz:
- **LGV (SR 817.02) Art. 54 Abs. 2:** Stoffe aus Anhang III sind «nur unter den dort festgelegten Verwendungs- und Anwendungseinschränkungen und unter Angabe der dort festgelegten Warnhinweise erlaubt». Geprüft in der geltenden Fassung 01.07.2025 und in der ab 01.01.2027 (Fedlex, wortgleich).
- **VKos (SR 817.023.31, Stand 01.01.2026) Art. 7** weicht von Eintrag 12 nur bei Zahnaufhellern ab. Für Wimpern gilt der EU-Eintrag unverändert. Der Verweis auf Anhang III steht in der LGV, nicht in der VKos.

**Augenbrauen:** Die Einleitung zu den Anhängen II bis VI (Buchstabe c) definiert «Haarmittel» als Mittel für «das Haupthaar oder die Gesichtsbehaarung mit Ausnahme der Wimpern». Reine Augenbrauenfarbe ist damit nicht nur gewerblich zulässig (bis 12 % H2O2) und **kein Treffer**. Enthält sie p-Phenylendiamin, verlangt das Etikett für die allgemeine Verwendung allerdings «Nicht zur Färbung von Wimpern und Augenbrauen verwenden».

**Was die Quelle nicht trägt:**
1. Die Einschränkung gilt der *Verwendung* und dem *Etikett*, ein wörtliches Verkaufsverbot an Private steht nicht da. Die dänische Umweltbehörde sagt laut Forbrugerrådet Tænk, das Kosmetikrecht regle den Verkauf nicht; der Verbraucherrat hält solche Sets trotzdem für nicht verkäuflich an Private, zwei Händler nahmen sie heraus (taenk.dk). Unser Shop verkauft nur an Private und bewarb die Sets «für zu Hause», also genau die ausgeschlossene Selbstanwendung.
2. Die Einschränkung hängt am *Stoff*. Bei unseren Sets nennt CJ keine Inhaltsstoffe. **Beleg aus der gleichen Produktgruppe (Prüfer, 22.12.):** CJ A7099708-… («Eyelash & Brow Lift Kit») nennt für «Perm» Mercaptoacetic acid (= Thioglycolsäure) und für «Fixation» Natriumbromat; auf der Packung von CJ 1694227805116452864 («Eyelash & Eyebrow Tint») steht «For professional only». Bei Farbe mit Entwickler und bei «Perm + Fixation/Neutralizer» sind die Stoffe zu erwarten (die geprüften dänischen Sets enthielten alle Wasserstoffperoxid), belegt sind sie je Produkt nicht.

**Empfehlung:** Sperre behalten, **auch die vier Entwürfe vom Morgen nicht zurücknehmen**. Rücknahme eines Produkts nur mit Inhaltsstoffliste ohne Thioglycolsäure, Wasserstoffperoxid und Oxidationsfarben. «3D Augenbrauen Gel Set» kann zurück, wenn es als reine Augenbrauenfarbe beschrieben wird und die Packung das hergibt.

## 2. Regeln

| | Erotik-Text | Wimpernchemie |
|---|---|---|
| Regel | `data/erotik_regel.json` → `text_regel` | `data/wimpernchemie_regel.json` |
| Code | `erotik_regel.py:ist_erotik_text`, `erotik_regel.mjs:istErotikText` (in `erotikTor`) | `automation/lib/wimpernchemie_tor.mjs` (eine Fassung, Wache über `--stdin`) |
| Kanarien | `data/erotik_text_kanarien.json`, 26/26 | `data/wimpernchemie_kanarien.json`, 89/89 |
| Mutationsprobe | 16/16, Wache 19/19 | Tor 47/47, Wache 10/10, Importer 6/6 |
| Importer | Anlege-Tor bekommt Shop-Text und CJ-Text | Listen-Tor (CJ-Name, ohne CJ-Punkte) und Anlege-Tor |
| Verhalten der 3 Importer (Attrappe) | ok, neuer Fall `T-ANLEGE-TEXT` | ok, Gegenprobe Augenbrauenfarbe, Mascara, falsche Wimpern werden angelegt |

- «Sex Toy» im Text ist bewusst kein Muster: CJ gab diese Kategorie einem Taillenkorsett (16603319894407, Bild geprüft, Mode).
- Neu bei Wäsche: Sagt der Text «offener Schritt» am Slip, wird nicht angelegt, auch wenn es reine Dessous sind. Der Name allein («Crotchless Panties») bleibt wie bisher kein Treffer.
- Der Sperr-Tag `wimpernchemie-nur-fachpersonal` (und `falsch-beschrieben-wimpernfarbe`) steht jetzt in beiden Rückholern (`cj_versand_ch_revive.py`, `cj_verfuegbarkeit.py`), vorher hätten sie die Entwürfe reaktivieren können.
- Laufende Importer lesen die Tore erst beim nächsten Start; es wurde kein Prozess gestoppt.

## 3. Bestand (Voll-Export 22.12., jeder Treffer mit Bild angesehen)
Auf Entwurf (15), Tag `wimpernchemie-nur-fachpersonal`:
- **Farbe/Tönung für Wimpern:** 15502064714113, 15508296892801, 16801397768583, 15497461105025, 16800237879687
- **Dauerwelle/Lifting (Perm + Fixation bzw. Neutralizer):** 15523179954561, 15449432981889, 16615660814727, 16790654812551, 16804591796615, 15449489113473, 15478611313025, 15478611444097, 15496321008001, 15455422054785 (hier nur «Step 1/Step 2» auf der Packung, CJ-Text «eyelash curling perm»)

15502064714113 trägt auf der Packung nur «Eyebrow Dye Kit». Es liesse sich als reine Augenbrauenfarbe neu beschreiben und zurückholen.

**Offen, weiter aktiv (Deckel 15 erreicht); die Wache meldet sie täglich:**
- 15453767303553 «Wimpern-Lift-Kit auf Pflanzenbasis»: gleiche Bauart wie 15455422054785, Chemie nicht genannt → Entwurf empfohlen.
- 15517367501185 «Wimpern- & Augenbrauen-Set mit Keratin»: Packung sagt «Brow Lamination Kit», nur unser Text nennt Wimpern → Text auf Augenbrauen berichtigen oder Entwurf.

**Fehlalarme im Bestand:** keine. 16 weitere Wimpern-/Brauen-Kandidaten per Bild ausgeschlossen (u. a. Wimpernserum, Augenbrauenlaminierung, Mascara).

**Nebenbefunde, nicht geändert:** 16603319894407 «PVC-Korsett» trägt im Shop-Text «Ein Stück Sex Toy» (falsche CJ-Kategorie). 15450850820481 «Wimpern- & Augenbrauengel» zeigt UV-Nagellampen. 15490444558721 «Mascara und Augenbrauen-Tönung» zeigt ein Wachstumsserum.

## 4. Wächter (`tools/taegliche_pruefungen.py`)
- `EROTIK` (bestehend) sucht «offener Schritt» u. ä. live per Shopify-Volltext und prüft die Beschreibung. Findet die Suche eine bekannte Sonde nicht, meldet sie «unklar» statt «ok».
- Neu `WIMPERNCHEMIE` (alle aktiven Wimpern-Produkte live) und vier Testzeilen.

**Grenzen:** Neutrale Titel und Texte, bei denen nur das Bild die Chemie zeigt, erkennt die Regel nicht; fünf solche Fälle stehen als Einzelurteil (gid) in der Regel, ein neuer gleichartiger käme durch. `cj_gaps_import.mjs`, `dropship/cj_autopilot.mjs` und `premium_import.mjs` haben weder das Wimpern-Tor noch die Textprüfung.

## 5. Rückweg
```
NUR=<gid,gid|alle> python3 automation/wimpernchemie_wache.py --zurueck            # Trockenlauf
SCHARF=1 NUR=<gid,gid|alle> python3 automation/wimpernchemie_wache.py --zurueck   # Status + Tag wie vorher, zurückgelesen
```
Sicherung: `dropship/importtore-2212/wimpernchemie_sicherung.jsonl`. Die vier Entwürfe vom Morgen: `dropship/merchant-overlay-2212/wimpernchemie_vorher.json`, `wimpernfarbe_vorher.json`. Erotik-Textregel abschalten: Block `text_regel` in `data/erotik_regel.json` entfernen (der Test wird dann rot). Wimpern-Tor abschalten: die zwei Zeilen `wimpernTor(` je Importer entfernen.

## 6. Prüfung durch einen zweiten Lauf (22.12.2026)
- 682 CJ-Artikel aus acht Suchbegriffen gegen das Tor gehalten, 8 Datenblätter und 5 Bildreihen gelesen (16 CJ-Aufrufe). **Lücke gefunden und geschlossen:** vier echte Farb-/Dauerwell-Sets wären angelegt worden, weil ihr schlecht übersetzter Name «Mascara» oder «Electric» trägt oder die Chemie gar nicht nennt (1694227805116452864, 1788743127885426688, 8AEF8B1B-…, 10DC483A-…; keines ist im Shop). Neue Klassen `cj_farbset` und `cj_wellset`, dazu «LashLift» und drei Chemiewörter. Mit der alten Regel legen cj_category_fill und cj_trending_import alle vier an, mit der neuen keiner der drei Importer.
- Drei Fehlalarme an der CJ-Liste behoben (zwei Geräte, ein Pad-Kleber).
- Bestand mit eigenem Muster über 67'878 Produkte: dieselben 17 Treffer, kein weiterer. Alle 15 Entwürfe live zurückgelesen und im Bild bestätigt; 15502064714113 zeigt nur Augenbrauenfarbe, gesperrt ist es wegen Titel und CJ-Name («Eyelash Eyebrow»).
- Erotik-Text: vier übliche Formulierungen fehlten («im Schritt offen», «Öffnung im Schritt», «schrittfrei», «crotch open») und sind ergänzt; im Bestand kommt keine davon vor.
