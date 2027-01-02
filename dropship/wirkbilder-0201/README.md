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

## ✅ Runde 2: 1 000 weitere Artikel, die Quote hält — sieben Bilder in fünf Produkten

**GEMESSEN: 88 Treffer von 1 000 = 8,8 %** (Runde 1: 8,3 %). Die Quote ist also stabil, und
die Hochrechnung auf rund 500 Artikel steht. 52 Bilder in 42 Produkten tragen ein hartes Wort.

| Produkt | entfernt | was darauf stand |
|---|---:|---|
| Handmassagegerät fürs Handgelenk | 1 | «Relieve hand pain», «infrared therapy ems heating» |
| Gesichtsmassagegerät mit Licht | 1 | «Relieve skin inflammation», «Reduce acne, wrinkles and scars» |
| EVA Yoga-Rolle | 1 | «Relieve pain and get slim legs» |
| Augenmassagestift | 1 | «Red Light Therapy … backed by science», «Therapeutic Warmth» |
| LED-Hals-Massagegerät | 2 | **Vorher-Nachher-Bilder** «Improve the eight major wrinkles on the skin» und Wirkkreise «relieve fatigue» |

Es bleiben 4, 5, 7, 4 und 4 Bilder; alle Zielbilder waren frei von Ausführungen.
Zurückgelesen: 5 von 5. Plan `plan-runde2.json`, Sicherung `sicherung-runde2.json`
(`PLAN=plan-runde2.json node loesen.mjs …`).

### 🚨 Vorher-Nachher-Bilder sind der schärfste Fall
Das Hals-Massagegerät zeigte eine schwarze Tafel mit acht Augenpaaren vorher und nachher und
dem Satz «The statistical results indicate that around the age of 25, the pores that break down
collagen become less active». Das ist kein Werbespruch mehr, sondern eine **behauptete Studie**
mit Vorher-Nachher-Beleg — in der Schweiz für Kosmetik nicht zulässig. Die Wortsuche fand es
nur über «relieve»; gefunden hat es erst der Blick in die ganze Galerie.
→ **Immer die ganze Galerie ansehen, nicht nur das Bild mit dem Treffer.**

### Zweimal bewusst nichts getan
Zwei Treffer waren **Produktverpackungen**: ein Salicylsäure-Serum «ANTI ACNE SERUM» und ein
Teebaum-Tonic «ACNE FACIAL TONER». Der Text steht **auf dem Produkt**, nicht als Grafik
darüber — dieselbe Unterscheidung wie bei den Google-Bildsperren. Ob solche Produkte im Shop
stehen dürfen, ist eine Produktfrage, keine Bildfrage, und liegt beim Besitzer.
Ebenfalls gelassen: ein Lieferumfang-Bild, in dem «Eye Cup Therapy» der Name eines Zubehörs ist.

## ✅ Runde 3: die harten Fälle aus beiden Messungen, neun Bilder in fünf Produkten

Statt neu zu messen sind hier die **bereits gemessenen** Treffer abgearbeitet worden
(53 Produkte offen). Die ersten neun angesehen, fünf behoben:

| Produkt | entfernt | was darauf stand |
|---|---:|---|
| Feuchtigkeits-Essenz (KOEC) | 1 | **Vorher-Nachher-Foto** einer Aknehaut, «targeted treatment to help fade … dark spots» |
| Mitesser-Sauger | 1 | Querschnittsgrafik der Pore, «suck out blackhead, acne and excess grease» |
| Gesichtsroller | 1 | «face slimming device», «Shape a V-shaped face» |
| Bauch-Massager | 2 | «Lazy fat burning done with one machine», «Whole body can slim down»; dazu «Helps burn calories for a good figure» |
| Gesichtspflegegerät | 2 | **erfundene Studienzahlen** «+15.94% Increased elasticity», «−24.50% Wrinkle reduction»; dazu «30 seconds Activates collagen» |

Es bleiben 5, 4, 8, 5 und 8 Bilder. Zurückgelesen: 5 von 5.
Plan `plan-runde3.json` (`PLAN=plan-runde3.json node loesen.mjs …`).

### 🚨 Zwei der neun Bilder fand nur der Galerieblick
Die Wortsuche meldete je Produkt **ein** Bild. Beim Durchsehen der ganzen Galerie kamen beim
Bauch-Massager und beim Gesichtspflegegerät je ein **zweites** dazu, mit demselben Versprechen
in anderen Worten («burn calories», «Activates collagen»). Die Lehre aus Runde 2 hat sich
damit zum zweiten Mal bestätigt: **die Trefferliste zeigt den Einstieg, nicht den Umfang.**

### 🚨 `loesen.mjs zurueck` ist die Rücknahme, nicht die Gegenprobe
Nach dem Schreiblauf `zurueck` aufzurufen macht die Arbeit rückgängig — es meldete brav
«↩ 1 Bilder zurueck», und die Bilder hingen wieder dran. Die Gegenprobe ist **`pruefen`**:
sie liest frisch und meldet «schon erledigt». Nach dem erneuten Schreiben so bestätigt.

## ✅ Runde 4: acht Bilder in vier Produkten, darunter eine fremde Arzneimittelzulassung

| Produkt | entfernt | was darauf stand |
|---|---:|---|
| Gesichtsmassagegerät Mikrostrom | 2 | «Face Slimming Artifact» mit Sinnbildern Thin Chin, **Fat burning**, Reduce edema — zweimal in der Galerie |
| Retinol-Feuchtigkeitscreme | 1 | «Retinol is the **#1 dermatologist-recommended** skin care ingredient today» |
| Beauty-Kissen | 1 | Vergleichstafel «Our home VS **Other people's**» mit «Reduce facial compression» und «Cervical pain» |
| Repair Lotion | 4 | «Thicken the barrier and **relieve allergies**», ein **Vorher-Nachher-Bild**, «Various skin injuries», und eine **chinesische Arzneimittelzulassung** als Gütesiegel |

Es bleiben 14, 4, 7 und 2 Bilder. Zurückgelesen: 4 von 4. Plan `plan-runde4.json`.

### Drei neue Arten von Versprechen
1. **Unbelegte Arztempfehlung.** «#1 dermatologist-recommended» ist keine Kosmetikwerbung mehr,
   sondern eine Bestenbehauptung mit angeblichem Fachurteil dahinter.
2. **Fremde Arzneimittelzulassung als Gütesiegel.** Die Repair Lotion zeigt eine
   Registriernummer der chinesischen Arzneimittelbehörde unter «Safe to Use». Für eine
   Schweizer Käuferin sieht das nach geprüfter Sicherheit aus und ist hier ohne Bedeutung.
