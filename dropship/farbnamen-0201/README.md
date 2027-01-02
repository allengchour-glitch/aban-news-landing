# Farbnamen, die nur einen Akzent meinen — 2.1.2027

## Woher das kommt
Bestellung **#1046** wurde am 24.11.2026 voll erstattet. Grund laut Notiz: «Farbe nicht wie
bestellt (Schwarz nicht wie Bild)». Beim Nachsehen war die Ursache eindeutig: **das Gerät ist
weiss**, und «Gelb», «Blau», «Schwarz» benannten nur den farbigen **Zierrahmen**.
Die Ausführung «Schwarz» war längst gesperrt — Gelb und Blau verkauften sich unter demselben
irreführenden Namen weiter.

Das ist kein Einzelfall, sondern dieselbe Familie wie Googles Bildsperren: **eine Zahl oder
ein Wort sagt nichts über das, was auf dem Bild zu sehen ist.**

## Werkzeug
`farbnamen.mjs`, nur für den Handstart, in drei Schritten:

| Modus | Was er tut |
|---|---|
| `holen [ab] [anzahl]` | Geräte mit reiner Farbauswahl samt **Variantenbild-Adressen** ausgeben |
| `pruefen <plan.json>` | Plan gegen den Ist-Stand halten, nichts schreiben |
| `schreiben <plan.json>` | Optionswerte setzen und zurücklesen |
| `zurueck <plan.json>` | dieselbe Zuordnung rückwärts |

**Zwischen `holen` und `pruefen` gehört ein Blick auf die Bilder** — der Schritt lässt sich
nicht automatisieren und soll es auch nicht. Das Werkzeug bricht für ein Produkt ab, wenn nur
ein Teil der Werte zum Plan passt: dann hat jemand die Auswahl inzwischen geändert.

Plan:
```json
{ "umbenennen": [ { "handle": "…", "option": "Farbe",
  "werte": { "Gelb": "Weiss mit gelbem Rahmen" } } ] }
```

## ✅ Behoben (live, zurückgelesen)
| Produkt | vorher | nachher |
|---|---|---|
| `mini-projektor-1080p-yg300-kompakt-leicht-e96804` | Gelb / Blau / Schwarz | Weiss mit gelbem/blauem/schwarzem Rahmen |
| `mini-bluetooth-speaker-…-mit-saugnapf` | Rot / Gold / Orange / Blau | Schwarz mit rotem/gelbem/orangem/türkisem Ring |

Beim Lautsprecher ist die Ringfarbe ein **Urteil am Bild**: was als «Gold» verkauft wurde,
ist ein gelber Ring, was als «Blau» verkauft wurde, ist türkis.
Beide stehen in `dropship/auswahl-handuebersetzt.json`, damit der tägliche Lauf sie nicht
zurückdreht.

## 🚨 Ein zweiter Fehlertyp, den ich NICHT angefasst habe
Bei zwei Produkten zeigt das Variantenbild **dasselbe schwarze Gerät wie die schwarze
Ausführung**, nur mit einem englischen Farbwort daraufgeschrieben:

| Produkt | Ausführung | Bild |
|---|---|---|
| `led-projektor-aurora-stimmungslicht-612400` | Weiss | schwarzes Gerät mit rotem «White» |
| `sportbrille-mit-kamerafunktion-634700` | Rot | schwarze Brille mit «Red» |

**Bei CJ nachgeschlagen: beide Farben gibt es wirklich** (`White-EU` bzw. `Red` sind eigene
Varianten mit eigener Nummer). Der **Name stimmt also** — nur hat der Lieferant für die
zweite Farbe kein Foto und hat das Wort aufs schwarze Bild geschrieben. **CJs eigenes
Variantenbild ist dasselbe.**

→ **Nichts geändert.** Ein besseres Bild gibt es nicht, und den richtigen Namen zu ändern
würde es schlechter machen. Wer das lösen will, braucht ein echtes Foto der zweiten Farbe —
das ist eine Frage an den Lieferanten, keine Datenkorrektur.
(Die Stecker sind übrigens richtig gesetzt: die Shop-Varianten hängen an `Black-EU` und
`White-EU`, nicht an den US- oder UK-Nummern.)

