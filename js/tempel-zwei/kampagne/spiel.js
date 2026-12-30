/* Tempel der Zwei · Kampagne: Ablauf, Steuerung, Speicherstand, Koop. */
(function () {
  "use strict";
  var K = window.TempelKern, D = window.TempelLevel, WEGE = window.TempelWege, S = window.TempelKlang, $ = function (i) { return document.getElementById(i); };
  if (!window.THREE || !K) { document.body.textContent = "Die 3D-Dateien konnten nicht geladen werden. Bitte lade die Seite neu."; return; }
  var Q = new URLSearchParams(location.search), grob = matchMedia("(pointer:coarse)").matches, ruhig = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var B;
  try { B = window.TempelBuehne(window.THREE, $("c"), { ruhig: ruhig, klein: grob || Q.has("klein"), voll: Q.has("voll") }); }
  catch (e) { document.body.textContent = "Dein Browser kann gerade kein 3D anzeigen. Schalte die Hardware-Beschleunigung ein oder nimm einen anderen Browser."; return; }

  /* ---------- Speicherstand ---------- */
  var KEY = "tempel_kampagne_v1", P = { stern: {}, zeit: {}, spur: "funken", hut: "", tag: { am: "", serie: 0, gesamt: 0 }, zahl: {}, erfolg: {}, ton: true, fluch: false };
  var STERNE_GESAMT = D.level.length * 3;
  try { var g = JSON.parse(localStorage.getItem(KEY)); if (g && typeof g === "object") for (var k in P) if (g[k] !== undefined && typeof g[k] === typeof P[k]) P[k] = g[k]; } catch (e) {}
  function sichern() { try { P.sterne = sterne(); localStorage.setItem(KEY, JSON.stringify(P)); } catch (e) {} }
  function sterne() { var n = 0; for (var k in P.stern) n += P.stern[k].filter(Boolean).length; return n; }
  function geschafft(id) { return !!(P.stern[id] && P.stern[id][0]); }
  function offen(n) { return n === 0 || geschafft(D.level[n - 1].id) || geschafft(D.level[n].id) || Q.has("alles"); }
  function zaehl(w) { P.zahl[w] = (P.zahl[w] || 0) + 1; }

  var SPUREN = [["funken", "Funken", 0], ["blaetter", "Blätter", 9], ["sterne", "Sterne", 21], ["blitze", "Blitze", 36], ["regenbogen", "Regenbogen", 54]];
  var HUETE = [["", "Ohne", 0], ["blumen", "Blütenkranz", 6], ["kristall", "Kristallkrone", 30], ["krone", "Goldkrone", 45], ["heiligenschein", "Heiligenschein", 75]];
  var ERFOLGE = [
    ["wurf", "Flugschule", "Wirf deinen Partner 10 Mal.", function () { return (P.zahl.wurf || 0) >= 10; }],
    ["five", "Eingespieltes Team", "Klatscht 20 Mal ab.", function () { return (P.zahl.five || 0) >= 20; }],
    ["dampf", "Volldampf", "Bringt 5 Kessel zum Kochen.", function () { return (P.zahl.dampf || 0) >= 5; }],
    ["boss", "Wächterbezwinger", "Besteht alle fünf Wächterprüfungen.", function () { return [1, 2, 3, 4, 5].every(function (w) { return geschafft(w + "-5"); }); }],
    ["welt", "Makellose Welt", "Hol alle 15 Sterne einer Welt.", function () { return [1, 2, 3, 4, 5].some(function (w) { return [1, 2, 3, 4, 5].every(function (l) { var s = P.stern[w + "-" + l]; return s && s[0] && s[1] && s[2]; }); }); }],
    ["online", "Fernverbindung", "Schafft ein Level online zu zweit.", function () { return !!P.zahl.online; }],
    ["serie", "Drei Tage Tempel", "Besteht die Tagesprüfung drei Tage in Folge.", function () { return P.tag.serie >= 3 || P.erfolg.serie; }],
    ["alles", "Das Herz schlägt", "Hol alle " + STERNE_GESAMT + " Sterne.", function () { return sterne() >= STERNE_GESAMT; }]
  ];

  /* ---------- Zustand ---------- */
  var L, st, def, nr = 0, tagLauf = null, art = "solo", aktiv = 0, modus = "menue", undo = [], tippN = 0, netz = null, rolle = null, verbunden = false, ruf = null, reden = [], redeT = 0, bereit = 0, menueT = 0, menueS = 0, wege = [null, null], schnell = Q.get("tempo") ? +Q.get("tempo") : 1, zurueckBenutzt = 0, warnT = 0;
  function ich() { return art === "online" ? (rolle === "guest" ? 1 : 0) : aktiv; }
  function gast() { return art === "online" && rolle === "guest"; }
  function mission(d) { var m = d.dritte || (WEGE[d.id] && WEGE[d.id].m); return m || { k: "heil" }; }
  function missionText(d) { var m = mission(d), n = { zeit: "In " + m.v + " Sekunden ans Ziel", heil: "Ohne einen Treffer", schub: "Höchstens " + m.v + " Mal schieben", aktion: "Höchstens " + m.v + " Aktionen" }[m.k]; return ["Beide erreichen ihren Ausgang", "Alle drei Splitter einsammeln", n]; }
  function erfuellt(s, d) { var m = mission(d); return [s.won, s.got.length === L.shards.length, m.k === "zeit" ? s.t <= m.v : m.k === "heil" ? s.hits === 0 : m.k === "schub" ? s.pushes <= m.v : s.acts <= m.v]; }
  function liste(el, texte, da) { el.innerHTML = ""; texte.forEach(function (t, i) { var li = document.createElement("li"); li.textContent = t; if (da && da[i]) { li.className = "ja"; } el.appendChild(li); }); }

  /* ---------- Blätter ---------- */
  var BLATT = ["start", "karte", "online", "schrank", "brief", "sieg", "pause"];
  function zeige(b) { BLATT.forEach(function (n) { $(n).hidden = n !== b; }); if (b) { var f = $(b).querySelector(".gross") || $(b).querySelector("button"); $(b).scrollTop = 0; if (f && !grob) f.focus({ preventScroll: true }); } }
  function menue(b) {
    modus = "menue"; document.body.className = "im-menue"; $("hud").hidden = true; B.kamera.mode = "menue"; B.kamera.vers = innerWidth > 900 ? -4.4 : 0; blasenWeg();
    L = K.parse(D.menue); st = K.create(L); menueS = 0; menueT = 0; wege = [null, null]; S.musik("thema"); B.lade(L, st, Math.min(5, Math.max(1, naechstes() / 5 + 1 | 0)), true); B.aktiv = 0;
    start(); zeige(b || "start");
  }
  function naechstes() { for (var i = 0; i < D.level.length; i++) if (!geschafft(D.level[i].id)) return i; return D.level.length - 1; }
  function start() {
    var n = naechstes(), s = sterne(), t = tagDef();
    $("weiterText").textContent = s ? (geschafft("5-5") && s < STERNE_GESAMT ? "Sterne holen" : "Weiterspielen") : "Abenteuer beginnen"; $("weiterSub").textContent = D.level[n].id + " " + D.level[n].name;
    $("karteSub").textContent = s + " von " + STERNE_GESAMT + " Sternen"; $("tagSub").textContent = P.tag.am === heute() ? "Heute bestanden, Serie " + P.tag.serie : t.name; $("schrankSub").textContent = "Spuren, Schmuck, Erfolge"; $("tonSub").textContent = P.ton ? "An" : "Aus"; $("fluchSub").textContent = P.fluch ? "Aktiv: Wächter schneller, Zeitfenster enger" : "Aus. Für Könner: Alles wird schärfer";
  }
  function karte() {
    var w = $("welten"); w.innerHTML = ""; $("sternSumme").textContent = sterne() + " / " + STERNE_GESAMT + " ★"; var F = ["#9cc46f", "#e8794a", "#79b8f0", "#b08cf0", "#ecc566"], dran = naechstes();
    D.welten.forEach(function (x, i) {
      var stufen = D.level.map(function (l, n) { return +l.id[0] === i + 1 ? n : -1; }).filter(function (n) { return n >= 0; });
      var d = document.createElement("div"); d.className = "welt" + (stufen.length && offen(stufen[0]) ? "" : " zu-welt"); d.style.setProperty("--w", F[i]); var t = document.createElement("div"), h = document.createElement("h3"), p = document.createElement("p"); h.textContent = x.name; p.textContent = x.text; t.append(h, p); var kn = document.createElement("div"); kn.className = "knoten";
      stufen.forEach(function (n, j) { var l = D.level[n], b = document.createElement("button"), s = P.stern[l.id] || [], c = document.createElement("b"), sp = document.createElement("span"), na = document.createElement("span"), a = document.createElement("span"); b.type = "button"; sp.textContent = j + 1; c.appendChild(sp); na.textContent = l.boss ? x.boss.replace(/^D(er|ie) /, "") : l.name; a.className = "sterne"; a.textContent = geschafft(l.id) ? [0, 1, 2].map(function (q) { return s[q] ? "★" : "☆"; }).join("") : ""; b.append(c, na, a); b.disabled = !offen(n) || gast(); b.className = (l.boss ? "boss " : "") + (geschafft(l.id) ? "fertig " : "") + (n === dran ? "dran" : ""); b.setAttribute("aria-label", "Level " + l.id + " " + l.name + (geschafft(l.id) ? ", " + s.filter(Boolean).length + " Sterne" : offen(n) ? "" : ", noch verschlossen")); b.onclick = function () { S.spiel("klick"); brief(n); }; kn.appendChild(b); });
      d.append(t, kn); w.appendChild(d);
    });
  }
  function schrank() {
    var s = sterne(); [["spuren", SPUREN, "spur"], ["huete", HUETE, "hut"]].forEach(function (z) { var e = $(z[0]); e.innerHTML = ""; z[1].forEach(function (x) { var b = document.createElement("button"), k = document.createElement("small"), da = s >= x[2] || Q.has("alles"); b.type = "button"; b.textContent = x[1]; k.textContent = da ? P[z[2]] === x[0] ? "Gewählt" : "Bereit" : "Ab " + x[2] + " Sternen"; b.appendChild(k); b.disabled = !da; b.setAttribute("aria-pressed", String(P[z[2]] === x[0])); b.onclick = function () { P[z[2]] = x[0]; sichern(); kleiden(); schrank(); S.spiel("shard"); B.anim(0, "jubel", 1); B.anim(1, "jubel", 1); }; e.appendChild(b); }); });
    var u = $("erfolge"); u.innerHTML = ""; ERFOLGE.forEach(function (x) { var li = document.createElement("li"), k = document.createElement("small"); li.textContent = x[1]; k.textContent = x[2]; li.appendChild(k); if (P.erfolg[x[0]]) li.className = "ja"; u.appendChild(li); });
  }
  function kleiden() { B.spur = P.spur; B.schmuck(0, P.hut); B.schmuck(1, P.hut); }
  /* ---------- Tagesprüfung ---------- */
  function heute(v) { var d = new Date(Date.now() - (v || 0) * 864e5); return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); }
  function tagDef() {
    var h = 2166136261, s = heute(); for (var i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619) >>> 0; h = (h ^ h >>> 13) >>> 0;
    var o = D.level[4 + h % 21], d = K.spiegeln(o); d.name = o.name + ", gespiegelt"; d.quelle = o.id; d.dritte = h % 3 ? { k: "zeit", v: Math.round(WEGE[o.id].par * 0.9 / 5) * 5 } : { k: "heil" }; if (!d.o.G && !(d.patrols || []).length) d.dritte = { k: "zeit", v: Math.round(WEGE[o.id].par * 0.9 / 5) * 5 }; d.talk = ["Aqua|Kommt dir das auch bekannt vor?", "Ember|Ja. Nur falsch herum."]; return d;
  }

  /* ---------- Level ---------- */
  var briefDef = null;
  function brief(n, tag) {
    nr = n; briefDef = tag || D.level[n]; tagLauf = tag || null; var w = D.welten[+briefDef.id[0] - 1]; $("bWelt").textContent = tag ? "Tagesprüfung" : w.name + ", Level " + briefDef.id.split("-")[1]; $("bName").textContent = briefDef.name; $("bText").hidden = !(briefDef.id.split("-")[1] === "1" || briefDef.boss) || !!tag; $("bText").textContent = briefDef.boss ? "Diese Prüfung bewacht: " + w.boss + "." : w.text; $("bZiel").textContent = briefDef.ziel; liste($("bMissionen"), missionText(briefDef), P.stern[briefDef.id] && !tag ? P.stern[briefDef.id] : null); zeige("brief");
  }
  var rohDef = null;
  /* «Fluch des Tempels»: dieselbe Kammer, schärfere Werte. Die Karte bleibt gleich, nur Zeiten und Tempi ändern sich. */
  function fluchKopie(d) {
    var c = JSON.parse(JSON.stringify(d));
    for (var k in c.o) { var o = c.o[k]; if (o.t === "eye") o.v = Math.round(o.v * 1.3 * 100) / 100; if (o.t === "timer") o.s = Math.round(o.s * 0.8 * 10) / 10; }
    (c.patrols || []).forEach(function (p) { p.v = Math.round(p.v * 1.25 * 100) / 100; });
    return c;
  }
  function los(d, zustand) {
    rohDef = d; K.setFenster(P.fluch ? 0.65 : 1, P.fluch ? 0.7 : 1); def = P.fluch ? fluchKopie(d) : d; L = K.parse(def); st = K.create(L); if (zustand) K.unpack(L, st, zustand); undo = []; tippN = 0; zurueckBenutzt = 0; ruf = null; aktiv = 0; wege = [null, null]; modus = "spiel"; bereit = ruhig ? 0.15 : 0.9; puffer = [0, 0];
    document.body.className = "im-spiel" + (art === "solo" ? "" : " zwei"); $("hud").hidden = false; zeige(null); if (document.activeElement) document.activeElement.blur();
    B.kamera.mode = "spiel"; B.lade(L, st, +def.id[0]); B.aktiv = ich(); $("lName").textContent = (tagLauf ? "Tagesprüfung: " : def.id + " ") + def.name; $("lZiel").textContent = def.ziel; $("lZiel").style.opacity = 1; blasenWeg(); S.musik(def.boss ? "waechter" : "welt" + def.id[0]); S.spiel("anfang");
    reden = (def.talk || []).map(function (t) { t = t.split("|"); return { i: t[0] === "Ember" ? 0 : 1, t: t[1] }; }); redeT = bereit + 0.3; anzeige(true);
    if (P.fluch) melde("Der Fluch des Tempels lastet auf euch: Wächter sind schneller, Zeitfenster enger.", 4);
    if (art === "online" && rolle === "host") senden({ k: "level", d: tagLauf ? { tag: heute() } : { n: nr }, p: K.pack(st) });
  }
  function neu() { if (gast()) return senden({ k: "neu" }); los(rohDef); }
  function rueck() {
    if (modus !== "spiel" || st.won) return; if (gast()) return senden({ k: "zurueck" });
    var p = undo.pop(); if (!p) { melde("Es gibt noch nichts zurückzunehmen."); return; } zurueckBenutzt++; var t = st.t, hi = st.hits, tp = st.h.map(function (h) { return h.tp + 1; }); K.unpack(L, st, p); st.t = t; st.hits = hi; st.won = false; st.h.forEach(function (h, i) { h.tp = tp[i]; h.cd = 1; h.fly = null; B.fx.ring(h.x * B.U, 0.1, h.y * B.U, "#cbb8ff", 2.6, 0.5); }); S.spiel("zurueck"); ruf = null; schnapp([{ k: "undo" }]);
  }
  function merken() { undo.push(K.pack(st)); if (undo.length > 40) undo.shift(); }
  /* Zu früh gedrückt? Die Aktion wartet kurz, bis die Figur da ist. */
  var puffer = [0, 0];
  function tun(i, nach) {
    if (modus !== "spiel" || st.won) return; if (bereit > 0) { puffer[i] = 0.22; return; } if (gast()) { var a0 = K.target(L, st, 1); if (!a0 && !nach) puffer[1] = 0.22; else if (a0) puffer[1] = 0; if (a0 && a0.no) nein(1, a0); else if (a0) senden({ k: "tun", x: st.h[1].x, y: st.h[1].y, fx: st.h[1].fx, fy: st.h[1].fy }); return; }
    var a = K.target(L, st, i); if (!a) { if (!nach) puffer[i] = 0.22; return; } puffer[i] = 0;
    if (a.no) { nein(i, a); return; } if (a.t !== "five") merken(); K.act(L, st, i);
  }
  function nein(i, a) { S.spiel("nein"); var wer = K.NURFEUER[a.t] || a.t === "altar" && a.o.who === 0 ? "Ember" : "Aqua"; sage(i, "Das kann nur " + wer + "."); }
  function schub(i, w) { if (gast()) senden({ k: "schub", w: w }); else if (K.canPush(L, st, w[0], w[1], w[2], w[3])) { merken(); K.push(L, st, i, w[0], w[1], w[2], w[3]); } }
  function wechsel() { if (art !== "solo" || modus !== "spiel") return; aktiv = 1 - aktiv; B.aktiv = aktiv; ruf = null; S.spiel("wechsel", { n: aktiv }); var h = B.held[aktiv]; B.fx.ring(h.x, 0.1, h.z, aktiv ? "#59d0ff" : "#ff9a3c", 2.8, 0.45); anzeige(true); }
  function rufen() { if (art !== "solo" || modus !== "spiel") return; ruf = ruf ? null : { t: 0, p: null }; if (ruf) { B.anim(aktiv, "winken", 0.9); S.spiel("klick"); } }
  function tipp() { if (modus !== "spiel") return; var eintrag = WEGE[def.quelle || def.id]; if (!eintrag || !eintrag.weg) { melde(def.ziel, 6); return; } var l = eintrag.weg, t = l[Math.min(tippN, l.length - 1)]; if (def.quelle) t = t.replace(/links|rechts/g, function (m) { return m === "links" ? "rechts" : "links"; }); melde(Math.min(tippN + 1, l.length) + ". " + t, 6); tippN = Math.min(tippN + 1, l.length - 1); }
  var mT = 0; function melde(t, d) { $("meldung").textContent = t; $("meldung").classList.add("da"); mT = d || 3; }
  function sage(i, t, d) { var b = $("blase" + i); b.textContent = t; b.hidden = false; b.dataset.t = d || 2.4; }
  function blasenWeg() { $("blase0").hidden = $("blase1").hidden = true; reden = []; $("meldung").classList.remove("da"); }

  /* ---------- Ereignisse ---------- */
  var KURZ = { gong: 1 };
  function ereignisse(l) {
    l.forEach(function (e) {
      if (e.k === "undo") return; if (e.k === "shard") globalThis.Sternpass?.punkt(); B.ereignis(e); S.spiel(e.k === "duo" ? "lever" : e.k === "duos" ? "gongs" : e.k, e.k === "shard" ? { n: st.got.length } : e, seite(e));
      if (e.k === "wurf" || e.k === "five" || e.k === "dampf") { zaehl(e.k); erfolge(); }
      if (e.k === "hit") { if (!P.zahl.hit) melde(e.why === "eye" ? "Der Blick hat dich erwischt. Eine Schattenplatte lenkt ihn ab." : "Geister sind kalt. Warte, bis die Lücke gross genug ist.", 4); zaehl("hit"); sage(e.i, ["Autsch!", "Kalt!", "Das zählt nicht.", "Nochmal!"][Math.random() * 4 | 0], 1.4); }
      if (e.k === "timeout" && !st.on[e.ch]) melde("Die Zeit ist um.", 1.6);
      if (e.k === "zurueck") sage(e.i, "Huch!", 1.2);
      if (e.k === "win") gewonnen();
    });
  }
  /* Klang kommt von der Seite, auf der etwas passiert */
  function seite(e) { var x = e.x !== undefined ? e.x : typeof e.o === "number" && L.objs[e.o] ? L.objs[e.o].x : null; return x === null || !st ? 0 : (x - st.h[ich()].x) / 9; }
  B.beiSchritt = function (i) { if (modus === "spiel") S.schritt(i, seite(st.h[i]), i !== ich()); };
  B.beiTon = function (n, o) { if (modus === "spiel") S.spiel(n, {}, seite(o)); };
  function gewonnen() {
    if (modus !== "spiel") return; modus = "sieg"; var da = erfuellt(st, def), alt = P.stern[def.id] || [0, 0, 0], vor = sterne(), neuT = [], id = def.id;
    if (tagLauf) { if (P.tag.am !== heute()) { P.tag.serie = P.tag.am === heute(1) ? P.tag.serie + 1 : 1; P.tag.am = heute(); P.tag.gesamt++; } }
    else { P.stern[id] = alt.map(function (a, i) { return a || da[i] ? 1 : 0; }); if (!P.zeit[id] || st.t < P.zeit[id]) P.zeit[id] = Math.round(st.t * 10) / 10; }
    if (art === "online") zaehl("online"); var nach = sterne(); SPUREN.concat(HUETE).forEach(function (x) { if (x[2] > vor && x[2] <= nach) neuT.push("Neu in der Schatzkammer: " + x[1]); }); erfolge(); sichern();
    $("hud").hidden = true; blasenWeg();
    setTimeout(function () {
      if (modus !== "sieg") return; var ende = (id === "5-5" || id === D.level[D.level.length - 1].id) && !tagLauf; $("sTitel").textContent = tagLauf ? "Tagesprüfung bestanden" : ende ? "Das Herz schlägt wieder" : ["Geschafft", "Stark gespielt", "Perfekt"][Math.max(0, da.filter(Boolean).length - 1)];
      liste($("sMissionen"), missionText(def), da); [].forEach.call($("sSterne").children, function (e, i) { e.className = ""; void e.offsetWidth; var n = da.filter(Boolean).length; if (i < n) { e.className = "ja"; setTimeout(function () { S.spiel("stern", { n: i }); }, 200 + i * 280); } });
      $("sText").textContent = "Zeit " + uhr(st.t) + (P.zeit[id] && !tagLauf ? ", Bestzeit " + uhr(P.zeit[id]) : "") + "." + (tagLauf ? " Serie: " + P.tag.serie + (P.tag.serie === 1 ? " Tag." : " Tage.") : ende ? " Tausend Jahre standen Ember und Aqua Rücken an Rücken. Heute gehen sie zum ersten Mal hinaus ans Licht." : ""); $("sNeu").textContent = neuT.join(" · ");
      $("bNaechstes").textContent = gast() ? "Warte auf den Gastgeber" : tagLauf || nr >= D.level.length - 1 ? "Zur Karte" : "Weiter zu " + D.level[nr + 1].id; $("bNaechstes").disabled = gast(); $("bNochmal").disabled = $("bSiegKarte").disabled = gast(); zeige("sieg");
    }, ruhig ? 500 : 2300);
  }
  function erfolge() { ERFOLGE.forEach(function (x) { if (!P.erfolg[x[0]] && x[3]()) { P.erfolg[x[0]] = 1; sichern(); if (modus === "spiel") melde("Erfolg: " + x[1], 3.5); } }); }

  /* ---------- Anzeige ---------- */
  function uhr(t) { t = Math.floor(t); return (t / 60 | 0) + ":" + ("0" + t % 60).slice(-2); }
  var TUN = { vines: "Verbrennen", ice: "Schmelzen", crust: "Kühlen", mirror: "Drehen", lever: "Ziehen", duo: "Ziehen", timer: "Drücken", gong: "Schlagen", altar: "Entzünden", seed: "Giessen", wurf: "Werfen", five: "Abklatschen" }, letzt = "";
  function anzeige(sofort) {
    var m = mission(def), z = m.k === "zeit" ? "bis " + uhr(m.v) : m.k === "heil" ? st.hits ? st.hits + " Treffer" : "ohne Treffer" : m.k === "schub" ? st.pushes + " von " + m.v + " Schüben" : st.acts + " von " + m.v + " Aktionen", weg = m.k === "zeit" ? st.t > m.v : m.k === "heil" ? st.hits > 0 : m.k === "schub" ? st.pushes > m.v : st.acts > m.v, a = K.target(L, st, ich()), s = [uhr(st.t), z, weg, st.got.length, a && a.t, a && a.no, aktiv, undo.length > 0].join("|");
    if (s !== letzt || sofort) { letzt = s; $("uhr").textContent = uhr(st.t); $("dritte").textContent = z; $("dritte").className = weg ? "weg" : ""; $("splitter").innerHTML = L.shards.map(function (_, i) { return i < st.got.length ? "<i>◆</i>" : "◆"; }).join(""); $("bTun").className = a ? a.no ? "nein" : "heiss" : ""; $("tunText").textContent = a ? a.t === "kessel" ? ich() ? "Füllen" : "Heizen" : TUN[a.t] : "Aktion"; document.body.classList.toggle("wasser-dran", ich() === 1); document.body.classList.toggle("feuer-dran", ich() === 0); $("bWechsel").textContent = "Wechsel zu " + (aktiv ? "Ember" : "Aqua"); $("bZurueck").disabled = false; }
    B.marke(a, ich());
  }
  function blasen(dt) {
    if (modus === "spiel" && reden.length) { redeT -= dt; if (redeT <= 0) { var r = reden.shift(); $("blase" + (1 - r.i)).hidden = true; sage(r.i, r.t, 2.9); redeT = 2.3; } }
    [0, 1].forEach(function (i) { var b = $("blase" + i); if (b.hidden) return; b.dataset.t -= dt; if (b.dataset.t <= 0) { b.hidden = true; return; } var p = B.schirm(i, 2.35), w = b.offsetWidth, h = b.offsetHeight; if (!p.da) { b.style.visibility = "hidden"; return; } b.style.visibility = ""; b.style.transform = "translate(" + Math.max(8, Math.min(innerWidth - w - 8, p.x - w / 2)) + "px," + Math.max(70, p.y - h - 10) + "px)"; });
    /* Namensschilder: beide Figuren sind immer benannt, die eigene trägt «Du» */
    [0, 1].forEach(function (i) { var n = $("name" + i); if (modus !== "spiel" || !$("blase" + i).hidden) { n.hidden = true; return; } var p = B.schirm(i, 2.62); if (!p.da) { n.hidden = true; return; } n.hidden = false; n.textContent = (i ? "Aqua" : "Ember") + (i === ich() ? " · Du" : ""); n.style.transform = "translate(" + p.x + "px," + p.y + "px) translate(-50%,-100%)"; });
    if (mT > 0) { mT -= dt; if (mT <= 0) $("meldung").classList.remove("da"); }
    var o = B.schirm(1 - ich(), 1), pf = $("pfeil"); pf.hidden = o.da || modus !== "spiel"; if (!pf.hidden) { var dx = o.x - innerWidth / 2, dy = o.y - innerHeight / 2, q = Math.min((innerWidth / 2 - 34) / Math.abs(dx), (innerHeight / 2 - 130) / Math.abs(dy)); pf.style.transform = "translate(" + (innerWidth / 2 + dx * q - 13) + "px," + (innerHeight / 2 + dy * q - 18) + "px) rotate(" + Math.atan2(dy, dx) + "rad)"; }
    if (st.t > 14 && $("lZiel").style.opacity !== "0") $("lZiel").style.opacity = "0";
  }

  /* ---------- Eingabe ---------- */
  var T = {}, stick = { x: 0, y: 0, id: null };
  function achse(l, r, o, u) { return [(T[r] ? 1 : 0) - (T[l] ? 1 : 0), (T[u] ? 1 : 0) - (T[o] ? 1 : 0)]; }
  function pad(n) { var p = navigator.getGamepads ? [].filter.call(navigator.getGamepads(), Boolean)[n] : null; if (!p) return [0, 0]; var x = Math.abs(p.axes[0]) > 0.25 ? p.axes[0] : 0, y = Math.abs(p.axes[1]) > 0.25 ? p.axes[1] : 0; if (p.buttons[14] && p.buttons[14].pressed) x = -1; if (p.buttons[15] && p.buttons[15].pressed) x = 1; if (p.buttons[12] && p.buttons[12].pressed) y = -1; if (p.buttons[13] && p.buttons[13].pressed) y = 1; ["0", "3", "9"].forEach(function (b) { var an = p.buttons[b] && p.buttons[b].pressed, k = "pad" + n + b; if (an && !T[k]) { var i = ich(); if (b === "0") tun(i); else if (b === "3") wechsel(); else pausieren(); } T[k] = an; }); return [x, y]; }
  var auto = null; /* Testspieler */
  function eingabe() {
    if (auto) return auto();
    var a = achse("a", "d", "w", "s"), b = achse("arrowleft", "arrowright", "arrowup", "arrowdown"), g0 = pad(0), r = [[0, 0], [0, 0]];
    r[ich()] = stick.id !== null ? [stick.x, stick.y] : a[0] || a[1] ? a : b[0] || b[1] ? b : g0;
    return r;
  }
  addEventListener("keydown", function (e) {
    var k = e.key.toLowerCase(); S.wecken(); if (e.target.tagName === "INPUT") return; if (modus !== "spiel") { if (k === "escape") zurueckTaste(); return; }
    if (/^arrow| |tab/.test(k) || k === " ") e.preventDefault(); T[k] = 1; if (e.repeat) return;
    if (k === "e" || k === " " || k === "enter") tun(ich()); if (k === "q" || k === "tab") wechsel(); if (k === "f") rufen();
    if (k === "z") rueck(); if (k === "h") tipp(); if (k === "r" && e.shiftKey) neu(); if (k === "escape" || k === "p") pausieren();
  });
  addEventListener("keyup", function (e) { T[e.key.toLowerCase()] = 0; }); addEventListener("blur", function () { T = {}; });
  function zurueckTaste() { if (!$("pause").hidden) fort(); else if (!$("sieg").hidden || !$("start").hidden) return; else schliesse(); }
  var sk = $("stick"), kn = sk.firstElementChild;
  /* Der Stick kommt zum Daumen: irgendwo auf der linken Seite tippen und ziehen. Volles Tempo schon ab halbem Weg. */
  function zieh(e) {
    var R = sk.offsetWidth / 2, x = e.clientX - stick.mx, y = e.clientY - stick.my, l = Math.hypot(x, y), w, n;
    if (l > R) { stick.mx += x * (1 - R / l); stick.my += y * (1 - R / l); x *= R / l; y *= R / l; l = R; setze(); }
    kn.style.transform = "translate(" + x * 0.62 + "px," + y * 0.62 + "px)"; if (l < R * 0.14) { stick.x = stick.y = 0; return; }
    w = Math.atan2(y, x); n = Math.round(w / (Math.PI / 2)) * Math.PI / 2; if (Math.abs(w - n) < 0.24) w = n; /* fast gerade heisst gerade */
    var v = Math.min(1, 0.35 + (l / R - 0.14) * 1.6); stick.x = Math.cos(w) * v; stick.y = Math.sin(w) * v;
  }
  function setze() { sk.style.transform = "translate(" + (stick.mx - stick.rx) + "px," + (stick.my - stick.ry) + "px)"; }
  function lass(e) { if (e && e.pointerId !== stick.id) return; stick.id = null; stick.x = stick.y = 0; kn.style.transform = sk.style.transform = ""; sk.classList.remove("an"); }
  document.addEventListener("pointerdown", function (e) {
    if (modus !== "spiel" || stick.id !== null || e.pointerType === "mouse" || e.target.closest("button") || e.clientX > innerWidth * 0.6 || e.clientY < innerHeight * 0.18) return;
    var r = sk.getBoundingClientRect(); stick.rx = r.left + r.width / 2; stick.ry = r.top + r.height / 2; stick.id = e.pointerId;
    var nah = Math.hypot(e.clientX - stick.rx, e.clientY - stick.ry) < r.width / 2; stick.mx = nah ? stick.rx : e.clientX; stick.my = nah ? stick.ry : e.clientY; sk.classList.add("an"); setze(); zieh(e); e.preventDefault();
  });
  addEventListener("pointermove", function (e) { if (e.pointerId === stick.id) zieh(e); }); addEventListener("pointerup", lass); addEventListener("pointercancel", lass); addEventListener("blur", function () { lass(); });
  function knopf(id, f) { $(id).addEventListener("click", function (e) { S.wecken(); f(e); if (modus === "spiel") $(id).blur(); }); }
  $("bTun").addEventListener("pointerdown", function (e) { e.preventDefault(); S.wecken(); tun(ich()); }); $("bTun").addEventListener("click", function (e) { if (e.detail === 0) tun(ich()); });
  knopf("bWechsel", wechsel); knopf("bRuf", rufen); knopf("bZurueck", rueck); knopf("bHilfe", tipp); knopf("bPause", pausieren);
  function pausieren() { if (modus !== "spiel") return; T = {}; if (art !== "online") modus = "pause"; else modus = "pause-netz"; liste($("pMissionen"), missionText(def), erfuellt(st, def).map(function (x, i) { return i === 1 && x; })); zeige("pause"); }
  function fort() { modus = "spiel"; zeige(null); }
  document.addEventListener("visibilitychange", function () { if (document.hidden && art !== "online") pausieren(); });
  knopf("bFort", fort); knopf("bNeu", function () { modus = "spiel"; zeige(null); neu(); }); knopf("bEnde", function () { trenne(); menue(); });
  knopf("bWeiter", function () { trenne(); brief(naechstes()); });
  knopf("bKarte", function () { karte(); zeige("karte"); }); knopf("bTag", function () { brief(0, tagDef()); }); knopf("bSchrank", function () { schrank(); zeige("schrank"); }); knopf("bOnline", function () { zeige("online"); });
  knopf("bTon", function () { P.ton = !P.ton; S.an(P.ton); sichern(); start(); }); knopf("bFluch", function () { P.fluch = !P.fluch; sichern(); start(); S.spiel(P.fluch ? "gong" : "klick"); }); knopf("bLos", function () { if (art === "online" && rolle === "host" && !verbunden) { $("netzText").textContent = "Dein Partner ist noch nicht da."; zeige("online"); return; } los(briefDef); });
  function schliesse() {
    if (!$("online").hidden && netz && verbunden && rolle === "host") { zeige("karte"); return; }
    if (!$("online").hidden) { trenne(); status(""); }
    if (!$("karte").hidden && netz) { zeige("online"); return; }
    if (!$("brief").hidden && !tagLauf) { karte(); zeige("karte"); } else { start(); zeige("start"); } }
  [].forEach.call(document.querySelectorAll(".zu"), function (b) { b.onclick = function () { S.spiel("klick"); schliesse(); }; });
  knopf("bNaechstes", function () { if (tagLauf || nr >= D.level.length - 1) { menue(); karte(); zeige("karte"); } else { menueHinter(); brief(nr + 1); } }); knopf("bNochmal", function () { los(rohDef); }); knopf("bSiegKarte", function () { menue(); karte(); zeige("karte"); });
  function menueHinter() { modus = "menue"; document.body.className = "im-menue"; B.kamera.mode = "menue"; B.kamera.vers = innerWidth > 900 ? -4.4 : 0; S.musik("thema"); L = K.parse(D.menue); st = K.create(L); menueS = 0; menueT = 0; wege = [null, null]; B.lade(L, st, Math.min(5, +D.level[nr + 1].id[0]), true); }

  /* ---------- Koop über das Netz: der Gastgeber rechnet, jeder bewegt seine Figur selbst ---------- */
  var sendT = 0, snapT = 0;
  function senden(m, flott) { if (netz && verbunden) try { (flott && netz.sendFast ? netz.sendFast : netz.send).call(netz, m); } catch (e) {} }
  function schnapp(ev) { if (art === "online" && rolle === "host") senden({ k: "ev", l: ev, p: K.pack(st) }); }
  /* leer: Raum öffnen oder Code; warte: Code zeigen; suche: Gast wartet; da: verbunden */ function lage(x) { $("online").dataset.lage = x; $("bAbbruch").hidden = x === "leer"; $("bAbbruch").textContent = x === "suche" ? "Abbrechen" : "Raum verlassen"; $("onlineText").textContent = x === "leer" ? "Öffne einen Raum für euch oder gib den Code deines Partners ein." : rolle === "guest" ? "Du spielst Aqua und steuerst das Wasser." : "Du spielst Ember und steuerst das Feuer."; }
  function status(t) { $("netzText").textContent = t; $("netz").textContent = t; }
  function trenne() { $("hKarte").textContent = "Karte"; if (netz) { var n = netz; netz = null; try { n.close(); } catch (e) {} } verbunden = false; rolle = null; art = "solo"; $("netz").hidden = true; $("raum").hidden = true; lage("leer"); }
  function haenge(s, r) {
    netz = s; rolle = r; art = "online"; var gespielt = false; if (s.ready && s.ready.catch) s.ready.catch(function () {});
    s.onStatus(function (x) {
      if (netz !== s) return; if (x === "waiting") { $("code").textContent = s.code; $("raum").hidden = false; status("Schick den Code oder den Link und komm danach zurück in den Tempel."); }
      else if (x === "connected") { verbunden = gespielt = true; $("netz").hidden = true; $("raum").hidden = true; lage("da"); status("Verbunden. Weiter geht es auf der Karte."); if (r === "host") { S.spiel("seal"); if (modus === "spiel" || modus === "pause-netz") senden({ k: "level", d: tagLauf ? { tag: heute() } : { n: nr }, p: K.pack(st) }); else { karte(); $("hKarte").textContent = "Verbunden. Wähl ein Level"; zeige("karte"); } } else { status("Verbunden. Der Gastgeber wählt das Level."); } }
      else if (x === "lost") { verbunden = false; lage("suche"); status("Raum " + s.code + " · Verbindung wird wiederhergestellt …"); $("netz").hidden = modus === "menue"; }
      else if (x === "closed" && r === "host" && modus === "spiel" && gespielt) { trenne(); document.body.classList.remove("zwei"); aktiv = 0; B.aktiv = 0; anzeige(true); melde("Dein Partner ist weg. Du spielst allein weiter und kannst die Figur wechseln.", 6); }
      else if (x === "closed") { var da = modus !== "menue"; trenne(); if (da) menue("online"); else zeige("online"); $("netzText").textContent = s._netz ? "Raum " + s.code + " gefunden. Die Verbindung ist blockiert. Versuch es nach einem Netzwechsel erneut." : gespielt ? "Dein Partner hat den Raum verlassen. Öffne einen neuen oder gib einen Code ein." : s.grund || "Das hat nicht geklappt. Öffne einen neuen Raum oder prüf den Code."; }
      else if (x === "suche" && r === "guest") status(s._andererWeg ? "Raum " + s.code + " gefunden. Zweiter Verbindungsversuch …" : "Suche Raum " + s.code + " … Lass den Tempel auf beiden Geräten geöffnet.");
    });
    s.onMessage(function (m) { if (netz === s && m && m.k) empfang(m); });
  }
  function zahl(x) { return typeof x === "number" && isFinite(x); }
  function empfang(m) {
    if (rolle === "guest") {
      if (m.k === "level" && m.d) { var d; if (m.d.tag) { d = tagDef(); tagLauf = d; } else { nr = Math.max(0, Math.min(D.level.length - 1, m.d.n | 0)); d = D.level[nr]; tagLauf = null; } los(d, m.p); }
      else if (!st || modus === "menue") return;
      else if (m.k === "ev" || m.k === "snap") { var h = m.p.h[1], eig = st.h[1], nimm = h.tp !== eig.tp; var alt = st.h[0], ax = alt.x, ay = alt.y; K.unpack(L, st, m.p, nimm ? undefined : 1); if (!nimm) eig.cd = h.cd; if (!st.h[0].fly && Math.hypot(ax - st.h[0].x, ay - st.h[0].y) < 1.5) { st.h[0].zx = st.h[0].x; st.h[0].zy = st.h[0].y; st.h[0].x = ax; st.h[0].y = ay; } if (m.l) ereignisse(m.l); }
      else if (m.k === "ort" && zahl(m.x) && zahl(m.y) && !st.h[0].fly) { st.h[0].zx = m.x; st.h[0].zy = m.y; st.h[0].push = m.p; }
      else if (m.k === "ende") { menue("online"); $("netzText").textContent = "Der Gastgeber wählt das nächste Level."; }
    } else {
      if (!st || modus === "menue" || !L) return; var g = st.h[1];
      if (m.k === "ort") { if (m.tp === g.tp && !g.fly && zahl(m.x) && zahl(m.y) && K.free(L, st, 1, Math.round(m.x), Math.round(m.y)) && Math.hypot(m.x - g.x, m.y - g.y) < 3) { g.x = m.x; g.y = m.y; g.fx = +m.fx || 0; g.fy = +m.fy || 0; g.push = m.p; } }
      else if (m.k === "tun") { if (zahl(m.x) && Math.hypot(m.x - g.x, m.y - g.y) < 1.2 && !g.fly && K.free(L, st, 1, Math.round(m.x), Math.round(m.y))) { g.x = m.x; g.y = m.y; g.fx = +m.fx || 0; g.fy = +m.fy || 0; } tun(1); }
      else if (m.k === "schub" && Array.isArray(m.w) && m.w.length === 4 && m.w.every(zahl) && Math.hypot(m.w[0] - g.x, m.w[1] - g.y) < 1.8) schub(1, m.w);
      else if (m.k === "zurueck") rueck(); else if (m.k === "neu") neu();
    }
  }
  function raumAuf() { if (!window.MP || !window.Peer) return status("Online-Dienst fehlt. Bitte lade die Seite neu."); trenne(); var s = window.MP.host("tempelk1"); haenge(s, "host"); $("code").textContent = s.code; lage("warte"); $("raum").hidden = s.status !== "waiting"; status(s.status === "waiting" ? "Teile jetzt den Code." : "Raum wird geöffnet …"); var c = setInterval(function () { if (netz !== s) return clearInterval(c); $("code").textContent = s.code; }, 800); }
  knopf("bRaum", raumAuf);
  knopf("bLink", function () { var u = location.origin + "/tempel-kampagne.html?raum=" + $("code").textContent + (Q.get("mp") ? "&mp=" + Q.get("mp") : ""), f = function () { status("Link kopiert. Schick ihn deinem Partner."); }; if (navigator.share && grob) navigator.share({ title: "Tempel der Zwei", text: "Spiel mit mir!", url: u }).catch(function () {}); else if (navigator.clipboard) navigator.clipboard.writeText(u).then(f, function () { status(u); }); else status(u); });
  function beitreten(c) {
    c = String(c || "").trim().toUpperCase();
    if (!/^[A-Z]{4}$/.test(c)) { status("Der Code besteht aus vier Buchstaben."); $("codeFeld").focus(); return; }
    if (!window.MP || !window.Peer) return status("Online-Dienst fehlt. Bitte lade die Seite neu.");
    $("codeFeld").value = c;
    trenne(); status("Verbinde mit Raum " + c + " …");
    haenge(window.MP.join("tempelk1", c), "guest"); lage("suche");
  }
  knopf("bAbbruch", function () { trenne(); status(""); });
  $("beitritt").addEventListener("submit", function (e) { e.preventDefault(); S.wecken(); beitreten($("codeFeld").value); });

  /* ---------- Takt ---------- */
  function laufe(i, dt) { /* folgt wege[i]; wahr, wenn angekommen */
    var w = wege[i]; if (!w || !w.length) return true; var h = st.h[i], z = w[0], dx = z[0] - h.x, dy = z[1] - h.y, l = Math.hypot(dx, dy); if (l < 0.1) { w.shift(); return !w.length; } var v = Math.min(1, l / (K.SPEED * dt)); h.fx = dx / l; h.fy = dy / l; K.move(L, st, i, dx / l * v, dy / l * v, dt); w.t = (w.t || 0) + dt; if (w.t > 12) wege[i] = null; return false;
  }
  function geh(i, x, y) { wege[i] = K.weg(L, st, i, x, y); }
  /* kleine Vorführung hinter dem Menü */
  var SZENE = [function () { geh(0, 2, 2); geh(1, 3, 2); }, function () { K.act(L, st, 0); return 1.9; }, function () { geh(0, 7, 3); geh(1, 8, 3); }, function () { K.act(L, st, 0); return 1.6; }, function () { geh(0, 4, 4); geh(1, 5, 3); }, function () { K.act(L, st, 0); return 0.45; }, function () { K.act(L, st, 1); return 3.2; }, function () { st.on = {}; st.heat = {}; geh(1, 2, 2); geh(0, 3, 2); }, function () { K.act(L, st, 1); return 1.9; }, function () { geh(0, 6, 4); geh(1, 5, 4); }, function () { st.h.forEach(function (h) { h.fx = h.fy = 0; }); K.act(L, st, 1); return 2; }];
  function vorfuehrung(dt) { var a = laufe(0, dt), b = laufe(1, dt); menueT -= dt; if (a && b && menueT <= 0 && !st.h[0].fly && !st.h[1].fly) { menueT = (SZENE[menueS % SZENE.length]() || 0.25) + 0.1; menueS++; } K.tick(L, st, dt); st.won = false; var ev = st.ev; st.ev = []; ev.forEach(function (e) { B.ereignis(e); }); }
  function schritt(dt) {
    if (bereit > 0) { bereit -= dt; return; }
    var r = eingabe(), i, h, w;
    if (ruf && art === "solo") { var p = 1 - aktiv; ruf.t += dt; if (!ruf.p || ruf.t > 0.5) { ruf.t = 0; ruf.p = K.weg(L, st, p, Math.round(st.h[aktiv].x), Math.round(st.h[aktiv].y), 1); if (!ruf.p) { ruf = null; sage(p, "Da komme ich nicht hin."); } else wege[p] = ruf.p.length > 1 && Math.hypot(ruf.p[0][0] - st.h[p].x, ruf.p[0][1] - st.h[p].y) < 0.3 ? ruf.p.slice(1) : ruf.p; } if (ruf && laufe(p, dt)) { ruf = null; wege[p] = null; } }
    for (i = 0; i < 2; i++) { if (art === "online" && i !== ich()) continue; h = st.h[i]; var d = r[i]; if (Math.hypot(d[0], d[1]) > 0.05) { h.fx = d[0]; h.fy = d[1]; } else if (!(ruf && i !== aktiv)) { h.push = 0; continue; } else continue; w = K.move(L, st, i, d[0], d[1], dt); if (w) schub(i, w); }
    for (i = 0; i < 2; i++) if (puffer[i] > 0) { puffer[i] -= dt; if (K.target(L, st, i)) tun(i, true); else if (puffer[i] <= 0) S.spiel("tick"); }
    if (gast()) { var o = st.h[0]; if (o.zx !== undefined && !o.fly) { var f = 1 - Math.exp(-dt * 16); o.x += (o.zx - o.x) * f; o.y += (o.zy - o.y) * f; } if (o.fly) o.zx = undefined; K.tick(L, st, dt, true); st.ev = []; }
    else { K.tick(L, st, dt); if (st.ev.length) { var ev = st.ev; st.ev = []; schnapp(ev); ereignisse(ev); } }
    if (art === "online" && verbunden) { sendT -= dt; snapT -= dt; h = st.h[ich()]; if (sendT <= 0) { sendT = 0.055; if (!h.fly) senden({ k: "ort", x: h.x, y: h.y, fx: h.fx || 0, fy: h.fy || 0, p: h.push, tp: h.tp }, true); } if (rolle === "host" && snapT <= 0) { snapT = 0.4; senden({ k: "snap", p: K.pack(st) }); } }
  }
  var vorher = 0, dumpf = false;
  function bild(jetzt) {
    requestAnimationFrame(bild); var dt = Math.min(0.1, (jetzt - vorher) / 1000 || 0.016) * schnell; vorher = jetzt;
    if (dumpf !== (modus === "pause")) S.dumpf(dumpf = modus === "pause");
    if (modus === "pause") { B.bild(0.0001); return; }
    if (modus === "menue") vorfuehrung(Math.min(dt, 0.05)); else if (modus === "spiel" || modus === "pause-netz") { for (var n = Math.ceil(dt / 0.034), i = 0; i < n && !st.won; i++) schritt(dt / n); if (modus === "spiel") { anzeige(); } }
    B.bild(dt, !Q.has("blind")); if (modus === "spiel") blasen(dt);
  }
  function groesse() { B.groesse(innerWidth, innerHeight); } addEventListener("resize", groesse); groesse();
  document.addEventListener("pointerdown", S.wecken, { once: false }); S.an(P.ton); kleiden(); menue();
  if (Q.get("raum") || Q.get("gastgeber")) { zeige("online"); if (Q.get("gastgeber")) raumAuf(); else beitreten(Q.get("raum")); try { history.replaceState(null, "", location.pathname + (Q.get("mp") ? "?mp=" + Q.get("mp") : "")); } catch (e) {} }
  if (Q.get("level")) { nr = Math.max(0, D.level.findIndex(function (l) { return l.id === Q.get("level"); })); if (offen(nr)) brief(nr); }
  requestAnimationFrame(bild);
  window.__tk = { K: K, B: B, P: P, D: D, get L() { return L; }, get st() { return st; }, get modus() { return modus; }, get art() { return art; }, get bereit() { return bereit; }, set bereit(v) { bereit = v; }, set auto(f) { auto = f; }, get aktiv() { return ich(); }, rueck: rueck, get verbunden() { return verbunden; }, los: function (id) { nr = D.level.findIndex(function (l) { return l.id === id; }); tagLauf = null; los(D.level[nr]); }, tun: tun, wechsel: wechsel, tagDef: tagDef, setze: function (i, x, y) { var h = st.h[i]; h.x = x; h.y = y; h.safe = [x, y]; } };
})();
