/* Neon Jump · Kampagne: verbindet Ereignisse der Regeln, Bühne und Filme mit den Geräuschen in klang.js und führt die Musik mit der Levelzeit */
(function (root) {
  "use strict";
  var K = root.JumpKern, S = root.JumpKlang, LIED = root.JumpLieder, PI = Math.PI; function klemm(x, a, b) { return x < a ? a : x > b ? b : x; } function zufall(n) { return Math.floor(Math.random() * n); }
  /* so viele Halbtöne liegt die Dur-Tonart jedes Gebiets neben C: melodische Geräusche passen dann zur Musik */
  var TON = { welt1: 0, welt2: 0, welt3: 5, welt4: -5, welt5: 3, welt6: 5, boss: 5, truhe: -5 }, BODEN = { 1: "w", 2: "h", 3: "h", 4: "w", 5: "h", 6: "w" }, T8 = 480 / 112;
  /* Geräusche, die mit der Tonart mitgehen */
  var STIMMT = /^(check|orb|schalter|ziel|befreit|zurueck|koenig|koenigaus|kern\d|sieg|ende|impuls|takt[12]|oeffnen|stern\d|herz|erfolg)$/;
  root.JumpTon = function (B) {
    var T = { eigen: null }, L = null, st = null, lied = "", halb = 0, leiter = [], reihe = 0, reiheT = 0, seit = {}, schrittN = [], kgAlt = 0, pulsT = 0, brummT = 0, tickN = 0, versatz = 0, ruhe = 0, druck = 0, dumpf = 0, uhr = 0, takte = false;
    function pan(x) { var f = B.blickfeld(); return x === undefined ? 0 : klemm((x - f.x) / Math.max(4, f.b), -1, 1) * 0.6; }
    /* ausserhalb des Bildes leiser */
    function nah(x, y) { if (x === undefined) return 1; var f = B.blickfeld(), a = Math.max(0, Math.abs(x - f.x) - f.b) / f.b, b = y === undefined ? 0 : Math.max(0, Math.abs(y - f.y) - f.h) / f.h; return klemm(1 - Math.max(a, b) * 1.4, 0, 1); }
    function spiel(n, v, x, y, o) { v = (v === undefined ? 1 : v) * nah(x, y); if (v < 0.03) return null; o = o || {}; o.laut = v; o.pan = pan(x); if (o.halb === undefined && STIMMT.test(n)) o.halb = halb; return S.spiel(n, o); }
    function art(i) { var a = B.akt && B.akt[i]; return a ? a.art : i % 4; }
    /* Ausruf einer Figur, höchstens alle paar Sekunden */
    function ruf(n, i, w, v, x) { if (Math.random() > w) return; var k = "r" + i; if (uhr < (seit[k] || 0)) return; seit[k] = uhr + 1.6; S.ruf(n, art(i), pan(x), v === undefined ? 0.8 : v); }
    function stufe(n) { var k = leiter.length || 5, m = 72 + ((leiter[0] || 0) + 6) % 12 - 6, o = Math.floor(n / k), s = ((leiter[n % k] || 0) - (leiter[0] || 0) + 12) % 12; return m + s + 12 * o; }

    function stueck(lv) { var w = lv.def ? lv.def.welt : 1; return lv.tanz ? "konzert" + w : lv.boss ? "boss" : lv.frist ? "truhe" : "welt" + w; }
    /* neues Level: Lied, Tonart, Zustand. Musik beginnt mit der Levelzeit 0 */
    T.level = function (lv, zustand) {
      L = lv; st = zustand; lied = stueck(lv); var welt = L.def ? L.def.welt : 1, q = /^konzert/.test(lied) ? "welt" + welt : lied; halb = TON[q] || 0; if (halb > 6) halb -= 12; leiter = LIED && LIED[q] && LIED[q].leiter || [0, 2, 4, 7, 9]; T.lied = lied; T.welt = welt; T.boden = BODEN[welt]; reihe = 0; reiheT = 0; schrittN = []; kgAlt = 0; pulsT = 0; brummT = 4; tickN = 0; ruhe = 0; druck = 0; dumpf = 0; seit = {}; T.stumm = false; takte = !!L.tanz || L.p.some(function (p) { return p.takt !== undefined; });
    };
    /* vor dem Lauf: Musik holen, damit sie sofort da ist */
    T.vorladen = function (lv) { S.vorladen(stueck(lv)); };
    /* der Lauf beginnt. Läuft das Lied schon (aus dem Film), bleibt es und die Levelzeit wird darauf gelegt */
    T.los = function (z) {
      st = z || st; versatz = 0; var p = S.laeuft === lied && !L.tanz ? S.musikzeit() : null;
      if (p !== null) versatz = Math.round((p - st.t) / T8) * T8; else { S.antrieb(L.boss || L.frist || L.tanz ? 1 : 0.12, 0.02); S.musik(lied, { ab: function () { return st.t; }, blende: 0.12, neu: 1 }); }
      if (L.boss) S.antrieb(1, 0.1); S.umwelt(L.boss ? 0 : T.welt); S.dumpf(0);
    };
    /* in der Pause läuft die Musik gedämpft weiter; danach wird die Levelzeit neu darauf gelegt (mit Taktplatten auf den nächsten Doppeltakt) */
    T.pause = function (an) { S.dumpf(an ? true : 0); if (an) S.stillSchleifen(); else if (L && st && !L.tanz && S.laeuft === lied) { var p = S.musikzeit(); if (p !== null) versatz = takte ? Math.round((p - st.t) / T8) * T8 : p - st.t; } };
    /* bleibt die Levelzeit stehen (Trefferpause, Zeitlupe), spielt die Musik weiter */
    T.schub = function (d) { if (!takte) versatz += d; };
    /* Einzähler nach der Pause: die Musik beginnt schon vor der Stelle */
    T.vor = function (t) { S.dumpf(0); if (t > 0.05 && S.laeuft === lied) S.gleich(t); };
    T.aus = function () { S.stillSchleifen(); S.dumpf(0); T.stumm = true; };

    /* ---------- Ereignisse der Regeln ---------- */
    T.ereignis = function (e, z) {
      st = z || st; var i = e.i || 0, x = e.x, y = e.y, fremd = T.eigen !== null && T.eigen !== undefined && e.i !== undefined && e.i !== T.eigen, v = fremd ? 0.5 : 1, h = st && st.h[i], k;
      switch (e.k) {
        case "sprung": spiel("sprung" + zufall(3), 0.75 * v, x, y); break;
        case "doppel": spiel("doppel" + zufall(3), 0.8 * v, x, y); ruf("hepp", i, 0.14, 0.55, x); break;
        case "wand": spiel("wand", 0.8 * v, x, y); break;
        case "dash": spiel("dash", 0.85 * v, x, y); break;
        case "segel": spiel("segel", 0.7 * v, x, y); break;
        case "trick": spiel(e.n > 2 ? "takt2" : "takt1", 0.77 * v, x, y); break;
        case "land": k = klemm(-e.v / 27, 0, 1); if (k > 0.9) spiel("landhart", 0.8 * v, x, y); else spiel("land" + bodenArt(h), (0.35 + 0.65 * k) * v, x, y); break;
        case "feder": spiel("feder", v, x, y); ruf("juhu", i, 0.35, 0.7, x); break;
        case "wackelt": spiel("wackelt", 0.8, x, y); break;
        case "bricht": spiel("bricht", 0.75, L.p[e.o].x, L.p[e.o].y); break;
        case "schiene": spiel("schiene", 0.9 * v, x, y); break;
        case "ab": spiel("ab", 0.9 * v, x, y); break;
        case "ende": spiel("ende", v, x, y); ruf("juhu", i, 0.45, 0.75, x); break;
        case "impuls": spiel("impuls", v, x, y); ruf("juhu", i, 0.7, 0.8, x); break;
        case "boss": spiel("boss", 1); spiel("bruell" + T.welt, 0.55); break;
        case "bosstreffer": spiel("bosstreffer", 1); spiel("bruell" + T.welt, 0.7, undefined, undefined, { tempo: 1.12, spaeter: 0.12 }); break;
        case "bosstot": spiel("bosstot", 1); spiel("bruell" + T.welt, 0.8, undefined, undefined, { tempo: 0.8, spaeter: 0.15 }); S.schleife("rumoren", 0); S.musik("", { blende: 1.6 }); break;
        case "gegner": spiel(e.w === "hopp" ? "gegner0" : e.w === "dash" ? "gegner1" : "gegner2", 0.95 * v, x, y); break;
        case "gegnerda": var o = L.g[e.o], g = K.gegner(o, st.t); spiel("gegnerda", 0.7, g[0], g[1]); break;
        case "glas": spiel("glas", v, x, y); break;
        case "luke": spiel("luke", v, x, y); break;
        case "runter": spiel("runter", 0.8 * v, x, y); break;
        case "stampf": spiel("stampf", 0.95 * v, x, y); break;
        case "zusammen": spiel("zusammen", 1, x, y); ruf("juhu", i, 1, 0.9, x); break;
        case "seil": spiel("seil", 0.9 * v, x, y); break;
        case "los": spiel("los", 0.9 * v, x, y); ruf("juhu", i, 0.3, 0.7, x); break;
        case "muenze": funke(e, x, v); break;
        case "koenig": spiel("koenig", 1, x, y); ruf("wow", i, 0.8, 0.8, x); break;
        case "kern": spiel("kern" + Math.min(3, e.n || 1), 1, x, y); break;
        case "orb": spiel("orb", 0.9 * v, x, y); break;
        case "schalter": spiel("schalter", 1, x, y); spiel("oeffnen", 0.8, x, y, { spaeter: 0.18 }); break;
        case "check": spiel("check", 1, x, y); ruf("ja", i, 0.5, 0.7, x); break;
        case "ziel": spiel("ziel", 0.9 * v, x, y); break;
        case "sieg": spiel("sieg", 1); break;
        case "warnung": spiel("warnung", 0.9, x, y); break;
        case "einschlag": spiel("einschlag" + T.welt, 0.9, x, y); break;
        case "tod": spiel("tod", 0.9 * v, klemm(x, B.blickfeld().x - 9, B.blickfeld().x + 9)); ruf(e.w === "tief" ? "aah" : e.w === "schatten" ? "oje" : "uff", i, 0.75, 0.7, x); break;
        case "blase": spiel("blase", 0.9 * v, x, y); break;
        case "befreit": spiel("befreit", v, x, y); ruf("hihi", i, 0.5, 0.7, x); break;
        case "zurueck": spiel("zurueck", 0.8 * v, x, y); break;
        case "hopp": spiel("hopp", 0.95, x, y); ruf("hihi", e.o === undefined ? 1 - i : e.o, 0.5, 0.7, x); break;
        case "takt": spiel("takt" + e.g, e.g === 2 ? 0.8 : 0.6, x, y, { dicht: 0.02 }); break;
        case "daneben": spiel("daneben", 0.5 * v, x, y); break;
        case "zeit": S.gleich(e.t); break;
        case "entwischt": spiel("entwischt", 1); break;
      }
    };
    function bodenArt(h) { if (!h || !(h.auf >= 0) || !L.p[h.auf]) return T.boden; var p = L.p[h.auf]; return p.boden || p.rand || p.mauer ? T.boden : "m"; }
    function funke(e, x, v) {
      var nt = L.m[e.o] && L.m[e.o][2]; if (nt) { S.funke(nt, 0, pan(x), 0.55 * v); return; }
      if (uhr > reiheT) reihe = 0; reiheT = uhr + 0.9; var n = Math.min(reihe, 14); S.funke(stufe(n), e.w === 2, pan(x), 0.9 * v); reihe++;
    }
    T.reihe = function () { return uhr > reiheT ? 0 : reihe; };

    /* ---------- je Bild ---------- */
    T.tick = function (dt, z, zeit) {
      uhr += dt; if (!L || !z || T.stumm) return; st = z; var i, h, d, sch = 0, sx = 0, wi = 0, glanz = st.kg > 0 ? 1 : 0, bewegt = 0, kammer = 0;
      for (i = 0; i < st.h.length; i++) {
        h = st.h[i]; d = B.akt[i]; if (!d || h.tot > 0 || h.blase || h.fort || h.ziel) continue; var eig = T.eigen === null || T.eigen === undefined || T.eigen === i; if (Math.abs(h.vx) > 2) bewegt = 1;
        if (h.r >= 0) { sch = Math.max(sch, eig ? 0.55 : 0.25); sx = h.x; } else if (h.gl) wi = Math.max(wi, eig ? 0.7 : 0.3); else if (h.vy < -14 && eig) wi = Math.max(wi, klemm((-h.vy - 14) / 14, 0, 0.6));
        /* Schritte aus der Laufphase der Figur: ein halber Umlauf ist ein Fuss */
        if (h.gr && Math.abs(h.vx) > 1.5 && h.r < 0) { var n = Math.floor(d.ph / PI); if (schrittN[i] !== n) { schrittN[i] = n; var vs = (eig ? 0.75 : 0.35) * nah(h.x, h.y); if (vs > 0.05) S.schritt(bodenArt(h), pan(h.x), vs); } }
        if (eig && L.v.some(function (o) { return h.x > o.x && h.x < o.x + o.w && h.y < o.y + 0.5 && h.y > o.y - o.h; })) kammer = 1;
      }
      S.schleife("schleif", sch, 0.92 + 0.12 * Math.sin(uhr * 2.1), pan(sx)); S.schleife("wind", wi, 0.9 + 0.3 * wi); S.schleife("koenigsglanz", glanz * 0.6, 1); if (kgAlt > 0 && !(st.kg > 0)) spiel("koenigaus", 0.8); kgAlt = st.kg;
      var b = st.boss, c = B.chef; if (b && b.an && !b.tot) { var na = c ? c.nah || 0 : 0; S.schleife("rumoren", 0.35 + 0.65 * na, 0.9 + 0.25 * na); pulsT -= dt; if (na > 0.3 && pulsT <= 0) { pulsT = 1.05 - 0.62 * na; spiel("puls", 0.45 + 0.55 * na); } brummT -= dt; if (brummT <= 0) { brummT = 5 + Math.random() * 5; if (c) c.schreien(0.8); spiel("bruell" + T.welt, 0.28 + 0.2 * na, undefined, undefined, { tempo: 0.94 + Math.random() * 0.16 }); } } else S.schleife("rumoren", 0);
      if (L.frist && !st.won && !st.zu) { var rest = L.frist - st.geh, tn = rest < 10 ? Math.ceil(rest * (rest < 5 ? 2 : 1)) : 0; if (tn && tn !== tickN) { tickN = tn; spiel(tn % 2 ? "tick" : "tack", rest < 5 ? 1 : 0.7); } }
      /* Antrieb der Musik: ruhig beim Stehen und in Geheimkammern, voll im Lauf */
      if (!L.tanz) { if (bewegt) ruhe = 0; else ruhe += dt; var soll = L.boss || L.frist ? 1 : kammer ? 0.1 : st.won ? 1 : glanz ? 1 : ruhe > 5 ? 0.2 : zeit !== undefined && zeit < 1.1 || !bewegt && druck < 0.2 ? druck : 0.95; if (soll !== druck) { druck = soll; S.antrieb(soll, soll > 0.5 ? 0.25 : 0.7); } }
      var ich = st.h[T.eigen || 0], dz = !st.won && (st.h.every(function (h) { return h.tot > 0 || h.blase || h.fort; }) || T.eigen !== null && T.eigen !== undefined && ich && (ich.tot > 0 || ich.blase)) ? 0.45 : kammer ? 0.25 : 0; if (dz !== dumpf) { dumpf = dz; S.dumpf(dz); }
      if (S.laeuft === lied && !st.won && !(b && b.tot)) S.gleich(st.t + versatz);
    };
    /* Schlag für die Lichter der Bühne: folgt der hörbaren Musik, sonst der Levelzeit */
    T.schlag = function () { var p = S.laeuft ? S.musikzeit() : null, bpm = { karte: 132, vorspann: 84, dunkel: 60, sieg: 126, ende: 80, tunnel: 120 }[S.laeuft] || (/^konzert/.test(S.laeuft || "") ? 128 : 112); return p === null || p < 0 ? null : p * bpm / 60; };

    /* ---------- Filme und Gesten ---------- */
    var PLATZ = { P: 0, L: 1, M: 2, Z: 3 };
    var FILM = { sprung: function (v) { S.spiel("sprung" + zufall(3), { laut: v }); }, funke: function (v, a) { S.funke(stufe(a || 0), 0, 0, v); }, fang: function (v, a) { S.spiel("fang", { laut: v, halb: Math.round((a || 0) * 10), streu: 0 }); }, wusch: function (v, a) { S.spiel("wusch", { laut: v, tempo: 0.85 + 0.4 * (a || 0), pan: (a || 0) - 0.5 }); }, los: function (v) { S.spiel("startruf", { laut: v }); }, truhe: function (v) { S.spiel("truhe", { laut: v, dicht: 0.2 }); } };
    T.film = function (n, v, a) {
      if (n.indexOf("silbe") === 0) { var w = n.slice(5); S.silbe(PLATZ[w] === undefined ? w : art(PLATZ[w]), a, (v || 0.5) * 1.5); return; }
      if (FILM[n]) FILM[n](v === undefined ? 1 : v, a); else S.spiel(n, { laut: v === undefined ? 1 : v, halb: STIMMT.test(n) ? halb : 0 });
    };
    /* Musik in Filmen: s Überblendung, v Antrieb, ab Startstelle */
    T.filmmusik = function (n, s, v, ab) { if (n) S.antrieb(v === undefined ? 1 : v, 0.02); S.musik(n, { blende: s === undefined ? 0.6 : s, neu: 1, ab: ab }); if (n) S.umwelt(0); };
    /* Geräusche, die die Bühne selbst auslöst: Gesten, Raketen */
    B.ton = function (n, v) { if (n === "rakete") return void S.spiel("rakete", { laut: 0.4, pan: Math.random() - 0.5, dicht: 0.3 }); S.spiel(n, { laut: v === undefined ? 0.8 : v }); };
    return T;
  };
  /* Namen, die nicht wörtlich im Klangplan stehen */
  root.JumpTon.NAMEN = { sprung: 1, funke: 1 };
})(window);