## Wie gross ist das Problem? Obermenge gemessen, Problemmenge nicht
| | |
|---|---:|
| aktive Produkte | 65 971 |
| mit einer Farb-Option | 39 093 |
| davon **ausschliesslich reine Farbwörter** | **11 548** |

**Das ist die Obermenge, nicht die Problemmenge.** Ein schwarzes Kleid in «Schwarz» ist
richtig benannt. Betroffen sind **Geräte**, die weiss oder schwarz sind und einen farbigen
Akzent tragen. In zwei Chargen von zusammen 24 angesehenen Geräten: **2 klare Treffer**
(beide behoben) und 2 Fälle des zweiten Typs oben.
→ **Aus 24 angesehenen Geräten lässt sich keine Quote für 11 548 Produkte ableiten**, und ein
Arbeitsgang nach dieser Zahl wäre genau der Fehler, den die Bildsperren schon zweimal gezeigt
haben. Wer weitermacht: Elektronik nehmen, Variantenbilder ansehen, in kleinen Chargen.

Siehe auch `dropship/gtin-pruefung-0201/README.md` (dort steht, warum der Direktzugang zu
Shopify wieder funktioniert — die Messungen hier liefen ohne Workflow).

---

# Zweiter Fund: zwei Farben, ein Bild (2.1.2027)

Beim Durchsehen der dritten Charge fiel auf, dass bei `pedometer-sport-armbanduhr-911360`
die Ausführung **«Grün» genau dieselbe Bild-URL trug wie «Schwarz»**. Wer Grün wählte, sah
eine schwarze Uhr. Das ist dieselbe Klasse wie Erstattung #1046 («das Bild zeigt nicht, was
geliefert wird»), aber **ohne Bildurteil auffindbar**: Bild-URLs sind Daten, kein Eindruck.

## Messgerät `doppelbild.mjs` (nur lesend, Bulk über den ganzen Katalog)

| | |
|---|---:|
| aktive Produkte | 65 962 |
| Varianten | 762 506 |
| vollständig gelesen | ja |
| Produkte mit mindestens zwei reinen Farben | 7 335 |
| davon gar kein Variantenbild | 14 |
| davon nur ein einziges Bild | 82 |
| **mehrere Bilder, aber zwei Farben teilen eines** | **33** |
| mehrere Bilder, einzelne Farbe ganz ohne Bild | 23 |

### 🚨 Die erste Fassung mass das Falsche
Sie zählte **764** Treffer — und der grösste war ein Herrenschuh mit «100 Farben»:
dort steckt die **Grösse im Farbfeld** («6-Khaki», «7-Khaki»), und alle Grössen einer Farbe
teilen ihr Bild völlig zu Recht. Ebenso «102 · 2 Stück» gegen «102 · 3 Stück» beim Concealer.
Erst die Einschränkung auf **restlos reine Farbwörter** (und auf Produkte, bei denen *jede*
Ausführung eine trägt) liess 33 echte Fälle übrig.
**Lehre: ein Zähler, der 764 meldet, hat meistens die Menge falsch abgegrenzt, nicht 764
Fehler gefunden.** Die ersten zwanzig Treffer einzeln lesen, bevor man der Zahl glaubt.

## Alle 33 angesehen — 7 korrigiert, LIVE

Zu jedem der 33 Produkte die ganze Galerie als Kontaktbogen geprüft (227 Bilder), beschriftet
mit der Ausführung, die jedes Bild trägt. Korrigiert wurde nur, wo in der Galerie **ein Foto
der fehlenden Farbe schon lag**:

| Produkt | Ausführung | vorher | jetzt |
|---|---|---|---|
| `hundesnackteller-311680` | Violett | türkiser Napf | violetter Napf |
| `kabelloser-lautsprecher-c377e4` | Grau | hellsilbern | dunkelgrau |
| `pedometer-sport-armbanduhr-911360` | Grün | schwarze Uhr | dunkelgrüne Uhr |
| `frischhaltebox-…-554176` | Rosa | blaue Box | rosa Box |
| `faltbare-trinkflasche-…-1d3fa4` | Blau | alle Farben nebeneinander | blaue Flasche |
| `sternenmond-quarzuhr-fa2eaa` | Gold | silbernes Mesh-Band | roségoldene Uhr |
| `xiaomi-sanzhu-metall-armband-d0385f` | Gold | silbernes Strassband | roségoldenes |

