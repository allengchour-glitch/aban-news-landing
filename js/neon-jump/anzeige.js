/* Neon Jump · Kampagne: Anzeige im Level. Glimmer, Funken, Zeit, Endgegner, Truhe, Fluss, Namen im Koop, Sprüche, Meldungen, Vorhang.
   Schreibt nur ins Dokument, wenn sich etwas geändert hat. */
(function (root) {
  "use strict";
  var Z = root.JumpZeichen, K = root.JumpKern;
  function uhr(t, fein) { var m = Math.floor(t / 60), s = t - m * 60; return m + ":" + (s < 10 ? "0" : "") + (fein ? s.toFixed(2) : Math.floor(s)); }
  function esc(x) { return String(x).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  root.JumpUhr = uhr; root.JumpEsc = esc;

  root.JumpAnzeige = function (o) {
    var d = document, B = o.B, A = { an: false }, el = o.el, dom = {}, w = {}, L = null, na = [], sprueche = [], ansageT = 0, zeile = [], laeuft = 0;
    function neu(k, e, html, tag) { var n = d.createElement(tag || "div"); n.className = k; if (html) n.innerHTML = html; (e || el).appendChild(n); return n; }
    /* nur schreiben, was neu ist */
    function setz(n, v, f) { if (w[n] === v) return false; w[n] = v; f(v); return true; }
    function text(e) { return function (v) { e.textContent = v; }; } function klasse(e, k) { return function (v) { e.classList.toggle(k, !!v); }; }
    function stoss(e, k) { e.classList.remove(k); void e.offsetWidth; e.classList.add(k); }

    var hud = dom.hud = neu("hud"); hud.hidden = true;
    var li = neu("h-l", hud), mi = neu("h-m", hud), re = neu("h-r", hud); dom.gl = [0, 1, 2].map(function () { return null; });
    dom.glr = neu("h-glimmer", li); dom.glr.setAttribute("aria-label", "Glimmer"); dom.gl = [0, 1, 2].map(function () { return neu("h-g", dom.glr, Z("glimmer"), "i"); });
    dom.fu = neu("h-funken", li, Z("funke")); dom.fuz = neu("", dom.fu, "0", "b"); dom.fl = neu("h-fluss", li, "<span>Fluss</span>"); dom.flz = neu("", dom.fl, "0", "b"); dom.flb = neu("", neu("h-flb", dom.fl), "", "i"); dom.fl.hidden = true;
    dom.bo = neu("h-boss", mi); dom.bon = neu("", dom.bo, "", "span"); dom.bop = neu("h-pips", dom.bo); dom.fr = neu("h-frist", mi, Z("truhe")); dom.frz = neu("", dom.fr, "", "b"); dom.ko = neu("h-koenig", mi, Z("funke") + "<span>Doppelt</span>"); dom.kob = neu("", neu("h-kob", dom.ko), "", "i"); dom.ta = neu("h-takt", mi, Z("note")); dom.taz = neu("", dom.ta, "0", "b"); dom.we = neu("h-weite", mi); dom.wez = neu("", dom.we, "0", "b"); neu("", dom.we, " m", "span"); dom.weg = neu("h-weg", mi); dom.wegf = neu("", dom.weg, "", "i"); dom.wegp = [];
    [dom.bo, dom.fr, dom.ko, dom.ta, dom.we, dom.weg].forEach(function (e) { e.hidden = true; });
    dom.ze = neu("h-zeit", re, "0:00", "span"); dom.pa = neu("h-pause", re, Z("pause"), "button"); dom.pa.type = "button"; dom.pa.setAttribute("aria-label", "Pause"); dom.pa.addEventListener("click", function () { o.pause(); });
    dom.na = neu("h-namen", hud); dom.sp = neu("h-sprueche", hud); dom.hi = neu("h-hinweis", hud); dom.hi.hidden = true;
    dom.an = neu("h-ansage", el); dom.an.hidden = true; dom.me = neu("h-meldungen", el); dom.me.setAttribute("aria-live", "polite"); dom.vo = neu("vorhang", el, "<i></i><i></i><i></i><i></i><i></i>"); dom.vo.setAttribute("aria-hidden", "true");
    A.dom = dom; A.pause = dom.pa;

    /* ---------- neues Level ---------- */
    A.level = function (lv, z) {
      L = lv; w = {}; z = z || {}; var i; for (i = 0; i < 3; i++) { dom.gl[i].className = "h-g" + (L.k[i] && L.k[i].schon ? " schon" : ""); dom.gl[i].hidden = !L.k[i]; } dom.glr.hidden = !L.k.length;
      dom.bo.hidden = !L.boss || z.jagd; if (L.boss && !z.jagd) { dom.bon.textContent = (z.boss || "") + (L.wild ? " · Sturm" : ""); dom.bop.innerHTML = ""; for (i = 0; i < L.boss.hp; i++) neu("", dom.bop, "", "i"); dom.bo.classList.remove("tot"); } dom.fr.hidden = !L.frist; dom.ta.hidden = !L.tanz; dom.we.hidden = !z.jagd; dom.ko.hidden = true; dom.fl.hidden = true; dom.fl.className = "h-fluss"; dom.fr.classList.remove("eng", "weg");
      /* Fortschritt: Laternen als Punkte auf der Strecke */
      dom.weg.hidden = !!z.jagd; dom.wegp.forEach(function (e) { e.remove(); }); dom.wegp = L.c.map(function (c) { var e = neu("", dom.weg, "", "b"); e.style.left = anteil(c[0]) * 100 + "%"; return e; }); hinweis("");
    };
    /* kleine Gesichter zeigen auf der Strecke, wer wo ist: l = [{html, farbe}] */
    A.koepfe = function (l) { (dom.kp || []).forEach(function (e) { e.remove(); }); dom.kp = l.map(function (q) { var e = neu("", dom.weg, q.html, "u"); if (l.length > 1) e.style.setProperty("--k", q.farbe); return e; }); };
    function anteil(x) { return Math.max(0, Math.min(1, (x - L.start[0]) / (L.ziel[0] - L.start[0]))); }
    A.zeige = function (an) { A.an = an; hud.hidden = !an; if (!an) { dom.an.hidden = true; ansageT = 0; } };

    /* ---------- je Bild: z = {fluss, flussRest 0..1, takt, geh, ohneZeit} ---------- */
    A.tick = function (dt, st, z) {
      if (ansageT > 0 && (ansageT -= dt) <= 0) { dom.an.classList.remove("an"); setTimeout(function () { if (ansageT <= 0) dom.an.hidden = true; }, 350); } if (!A.an || !st) return; var i, h = st.h;
      setz("fu", st.p, function (v) { dom.fuz.textContent = v; }); setz("ze", uhr(st.geh), text(dom.ze));
      for (i = 0; i < 3; i++) if (L.k[i]) setz("gl" + i, st.kern.indexOf(i) >= 0, (function (e) { return function (v) { e.classList.toggle("da", v); if (v) stoss(e, "pop"); }; })(dom.gl[i]));
      if (st.kg > 0) { setz("ko", true, function () { dom.ko.hidden = false; hud.classList.add("koenig"); }); dom.kob.style.transform = "scaleX(" + Math.max(0, st.kg / 5).toFixed(3) + ")"; } else setz("ko", false, function () { dom.ko.hidden = true; hud.classList.remove("koenig"); });
      if (st.boss && !dom.bo.hidden) setz("hp", st.boss.hp, function (v) { var l = dom.bop.children; for (var j = 0; j < l.length; j++) l[j].className = j < v ? "" : "leer"; dom.bo.classList.toggle("tot", v <= 0); if (w.hpAlt !== undefined && v < w.hpAlt) stoss(dom.bo, "pop"); w.hpAlt = v; });
      if (L.frist) { var r = Math.max(0, L.frist - st.geh); setz("fr", st.zu ? "weg" : r < 10 ? r.toFixed(1) : String(Math.ceil(r)), text(dom.frz)); setz("eng", r < 10 && !st.won && !st.zu, klasse(dom.fr, "eng")); setz("frw", st.zu, klasse(dom.fr, "weg")); }
      if (L.tanz) setz("ta", z.reihe || 0, function (v) { dom.taz.textContent = v; if (v) stoss(dom.ta, "pop"); }); if (!dom.we.hidden) setz("we", z.weite || 0, text(dom.wez));
      if (!dom.weg.hidden) { var x = 0; h.forEach(function (q) { if (!q.fort && !(q.tot > 0)) x = Math.max(x, q.x); }); if (x) dom.wegf.style.transform = "scaleX(" + anteil(x).toFixed(3) + ")"; (dom.kp || []).forEach(function (e, i) { var q = h[i]; if (q) setz("kp" + i, q.fort ? -1 : (anteil(q.x) * 100).toFixed(1), function (v) { e.style.display = v < 0 ? "none" : ""; e.style.left = v + "%"; }); }); setz("ck", st.ckn, function (v) { dom.wegp.forEach(function (e, j) { e.classList.toggle("an", j <= v); }); }); }
      setz("fl", z.fluss || 0, function (v) { dom.fl.hidden = v < 5; dom.flz.textContent = v; var s = v >= 60 ? 3 : v >= 40 ? 2 : v >= 20 ? 1 : 0; setz("fls", s, function (q) { dom.fl.className = "h-fluss s" + q; stoss(dom.fl, "pop"); }); }); if (z.fluss >= 5) dom.flb.style.transform = "scaleX(" + Math.max(0, z.flussRest).toFixed(2) + ")";
      namen(dt, st, z); for (i = sprueche.length - 1; i >= 0; i--) { var s = sprueche[i]; s.t -= dt; if (s.t <= 0) { s.e.remove(); sprueche.splice(i, 1); } else { var q = B.bild(s.x, s.y); s.e.style.transform = "translate(" + Math.round(q[0]) + "px," + Math.round(q[1]) + "px)"; } }
    };

    /* ---------- Namen über den Köpfen, Pfeile am Rand ---------- */
    A.namen = function (l) { dom.na.innerHTML = ""; na = (l || []).map(function (n) { var e = neu("h-name", dom.na); e.style.setProperty("--f", n.farbe); e.innerHTML = "<b></b><i></i>"; e.firstChild.textContent = n.name; return { e: e, t: 5, x: 0 }; }); };
    A.zeigeNamen = function (t) { na.forEach(function (n) { n.t = Math.max(n.t, t || 3); }); };
    function namen(dt, st, z) {
      if (!na.length) return; var bw = el.clientWidth, bh = el.clientHeight; na.forEach(function (n, i) {
        var h = st.h[i], a = B.akt[i]; if (!h || !a || h.fort || h.tot > 0 || st.won) { if (!n.w) { n.w = 1; n.e.className = "h-name"; } return; } n.w = 0; n.t -= dt; var p = B.bild(a.x + a.ver, a.y + 1.35), aus = p[0] < 6 || p[0] > bw - 6 || p[1] < -10 || p[1] > bh + 10, x = Math.max(34, Math.min(bw - 34, p[0])), y = Math.max(74, Math.min(bh - 40, p[1])), an = aus || n.t > 0 || h.blase;
        n.e.className = "h-name" + (an ? " an" : "") + (aus ? " rand" : "") + (h.blase ? " blase" : "") + (z.eigen === i ? " ich" : ""); n.e.style.transform = "translate(" + Math.round(x) + "px," + Math.round(y) + "px)"; if (aus) n.e.lastChild.style.transform = "rotate(" + Math.atan2(p[1] - y, p[0] - x).toFixed(2) + "rad)";
      });
    }

    /* ---------- Sprüche im Bild: kurz, gross, an einem Ort der Welt ---------- */
    A.spruch = function (x, wx, wy, farbe, k) { if (sprueche.length > 5) { sprueche[0].e.remove(); sprueche.shift(); } var e = neu("h-spruch" + (k ? " " + k : ""), dom.sp); e.innerHTML = "<span></span>"; e.firstChild.textContent = x; e.style.setProperty("--f", farbe || "#fff"); var q = B.bild(wx, wy); e.style.transform = "translate(" + Math.round(q[0]) + "px," + Math.round(q[1]) + "px)"; sprueche.push({ e: e, t: 0.95, x: wx, y: wy }); };
    /* Hinweis am unteren Rand, solange er gilt */
    function hinweis(x) { if (w.hi === x) return; w.hi = x; dom.hi.hidden = !x; dom.hi.innerHTML = x || ""; if (x) stoss(dom.hi, "an"); } A.hinweis = hinweis;

    /* Titel des Levels als Karte, ohne das Spiel aufzuhalten */
    A.ansage = function (q) { dom.an.hidden = false; dom.an.className = "h-ansage"; dom.an.style.setProperty("--f", q.farbe || "#5ff0ff"); dom.an.innerHTML = '<p class="a-nr">' + esc(q.nr) + '</p><h2>' + esc(q.name) + "</h2>" + (q.text ? '<p class="a-text">' + esc(q.text) + "</p>" : "") + (q.tasten ? '<p class="a-tasten">' + q.tasten + "</p>" : ""); void dom.an.offsetWidth; dom.an.classList.add("an"); ansageT = q.dauer || 3.6; };
    A.ansageWeg = function () { if (ansageT > 0.05) ansageT = 0.05; };

    /* ---------- Meldungen am Rand, eine nach der anderen ---------- */
    A.meldung = function (zeichen, titel, x, ton) { zeile.push([zeichen, titel, x, ton]); if (!laeuft) naechste(); };
    function naechste() { var q = zeile.shift(); if (!q) { laeuft = 0; return; } laeuft = 1; var e = neu("meldung", dom.me, Z(q[0]) + "<div><b></b><span></span></div>"); e.querySelector("b").textContent = q[1]; e.querySelector("span").textContent = q[2] || ""; if (q[3] && o.ton) o.ton(q[3]); void e.offsetWidth; e.classList.add("an"); setTimeout(function () { e.classList.remove("an"); setTimeout(function () { e.remove(); }, 400); naechste(); }, zeile.length ? 1900 : 2900); }

    /* ---------- Vorhang: fünf Lichtschienen wischen über das Bild ---------- */
    var vt = 0; A.vorhang = function (zu, fertig) { clearTimeout(vt); dom.vo.className = "vorhang " + (zu ? "zu" : "auf"); A.zu = zu; if (o.ton) o.ton(zu ? "wusch" : "wusch", 0.35); vt = setTimeout(function () { if (!zu) dom.vo.className = "vorhang"; if (fertig) fertig(); }, zu ? 420 : 460); };
    A.farben = function (l) { [].forEach.call(dom.vo.children, function (e, i) { e.style.background = l[i % l.length]; }); };
    return A;
  };
})(window);
