/* node zeigen.cjs [id …]: Lösungsweg und Echtzeitlauf je Level */
const { solve, bot, text, K } = require("./loeser.cjs"), { level } = require("../../../js/tempel-zwei/kampagne/level.js");
const want = process.argv.slice(2);
for (const d of level) {
  if (want.length && !want.includes(d.id)) continue;
  try {
    const L = K.parse(d), t0 = Date.now(), s = solve(L), n = solve(L, { shards: false });
    if (s.fail) { console.log(d.id, d.name, "✗", s.fail, s.seen, "ohne Splitter:", n.fail || n.steps.length, L.shards.length + " Splitter"); if (!n.fail) console.log("   " + n.steps.map((x) => text(L, x)).join(" · ")); continue; }
    let b; try { b = bot(L, s.steps); } catch (e) { b = "BOT ✗ " + e.message; }
    console.log(d.id, d.name, "✓", s.steps.length, "Schritte (kurz " + n.steps.length + ")", L.shards.length + " Splitter", s.seen + " Zustände", Date.now() - t0 + "ms", typeof b === "string" ? b : `t=${b.t.toFixed(0)} hits=${b.hits} won=${b.won} push=${b.pushes} acts=${b.acts}`);
    if (want.length) console.log("   " + s.steps.map((x) => text(L, x)).join("\n   "));
  } catch (e) { console.log(d.id, d.name, "FEHLER", e.message); }
}