Trockenlauf 7 von 7, Schreiblauf 7 von 7 (je Variante sofort zurückgelesen), Gegenprobe
«steht schon richtig» 7 von 7. Sicherung in `sicherung-bilder.json`, **Rücknahme:**
`node dropship/farbnamen-0201/zuordnen.mjs zurueck`.

## Die übrigen 26: kein Bild da, das man hinhängen könnte
Bei ihnen liegt in der Galerie **kein Foto der zweiten Farbe** — der Lieferant hat nur ein
Gruppenbild (Reiseadapter, Brust-Expander, USB-Joystick, X6-Armband) oder gar nichts
(Ventilkappe, Druckerpatrone, deren Farbe die Tinte meint). Ein falsches Bild durch ein
anderes falsches zu ersetzen hilft niemandem; das ist eine Frage an den Lieferanten.
Bei zwei Rucksäcken («Rot» gegen «Dunkelrot», «Dunkelgrau» gegen «Schwarz») wäre ein Bild da,
aber **ich kann die beiden Töne am Foto nicht sicher auseinanderhalten** — darum nicht
angefasst.

## Ungemessen
Wirkung auf Käufe und Erstattungen. Ob die 23 Produkte mit einer Farbe ganz ohne Bild
dasselbe Problem in milderer Form sind (dort zeigt die Seite das Titelbild, nicht ein
falsches Farbfoto) — das wäre der nächste Schritt.

---

# Dritter Fund: eine Farbe ganz ohne Bild (2.1.2027)

Dieselbe Messung zählt 23 Produkte, bei denen **eine Ausführung gar kein Variantenbild hat**,
obwohl die anderen eines haben. Der Schaden ist milder als beim geteilten Bild (die Seite
zeigt dann das Titelbild statt eines falschen Farbfotos), die Abhilfe dafür oft einfacher:
das passende Foto liegt meist schon in der Galerie, nur hängt es an keiner Ausführung.

**Alle 23 Galerien angesehen (183 Bilder). 15 Zuordnungen in 14 Produkten, LIVE:**
Roll-Leine Grün · Kabelmuster-Pullover Schwarz · V-Neck-Camisole Weiss und Pink ·
Strick-Cardigan Blau · Mink-Velvet-Cardigan Weiss und Blau · Steampunk-Halbmaske Schwarz ·
Flaschenöffner Weiss · Digitaluhr Gelb · Nano-Spray Rosa · V-Face-Gerät Lavendel ·
Shisha-Ventil Gelb · Polierstift Roségold · Glätteisen-Kamm Schwarz.
Trockenlauf 15/15, Schreiblauf 15/15 (je Variante zurückgelesen), Gegenprobe 15/15.

**9 nicht angefasst**, weil in der Galerie kein Foto der fehlenden Farbe liegt:
Drifting-Rucksack (Schwarz), Zeitzonen-Uhr (Orange), Vintage-Cap (Schwarz), Hundeleine
(Schwarz), Silikon-Tastatur (Schwarz), Thermo-Tasche (Grau), Bohrhilfe (Gelb),
Color-Block-Pullover (Beige), Bleistiftspitzer (Blau).
Bei Cardigan Khaki, Pullover Beige und Spitzer Blau wäre ein Kandidat da, aber **die Töne
sind am Foto nicht sicher von Nachbarfarben zu trennen** (Beige gegen Khaki, Blau gegen eine
Zweierpackung) — im Zweifel nichts ändern.

## 🚨 Falle beim Zuordnen: der Variantentitel ist nicht der Farbname
Beim Kabelmuster-Pullover heisst die Ausführung «Schwarz / Einheitsgrösse»: der Titel trägt
**alle** Optionen. Ein Abgleich auf Gleichheit mit «Schwarz» findet nichts und bricht ab.
Jetzt zählt auch ein Titel, der mit der Farbe und « / » beginnt.
Gut, dass der Abgleich hart abbrach statt still nichts zu tun — ein stiller Skip hätte
«15 ok» gemeldet und 14 Produkte nicht angefasst.

