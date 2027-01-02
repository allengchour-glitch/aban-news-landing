# Kleine Modelle

Der Seitenbau legt zu den 3D-Modellen gepackte Kopien unter `/models/klein/` ab. Der Lader der Spiele holt zuerst die
kleine Fassung. Fehlt sie oder scheitert das Laden, kommt das Original. Spielcode, Modelle im Repo und die Android-Pakete
bleiben unverändert.

**GEMESSEN am 02.01.2027:** Traumhaus lud am Handy 388 Modelle mit 183 MB. 706 von 911 Modellen schrumpfen zusammen
von 319 auf 84 MB, der Speicher für ihre Formen halbiert sich (248 auf 115 MB). Der Schritt dauert im Bau rund fünf Sekunden.

## Ablauf

| Datei | Aufgabe |
| --- | --- |
| `packen.mjs` | packt im fertigen Seitenordner alle Modelle, prüft jedes gegen das Original, hängt Liste, Entpacker und Umweg an `js/vendor/GLTFLoader.js` **im Seitenordner** an |
| `lader.js` | der Umweg: erst `/models/klein/<name>.glb?v=<Prüfsumme>`, bei einem Ladefehler genau einmal das Original |
| `gltfpack/` | Packwerkzeug 1.3.0 (MIT, Arseny Kapoulkine), unverändert aus dem npm-Paket `gltfpack` |
| `meshopt_decoder_reference.js` | Entpacker in reinem JavaScript (MIT, Jasper St. Pierre), ohne die Exportzeile. Die schnellere WebAssembly-Fassung bräuchte `wasm-unsafe-eval` in den Sicherheitsregeln. Alle Traumhaus-Modelle zusammen brauchen hier 0,24 s |
| `test.mjs` | Prüfungen ohne Browser: `node --test tools/modelle_klein/test.mjs` |
| `vergleich.cjs` | zeichnet jedes Modell aus beiden Dateien und vergleicht Aufbau und Bild |

Lokal (ohne Seitenbau) laden die Spiele die Originale. Die Endfassung ansehen:

```
bash build-pages.sh          # oder nur: node tools/modelle_klein/packen.mjs <Ordner mit models/ und js/vendor/>
GENAU=1 node tools/modelle_klein/packen.mjs <Ordner>   # nennt zu jedem Original den Grund
```

`?grosseModelle` an der Adresse eines Spiels schaltet den Umweg ab. Damit lässt sich prüfen, ob ein Fehler an den kleinen
Modellen liegt.

## Was klein wird und was nicht

Ein Modell wird nur klein ausgeliefert, wenn danach alles gleich ist: Knoten, Namen, Lage, Zusatzdaten, Stoffe, Angaben je
Teil, Masse, sichtbare Dreiecke und ihre Richtung. Sonst bleibt das Original, ohne dass jemand etwas tun muss:

* **bewegt** (Figuren, Karussells): Skelette und Bewegungen bleiben unangetastet
* **weicht ab**: meist Kenney-Modelle, deren Teile sich ein grösseres Punktefeld teilen; ihre Hülle würde kleiner
* **lohnt nicht**: besteht vor allem aus Bildern

Neue Modelle laufen von selbst mit. Zahlen und Gründe stehen im Protokoll des Seitenbaus («Kleine Modelle: …»).

## Gut zu wissen

* **Formen vor dem Verändern klonen.** Gleiche Teile eines Modells teilen sich in der kleinen Fassung eine Form
  (`geometry`). Alle Kopien eines Modells teilen sie ohnehin, die Regel galt also schon (Dellen am Auto klonen zuerst).
* Der Umweg stellt die Teile nach dem Laden in die Reihenfolge der Datei, wie beim Original. Ohne das rutschen gleiche Teile
  vor (bei 290 Modellen gemessen). Wer ein gepacktes Modell an diesem Lader vorbei lädt, hat die falsche Reihenfolge.
* Seiten mit eigenem Ladeweg (Lebenspfad, Neon Survivor, Neon Racer) fragen `THREE.GLTFLoader.klein(url)` nach der Adresse.
  Ohne den Seitenbau gibt es die Funktion nicht, darum steht dort `THREE.GLTFLoader.klein ? … : url`.
* Neun Häuser und Buden zeigen im Bildvergleich bis zu 2,6 % andere Punkte. Dort liegen schon im Original zwei Flächen genau
  aufeinander und flimmern (`th47_villa_giebel`, `th47_villa_walm`, `th3_kiosk`, `th37_schiessbude`, `th44_kasse`,
  `th43_feuerwache`, `th34_beispielhaus`, `th42_schule`, `th43_wachhof`).
* Ausschalten: die Zeile mit `packen.mjs` aus `build-pages.sh` nehmen.
