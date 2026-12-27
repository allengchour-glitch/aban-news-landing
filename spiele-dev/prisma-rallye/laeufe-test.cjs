/* fährt alle 36 Läufe: ein guter Fahrer muss jede Mission schaffen können, ein mittlerer die erste. */
const O = "../../js/prisma-rallye/", R = require(O + "kern.js"), S = require(O + "strecken.js"), L = require(O + "laeufe.js");
/* so fährt, wer das Spiel kann: lange Drifts, richtige Farbe, zielt auf den Endgegner */
function koenner(z, k, l) {
  const e = R.ki(z, k), S = z.S, kn = S.bei(S.k, k.s + 4), kv = S.bei(S.k, k.s + 45), b = S.bei(S.b, k.s), c = z.karts.find(a => a.chef);
  if (/drift|rennen|zeit|chef/.test(l.art) || l.mission.some(m => m[0] === "drei" || m[0] === "turbo")) {
    if (k.drift) { const w = Math.max(-0.3, Math.min(0.3, -k.q * 0.045)) + 0.13 * k.drift - k.psi, f = Math.min(1.15, k.v / 30); e.l = Math.max(-1, Math.min(1, ((kn * k.v * 0.28 + w * 3.2) / f - 0.26 * k.drift) / 0.64)); e.d = !(k.stufe > 2 || Math.abs(k.q) > b * 0.93 || (Math.abs(kv) < 0.004 && Math.abs(kn) < 0.004 && k.stufe)); }
    else if (!k.luft && Math.abs(kv) > 0.0075 && kn * kv > -1e-5 && k.eis <= 0 && Math.abs(k.q) < b * 0.7 && !(S.fach[Math.floor(S.mod(k.s + 20) / 24)] || []).some(o => /rampe|loch|insel|pendel|walze|block/.test(o.a))) { e.d = !k.dalt || !!k.will; e.l = Math.sign(kv); }
  }
  if (l.mission.some(m => m[0] === "ringe")) { const g = S.dinge.find(o => o.a === "ring" && S.mod(o.s - k.s) < 60); if (g && !k.luft) { e.d = false; e.l = Math.max(-1, Math.min(1, ((g.q - k.q) * 0.09 - k.psi) * 4 + kn * 24)); } }
  if (c && c.chef.leben && c.s > k.s && c.s - k.s < 130 && k.ding === "blitz") e.x = true;
  if (c && c.chef.leben && /schub|drei/.test(k.ding) && !(c.s > k.s && c.s - k.s < 25 && c.unver <= 0)) e.x = false;
  if (c && c.chef.leben && c.s - k.s > -3 && c.s - k.s < 40 && c.unver <= 0 && (k.turbo > 0 || k.ding)) e.l = Math.max(-1, Math.min(1, ((c.q - k.q) * 0.09 - k.psi) * 4 + kn * 24));
  return e;
}
const TEIL = process.argv[2]; function fahre(l, stufe, ki, saat) {
  const g = L.gegner(l, stufe), z = R.neu({ strecke: R.strecke(L.def(l)), art: l.art, runden: l.runden, uhr: L.uhrzeit[l.art], stufe, saat, fahrer: g.concat([{ kart: "funke", solo: !g.length, ding: l.art === "zeit" ? "drei" : null }]) }), k = z.karts[z.karts.length - 1];
  k.ki = ki; const h = k; const alt = R.ki; let n = 0;
  while (z.t < 260 && !h.fertig && !z.aus) { const e = ki.klug >= 1 ? koenner(z, h, l) : R.ki(z, h); h.ki = null; R.schritt(z, { [h.i]: e }); h.ki = ki; }
  const c = z.karts.find(a => a.chef), zweite = Math.max(...z.karts.filter(a => a !== h).map(a => a.s), -1e9);
  return { fertig: h.fertig, platz: h.platz, zeit: h.fertig, runde: h.bestrunde, zahl: h.zahl, punkte: h.punkte, vor: h.fertig ? (h.s - zweite) / 38 : 0, panzer: c ? 3 - c.chef.leben : 0 };
}
let rot = 0; for (const l of L.liste) { if (TEIL && !(TEIL === l.id || TEIL === l.id[0])) continue;
  const ok = [0, 0, 0], N = +process.env.N || (l.art === "chef" ? 14 : 6); let mittel = 0, best = {}; for (let i = 0; i < N; i++) { const e = fahre(l, 1, { klug: 1, lage: 0, grund: 1.0, zug: 0 }, 11 + i * 7); l.mission.forEach((m, j) => { if (L.erfuellt(m, e)) ok[j]++; }); if (!i) best = e; if (L.erfuellt(l.mission[0], fahre(l, 0, { klug: /drift|prisma/.test(l.art) ? 0.8 : 0.55, lage: /drift|prisma/.test(l.art) ? 0 : 1, grund: 0.97, zug: 0 }, 5 + i))) mittel++; }
  const s = ok.some(x => !x) || !mittel; if (s) rot++; console.log(s ? "?" : " ", l.id, l.art.padEnd(7), l.strecke.padEnd(12), "gut", ok.join("/"), "mittel", mittel, "| Platz", best.platz, "Zeit", best.zeit.toFixed(0), "kr", best.zahl.kr, "pol", best.zahl.pol + "-" + best.zahl.falsch, "Kette", best.zahl.kette, "Pkt", best.punkte, "drei", best.zahl.drei, "turbo", best.zahl.drift, "trick", best.zahl.tricks, "treff", best.zahl.treff, "Panzer", best.panzer, "vor", best.vor.toFixed(1), l.mission.map(m => m.join(":")).join(" "));
}
console.log(rot ? rot + " Läufe zu prüfen" : "alle Läufe schaffbar"); process.exit(rot ? 1 : 0);