## Die Wirkung der ersten Runde ist gemessen
Derselbe Lauf, nach den 7 Korrekturen vom selben Tag: **«zwei Farben teilen ein Bild» 33 → 26.**
Genau die 7. Die Messung und die Korrektur passen zusammen.
**Eine Einschränkung:** der zweite Lauf meldete `vollstaendig: NEIN` (Produkte plus Varianten
ergaben nicht genau die Objektzahl). Im Shop importiert eine andere Sitzung laufend; während
eines Bulk-Laufs ändert sich der Katalog. Für eine Differenz von 7 ist das ohne Belang, für
eine Vollzählung nicht: dort auf `vollstaendig: ja` bestehen.

## Runde 2 (2.1.2027): 54 weitere Geräte angesehen, 4 Treffer
Chargen `holen 10 14`, `holen 24 20` und `holen 44 20`, zusammen **54 Produkte mit 137
Variantenbildern**, alle als Kontaktbogen selbst angesehen.

| Produkt | vorher | nachher | warum |
|---|---|---|---|
| `kabellose-kopfhorer-flowpods-bluetooth-tws-637500` | Blau | Grau mit blauem Leuchtring | Gerät ist grau, blau ist nur der Leuchtring |
| `e-sports-in-ear-bluetooth-headset-kabellos-618900` | Silber / Rot / Gelb | Schwarz mit silbernem / rotem / gelbem Oberteil | Ladebox ist schwarz, nur der Deckel trägt die Farbe |
| `multifunktionale-sportuhr-mit-dual-display-606700` | Gold / Blau | Schwarz mit goldenen / blauen Ziffern | Uhr ist schwarz, nur Ziffern und Zeiger tragen die Farbe |
| `grune-epoxy-blumen-taschenuhr-636000` | Blau / Grün | Bronze mit blauem / grünem Blumendekor | Gehäuse ist bronzefarben, die Farbe meint das Emaille-Dekor |

Beide live, zurückgelesen, und in `dropship/auswahl-handuebersetzt.json` eingetragen, damit
der tägliche Lauf sie nicht zurückdreht.

**Trefferquote: 4 von 54.** Die meisten Farbnamen stimmen — auch dort, wo man es nicht
erwartet (die Nagellampe «Pink» ist wirklich rosa, die Smartwatch «Grün» wirklich grün).
→ **Darum bleibt der Arbeitsgang beim Bild und wird nicht zur Massenänderung.** Eine
Wortregel hätte hier 54 Produkte angefasst und 50 davon verschlechtert.

### Nebenbefunde, NICHT in diesem Arbeitsgang behoben
- **Englische Werbeschrift im Variantenbild**: RGB-Gamepad («Black», «White», «Pink»),
  Sportarmband 833216 («Black», «Blue», «Pink»), Smartwatch 612800 (ganzes Werbeplakat
  «AS9 BIG 2.3 SMART SPORTS WATCH»). Das ist die Familie der Google-Bildsperren, nicht
  der Farbnamen.
- **Gruppenbild statt Farbfoto**: `smart-armband-mit-hd-farbdisplay-368960` zeigt bei «Blau»
  drei Uhren nebeneinander; `smartwatch-multi-armband-kit-621600` zeigt bei «Schwarz» und
  «Silber» dasselbe Kartonfoto.
- **Bei Uhren meint die Farbe meist das Armband** (Gehäuse silbern, Band orange). Das ist im
  Handel üblich und wurde bewusst **nicht** umbenannt — sonst hiesse jede Uhr doppelt.

### Unklar geblieben, bewusst nicht angefasst
`wasserdichte-outdoor-sportuhr-mit-leuchtfunkti-615800` «Blau»: das Variantenbild ist
sichtbar dasselbe Foto wie «Silber», nur der Hintergrund und der Ärmel sind blau eingefärbt.
**Ob die Uhr selbst blau ist, lässt sich am Bild nicht entscheiden** — und einen Namen zu
ändern, der vielleicht stimmt, macht es schlechter. Wer das klären will, schlägt die
Variante bei CJ nach.

