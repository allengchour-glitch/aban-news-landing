/* Tempel der Zwei · Kampagne v2: kopflose Prüfungen (Kern + Leveldaten).
   Läuft ohne Browser: node spiele-dev/tempel-zwei/v2-test.cjs
   Geprüft werden nur Regeln und Daten – keine Grafik, kein Netz, kein Ton. */
"use strict";
var path = require("path"), fs = require("fs");
var BASIS = path.join(__dirname, "..", "..", "js", "tempel-zwei", "kampagne");
var K = require(path.join(BASIS, "kern.js"));
var D = require(path.join(BASIS, "level.js"));
var WEGE = require(path.join(BASIS, "wege.js"));
var gut = 0, schlecht = 0;
function ok(bed, text) { if (bed) { gut++; } else { schlecht++; console.log("  ✗ " + text); } }
function abschnitt(t) { console.log("· " + t); }
function level(id) { return D.level.find(function (l) { return l.id === id; }); }
function setze(st, i, x, y) { st.h[i].x = x; st.h[i].y = y; st.h[i].safe = [x, y]; }
/* Figur i läuft per Kern-Bewegung zum Ziel (x|y); gibt die gebrauchte Zeit zurück */
function laufeZu(L, st, i, x, y, maxT) {
  var t = 0, dt = 1 / 60;
  while (t < maxT) {
    var h = st.h[i], dx = x - h.x, dy = y - h.y;
    if (Math.hypot(dx, dy) < 0.05) return t;
    K.move(L, st, i, dx, dy, dt); K.tick(L, st, dt); t += dt;
  }
  return Infinity;
}
/* Statische Erreichbarkeit: Tore/Brücken zählen als offen, Hindernisse als beseitigt –
   prüft nur die Geometrie (kein Lösungsnachweis, aber kein Level darf geometrisch verbaut sein) */
function begehbar(L, x, y) {
  if (x < 0 || y < 0 || x >= L.w || y >= L.h) return false;
  var n = K.idx(L, x, y), b = L.base[n], o = L.at[n];
  if (b === "#" || b === "O") return false;
  if (o) {
    if (o.t === "door" || o.t === "bridge") return true;
    if (K.SOLID[o.t]) return false;
    return true;
  }
  if (b === " ") return L.seedTiles[n] !== undefined;
  return true;
}
function erreichbar(L, von, ziel) {
  var gesehen = {}, q = [von]; gesehen[K.idx(L, von[0], von[1])] = 1;
  while (q.length) {
    var c = q.shift(); if (c[0] === ziel[0] && c[1] === ziel[1]) return true;
    K.DIRS.forEach(function (d) {
      var x = c[0] + d[0], y = c[1] + d[1], n = K.idx(L, x, y);
      if (gesehen[n]) return; gesehen[n] = 1;
      if (begehbar(L, x, y)) q.push([x, y]);
    });
  }
  return false;
}

abschnitt("Leveldaten");
ok(D.level.length === 27, "27 Level (25 Bestand + 2 neu), sind " + D.level.length);
ok(D.level[25].id === "5-6" && D.level[26].id === "5-7", "neue Level heissen 5-6 und 5-7 und stehen am Ende");
var zensus = {};
D.level.forEach(function (def) {
  var L, st;
  try { L = K.parse(def); st = K.create(L); } catch (e) { ok(false, def.id + " parst nicht: " + e.message); return; }
  ok(!!(L.start[0] && L.start[1]), def.id + ": beide Starts da");
  var ex = L.objs.filter(function (o) { return o.t === "exit"; });
  ok(ex.length === 2 && ex[0].who !== ex[1].who, def.id + ": je ein Ausgang für Ember und Aqua");
  ok(L.shards.length >= 1, def.id + ": mindestens ein Splitter");
  L.objs.forEach(function (o) { zensus[o.t] = (zensus[o.t] || 0) + 1; });
  ex.forEach(function (e) { ok(erreichbar(L, L.start[0], [e.x, e.y]) || erreichbar(L, L.start[1], [e.x, e.y]), def.id + ": Ausgang " + e.x + "|" + e.y + " geometrisch erreichbar"); });
  L.shards.forEach(function (s) { ok(erreichbar(L, L.start[0], [s.x, s.y]) || erreichbar(L, L.start[1], [s.x, s.y]), def.id + ": Splitter " + s.x + "|" + s.y + " geometrisch erreichbar"); });
});
console.log("  Mechanik-Zensus: " + Object.keys(zensus).sort().map(function (t) { return t + "×" + zensus[t]; }).join(", "));
ok(zensus.duo === 4, "Doppelhebel: 4 Stück (je 2 in 5-6 und 5-7), sind " + (zensus.duo || 0));
["5-6", "5-7"].forEach(function (id) { var L = K.parse(level(id)); ok(L.shards.length === 3, id + ": genau 3 Splitter"); ok(level(id).dritte && level(id).dritte.k === "zeit", id + ": eigene dritte Mission gesetzt (WEGE deckt nur die alten 25 ab)"); });
D.level.slice(0, 25).forEach(function (def) { ok(WEGE[def.id] && WEGE[def.id].weg && WEGE[def.id].m, "WEGE-Eintrag für " + def.id); });

