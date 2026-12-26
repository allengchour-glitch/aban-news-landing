/* Neon Jump · Kampagne: Profile, Speicherpunkte, Koop-Spielstände, Missionen, Erfolge, Ränge und Garderobe.
   Ohne Browser prüfbar: der Speicher wird übergeben (localStorage oder eine Attrappe). */
(function (root, f) { if (typeof module === "object" && module.exports) module.exports = f(require("./level.js"), require("./laeufe.js")); else root.JumpProfil = f(root.JumpLevel, root.JumpLaeufe); })(typeof window === "object" ? window : globalThis, function (D, W) {
  "use strict";
  var KEY = "neonjump_kampagne_v1", MAX = 6, IDS = D.LEVEL.map(function (l) { return l.id; }), DEF = {}; D.LEVEL.forEach(function (l) { DEF[l.id] = l; });
  /* Garderobe: Preis in Funken, oder womit man es sich verdient */
  var ANZUG = { funke: 0, zucker: 300, wald: 700, frost: 1300, nacht: 2200, gold: "alle 126 Glimmer" }, SPUR = { licht: 0, regenbogen: 400, sterne: 700, blueten: 1000, frost: 1400, feuer: 1800, helix: 2400, noten: "drei Musiklevel mit drei Sternen" };
  var RANG = [[0, "Funkenkind"], [4, "Schienenläufer"], [10, "Lichtsucher"], [18, "Taktspringer"], [28, "Glimmerfreund"], [40, "Dächerflitzer"], [54, "Sturmsegler"], [70, "Nachtläufer"], [88, "Lichtbringer"], [106, "Morgenbote"], [126, "Neonlegende"]];

  /* ---------- Spielstand ---------- */
  function kennung() { return Date.now().toString(36) + Math.floor(Math.random() * 1296).toString(36); }
  function stand(name, art) { return { id: kennung(), name: name || "Spieler", art: art || 0, satz: ["funke", "funke", "funke", "funke"], spur: ["licht", "licht", "licht", "licht"], funken: 0, lv: {}, halt: null, weit: "1-1", hat: {}, erf: {}, film: {}, tag: { d: "", serie: 0, zeit: {} }, jagd: 0, bau: [], z: {}, zeit: 0, neu: Date.now(), zuletzt: Date.now() }; }
  function gruppe(namen, art) { return { id: kennung(), coop: 1, namen: namen, art: art, lv: {}, halt: null, weit: "1-1", film: {}, z: {}, zeit: 0, neu: Date.now(), zuletzt: Date.now() }; }
  function zahl(x, a, b, v) { x = +x; return isFinite(x) ? Math.max(a, Math.min(b, x)) : v; } function text(x, n, v) { return typeof x === "string" && x.trim() ? x.replace(/[\u0000-\u001f<>]/g, "").trim().slice(0, n) : v; } function objekt(x) { return x && typeof x === "object" && !Array.isArray(x) ? x : {}; }
  function menge(x, p) { var r = {}; x = objekt(x); Object.keys(x).slice(0, 400).forEach(function (k) { if (x[k] && (!p || p(k))) r[k] = x[k] === true ? 1 : zahl(x[k], 1, 1e15, 1); }); return r; }
  /* liest jeden Stand so, dass auch ein beschädigter oder fremder Text nichts kaputt macht */
  function halt(x) {
    if (!x || typeof x !== "object" || !DEF[x.id]) return null; function liste(l) { return Array.isArray(l) ? l.filter(function (n) { return n >= 0 && n < 2000 && n === Math.floor(n); }).slice(0, 600) : []; }
    return { id: x.id, ck: Array.isArray(x.ck) ? [zahl(x.ck[0], 0, 5000, 4), zahl(x.ck[1], -500, 500, 0)] : [4, 0], ckn: zahl(x.ckn, -1, 9, -1), t: zahl(x.t, 0, 9999, 0), geh: zahl(x.geh, 0, 9999, 0), p: zahl(x.p, 0, 9999, 0), tode: zahl(x.tode, 0, 999, 0), kern: liste(x.kern).slice(0, 3), muenz: liste(x.muenz), weg: liste(x.weg), tor: liste(x.tor), impuls: liste(x.impuls), koen: liste(x.koen), hp: zahl(x.hp, 0, 9, 9), fluss: zahl(x.fluss, 0, 999, 0), takt: zahl(x.takt, 0, 999, 0), zahl: zahl(x.zahl, 1, 4, 1) };
  }
  function level(x) { var r = {}; x = objekt(x); IDS.forEach(function (k) { var o = x[k]; if (!o || typeof o !== "object") return; r[k] = { s: zahl(o.s, 0, 7, 0) | 0, g: zahl(o.g, 0, 7, 0) | 0, z: zahl(o.z, 0, 9999, 0), f: zahl(o.f, 0, 100, 0), c: zahl(o.c, 0, 9999, 0), n: zahl(o.n, 0, 99999, 0) }; if (typeof o.w === "string" && o.w.length < 4000) r[k].w = o.w; }); return r; }
  function lies(x) {
    x = objekt(x); var s = stand(text(x.name, 14, "Spieler"), zahl(x.art, 0, 3, 0) | 0), i; s.id = text(x.id, 20, s.id); if (Array.isArray(x.satz)) for (i = 0; i < 4; i++) if (ANZUG[x.satz[i]] !== undefined) s.satz[i] = x.satz[i]; if (Array.isArray(x.spur)) for (i = 0; i < 4; i++) if (SPUR[x.spur[i]] !== undefined) s.spur[i] = x.spur[i];
    s.funken = zahl(x.funken, 0, 1e7, 0) | 0; s.lv = level(x.lv); s.halt = halt(x.halt); s.weit = DEF[x.weit] ? x.weit : "1-1"; s.hat = menge(x.hat, function (k) { return /^(satz|spur):[a-z]+$/.test(k); }); s.erf = menge(x.erf, function (k) { return ERF[k]; }); s.film = menge(x.film, function (k) { return /^[a-z0-9-]{2,14}$/.test(k); });
    var t = objekt(x.tag), z = objekt(t.zeit); s.tag = { d: text(t.d, 10, ""), serie: zahl(t.serie, 0, 9999, 0) | 0, zeit: {} }; Object.keys(z).sort().slice(-14).forEach(function (k) { if (/^\d{4}-\d\d-\d\d$/.test(k)) s.tag.zeit[k] = zahl(z[k], 0, 9999, 0); }); s.jagd = zahl(x.jagd, 0, 1e6, 0); if (Array.isArray(x.bau)) s.bau = x.bau.slice(0, 12).filter(function (b) { return b && D.gueltig(b.plan); }).map(function (b) { return { name: text(b.name, 20, "Strecke"), plan: b.plan, welt: zahl(b.welt, 1, 6, 1) | 0, z: zahl(b.z, 0, 9999, 0) }; });
    z = objekt(x.z); Object.keys(z).slice(0, 60).forEach(function (k) { if (/^[a-z0-9]{2,14}$/i.test(k)) s.z[k] = zahl(z[k], 0, 1e9, 0); }); s.zeit = zahl(x.zeit, 0, 1e9, 0); s.neu = zahl(x.neu, 0, 1e14, s.neu); s.zuletzt = zahl(x.zuletzt, 0, 1e14, 0); return s;
  }
  function liesGruppe(x) { x = objekt(x); var n = Array.isArray(x.namen) ? x.namen.slice(0, 4).map(function (a, i) { return text(a, 14, "Spieler " + (i + 1)); }) : []; while (n.length < 2) n.push("Spieler " + (n.length + 1)); var g = gruppe(n, n.map(function (_, i) { return zahl(x.art && x.art[i], 0, 3, i) | 0; })), s = lies(x); g.id = text(x.id, 20, g.id); ["lv", "halt", "weit", "film", "z", "zeit", "neu", "zuletzt"].forEach(function (k) { g[k] = s[k]; }); if (x.netz) g.netz = 1; return g; }
  var EINST = { musik: 0.8, effekte: 0.9, stimmen: 0.8, stufe: -1, ruhig: 0, links: 0, beben: 1, filme: 1, geist: 1, wild: 0 };

  function Profil(sp) {
    var P = { G: null, neuDabei: false, voll: false };
    function hol(k) { try { return sp && sp.getItem(k); } catch (e) { return null; } }
    function baue(x) { x = objekt(x); var g = { v: 1, aktiv: "", p: {}, koop: {}, einst: {} }, k; Object.keys(objekt(x.p)).slice(0, MAX).forEach(function (i) { var s = lies(x.p[i]); g.p[s.id] = s; }); Object.keys(objekt(x.koop)).slice(0, 12).forEach(function (i) { var s = liesGruppe(x.koop[i]); g.koop[s.id] = s; }); for (k in EINST) g.einst[k] = zahl(objekt(x.einst)[k], -1, 2, EINST[k]); g.aktiv = g.p[x.aktiv] ? x.aktiv : Object.keys(g.p)[0] || ""; return g; }
    P.lade = function () { var a = null; [KEY, KEY + "_b"].some(function (k) { try { var t = hol(k); if (!t) return false; a = JSON.parse(t); return !!(a && a.p); } catch (e) { a = null; return false; } }); P.G = baue(a); P.neuDabei = !P.G.aktiv; return P; };
    P.sichere = function () { if (!P.G || !sp) return false; P.G.sterne = P.aktiv() ? sterne(P.aktiv()) : 0; try { var t = JSON.stringify(P.G), alt = hol(KEY); if (alt && alt !== t && !P.b) { sp.setItem(KEY + "_b", alt); P.b = 1; } sp.setItem(KEY, t); P.voll = false; return true; } catch (e) { P.voll = true; return false; } };
    P.aktiv = function () { return P.G.p[P.G.aktiv] || null; }; P.liste = function () { return Object.keys(P.G.p).map(function (k) { return P.G.p[k]; }).sort(function (a, b) { return b.zuletzt - a.zuletzt; }); };
    P.platz = function () { return P.liste().length < MAX; };
    P.neu = function (name, art) { if (!P.platz()) return null; var s = stand(text(name, 14, "Spieler " + (P.liste().length + 1)), zahl(art, 0, 3, 0) | 0); P.G.p[s.id] = s; P.G.aktiv = s.id; P.neuDabei = false; P.sichere(); return s; };
    P.waehle = function (id) { if (!P.G.p[id]) return null; P.G.aktiv = id; P.G.p[id].zuletzt = Date.now(); P.sichere(); return P.G.p[id]; };
    P.nenne = function (id, name) { var s = P.G.p[id] || P.G.koop[id]; if (s && !s.coop) s.name = text(name, 14, s.name); P.sichere(); }; P.loesche = function (id) { delete P.G.p[id]; delete P.G.koop[id]; if (P.G.aktiv === id) P.G.aktiv = Object.keys(P.G.p)[0] || ""; P.neuDabei = !P.G.aktiv; P.sichere(); };
    P.gruppen = function () { return Object.keys(P.G.koop).map(function (k) { return P.G.koop[k]; }).sort(function (a, b) { return b.zuletzt - a.zuletzt; }); };
    /* Koop-Spielstand: dieselbe Gruppe findet ihren Stand wieder, online über die Kennung des Gastgebers */
    P.gruppe = function (namen, art, id) { var g = id && P.G.koop[id]; if (!g) { g = gruppe(namen.slice(0, 4), art.slice(0, 4)); if (id) g.id = id; P.G.koop[g.id] = g; var l = P.gruppen(); while (l.length > 12) delete P.G.koop[l.pop().id]; } g.namen = namen.slice(0, 4); g.art = art.slice(0, 4); g.zuletzt = Date.now(); P.sichere(); return g; };
    /* Sicherungscode für ein anderes Gerät */
    P.code = function (s) { var o = JSON.parse(JSON.stringify(s)); Object.keys(o.lv || {}).forEach(function (k) { delete o.lv[k].w; }); return "NJ1." + b64(JSON.stringify(o)); };
    P.ausCode = function (c) { try { c = String(c).replace(/\s+/g, ""); if (c.indexOf("NJ1.") !== 0) return null; var o = JSON.parse(ausb64(c.slice(4))); if (!o || typeof o !== "object") return null; if (o.coop) { var g = liesGruppe(o); P.G.koop[g.id] = g; P.sichere(); return g; } var s = lies(o); if (!P.G.p[s.id] && !P.platz()) return "voll"; P.G.p[s.id] = s; P.G.aktiv = s.id; P.neuDabei = false; P.sichere(); return s; } catch (e) { return null; } };
    return P;
  }
  function b64(t) { t = unescape(encodeURIComponent(t)); return typeof btoa === "function" ? btoa(t) : Buffer.from(t, "latin1").toString("base64"); } function ausb64(t) { t = typeof atob === "function" ? atob(t) : Buffer.from(t, "base64").toString("latin1"); return decodeURIComponent(escape(t)); }

  /* ---------- Fortschritt ---------- */
  function bits(n) { return (n & 1) + (n >> 1 & 1) + (n >> 2 & 1); }
  function sterne(s, w) { var n = 0; for (var k in s.lv) if (!w || k[0] === String(w)) n += bits(s.lv[k].s); return n; } function glimmer(s, w) { var n = 0; for (var k in s.lv) if (!w || k[0] === String(w)) n += bits(s.lv[k].g); return n; } function fertig(s, id) { return !!(s.lv[id] && s.lv[id].s & 1); }
  var TRUHE = 8; /* so viele Glimmer eines Gebiets öffnen die Truhenjagd */
  function offen(s, id) { var w = +id[0], n = +id[2]; if (n === 1) return w === 1 || fertig(s, (w - 1) + "-5"); if (n < 6) return fertig(s, w + "-" + (n - 1)); if (n === 6) return fertig(s, w + "-5"); return fertig(s, w + "-5") && glimmer(s, w) >= TRUHE; }
  function grund(s, id) { var w = +id[0], n = +id[2]; if (offen(s, id)) return ""; if (n === 1) return "Besiege zuerst: " + D.WELT[w - 2].boss; if (n < 6) return "Schaffe zuerst " + w + "-" + (n - 1); if (!fertig(s, w + "-5")) return "Besiege zuerst: " + D.WELT[w - 1].boss; return "Befreie hier noch " + (TRUHE - glimmer(s, w)) + " Glimmer"; }
  /* was als Nächstes dran ist: zuerst die Geschichte, dann die Zugaben, dann fehlende Sterne */
  function naechstes(s) { var i, k; for (i = 1; i < 7; i++) for (k = 1; k < 6; k++) if (!fertig(s, i + "-" + k)) return offen(s, i + "-" + k) ? i + "-" + k : null; for (i = 1; i < 7; i++) for (k = 6; k < 8; k++) if (offen(s, i + "-" + k) && !fertig(s, i + "-" + k)) return i + "-" + k; for (i = 0; i < IDS.length; i++) if (offen(s, IDS[i]) && bits((s.lv[IDS[i]] || { s: 0 }).s) < 3) return IDS[i]; return "6-5"; }
  function danach(s, id) { var w = +id[0], n = +id[2], k = n < 5 ? w + "-" + (n + 1) : n === 5 ? w < 6 ? (w + 1) + "-1" : "6-6" : n === 6 && offen(s, w + "-7") ? w + "-7" : null; return k && offen(s, k) ? k : null; }

  /* ---------- Missionen: drei Sterne je Level ---------- */
  function dritte(def) {
    if (def.tanz) return { k: "takt", w: 90, t: "90 % der Schritte im Takt" }; if (def.truhe) return { k: "rest", w: 5, t: "Truhe mit 5 Sekunden Vorsprung" }; if (def.boss) return { k: "sturz", w: 1, t: "Höchstens ein Sturz" };
    var n = +def.id[2]; if (n === 2) return { k: "sturz", w: 0, t: "Ohne Sturz ins Ziel" }; if (n === 3) return { k: "funken", w: 85, t: "85 % der Funken" }; var z = W.zeit[def.id] || 60; return { k: "zeit", w: z, t: "In " + z + " Sekunden ins Ziel" };
  }
  function missionen(def) { return [def.truhe ? "Fang die Truhe" : def.boss ? "Besiege: " + D.WELT[def.welt - 1].boss : def.tanz ? "Spiel das Lied zu Ende" : "Erreiche das Lichttor", "Befreie alle 3 Glimmer", dritte(def).t]; }
  /* e: {zeit, sturz, funken 0..100, takt 0..100, rest, kern Bits, da: Ziel erreicht} */
  function erfuellt(def, e) { var m = dritte(def), b = e.da ? 1 : 0; if (!b) return 0; if (e.kern === 7) b |= 2; if (m.k === "zeit" ? e.zeit <= m.w : m.k === "sturz" ? e.sturz <= m.w : m.k === "funken" ? e.funken >= m.w : m.k === "takt" ? e.takt >= m.w : e.rest >= m.w) b |= 4; return b; }

  function rang(n) { var i = 0; while (i + 1 < RANG.length && n >= RANG[i + 1][0]) i++; return { nr: i, name: RANG[i][1], ab: RANG[i][0], bis: RANG[i + 1] ? RANG[i + 1][0] : null }; }
  /* trägt ein Ergebnis ein und sagt, was neu ist */
  function werte(s, def, e) {
    var alt = s.lv[def.id] || { s: 0, g: 0, z: 0, f: 0, c: 0, n: 0 }, b = erfuellt(def, e), r0 = rang(sterne(s)), n = { s: alt.s | b, g: alt.g | e.kern, z: b && (!alt.z || e.zeit < alt.z) ? Math.round(e.zeit * 100) / 100 : alt.z, f: Math.max(alt.f, Math.round(e.funken)), c: Math.max(alt.c, e.fluss || 0), n: alt.n + 1 }, best = !!alt.z && n.z < alt.z; if (e.weg && b && (best || !alt.z)) n.w = e.weg; else if (alt.w) n.w = alt.w;
    s.lv[def.id] = n; s.halt = null; var nx = danach(s, def.id); if (nx) s.weit = nx; else s.weit = def.id; var stern = bits(n.s) - bits(alt.s), lohn = Math.round(e.punkte || 0) + (e.fluss || 0) + stern * 25; if (s.funken !== undefined) s.funken += lohn; var r1 = rang(sterne(s)), i; for (i = r0.nr + 1; i <= r1.nr; i++) { if (s.funken !== undefined) s.funken += i * 50; }
    return { b: b, alt: alt.s, neu: b & ~alt.s, best: best, erst: !(alt.s & 1) && !!(b & 1), lohn: lohn, rang: r1, auf: r1.nr > r0.nr ? r1 : null, geschenk: r1.nr > r0.nr ? r1.nr * 50 : 0, sterne: sterne(s) };
  }
  /* zwei Stände derselben Gruppe zusammenlegen: von jedem Level das Beste, der weitere Weg, alle gesehenen Filme */
  function mische(a, b) {
    var m = { lv: {}, film: {}, z: {} }, i; IDS.forEach(function (k) { var x = a.lv[k], y = b.lv[k]; if (!x || !y) { if (x || y) m.lv[k] = x || y; return; } var n = m.lv[k] = { s: x.s | y.s, g: x.g | y.g, z: x.z && y.z ? Math.min(x.z, y.z) : x.z || y.z, f: Math.max(x.f, y.f), c: Math.max(x.c, y.c), n: Math.max(x.n, y.n) }, w = !x.w ? y : !y.w ? x : x.z <= y.z ? x : y; if (w.w) n.w = w.w; });
    [a, b].forEach(function (s) { for (i in s.film) m.film[i] = 1; for (i in s.z) m.z[i] = Math.max(m.z[i] || 0, s.z[i]); }); var neu = (b.zuletzt || 0) > (a.zuletzt || 0) ? b : a; m.halt = neu.halt || null; m.weit = IDS.indexOf(a.weit) >= IDS.indexOf(b.weit) ? a.weit : b.weit; if (!offen(m, m.weit)) m.weit = naechstes(m) || "1-1"; return m;
  }
  /* ein Ergebnis zählt auch für das eigene Profil, wenn in der Gruppe gespielt wurde */
  function zaehle(s, k, n) { s.z[k] = (s.z[k] || 0) + (n || 1); } function hoechst(s, k, n) { if ((s.z[k] || 0) < n) s.z[k] = n; }

  /* ---------- Erfolge: [Kennung, Name, Text, Funken, Prüfung] ---------- */
  function besiegt(w) { return function (s) { return fertig(s, w + "-5"); }; } function z(k, n) { return function (s) { return (s.z[k] || 0) >= n; }; }
  function musikdrei(s) { var n = 0; for (var w = 1; w < 7; w++) if (s.lv[w + "-6"] && s.lv[w + "-6"].s === 7) n++; return n; } function truhen(s) { var n = 0; for (var w = 1; w < 7; w++) if (fertig(s, w + "-7")) n++; return n; }
  var ERFOLGE = [
    ["erstes", "Das erste Licht", "Schaffe das erste Level.", 50, function (s) { return fertig(s, "1-1"); }],
    ["flut", "Ebbe", "Schlage die Flutwelle zurück.", 100, besiegt(1)], ["bagger", "Feierabend", "Schicke den Abrissbagger in Rente.", 150, besiegt(2)], ["wurm", "Bergruhe", "Bringe den Steinwurm zum Schlafen.", 200, besiegt(3)], ["donner", "Schönwetter", "Vertreibe das Gewitter.", 250, besiegt(4)], ["nacht", "Es wird Morgen", "Besiege die Nacht.", 400, besiegt(5)], ["freund", "Zu dritt", "Erreiche den letzten Schatten.", 500, besiegt(6)],
    ["glimmer10", "Kleines Leuchten", "Befreie 10 Glimmer.", 100, function (s) { return glimmer(s) >= 10; }], ["glimmer50", "Laternenumzug", "Befreie 50 Glimmer.", 300, function (s) { return glimmer(s) >= 50; }], ["glimmer126", "Alle zu Hause", "Befreie alle 126 Glimmer.", 1000, function (s) { return glimmer(s) >= 126; }],
    ["sterne60", "Halber Himmel", "Sammle 60 Sterne.", 300, function (s) { return sterne(s) >= 60; }], ["sterne126", "Ganzer Himmel", "Sammle alle 126 Sterne.", 1500, function (s) { return sterne(s) >= 126; }],
    ["samt", "Auf Samtpfoten", "Schaffe zehnmal ein Level ohne Sturz.", 200, z("heil", 10)], ["bossheil", "Nicht mit mir", "Besiege einen Endgegner ohne Sturz.", 200, z("bossheil", 1)], ["taktvoll", "Im Blut", "Triff in einem Musiklevel jeden Schritt.", 300, z("taktvoll", 1)], ["truhen", "Truhenschreck", "Fange alle sechs Truhen.", 400, function (s) { return truhen(s) >= 6; }],
    ["hundert", "Lichtputzer", "Erwische 100 Dunkelinge.", 150, z("gegner", 100)], ["kette", "Trittsteine", "Drei Dunkelinge, ohne den Boden zu berühren.", 100, z("kette", 3)], ["fluss", "Im Fluss", "Erreiche Fluss 60.", 150, z("fluss", 60)], ["koenig", "Audienz", "Fange 25 Funkenkönige.", 150, z("koenig", 25)], ["kammer", "Kellerkind", "Finde fünf geheime Kammern.", 150, z("kammer", 5)], ["schwung", "Lianenlos", "Schwinge 50-mal am Lichtring.", 100, z("seil", 50)],
    ["wucht", "Doppelwucht", "Stampft zu zweit gleichzeitig auf.", 150, z("zusammen", 1)], ["retter", "Rettungsring", "Befreie zehnmal jemanden aus der Lichtblase.", 150, z("retter", 10)], ["vier", "Volles Haus", "Schafft ein Level zu viert.", 200, z("vier", 1)], ["woche", "Sieben Sachen", "Sieben Tage in Folge Tageslauf.", 400, function (s) { return s.tag && s.tag.serie >= 7 || (s.z.serie || 0) >= 7; }], ["jagd", "Weit vor der Nacht", "Laufe 1000 Meter in der Nachtjagd.", 200, function (s) { return s.jagd >= 1000; }], ["bau", "Selbst gebaut", "Schaffe eine eigene Strecke.", 100, z("bau", 1)], ["schlaf", "Nickerchen", "Bleib stehen, bis jemand einschläft.", 25, z("schlaf", 1)]
  ], ERF = {}; ERFOLGE.forEach(function (e) { ERF[e[0]] = e; });
  function pruefe(s) { if (!s || !s.erf) return []; return ERFOLGE.filter(function (e) { if (s.erf[e[0]] || !e[4](s)) return false; s.erf[e[0]] = Date.now(); s.funken += e[3]; return true; }); }

  /* ---------- Garderobe ---------- */
  function preis(art, k) { return (art === "satz" ? ANZUG : SPUR)[k]; } function hat(s, art, k) { var p = preis(art, k); return p === 0 || !!s.hat[art + ":" + k] || (k === "gold" && glimmer(s) >= 126) || (k === "noten" && musikdrei(s) >= 3); }
  function kaufe(s, art, k) { var p = preis(art, k); if (hat(s, art, k) || typeof p !== "number" || s.funken < p) return false; s.funken -= p; s.hat[art + ":" + k] = 1; return true; } function trage(s, i, art, k) { if (!hat(s, art, k)) return false; s[art][i] = k; return true; }

  /* ---------- Tageslauf ---------- */
  function datum(d) { d = d || new Date(); return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); }
  function tag(s, heute, zeit) { var t = s.tag, g = new Date(heute + "T12:00:00"); g.setDate(g.getDate() - 1); var neu = t.d !== heute; if (neu) { t.serie = t.d === datum(g) ? t.serie + 1 : 1; t.d = heute; hoechst(s, "serie", t.serie); } var best = !t.zeit[heute] || zeit < t.zeit[heute]; if (best) t.zeit[heute] = Math.round(zeit * 100) / 100; var k = Object.keys(t.zeit).sort(); while (k.length > 14) delete t.zeit[k.shift()]; var lohn = neu ? 60 + Math.min(7, t.serie) * 20 : 0; s.funken += lohn; return { neu: neu, best: best, serie: t.serie, lohn: lohn }; }

  return { Profil: Profil, KEY: KEY, MAX: MAX, DEF: DEF, IDS: IDS, ANZUG: ANZUG, SPUR: SPUR, RANG: RANG, ERFOLGE: ERFOLGE, EINST: EINST, TRUHE: TRUHE, stand: stand, lies: lies, liesGruppe: liesGruppe, mische: mische, halt: halt, bits: bits, sterne: sterne, glimmer: glimmer, fertig: fertig, offen: offen, grund: grund, naechstes: naechstes, danach: danach, dritte: dritte, missionen: missionen, erfuellt: erfuellt, rang: rang, werte: werte, zaehle: zaehle, hoechst: hoechst, pruefe: pruefe, preis: preis, hat: hat, kaufe: kaufe, trage: trage, datum: datum, tag: tag };
});