3. **Direkter Konkurrenzvergleich.** «Our home VS Other people's» stellt fremde Ware als
   schlecht dar (herabsetzender Vergleich, UWG Art. 3 Abs. 1 Bst. e).

### Ein Produkt behält nur noch zwei Bilder
Bei der Repair Lotion trugen vier von sechs Bildern ein Versprechen. Das ist vertretbar: zwei
ehrliche Produktfotos sind besser als sechs, von denen vier etwas versprechen, das die Lotion
nicht halten kann. Wer hier nacharbeitet, holt bessere Fotos beim Lieferanten.

### Nicht angefasst
Ein Serum, dessen **Verpackung** «ACNE REPAIR SOLUTION» trägt (wie in Runde 2), ein
Lieferumfang-Bild mit «3 x treatment» (gemeint sind Aufsätze) und ein Schröpfgerät, dessen
Merkmalsliste «one key pressure relief» nennt — das ist der Druckablass, kein Heilversprechen.

## ✅ Runde 5: acht Bilder in fünf Produkten — und ein Befund über die Abgrenzung

| Produkt | entfernt | was darauf stand |
|---|---:|---|
| Heiss-Kalt-Gesichtsreiniger | 2 | Sinnbildtafel «Acne Removal», «Degrease»; dazu ein **Vorher-Nachher-Gesicht** «CLEAN YOUR SKIN AND IMPROVE ITS CONDITION» mit Blackhead, Acne skin, Couperose |
| Hyaluronsäure-Gesichtspflege-Set | 1 | **Vorher-Nachher mit Prozentzahlen**: «Delicate skin +56.79%», «Moisturize +68.33%» |
| LED-Farblicht-Pflaster | 1 | Querschnittsgrafik «Physical light replacement / Chemical stimulation», «Precise acne targeting» |
| Gesichtsmassagegerät warm/kalt | 2 | «The more you use it, the younger it will be»; dazu «**Machine solves 7 skin problems**: shrink pores, remove fine lines, skin rejuvenation and whitening, Fade the dark circles» |
| Gesichtsreinigungsgerät LED | 2 | «Skin Firming and Facial Reshaping», «Increase cell activity»; dazu ein Hautschicht-Querschnitt mit «VS»-Vergleich |

Es bleiben 5, 5, 8, 5 und 4 Bilder. Zurückgelesen: 5 von 5. Plan `plan-runde5.json`.

### 🚨 Die Prozentzahl ist das wiederkehrende Muster
Zum dritten Mal in drei Runden: «+56.79%», «+15.94%», «−24.50%». Zwei Nachkommastellen geben
einer erfundenen Zahl das Aussehen einer Messung. Das Kleingedruckte unter dem Bild sagt
sogar «The data are derived from experiments and the effects vary from person to person» —
ohne Studie, ohne Zahl der Teilnehmenden, ohne Quelle.
→ **Jede Prozentzahl auf einem Kosmetikbild ist ein Treffer, bis eine Quelle danebensteht.**

### Befund über die Abgrenzung: zwei der neun waren gar keine Kosmetik
Unter den Treffern dieser Runde: ein **Nagelknipser** («no more dull pain in the feet») und
ein **Hundespielzeug** («relieve stress and relieve boredom»). Beide sind über Produktart
oder Tag in die Beauty-Menge geraten. Sie sind harmlos und wurden nicht angefasst, aber sie
verdünnen die Trefferquote: von neun angesehenen waren nur sieben überhaupt Kosmetik.
→ Die gemessenen 8,3 % und 8,8 % sind deshalb eher zu niedrig für echte Kosmetik.

## ✅ Runde 6: zehn Bilder in sechs Produkten

| Produkt | entfernt | was darauf stand |
|---|---:|---|
| EMS-Ultraschallgerät | 2 | «Red Infrared Light **Therapy**», «Repair damaged skin»; dazu «Cordless **Body Sculpting** Machine» mit Massband um die Taille, «Reduce Cellulite» |
| Kopfmassagegerät | 1 | «Comfortable head **microcirculation**, relieves head pressure» |
| Grüntee-Pflegeset | 1 | «**Soothe Acne Skin**», «Balance Oil Secretion» |
| Augencreme | 3 | «Lift eye **muscles**»; eine **Vorher-Nachher-Zeitreihe** (1 Tag / 7–21 / 21–28 Tage); «**+95 %** agree that the eyes do not grow fat granules», «+96,7 %» |
| LED-Gesichtsmaske | 1 | «+13,6 % Glossiness», «+21,3 % Smoothness», «+14,2 % **Refreshing feeling**» |
| Ultraschall-Gesichtsspatel | 2 | «One Machine Solve Multiple **Skin Problems**»: Active acne, Large pores, Whitening; dazu **Vorher-Nachher-Hautbilder** |

Es bleiben 4, 3, 4, 3, 5 und 4 Bilder. Zurückgelesen: 6 von 6. Plan `plan-runde6.json`.

### Ein Hinweis «kein Medizinprodukt» rettet die Prozentzahl nicht
Die LED-Maske trägt klein «This product is not a medical device, and the effects mentioned on
the page may vary from person to person» — und darüber gross vier Prozentzahlen, eine davon
für ein **Gefühl** («Refreshing feeling +14,2 %»). Ein Gefühl lässt sich nicht auf eine
Nachkommastelle messen. Der Hinweis macht die Zahl nicht wahr, er gibt ihr nur einen
rechtlichen Anstrich.

### Die drei Formen, in denen eine erfundene Zahl auftritt
1. **Prozent mit zwei Nachkommastellen** («+56,79 %») — sieht nach Messung aus.
2. **Zustimmungsquote** («+95 % agree that …») — sieht nach Umfrage aus, nennt keine.
3. **Zeitreihe in Tagen** («1 Tag / 7–21 / 21–28») — sieht nach Studienverlauf aus.
Alle drei fanden sich in einer einzigen Augencreme.

## ✅ Runde 7: zehn Bilder in sechs Produkten — und ein Fall für den Besitzer

