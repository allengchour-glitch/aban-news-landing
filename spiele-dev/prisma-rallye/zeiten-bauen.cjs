/* misst, wie schnell ein sehr guter Gegner jede Strecke allein fährt, und schreibt die Zeiten in laeufe.js */
const fs = require("fs"), path = require("path"), O = path.join(__dirname, "../../js/prisma-rallye/"), R = require(O + "kern.js"), S = require(O + "strecken.js"), L = require(O + "laeufe.js"), Z = {};
for (const n of Object.keys(S)) for (const sp of [false, true]) {
  const z = R.neu({ strecke: R.strecke(L.def({ strecke: n, spiegel: sp, art: "zeit" })), art: "zeit", saat: 3, fahrer: [{ kart: "funke", ding: "drei", ki: { klug: 1, lage: 0, grund: 1, zug: 0 }, solo: 1 }] }), k = z.karts[0];
  while (z.t < 300 && !k.fertig) R.schritt(z); Z[n + (sp ? "~" : "")] = [+k.fertig.toFixed(1), +k.bestrunde.toFixed(1)];
}
const p = O + "laeufe.js", t = fs.readFileSync(p, "utf8"); fs.writeFileSync(p, t.replace(/\/\*ZEITEN\*\/.*?\/\*ENDE\*\//s, "/*ZEITEN*/" + JSON.stringify(Z).replace(/"(\w+)":/g, "$1:") + "/*ENDE*/")); console.log(Z);