abschnitt("Doppelhebel (neue Mechanik, Level 5-6)");
(function () {
  var def = level("5-6"), L = K.parse(def);
  var duos = L.objs.filter(function (o) { return o.t === "duo"; });
  ok(duos.length === 2 && duos[0].ch === duos[1].ch, "beide Hebel teilen einen Kanal");
  /* Coop: beide ziehen gleichzeitig */
  var st = K.create(L);
  setze(st, 0, duos[0].x - 1, duos[0].y); setze(st, 1, duos[1].x - 1, duos[1].y);
  var a = K.act(L, st, 0); ok(a && a.t === "duo", "Aktion am Hebel wird als duo erkannt");
  ok(!st.on[duos[0].ch], "ein Hebel allein öffnet nichts");
  K.act(L, st, 1); ok(st.on[duos[0].ch] === 1, "zweiter Hebel im Fenster: Kanal an");
  ok(st.ev.some(function (e) { return e.k === "duos"; }), "Erfolgs-Ereignis «duos» wird gemeldet");
  K.settle(L, st); var tor = L.objs.find(function (o) { return o.t === "door"; });
  ok(st.open[tor.k] === true, "Tor hinter den Hebeln ist offen");
  /* Zu langsam: Fenster läuft ab */
  st = K.create(L); setze(st, 0, duos[0].x - 1, duos[0].y); setze(st, 1, duos[1].x - 1, duos[1].y);
  K.act(L, st, 0); for (var t = 0; t < 1.35; t += 0.05) K.tick(L, st, 0.05);
  K.act(L, st, 1); ok(!st.on[duos[0].ch], "zweiter Hebel nach " + "1,35 s: Fenster zu, nichts öffnet sich");
  /* Solo: eine Person zieht, wechselt, läuft zum zweiten Hebel – mit echter Kern-Bewegung */
  st = K.create(L); setze(st, 0, duos[0].x - 1, duos[0].y); setze(st, 1, duos[1].x - 1, duos[1].y);
  K.act(L, st, 1); /* Aqua zieht ihren Hebel, Ember läuft */
  var zeit = laufeZu(L, st, 0, duos[0].x - 1, duos[0].y, 1.2);
  ok(zeit < K.DUO, "Solo-Laufweg zwischen den Hebeln dauert " + (zeit === Infinity ? "∞" : zeit.toFixed(2)) + " s < Fenster " + K.DUO + " s");
  K.act(L, st, 0); ok(st.on[duos[0].ch] === 1, "Solo: zweiter Zug noch im Fenster, Kanal an");
  /* Sieg in 5-6: Siegel gleichzeitig, dann beide Ausgänge */
  st = K.create(L); L.objs.forEach(function (o) { if (o.t === "door") st.open[o.k] = 1; });
  var siegel = L.objs.filter(function (o) { return o.t === "seal"; });
  setze(st, 0, siegel[0].x, siegel[0].y); setze(st, 1, siegel[1].x, siegel[1].y); K.settle(L, st);
  ok(st.on[siegel[0].ch] === 1, "beide Siegel gleichzeitig: Kanal an");
  var ex = L.objs.filter(function (o) { return o.t === "exit"; });
  setze(st, 0, ex[0].x, ex[0].y); setze(st, 1, ex[1].x, ex[1].y); K.tick(L, st, 0.05);
  ok(st.won === true, "beide auf ihren Ausgängen: Level gewonnen");
  /* pack/unpack erhält den Duo-Zustand (Netz-Sync) */
  st = K.create(L); setze(st, 0, duos[0].x - 1, duos[0].y); K.act(L, st, 0);
  var p = K.pack(st), st2 = K.create(L); K.unpack(L, st2, p);
  ok(st2.duo[duos[0].k] > 0, "pack/unpack überträgt das offene Duo-Fenster");
})();