| Produkt | entfernt | was darauf stand |
|---|---:|---|
| Vitamin-C-Pflegeset | 2 | «SKIN PROBLEMS RECUR?», «**Inhibit melanin production from the root**», «unable to excrete toxins»; dazu «+50 % Moisture», «−52 % Dryness» |
| Augenpflege | 2 | «reduces **melanin production**»; dazu «Solve various problems around the eyes»: Black eyes, Crow's feet, **Fat granule**, **Pouch edema** |
| Wimpernserum | 2 | «HEALTHY AND EFFECTIVE **TREATMENT TO GROW** AND MAXIMIZE YOUR LASHES»; dazu «Transform Your Lashes» mit Vorher-Nachher-Augen |
| Lip Balm | 2 | «**100 % saw** more plump lips»; dazu Vorher-Nachher-Lippen «DRY AND CRACKED» / «MOIST AND FULL» |
| Mikro-Strom-Massagegerät | 1 | «Fade canthus lines», «**Eliminating dark circles**» |
| Lichtpeeling-Apparat | 1 | «Blu-ray helps balance the skin … to **improve acne**» |

Es bleiben 4, 3, 9, 9, 8 und 4 Bilder. Zurückgelesen: 6 von 6. Plan `plan-runde7.json`.

### 🚨 Offen beim Besitzer: das Wimpernwachstumsserum
Beim Wimpernserum ist das Bild nur die Spitze. Ein Mittel, das **Wimpernwachstum** verspricht,
wirkt in aller Regel über Prostaglandin-Analoga (Bimatoprost und Verwandte) — das sind
verschreibungspflichtige Arzneistoffe, und bekannte Nebenwirkungen sind dauerhafte
Verfärbung der Iris und Fetteinlagerungsschwund um das Auge. In der Schweiz ist ein solches
Mittel als Kosmetikum nicht verkehrsfähig, sobald es so wirkt. Was die Flasche enthält,
steht nirgends im Datenblatt.
→ **Das Bild ist entfernt, der Artikel steht weiter im Verkauf.** Ob er bleibt, ist eine
Produktentscheidung, keine Bildkorrektur, und gehört dem Besitzer.

### Eine neue Art Versprechen: die biologische Mechanik
«Inhibit melanin production from the root», «reduces melanin production», «unable to excrete
toxins». Das beschreibt keinen Pflegeeffekt mehr, sondern einen **Eingriff in den
Stoffwechsel der Haut** — genau die Grenze, an der Kosmetik zum Heilmittel wird.

## ✅ Runde 8: die letzten vier Bilder — die gemessene Menge ist abgearbeitet

| Produkt | entfernt | was darauf stand |
|---|---:|---|
| Armmassagegurt Rotlicht | 2 | «Professional Red & Infrared **Therapy**» mit Wellenlängen 660 nm und 850 nm; dazu ein Anwendungsschema «Use for 20–30 minutes and for more than 4 weeks» |
| 24K-Gold-Essenz | 1 | «It can **solve the problem** of enlarged pores and sallow skin», «Lightens acne marks, scars, acne», «Enhance cell vitality» |
| Jade-Augenmaske | 1 | «**Promote blood circulation in the eyes**», «Reduce dark circles and eye bags» |

Zurückgelesen: 3 von 3. Plan `plan-runde8.json`.

---

# Bilanz der acht Runden

| | |
|---|---:|
| Beauty-Artikel gemessen | **1 400** von 5 993 |
| Artikel mit Wirkwort im Bild | 121 (8,3 % und 8,8 % in zwei Chargen) |
| davon mit **hartem** Wort, einzeln angesehen | **53** |
| **Bilder gelöst** | **62** |
| **betroffene Produkte** | **34** |
| zurückgelesen | 34 von 34 |

## Was dabei am meisten überrascht hat
1. **Fast jedes zweite Produkt trug mehr als ein Bild mit Versprechen.** 62 Bilder auf 34
   Produkte. Die Wortsuche meldete meist nur eines davon.
2. **Die erfundene Zahl ist die häufigste Form** — in drei Spielarten (Prozent mit
   Nachkommastelle, Zustimmungsquote, Zeitreihe in Tagen), und eine einzige Augencreme hatte
   alle drei.
3. **Das Wort «Therapie» steht meist neben echten physikalischen Angaben** (660 nm, 850 nm,
   42 °C), was es glaubwürdiger macht als jeden blossen Werbespruch.

## Was offen bleibt
- **Rund 380 Beauty-Artikel** dürften noch betroffen sein (8,5 % von 4 593 ungemessenen).
  Die Messung dauert je 1 000 Artikel rund eine Stunde, das Ansehen der Treffer deutlich
  länger — der Engpass ist das Urteil, nicht die Messung.
- **Die 68 Treffer mit weichem Wort** («collagen», «whitening») sind nie angesehen worden.
- **Ungemessen:** die Wirkung auf Klicks, Käufe und die Erstattungsquote.
- **Beim Besitzer:** das Wimpernwachstumsserum (siehe Runde 7) und die Kosmetik, deren eigene
  Verpackung «Anti Acne» trägt (Runde 2).

## ✅ Null-Befund: das Wimpernserum ist ein Einzelfall
Nach dem Fund aus Runde 7 den ganzen Beauty-Bestand (5 993 Artikel) nach Namen durchsucht, die
ein **Wachstum** versprechen (Wimpern, Augenbrauen, Haar, Bart): **222 Namenstreffer, davon
kein einziges weiteres Wachstumsmittel.** Alle 222 sind Kunstwimpern, Magnetwimpern, Zangen,
Pinzetten, Stifte und Schablonen — also Ware, die nichts wachsen lässt, sondern etwas anklebt
oder formt. `voluminose-wimpern-614300` steht allein.
→ Es braucht **keinen Arbeitsgang** über diese Warengruppe.

**LIVE 2.1.2027:** der Artikel steht auf **Entwurf**, Tags `wimpernserum-pruefen` und
`rechtlich-geprueft-2027-01-02` als Grund, frisch zurückgelesen. Umkehrbar: Status auf ACTIVE
und die zwei Tags weg.

### 🚨 Falle bei dieser Suche: Shopifys Wildcard wird still ignoriert
`query: "status:ACTIVE AND title:*wimpernserum*"` gab über zehn Suchbegriffe hinweg
**0 Treffer** — nicht weil es keine gibt, sondern weil die Suche den Ausdruck verwirft.
Dieselbe Falle wie in [[shopify-filter-still-ignoriert]]. Die 222 fand erst die lokale Suche
im Bulk-Bestand. **Eine 0 aus einer Shopify-Suchabfrage ist zuerst ein Befund über die
Abfrage.**
Zweite Falle am selben Ort: das Feld im Bulk-Bestand heisst `titel`, nicht `title` — eine
Suche über `x.title` fand ebenfalls 0, und auch das sah aus wie ein Null-Befund.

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

---

## Runde 9: die dritte Messcharge (2.1.2027, nachmittags)

