# Freie Bewegungen für unsere Figuren

[Mesh2Motion](https://app.mesh2motion.org) bietet 250 fertige Bewegungen für Menschen, dazu welche für Vögel, Füchse, Fische,
Spinnen, Schlangen und Drachen. Programm MIT, Bewegungen, Modelle und Skelette **CC0** (gelesen im Readme des Projekts, 02.01.2027).
`umrechnen.js` überträgt sie auf unser Skelett mit 24 Knochen (`Hips`, `LeftArm`, …).

**Im Einsatz seit 02.01.2027: Lebenspfad.** Acht der neun wählbaren Anime-Figuren stehen ruhig statt in Kampfhaltung, drehen am Rad,
jubeln, klatschen, winken, tanzen, überlegen, staunen und seufzen (`js/lebenspfad/anime-gesten.js`, elf Bewegungen, 45 KB gepackt,
lädt erst mit der ersten solchen Figur). Die Daten schreibt `gesten-bauen.cjs`, geprüft wird mit `spiele-dev/lebenspfad/anime-gesten-qa.cjs`.

**GEMESSEN am Bild:**

| Figur | Ergebnis |
| --- | --- |
| `anime_hero`, `anime_warrior`, `anime_mage`, `anime_schoolgirl`, `anime_girl`, `anime_boy`, `anime_girl2` | gut, tiefste Stelle im Stand höchstens 3 % der Körperhöhe über oder unter dem Boden |
| `anime_ninja` | gut, braucht eine eigene Drehung der Füsse: Er ist mitten im Sprung gespeichert (Werte in `gesten-bauen.cjs`) |
| `th_mann`, `th_frau` (Traumhaus), `anime_boy2` | **Arme nicht verwendbar:** die Hände sind mit der Kleidung verwachsen, jeder gehobene Arm zieht den Stoff mit. Ruhiges Sitzen und Gehen sehen gut aus |

Die übrigen Figuren mit diesem Skelett (`class_*`, `hero_meshy*`, `monster_*`) sind nicht geprüft.
Wer Max und Mia winken lassen will, braucht zuerst neue Figuren mit freien Armen.

## So geht es

```
# 1. Skelett und gewünschte Bewegungen holen (je rund 60 KB)
mkdir -p /tmp/clips && cd /tmp/clips
for f in skeleton animations/greeting animations/sitting-idle; do
  curl -sSO "https://app.mesh2motion.org/assets/human/$f.glb"; done
# 2. Bilderbogen zeichnen und ansehen, erst danach einbauen
NODE_PATH=$(npm root -g) node spiele-dev/bewegungen/bogen.cjs anime_boy /tmp/clips /tmp/bogen.png greeting,sitting-idle 2
```

Im Spiel: Figur, `skeleton.glb` und die Bewegung laden, dann

```js
var sg = Bewegungen.grundstellung(skelett.scene), zg = Bewegungen.grundstellung(figur);   // vor der ersten Bewegung der Figur
var clip = Bewegungen.umrechnen(bewegung.animations[0], skelett.scene, sg, figur, zg);    // 2 bis 12 ms
new THREE.AnimationMixer(figur).clipAction(clip).play();
```

* Die Dateien sind gepackt. Der Lader braucht dafür `setMeshoptDecoder(MeshoptDecoder)`; auf der fertigen Seite ist das schon
  so (`tools/modelle_klein`), lokal den Entpacker von dort laden.
* Die Bewegung verschiebt auch die Hüfte (`Hips.position`), sonst sässe die Figur in der Luft. Die Höhe der Sitzfläche gehört
  darum zum Modell: am Bild prüfen. Das Mass dafür ist die Beinlänge, nicht die Höhe der Hüfte in der Datei: Bei gebeugten Beinen
  stand die Figur sonst bis 20 cm im Boden.
* Für ein Spiel, das nur wenige Bewegungen braucht, die fertigen Daten einbauen (`gesten-bauen.cjs`) statt zehn Dateien zu laden.
* Zum Überblenden mit dem eigenen Gehen den vorhandenen Weg im Traumhaus nehmen (`animBibAn`, `traumhaus.html`).

## Was es gibt (Auswahl, Dateiname meist klein mit Bindestrichen)

* **Alltag:** Consume, Interact, Knock, Open Door, Pick Up, PickUp_Table, Push, Rope Pull, Throw Object, Sitting Writing
* **Arbeit:** Chop_Tree, Chop_Wood, Farm_Harvest, Farm_PlantSeed, Farm_Watering, Fixing_Kneeling, Hammering, Mining, Shovel Dig
* **Stehen und Sitzen:** Idle_A, Idle_FoldArms, Idle_Talking, Idle_TalkingPhone, Idle Listening, Idle_Rail, Idle_Lantern, Driving,
  Kneel, Sitting_Enter, Sitting_Idle, Sitting_Talking, Sitting_Exit, Sleeping
* **Gehen:** Walk, Walk_Relaxed, Walk_Happy, Walk_Formal, Walk_Carry, Walk_Texting, Walk_Cautious, Jog, Sprint, Swim_Fwd, Climb Ladder
* **Gefühle und Feste:** Greeting, Clapping, Cheer_One_arm, Cheering_Two_Hands, Dance_Simple, Dance Charleston, Singing, Salute, Victory
* **Hobby:** Guitar_Playing, Drumming, Fishing_Cast, Fishing_Reel, Fishing_Catch, Golf_Drive, Golf_idle

Die ganze Liste mit Dauer steht in der App.
