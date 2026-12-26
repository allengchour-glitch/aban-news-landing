/* Prisma Rallye v2: prüft Stufe 3 «Alptraum», Kettenblitz, Kart «Wirbel», Profil-Klemme,
   Fahrwerk (nicht langsamer als die Baseline) und die Verdrahtung von Hupe/Kette (Textprüfung). */
const O = "../../js/prisma-rallye/", fs = require("fs");
const R = require(O + "kern.js"), S = require(O + "strecken.js"), L = require(O + "laeufe.js"), Z = require(O + "profil.js");
let n = 0, rot = 0; const ok = (b, t) => { n++; if (!b) { rot++; console.log("ROT ", t); } };

/* ---------- Stufe 3: nur die CPU wird stärker, Stufen 0–2 unverändert ---------- */
for (const st of [0, 1, 2, 3]) { const g = L.gegner(L.nach["1-1"], st), top = Math.max(...g.map((x) => x.ki.grund)); ok(isFinite(top), "Stufe " + st + ": Grundtempo endlich"); }
{ const top = (st, id) => Math.max(...L.gegner(L.nach[id], st).map((x) => x.ki.grund));
  ok(Math.abs(top(0, "1-1") - 0.915) < 1e-9 && Math.abs(top(1, "1-1") - 0.95) < 1e-9 && Math.abs(top(2, "1-1") - 0.985) < 1e-9, "Stufen 0–2 unverändert (0.915/0.95/0.985)");
  ok(Math.abs(top(3, "1-1") - 1.03) < 1e-9, "Stufe 3: Grundtempo 1.03 in Gebiet 1");
  ok(Math.abs(top(3, "6-1") - (1.03 + 5 * 0.0075)) < 1e-9, "Stufe 3 wächst mit dem Gebiet wie die anderen Stufen");
  const g3 = L.gegner(L.nach["1-1"], 3), g2 = L.gegner(L.nach["1-1"], 2);
  ok(g3.every((x) => x.ki.zug === 0.04), "Stufe 3: Gummiband nur 0.04 (weniger Hilfe)");
  ok(g3.every((x, i) => x.ki.klug > g2[i].ki.klug && x.ki.klug <= 1), "Stufe 3: CPU fährt klüger, Kappe 1");
  const chef3 = L.gegner(L.nach["1-6"], 3).find((x) => x.chef); ok(chef3 && chef3.ki.grund > L.gegner(L.nach["1-6"], 2).find((x) => x.chef).ki.grund, "Stufe 3: auch der Endgegner ist schneller");
}
/* Könner-Fahrer (wie in laeufe-test.cjs: Mensch-Kart, ki nur zum Rechnen, während des Schritts null,
   damit das Gummiband ihn als Menschen sieht) gegen das Feld: Stufe 1 muss er beherrschen, Stufe 3 nicht. */
function held(z, k) { const e = R.ki(z, k), S = z.S, kn = S.bei(S.k, k.s + 4), kv = S.bei(S.k, k.s + 45), b = S.bei(S.b, k.s);
  if (k.drift) { const w = Math.max(-0.3, Math.min(0.3, -k.q * 0.045)) + 0.13 * k.drift - k.psi, f = Math.min(1.15, k.v / 30); e.l = Math.max(-1, Math.min(1, ((kn * k.v * 0.28 + w * 3.2) / f - 0.26 * k.drift) / 0.64)); e.d = !(k.stufe > 2 || Math.abs(k.q) > b * 0.93 || (Math.abs(kv) < 0.004 && Math.abs(kn) < 0.004 && k.stufe)); }
  else if (!k.luft && Math.abs(kv) > 0.0075 && kn * kv > -1e-5 && k.eis <= 0 && Math.abs(k.q) < b * 0.7) { e.d = !k.dalt || !!k.will; e.l = Math.sign(kv); }
  return e; }