1 000 weitere Beauty-Artikel gelesen (Auswahl `slice(1400,2400)` derselben festen Mischung).
**92 Treffer = 9,2 %** — die Quote der ersten beiden Chargen (8,3 % und 8,8 %) hält also über
2 400 gemessene Artikel. 50 davon mit hartem Wort, **alle 69 Bilder einzeln angesehen**.

**LIVE: 26 Bilder in 22 Produkten gelöst**, 22 von 22 zurückgelesen.
Aufruf: `PLAN=plan-runde9.json node loesen.mjs pruefen|schreiben|zurueck`.

### Die schärfsten Fälle dieser Runde
| Produkt | Text im Bild |
|---|---|
| Mitesser-Messgerät | **«Cure All Skin Problems»** — Heilung *aller* Hautprobleme |
| Hals-Massagegerät | «Purple light therapy — **clear lymphedema**» (eine Krankheit) |
| **Hunde**-Kniebandage | «Mild to moderate **hip dysplasia Arthritis**», «Low back pain» |
| Massagepistole | **«Professional physiotherapy»** — ein geschützter Heilberuf |
| Schlafmaske | **«Improve insomnia»** |
| Gesichtsgel | «**516.79 %** Skin Hydration», «72.21 % Skin Surface Elasticity» |
| Schröpfgerät | «Expel Cold and Moisture», «**Unclogging meridian**», «Slimming» |
| Gesichtsreinigungsbürste | «**Medical grade** silicone», «Effectively remove acne» |
| Haarpflege-Set | Vorher-Nachher-Foto, «**Treatment for thinning hair**» |
| Vibrationsmassageball | «Trigger Point Therapy», «**Chronic Pain Relief**» |

### Neu gelernt
- **Tierprodukte fallen in dieselbe Falle.** Die Hundebandage nennt Arthritis und
  Hüftdysplasie als Anwendungsgebiet. Bisher war nur Kosmetik im Blick; Heilversprechen
  für Tiere unterstehen derselben Logik.
- **«Physiotherapie» ist schärfer als «Therapie».** Letzteres steht oft neben einer echten
  physikalischen Angabe (45 °C, 660 nm) und beschreibt dann das Gerät. Ein **geschützter
  Heilberuf** im Bild ist dagegen immer ein Treffer.
- **Ein Altersvergleich ist ein Wirkbeleg.** Ein Gerät zeigte dasselbe Gesicht mit
  «30 years old» und «20 years old» — ohne ein einziges Wirkwort. Dieselbe Form wie die
  Vorher-Nachher-Tafel aus Runde 2.

### 🚨 Eine frühere Entscheidung korrigiert
Das Rizinusöl-Roll-on war zunächst **stehen geblieben**: «ROLL-ON TREATMENT» ist sein
Produktname auf der Verpackung, und Rizinusöl ist die einzige rankende Nische des Shops.
Ein Bild trägt aber **«PREVENT HAIR-LOSS AND BREAKAGE»**. In derselben Runde wurde ein
Haarpflege-Set wegen «Treatment for thinning hair» gelöst — **dieselbe Aussage**.
Das Bild ist deshalb nachträglich auch gelöst worden; das Produkt behält vier.
→ **Eine Ausnahme für ein wichtiges Produkt ist keine Trennlinie.** Wer beim Urteilen
merkt, dass zwei Fälle gleich liegen, muss zurückgehen.

### Stehen geblieben, mit Grund
Wärmegürtel und Handgelenkbandage («Heat Therapy» mit Temperaturstufen — Gerätefunktion) ·
Halsstütze («Relieve cervical spine pressure» — tut sie mechanisch) · Concealer und
Cushion-Foundation («COVER ACNE SCARS» — Abdecken ist nicht Heilen) · Dr.-Rashel-Cremes und
Kurkuma-Maske (**Verpackung und Zutatenliste**) · LED-Masken mit blosser Farbübersicht ·
Nagelpflege-Stift («All-in-one treatment» an der Nagelhaut).

### Dritter Artikel mit «Anti Acne» auf der Packung
`MeiYanQiong HERBAL CLEANSING ANTI-ACNE GEL` trägt den Anspruch **im Produktnamen auf der
Tube**. Das ist dieselbe Produktfrage wie bei den zwei Artikeln, die seit dem Vormittag
beim Besitzer liegen — **nicht angefasst**, nur dazugelegt.

### Eine Massagepistole wurde übersprungen
Ihre zwei Bilder hängen an **Farbausführungen** («shiny silver», «Technology Silver»). Das
Werkzeug bricht dort von selbst ab. Wer sie lösen will, muss zuerst die Ausführung auf ein
anderes Foto umhängen.

### Stand der Gesamtfläche
2 400 von 5 993 Beauty-Artikeln gemessen, **88 Bilder in 56 Produkten** gelöst.
Rund 3 600 Artikel sind weiter ungemessen; bei 9 % wären das noch rund 320 Fälle.

## Runde 10: vierte Charge, 22 Bilder in 18 Produkten

1 000 weitere Beauty-Artikel gemessen (`slice(2400,3400)` der Liste, dieselbe feste
Reihenfolge wie in Runde 9): **107 Treffer = 10,7 %**, davon **50 mit hartem Wort**.
Daraus 71 Bilder extrahiert und **alle 71 einzeln angesehen**, in sechs Zwölfer-Montagen
plus ein sehr langes Einzelbild. **28 beurteilt als Treffer, 22 gelöst**, 18 von 18
Produkten zurückgelesen.

Damit sind **3 400 von 5 993** Beauty-Artikeln gemessen. Die Quote steigt leicht und
stetig: 8,3 · 8,8 · 9,2 · **10,7 %**. Stand gesamt: **110 Bilder in 74 Produkten** gelöst.

### Die schärfsten Fälle

| Produkt | Im Bild |
|---|---|
| Nackenmassagegerät (3 Bilder) | «**treat** neck, shoulder pain, chronic pain, **pinched nerve**, **migraines**» · Indikationskreis «Tension Headache, Migraine, Sleep Problem» · «**Magnetic therapy** massage point» |
| Knieschützer mit Wärme | «**Rheumatism** and chills», «**Knee joint hyperplasia**», «Joint pain» |
| Mini-Kühlgerät | «**alleviates microcirculation issues and peripheral tissue exudation**», «**Decreases and slows the release of histamine and free radicals**» |
| Hautverjüngungsgerät «UL THERA» | «**reduce inflammation and sterilize**», «**ripen acne, help eliminate bacteria**» |
| Pink-Clay-Maske | «**Reduces skin inflammation and assists in removing eczema**», «Speeds up the **healing** of pimples» |
| LED-Handgerät | «Repair the Skin, **inhibit wound deterioration**» |
| Retinol-Creme | «Retinol is the **#1 dermatologist-recommended** skin care ingredient today», «acne scars» |
| Kopfhautspray (2 Bilder) | «PURC **vs** Common product» · vier mikroskopische **Vorher-Nachher**-Paare · «solve scalp problems **from the source**» |