abschnitt("Herzschlag (Level 5-7): Gong-Brücke, Duo-Tor, Kessel");
(function () {
  var def = level("5-7"), L = K.parse(def), st = K.create(L);
  var gongs = L.objs.filter(function (o) { return o.t === "gong"; });
  setze(st, 0, gongs[0].x - 1, gongs[0].y); setze(st, 1, gongs[1].x - 1, gongs[1].y);
  K.act(L, st, 0); K.act(L, st, 1);
  ok(st.on[gongs[0].ch] === 1, "beide Gongs im Gleichklang: Kanal an");
  var bruecke = L.objs.find(function (o) { return o.t === "bridge"; });
  ok(st.open[bruecke.k] === true, "Brücke ist ausgefahren");
  var duos = L.objs.filter(function (o) { return o.t === "duo"; });
  setze(st, 0, duos[0].x - 1, duos[0].y); setze(st, 1, duos[1].x - 1, duos[1].y);
  K.act(L, st, 0); K.act(L, st, 1); ok(st.on[duos[0].ch] === 1, "Doppelhebel: Kanal an");
  var kessel = L.objs.find(function (o) { return o.t === "kessel"; });
  setze(st, 0, kessel.x - 1, kessel.y); setze(st, 1, kessel.x + 1, kessel.y);
  K.act(L, st, 0); ok(!st.on[kessel.ch], "Kessel allein mit Feuer: noch kein Dampf");
  K.act(L, st, 1); ok(st.on[kessel.ch] === 1, "Kessel mit Feuer + Wasser im Fenster: Dampf, Kanal an");
})();

abschnitt("Fluch des Tempels (Fenster-Faktoren)");
(function () {
  var def = level("4-2"), L = K.parse(def);
  var gongs = L.objs.filter(function (o) { return o.t === "gong"; });
  function versuch(warte) {
    var st = K.create(L);
    setze(st, 0, gongs[0].x, gongs[0].y - 1); setze(st, 1, gongs[1].x, gongs[1].y - 1);
    /* Figuren neben die Gongs stellen: Aktionsziel muss der Gong sein */
    setze(st, 0, gongs[0].x - 1, gongs[0].y); setze(st, 1, gongs[1].x - 1, gongs[1].y);
    K.act(L, st, 0); for (var t = 0; t < warte; t += 0.05) K.tick(L, st, 0.05); K.act(L, st, 1);
    return st.on[gongs[0].ch] === 1;
  }
  K.setFenster(1, 1);
  ok(versuch(1.5) === true, "normal: zweiter Gong nach 1,5 s zählt noch (Fenster 1,8 s)");
  ok(versuch(1.95) === false, "normal: zweiter Gong nach 1,95 s ist zu spät");
  K.setFenster(0.65, 0.7);
  ok(versuch(1.0) === true, "Fluch: zweiter Gong nach 1,0 s zählt (Fenster 1,17 s)");
  ok(versuch(1.3) === false, "Fluch: zweiter Gong nach 1,3 s ist zu spät (Fenster 1,17 s)");
  K.setFenster(1, 1);
  ok(K.DUO === 1.2, "Duo-Fenster bleibt konstant 1,2 s (wird vom Fluch nicht angefasst)");
})();

