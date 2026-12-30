/* Nexus-Wacht · Kampagne: Einsatzablauf. Laden, Anflug, Wacht, Speicherpunkte, Schlussbild, Ergebnis. Dazu Pause, Karten, Bauen, erste Hilfen. */
(function (root) {
  "use strict";
  var R = root.WachtKern, L = root.WachtEinsaetze, DT = R.DT, M = Math;
  root.WachtSpiel = function (N) {
    var G = { lage: "leer", lauf: null, z: null, ich: 0, rest: 0, langsam: 0, zeit: 0 }, B = N.B, A = N.A, I = N.I, hilf = {}, endT = 0, halt = null, zug = 0;
    function ton(n, o) { if (N.T && N.T[n]) N.T[n](o); } G.online = function () { return !!(G.opt && G.opt.leute && G.opt.leute.length > 1); };
    G.leute = function () { var p = N.P.aktiv(); return [{ name: p ? p.name : "Du", art: p ? p.art : 0, anzug: p ? p.anzug : "funke", waffe: p ? p.waffe : "funke", plus: p ? p.plus : {}, ich: 1 }]; };
    /* l: Einsatz, o: {stufe, leute, saat, stand, ohneFlug, danach} */
    G.starte = function (l, o) { o = o || {}; G.lauf = l; G.opt = o; G.lage = "laden"; N.menue.weg(); I.stelle("aus"); A.zeige(false); if (N.F && N.F.an) N.F.ende(1); A.vorhang(L.GEBIETE[l.welt - 1].farbe, function () { G.baue(l, o); if (o.ohneFlug || o.stand) G.los(); else G.flug(); }); };
    G.baue = function (l, o) {
      var stufe = o.stufe === undefined ? (N.P.aktiv() || { stufe: 1 }).stufe : o.stufe, f = G.f = o.leute || G.leute(); G.stufe = stufe; G.ich = 0; f.forEach(function (q, i) { if (q.ich) G.ich = i; }); var z = G.z = R.neu(l, { helden: f.map(function (q) { return { art: q.art, waffe: q.waffe, plus: q.plus }; }), stufe: stufe, saat: o.saat || (Date.now() % 9973) + 3 }); z.helden.forEach(function (h, i) { h.fern = !!o.leute && i !== G.ich; }); if (o.vor) o.vor(z); if (o.stand) R.setze(z, o.stand);
      z.turmweg = z.turmweg || 0; G.gerettet = 0; B.lade(z, f, G.ich); B.groesse(N.breit, N.hoch); B.merke(z); B.kamera = { art: "spiel" }; B.schnitt(); A.lauf(l, z, G.ich, f); var hud = N.flaeche.querySelector(".w-hud"); if (hud) hud.classList.toggle("netz", G.online()); G.rest = G.langsam = G.zeit = endT = 0; hilf = {}; halt = o.stand || null; zug = R.haltzahl(z); G.erg = null; ton("einsatz", l);
    };
    /* Anflug: über die Karte zum Reaktor, dann hinunter zum Helden */
    G.flug = function () {
      var z = G.z, K = z.K, t0 = K.tore["1"] || { x: K.w / 2, y: 1 }, k = z.wagen || z.kerne[0], D = 1.75; G.lage = "flug"; I.stelle("film"); G.zeit = 0; A.ansage(G.lauf, 5.3); if (z.chef) t0 = z.chef;
      B.kamera = { t: 0, fov: 46, f: function (kam, t, bl) { var h = B.helden[G.ich], u, e; if (t < D) { u = t / D; kam.position.set(t0.x + (t0.x > K.w / 2 ? -5 : 5) - u * 1.5, 5.2 + u, t0.y + 9.5); bl.set(t0.x, 1.6, t0.y); } else if (t < D * 2) { u = t / D - 1; kam.position.set(k.x - 7 + u * 5, 5 + u * 1.4, k.y + 8.5); bl.set(k.x, 1.4, k.y); } else { u = M.min(1, (t - D * 2) / 1.6); e = u * u * (3 - 2 * u); kam.position.set(h.x, 3.1 + e * 11.3, h.z + 4.8 + e * 4.9); bl.set(h.x, 1.3 - e * 0.9, h.z - e * 0.3); } } };
    };
    G.los = function () { if (N.netz && N.netz.halt()) return; A.hinweis(""); A.ansageWeg(); G.lage = "spiel"; G.zeit = 0; B.kamera = { art: "spiel" }; B.schnitt(); A.zeige(true); I.stelle("spiel"); ton("start", G.lauf); if (halt) A.spruch("Weiter ab hier", "#a2ee4a", 1); };

    /* erste Hilfen: jede einmal, nur im ersten Gebiet und nur bis man es kann */
    function hilfe(z, h) {
      var p = N.P.aktiv(), l = G.lauf; if (!p || l.welt > 1 && l.id !== "tag" || p.z.einsaetze > 4) return; function sag(n, t, s) { if (hilf[n]) return; hilf[n] = 1; hilf.t = z.t; A.hinweis(t, s || 5); } if (hilf.t && z.t - hilf.t < 6.5) return; function k(n) { return "<kbd>" + I.taste(n) + "</kbd>"; }
      if (!hilf.lauf) return sag("lauf", "Laufen: " + k("l") + ". Geschossen wird von selbst.", 5.5); if (!hilf.bau && !z.gebaut && z.schrott >= 40) { if (R.platzBei(z, h)) return sag("bau", I.geraet === "tipp" ? "Tippe auf einen Turm, um ihn hier zu bauen." : I.geraet === "pad" ? "Wähle mit " + k("n") + " und baue mit " + k("e") + "." : "Baue mit " + k("n") + " einen Turm.", 6); return sag("platz", "Lauf zu einem Bauplatz mit dem gelben Kreuz.", 5); }
      if (!hilf.kraft && h.kraft >= 1 && z.gegner.length > 3) return sag("kraft", R.HELDEN[h.art].kraft + " ist bereit: " + k("k")); if (!hilf.rolle && h.treffer > 1) return sag("rolle", "Weich aus mit " + k("d") + ". Beim Rollen trifft dich nichts."); if (!hilf.ausbau && z.schrott > 95 && z.tuerme.some(function (t) { return t.art && t.st < 2; })) return sag("ausbau", "Genug Schrott! Türme lassen sich zweimal ausbauen."); if (!hilf.ruf && z.pause > 4 && z.welle > 0 && /wacht/.test(z.art)) return sag("ruf", "Schon bereit? Ruf die Welle früher und erhalte mehr Schrott.");
    }
    var GROSS = { 10: "Stark!", 20: "Wow!", 30: "Unaufhaltsam!", 50: "Wahnsinn!", 75: "Legendär!", 100: "Hundert!" };
    function ereignis(e, z) {
      B.ereignis(e, z); ton("ereignis", { e: e, z: z, ich: G.ich }); var h = z.helden[G.ich], meins = e.i === G.ich;
      switch (e.a) {
        case "gruss": break; case "treffer": if (e.wer === G.ich || e.wer < 0 && e.d > 24) A.schaden(e.x, e.y, M.max(1, M.round(e.d)), e.krit ? 1 : e.wer < 0 ? 3 : 0); break; case "autsch": if (meins) { A.schaden(e.x, e.y, M.round(e.d), 2); I.ruettle(0.7, 70); } break;
        case "tot": if (e.wer === G.ich) globalThis.Sternpass?.punkt(); if (e.wer === G.ich && GROSS[e.serie]) A.spruch(e.serie + " in Serie! " + GROSS[e.serie], "#ffe14d", 1); if (e.elite) { A.spruch("Anführer besiegt!", "#ff8ac8", 1, e); } break; case "welle": if (!/chef|zellen|nester|geleit/.test(z.art)) A.zahl(!z.def.endlos && e.n === e.von ? "Letzte Welle!" : "Welle " + e.n, e.n === e.von && !z.def.endlos ? "#ff7a88" : "#ffd84a"); break; case "welleweg": A.zahl("Geschafft!", "#a2ee4a"); break; case "frueh": A.spruch("+" + e.b + " Schrott", "#ffd24a", 1); break;
        case "um": if (meins) { A.hinweis(G.online() ? "Du bist am Boden. Jemand kann dir aufhelfen, wenn er bei dir steht." : "Kurz durchatmen, gleich geht es weiter.", 4); I.ruettle(1, 200); } else A.hinweis(G.f[e.i].name + " ist am Boden! Stell dich daneben und hilf auf.", 4); break; case "auf": if (!meins && M.hypot(h.x - e.x, h.y - e.y) < 3 && h.hp > 0) { G.gerettet++; A.spruch("Aufgeholfen!", "#7affb0", 1); } break;
        case "kraft": if (meins) { A.spruch(R.HELDEN[e.art].kraft + "!", root.WachtFarben[e.art], 1); I.ruettle(0.6, 60); } break; case "aufschlag": if (meins) I.ruettle(1, 90); break; case "gebaut": A.spruch(R.TUERME[e.art].name + " steht!", "#ffe27a", 0, e); break; case "ausgebaut": A.spruch("Stufe " + e.st + "!", "#a2ee4a", e.st > 2, e); break; case "arm": if (meins) A.spruch("Zu wenig Schrott", "#cbbce8"); break; case "bauweg": if (e.was === "turm") { if (!z.gast || 1) z.turmweg++; A.spruch("Turm verloren!", "#ff7a88", 1, e); } break;
        case "bauautsch": if (e.was === "kern" && z.t > (hilf.kernT || 0)) { hilf.kernT = z.t + 9; if (M.hypot(h.x - e.x, h.y - e.y) > 11) A.spruch("Der Reaktor wird angegriffen!", "#ff7a88", 1); } break; case "kernpuls": A.spruch("Notwelle!", "#5ff0ff", 1, e); break; case "abgabe": A.zahl(e.n + " von " + z.brauch, "#7affb0"); break; case "zelle": if (meins) A.spruch("Zurück zum Reaktor!", "#7affb0"); break; case "nesttot": A.zahl("Nest zerstört!", "#ff8ac8"); break;
        case "matt": A.spruch("Jetzt drauf!", "#ffe14d", 1); break;
        case "ping": A.spruch(e.art === "gefahr" ? "Gefahr!" : "Hierher!", e.art === "gefahr" ? "#ff7a88" : "#7affb0", 0, e); break; /* v2 Coop */
        case "wunsch": A.spruch("Turm-Wunsch: " + R.TUERME[e.art].name, "#ffd24a", 0, e); break;
        case "wunschok": A.spruch("Wunsch gebaut!", "#a2ee4a", 1, e); break;
        case "team": if (e.n >= 2) A.spruch("Team-Combo ×" + e.n + "  +" + e.n * 2 + " Schrott", "#8ff4ff", e.n >= 4, e); break; case "schildhoch": A.zahl("Zerstöre die Kristalle!", "#ff8ae0"); break; case "phase": A.zahl(e.n > 1 ? "Jetzt wird es ernst!" : "Er wird wütend!", "#ff7a88"); A.hinweis("Boss-Phase! Weicht dem Ring aus und bleibt zusammen.", 3); G.langsam = 0.5; break; /* v2: Phasen-Ring als Team-Moment */ case "cheftot": G.langsam = 1.6; break; case "karte": if (meins) A.spruch(R.KARTEN[e.k][1], root.WachtKartenBild[e.k][0], 1); break; case "gewonnen": G.ende(true); break; case "verloren": G.ende(false, e); break;
      }
    }
    G.ende = function (sieg, e) {
      if (G.lage !== "spiel" && G.lage !== "pause") return; var z = G.z, chef = !!z.chef && sieg; G.lage = "ende"; endT = chef ? -1.6 : 0; I.stelle("film"); A.hinweis(""); if (N.menue.offen) N.menue.weg(); ton("ende", { sieg: sieg, l: G.lauf }); if (!sieg) G.langsam = 0.9; setTimeout(function () { A.zahl(sieg ? (G.lauf.art === "chef" ? "Besiegt!" : "Gehalten!") : "Reaktor aus!", sieg ? "#ffd84a" : "#ff7a88"); }, chef ? 1700 : 250);
      if (sieg && !chef) B.kamera = kreis(G.ich, 5.8); else if (chef) { B.kamera = { art: "spiel", auf: { x: z.chef.x, y: z.chef.y }, zoom: 0.72 }; setTimeout(function () { if (G.lage === "ende") { B.kamera = kreis(G.ich, 5.8); B.schnitt(); } }, 2300); } else B.kamera = { art: "spiel", auf: { x: e.x, y: e.y }, zoom: 0.7 };
    };
    function kreis(i, ab) { return { t: 0, fov: 44, f: function (kam, t, bl) { var h = B.helden[i], w = PI2 / 4 - 0.7 + t * 0.35; kam.position.set(h.x + M.cos(w) * ab, 2.9, h.z + M.sin(w) * ab); bl.set(h.x, 1.35, h.z); } }; } var PI2 = M.PI * 2; G.kreis = kreis;
    G.ergebnis = function () { var e = L.ergebnis(G.z, G.ich); e.gerettet = G.gerettet; e.online = G.online(); return G.erg = e; };
    function fertig() { A.zeige(false); var l = G.lauf, e = G.ergebnis(); G.lage = "ergebnis"; if (e.sieg && !G.online()) { halt = null; } var r = N.P.aktiv() ? N.P.trage(l, e) : { ok: l.mission.map(function (m) { return L.erfuellt(m, e); }), neu: [0, 0, 0], zr: 0, erfolge: [], waffen: [] }; G.stand = e.sieg ? null : halt; if (G.opt.danach) return G.opt.danach(e, r); if (N.filmNach && N.filmNach(l, e, r, function () { N.menue.zeige("ergebnis", { l: l, e: e, r: r }); })) return; N.menue.zeige("ergebnis", { l: l, e: e, r: r }); } G.fertig = fertig;

    /* ---------- Taten aus Tasten, Knöpfen und Daumen ---------- */
    G.tat = function (n, a) { if (n === "gruss") { if (N.netz) N.netz.gruss(); return; }
      if (n === "zentrieren") { if (G.lage === "spiel") { B.kamera = { art: "spiel" }; B.schnitt(); } return; } /* v2: Kamera sofort auf den eigenen Helden (B.schnitt lässt ziel in kamera() springen) */
      if (n === "ping") { var z2 = G.z, h2 = z2 && z2.helden[G.ich]; if (!z2 || G.lage !== "spiel") return; var pl = h2.hp > 0 ? R.platzBei(z2, h2) : null; if (pl && !pl.art) { if (R.wunsch(z2, G.ich, pl.i, z2.turmart[A.wahl])) spuele(); } else if (R.ping(z2, G.ich, h2.x + Math.cos(h2.h) * 5, h2.y + Math.sin(h2.h) * 5)) spuele(); return; } /* v2 Coop: T setzt Marke (auch am Boden) oder Bau-Wunsch am Bauplatz */
      var z = G.z, h = z && z.helden[G.ich]; if (!z || G.lage !== "spiel") return; if (n === "karte") { if (h.wahl && R.waehle(z, h, a)) spuele(); return; } if (h.wahl && !G.online()) return; var t = R.platzBei(z, h); if (n === "bau" && t && h.hp > 0) { R.baue(z, t.i, t.art || a, G.ich); spuele(); } if (n === "weg" && t && t.art) { R.verkaufe(z, t.i, G.ich); spuele(); } if (n === "ruf") { R.fruehRuf(z); spuele(); }
    };
    function spuele() { var l = G.z.ev.slice(); G.z.ev.length = 0; if (N.netz && N.netz.aktiv()) l = N.netz.nach(G.z, l, 1); l.forEach(function (e) { ereignis(e, G.z); }); }
    function tasten(z, h) {
      var n = I.nimm(), i; if (h.wahl) { if (n.wl) A.kartenschieb(-1); if (n.wr) A.kartenschieb(1); for (i = 1; i < 4; i++) if (n["n" + i]) return G.tat("karte", i - 1); if (n.e) return G.tat("karte", A.kw); if (!G.online() && (n.l || n.r)) A.kartenschieb(n.l ? -1 : 1); return; }
      if (n.wl) A.schieb(-1); if (n.wr) A.schieb(1); if (A.platz) { if (!A.platz.art) { for (i = 1; i < 6; i++) if (n["n" + i] && z.turmart[i - 1]) { A.wahl = i - 1; G.tat("bau", z.turmart[i - 1]); } if (n.e) G.tat("bau", z.turmart[A.wahl]); } else { if (n.e || n.n1) G.tat("bau", A.platz.art); if (n.x) G.tat("weg"); } } if (n.w) G.tat("ruf"); if (n.pi) G.tat("ping"); if (n.g && N.netz) N.netz.gruss();
    }
    function schritt() {
      var z = G.z, h = z.helden[G.ich], e = { x: 0, y: 0 }; if (G.lage === "spiel") { e = G.fahrer ? G.fahrer(z, h) : I.hol(h); if (!G.fahrer) tasten(z, h); if (h.wahl && !G.online()) { if (G.fahrer) G.tat("karte", 0); return; } }
      B.merke(z); var ein = {}; ein[G.ich] = e; if (N.netz) N.netz.ein(ein, z); var ev = R.schritt(z, ein).slice(); z.ev.length = 0; if (N.netz && N.netz.aktiv()) ev = N.netz.nach(z, ev); ev.forEach(function (x) { ereignis(x, z); }); if (G.lage !== "spiel") return; if (!G.fahrer) hilfe(z, h);
      if (!z.gast && !z.ende) { var q = R.haltzahl(z); if (q > zug) { zug = q; halt = R.halt(z); if (N.P.aktiv() && !N.netz.gast()) { N.P.halte(G.lauf, halt); if (z.t > 5) { A.meldung("Speicherpunkt", "Ab hier kannst du weitermachen", "haken"); ton("halt"); } } } }
    }
    G.bild = function (dt) {
      if (!G.z || /^(laden|leer|pause)$/.test(G.lage)) return false; G.zeit += dt; var z = G.z; if (G.lage === "flug") { if (G.zeit > 5.2) G.los(); B.tick(dt, z, 1); A.tick(dt, null); return true; } if (G.lage === "ergebnis" && N.F && N.F.an) return false;
      var f = 1; if (G.langsam > 0) { G.langsam -= dt; if (!G.online()) f = 0.35; } if (N.netz) f *= N.netz.tempo(); var frost = G.lage === "spiel" && z.helden[G.ich].wahl && !G.online(); G.rest += dt * f; var n = 0; while (G.rest >= DT && n++ < 8) { G.rest -= DT; schritt(); if (G.lage === "laden") return false; } if (n > 7) G.rest = 0;
      if (G.lage === "ende") { endT += dt; if (endT > (root.WachtSchnell ? 0.1 : 3.3)) fertig(); } B.tick(frost ? dt * 0.12 : dt * f, z, frost ? 1 : G.rest / DT); A.tick(dt, z); ton("lauf", { z: z, ich: G.ich, dt: dt, laut: G.lage === "ergebnis" ? 0.3 : 1 }); return true;
    };
    G.weiterfilm = function () { if (G.lage === "flug" && G.zeit > 0.3) G.los(); else if (G.lage === "ende" && endT > 1) endT = 99; };
    G.pause = function () { if (G.lage !== "spiel") return; if (G.online()) { N.menue.zeige("pause", { online: 1 }); I.stelle("menue"); return; } G.lage = "pause"; I.stelle("menue"); ton("pause", true); N.menue.zeige("pause", {}); };
    G.weiter = function () { N.menue.weg(); if (G.lage === "pause") G.lage = "spiel"; I.stelle("spiel"); ton("pause", false); };
    G.nochmal = function (stand) { ton("pause", false); var o = Object.assign({}, G.opt); delete o.stand; if (stand) o.stand = stand; G.starte(G.lauf, o); };
    G.raus = function (danach) { ton("pause", false); G.lage = "laden"; A.zeige(false); I.stelle("menue"); N.menue.weg(); A.vorhang("#a2ee4a", function () { G.z = null; G.lage = "leer"; (danach || N.zurKarte)(); }); };
    return G;
  };
})(window);