### Zwei neue Formen

1. **Die Indikationsliste.** Ein Nackengerät zeigte keinen Werbespruch, sondern einen Kreis
   aus acht Krankheitsbildern — Spannungskopfschmerz, Migräne, Schlafproblem — wie der
   Beipackzettel eines Medizinprodukts. Das ist die direkteste Form überhaupt: sie nennt die
   Krankheit beim Namen, ohne eine Wirkung zu behaupten, und liest sich dadurch sachlich.
2. **Medizinische Physiologie als Werbung.** «Histaminfreisetzung», «peripheres
   Gewebeexsudat», «Mikrozirkulation» — kein einziges Wort der Suchliste, aber
   Arzneimittelsprache. Die Wortsuche traf das Bild nur über «soreness».

### 🚨 Zwei Produkte bleiben mit Versprechen stehen, und das ist kein Freispruch
Ein **Nacken-Massagegerät** («Slimming belly magic tool, sweating and fat burning», «Fat
shock, fat burning and fat removal», 4 Bilder) und eine **EMS-Hose** («Flatten belly fat»,
2 Bilder) hat das Werkzeug **übersprungen, weil ihre Bilder an Ausführungen hängen**.
Das Lösen würde dort die Variantenanzeige zerstören — dieselbe Regel, die seit Runde 1 gilt.
**Die 6 Bilder stehen also weiter im Shop.** Der saubere Weg ist, das Bild der Ausführung
vorher auf ein anderes umzuhängen; das ist ein eigener Arbeitsgang und hier nicht gemacht.
→ Eine Zahl «22 von 28 gelöst» verschweigt das. Die 6 gehören in jede Fortschrittsmeldung.

### Stehen geblieben, mit Grund
**Mitesser-Entferner-Set** («puncture matured acne») — das Bild zeigt die
**bestimmungsgemässe Anwendung** des Werkzeugs, das genau dafür verkauft wird; dieselbe
Linie wie beim Concealer, der abdeckt. **Tattoo-Abdeckcreme** («2 Layers – body acne,
bruises & scars») — Abdecken ist nicht Heilen. **Verpackungen** (Annabella-Masken,
LANBENA-Etikett, eine Packung «ACNE PATCHES») — Produktfrage, nicht Overlay.
**Lieferumfang-Bilder** der LED-Masken mit «Light Therapy» im Handbuchtitel.
**Geräte mit echter physikalischer Angabe** (42 °C, 9 Farben, EMS-Frequenz).
**Lippenmaske** «metabolize cutin» — Keratin lösen ist, was ein Peeling tut.

### Werkzeug verbessert
`loesen.mjs` hatte **keine Warteschleife bei Drosselung** und brach in dieser Runde nach
13 von 18 Produkten mit `THROTTLED` ab. Jetzt wartet es acht Sekunden und versucht es bis
zu achtmal — dieselbe Schleife, die die Messskripte längst haben. Ein Abbruch mittendrin
war ungefährlich (der zweite Lauf meldete die 13 als «schon erledigt»), aber er sieht aus
wie ein Fehlschlag.

## ✅ Null-Befund: die Texte derselben 74 Produkte sind sauber

Nach Runde 10 gegengeprüft, **ob die Bilder wirklich die einzige offene Stelle waren**:
Titel und Beschreibung aller 74 Produkte, deren Bilder in den Runden 1 bis 10 gelöst
wurden, gegen 22 harte Muster (Heilung, Therapie, Akne, Ekzem, Entzündung, Migräne,
Rheuma, Arthrose, Schlaflosigkeit, Schmerz, desinfizieren, Bakterien, entgiften,
Fettverbrennung …).

**Ergebnis: 2 Treffer von 74, beide harmlos** — «Mit drei Intensitätsstufen lässt sich die
**Behandlung** individuell anpassen» und «**Photon-Behandlung** mit farbigem Licht». Beides
beschreibt die Anwendung des Geräts, nicht die Heilung eines Zustands.

Das ist der Beleg, der bisher fehlte: die Textbereinigung vom 27.12.2026 hat gehalten, und
die Lücke lag tatsächlich allein im Bild. Bis hierher war das eine Annahme.

## Runde 11: fünfte Charge, 20 Bilder in 16 Produkten

`slice(3400,4400)`: **59 Treffer von 1 000 = 5,9 %**, davon 30 mit hartem Wort, 48 Bilder
alle einzeln angesehen, 20 gelöst, 16 von 16 zurückgelesen.
Stand gesamt: **4 400 von 5 993 gemessen, 130 Bilder in 90 Produkten** gelöst.

### 🚨 Die Quote fällt von 10,7 auf 5,9 % — und das ist echt
Das war zuerst ein Verdacht gegen das eigene Messgerät, weil es zwischen den Runden
repariert worden war (siehe unten). Zwei Gegenproben, beide allein auf der Maschine:

| Probe | Ergebnis |
|---|---|
| 26 bekannte Treffer der vierten Charge neu gelesen | **26 von 26 gefunden, 0 verloren** |
| Derselbe Leser über 100 Produkte der vierten Charge | **7 Treffer — genau wie vorher** |

Dazu geprüft, ob die Chargen vergleichbar sind: gleiche Grösse, 5,52 gegen 5,52 Bilder je
Produkt, und dieselbe Mischung aus Geräten, Pflege und Zubehör (188/187/137 gegen
169/173/162). **Die Differenz liegt also an den Produkten, nicht am Messgerät.**
Vermutung, unbewiesen: Lieferanten liefern Produktfamilien mit derselben Bildvorlage, und
eine Charge mit wenigen solchen Familien hat wenige Treffer. Bei rein zufälliger Verteilung
wäre der Abstand von 10,7 auf 5,9 % mehr als drei Standardabweichungen.

### Die schärfsten Fälle

