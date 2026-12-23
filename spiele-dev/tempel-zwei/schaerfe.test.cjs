// Bildschärfe ohne Browser: verschiedene Geräte als Rechenmodell.  node spiele-dev/tempel-zwei/schaerfe.test.cjs
const assert = require("node:assert");
require("../../js/tempel-zwei/schaerfe.js");
// kosten(stufe, t) = Rechenzeit eines Bildes in ms. Der Bildschirm zeigt nur jedes volle Sechzigstel ein Bild.
function lauf(kosten, { start = 1.25, hoechstens = 2, sekunden = 120, takt = 1000 / 60 } = {}) {
  let stufe;
  const verlauf = [],
    tick = AbanSchaerfe((s) => verlauf.push((stufe = s)), { start, hoechstens });
  for (let t = 0; t < sekunden; ) {
    const bild = Math.ceil(Math.max(takt, kosten(stufe, t)) / takt - 1e-9) * takt;
    tick(bild / 1000);
    t += bild / 1000;
  }
  return { stufe, verlauf, tiefst: Math.min(...verlauf) };
}
const faelle = {
  "schnelles Handy steigt auf die höchste Stufe": () => assert.equal(lauf(() => 6).stufe, 2),
  "Ruckler beim Laden: danach wieder scharf": () => {
    const r = lauf((s, t) => (t < 4 ? 45 : 6));
    assert.ok(r.tiefst < 1.25 && r.stufe === 2, JSON.stringify(r));
  },
  "Stromsparmodus mit 30 Bildern: bleibt scharf": () => {
    const r = lauf(() => 6, { takt: 1000 / 30 });
    assert.equal(r.stufe, 1.25);
  },
  "langsamer Grafikchip: tiefer, dafür flüssig": () => {
    const kosten = (s) => 20 * s * s; // 31 ms bei 1.25, unter 16.7 ms erst ab 0.91
    const r = lauf(kosten);
    assert.ok(kosten(r.stufe) <= 1000 / 60, "Stufe " + r.stufe);
  },
  "sehr langsames Gerät geht bis zur untersten Stufe": () => assert.equal(lauf((s) => 90 * s * s).stufe, 0.55),
  "kein Pendeln: höchstens ein Rückfall von einer zu hohen Stufe": () => {
    const r = lauf((s) => 8 * s * s, { sekunden: 300 }); // über 1.44 zu langsam
    const spaet = r.verlauf.slice(-4);
    assert.ok(r.verlauf.length < 12 && 8 * r.stufe * r.stufe <= 1000 / 60, JSON.stringify([r.stufe, r.verlauf, spaet]));
  },
  "Pausen und Tabwechsel zählen nicht": () => {
    const tick = AbanSchaerfe(() => {}, { start: 1.25, hoechstens: 2 });
    for (const s of [0, -1, NaN, 5, 0.21, undefined]) assert.equal(tick(s), 1.25);
  },
};
let rot = 0;
for (const [name, pruefe] of Object.entries(faelle))
  try {
    pruefe();
    console.log("ok   " + name);
  } catch (e) {
    rot++;
    console.log("ROT  " + name + "\n     " + e.message.split("\n")[0]);
  }
process.exit(rot ? 1 : 0);
