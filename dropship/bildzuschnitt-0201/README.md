# Werbetext aus Bildern schneiden, statt die Bilder zu löschen

2.1.2027. Drei Korrekturen auf Ansage des Besitzers («mach fix»).

## Warum ein eigenes Werkzeug

Die Arbeit an Wirkversprechen in Bildern (`dropship/wirkbilder-0201/`) löst ein Bild vom
Produkt, wenn es ein Heilversprechen trägt. Das geht nur, solange das Bild **an keiner
Ausführung hängt**. Hängt es an einer, würde das Lösen die Farbwahl blind machen — genau
die Ursache, aus der Bestellung #1046 erstattet wurde («das Bild zeigt nicht, was
geliefert wird»).

Darum blieben in Runde 10 sechs Bilder mit Fettverbrennungs-Versprechen stehen. Dieses
Werkzeug schliesst die Lücke: es **schneidet den Werbetext weg**, lädt das beschnittene
Bild hoch, hängt die Ausführung darauf um und löst erst dann das Original.

## Was live ist

| Produkt | vorher im Bild | jetzt |
|---|---|---|
| Massagegerät für Nacken und Schultern | «Slimming belly magic tool, sweating and fat burning» auf **allen fünf** Farbfotos, «Rapid fat burning» auf dem sechsten, «Fat shock, fat burning and fat removal», «Lazy people can also lose fat easily» | fünf beschnittene Farbfotos mit Farbname und Lieferumfang, zwei Bilder gelöst |
| Massage-Hose mit Mikrostrom | «Narrow the lower abdomen · **Flatten belly fat** · Lift the hips» auf beiden Ausführungsbildern, «Insufficient curves?», «30 minutes EMS training = 1 hour traditional fitness», «Support customized LOGO» | zwei beschnittene Bilder, auf denen **Masse, Steuergerät, Akku und Heizstufe bleiben** — die unterscheiden die zwei Ausführungen —, zwei Bilder gelöst |
| Futter- und Wasserspender für Haustiere | Titelbild mit den Labels «Mint green \| GREEN» und «Plastic bowl» und vier Masslinien | beschnittenes Titelbild ohne Text, steht an Platz 1; das alte bleibt in der Galerie, wo Masse nützlich sind |

**Zurückgelesen:** alle sieben Bilder des Massagegeräts und alle vier der Hose sind weg,
jede der sieben Ausführungen trägt das neue Bild, beim Spender steht das beschnittene
Foto vorn. Jedes der acht Zuschnitte ist vor dem Hochladen **einzeln angesehen** worden.

## Dazu: zwei Artikel auf Entwurf

`acne-essence-30-ml-200896` («EKBER SALICYLIC ACID **ANTI ACNE SERUM**», dazu im Bild
«Acne treatment», «Fade acne marks») und `teebaum-akne-gesichtstonic-625300` («BREYLEE TEA
TREE **ACNE FACIAL TONER**», im Bild «remove acne») stehen auf **Entwurf** mit dem Tag
`akne-packung-besitzerentscheid`, beide Adressen leiten auf ihre Kategorie. Der Anspruch
steht hier **auf der Verpackung selbst**; ein Bildschnitt hilft da nicht, das ist eine
Produktentscheidung.

## 🚨 Der Befund hinter dem Befund

Beim Massagegerät trug **jedes einzelne Farbfoto** denselben Werbekasten. Ein Ersatz aus
der eigenen Galerie war unmöglich, und «das eine schlimme Bild löschen» hätte nichts
geholfen. → Wo der Lieferant sein Versprechen in die **Bildvorlage** legt, ist kein Bild
sauber, und nur der Schnitt hilft.

## Befehle

```
node setzen.mjs pruefen     # Gegenprobe: was steht noch, welche Ausführung trägt was
node setzen.mjs schreiben   # hochladen, umhängen, lösen, nach vorn stellen
node setzen.mjs zurueck     # Rücknahme aus sicherung.json
```

`zurueck` hängt die gelösten Originale wieder an und setzt die Ausführungen auf ihr altes
Bild zurück. Die neuen Bilder bleiben dabei in der Galerie und müssen von Hand weg.