| Produkt | Im Bild |
|---|---|
| Bauchwickel für die Rückbildung | «assist **lochia discharge**», «**Fix the wound**, reduce **Wound tearing pain**» — Wochenfluss und Kaiserschnittnarbe |
| Kühlende Gel-Mütze | Vier Felder **MIGRAINE · SINUS · CLUSTER · STRESS** mit leidenden Menschen, «**DRUG FREE RELIEF FOR HEADACHES AND MIGRAINES THAT WORKS!**» |
| Heizhandschuh (2 Bilder) | «Hand **tendon sheath therapy**» · «Reduces **Inflammation**», «Relieves Hand **Pain**», «Accelerates **Healing**» |
| Centella-Maske | «**TREATING** REDNESS AND ACNE» mit Vorher-Nachher-Gesicht und «93 % sensitive skin treated · 86 % acne problems are treated · 88 % prevents acne» |
| Lavendelöl (3 Bilder) | «Repair acne-prone skin» · «**Mite removal cleaning**» · «Frequent acne — acne scars are difficult to remove» |
| Haartrimmer | «95 % [Is it safe?] · 87 % [Is it clean?] · 82 % [Will it hurt?]» — erfundene Quoten auf Angstfragen |
| Massagekissen | «**acupuncture points**», «**FengChi Point**» als Wirkmechanismus |
| Pickelpatches | «RESIST **INFLAMMATION**», «ACCELERATE **WOUND HEALING**» |

### Drei neue Formen
1. **Das Wochenbett.** Ein Bauchwickel warb mit Wochenfluss und Wundschmerz nach der Geburt.
   Das ist nicht Kosmetik, sondern eine medizinische Anwendung an einer verletzlichen Gruppe.
2. **Die Angstfrage mit erfundener Quote.** «95 % [Ist es sicher?] — Löst es Hautallergien
   und Entzündungen aus?» erzeugt erst die Sorge und beantwortet sie mit einer Zahl ohne
   Quelle. Zwei voneinander unabhängige Produkte benutzten dasselbe Muster.
3. **Der benannte Akupunkturpunkt.** «FengChi Point» ist ein TCM-Heilkonzept als
   Wirkmechanismus — dieselbe Klasse wie «Unclogging meridian» aus Runde 9.

### Stehen geblieben, mit Grund
**Zeitungspapier als Hintergrund** erzeugte vier Falschtreffer bei einem Damenrasierer: die
Wortsuche las den Zeitungstext. **Verpackungen** mit Produktnamen («BYE BYE ACNE», «Acne
Care Set», «Acne Pimple Patch») — Produktfrage, zu den Artikeln beim Besitzer gelegt.
**Abdeckende Kosmetik** («HOW SUPER COVERAGE TARGETS YOUR CONCERNS» über Akne und
Pigmentflecken) — Abdecken ist nicht Heilen. **Geräte mit echter Angabe** (42 °C, 660/850 nm
ohne Heilwort). Eine **Schlafmaske** mit «soothes eye fatigue» als Grenzfall.

### 🚨 Das Messgerät war kaputt, und der Test dazu auch
`galerie_ocr` las **lange Lieferanten-Infografiken gar nicht**: 489 × 8 000 px braucht
`tesseract --psm 11` **über 400 Sekunden** am Stück. Jetzt werden Bilder über 2 400 px Höhe
in 1 200-px-Kacheln geschnitten — **4,3 s statt über 400, und 2 196 Zeichen statt 0** bei
genau dem Bild, das vorher blockierte. Diese Bilder tragen die schärfsten Versprechen.

Die erste Gegenprobe dazu meldete «8 von 16 Treffern verloren», die zweite «7 von 16» —
**andere sieben**. Ein instabiles Ergebnis ist ein Befund über den Versuchsaufbau, nicht
über die Sache. Zwei hausgemachte Ursachen: der Test schrieb in **dieselbe Ausgabedatei**
wie der laufende Messlauf, und danach teilten sich beide die CPU, worauf die Zeitgrenze
echte Treffer wegwarf (ein normales 900-×-900-Produktbild braucht allein schon **25 s**).
→ Die Regel «Bildläufe nacheinander fahren» gilt auch für den **Test** des Messgeräts.
Und eine Zeitgrenze um `tesseract` muss grosszügig sein: 180 s, nicht 60.

### Nebenbefund: der Handle ist ein Fossil
Das Produkt mit der Migräne-Grafik hat den Handle `kuhlende-migrane-mutze-…`, während der
Titel längst «Kühlende Gel-Mütze für Kopf & Augen» heisst. Die Textbereinigung hat gewirkt,
aber **die Adresse trägt das Heilwort weiter** — und die sieht Google. Wie viele Produkte
das betrifft, ist ungemessen.

## ✅ Null-Befund: 141 Produktadressen tragen ein Heilwort, das der Titel nicht mehr hat

Ausgelöst vom Fund in Runde 11, dass `kuhlende-migrane-mutze-…` inzwischen «Kühlende
Gel-Mütze für Kopf & Augen» heisst. Alle **65 797 aktiven Produkte** per Bulk gelesen und
die Adressen gegen 29 Krankheits- und Heilwörter geprüft.

| | |
|---|---:|
| Adressen mit Heilwort, **nur** in der Adresse | **141** |
| Adressen mit Heilwort, auch im Titel | 72 |

**Die meisten sind Falschtreffer**: «abnehmbarem Kragen» trifft auf «abnehm», ein
«Slimming Top» ist ein Schnitt, ein «Katzennapf für gesunde Halswirbelsäule» ist ein Napf,
und ein «Lehrmodell rheumatischer Handflächenläsionen» ist ein Anatomiemodell, bei dem der
Begriff sachlich richtig ist. Echt heikel sind unter zwanzig, darunter
`vein-cream-gegen-besenreiser-krampfadern`, `lendenwirbel-massagegerat-gegen-ruckenschmerze`
und `vakuum-cupping-massage-mit-fettverbrennung`.

**Die Texte dieser fünf sind alle sauber gelesen worden** — aus «gegen Krampfadern» wurde
«Pflege für müde Beine», aus «gegen Rückenschmerzen» wurde «Entspannung für den Rücken».
Die Bereinigung vom 27.12.2026 hat also gegriffen; zurück blieb nur die Adresse.

### Bewusst nicht geändert
Eine Adresse zu ändern bricht jeden bestehenden Link. **ChatGPT ist der beste Verkaufskanal
des Shops**, und dessen Index wie auch Googles enthält diese Adressen — das wäre ein
sicherer Schaden gegen einen ungemessenen Nutzen. Dazu steht die heikle Aussage weder im
Titel noch im Text noch im Bild. **Festgehalten, nicht angefasst.**

## Runde 12: sechste Charge, 28 Bilder in 23 Produkten

