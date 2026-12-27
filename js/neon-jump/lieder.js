/* Neon Jump · Kampagne: eigene Lieder als Noten. Aus denselben Noten entstehen die Musikdateien (spiele-dev/neon-jump/ton-bauen.py)
   und die Musiklevel (konzert.js). Acht Takte A, acht Takte B; Ton:Schläge. */
(function (root, f) { if (typeof module === "object" && module.exports) module.exports = f(); else root.JumpLieder = f(); })(typeof window === "object" ? window : globalThis, function () {
  "use strict";
  return {
    welt1: { name: "Heimweg am Meer", A: "C G Am F C G F G", B: "F G Em Am F G C C", leiter: [0, 2, 4, 7, 9],
      a: "E5:.5 G5:.5 C6:1 B5:.5 A5:.5 G5:1|D5:.5 G5:.5 B5:1 A5:1 G5:1|C5:.5 E5:.5 A5:1 G5:.5 E5:.5 C5:1|A4:.5 C5:.5 F5:1 E5:1 D5:1|E5:.5 G5:.5 C6:1 B5:.5 A5:.5 G5:1|B5:1 D6:1 B5:.5 A5:.5 G5:1|A5:1.5 G5:.5 F5:1 A5:1|G5:2 D5:1 G5:1",
      b: "A5:1.5 C6:.5 A5:1 F5:1|B5:1.5 D6:.5 B5:1 G5:1|G5:1 E5:1 B5:1 G5:1|C6:2 A5:1 E5:1|F5:.5 G5:.5 A5:1 C6:1 A5:1|G5:.5 A5:.5 B5:1 D6:1 B5:1|C6:1 G5:1 E5:1 G5:1|C6:3 G4:1" },
    welt2: { name: "Niemand zu Hause", A: "Am F C G Am F G Em", B: "F G Am Am F G E E", leiter: [9, 0, 2, 4, 7],
      a: "A4:.5 C5:.5 E5:1 A5:1 G5:.5 E5:.5|F5:1.5 E5:.5 C5:1 A4:1|G4:.5 C5:.5 E5:1 G5:1 E5:1|D5:1.5 E5:.5 D5:1 B4:1|A4:.5 C5:.5 E5:1 A5:1 B5:.5 C6:.5|C6:1.5 B5:.5 A5:1 F5:1|B5:1 A5:.5 G5:.5 D5:1 G5:1|E5:3 G5:1",
      b: "C6:1 A5:1 F5:1 A5:1|D6:1 B5:1 G5:1 B5:1|C6:1.5 B5:.5 A5:1 E5:1|A5:2 E5:1 A5:1|F5:.5 A5:.5 C6:1 A5:1 F5:1|G5:.5 B5:.5 D6:1 B5:1 G5:1|E5:1 G#5:1 B5:1 G#5:1|B5:2 G#5:1 E5:1" },
    welt3: { name: "Der Berg zählt mit", A: "Dm C Bb C Dm C Bb A", B: "Gm Dm Eb Bb Gm Dm A A", leiter: [2, 5, 7, 9, 0],
      a: "D5:1 F5:.5 A5:.5 D6:1 A5:1|C6:1 G5:1 E5:1 G5:1|D5:.5 F5:.5 Bb5:1 A5:1 F5:1|E5:1 G5:1 C5:1 E5:1|D5:1 F5:.5 A5:.5 D6:1 C6:.5 A5:.5|G5:1 E5:1 C6:1 G5:1|F5:1 D5:1 Bb4:1 D5:1|C#5:1 E5:1 A5:2",
      b: "Bb5:1.5 A5:.5 G5:1 D5:1|A5:1.5 G5:.5 F5:1 D5:1|G5:1 Eb5:1 Bb5:1 G5:1|F5:1 D5:1 Bb5:2|G5:.5 A5:.5 Bb5:1 D6:1 Bb5:1|A5:1 F5:1 D5:1 A5:1|C#6:1 A5:1 E5:1 C#5:1|E5:2 A5:2" },
    welt4: { name: "Schal im Wind", A: "Em C G D Em C D D", B: "C D Em G C D G G", leiter: [4, 7, 9, 11, 2],
      a: "B4:.5 E5:.5 G5:1 B5:1.5 A5:.5|G5:1 E5:1 C5:1 E5:1|D5:.5 G5:.5 B5:1 D6:1 B5:1|A5:1.5 G5:.5 F#5:1 D5:1|B4:.5 E5:.5 G5:1 B5:1 E6:1|C6:1.5 B5:.5 G5:1 E5:1|F#5:1 A5:1 D6:1 A5:1|F#5:2 A4:1 B4:1",
      b: "E5:1 G5:1 C6:1 G5:1|F#5:1 A5:1 D6:1 A5:1|G5:1 B5:1 E6:1.5 D6:.5|B5:2 G5:1 D5:1|E5:.5 G5:.5 C6:1 E6:1 C6:1|D6:1 A5:1 F#5:1 A5:1|B5:1 D6:1 B5:1 G5:1|G5:3 B4:1" },
    welt5: { name: "Sie holt auf", A: "Cm Cm Ab Bb Cm Eb Ab G", B: "Fm Cm G Cm Ab Bb G G", leiter: [0, 3, 5, 7, 10],
      a: "C5:.5 C5:.5 G5:1 Eb5:1 D5:.5 C5:.5|G5:1 F5:.5 Eb5:.5 D5:1 C5:1|Ab4:.5 C5:.5 Eb5:1 Ab5:1 G5:.5 Eb5:.5|F5:1 D5:1 Bb4:1 D5:1|C5:.5 C5:.5 G5:1 C6:1 Bb5:.5 G5:.5|Bb5:1 G5:1 Eb5:1 G5:1|C6:1.5 Bb5:.5 Ab5:1 Eb5:1|G5:2 B4:1 D5:1",
      b: "Ab5:1 F5:1 C5:1 F5:1|G5:1 Eb5:1 C5:1 Eb5:1|D5:1 G5:1 B5:1 G5:1|C6:2 G5:1 Eb5:1|Ab5:.5 C6:.5 Eb6:1 C6:1 Ab5:1|Bb5:1 F5:1 D5:1 F5:1|G5:1 B5:1 D6:1 B5:1|G5:3 G4:1" },
    welt6: { name: "Der erste Morgen", A: "F C Dm Bb F C Bb C", B: "Bb C Am Dm Gm C F F", leiter: [5, 7, 9, 0, 2],
      a: "C5:.5 F5:.5 A5:1 C6:1.5 A5:.5|G5:1 E5:1 G5:1 C6:1|D6:1.5 C6:.5 A5:1 F5:1|Bb5:1 A5:.5 G5:.5 F5:1 D5:1|C5:.5 F5:.5 A5:1 C6:1 A5:1|E5:1 G5:1 C6:1 G5:1|D5:1 F5:1 Bb5:1 D6:1|C6:2 E5:1 G5:1",
      b: "D6:1.5 C6:.5 Bb5:1 F5:1|E5:1 G5:1 C6:1 E5:1|A5:1 C6:1 E5:1 A5:1|F5:1 A5:1 D6:2|Bb5:1 G5:1 D5:1 G5:1|C6:1 G5:1 E5:1 C5:1|F5:.5 G5:.5 A5:1 C6:1 A5:1|F5:3 C5:1" },
    boss: { name: "Lauf", A: "Dm Dm Bb C Dm F Gm A", B: "Gm A Dm Bb Gm C A A", leiter: [2, 5, 7, 9, 0],
      a: "D5:1.5 F5:.5 A5:1 G5:.5 F5:.5|E5:1 F5:1 D5:2|Bb4:.5 D5:.5 F5:1 Bb5:1 A5:1|G5:1.5 F5:.5 E5:1 C5:1|D5:1 A5:1 D6:1.5 C6:.5|A5:1 F5:1 C6:2|Bb5:1 A5:.5 G5:.5 D5:1 G5:1|A5:2 C#5:1 E5:1",
      b: "Bb5:2 G5:1 D5:1|C#6:2 A5:1 E5:1|D6:1 A5:1 F5:1 A5:1|F5:1 Bb5:1 D6:2|G5:.5 A5:.5 Bb5:1 D6:1 Bb5:1|C6:1 G5:1 E5:1 G5:1|A5:1 C#6:1 E5:1 A5:1|E5:2 A4:1 C#5:1" }
  };
});
