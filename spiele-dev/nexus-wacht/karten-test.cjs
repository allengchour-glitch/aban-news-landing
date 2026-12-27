/* prüft alle Karten: gleich lange Zeilen, alles erreichbar, genug Bauplätze, Zusätze der Einsätze passen */
"use strict"; const R = require("../../js/nexus-wacht/kern.js"), L = require("../../js/nexus-wacht/einsaetze.js"); let rot = 0; const f = t => { rot++; console.log("rot: " + t); };
// Karte, Raumwahl und Ansage benötigen für jeden Einsatz Name und Erklärung.
for (const l of [...L.liste, ...L.GEBIETE.map(g => L.endlos(g.nr)), L.tag("2026-12-27")]) {
  const art = L.ARTEN?.[l.art];
  if (![0, 1].every(i => typeof art?.[i] === "string" && art[i].trim())) {
    f(l.id + " ohne Beschreibung der Einsatzart " + l.art);
  }
}
for (const [n, t] of Object.entries(L.KARTEN)) { if (new Set(t.map(z => z.length)).size > 1) { f(n + " Zeilen " + t.map(z => z.length)); continue; }
  const K = R.karte(t, false, { doppel: true }), D = K.feld([K.kerne[0]]), da = (p, w) => { const d = D[Math.floor(p.y) * K.n1 + Math.floor(p.x)]; if (!(d < 500)) f(n + " " + w + " unerreichbar bei " + p.fx + "," + p.fy); };
  if (!K.kerne.length) f(n + " ohne Reaktor"); Object.keys(K.tore).forEach(k => da(K.tore[k], "Tor " + k)); K.zellen.forEach(p => da(p, "Zelle")); K.nester.forEach(p => da(p, "Nest")); K.wege.forEach(p => da(p, "Weg")); K.kerne.forEach(p => da(p, "Reaktor"));
  if (!/arena/.test(n) && (K.plaetze.length < 8 || K.zellen.length < 4 || K.kerne.length < (n === "wiese" || n === "duene" || n === "pilz" || n === "glut" && 0 ? 1 : 1))) f(n + " Plätze " + K.plaetze.length + " Zellen " + K.zellen.length);
  K.plaetze.forEach(p => { let ok = false; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (!K.festAn(p.x + a * 2, p.y + b * 2)) ok = true; if (!ok) f(n + " Bauplatz zu"); }); }
for (const l of L.liste) { const K = R.karte(l.karte, l.spiegel, { doppel: l.art === "doppel" }); if (l.art === "doppel" && K.kerne.length < 2) f(l.id + " ein Reaktor"); if (l.art === "nester" && K.nester.length < l.brauch) f(l.id + " Nester"); if (l.art === "zellen" && K.zellen.length < 3) f(l.id + " Zellen"); if (l.start && !K.tore[l.start]) f(l.id + " Start"); (l.tore || []).forEach(t => K.tore[t] || f(l.id + " Tor " + t)); l.wellen.forEach(R.liesWelle); if (l.mission.length !== 3) f(l.id + " Missionen"); l.mission.forEach(m => L.text(m) || f(l.id + " Text")); }
console.log(rot ? rot + " Fehler" : "Karten grün: " + Object.keys(L.KARTEN).length + " Karten, " + L.liste.length + " Einsätze"); process.exit(rot ? 1 : 0);