1 000 weitere Beauty-Artikel gemessen (`slice(4400,5400)`): **87 Treffer = 8,7 %**, davon
48 mit hartem Wort. Daraus **71 Bilder extrahiert und alle 71 einzeln angesehen**, in sechs
Zwölfer-Montagen. 31 als Treffer beurteilt.

Damit sind **5 400 von 5 993** Beauty-Artikeln gemessen. Quote über sechs Chargen:
8,3 · 8,8 · 9,2 · 10,7 · 5,9 · **8,7 %**. Stand gesamt: **158 Bilder in 113 Produkten**.

| | |
|---|---:|
| mit `loesen.mjs` gelöst (hingen an keiner Ausführung) | 24 Bilder in 20 Produkten |
| mit `bildzuschnitt-0201` beschnitten, weil sie an Ausführungen hingen | 3 Bilder |
| Ausführung auf ein sauberes Foto umgehängt, Werbebild gelöst | 1 Bild |
| Produkt auf Entwurf, weil die **Packung** das Versprechen trägt | 1 Artikel |

### Die schärfsten Fälle

| Produkt | Im Bild |
|---|---|
| **Vein Cream** | «VARICOSE VEINS CREAM — **Relief Phlebitis Angiitis**», «**VASCULITIS** · VARICOSE VEINS · SPIDER VEINS», «Relieve Symptoms», dazu zwei **Vorher-Nachher**-Paare von Krampfaderbeinen |
| Haaröl | «hair **regrowth** oil», «GROW SAFELY, REFUSE INJURY», vier Vorher-Nachher-Paare von Glatzen |
| Gesichtscreme | «**Treat melasma**, freckles, age spots», «Effective after 2 to 3 weeks of use» mit Hautbildern |
| Sprühgerät | Vergleichstabelle gegen «**Clinic-Level Care**» und «**Hospital-level nursing**», «0 Pain 0 Skin Damage 0 Recovery Period», Preise in Yuan |
| Rotlicht-Matte | «BENEFITS OF RED LIGHT THERAPY: Reduce Inflammation · **Heal Wounds** · Relieve Pain» |
| Grünkohl-Reiniger | Zutatentafel: «anti-inflammatory, immune-enhancing, **pro-ulcer healing**» |
| Augenmassagegerät | «22 natural **health magnets**», «High frequency **magnetic field** Massage Acupoint» |
| Handtrainer | «**Say Goodbye to Wrist Pain**» |

### 🚨 Der Null-Befund bei den Handles war richtig und trotzdem unvollständig
`vein-cream-gegen-besenreiser-krampfadern-202304` war einer der fünf Artikel, deren Adresse
ein Heilwort trägt und deren **Text** ich als sauber gemessen hatte — er heisst im Shop
«Vein Cream · Pflege für müde Beine». Das stimmte. Erst das Bild zeigte, dass die
**Verpackung selbst** «Relief Phlebitis Angiitis» trägt: Phlebitis und Vaskulitis sind
Krankheiten. Der Artikel steht jetzt auf Entwurf (`heilversprechen-packung-besitzerentscheid`)
mit Weiterleitung auf die Körperpflege.
→ Ein sauberer Text ist **kein Beleg für ein sauberes Produkt**. Wer nach Adressen oder
Titeln sucht, misst die Arbeit früherer Runden, nicht den Artikel.

### Zwei neue Formen
1. **Der Vergleich mit der Arztpraxis.** Ein Sprühgerät stellte sich in einer Tabelle neben
   «Clinic-Level Care» und «Hospital-level nursing» und behauptete dasselbe Ergebnis ohne
   «Trauma» und ohne «Recovery Period», zum Zehntel des Preises.
2. **Der Gesundheitsmagnet.** «22 natural health magnets» nennt keine Krankheit, behauptet
   aber eine Gesundheitswirkung eines Magneten — zweite Auflage nach «Magnetic therapy
   massage point» aus Runde 10.

### Stehen geblieben, mit Grund
Augenmasken mit «Relieves Eye Fatigue» (Grenzfall, wie in Runde 11) · «Lip **Treatment**
Balm Set» und «CENTELLA ACNE CLEANSING FOAM» (Produktname auf der Packung) · «Red Light
Therapy Belt» (Produktname neben echten physikalischen Angaben) · ein koreanisches Gel mit
«Decrease swelling» auf der Flasche.

### Falschtreffer: wieder das Zeitungspapier
Eine Lidschattenpalette lag auf einer englischen Zeitung. Dieselbe Falle wie der Damenrasierer
in Runde 11 — das ist damit kein Einzelfall, sondern eine wiederkehrende Bildvorlage.

## ✅ ABGESCHLOSSEN — Runde 13: siebte und letzte Charge, 16 Bilder in 13 Produkten
`slice(5400,5993)`, die letzten 593 Artikel: **45 Treffer = 7,6 %**, 23 davon mit hartem
Wort, **alle 33 Bilder einzeln angesehen**, 16 als Treffer beurteilt und gelöst.
Zurückgelesen: 13 von 13 Produkte «schon erledigt».

**Damit ist der ganze Bereich gemessen: 5 993 von 5 993 Artikeln.**

| Charge | Artikel | Treffer | Quote |
|---|---:|---:|---:|
| 1 | 400 | 33 | 8,3 % |
| 2 | 1 000 | 88 | 8,8 % |
| 3 | 1 000 | 92 | 9,2 % |
| 4 | 1 000 | 107 | 10,7 % |
| 5 | 1 000 | 59 | 5,9 % |
| 6 | 1 000 | 87 | 8,7 % |
| 7 | 593 | 45 | 7,6 % |
| **gesamt** | **5 993** | **511** | **8,5 %** |

Die Hochrechnung «rund 500 Artikel» aus der ersten Stichprobe von 400 trifft es: gezählt
sind es 511. Gelöst oder beschnitten sind über alle Runden **174 Bilder in 126 Produkten** —
das sind die Fälle mit hartem Wort, die ich einzeln angesehen und als Treffer beurteilt habe.

### Der schärfste Fall der Charge: Lähmung als Anwendungsgebiet
Ein Nackenstützkissen (`nackenstutzkissen-mit-massagefunktion-621300`) zeigt eine Tafel
«Press acupoints» mit vier benannten Akupunkturpunkten, und neben zwei davon steht als
Anwendungsgebiet **«Paralysis»**, dazu «Relieve cervical soreness» und «Dizziness, pain».
Ein Kissen, das gegen Lähmung helfen soll. Dieselbe Indikationsliste wie in Runde 10, aber
mit einer Krankheit, die kein Kosmetikprodukt auch nur erwähnen darf.

