/* Prisma Rallye · Kampagne: Anzeige im Rennen. Platz, Runde, Zeit, Ding, Pol, Drift, Missionen, Übersichtskarte, Namen, Sprüche, Meldungen, Vorhang. */
(function (root) {
  "use strict";
  var Z = root.JumpZeichen, L = root.RallyeLaeufe, R = root.RallyeKern, d = document;
  function esc(x) { return String(x).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); } root.RallyeEsc = esc;
  function pfad(p) { return '<svg class="z" viewBox="0 0 48 48" aria-hidden="true" focusable="false">' + p + "</svg>"; }
  /* Zeichen für die Dinge aus den Kisten und für die Pole */
  var DING = root.RallyeDingZeichen = {
    schub: pfad('<path style="fill:#ffb03a" d="M24 3c9 9 13 19 12 30l7 8-12-2c-2 4-4 6-7 6s-5-2-7-6L5 41l7-8C11 22 15 12 24 3z"/><circle class="zd" cx="24" cy="20" r="5"/>'),
    drei: pfad('<g style="fill:#ffb03a"><path d="M13 14l6 13h-4v9h-5v-9H6zM24 4l7 15h-4v12h-6V19h-4zM36 14l6 13h-4v9h-5v-9h-4z"/></g>'),
    schild: pfad('<path style="fill:#7fe6ff" d="M24 4l17 6c1 16-5 28-17 35C12 38 6 26 7 10z"/><path class="zh" d="M24 10v28c-7-5-11-13-11-23z"/>'),
    blitz: pfad('<circle style="fill:#ffe14d" cx="24" cy="24" r="17"/><path class="zd" d="M27 11L16 26h7l-3 11 12-16h-7z"/>'),
    falle: pfad('<path style="fill:#ff7ac0" d="M24 4c4 0 5 9 8 11s12 0 13 4-7 7-8 11 3 12 0 14-10-5-13-5-10 7-13 5 1-10 0-14-9-7-8-11 10-2 13-4 4-11 8-11z"/><circle class="zd" cx="19" cy="24" r="2.600"/><circle class="zd" cx="29" cy="24" r="2.600"/>'),
    magnet: pfad('<path style="fill:#ff5b6e" d="M8 6h11v18a5 5 0 0 0 10 0V6h11v18a16 16 0 0 1-32 0z"/><path class="zh" d="M8 6h11v8H8zM29 6h11v8H29z"/>'),
    welle: pfad('<circle style="fill:#a98bff" cx="24" cy="24" r="19"/><circle class="zk" cx="24" cy="24" r="11"/><circle class="zd" cx="24" cy="24" r="4"/>'),
    jaeger: pfad('<path style="fill:#5ff0ff" d="M4 24l13-5v10zM10 12l12 4-6 6zM10 36l12-4-6-6z"/><path style="fill:#ffe14d" d="M30 7l5 11 12 1-9 8 3 12-11-6-11 6 3-12-9-8 12-1z"/>'),
    kette: pfad('<path style="fill:#ffe14d" d="M27 2L12 27h8l-4 19L34 19h-9z"/><path style="fill:#5ff0ff" d="M38 8l-8 13h5l-2 10 11-15h-6zM10 10L4 20h4l-1 8 8-11h-4z"/>')
  }; DING.drei2 = DING.drei1 = DING.drei;
  root.RallyePolZeichen = function (p) { return pfad(p ? '<path style="fill:#2fd8ff" d="M8 18h32v12H8z"/>' : '<path style="fill:#ff5b6e" d="M18 8h12v10h10v12H30v10H18V30H8V18h10z"/>'); };
  var KRISTALL = root.RallyeKristall = pfad('<path style="fill:#ffd84a" d="M24 3l13 15-13 27L11 18z"/><path class="zk" d="M11 18h26M24 3v15"/>');
  var STUFE = ["#8fd8ff", "#4fb8ff", "#ff9a2a", "#ff5fd8"];

  root.RallyeAnzeige = function (o) {
    var A = { an: false }, el = o.el, B = o.B, dom = {}, w = {}, lauf = null, ich = 0, namen = [], mz = [], sprueche = [], ansageT = 0, hinT = 0, zeile = [], laeuft = 0, kd = null, kt = 0;
    function neu(k, e, html, tag) { var n = d.createElement(tag || "div"); n.className = k; if (html) n.innerHTML = html; (e || el).appendChild(n); return n; }
    function setz(n, v, f) { if (w[n] === v) return false; w[n] = v; f(v); return true; } function text(e) { return function (v) { e.textContent = v; }; } function html(e) { return function (v) { e.innerHTML = v; }; } function zeig(e) { return function (v) { e.hidden = !v; }; }
    function stoss(e, k) { e.classList.remove(k); void e.offsetWidth; e.classList.add(k); }
    var hud = dom.hud = neu("r-hud"); hud.hidden = true; var li = neu("r-links", hud), re = neu("r-rechts", hud), mi = neu("r-mitte", hud);
    dom.platz = neu("r-platz", li); dom.pn = neu("", dom.platz, "1", "b"); dom.pv = neu("", dom.platz, "/8", "span"); var u = neu("r-unter", li); dom.runde = neu("r-pille", u); dom.kr = neu("r-pille r-kr", u, KRISTALL); dom.krz = neu("", dom.kr, "0", "b"); dom.pkt = neu("r-pille", u); dom.miss = neu("r-miss", li);
    var ro = neu("r-oben", re); dom.zeit = neu("r-pille r-zeit", ro, "0:00,00", "b"); dom.pause = neu("h-pause", ro, Z("pause"), "button"); dom.pause.type = "button"; dom.pause.setAttribute("aria-label", "Pause"); dom.pause.addEventListener("click", function () { o.pause(); });
    dom.karte = neu("r-karte", re, "", "canvas"); dom.karte.width = dom.karte.height = 300; dom.ding = neu("r-ding", mi); dom.dz = neu("", dom.ding, "", "i"); dom.dt = neu("r-taste", dom.ding, "", "kbd"); dom.res = neu("r-res", dom.ding, "", "em"); dom.res.hidden = true; dom.gabel = neu("r-gabel", hud); dom.gabel.hidden = true;
    dom.uhr = neu("r-uhr", mi, Z("uhr")); dom.uz = neu("", dom.uhr, "0", "b"); dom.boss = neu("h-boss", mi); dom.bn = neu("", dom.boss, "", "span"); dom.bp = neu("h-pips", dom.boss, "<i></i><i></i><i></i>");
    dom.fuss = neu("r-fuss", hud); dom.pol = neu("r-pol", dom.fuss, root.RallyePolZeichen(0)); dom.pt = neu("r-taste", dom.pol, "", "kbd"); dom.drift = neu("r-drift", dom.fuss, "<i></i><i></i><i></i>"); dom.kombo = neu("r-kombo", dom.fuss, "<b>Kombo</b>" + Z("stern") + Z("stern") + Z("stern")); dom.tempo = neu("r-tempo", dom.fuss, "<b>0</b><span>km/h</span>");
    dom.na = neu("h-namen", hud); dom.sp = neu("h-sprueche", hud); dom.hi = neu("h-hinweis", hud); dom.hi.hidden = true; dom.zahl = neu("r-zahl", hud); dom.zahl.hidden = true; dom.warn = neu("r-warn", hud, "Von hinten!"); dom.warn.hidden = true;
    dom.an = neu("r-ansage", el); dom.an.hidden = true; dom.me = neu("h-meldungen", el); dom.me.setAttribute("aria-live", "polite"); dom.vo = neu("vorhang r-vorhang", el, "<i></i><i></i><i></i><i></i><i></i>"); dom.vo.setAttribute("aria-hidden", "true"); A.dom = dom;

    A.lauf = function (l, z, i, na) {
      lauf = l; ich = i; w = {}; namen = na; dom.miss.innerHTML = ""; mz = l.mission.map(function (m) { var e = neu("", dom.miss, Z("stern") + "<span>" + esc(L.text(m)) + "</span><b></b>"); return { e: e, b: e.lastChild, m: m }; }); if (o.alt) mz.forEach(function (q, n) { q.e.classList.toggle("schon", !!(o.alt(l) >> n & 1)); });
      dom.platz.hidden = z.karts.length < 2; dom.pv.textContent = "/" + z.karts.length; dom.uhr.hidden = !z.uhr; dom.pkt.hidden = l.art !== "drift"; dom.runde.hidden = l.art === "jagd"; dom.zeit.hidden = l.art === "jagd"; dom.boss.hidden = l.art !== "chef"; if (l.art === "chef") dom.bn.textContent = L.GEBIETE[l.welt - 1].chef; dom.zahl.hidden = true; hinweis(""); hinT = 0;
      dom.na.innerHTML = ""; dom.namen = z.karts.map(function (k, j) { if (j === i) return null; var e = neu("h-name", dom.na, "<b>" + esc(na[j].name) + "</b>"); if (na[j].farbe) e.style.setProperty("--f", na[j].farbe); return e; }); sprueche.forEach(function (s) { s.remove(); }); sprueche = []; grund(z.S);
    };
    /* Übersichtskarte: die Bahn wird einmal gemalt, die Punkte darüber */
    function grund(S) {
      var i, x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (i = 0; i < S.n; i++) { x0 = Math.min(x0, S.x[i]); x1 = Math.max(x1, S.x[i]); z0 = Math.min(z0, S.z[i]); z1 = Math.max(z1, S.z[i]); } var k = 252 / Math.max(x1 - x0, z1 - z0), ox = 150 - (x0 + x1) / 2 * k, oz = 150 - (z0 + z1) / 2 * k, c = d.createElement("canvas"), g = c.getContext("2d"); c.width = c.height = 300; g.lineJoin = g.lineCap = "round"; g.beginPath(); for (i = 0; i < S.n; i += 2) g.lineTo(S.x[i] * k + ox, S.z[i] * k + oz); g.closePath(); g.strokeStyle = "#170d2b"; g.lineWidth = 25; g.stroke(); g.strokeStyle = "#fff6ff"; g.lineWidth = 13; g.stroke();
      var h = S.h[0], X = S.x[0] * k + ox, Y = S.z[0] * k + oz; g.beginPath(); g.moveTo(X - Math.cos(h) * 13, Y - Math.sin(h) * 13); g.lineTo(X + Math.cos(h) * 13, Y + Math.sin(h) * 13); g.strokeStyle = "#ff4457"; g.lineWidth = 7; g.stroke(); kd = { c: c, k: k, ox: ox, oz: oz };
    }
    var p = []; function karte(z) { var g = dom.karte.getContext("2d"); g.clearRect(0, 0, 300, 300); g.drawImage(kd.c, 0, 0); z.karts.map(function (k, i) { return i; }).sort(function (a, b) { return (a === ich ? 1 : 0) - (b === ich ? 1 : 0); }).forEach(function (i) { var k = z.karts[i], n = namen[i]; z.S.ort(k.s, k.q, p); g.beginPath(); g.arc(p[0] * kd.k + kd.ox, p[2] * kd.k + kd.oz, i === ich ? 15 : k.chef ? 14 : 10, 0, 7); g.fillStyle = i === ich ? "#ffd84a" : n.farbe || (k.chef ? "#ff4457" : "#a98bff"); g.fill(); g.lineWidth = 5; g.strokeStyle = "#170d2b"; g.stroke(); }); }
    A.zeige = function (an) { A.an = an; hud.hidden = !an; if (!an) { dom.an.hidden = true; ansageT = 0; } };

    A.tick = function (dt, z) {
      if (ansageT > 0 && (ansageT -= dt) <= 0) A.ansageWeg(); if (!A.an || !z) return; var k = z.karts[ich], t = Math.max(0, k.fertig || z.t), I = o.I;
      if (setz("platz", k.platz, function (v) { dom.pn.textContent = v; dom.platz.dataset.p = v; })) stoss(dom.platz, "pop"); setz("runde", "Runde " + Math.max(1, Math.min(z.runden, k.runde || 1)) + "/" + z.runden, text(dom.runde)); if (setz("kr", lauf.art === "jagd" ? k.zahl.kr : k.kr, text(dom.krz))) stoss(dom.kr, "pop"); setz("pkt", k.punkte + (k.topf > 5 ? " +" + Math.round(k.topf / 10) * 10 : "") + " Punkte", text(dom.pkt)); setz("zeit", L.uhr(Math.floor(t * 20) / 20).slice(0, -1), text(dom.zeit));
      setz("ding", k.ding || "", function (v) { dom.dz.innerHTML = v ? DING[v] : ""; dom.ding.classList.toggle("leer", !v); dom.ding.dataset.n = v === "drei" ? 3 : v === "drei2" ? 2 : v === "drei1" ? 1 : ""; if (v) stoss(dom.ding, "pop"); var q = I.feld && I.feld.querySelector(".t-ding"); if (q) { q.classList.toggle("leer", !v); q.firstChild.innerHTML = v ? DING[v] : ""; } });
      setz("res", k.res || "", function (v) { dom.res.hidden = !v; dom.res.innerHTML = v ? DING[v] : ""; var q = I.feld && I.feld.querySelector(".t-ding em"); if (q) q.innerHTML = v ? DING[v] : ""; });
      setz("komb", k.fertig ? 0 : R.komboStand(z, k), function (v) { dom.kombo.dataset.n = v; if (v) stoss(dom.kombo, "pop"); });
      setz("gabel", gabel(z, k), function (v) { dom.gabel.hidden = !v; if (v) { var a = '<b class="g-s">' + DING.schild + "Schild</b>", b = '<b class="g-t">' + DING.schub + "Turbo</b>"; dom.gabel.innerHTML = v < 0 ? a + b : b + a; } });
      setz("pol", k.pol, function (v) { dom.pol.firstChild.outerHTML = root.RallyePolZeichen(v); dom.pol.dataset.p = v; stoss(dom.pol, "pop"); var q = I.feld && I.feld.querySelector(".t-pol"); if (q) { q.dataset.p = v; q.firstChild.innerHTML = root.RallyePolZeichen(v); } }); setz("taste", I.geraet, function () { dom.pt.textContent = I.taste("p"); dom.dt.textContent = I.taste("x"); hud.dataset.g = I.geraet; });
      setz("falsch", naechste(z, k), function (v) { dom.pol.classList.toggle("ruf", !!v); var q = I.feld && I.feld.querySelector(".t-pol"); if (q) q.classList.toggle("ruf", !!v); });
      var st = k.drift ? k.stufe : 0, f = [0.5, 1.15, 1.95], n = k.drift ? (k.lade < f[0] ? k.lade / f[0] : k.lade < f[1] ? 1 + (k.lade - f[0]) / (f[1] - f[0]) : Math.min(3, 2 + (k.lade - f[1]) / (f[2] - f[1]))) : 0; setz("drift", Math.round(n * 12), function (v) { dom.drift.classList.toggle("an", v > 0); for (var i = 0; i < 3; i++) dom.drift.children[i].style.setProperty("--v", Math.max(0, Math.min(1, v / 12 - i))); }); setz("dfarbe", st, function (v) { dom.drift.style.setProperty("--f", STUFE[v]); }); setz("tempo", Math.round(k.v * 3.6 / 2) * 2, text(dom.tempo.firstChild));
      if (z.uhr || w.uhr) { setz("uhr", z.uhr < 10 ? z.uhr.toFixed(1).replace(".", ",") : Math.ceil(z.uhr) + "", text(dom.uz)); setz("eng", z.uhr < 6, function (v) { dom.uhr.classList.toggle("eng", v); }); }
      if (lauf.art === "chef") { var c = z.karts.filter(function (a) { return a.chef; })[0]; if (c && setz("leben", c.chef.leben, function (v) { for (var i = 0; i < 3; i++) dom.bp.children[i].className = i < v ? "" : "leer"; dom.boss.classList.toggle("tot", !v); })) stoss(dom.boss, "pop"); }
      mz.forEach(function (q, i) { var s = L.stand(q.m, k), m = q.m, b = "", da = 0; if (m[0] === "panzer") { s = [3 - z.karts.filter(function (a) { return a.chef; })[0].chef.leben, 3]; } if (s) { da = s[0] >= s[1] ? 1 : 0; b = da ? "" : s[0] + "/" + s[1]; } else if (m[0] === "platz") da = k.platz <= m[1] ? 2 : 0; else if (m[0] === "sauber") da = k.zahl.treffer || k.zahl.sturz ? -1 : 2; else if (m[0] === "ohne") da = k.zahl.falsch ? -1 : 2; else if (m[0] === "zeit") da = t > m[1] ? -1 : 2; else if (m[0] === "runde") da = k.bestrunde && k.bestrunde < m[1] ? 1 : 0; setz("mb" + i, b, text(q.b)); if (setz("md" + i, da, function (v) { q.e.classList.toggle("da", v === 1); q.e.classList.toggle("gut", v === 2); q.e.classList.toggle("weg", v < 0); }) && da === 1 && z.t > 1) { stoss(q.e, "pop"); if (o.ton) o.ton("mission"); } });
      if ((kt -= dt) <= 0) { kt = 0.06; karte(z); }
      dom.namen.forEach(function (e, i) { if (!e) return; var q = B.punkt(i, 2.9), an = q.da && q.fern > 6.5 && q.fern < 46 && z.karts[i].fall <= 0; if (an) e.style.transform = "translate(" + q.x.toFixed(1) + "px," + q.y.toFixed(1) + "px) scale(" + Math.max(0.62, Math.min(1.1, 14 / q.fern)).toFixed(2) + ")"; if (w["n" + i] !== an) { w["n" + i] = an; e.classList.toggle("an", an); } });
      var gef = z.geschosse.some(function (g) { return g.ziel === ich && g.i !== ich && k.s > g.s && k.s - g.s < 60; }); setz("warn", gef, zeig(dom.warn)); if (gef && o.ton && (A.wt = (A.wt || 0) - dt) <= 0) { A.wt = 0.3; o.ton("warnung"); }
      if (hinT > 0 && (hinT -= dt) <= 0) hinweis("");
    };
    /* Gabelung voraus: -1 Schild links, 1 Schild rechts */
    function gabel(z, k) { for (var i = 0; i < z.S.gabeln.length; i++) { var o = z.S.gabeln[i], x = z.S.mod(o.s - k.s); if (x < 115 && x > 4) return o.gabel; } return 0; }
    /* kommt bald ein Farbband, das nicht passt? */
    function naechste(z, k) { var S = z.S, a = Math.floor(S.mod(k.s) / 24), n = Math.ceil(S.lang / 24), i, j, f, r = 0; if (k.fall > 0) return 0; for (i = 0; i < 4 && !r; i++) { f = S.fach[(a + i) % n] || []; for (j = 0; j < f.length; j++) { var o = f[j], x = S.mod(o.s - k.s); if ((o.a === "band" || o.a === "tor") && x < 62 && k.q > o.q0 && k.q < o.q1 && !(k.vor[o.id] > z.t)) { r = o.p === k.pol ? 0 : 1; if (r) break; } } } return r; }

    /* Sprüche steigen über dem eigenen Kart auf */
    A.spruch = function (t, farbe, gross) { while (sprueche.length > 3) sprueche.shift().remove(); var pl = 0; while (sprueche.some(function (s) { return s.pl === pl; })) pl++; var e = neu("h-spruch" + (gross ? " gross" : ""), dom.sp, "<span></span>"), q = B.punkt(ich, 2.9); e.pl = pl; q.y -= pl * 46; e.firstChild.textContent = t; e.firstChild.style.setProperty("--f", farbe || "#fff"); e.style.transform = "translate(" + Math.max(120, Math.min(root.innerWidth - 120, q.x)).toFixed(0) + "px," + Math.max(120, q.y).toFixed(0) + "px)"; sprueche.push(e); setTimeout(function () { e.remove(); sprueche = sprueche.filter(function (s) { return s !== e; }); }, 1000); };
    A.zahl = function (t, farbe) { dom.zahl.hidden = false; dom.zahl.textContent = t; dom.zahl.style.setProperty("--f", farbe || "#fff"); stoss(dom.zahl, "pop"); clearTimeout(A.zt); A.zt = setTimeout(function () { dom.zahl.hidden = true; }, 1000); };
    function hinweis(t) { dom.hi.hidden = !t; if (t) { dom.hi.innerHTML = t; stoss(dom.hi, "an"); } } A.hinweis = function (t, s) { hinweis(t); hinT = s || 0; };
    /* Vorstellung vor dem Start */
    A.ansage = function (l, s) { var g = L.GEBIETE[l.welt - 1], a = L.ARTEN[l.art]; dom.an.hidden = false; dom.an.style.setProperty("--f", g.farbe); dom.an.innerHTML = '<p class="a-nr">' + esc(g.name) + " · " + esc(l.id === "tag" ? "Strecke des Tages" : l.id === "frei" ? root.RallyeStrecken[l.strecke].name : l.id) + "</p><h2>" + esc(l.name) + '</h2><p class="a-text"><b>' + esc(a[0]) + ".</b> " + esc(l.art === "chef" ? L.CHEFS[l.welt].satz : a[1]) + '</p><ul class="t-ziele">' + l.mission.map(function (m) { return "<li>" + Z("stern") + "<span>" + esc(L.text(m)) + "</span></li>"; }).join("") + "</ul>"; void dom.an.offsetWidth; dom.an.classList.add("an"); ansageT = s; };
    A.ansageWeg = function () { ansageT = 0; dom.an.classList.remove("an"); setTimeout(function () { if (ansageT <= 0) dom.an.hidden = true; }, 350); };
    A.meldung = function (titel, t, z) { zeile.push([titel, t, z]); schub(); };
    function schub() { if (laeuft > 1 || !zeile.length) return; laeuft++; var q = zeile.shift(), e = neu("meldung", dom.me, (q[2] && q[2][0] === "<" ? q[2] : Z(q[2] || "pokal")) + "<div><b>" + esc(q[0]) + "</b><span>" + esc(q[1]) + "</span></div>"); void e.offsetWidth; e.classList.add("an"); setTimeout(function () { e.classList.remove("an"); setTimeout(function () { e.remove(); laeuft--; schub(); }, 400); }, 3000); }
    /* fünf Farbbahnen wischen über das Bild; in der Mitte wechselt die Strecke */
    A.vorhang = function (farbe, f) { var v = dom.vo; ["#ff5b6e", "#ffd84a", farbe || "#a2ee4a", "#2fd8ff", "#a98bff"].forEach(function (c, i) { v.children[i].style.background = c; }); v.classList.remove("auf"); v.classList.add("zu"); setTimeout(function () { try { f(); } finally { setTimeout(function () { v.classList.remove("zu"); v.classList.add("auf"); setTimeout(function () { v.classList.remove("auf"); }, 520); }, 60); } }, root.RallyeSchnell ? 0 : 430); };
    return A;
  };
})(window);
