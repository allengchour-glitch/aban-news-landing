/* Nexus-Wacht · Kampagne: Steuerung. Tastatur und Maus, Gamepad oder Daumen, immer ein Mensch je Gerät. Gezielt wird von selbst; wer will, zielt von Hand. */
(function (root) {
  "use strict";
  var TASTEN = { l: ["KeyA", "ArrowLeft"], r: ["KeyD", "ArrowRight"], o: ["KeyW", "ArrowUp"], u: ["KeyS", "ArrowDown"], d: ["Space", "ShiftLeft", "ShiftRight"], k: ["KeyQ", "KeyF", "ControlRight"], e: ["KeyE", "Enter"], x: ["KeyX", "Delete"], w: ["KeyR"], g: ["KeyG"], n1: ["Digit1", "Numpad1"], n2: ["Digit2", "Numpad2"], n3: ["Digit3", "Numpad3"], n4: ["Digit4", "Numpad4"], n5: ["Digit5", "Numpad5"], v: ["KeyC"], z: ["KeyV"], pi: ["KeyT"] }, N = {};
  Object.keys(TASTEN).forEach(function (a) { TASTEN[a].forEach(function (c) { N[c] = a; }); });
  root.WachtTasten = { tasten: { l: "WASD", z: "Maus halten", d: "Leertaste", k: "Q", e: "E", x: "X", w: "R", n: "1 bis 5", c: "C", pi: "T" }, pad: { l: "Stick links", z: "Stick rechts", d: "R1 / RB", k: "Y oder R2", e: "A", x: "B", w: "Select", n: "Kreuz ← →", c: "Kreuz unten", pi: "Taste T am PC" }, tipp: { l: "links ziehen", z: "rechts ziehen", d: "Rolle", k: "Kraft", e: "Turm antippen", x: "Abbau antippen", w: "Welle antippen", n: "Turm antippen", c: "Portrait tippen", pi: "Marke-Knopf" } };
  root.WachtEingabe = function (o) {
    var I = { modus: "menue", geraet: "tasten", links: false }, d = document, fl = o.flaeche, z = {}, neu = {}, P = {}, finger = {}, t = { x: 0, y: 0, zx: 0, zy: 0 }, maus = { x: 0, y: 0, an: 0 };
    /* v2: Kamera-Zoom 0.8-1.4 (kleiner = näher). Die Bühne liest root.WachtZoom in kamera(). */
    I.zoom = 1; function zoomSetz(f) { I.zoom = Math.max(0.8, Math.min(1.4, I.zoom * f)); root.WachtZoom = I.zoom; } I.zoomSetz = zoomSetz; root.WachtZoom = 1;
    root.addEventListener("wheel", function (e) { if (I.modus !== "spiel" || e.ctrlKey) return; zoomSetz(e.deltaY < 0 ? 0.9 : 1.1); }, { passive: true });
    var pinch = {}, pinchD = 0; /* Pinch mit zwei Fingern auf der Spielfläche */
    fl.addEventListener("pointerdown", function (e) { if (e.pointerType === "touch") { pinch[e.pointerId] = [e.clientX, e.clientY]; var k = Object.keys(pinch); pinchD = k.length === 2 ? Math.hypot(pinch[k[0]][0] - pinch[k[1]][0], pinch[k[0]][1] - pinch[k[1]][1]) : 0; } });
    fl.addEventListener("pointermove", function (e) { if (e.pointerType !== "touch" || !pinch[e.pointerId]) return; pinch[e.pointerId] = [e.clientX, e.clientY]; var k = Object.keys(pinch); if (k.length !== 2 || !pinchD) return; var nd = Math.hypot(pinch[k[0]][0] - pinch[k[1]][0], pinch[k[0]][1] - pinch[k[1]][1]); if (nd > 0 && Math.abs(nd - pinchD) > 6) { zoomSetz(pinchD / nd); pinchD = nd; } });
    ["pointerup", "pointercancel"].forEach(function (n) { fl.addEventListener(n, function (e) { delete pinch[e.pointerId]; pinchD = 0; }); });
    function tat(n, a) { return o.tat ? o.tat(n, a) : false; } function geraet(g) { if (I.geraet !== g) { I.geraet = g; tat("geraet", g); I.zeige(); } }
    function schreibt(e) { return /^(INPUT|TEXTAREA|SELECT)$/.test(e.target && e.target.tagName || "") && !/^(range|checkbox|radio|button)$/.test(e.target.type || ""); }
    root.addEventListener("keydown", function (e) {
      if (e.metaKey || e.altKey || e.ctrlKey && e.code !== "ControlRight") return; if (schreibt(e)) { if (e.code === "Escape") e.target.blur(); return; } var m = I.modus, a = N[e.code]; if (e.code !== "Tab") geraet("tasten");
      if (e.code === "Escape" || e.code === "KeyP" && m === "spiel") { if (!e.repeat) tat(m === "spiel" ? "pause" : m === "film" ? "ueberspringen" : "zurueck"); e.preventDefault(); return; }
      if (m === "film") { if (!e.repeat && (a || e.code === "Enter")) { tat("weiter"); e.preventDefault(); } return; }
      if (m === "spiel" && e.code === "KeyC" && !e.repeat) { tat("zentrieren"); e.preventDefault(); return; } /* v2: C zentriert die Kamera sofort auf den eigenen Helden */
      if (m === "menue") { var r = { ArrowUp: "auf", ArrowDown: "ab", ArrowLeft: "links", ArrowRight: "rechts", KeyW: "auf", KeyS: "ab", KeyA: "links", KeyD: "rechts" }[e.code]; if (r && !(e.target.type === "range" && /links|rechts/.test(r)) && tat("nav", r)) e.preventDefault(); return; }
      if (!a) return; e.preventDefault(); if (e.repeat) return; z[e.code] = 1; neu[a] = 1;
    });
    root.addEventListener("keyup", function (e) { delete z[e.code]; }); root.addEventListener("blur", function () { I.leeren(); }); function an(a) { return TASTEN[a].some(function (c) { return z[c]; }); }

    /* ---------- Gamepad ---------- */
    function stick(x, y) { var l = Math.hypot(x, y); if (l < 0.16) return [0, 0]; var k = Math.min(1, (l - 0.16) / 0.76) / l; return [x * k, y * k]; }
    function pad() {
      var l = navigator.getGamepads ? navigator.getGamepads() : [], q = null, i; for (i = 0; i < l.length; i++) if (l[i] && l[i].connected) { q = l[i]; break; } if (!q) { P = {}; return; } var b = q.buttons, x = q.axes[0] || 0, y = q.axes[1] || 0; P.b = P.b || [];
      function dr(j) { return !!(b[j] && (b[j].pressed || b[j].value > 0.35)); } function frisch(j) { var a = dr(j), v = P.b[j]; P.b[j] = a; return a && !v; }
      P.l = stick(x, y); P.r = stick(q.axes[2] || 0, q.axes[3] || 0); var F = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13, 14, 15].reduce(function (a, j) { a[j] = frisch(j); return a; }, {}); for (i in F) if (F[i]) geraet("pad"); if (P.l[0] || P.l[1] || P.r[0] || P.r[1]) geraet("pad"); P.d = dr(5) || dr(4); P.k = dr(3) || dr(7);
      if (I.modus === "spiel") { if (F[5] || F[4]) neu.d = 1; if (F[3] || F[7]) neu.k = 1; if (F[0] || F[2]) neu.e = 1; if (F[1]) neu.x = 1; if (F[14]) neu.wl = 1; if (F[15]) neu.wr = 1; if (F[8]) neu.w = 1; if (F[12]) neu.g = 1; if (F[13]) tat("zentrieren"); if (F[9]) tat("pause"); /* v2: Pad zentriert mit Kreuz unten */ } else if (I.modus === "film") { if (F[0]) tat("weiter"); if (F[1] || F[9]) tat("ueberspringen"); }
      else { if (F[0]) { var k = d.activeElement; if (k && k.click && k !== d.body) k.click(); else tat("nav", "ab"); } if (F[1]) tat("zurueck"); var r = y < -0.55 || dr(12) ? "auf" : y > 0.55 || dr(13) ? "ab" : x < -0.55 || dr(14) ? "links" : x > 0.55 || dr(15) ? "rechts" : "", j = performance.now(); if (r && (r !== P.nr || j > P.n)) { P.n = j + (r !== P.nr ? 360 : 120); tat("nav", r); } P.nr = r; }
    }
    I.ruettle = function (k, ms) { if (I.stumm) return; if (I.geraet === "tipp" && navigator.vibrate) try { navigator.vibrate(ms); } catch (e) {} if (I.geraet === "pad") try { var g = Array.prototype.filter.call(navigator.getGamepads(), Boolean)[0], v = g && g.vibrationActuator; if (v && v.playEffect) v.playEffect("dual-rumble", { startDelay: 0, duration: ms * 1.6, weakMagnitude: k, strongMagnitude: k * 0.8 }).catch(function () {}); } catch (e) {} };

    /* ---------- Maus: halten zielt und schiesst dorthin ---------- */
    function ort(e) { var b = fl.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top, b.width]; } function knopf(e) { return e.target.closest && e.target.closest("button:not([data-t]),[data-klick]"); }
    root.addEventListener("pointermove", function (e) { if (e.pointerType !== "mouse") return; var q = ort(e); maus.x = q[0]; maus.y = q[1]; maus.da = 1; if (I.modus === "spiel" && (Math.abs(e.movementX) + Math.abs(e.movementY) > 2)) geraet("tasten"); });
    root.addEventListener("pointerup", function (e) { if (e.pointerType === "mouse" && e.button === 0) maus.an = 0; });

    /* ---------- Daumen: linke Hälfte läuft, rechte zielt; Rolle und Kraft als Knöpfe ---------- */
    var tf = d.createElement("div"); tf.className = "tipp"; tf.hidden = true; tf.innerHTML = '<div class="w-stick"><i></i></div><div class="w-stick zw"><i></i></div><button type="button" class="w-rolle" data-t="d" tabindex="-1" aria-label="Ausweichrolle"><b>Rolle</b><u></u></button><button type="button" class="w-kraft" data-t="k" tabindex="-1" aria-label="Kraft"><b></b><u></u></button>'; fl.appendChild(tf); I.feld = tf; var st = tf.querySelectorAll(".w-stick"), WEG = 54;
    fl.addEventListener("pointerdown", function (e) {
      if (I.modus !== "spiel" || knopf(e)) return; if (e.pointerType === "mouse") { if (e.button === 0) { maus.an = 1; e.preventDefault(); } if (e.button === 2) neu.d = 1; return; } geraet("tipp"); e.preventDefault(); var q = ort(e), u = q[0] / q[2], k = e.target.closest && e.target.closest("[data-t]"), f = { x0: q[0], y0: q[1], a: "" }; if (I.links) u = 1 - u;
      if (k) { f.a = k.dataset.t; f.k = k; k.classList.add("an"); neu[f.a] = 1; } else { f.a = u < 0.5 ? "l" : "z"; f.s = st[u < 0.5 ? 0 : 1]; f.s.classList.add("an"); f.s.style.transform = "translate(" + Math.round(q[0]) + "px," + Math.round(q[1]) + "px)"; f.s.firstChild.style.transform = ""; } finger[e.pointerId] = f; try { fl.setPointerCapture(e.pointerId); } catch (x) {}
    });
    fl.addEventListener("pointermove", function (e) { var f = finger[e.pointerId]; if (!f || !f.s) return; var q = ort(e), dx = q[0] - f.x0, dy = q[1] - f.y0, l = Math.hypot(dx, dy); if (l > WEG * 1.25) { f.x0 += dx * (1 - WEG * 1.25 / l); f.y0 += dy * (1 - WEG * 1.25 / l); f.s.style.transform = "translate(" + Math.round(f.x0) + "px," + Math.round(f.y0) + "px)"; dx = q[0] - f.x0; dy = q[1] - f.y0; l = Math.hypot(dx, dy); } var k = l < 7 ? 0 : Math.min(1, (l - 7) / (WEG - 14)) / l; if (f.a === "l") { t.x = dx * k; t.y = dy * k; } else { t.zx = dx * k; t.zy = dy * k; } k = Math.min(1, WEG / (l || 1)); f.s.firstChild.style.transform = "translate(" + Math.round(dx * k) + "px," + Math.round(dy * k) + "px)"; });
    function los(e) { var f = finger[e.pointerId]; if (!f) return; delete finger[e.pointerId]; if (f.k) f.k.classList.remove("an"); if (f.a === "l") t.x = t.y = 0; if (f.a === "z") t.zx = t.zy = 0; if (f.s) f.s.classList.remove("an"); } fl.addEventListener("pointerup", los); fl.addEventListener("pointercancel", los); fl.addEventListener("contextmenu", function (e) { if (I.modus === "spiel") e.preventDefault(); });
    fl.addEventListener("touchstart", function (e) { if (I.modus === "spiel" && e.cancelable && !knopf(e)) e.preventDefault(); }, { passive: false });

    /* einmal je Rechenschritt; Drücke gelten genau einmal */
    I.hol = function (held) {
      if (I.modus !== "spiel") return { x: 0, y: 0 }; var e = { x: (an("r") ? 1 : 0) - (an("l") ? 1 : 0), y: (an("u") ? 1 : 0) - (an("o") ? 1 : 0), zx: 0, zy: 0, d: !!neu.d, k: !!neu.k }, l = Math.hypot(e.x, e.y); if (l > 1) { e.x /= l; e.y /= l; }
      if (t.x || t.y) { e.x = t.x; e.y = t.y; } else if (P.l && (P.l[0] || P.l[1])) { e.x = P.l[0]; e.y = P.l[1]; } if (Math.hypot(t.zx, t.zy) > 0.3) { e.zx = t.zx; e.zy = t.zy; } else if (P.r && Math.hypot(P.r[0], P.r[1]) > 0.35) { e.zx = P.r[0]; e.zy = P.r[1]; } else if (maus.an && held && o.boden) { var b = o.boden(maus.x, maus.y), dx = b.x - held.x, dy = b.y - held.y, q = Math.hypot(dx, dy) || 1; e.zx = dx / q; e.zy = dy / q; }
      I.taten = neu; neu = {}; return e;
    };
    I.nimm = function () { var n = I.taten || {}; I.taten = null; return n; };
    I.leeren = function () { z = {}; neu = {}; I.taten = null; t = { x: 0, y: 0, zx: 0, zy: 0 }; finger = {}; maus.an = 0; Array.prototype.forEach.call(tf.querySelectorAll(".an"), function (k) { k.classList.remove("an"); }); };
    I.stelle = function (m) { if (I.modus !== m) { I.leeren(); I.modus = m; } I.zeige(); }; I.zeige = function () { tf.hidden = !(I.geraet === "tipp" && I.modus === "spiel"); tf.classList.toggle("links", !!I.links); }; I.tick = pad; I.taste = function (k) { return root.WachtTasten[I.geraet][k]; };
    if (root.matchMedia && root.matchMedia("(pointer:coarse)").matches && !root.matchMedia("(any-pointer:fine)").matches) I.geraet = "tipp"; return I;
  };
})(window);
