/* Neon Jump · Kampagne: Steuerung. Tastatur für bis zu vier, Gamepads, Daumen am Handy; dazu die Bedienung der Menüs ohne Maus. */
(function (root) {
  "use strict";
  /* je Tastenbelegung: links, rechts, Sprung, Dash, unten (Stampfer), Geste */
  var TASTEN = {
    wasd: { l: ["KeyA"], r: ["KeyD"], s: ["KeyW", "Space"], d: ["KeyE", "KeyF", "ShiftLeft"], u: ["KeyS"], g: ["KeyQ"] },
    pfeile: { l: ["ArrowLeft"], r: ["ArrowRight"], s: ["ArrowUp"], d: ["Enter", "ShiftRight", "Slash"], u: ["ArrowDown"], g: ["Period", "ControlRight"] },
    ijkl: { l: ["KeyJ"], r: ["KeyL"], s: ["KeyI"], d: ["KeyO"], u: ["KeyK"], g: ["KeyU"] },
    num: { l: ["Numpad4"], r: ["Numpad6"], s: ["Numpad8"], d: ["Numpad0", "NumpadEnter"], u: ["Numpad5", "Numpad2"], g: ["Numpad7"] },
    alle: { l: ["KeyA", "ArrowLeft", "Numpad4"], r: ["KeyD", "ArrowRight", "Numpad6"], s: ["Space", "KeyW", "ArrowUp", "KeyK", "Numpad8"], d: ["ShiftLeft", "ShiftRight", "KeyX", "KeyJ", "Enter", "KeyE", "KeyF", "Numpad0"], u: ["KeyS", "ArrowDown", "Numpad5"], g: ["KeyQ", "KeyG"] }
  };
  root.JumpTasten = { wasd: { name: "WASD", s: "W", d: "E", u: "S", l: "A", r: "D", g: "Q" }, pfeile: { name: "Pfeiltasten", s: "↑", d: "Enter", u: "↓", l: "←", r: "→", g: "." }, ijkl: { name: "I J K L", s: "I", d: "O", u: "K", l: "J", r: "L", g: "U" }, num: { name: "Zahlenblock", s: "8", d: "0", u: "5", l: "4", r: "6", g: "7" }, alle: { name: "Tastatur", s: "Leertaste", d: "Shift", u: "↓", l: "←", r: "→", g: "Q" }, pad: { name: "Gamepad", s: "A", d: "X", u: "↓", l: "◀", r: "▶", g: "Y" }, tipp: { name: "Berührung", s: "rechts tippen", d: "Dash-Knopf", u: "nach unten wischen", l: "◀", r: "▶", g: "Geste" } };
  function leer() { return { l: 0, r: 0, s: 0, sn: 0, d: 0, u: 0, g: 0, zuletzt: 0 }; }
  root.JumpEingabe = function (o) {
    var I = { plaetze: ["alle"], modus: "menue", geraet: "tasten", tanz: false, links: false, an: true }, d = document, fl = o.flaeche, Z = {}, N = {}, P = [], tipp = { x: 0, s: 0, sn: 0, d: 0, u: 0, g: 0 }, finger = {};
    Object.keys(TASTEN).forEach(function (k) { Z[k] = leer(); for (var a in TASTEN[k]) TASTEN[k][a].forEach(function (c) { (N[c] = N[c] || []).push([k, a]); }); });
    function tat(n, a, b) { return o.tat ? o.tat(n, a, b) : false; } function geraet(g) { if (I.geraet !== g) { I.geraet = g; tat("geraet", g); } }
    function schreibt(e) { return /^(INPUT|TEXTAREA|SELECT)$/.test(e.target && e.target.tagName || "") && !/^(range|checkbox|radio|button)$/.test(e.target.type || ""); }

    /* ---------- Tastatur ---------- */
    function runter(e) {
      if (!I.an || e.ctrlKey && e.code !== "ControlRight" || e.metaKey || e.altKey) return; if (schreibt(e)) { if (e.code === "Escape") e.target.blur(); return; } var m = I.modus, l = N[e.code]; if (e.code !== "Tab") geraet("tasten");
      if (e.code === "Escape" || e.code === "KeyP" && m === "spiel") { if (!e.repeat) tat(m === "spiel" ? "pause" : m === "film" ? "ueberspringen" : "zurueck"); e.preventDefault(); return; }
      if (m === "film") { if (l && !e.repeat || e.code === "Enter") { tat("weiter"); e.preventDefault(); } return; }
      if (m === "menue") { var r = { ArrowUp: "auf", ArrowDown: "ab", ArrowLeft: "links", ArrowRight: "rechts", KeyW: "auf", KeyS: "ab", KeyA: "links", KeyD: "rechts" }[e.code]; if (r && !(e.target.type === "range" && /links|rechts/.test(r)) && tat("nav", r)) e.preventDefault(); return; }
      if (!l) { if (m === "beitritt" && e.code === "Enter") return; return; } e.preventDefault(); if (e.repeat) return;
      l.forEach(function (q) { var z = Z[q[0]], a = q[1]; z[a] = 1; if (a === "s") z.sn = 1; if (a === "l") z.zuletzt = -1; if (a === "r") z.zuletzt = 1; if (m === "beitritt" && q[0] !== "alle") tat("dabei", q[0], a); }); if (m === "spiel") tat("taste", e.code);
    }
    function hoch(e) { var l = N[e.code]; if (l) l.forEach(function (q) { var a = q[1]; if (a === "l" || a === "r" || a === "s") { var weiter = TASTEN[q[0]][a].some(function (c) { return c !== e.code && gedrueckt[c]; }); if (!weiter) Z[q[0]][a] = 0; } }); }
    var gedrueckt = {}; root.addEventListener("keydown", function (e) { gedrueckt[e.code] = 1; runter(e); }); root.addEventListener("keyup", function (e) { delete gedrueckt[e.code]; hoch(e); }); root.addEventListener("blur", function () { gedrueckt = {}; I.leeren(); });

    /* ---------- Gamepads ---------- */
    function pads() {
      var g = navigator.getGamepads ? navigator.getGamepads() : [], i, k, n = 0; for (i = 0; i < 4 && i < g.length; i++) {
        var q = g[i], z = P[i]; if (!q || !q.connected) { if (z) { P[i] = null; tat("padweg", "pad" + i); } continue; } n++; if (!z) { z = P[i] = leer(); z.b = []; z.x = 0; z.nav = 0; z.rich = ""; } var b = q.buttons, x = q.axes[0] || 0, y = q.axes[1] || 0; function an(j) { return !!(b[j] && (b[j].pressed || b[j].value > 0.4)); } function neu(j) { var a = an(j), v = z.b[j]; z.b[j] = a; return a && !v; }
        x = Math.abs(x) < 0.26 ? 0 : Math.sign(x) * Math.min(1, (Math.abs(x) - 0.14) / 0.5); if (an(14)) x = -1; if (an(15)) x = 1; z.x = x; var unten = y > 0.62 || an(13), nu = unten && !z.uv; z.uv = unten; var spr = neu(0), dash = [2, 5, 7].map(neu).some(Boolean), kreis = neu(1), ge = neu(3), pa = neu(9); z.s = an(0) ? 1 : 0;
        if (spr || dash || kreis || ge || pa || Math.abs(x) > 0.5 || nu) geraet("pad"); if (I.modus === "spiel") { if (spr) z.sn = 1; if (dash) z.d = 1; if (nu || kreis) z.u = 1; if (ge) z.g = 1; if (pa) tat("pause", "pad" + i); }
        else if (I.modus === "beitritt") { if (spr) tat("dabei", "pad" + i, "s"); if (kreis || nu) tat("dabei", "pad" + i, "u"); if (pa) tat("los"); var h = x < -0.5 ? "l" : x > 0.5 ? "r" : ""; if (h && h !== z.rich) tat("dabei", "pad" + i, h); z.rich = h; }
        else if (I.modus === "film") { if (spr) tat("weiter"); if (kreis || pa) tat("ueberspringen"); }
        else { if (spr) { k = d.activeElement; if (k && k.click && k !== d.body) k.click(); else tat("nav", "ab"); } if (kreis) tat("zurueck"); if (pa) tat("pause"); var r = y < -0.55 || an(12) ? "auf" : unten ? "ab" : x < -0.5 ? "links" : x > 0.5 ? "rechts" : "", t = performance.now(); if (r && (r !== z.rich || t > z.nav)) { z.nav = t + (r !== z.rich ? 360 : 120); tat("nav", r); } z.rich = r; }
      } I.pads = n;
    }
    I.ruettle = function (k, ms, i) { if (I.geraet === "tipp" && navigator.vibrate) { try { navigator.vibrate(ms); } catch (e) {} } var p = I.plaetze[i || 0], nr = p === "alle" ? P.findIndex(Boolean) : /^pad/.test(p || "") ? +p[3] : -1; if (nr < 0 || I.geraet !== "pad") return; try { var g = navigator.getGamepads()[nr], v = g && g.vibrationActuator; if (v && v.playEffect) v.playEffect("dual-rumble", { startDelay: 0, duration: ms * 1.6, weakMagnitude: k, strongMagnitude: k * 0.8 }).catch(function () {}); } catch (e) {} };

    /* ---------- Daumen: links ein Schieber, der dem Finger folgt, rechts überall Sprung, Knopf für Dash, nach unten wischen für den Stampfer ---------- */
    var sch = d.createElement("div"), kn = d.createElement("i"), da = d.createElement("button"), sp = d.createElement("div"); sch.className = "t-schieber"; sch.appendChild(kn); da.className = "t-dash"; da.type = "button"; da.setAttribute("aria-label", "Dash"); da.tabIndex = -1; da.innerHTML = '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M6 14h17M3 24h17M6 34h17M24 9l17 15-17 15z"/></svg>'; sp.className = "t-sprung"; sp.innerHTML = '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 40V14M11 25l13-14 13 14"/></svg>'; var tf = d.createElement("div"); tf.className = "tipp"; tf.hidden = true; tf.appendChild(sch); tf.appendChild(da); tf.appendChild(sp); fl.appendChild(tf); I.tippfeld = tf;
    function schieber(f) { if (!f) { sch.classList.remove("an"); return; } sch.classList.add("an"); sch.style.transform = "translate(" + Math.round(f.x0) + "px," + Math.round(f.y0) + "px)"; kn.style.transform = "translate(" + Math.round(Math.max(-40, Math.min(40, f.x - f.x0))) + "px,0)"; }
    function ort(e) { var b = fl.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top, b.width]; }
    fl.addEventListener("pointerdown", function (e) {
      if (!I.an || I.modus !== "spiel" || e.button > 0 || e.target.closest && e.target.closest("button:not(.t-dash)")) return; var m = e.pointerType === "mouse"; if (m && !I.tanz) return; if (!m) geraet("tipp"); e.preventDefault(); var q = ort(e), u = q[0] / q[2], f = { x: q[0], y: q[1], x0: q[0], y0: q[1], t: performance.now() }; if (I.links) u = 1 - u;
      if (I.tanz) { f.art = "s"; tipp.sn = 1; tipp.s++; } else if (e.target.closest && e.target.closest(".t-dash")) { f.art = "d"; tipp.d = 1; da.classList.add("an"); } else if (u < 0.45) { f.art = "x"; for (var k in finger) if (finger[k].art === "x") finger[k].art = "-"; tipp.x = 0; schieber(f); } else { f.art = "s"; tipp.sn = 1; tipp.s++; sp.classList.add("an"); }
      finger[e.pointerId] = f; try { fl.setPointerCapture(e.pointerId); } catch (x) {}
    });
    fl.addEventListener("pointermove", function (e) { var f = finger[e.pointerId]; if (!f) return; var q = ort(e), dy; f.x = q[0]; f.y = q[1]; if (f.art === "x") { var dx = f.x - f.x0; if (Math.abs(dx) > 44) { f.x0 = f.x - Math.sign(dx) * 44; dx = f.x - f.x0; } tipp.x = Math.abs(dx) < 7 ? 0 : Math.sign(dx) * Math.min(1, Math.abs(dx) / 24); dy = f.y - f.y0; if (dy > 52 && dy > Math.abs(dx) * 1.3 && !f.ab) { f.ab = 1; tipp.u = 1; } if (dy < 16) { f.ab = 0; if (dy < 0) f.y0 = f.y; } schieber(f); } else if (f.art === "s" && !I.tanz) { dy = f.y - f.y0; if (dy > 38 && dy > Math.abs(f.x - f.x0) * 1.1 && !f.ab) { f.ab = 1; tipp.u = 1; tipp.s = Math.max(0, tipp.s - 1); f.art = "-"; sp.classList.remove("an"); } } });
    function los(e) { var f = finger[e.pointerId]; if (!f) return; delete finger[e.pointerId]; if (f.art === "x") { tipp.x = 0; schieber(null); } if (f.art === "s") { tipp.s = Math.max(0, tipp.s - 1); sp.classList.remove("an"); } if (f.art === "d") da.classList.remove("an"); }
    fl.addEventListener("pointerup", los); fl.addEventListener("pointercancel", los); fl.addEventListener("contextmenu", function (e) { if (I.modus === "spiel") e.preventDefault(); }); fl.addEventListener("touchstart", function (e) { if (I.modus === "spiel" && e.cancelable && !(e.target.closest && e.target.closest("button:not(.t-dash)"))) e.preventDefault(); }, { passive: false });

    /* ---------- Abholen: einmal je Rechenschritt; Tastendrücke gelten genau einmal ---------- */
    function nimm(z) { var a = { x: z.x !== undefined ? z.x : 0, s: z.s, sn: z.sn, d: z.d, r: z.u, g: z.g }; if (z.x === undefined) a.x = z.l && z.r ? z.zuletzt : z.r - z.l; z.sn = z.d = z.u = z.g = 0; return a; }
    I.hol = function (i) {
      var p = I.plaetze[i], a; if (!p || I.modus !== "spiel") return { x: 0, s: false, sn: false, d: false, r: false, g: false };
      if (p === "alle") { a = nimm(Z.alle); [nimm(tipp)].concat(P.filter(Boolean).map(nimm)).forEach(function (b) { if (Math.abs(b.x) > Math.abs(a.x)) a.x = b.x; ["s", "sn", "d", "r", "g"].forEach(function (k) { a[k] = a[k] || b[k]; }); }); }
      else if (/^pad/.test(p)) a = P[+p[3]] ? nimm(P[+p[3]]) : nimm(leer()); else if (p === "tipp") a = nimm(tipp); else a = nimm(Z[p]); return { x: a.x, s: !!a.s, sn: !!a.sn, d: !!a.d, r: !!a.r, g: !!a.g };
    };
    I.leeren = function () { Object.keys(Z).forEach(function (k) { Z[k] = leer(); }); P.forEach(function (z) { if (z) z.sn = z.d = z.u = z.g = 0; }); tipp.x = tipp.s = tipp.sn = tipp.d = tipp.u = tipp.g = 0; finger = {}; schieber(null); da.classList.remove("an"); sp.classList.remove("an"); };
    I.stelle = function (m) { if (I.modus !== m) { I.leeren(); I.modus = m; } I.zeige(); }; I.zeige = function () { tf.hidden = !(I.geraet === "tipp" && I.modus === "spiel"); tf.classList.toggle("nur", !!I.tanz); tf.classList.toggle("links", !!I.links); };
    I.tick = function () { if (I.an) pads(); }; I.geste = function () { tipp.g = 1; }; I.taste = function (k) { var p = I.plaetze[0]; return root.JumpTasten[I.geraet === "tipp" ? "tipp" : I.geraet === "pad" ? "pad" : p === "alle" ? "alle" : p][k]; };
    if (root.matchMedia && root.matchMedia("(pointer:coarse)").matches && !root.matchMedia("(any-pointer:fine)").matches) I.geraet = "tipp"; return I;
  };
})(window);