### Weitere Treffer
Reinigungsschwamm mit «Suitable for all skin types, including: Acne, **Dermatitis**,
**Eczema**» (Hautkrankheiten als Eignung getarnt) · Augenmaske mit «relieve dry eyes, eye
fatigue, **eye pain** … and other eye problems» · Hals-Gerät mit «**Swollen capillaries**»,
«accelerate growth and **healing** of skin cells», «Promote **lymphatic drainage**» ·
Hochfrequenz-Gerät mit Anleitung «Point the electrode to Acne … and start **treatment**»
samt Vorher-Nachher-Gesicht · Teebaum-Gel mit «**Anti-allergy** and Anti-inflammation» ·
ein Brauen- und Wimpernserum («REVIVE THERAPY … DEEP NOURISH LONG AND THICK») mit
Vorher-Nachher-Augen, das auf einer **Mascara**-Seite lag.

### Null-Befund: die Massagegeräte waren sauberer als die Wortsuche meinte
Fünf der Treffer kamen von einem Schröpfgerät, dessen Bilder «ONE KEY PRESSURE RELIEF» und
«No pain during use» tragen. Beides beschreibt das **Gerät** (Unterdruck lösen, Anwendung
tut nicht weh), nicht eine Heilwirkung. Ebenso «Pain index ★★★★★» auf einer Faszienrolle
(Härtegrad) und «medical alcohol cotton» im Lieferumfang eines Nagelsets.
→ Fast jedes zweite harte Wort dieser Charge war ein Falschtreffer. Das Verhältnis
verschlechtert sich, je weiter man von Kosmetik weg ist — ein Vorfilter allein hätte hier
mehr Schaden angerichtet als Nutzen gestiftet.

### Zwei weitere Artikel für die Packungs-Liste beim Besitzer
`breylee-teebaum-gel-30g-620800` (Tube trägt «TEA TREE ACNE MARKS GEL») und
`ingwer-anti-schuppen-shampoo-619300` (Flasche trägt «ANTI-HAIR LOSS SHAMPOO · Promotes
Hair Growth»). Beides steht auf der **Verpackung**, nicht in einem Overlay — dieselbe
Produktfrage wie die übrigen Packungs-Artikel, nicht angefasst.

### Stehen geblieben, mit Grund
Nagellampe mit «Manicurist recommends nail light **therapy** machine» (Aushärten von
Gellack, keine Gesundheitsaussage; die Fachempfehlung ist unbelegt, aber harmlos) ·
Hundetragetuch mit «Beauty/**Medical** Assistance» (Tragehilfe zum Tierarzt) ·
Gesichtsgerät mit «5 COLORS LED **PHOTON THERAPY**» auf der Verpackung.

---

# Nachtrag 2.1.2027 abends: die 59 weichen Treffer sind angesehen — NULL-BEFUND

Die Akte liess offen, dass Treffer mit **weichen** Wörtern («collagen», «whitening») nie
einzeln beurteilt wurden. Das ist jetzt nachgeholt: alle 65 692 aktiven Produkte gegen elf
weiche Wirkwörter gelesen, **jede Fundstelle im Satzzusammenhang angesehen**.

| Wort | Treffer |
|---|---:|
| lifting-effekt | 18 |
| aufhellend | 14 |
| anti-falten | 8 |
| collagen | 8 |
| verjüngt | 6 |
| faltenfrei | 3 |
| whitening | 2 |
| zellerneuerung | 1 |

**59 verschiedene Produkte. Kein einziger Fall rechtfertigt einen Eingriff.**

## Warum die rohe Zahl nichts wert war
Ein grosser Teil der Treffer ist **gar keine Kosmetik**:

| Produkt | Wort | was es wirklich heisst |
|---|---|---|
| Kurzarm-Top | anti-falten | **knitterfrei** (Stoff) |
| Retro-Arbeitshose | faltenfrei | ebenso |
| Boots-Lenkrad, 32 cm | verjüngt | die **Form** verjüngt sich |
| Nahtloser Body Shaper | lifting-effekt | Formwäsche, optisch |

→ Wieder dasselbe Muster wie bei der Markenliste (dort waren 2 968 von 5 239 Treffern die
Farbe «Braun»): **ein Wortfilter über einen gemischten Katalog misst zur Hälfte etwas
anderes als gemeint.**

## Die Kosmetikfälle, beurteilt
Was übrig bleibt, ist **übliche, zulässige Kosmetikwerbung**: «aufhellendes Rouge»
(Farbe), «Matt, aufhellend und farbgebend» (Lidschatten), «Arbutin wirkt aufhellend»
(Wirkstoff, kosmetisch zulässig), «Anti-Falten-Creme» (in CH und EU verbreiteter,
zulässiger Anspruch), «fühlt sich straffer und verjüngt an» (bewusst abgeschwächt),
«regt die Zellerneuerung an» bei einem Mikrodermabrasionsgerät (physikalisch zutreffend,
Peeling tut genau das).

**Was fehlt, ist entscheidend: der Krankheitsbezug.** Die harten Treffer dieser Akte hiessen
«Relief Phlebitis Angiitis», «Therapie», «Hautverjüngung» als Behandlung. Nichts davon
kommt hier vor.

→ **Die Trennlinie ist damit schärfer: Nicht das Wort entscheidet, sondern ob eine Krankheit
oder eine Behandlung benannt wird.** «Aufhellend» ist in einem Rouge eine Farbe, in einer
Creme ein zulässiger Pflegeanspruch und erst dann ein Problem, wenn daneben eine Diagnose
steht.

**Nichts geändert, nichts gesperrt.** Ein Null-Befund, der 59 Produkte vor einem unnötigen
Eingriff bewahrt.

## ⚠️ Das schliesst die offene Zeile dieser Akte NICHT
Weiter oben steht unter «Offen»: «Die **68 Treffer mit weichem Wort** sind nie angesehen
worden.» Diese 68 sind **Funde in BILDERN**, aus der Texterkennung. Geprüft wurden hier
**Titel und Beschreibung** — andere Fundstellen, andere Menge. Die 68 Bildtreffer bleiben
offen, und sie zu prüfen ist schwerer als gedacht: die Texterkennung liest auf schräg
liegenden Verpackungen kaum etwas (`dropship/ocr-grenze-0201/`).

→ **Eine Zahl, die gleich klingt, ist nicht dieselbe Menge.** Beinahe hätte ich eine offene
Zeile als erledigt gemeldet, weil «59 weiche Treffer» wie «68 weiche Treffer» aussah.