function rennen(strecke, stufe, saat) {
  const l = L.frei(strecke, false, "rennen"), g = L.gegner(l, stufe), ki = { klug: 1, lage: 0, grund: 1, zug: 0 };
  const z = R.neu({ strecke: R.strecke(L.def(l)), art: "rennen", runden: 3, saat, stufe, fahrer: g.concat([{ kart: "funke" }]) }), h = z.karts[z.karts.length - 1]; h.ki = ki;
  while (z.t < 300 && !h.fertig) { const e = held(z, h); h.ki = null; R.schritt(z, { [h.i]: e }); h.ki = ki; }
  return h.platz;
}
{ let s1 = [], s3 = []; for (const saat of [11, 18, 25]) for (const s of ["bucht", "grotte", "boulevard", "lichtung"]) { s1.push(rennen(s, 1, saat)); s3.push(rennen(s, 3, saat)); }
  console.log("  Könner-Plätze Stufe 1:", s1.join(" "), "| Stufe 3:", s3.join(" "));
  ok(s1.filter((p) => p === 1).length >= 10, "Stufe 1: Könner gewinnt fast immer (gewinnbar, nicht trivial für Normale)");
  ok(s3.filter((p) => p === 1).length <= 7, "Stufe 3: selbst der Könner dominiert nicht mehr");
  ok(s3.filter((p) => p <= 3).length >= 8, "Stufe 3: Könner bleibt konkurrenzfähig (nicht aussichtslos)");
}
/* Profil: Stufe 3 wird gespeichert, Unsinn wird auf 3 geklemmt */
ok(Z.lies({ stufe: 3 }).stufe === 3 && Z.lies({ stufe: 9 }).stufe === 3 && Z.lies({ stufe: 2 }).stufe === 2 && Z.lies({ stufe: 0 }).stufe === 0, "Profil-Klemme 0..3");

/* ---------- neues Kart «Wirbel» ---------- */
{ const w = R.KARTS.wirbel; ok(w && w.length === 7 && w[0] === "Wirbel", "Wirbel steht in R.KARTS");
  ok(w[1] >= 0.96 && w[1] <= 1.04 && w[2] >= 0.8 && w[2] <= 1.25 && w[4] >= 0.9 && w[4] <= 1.14 && w[5] >= 0.8 && w[5] <= 1.3, "Wirbel-Werte in den Garage-Balkenbereichen");
  const sp = { m: {}, getItem: (k) => sp.m[k] || null, setItem: (k, v) => { sp.m[k] = String(v); } }, P = Z.Profil(sp); P.lade(); const p = P.anlegen("Test", 0);
  L.liste.slice(0, 21).forEach((l) => (p.lv[l.id] = { s: 7 })); ok(P.prismen(p) === 63 && !P.hat("kart", "wirbel", p), "63 Prismen: Wirbel noch zu");
  p.lv[L.liste[21].id] = { s: 1 }; ok(P.prismen(p) === 64 && P.hat("kart", "wirbel", p), "64 Prismen: Wirbel frei");
  ok(Object.keys(R.KARTS).indexOf("wirbel") === 7, "Wirbel ist das achte Kart (CPU-Auswahl % 6 bleibt unberührt)");
}

/* ---------- neues Ding «Kettenblitz» ---------- */
{ const z = R.neu({ strecke: R.strecke(S.bucht), art: "rennen", runden: 3, saat: 5, stufe: 1, fahrer: [{ kart: "funke" }, { kart: "funke" }, { kart: "funke" }, { kart: "funke" }] }); z.t = 5;
  const [a, b, c, d] = z.karts; a.s = 100; b.s = 120; c.s = 160; d.s = 90; [a, b, c, d].forEach((k) => { k.v = 25; k.q = 0; });
  a.ding = "kette"; R.benutze(z, a);
  ok(z.e.some((e) => e.a === "kette" && e.i === a.i), "Kettenblitz meldet sein Ereignis");
  ok(b.dreh > 0 && a.zahl.treff === 1, "trifft das Kart 20 m voraus genau einmal");
  ok(c.dreh === 0 && d.dreh === 0, "60 m voraus und dahinter: kein Treffer (Reichweite 46, nur nach vorn)");
  const z2 = R.neu({ strecke: R.strecke(S.bucht), art: "rennen", runden: 3, saat: 5, stufe: 1, fahrer: [{ kart: "funke" }, { kart: "funke" }] }); z2.t = 5;
  const [a2, b2] = z2.karts; a2.s = 100; b2.s = 115; b2.schild = 1; a2.ding = "kette"; R.benutze(z2, a2);
  ok(b2.dreh === 0 && b2.schild === 0, "ein Schild fängt den Kettenblitz ab");
  ok(R.DINGE.kette === "Kettenblitz", "Kettenblitz steht in R.DINGE");
}

