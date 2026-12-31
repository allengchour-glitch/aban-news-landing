/* Prisma Rallye · Kampagne: Rennablauf. Laden, Rundblick, Ampel, Rennen, Zieleinlauf, Ergebnis. Dazu Pause, Geist, Pokale. */
(function (root) {
  "use strict";
  var R = root.RallyeKern, L = root.RallyeLaeufe, S = root.RallyeStrecken, PF = root.RallyeProfil, DT = R.DT, M = Math, STUFE = ["#8fd8ff", "#4fb8ff", "#ff9a2a", "#ff5fd8"], SAETZE = ["funke", "zucker", "wald", "frost", "nacht", "gold"];
  /* feste Fahrer der Rallye: Name, Figur, Anzug, Lack. So trifft man überall dieselben Leute */
  var FAHRER = [["Pico", 0, "funke", "feuer"], ["Luma", 1, "funke", "meer"], ["Bo", 2, "funke", "limette"], ["Ria", 3, "funke", "rose"], ["Zita", 1, "zucker", "honig"], ["Kuno", 2, "frost", "schnee"], ["Mino", 0, "wald", "minze"], ["Vera", 3, "nacht", "nacht"], ["Olli", 0, "frost", "chrom"], ["Frida", 3, "wald", "lava"]];
  /* Endgegner: Figur und Anzug */
  var CHEF = root.RallyeChefs = { 1: [2, "wald"], 2: [0, "nacht"], 3: [1, "frost"], 4: [2, "zucker"], 5: [3, "frost"], 6: [0, "schwarz"] };
  var LOB = ["Sauber!", "Stark!", "Wow!", "Perfekt!"];
  var TREFF = ["Getroffen!", "Volltreffer!", "Erwischt!", "Da fliegt er!", "Genau erwischt!"], OPFER = ["Autsch!", "Alles dreht sich …", "Uff!", "Der zahlt zurück!", "Nicht mit mir!"];

  root.RallyeSpiel = function (N) {
    var G = { lage: "leer", lauf: null, z: null, ich: 0, rest: 0, langsam: 0, zeit: 0 }, B = N.B, A = N.A, I = N.I, geist = null, spur = null, letzter = false, hilf = {}, endT = 0, kmin = 0;
    function ton(n, o) { if (N.T && N.T[n]) N.T[n](o); }
    G.liste = function (l, stufe, leute) {
      var p = N.P.aktiv(), f = [], g, da = {}; leute = leute || [{ name: p ? p.name : "Du", kart: p ? p.kart : "funke", lack: p ? p.lack : "feuer", art: p ? p.art : 0, anzug: p ? p.anzug : "funke", ich: 1 }]; leute.forEach(function (q) { da[q.art] = 1; }); g = L.gegner(l, stufe, leute.length > 1 && /rennen|chef/.test(l.art) ? 8 - leute.length : undefined); var frei = FAHRER.filter(function (q, i) { return !(i < 4 && da[q[1]]); });
      g.forEach(function (q, i) { var x = frei[(i + (l.n || 0) * 3) % frei.length], c = q.chef; f.push({ regel: q, bild: c ? { kart: q.kart, lack: L.CHEFS[c].lack, fahrer: CHEF[c][0], anzug: CHEF[c][1], chef: c } : { kart: q.kart, lack: x[3], fahrer: x[1], anzug: x[2] }, name: c ? L.GEBIETE[c - 1].chef : x[0] }); });
      leute.forEach(function (q) { f.push({ regel: { kart: q.kart, solo: !g.length && leute.length < 2, ding: l.art === "zeit" ? "drei" : null, fern: !q.ich, hilfe: q.hilfe === undefined ? N.P.G.einst.hilfe : q.hilfe }, bild: { kart: q.kart, lack: q.lack, fahrer: q.art, anzug: q.anzug }, name: q.name, ich: q.ich, farbe: q.farbe }); }); return f;
    };
    /* l: Lauf, o: {stufe, leute, saat, ohneFlug, danach} */
    G.starte = function (l, o) {
      o = o || {}; var p = N.P.aktiv(); G.lauf = l; G.opt = o; G.lage = "laden"; N.menue.weg(); I.stelle("aus"); A.zeige(false); if (N.F && N.F.an) N.F.ende(1); var g = L.GEBIETE[l.welt - 1];
      A.vorhang(g.farbe, function () { G.baue(l, o); if (o.ohneFlug) G.ampel(); else G.flug(); });
    };
    G.baue = function (l, o) {
      var stufe = o.stufe === undefined ? (N.P.aktiv() || { stufe: 1 }).stufe : o.stufe, f = G.f = G.liste(l, stufe, o.leute), St = R.strecke(L.def(l)); G.stufe = stufe; G.ich = 0; f.forEach(function (q, i) { if (q.ich) G.ich = i; });
      G.z = R.neu({ strecke: St, art: l.art, runden: l.runden, uhr: L.uhrzeit[l.art], stufe: stufe, saat: o.saat || (Date.now() % 9973) + 3, fahrer: f.map(function (q) { return Object.assign({ name: q.name }, q.regel); }) }); if (o.vor) o.vor(G.z);
      geist = l.art === "zeit" && !(o.leute && o.leute.length > 1) ? N.P.geist(l.strecke + (l.spiegel ? "~" : "")) : null; spur = l.art === "zeit" ? [] : null; B.lade(St, f.map(function (q) { return q.bild; }), G.ich, geist && { kart: geist.kart, lack: geist.lack, fahrer: geist.art, anzug: geist.anzug }); B.groesse(N.breit, N.hoch); B.merke(G.z); B.kamera = { art: "fahrt" }; B.schnitt(); A.lauf(l, G.z, G.ich, f.map(function (q) { return { name: q.name, farbe: q.farbe }; }));
      G.rest = 0; G.langsam = 0; G.zeit = 0; endT = 0; letzter = false; hilf = {}; kmin = 0; G.erg = null; ton("strecke", l);
    };
    /* Rundblick: drei Einstellungen über der Strecke, dann das Startfeld */
    G.flug = function () {
      var St = G.z.S, l = G.lauf, o = [], q = []; G.lage = "flug"; I.stelle("film"); G.zeit = 0; A.ansage(l, 5.4); var n = 3, orte = [0.1, 0.38, 0.68], D = 1.55;
      B.kamera = { t: 0, fov: 58, f: function (kam, t, blick) {
        var i = M.min(n, M.floor(t / D)), u = i < n ? (t - i * D) / D : M.min(1, (t - n * D) / 1.3), s; if (i < n) { s = St.lang * orte[i] + u * 26; var se = i % 2 ? -1 : 1, b = St.bei(St.b, s); St.ort(s, se * (b * 0.5), o); St.ort(s + 34, 0, q); kam.position.set(o[0], o[1] + 7.5 - u * 2.4, o[2]); blick.set(q[0], q[1] + 1.4, q[2]); }
        else { var a = B.karts[G.ich], h = a.h, e = 1 - (1 - u) * (1 - u), w = 2.6 - e * 2.6, ab = 7.5 - e * 1.4; kam.position.set(a.x - M.sin(h + w) * ab, a.y + 1.5 + e * 1.25, a.z + M.cos(h + w) * ab); blick.set(a.x + M.sin(h) * 7 * e, a.y + 1.1, a.z - M.cos(h) * 7 * e); }
      } };
    };
    G.ampel = function () { if (G.lage === "ampel" || N.netz && N.netz.halt()) return; A.hinweis(""); A.ansageWeg(); G.lage = "ampel"; G.zeit = 0; B.kamera = { art: "fahrt" }; B.schnitt(); A.zeige(true); I.stelle("spiel"); ton("start", G.lauf); if (!N.P.aktiv() || !N.P.aktiv().z.laeufe) A.hinweis("Gas gibt dein Kart von selbst. Lenken: <kbd>" + I.taste("l") + "</kbd>", 6); else if (!hilf.start) A.hinweis("Halte <kbd>" + I.taste("d") + "</kbd> kurz vor dem Start für einen Blitzstart", 2.4); };

    /* kleine Hilfen beim ersten Mal, jede nur einmal je Lauf und nur im ersten Gebiet */
    function hilfe(k, z) {
      var l = G.lauf, p = N.P.aktiv(); if (!p || l.welt > 1 || p.z.laeufe > 5 || z.t < 1) return; function sag(n, t, s) { if (hilf[n]) return; hilf[n] = 1; hilf.t = z.t; A.hinweis(t, s || 4.5); } if (hilf.t && z.t - hilf.t < 5.5) return;
      if (!hilf.drift && z.t > 4 && M.abs(z.S.bei(z.S.k, k.s + 25)) > 0.009) return sag("drift", "In der Kurve lenken und <kbd>" + I.taste("d") + "</kbd> halten: Drift! Loslassen gibt Turbo", 6); if (!hilf.ding && k.ding) return sag("ding", "Du hast ein Ding. Benutze es mit <kbd>" + I.taste("x") + "</kbd>"); if (!hilf.pol && B.A && polNah(z, k)) return sag("pol", "Farbband! Mit <kbd>" + I.taste("p") + "</kbd> wechselst du zwischen Plus und Minus. Gleiche Farbe gibt Schub", 6); if (!hilf.res && k.res) return sag("res", "Zwei Dinge dabei! Das kleine rückt nach, sobald du das grosse benutzt"); if (!hilf.gabel && gabelNah(z, k)) return sag("gabel", "Gabelung! Eine Spur gibt ein Schild, die andere Turbo", 4); if (!hilf.kombo && R.komboStand(z, k) === 2) return sag("kombo", "Noch ein anderes Kunststück, dann gibt es eine Kombo: Drift, Trick, Ring, Farbe, Treffer oder Windschatten", 5); if (!hilf.trick && k.luft && !k.hopp) return sag("trick", "In der Luft <kbd>" + I.taste("d") + "</kbd> drücken: Trick!"); if (!hilf.stufe && k.stufe > 1) return sag("stufe", "Je länger der Drift, desto stärker: blau, orange, pink", 3.5);
    }
    function gabelNah(z, k) { return z.S.gabeln.some(function (o) { return z.S.mod(o.s - k.s) < 95; }); }
    function polNah(z, k) { return z.S.dinge.some(function (o) { var x = z.S.mod(o.s - k.s); return (o.a === "band" || o.a === "tor") && x < 90; }); }

    function ereignis(e, z) {
      B.ereignis(e, z); ton("ereignis", { e: e, z: z, ich: G.ich }); if (e.i !== G.ich) { if (e.a === "panzer") { A.spruch(e.x === 1 ? "Noch einer!" : "Panzer geknackt!", "#ffd84a", 1); G.langsam = 0.35; } if (e.a === "panzeraus") { A.spruch("Alle Panzer weg!", "#ff6fc0", 1); G.langsam = 0.9; } if (e.a === "getroffen" && e.x === G.ich) { A.spruch(TREFF[z.karts[G.ich].zahl.treff % TREFF.length], "#ffe14d", 1); I.ruettle(0.3, 35); } return; } var k = z.karts[G.ich];
      switch (e.a) {
        case "los": break; case "blitzstart": A.spruch("Blitzstart!", "#ffd84a", 1); I.ruettle(0.6, 60); break; case "turbo": A.spruch(["", "Turbo!", "Super-Turbo!", "Prisma-Turbo!"][e.x], STUFE[e.x], e.x > 2); I.ruettle(0.25 + e.x * 0.2, 25 + e.x * 15); break; case "trickland": A.spruch(LOB[k.zahl.tricks % 4], "#ffe14d"); break;
        case "richtig": globalThis.Sternpass?.punkt(); A.spruch(e.x > 1 ? "Farbe ×" + e.x : "Richtige Farbe!", root.RallyePol[k.pol], e.x > 4); if (z.art === "prisma") A.spruch("+3 Sekunden", "#a2ee4a"); break; case "falsch": A.spruch("Falsche Farbe", "#cbbce8"); I.ruettle(0.5, 60); break; case "wind": A.spruch("Windschatten!", "#bfefff"); break; case "ring": A.spruch("Durch den Ring!", "#ffd84a"); I.ruettle(0.4, 40); break; case "wappen": A.spruch("Schild!", "#8fe9ff"); break; case "kombo": A.spruch("Kombo!", "#ff8ff0", 1); I.ruettle(0.8, 90); break; case "getroffen": break;
        case "punkte": if (G.lauf.art === "drift") A.spruch("+" + e.x, "#ffe14d", e.x > 250); break; case "dreher": I.ruettle(1, 160); A.spruch(OPFER[k.zahl.treffer % OPFER.length], "#ff8fa8"); G.langsam = M.max(G.langsam, 0.22); break; case "wand": I.ruettle(0.4, 40); break; case "umpol": A.spruch("Pol umgedreht!", "#ff5b6e", 1); break; case "runde": A.zahl(e.x === z.runden ? "Letzte Runde!" : "Runde " + e.x, e.x === z.runden ? "#ff6fc0" : "#fff"); if (k.bestrunde) A.spruch(L.uhr(z.t - k.rstart > 1 ? k.bestrunde : k.bestrunde), "#cbf4ff"); break;
        case "tick": A.zahl(e.x + "", "#ff7a88"); break; case "ziel": G.ende(true); break; case "zeitaus": G.ende(false); break;
      }
    }
    G.ende = function (ziel) {
      var z = G.z, k = z.karts[G.ich], l = G.lauf; if (G.lage !== "fahrt") return; G.lage = "ziel"; endT = 0; G.langsam = ziel ? 0.7 : 0; I.stelle("film"); A.hinweis(""); var p = k.platz; A.zahl(!ziel ? "Zeit um!" : z.karts.length > 1 ? (p === 1 ? "Sieg!" : p + ". Platz") : "Im Ziel!", p === 1 || !ziel && l.art === "jagd" ? "#ffd84a" : ziel ? "#fff" : "#ff7a88");
      B.kamera = { art: "kreis", t: 0, w: B.karts[G.ich].h + 1.1, ab: 6.6, h: 2.1, tempo: 0.5 }; if (p === 1 && B.A.jubel) B.A.jubel = 1; ton("ziel", { platz: p, ziel: ziel, l: l });
    };
    /* Ergebnis für die Missionen: genau wie im Prüfer */
    G.ergebnis = function () { var z = G.z, k = z.karts[G.ich], c = z.karts.filter(function (a) { return a.chef; })[0], s = -1e9; z.karts.forEach(function (a) { if (a !== k && a.s > s) s = a.s; }); return G.erg = { fertig: k.fertig, platz: k.platz, zeit: k.fertig, runde: k.bestrunde, zahl: k.zahl, punkte: k.punkte, vor: G.vor || 0, panzer: c ? 3 - c.chef.leben : 0, dauer: z.t, letzter: letzter, online: !!(G.opt.leute && G.opt.leute.length > 1) }; };
    function fertig() {
      A.zeige(false);
      var l = G.lauf, e = G.ergebnis(), k = G.z.karts[G.ich], n; if (G.opt.pokal) { G.lage = "ergebnis"; return N.menue.pokallauf(e, G); } if (spur && k.fertig) { n = l.strecke + (l.spiegel ? "~" : ""); var b = N.P.aktiv() && N.P.aktiv().best[n]; if (!b || !b[0] || k.fertig < b[0]) { var p = N.P.aktiv(); N.P.geist(n, { kart: p.kart, lack: p.lack, art: p.art, anzug: p.anzug, zeit: k.fertig, w: spur }); } }
      G.lage = "ergebnis"; var r = N.P.aktiv() ? N.P.trage(l, e) : { ok: l.mission.map(function (m) { return L.erfuellt(m, e); }), neu: [0, 0, 0], kr: 0, erfolge: [], karts: [] }; if (G.opt.danach) return G.opt.danach(e, r); if (N.filmNach && N.filmNach(l, e, r, function () { N.menue.zeige("ergebnis", { l: l, e: e, r: r }); })) return; N.menue.zeige("ergebnis", { l: l, e: e, r: r });
    }
    G.fertig = fertig;

    /* Geist: fünf Bilder je Sekunde, dazwischen fliessend */
    function geistzeigen(z) { if (!geist || !B.geist) return; var t = M.max(0, z.t) * 5, i = M.floor(t), u = t - i, w = geist.w, a = i * 4, b = a + 4; if (b + 3 >= w.length) { B.geist.sicht(false); return; } B.geist.sicht(z.t > 0.2); B.geist.setze(w[a] + (w[b] - w[a]) * u, w[a + 1] + (w[b + 1] - w[a + 1]) * u, (w[a + 2] + (w[b + 2] - w[a + 2]) * u), (w[a + 3] + (w[b + 3] - w[a + 3]) * u)); }
    function schritt() {
      var z = G.z, k = z.karts[G.ich], e, vt = z.t; B.merke(z); e = G.lage === "ampel" || G.lage === "fahrt" ? (G.fahrer ? G.fahrer(z, k) : I.hol()) : {}; if (e.h !== undefined) B.kamera.zurueck = e.h && B.kamera.art === "fahrt"; G.letzte = e; var ein = {}, ev; ein[G.ich] = e; ev = R.schritt(z, ein); if (e.g && z.t > 0 && z.t > (G.hupBis || 0)) { G.hupBis = z.t + 0.9; ev.push({ a: "hupe", i: G.ich }); } if (N.netz && N.netz.aktiv()) ev = N.netz.nach(z, ev); ev.forEach(function (x) { ereignis(x, z); });
      if (z.t < 0) { var n = M.ceil(-z.t); if (n <= 3 && n !== M.ceil(-vt) || vt > z.t) { A.zahl(M.min(3, n) + "", "#ffd84a"); if (B.A.zeigeAmpel) B.A.zeigeAmpel(4 - M.min(3, n)); ton("zaehl", n); } } else if (vt < 0) { if (B.A.zeigeAmpel) B.A.zeigeAmpel(4); A.zahl("Los!", "#a2ee4a"); ton("zaehl", 0); G.lage = "fahrt"; }
      if (spur && z.t >= 0 && !k.fertig && spur.length < 8800 && M.floor(z.t * 5 + 1e-6) * 4 >= spur.length) spur.push(M.round(k.s * 100) / 100, M.round(k.q * 100) / 100, M.round(k.z * 100) / 100, M.round((k.psi + (k.drift || 0) * 0.46) * 1000) / 1000); if (z.karts.length > 3 && k.platz === z.karts.length && z.t > 8) letzter = true;
      if (!k.fertig) { var s = -1e9; z.karts.forEach(function (a) { if (a !== k && a.s > s) s = a.s; }); G.vor = (k.s - s) / 38; } if (G.lage === "fahrt" && !G.fahrer) hilfe(k, z);
    }
    /* ein Bild; gibt zurück, ob etwas zu zeichnen ist */
    G.bild = function (dt) {
      if (!G.z || G.lage === "laden" || G.lage === "leer" || G.lage === "garage") return false; if (G.lage === "pause") return false; G.zeit += dt; var z = G.z;
      if (G.lage === "flug") { if (G.zeit > 5.95) G.ampel(); B.tick(dt, z, 1); A.tick(dt, null); return true; }
      if (G.lage === "ergebnis" && N.F && N.F.an) return false; var f = 1; if (G.langsam > 0) { G.langsam -= dt; if (!(N.netz && N.netz.aktiv())) f = 0.32; } if (N.netz) f *= N.netz.tempo(); G.rest += dt * f; var n = 0; while (G.rest >= DT && n++ < 8) { G.rest -= DT; schritt(); if (G.lage === "laden") return false; } if (n > 7) G.rest = 0;
      if (G.lage === "ziel") { endT += dt; if (endT > (root.RallyeSchnell ? 0.1 : 3.4)) fertig(); } geistzeigen(z); B.tick(dt * f, z, G.rest / DT); A.tick(dt, z); ton("fahrt", { z: z, ich: G.ich, dt: dt, laut: G.lage === "ergebnis" ? 0.25 : 1 }); return true;
    };
    G.weiterfilm = function () { if (G.lage === "flug") G.ampel(); else if (G.lage === "ziel" && endT > 1) endT = 99; };
    G.pause = function () { if (!/^(fahrt|ampel)$/.test(G.lage)) return; if (G.opt.leute && G.opt.leute.length > 1) { N.menue.zeige("pause", { online: 1 }); I.stelle("menue"); return; } G.vorher = G.lage; G.lage = "pause"; I.stelle("menue"); ton("pause", true); N.menue.zeige("pause", {}); };
    G.weiter = function () { N.menue.weg(); if (G.lage === "pause") G.lage = G.vorher; I.stelle("spiel"); ton("pause", false); };
    G.nochmal = function () { ton("pause", false); G.starte(G.lauf, G.opt); };
    G.raus = function (danach) { ton("pause", false); G.lage = "laden"; A.zeige(false); I.stelle("menue"); N.menue.weg(); A.vorhang("#a2ee4a", function () { G.z = null; G.lage = "leer"; (danach || N.zurKarte)(); }); };
    return G;
  };
})(window);
