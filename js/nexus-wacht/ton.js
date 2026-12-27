/* Nexus-Wacht · Kampagne: Tonregie. Übersetzt den Einsatz in Klang: Waffen, Türme, Treffer mit steigender Tonfolge, Musik, deren Trommeln mit den Gegnern kommen. */
(function (root) {
  "use strict";
  var M = Math, LIED = ["", "windtal", "glutsand", "morchel", "klirr", "schmiede", "feste"], W = ["", "A", "B", "C", "D", "E", "F"], ZAHL = { funke: 4, streuer: 3, bogen: 3, blitz: 3, wirbel: 3, knaller: 2 };
  root.WachtTon = function (N) {
    var K = root.WachtKlang, T = {}, l = null, be = 0, beT = 0, rufT = 0, unter = 0, druck = 0, totT = 0, alarmT = 0, lachT = 0; if (!K) return null;
    function s(n, o) { K.spiel(n, o); } function grenz(x, a, b) { return x < a ? a : x > b ? b : x; } function zf(n) { return M.random() * n | 0; } function art() { var p = N.P.aktiv(); return p ? p.art : 0; }
    T.lied = function (q) { return q.art === "chef" ? (q.welt === 6 ? "nexus" : "chef") : LIED[q.welt]; };
    T.titel = T.gebiet = function () { K.dumpf(false); K.stillSchleifen(); K.antrieb(1, 0.1); K.musik("lager"); }; T.vorladen = function (q) { K.vorladen(T.lied(q)); };
    T.einsatz = function (q) { l = q; be = 0; druck = 0; rufT = alarmT = lachT = 0; K.dumpf(false); K.antrieb(q.art === "chef" ? 0.6 : 0.12, 0.05); K.musik(T.lied(q), { blende: 0.6, neu: 1 }); };
    T.start = function () { s("anpfiff"); if (M.random() < 0.7) K.ruf("ja", art(), 0, 0.8); }; T.halt = function () { s("halt"); }; T.pause = function (an) { K.dumpf(!!an); if (an) K.stillSchleifen(); };
    T.menue = function (n, v) { if (n === "stern") return s("prisma" + (v || 0)); if (n === "falsch") return s("arm"); if (root.WachtKlangplan.plan[n]) s(n); };
    T.ende = function (o) { K.stillSchleifen(); K.tempo(1); if (!o.sieg) { s("verloren"); K.ruf("oje", art(), 0, 0.9); K.antrieb(0, 0.6); return; } if (o.l.art !== "chef") { s("geschafft"); s("jubel", { laut: 0.7, spaeter: 0.4 }); } else s("geschafft", { spaeter: 2.1 }); K.ruf("juhu", art(), 0, 0.9); setTimeout(function () { if (/^(ende|ergebnis)$/.test(N.spiel.lage)) { K.antrieb(1, 0.2); K.musik("triumph", { blende: 0.8 }); } }, o.l.art === "chef" ? 4300 : 2100); };

    /* Was im Einsatz geschieht. Fernes klingt leiser und kommt von der Seite */
    T.ereignis = function (o) {
      var e = o.e, z = o.z, h = z.helden[o.ich], ich = e.i === o.ich, x = e.x === undefined ? h.x : e.x, y = e.y === undefined ? h.y : e.y, d = M.hypot(x - h.x, y - h.y), v = grenz(1.15 - d / 24, 0.1, 1), p = grenz((x - h.x) / 14, -0.7, 0.7), w = W[l ? l.welt : 1], q = { laut: v, pan: p }, n = z.t;
      switch (e.a) {
        case "schuss": s(e.art + zf(ZAHL[e.art]), { laut: ich ? 0.85 : v * 0.4, pan: ich ? 0 : p, dicht: 0.05 }); break; case "turmschuss": s(e.art === "bolzen" ? "tbolzen" + zf(3) : e.art === "blitz" ? "tblitz" + zf(2) : "t" + e.art, { laut: v * 0.75, pan: p, dicht: 0.08 }); break; case "frost": s("tfrost", { laut: v * 0.7, pan: p, dicht: 0.3 }); break; case "sonne": s("tsonne", { laut: v * 0.4, pan: p, dicht: 1.5 }); break;
        case "treffer": s(e.krit ? "krit" : "treffer" + zf(3), { laut: v * (e.wer === o.ich ? 0.8 : 0.45), pan: p, dicht: 0.06 }); break; case "tot": if (e.elite) s("totgross", q); else { be = n - totT < 1.1 ? M.min(7, be + 1) : 0; totT = n; s("tot" + be, { laut: v * (e.wer === o.ich ? 0.95 : 0.6), pan: p, dicht: 0.05 }); } break;
        case "knall": s("knall" + zf(3), { laut: v * (e.boese ? 1 : 0.85), pan: p, dicht: 0.09 }); break; case "schildab": s("schildab", q); break; case "abprall": s("abprall" + zf(2), q); break; case "wirft": s("wirft", { laut: v * 0.8, pan: p }); break; case "da": if (e.elite) s("anfuehrer"); else s("tor", { laut: v * 0.5, pan: p, dicht: 2.4 }); break;
        case "autsch": s("autsch", { laut: ich ? 1 : v * 0.4, pan: ich ? 0 : p }); if (ich && n > rufT) { rufT = n + 2.5; K.ruf("uff", z.helden[e.i].art, 0, 0.75); } break; case "um": s("um", { laut: ich ? 1 : 0.7 }); K.ruf("aah", z.helden[e.i].art, p, 0.85); break; case "auf": s("auf", q); K.ruf("ja", z.helden[e.i].art, p, 0.85); break; case "rolle": s("rolle", { laut: ich ? 0.9 : v * 0.4, pan: ich ? 0 : p }); if (ich && n > rufT) { rufT = n + 3; K.ruf("hepp", z.helden[e.i].art, 0, 0.6); } break;
        case "kraft": s("kraft" + e.art, { laut: ich ? 1 : v * 0.8, pan: ich ? 0 : p }); K.ruf(e.art === 3 ? "juhu" : "hepp", e.art, p, 0.85); break; case "aufschlag": s("aufschlag", q); break; case "beute": if (ich) { beT = n - (T.bt || 0) < 0.9 ? M.min(6, beT + 1) : 0; T.bt = n; s("beute" + beT, { dicht: 0.05 }); } break; case "herz": if (ich) s("herz"); break; case "rang": s("stufe"); break; case "karte": if (ich) s("karte"); break;
        case "gebaut": s("gebaut", q); break; case "ausgebaut": s("ausgebaut" + e.st, q); break; case "verkauft": s("verkauft", q); break; case "arm": if (ich) s("arm"); break; case "bauautsch": s("bauautsch" + zf(2), { laut: v * 0.9, pan: p, dicht: 0.12 }); if (/kern|wagen/.test(e.was) && n > alarmT) { alarmT = n + 5; s("alarm", { laut: 0.8, pan: p }); } break; case "bauweg": s("bauweg", { laut: M.max(0.5, v), pan: p }); break; case "kernpuls": s("kernpuls", { laut: 0.9 }); break;
        case "zelleda": s("zelleda", { laut: 0.8, pan: p }); break; case "zelle": s("zelle", { laut: ich ? 1 : 0.5, pan: p }); break; case "abgabe": s("abgabe"); K.ruf("juhu", z.helden[e.i].art, p, 0.7); break; case "brut": s("brut", { laut: v * 0.8, pan: p }); break; case "nesttot": s("nesttot", { laut: M.max(0.6, v), pan: p }); K.ruf("juhu", art(), 0, 0.8); break; case "saeule": s("nesttot", q); break;
        case "welle": if (!/zellen|nester|geleit|chef/.test(z.art)) { s(e.n === e.von && !z.def.endlos ? "letzte" : "welle"); } break; case "welleweg": s("welleweg"); break; case "frueh": s("frueh"); break;
        case "holtaus": s("holtaus", { laut: 0.9, pan: p, dicht: 0.5 }); break; case "schlag": s("schlag" + (l ? l.welt : 1), { laut: 0.55 + v * 0.4, pan: p, dicht: 0.1 }); break; case "speit": s("speit", { laut: 0.8, pan: p, dicht: 0.08 }); break; case "krach": s("krach"); break; case "grab": s("grab"); break; case "auftauch": s("auftauch"); K.spiel("bruell" + w, { stimme: 1, laut: 0.8 }); break; case "ruft": s("ruft"); if (n > lachT) { lachT = n + 9; K.spiel("lachen" + w, { stimme: 1 }); } break;
        case "matt": s("matt"); K.spiel("aua" + w, { stimme: 1 }); break; case "schildhoch": s("schildhoch"); K.spiel("lachen" + w, { stimme: 1, spaeter: 0.4 }); break; case "phase": s("phase"); K.spiel("bruell" + w, { stimme: 1, spaeter: 0.15 }); break; case "cheftot": s("cheftot"); K.spiel("aua" + w, { stimme: 1 }); break;
      }
    };
    /* Dauerklänge und Dichte der Musik, vierzigmal je Sekunde */
    T.lauf = function (o) {
      var z = o.z, h = z.helden[o.ich], v = o.laut; unter += o.dt; if (unter < 1 / 40) return; var dt = unter; unter = 0; if (N.spiel.lage !== "spiel") { K.stillSchleifen(); return; }
      function nah(x, y, r) { return grenz(1 - M.hypot(x - h.x, y - h.y) / r, 0, 1); } var k = z.wagen || z.kerne[0], i, a = 0, b = 0, st = 0, ne = 0; z.kerne.forEach(function (q) { a = M.max(a, nah(q.x, q.y, 11)); }); K.schleife("summen", z.wagen ? 0 : a * 0.8 * v, 0.85 + 0.15 * k.hp / k.max, grenz((k.x - h.x) / 12, -0.6, 0.6)); K.schleife("wagen", z.wagen ? nah(k.x, k.y, 18) * 0.9 * v : 0, 1, grenz((k.x - h.x) / 12, -0.6, 0.6));
      a = 0; z.zonen.forEach(function (f) { if (f.a === "kuppel") a = 0.8; if (f.a === "zeit") b = 0.9; }); K.schleife("kuppel", a * v); K.schleife("zeitblase", b * v); z.gefahr.forEach(function (f) { if (f.a === "strahl" && f.t > f.vor) st = 0.8; }); K.schleife("strahl", st * v); z.nester.forEach(function (n) { if (n.hp > 0) ne = M.max(ne, nah(n.x, n.y, 14)); }); K.schleife("nest", ne * 0.8 * v);
      /* Trommeln: je mehr Gegner und je näher am Helden oder Reaktor, desto voller */
      var g = 0; for (i = 0; i < z.gegner.length; i++) g += z.gegner[i].elite ? 6 : 1; var ziel = z.chef ? 1 : g > 0 ? grenz(0.45 + g / 26, 0, 1) : 0.12; druck += (ziel - druck) * M.min(1, dt * (ziel > druck ? 1.6 : 0.5)); if (M.abs(druck - (T.dr || 0)) > 0.04) { T.dr = druck; K.antrieb(druck, 0.3); }
      K.tempo(z.chef && z.chef.chef.ph === 2 || k && k.hp / k.max < 0.25 && !z.chef ? 1.06 : 1); K.dumpf(h.hp <= 0 ? 0.75 : h.hp < h.max * 0.25 ? 0.3 : false);
    };
    return T;
  };
})(window);