### Regel, die sich in Runde 2 herausgebildet hat
**Bei Uhren meint die Farbe das Armband oder das Zifferblatt — das ist im Handel üblich und
bleibt.** Ein Fall wird erst dann zum Fehler, wenn der Farbname ein Merkmal benennt, das
am Produkt kaum zu sehen ist: goldene **Ziffern** auf einer schwarzen Uhr, ein blauer
**Leuchtring** an einem grauen Kopfhörer, ein farbiger **Deckel** an einer schwarzen Ladebox.

## Runde 3 (2.1.2027): das fehlende Foto liegt beim Lieferanten — 22 Farben versorgt
Die früheren Runden liessen Fälle liegen mit der Begründung «kein Foto der zweiten Farbe in
der Galerie». **Das war die falsche Quelle.** CJ führt zu jeder Variante ein eigenes
`variantImage`, das beim Import oft nicht mitkam.

Neu gemessen (`doppelbild.mjs`, 65 882 Produkte, `vollstaendig: ja`):
**26 Produkte, bei denen zwei Farben ein Bild teilen, 12 mit einer Farbe ganz ohne Bild** —
zusammen **38 Produkte mit 75 offenen Farben**.
`cjfarbbild.mjs` (nur lesend) fragt für jede offene Farbe über **dieselbe Artikelnummer**
beim Lieferanten nach: **für alle 75 liegt dort ein Bild.**

### 🚨 Die passende Artikelnummer heisst nicht, dass das Bild die Farbe zeigt
Von 75 Vorschlägen blieben nach zwei Filtern **22** übrig:
1. **Mechanisch:** gehört dieselbe CJ-Bildadresse mehreren Varianten, ist sie kein
   Farbfoto, sondern ein Gruppenbild → 44 Vorschläge verworfen.
2. **Am Bild:** von den 31 verbliebenen waren **9 unbrauchbar** — Werbegrafik mit
   englischem Text («25W fast charging», «Waterproof and dustproof»), Verpackungsfoto,
   Spiegelselfie, oder schlicht die falsche Farbe: «Grau» zeigte eine **schwarze** Tasche
   mit aufgeschriebenem «Grey», «Gelb» eine **orange** Bohrhilfe im Karton.

**LIVE, zurückgelesen: 22 Farben in 12 Produkten** (`cjbildladen.mjs`, Sicherung in
`sicherung-cjbilder.json`, Rücknahme `zurueck`). Gegenprobe über **alle 53 Farben dieser
12 Produkte**: keine teilt mehr ein Bild, keine ist ohne, und jedes Foto zeigt die
benannte Farbe.

### 🚨 Der Fehler, den die erste Fassung gemacht hat
Sie übersprang eine Farbe, sobald deren Bild keiner anderen Farbe mehr gehörte. Das ist
falsch: teilten A und B ein Bild und bekommt **A** ein neues, bleibt **B** das alte — und das
zeigte vielleicht A. Genau so geschehen bei der Paar-Quarzuhr: «Silber-Weiss» trug nach dem
ersten Lauf das **bicolor** Foto von «Gold-Weiss». Jetzt wird jeder geprüfte Planeintrag
gesetzt; übersprungen wird nur, was schon aus derselben Quelle stammt.
→ **Lehre: «trägt jetzt ein Bild allein» ist kein Beweis, dass es das richtige ist.**

### Offen geblieben
- **26 Produkte**, deren CJ-Bild ein Gruppenbild ist oder die benannte Farbe nicht zeigt.
  Dort hilft nur ein Foto vom Lieferanten — eine Frage an CJ, keine Datenkorrektur.
- `blumen-katzennapf-aus-keramik-616100` «Violett»: **weder Shop noch CJ haben ein violettes
  Foto**; die Variante zeigt weiter den rosa Napf.
- Zwei Fahrradlampen-Fotos tragen klein «Black red» bzw. «Black white». Eine Farbangabe ist
  kein Werbetext, darum übernommen — bei einer Google-Bildsperre hier zuerst nachsehen.
