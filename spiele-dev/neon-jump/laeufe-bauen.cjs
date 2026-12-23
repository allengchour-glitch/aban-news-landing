/* Löst jedes Level und schreibt js/neon-jump/laeufe.js: Richtzeiten für die Zeit-Missionen und den Weg für den Tipp.
   node laeufe-bauen.cjs            baut alles (vier Prozesse, rund eine Minute)
   node laeufe-bauen.cjs teil 0..3  ein Viertel, Ausgabe als JSON */
const D = require("../../js/neon-jump/level.js"), K = require("../../js/neon-jump/kern.js"), fs = require("fs"), path = require("path"), { spawn } = require("child_process");
if (process.argv[2] === "teil") {
  const { loese, ent } = require("./loeser.cjs"), n = +process.argv[3], aus = {};
  D.LEVEL.filter((l) => !l.tanz).filter((_, i) => i % 4 === n).forEach((d) => { const L = D.baue(d), r = loese(L, { kerne: true }); if (!r.ok) { console.error(d.id, "nicht lösbar", r.wo); process.exit(1); } const s = K.neu(L), p = []; r.ein.forEach((c, i) => { if (i % 6 === 0) p.push([s.h[0].x - L.start[0], s.h[0].y - L.start[1]]); K.schritt(L, s, [ent(c)]); }); aus[d.id] = [r.t, K.packe(p)]; });
  process.stdout.write(JSON.stringify(aus));
} else {
  const alles = {}; let offen = 4, fehler = 0;
  for (let i = 0; i < 4; i++) { const k = spawn(process.execPath, [__filename, "teil", i], { stdio: ["ignore", "pipe", "inherit"] }); let s = ""; k.stdout.on("data", (b) => { s += b; }); k.on("close", (c) => { if (c) fehler = 1; else Object.assign(alles, JSON.parse(s)); if (!--offen) fertig(); }); }
  function fertig() {
    if (fehler) process.exit(1); const id = Object.keys(alles).sort(), zeit = {}, weg = {}; id.forEach((k) => { zeit[k] = Math.ceil(alles[k][0] * 1.7 + 6); weg[k] = alles[k][1]; });
    const js = "/* Neon Jump · Kampagne: Richtzeiten und Tipp-Wege, erzeugt von spiele-dev/neon-jump/laeufe-bauen.cjs. Nicht von Hand ändern. */\n(function (root, f) { if (typeof module === \"object\" && module.exports) module.exports = f(); else root.JumpLaeufe = f(); })(typeof window === \"object\" ? window : globalThis, function () {\n  return { zeit: " + JSON.stringify(zeit) + ",\n    weg: " + JSON.stringify(weg) + " };\n});\n";
    fs.writeFileSync(path.join(__dirname, "../../js/neon-jump/laeufe.js"), js); console.log(id.map((k) => k + " " + alles[k][0] + " s, Mission " + zeit[k] + " s").join("\n")); console.log(js.length, "Zeichen");
  }
}