/* ---------- Fahrwerk: nicht langsamer als die Baseline (gleiche Physik für alle) ---------- */
function solo(strecke) { const z = R.neu({ strecke: R.strecke(S[strecke]), art: "rennen", runden: 3, saat: 5, stufe: 1, fahrer: [{ kart: "funke", ki: { klug: 1, lage: 0, grund: 1, zug: 0 } }] }); while (z.t < 300 && !z.karts[0].fertig) R.schritt(z); return z.karts[0]; }
{ const k = solo("bucht"); console.log("  Bucht solo (klug 1): " + k.fertig.toFixed(1) + " s, beste Runde " + k.bestrunde.toFixed(1) + " (Baseline 96.1 / 31.2, ZEIT-Tabelle 96.4 / 30.9)");
  ok(k.fertig < 96.1, "Rundenzeit nicht schlechter als die Baseline (96.1)");
  ok(k.fertig <= L.ZEIT.bucht[0], "mindestens so schnell wie die ZEIT-Referenz der Missionen");
  const z = R.neu({ strecke: R.strecke(S.bucht), art: "rennen", runden: 3, saat: 5, stufe: 1, fahrer: [{ kart: "funke" }] }); z.t = 1; const kk = z.karts[0]; let t30 = 0;
  for (let i = 0; i < 60 * 8 && !t30; i++) { R.schritt(z, { 0: { l: 0 } }); if (kk.v >= 30) t30 = z.t - 1; }
  console.log("  0->30 m/s in " + t30.toFixed(2) + " s (Baseline 1.93)");
  ok(t30 < 1.93, "Anfahren nicht träger als die Baseline");
  const z3 = R.neu({ strecke: R.strecke(S.bucht), art: "rennen", runden: 3, saat: 5, stufe: 1, fahrer: [{ kart: "funke" }] }); z3.t = 1; const k3 = z3.karts[0], b = z3.S.bei(z3.S.b, 0); k3.s = 30; k3.q = b + z3.S.rand - 1.2; k3.v = 34; k3.psi = 0.5; R.schritt(z3, { 0: { l: 0 } }); R.schritt(z3, { 0: { l: 0 } });
  console.log("  Wandtreffer: 34 -> " + k3.v.toFixed(1) + " m/s (Baseline 24.1, Faktor 0.72)");
  ok(k3.zahl.wand === 1 && k3.v > 34 * 0.75, "Wand kostet weniger Tempo als früher (Abpraller statt Vollstopp)");
  ok(R.W.zieh === 19 && R.W.lenk === 1.85, "Konstanten: Zug 19, Lenkung 1.85 (Spieler und CPU teilen dieselbe Physik)");
}

/* ---------- Verdrahtung Hupe / Kette / Alptraum (Textprüfung, Browser nötig für mehr) ---------- */
{ const lies = (f) => fs.readFileSync(O + f, "utf8"), netz = lies("netz.js"), ton = lies("ton.js"), plan = lies("klangplan.js"), ein = lies("eingabe.js"), anz = lies("anzeige.js"), men = lies("menue.js");
  ok(/\|kette\|hupe\|/.test(netz) || (netz.includes("kette") && netz.includes("hupe") && /MELDET = \/.*kette.*hupe/.test(netz)), "netz.js: MELDET lässt kette und hupe durch");
  ok(/st: ganz\(o\.st, 0, 3\)/.test(netz), "netz.js: Raumwahl klemmt die Stufe auf 0..3");
  ok(men.includes('"Alptraum"'), "menue.js: Stufe 4 heisst Alptraum");
  ok(ton.includes('s("hupe"') && plan.includes('"hupe"'), "ton.js spielt die Hupe, der Klangplan kennt sie (war vorher tot)");
  ok(ein.includes('data-t="g"'), "eingabe.js: Hup-Knopf auf dem Handy");
  ok(anz.includes("kette:"), "anzeige.js: Kettenblitz hat ein Zeichen");
}
console.log(n - rot + " grün, " + rot + " rot"); process.exit(rot ? 1 : 0);
