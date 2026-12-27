/* Prisma Rallye · Kampagne: Steuerung. Tastatur, Gamepad oder Daumen, immer ein Mensch je Gerät. Gas gibt das Kart von selbst. */
(function (root) {
  "use strict";
  var TASTEN = { l: ["KeyA", "ArrowLeft"], r: ["KeyD", "ArrowRight"], d: ["Space", "ShiftLeft", "ShiftRight", "KeyJ"], b: ["KeyS", "ArrowDown"], p: ["KeyE", "KeyX", "KeyK", "ControlRight", "ArrowUp", "KeyW"], x: ["KeyF", "Enter", "KeyQ", "KeyL"], h: ["KeyC"], g: ["KeyG"] }, N = {};
  Object.keys(TASTEN).forEach(function (a) { TASTEN[a].forEach(function (c) { N[c] = a; }); });
  root.RallyeTasten = { tasten: { d: "Leertaste", p: "E oder ↑", x: "F", l: "← →", b: "↓", g: "G" }, pad: { d: "R1 / RB", p: "X oder A", x: "L1 / LB", l: "Stick", b: "B", g: "–" }, tipp: { d: "Drift-Knopf", p: "Plus-Minus-Knopf", x: "Ding antippen", l: "links wischen", b: "nach unten ziehen", g: "Hup-Knopf" } };
  root.RallyeEingabe = function (o) {
    var I = { modus: "menue", geraet: "tasten", links: false, neigung: 1 }, d = document, fl = o.flaeche, z = {}, neu = {}, P = {}, finger = {}, lenkFinger = null, t = { x: 0, d: 0, b: 0 }, lenk = 0;
    function tat(n, a) { return o.tat ? o.tat(n, a) : false; } function geraet(g) { if (I.geraet !== g) { I.geraet = g; tat("geraet", g); I.zeige(); } }
    function schreibt(e) { return /^(INPUT|TEXTAREA|SELECT)$/.test(e.target && e.target.tagName || "") && !/^(range|checkbox|radio|button)$/.test(e.target.type || ""); }
    root.addEventListener("keydown", function (e) {
      if (e.metaKey || e.altKey || e.ctrlKey && e.code !== "ControlRight") return; if (schreibt(e)) { if (e.code === "Escape") e.target.blur(); return; } var m = I.modus, a = N[e.code]; if (e.code !== "Tab") geraet("tasten");
      if (e.code === "Escape" || e.code === "KeyP" && m === "spiel") { if (!e.repeat) tat(m === "spiel" ? "pause" : m === "film" ? "ueberspringen" : "zurueck"); e.preventDefault(); return; }
      if (m === "film") { if (!e.repeat && (a || e.code === "Enter")) { tat("weiter"); e.preventDefault(); } return; }
      if (m === "menue") { var r = { ArrowUp: "auf", ArrowDown: "ab", ArrowLeft: "links", ArrowRight: "rechts", KeyW: "auf", KeyS: "ab", KeyA: "links", KeyD: "rechts" }[e.code]; if (r && !(e.target.type === "range" && /links|rechts/.test(r)) && tat("nav", r)) e.preventDefault(); return; }
      if (!a) return; e.preventDefault(); if (e.repeat) return; z[e.code] = 1; neu[a] = 1; if (a === "l" || a === "r") z.zuletzt = a;
    });
    root.addEventListener("keyup", function (e) { delete z[e.code]; }); root.addEventListener("blur", function () { I.leeren(); });
    function an(a) { return TASTEN[a].some(function (c) { return z[c]; }); }

    /* ---------- Gamepad ---------- */
    function pad() {
      var l = navigator.getGamepads ? navigator.getGamepads() : [], q = null, i; for (i = 0; i < l.length; i++) if (l[i] && l[i].connected) { q = l[i]; break; } if (!q) { P = {}; return; } var b = q.buttons, x = q.axes[0] || 0, y = q.axes[1] || 0; P.b = P.b || [];
      function dr(j) { return !!(b[j] && (b[j].pressed || b[j].value > 0.35)); } function frisch(j) { var a = dr(j), v = P.b[j]; P.b[j] = a; return a && !v; }
      x = Math.abs(x) < 0.12 ? 0 : Math.sign(x) * Math.pow((Math.abs(x) - 0.12) / 0.88, 1.25); if (dr(14)) x = -1; if (dr(15)) x = 1; P.x = x; P.d = dr(5) || dr(7); P.br = dr(1) || dr(6); var A = frisch(0), B = frisch(1), X = frisch(2), Y = frisch(3), L = frisch(4), st = frisch(9); if (A || B || X || Y || L || st || P.d || Math.abs(x) > 0.5) geraet("pad");
      if (I.modus === "spiel") { if (A || X) neu.p = 1; if (L || Y) neu.x = 1; if (st) tat("pause"); } else if (I.modus === "film") { if (A) tat("weiter"); if (B || st) tat("ueberspringen"); }
      else { if (A) { var k = d.activeElement; if (k && k.click && k !== d.body) k.click(); else tat("nav", "ab"); } if (B) tat("zurueck"); var r = y < -0.55 || dr(12) ? "auf" : y > 0.55 || dr(13) ? "ab" : x < -0.5 ? "links" : x > 0.5 ? "rechts" : "", j = performance.now(); if (r && (r !== P.r || j > P.n)) { P.n = j + (r !== P.r ? 360 : 120); tat("nav", r); } P.r = r; }
    }
    I.ruettle = function (k, ms) { if (I.stumm) return; if (I.geraet === "tipp" && navigator.vibrate) try { navigator.vibrate(ms); } catch (e) {} if (I.geraet === "pad") try { var g = Array.prototype.filter.call(navigator.getGamepads(), Boolean)[0], v = g && g.vibrationActuator; if (v && v.playEffect) v.playEffect("dual-rumble", { startDelay: 0, duration: ms * 1.6, weakMagnitude: k, strongMagnitude: k * 0.8 }).catch(function () {}); } catch (e) {} };

    /* ---------- Daumen: links ein Schieber zum Lenken, rechts Drift, Polwechsel und Ding ---------- */
    var tf = d.createElement("div"); tf.className = "tipp"; tf.hidden = true; tf.innerHTML = '<div class="t-lenk"><i></i></div><button type="button" class="t-drift" data-t="d" tabindex="-1" aria-label="Drift"><b>Drift</b></button><button type="button" class="t-pol" data-t="p" tabindex="-1" aria-label="Pol wechseln"><b></b></button><button type="button" class="t-ding" data-t="x" tabindex="-1" aria-label="Ding benutzen"><b></b><em></em></button><button type="button" class="t-hupe" data-t="g" tabindex="-1" aria-label="Hupe"><b>Hup</b></button>'; fl.appendChild(tf); I.feld = tf; var le = tf.firstChild, kn = le.firstChild;
    function ort(e) { var b = fl.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top, b.width]; }
    fl.addEventListener("pointerdown", function (e) {
      if (I.modus !== "spiel" || e.pointerType === "mouse" || e.target.closest && e.target.closest("button:not([data-t])")) return; geraet("tipp"); e.preventDefault(); var q = ort(e), u = q[0] / q[2], k = e.target.closest && e.target.closest("[data-t]"), f = { x0: q[0], y0: q[1], a: "" }; if (I.links) u = 1 - u;
      if (k) { f.a = k.dataset.t; f.k = k; k.classList.add("an"); if (f.a === "d") t.d++; else neu[f.a] = 1; } else if (u < 0.5) { if (lenkFinger !== null) return; lenkFinger = e.pointerId; f.a = "l"; le.classList.add("an"); le.style.transform = "translate(" + Math.round(q[0]) + "px," + Math.round(q[1]) + "px)"; kn.style.transform = ""; } else { f.a = "d"; f.k = tf.querySelector(".t-drift"); f.k.classList.add("an"); t.d++; } finger[e.pointerId] = f; try { fl.setPointerCapture(e.pointerId); } catch (x) {}
    });
    fl.addEventListener("pointermove", function (e) { var f = finger[e.pointerId]; if (!f || f.a !== "l") return; var q = ort(e), w = 58, dx = q[0] - f.x0; if (Math.abs(dx) > w) { f.x0 = q[0] - Math.sign(dx) * w; dx = Math.sign(dx) * w; le.style.transform = "translate(" + Math.round(f.x0) + "px," + Math.round(f.y0) + "px)"; } t.x = Math.abs(dx) < 3.5 ? 0 : Math.sign(dx) * Math.pow((Math.abs(dx) - 3.5) / (w - 3.5), 1.15); t.b = q[1] - f.y0 > 75 ? 1 : 0; kn.style.transform = "translate(" + Math.round(dx) + "px,0)"; });
    function los(e) { var f = finger[e.pointerId]; if (!f) return; delete finger[e.pointerId]; if (f.k && !Object.keys(finger).some(function (id) { return finger[id].k === f.k; })) f.k.classList.remove("an"); if (f.a === "d") t.d = Math.max(0, t.d - 1); if (f.a === "l") { lenkFinger = null; t.x = 0; t.b = 0; le.classList.remove("an"); } } fl.addEventListener("pointerup", los); fl.addEventListener("pointercancel", los); fl.addEventListener("lostpointercapture", los); fl.addEventListener("contextmenu", function (e) { if (I.modus === "spiel") e.preventDefault(); });
    fl.addEventListener("touchstart", function (e) { if (I.modus === "spiel" && e.cancelable && !(e.target.closest && e.target.closest("button:not([data-t])"))) e.preventDefault(); }, { passive: false });

    /* einmal je Rechenschritt; Drücke gelten genau einmal. Tasten lenken weich ein, damit ein kurzer Druck wenig lenkt */
    I.hol = function () {
      if (I.modus !== "spiel") return {}; var l = an("l"), r = an("r"), soll = l && r ? (z.zuletzt === "l" ? -1 : 1) : r ? 1 : l ? -1 : 0, e; lenk += Math.max(-1, Math.min(1, soll - lenk)) * (soll === 0 ? 0.45 : soll * lenk < 0 ? 0.5 : 0.3); if (!soll && Math.abs(lenk) < 0.03) lenk = 0;
      e = { l: Math.abs(t.x) > Math.abs(lenk) ? t.x : lenk, d: an("d") || t.d > 0 || !!P.d, b: an("b") || !!t.b || !!P.br, p: !!neu.p, x: !!neu.x, g: !!neu.g, h: an("h") }; if (Math.abs(P.x || 0) > Math.abs(e.l)) e.l = P.x; neu = {}; return e;
    };
    I.leeren = function () { z = {}; neu = {}; t = { x: 0, d: 0, b: 0 }; finger = {}; lenkFinger = null; lenk = 0; le.classList.remove("an"); Array.prototype.forEach.call(tf.querySelectorAll(".an"), function (k) { k.classList.remove("an"); }); };
    I.stelle = function (m) { if (I.modus !== m) { I.leeren(); I.modus = m; } I.zeige(); }; I.zeige = function () { tf.hidden = !(I.geraet === "tipp" && I.modus === "spiel"); tf.classList.toggle("links", !!I.links); }; I.tick = pad; I.taste = function (k) { return root.RallyeTasten[I.geraet][k]; };
    if (root.matchMedia && root.matchMedia("(pointer:coarse)").matches && !root.matchMedia("(any-pointer:fine)").matches) I.geraet = "tipp"; return I;
  };
})(window);
