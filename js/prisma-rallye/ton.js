/* Prisma Rallye · Kampagne: Tonregie. Übersetzt das Rennen in Klang: Motor mit Gängen, Reifen, Turbo, Gegner mit Vorbeifahrt, Musik je Gebiet. */
(function (root) {
  "use strict";
  var M = Math, LIED = ["", "kueste", "stadt", "hoehle", "zucker", "sturm", "sterne"], CHEF = ["", "A", "B", "C", "D", "E", "F"], ANZEIGE = { pokal: "erfolg", wahl: "wahl" };
  root.RallyeTon = function (N) {
    var K = root.RallyeKlang, T = {}, l = null, dreh = 0.3, gang = 1, gangT = 0, vorT = 0, kr = 0, krT = 0, letzte = false, alleine = false, rufT = 0, unter = 0; if (!K) return null;
    function s(n, o) { K.spiel(n, o); } function grenz(x, a, b) { return x < a ? a : x > b ? b : x; }
    function art() { var p = N.P.aktiv(); return p ? p.art : 0; }
    /* Musik */
    T.lied = function (q) { return q.art === "chef" ? (q.welt === 6 ? "grau" : "boss") : LIED[q.welt]; };
    T.titel = function () { K.dumpf(false); K.musik("karte"); K.umwelt(0); };
    T.gebiet = function () { K.dumpf(false); K.musik("karte"); };
    T.vorladen = function (q) { K.vorladen(T.lied(q)); };
    T.strecke = function (q) { l = q; letzte = false; dreh = 0.3; gang = 1; kr = 0; K.dumpf(false); K.antrieb(0, 0.01); K.musik(T.lied(q), { blende: 0.6, neu: 1 }); };
    T.start = function () { s("anlassen", { laut: 0.8 }); };
    T.zaehl = function (n) { if (n) s("ampel"); else { s("gruen"); K.antrieb(1, 0.05); if (M.random() < 0.7) K.ruf("juhu", art(), 0, 0.7); } };
    T.pause = function (an) { K.dumpf(!!an); if (an) K.stillSchleifen(); };
    T.menue = function (n, v) {
      if (n === "prisma") return s("prisma" + (v || 0)); if (n === "warnung") return s("falsch", { laut: 0.5 }); if (root.RallyeKlangplan.plan[n]) s(n);
    };
    T.pokal = function (p) { s("pokal"); s("jubel", { laut: 0.8 }); if (p === 1) K.musik("sieg"); };

    function seite(z, k, a) { return grenz((a.q - k.q) / 9, -0.7, 0.7); }
    /* was im Rennen geschieht. Fremde Karts klingen leiser und nur in der Nähe */
    T.ereignis = function (o) {
      var e = o.e, z = o.z, k = z.karts[o.ich], a = z.karts[e.i], ich = e.i === o.ich, nah = !a || ich ? 1 : 1 - grenz(M.abs(a.s - k.s) / 60, 0, 1), p = !a || ich ? 0 : seite(z, k, a), chef = a && a.chef, w = l ? CHEF[l.welt] : "A"; if (nah <= 0.02 && !chef) return; var v = ich ? 1 : nah * nah * 0.7;
      switch (e.a) {
        case "hopp": s("hopp" + (M.random() * 3 | 0), { laut: v * 0.8, pan: p }); break; case "drift": s("quietsch" + (M.random() * 2 | 0), { laut: v * 0.75, pan: p }); break; case "stufe": if (ich) s("stufe" + e.x); break; case "turbo": s("turbo" + e.x, { laut: v, pan: p }); if (ich && e.x > 2 && z.t > rufT) { rufT = z.t + 5; K.ruf("juhu", art(), 0, 0.75); } break;
        case "punkte": if (ich && l && l.art === "drift") s("punkte", { laut: 0.8 }); break; case "trick": s("trick" + (M.random() * 3 | 0), { laut: v, pan: p }); if (ich && z.t > rufT) { rufT = z.t + 4; K.ruf(M.random() < 0.5 ? "wow" : "juhu", art(), 0, 0.7); } break; case "trickland": s("land0", { laut: v, pan: p }); s("turbo1", { laut: v * 0.7, pan: p }); break; case "land": s("land" + (M.random() * 2 | 0), { laut: v, pan: p }); break;
        case "wand": s("wand" + (M.random() * 2 | 0), { laut: v * 0.9, pan: ich ? (e.x || 0) * 0.5 : p }); if (ich && z.t > rufT) { rufT = z.t + 4; K.ruf("uff", art(), 0, 0.7); } break; case "rempler": if (ich || e.x === o.ich) s("rempler" + (M.random() * 2 | 0), { pan: ich ? 0 : p, laut: 0.9 }); break; case "pad": s("pad", { laut: v, pan: p }); break; case "rampe": s("rampe", { laut: v, pan: p }); break;
        case "pol": if (ich) s("pol" + e.x, { laut: 0.9 }); break; case "richtig": if (ich) { s("richtig" + M.min(7, M.max(0, e.x - 1))); if (z.art === "prisma") s("bonuszeit", { spaeter: 0.16 }); } else s("tor", { laut: v * 0.5, pan: p }); break; case "falsch": if (ich) s("falsch"); break;
        case "kristall": if (ich) { kr = z.t - krT < 1.3 ? M.min(5, kr + 1) : 0; krT = z.t; s("kristall" + kr, { dicht: 0.02 }); } break; case "kiste": s("kiste", { laut: v, pan: p }); if (ich && e.x) { s("rollen", { laut: 0.8 }); s("ding", { spaeter: 0.66 }); } break;
        case "benutzt": s({ schub: "turbo2", drei: "turbo2", drei2: "turbo2", drei1: "turbo2", schild: "schild", blitz: "schuss", falle: "falle", magnet: "magnetan", welle: "wusch", jaeger: "volltreffer", kette: "schuss" }[e.x] || "klick", { laut: v, pan: p }); break; case "ring": s("prisma0", { laut: v * 0.8, pan: p }); s("turbo1", { laut: v * 0.8, pan: p }); break;
        case "hupe": s("hupe", { laut: v, pan: p }); break; case "kette": s("schuss", { laut: v, pan: p }); s("treffer", { laut: v * 0.6, pan: p, spaeter: 0.08 }); break; case "wappen": s("schild", { laut: v * 0.8, pan: p }); break; case "kombo": s("turbo3", { laut: v, pan: p }); if (ich) { s("prisma2"); rufT = z.t + 4; K.ruf("juhu", art(), 0.1, 0.8); } break; case "welle": s("welle", { laut: chef ? 0.8 : v, pan: p }); break;
        case "getroffen": if (ich || e.x === o.ich) { s("treffer", { laut: ich ? 1 : 0.6, pan: p }); if (e.x === o.ich) s("volltreffer"); } break; case "schildweg": s("schildweg", { laut: v, pan: p }); break; case "dreher": s("dreher", { laut: v, pan: p }); if (ich) K.ruf("aah", art(), 0, 0.7); if (chef) K.spiel("aua" + w, { stimme: 1 }); break;
        case "sturz": s("sturz", { laut: v, pan: p }); if (ich) K.ruf("aah", art(), 0, 0.85); break; case "zurueck": s("zurueck", { laut: v, pan: p }); break; case "wind": if (ich) s("wind"); break; case "blitzstart": if (ich) s("blitzstart"); break;
        case "runde": if (ich) { if (e.x === z.runden) { s("letzte"); letzte = true; } else s("runde"); } break; case "tick": s("tick"); break; case "zeitaus": s("zeitaus"); break;
        case "panzer": s("panzer"); break; case "panzeraus": s("panzeraus"); break; case "cheflade": s("laden"); if (M.random() < 0.5) K.spiel("lachen" + w, { stimme: 1, laut: 0.8, dicht: 6 }); break; case "chefschlag": s("schlag" + (l ? l.welt : 1)); break; case "umpol": s("umpol"); break;
      }
    };
    T.ziel = function (o) { K.stillSchleifen(); if (!o.ziel && o.l.art !== "jagd") { K.ruf("uff", art(), 0, 0.9); K.antrieb(0, 0.8); return; } var p = o.platz; s(p === 1 ? "ziel1" : p <= 3 ? "ziel2" : "ziel3"); if (p <= 3) { s("jubel", { laut: p === 1 ? 1 : 0.6, spaeter: 0.3 }); K.ruf("juhu", art(), 0, 0.9); } K.tempo(1); if (p === 1) setTimeout(function () { if (/^(ziel|ergebnis)$/.test(N.spiel.lage)) K.musik("sieg", { blende: 0.8 }); }, 1900); else K.antrieb(0.25, 1.2); };

    /* Dauerklänge, jedes Bild */
    T.fahrt = function (o) {
      var z = o.z, k = z.karts[o.ich], dt = o.dt, v = o.laut, t, i, x; unter += dt; if (unter < 1 / 40) return; dt = unter; unter = 0; if (N.spiel.lage === "ergebnis") { K.stillSchleifen(); return; }
      /* Motor: drei Schichten, vier Gänge. Beim Schalten fällt die Drehzahl kurz */
      var tempo = k.v / 38, g = tempo < 0.24 ? 1 : tempo < 0.5 ? 2 : tempo < 0.8 ? 3 : 4, u = [0, 0, 0.18, 0.42, 0.7][g], b = [0, 0.24, 0.5, 0.8, 1.35][g]; if (g !== gang) { gang = g; gangT = 0.12; } gangT = M.max(0, gangT - dt);
      x = z.t < 0 ? (N.spiel.letzte && N.spiel.letzte.d ? 0.75 : 0.12 + 0.06 * M.sin(z.t * 9)) : 0.38 + 0.62 * grenz((tempo - u) / (b - u), 0, 1); if (gangT > 0) x *= 0.72; if (k.turbo > 0) x += 0.16; if (k.luft && !k.hopp) x += 0.12; if (k.dreh > 0) x = 0.3; if (k.fall > 0) x = 0.1;
      dreh += (x - dreh) * M.min(1, dt * (x > dreh ? 9 : 14)); var hz = 38 + dreh * 150 + tempo * 26, m0 = grenz(1.6 - hz / 62, 0, 1), m2 = grenz((hz - 118) / 60, 0, 1), m1 = 1 - M.max(m0, m2) * 0.85, last = 0.36 * v * (k.turbo > 0 ? 1.12 : 1);
      K.schleife("motor0", m0 > 0.03 ? m0 * last : 0, hz / 44); K.schleife("motor1", m1 > 0.03 ? m1 * last * 0.9 : 0, hz / 92); K.schleife("motor2", m2 > 0.03 ? m2 * last * 0.72 : 0, hz / 168);
      K.schleife("fahrtwind", grenz(tempo - 0.55, 0, 0.8) * 0.8 * v, 0.7 + tempo * 0.4); K.schleife("reifen", k.drift && !k.luft ? (0.34 + 0.2 * M.abs(k.lenk)) * v : k.dreh > 0 ? 0.3 * v : 0, 0.9 + 0.14 * k.stufe); K.schleife("wiese", k.wiese && !k.luft && k.v > 6 ? grenz(tempo, 0.2, 1) * 0.8 * v : 0, 0.7 + tempo * 0.5); K.schleife("schub", k.turbo > 0 ? grenz(k.turbo * 1.8, 0, 0.62) * v : 0, 0.9 + (k.plus - 1) * 0.8);
      for (i = 1; i < 4; i++) K.schleife("lade" + i, k.drift && k.stufe === i ? 0.5 * v : 0, 1); K.schleife("magnet", k.magnet > 0 ? 0.6 * v : 0, 1);
      /* der nächste Gegner: Höhe steigt beim Näherkommen, fällt beim Entfernen */
      var n = null, d = 45; z.karts.forEach(function (a) { if (a === k || a.fertig) return; var q = M.abs(a.s - k.s) * (a.chef ? 0.6 : 1); if (q < d) { d = q; n = a; } });
      if (n && z.t > -1) { t = grenz(1 - d / 45, 0, 1); x = (n.s - k.s > 0 ? -1 : 1) * (n.v - k.v) * 0.0028; K.schleife(n.chef ? "chefmotor" : "gegner", t * t * (n.chef ? 0.75 : 0.5) * v, (0.62 + n.v / 38 * 0.55) * (1 + grenz(x, -0.14, 0.14)), seite(z, k, n)); K.schleife(n.chef ? "gegner" : "chefmotor", 0); if (d < 4 && M.abs(n.v - k.v) > 7 && z.t > vorT) { vorT = z.t + 1.6; s("wusch", { laut: 0.5, pan: seite(z, k, n) }); } } else { K.schleife("gegner", 0); K.schleife("chefmotor", 0); }
      /* Zuschauer an Start und Ziel */
      x = z.S.mod(k.s + 60) ; K.schleife("menge", x < 130 ? (1 - M.abs(x - 60) / 70) * 0.7 * v : 0, 1, 0.3); K.tempo(letzte && !k.fertig ? 1.07 : 1);
      K.dumpf(k.fall > 0 ? 0.7 : k.dreh > 0 ? 0.35 : false);
    };
    return T;
  };
})(window);