abschnitt("Wächter: kein Treffer von hinten (README-Fehlerbild 2)");
(function () {
  var def = level("1-5"), L = K.parse(def), st = K.create(L);
  var auge = L.eyes[0]; /* Blick startet bei a0 = 0, also Richtung +x */
  setze(st, 0, auge.x - 2, auge.y); setze(st, 1, L.start[1][0], L.start[1][1]);
  var hits0 = st.hits; for (var t = 0; t < 0.3; t += 0.05) K.tick(L, st, 0.05);
  ok(st.hits === hits0, "Figur 2 Felder HINTER dem Wächter wird nicht getroffen");
  /* Frischer Zustand: im ersten Testteil ist der Wächter schon weitergedreht */
  st = K.create(L); setze(st, 0, auge.x + 2, auge.y); setze(st, 1, L.start[1][0], L.start[1][1]);
  K.tick(L, st, 0.05); /* ein kleiner Schritt: der Strahl steht noch auf a0, bevor er weiterdreht */
  ok(st.hits === 1, "Figur 2 Felder VOR dem Wächter im Strahl wird getroffen");
})();

abschnitt("Splitter zählen einmal (README-Fehlerbild 3)");
(function () {
  var def = level("1-1"), L = K.parse(def), st = K.create(L);
  var s = L.shards[0]; setze(st, 0, s.x, s.y);
  for (var t = 0; t < 0.2; t += 0.05) K.tick(L, st, 0.05);
  ok(st.got.length === 1 && st.got[0] === s.n, "Splitter nach mehreren Ticks genau einmal gezählt");
})();

abschnitt("CSS/HTML-Abgleich");
(function () {
  var css = fs.readFileSync(path.join(BASIS, "stil.css"), "utf8");
  ["stern", "dreh"].forEach(function (k) { ok(css.indexOf("@keyframes " + k) >= 0, "Keyframes «" + k + "» in stil.css vorhanden"); });
  ok(css.indexOf(".name") >= 0, "Namensschild-Klasse .name in stil.css vorhanden");
  var html = fs.readFileSync(path.join(__dirname, "..", "..", "tempel-kampagne.html"), "utf8");
  ["name0", "name1", "bFluch", "fluchSub"].forEach(function (id) { ok(html.indexOf('id="' + id + '"') >= 0, "HTML enthält #" + id); });
  function version(file) {
    const source = fs.readFileSync(path.join(__dirname, "../..", "js/tempel-zwei/kampagne", file));
    return file + "?v=" + require("node:crypto").createHash("sha256").update(source).digest("hex").slice(0,12);
  }
  ok(html.indexOf("kern.js?v=3") >= 0 && html.indexOf("level.js?v=3") >= 0 && html.indexOf("wege.js?v=3") >= 0 && html.indexOf(version("buehne.js")) >= 0 && html.indexOf(version("spiel.js")) >= 0 && html.indexOf("stil.css?v=5") >= 0, "HTML trägt die v2-Cache-Versionen");
  var spiel = fs.readFileSync(path.join(BASIS, "spiel.js"), "utf8");
  ok(spiel.indexOf("setFenster") >= 0 && spiel.indexOf("fluchKopie") >= 0, "spiel.js verdrahtet den Fluch (setFenster + fluchKopie)");
  ok(spiel.indexOf('"duo"') >= 0 || spiel.indexOf("duo:") >= 0, "spiel.js kennt die Duo-Aktion (Tastenbeschriftung)");
  var buehne = fs.readFileSync(path.join(BASIS, "buehne.js"), "utf8");
  ok(buehne.indexOf('t === "duo"') >= 0 && buehne.indexOf("hebel2") >= 0, "buehne.js baut den Doppelhebel (zwei Hebel + Ring)");
  ok(buehne.indexOf('else if (t === "timer")') >= 0, "buehne.js: Timer-Uhr hängt nur an Zeitschaltern, nicht an Hebeln");
  ok(buehne.indexOf('case "duos"') >= 0, "buehne.js feiert das Duo-Ereignis (Band + Ringe)");
})();

console.log("\nErgebnis: " + gut + " gut, " + schlecht + " schlecht");
process.exit(schlecht ? 1 : 0);
