/* Schreibt js/tempel-zwei/kampagne/wege.js: Richtzeit, dritte Mission und Tipps, alles aus dem gelösten Weg.
   node wege-bauen.cjs teil <id>  (ein Level, JSON)   |   node wege-bauen.cjs  (alle, gleichzeitig) */
const fs = require("fs"), path = require("path"), cp = require("child_process");
const { solve, bot, K } = require("./loeser.cjs"), { level } = require("../../../js/tempel-zwei/kampagne/level.js");
const ART = { "1-5": "heil", "2-1": "aktion", "2-2": "schub", "2-4": "schub", "2-5": "heil", "3-1": "aktion", "3-3": "schub", "3-4": "aktion", "3-5": "heil", "4-1": "heil", "4-4": "heil", "4-5": "heil", "5-3": "heil", "5-4": "schub", "5-5": "heil" };
const N = ["Ember", "Aqua"], DING = { plate: "auf die Platte", seal: "auf das Siegel", shade: "auf die Schattenplatte", pad: "auf das Wurffeld", exit: "zum Ausgang", shard: "zum Splitter" };
const TU = { vines: "verbrennt die Ranken", ice: "schmilzt das Eis", crust: "kühlt die Glut", mirror: "dreht den Spiegel", lever: "zieht den Hebel", altar: "entzündet den Altar", seed: "giesst den Samen", gong: "", kessel: "", timer: "" };
const lage = (L, x, y) => (y < L.h / 3 ? "oben" : y > L.h * 2 / 3 ? "unten" : "in der Mitte") + (x < L.w / 3 ? " links" : x > L.w * 2 / 3 ? " rechts" : "");
const RI = (d) => d[0] > 0 ? "nach rechts" : d[0] < 0 ? "nach links" : d[1] > 0 ? "nach unten" : "nach oben";
function saetze(L, steps) {
  const out = [];
  steps.forEach((s) => {
    const o = s.o !== undefined && L.objs[s.o], e = s.path && s.path[s.path.length - 1], z = e && L.at[e[1] * L.w + e[0]];
    if (s.t === "geh") { if (z && DING[z.t]) out.push(`${N[s.i]} geht ${DING[z.t]} ${z.t === "exit" ? "" : lage(L, z.x, z.y)}`.trim() + "."); }
    else if (s.t === "schieb") { const l = out[out.length - 1], t = `${N[s.i]} schiebt den Stein ${lage(L, s.b[0], s.b[1])} ${RI(s.d)}.`; if (l !== t) out.push(t); }
    else if (s.t === "wurf") out.push(`${N[s.i]} wirft ${N[1 - s.i]} hinüber.`);
    else if (s.t === "zeit") out.push(`${N[s.i]} drückt den Zeitschalter, ${N[s.j]} rennt sofort los.`);
    else if (o.t === "duo") out.push("Zieht beide goldenen Hebel fast gleichzeitig.");
    else if (o.t === "gong") out.push("Schlagt beide Gongs fast gleichzeitig.");
    else if (o.t === "kessel") out.push("Ember heizt den Kessel, Aqua füllt ihn. Direkt nacheinander.");
    else out.push(`${N[s.i]} ${TU[o.t]} ${lage(L, o.x, o.y)}.`);
  });
  return out;
}
function teil(id) {
  const L = K.parse(level.find((l) => l.id === id)), s = solve(L); if (s.fail) throw Error(id + " " + s.fail);
  const b = bot(L, s.steps); if (!b.won || b.hits || b.got !== L.shards.length) throw Error(id + " Bot: " + JSON.stringify(b));
  const k = ART[id] || "zeit", m = { k }; if (k === "zeit") m.v = Math.ceil(b.t * 2.5 / 5) * 5; if (k === "schub") m.v = b.pushes + Math.max(1, Math.round(b.pushes * 0.25)); if (k === "aktion") m.v = b.acts + 1;
  return { bot: Math.round(b.t), par: Math.ceil(b.t * 2.5 / 5) * 5, m, weg: saetze(L, s.steps) };
}
if (process.argv[2] === "teil") console.log(JSON.stringify(teil(process.argv[3])));
else if (require.main === module) Promise.all(level.map((l) => new Promise((ok, no) => cp.execFile("node", [__filename, "teil", l.id], (e, o) => e ? no(e) : ok([l.id, JSON.parse(o)]))))).then((r) => {
  const t = "/* Erzeugt von spiele-dev/tempel-zwei/kampagne/wege-bauen.cjs, nicht von Hand ändern. */\n(function (r) { var W = {\n" + r.map(([i, v]) => JSON.stringify(i) + ": " + JSON.stringify(v)).join(",\n") + "\n}; if (typeof module === \"object\" && module.exports) module.exports = W; else r.TempelWege = W; })(this);\n";
  fs.writeFileSync(path.join(__dirname, "../../../js/tempel-zwei/kampagne/wege.js"), t); console.log("25 Wege geschrieben".replace("25", r.length));
}, (e) => { console.error(e.message); process.exit(1); });
module.exports = { teil };
