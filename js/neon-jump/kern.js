/* Neon Jump · Kampagne: Regeln. Läuft ohne Browser in festen Schritten von 1/60 s; alles hängt nur an Zustand und Eingabe.
   y zeigt nach oben, ein Held ist von der Mitte aus HW breit und HH hoch. */
(function (root, f) { if (typeof module === "object" && module.exports) module.exports = f(); else root.JumpKern = f(); })(typeof window === "object" ? window : globalThis, function () {
  "use strict";
  var DT = 1 / 60, HW = 0.4, HH = 0.7, LAUF = 11.5, ACC = 95, LUFT = 62, REIB = 90, GRAV = 54, SPRUNG = 19.4, SPRUNG2 = 17.6, FALL = -27, GLEIT = -4.6, WAND = -5.5, DASH = 26, DASHT = 0.17, SCHIENE = 17, FANG = 1.05, SEIL = 3.5, STAMPF = -38, BPM = 112, TAKT = 60 / BPM * 4;

  /* ---------- Orte, die nur von der Zeit abhängen ---------- */
  function lage(p, t) { if (!p.mv) return [p.x, p.y]; var m = p.mv, w = (t / m.per + (m.off || 0)) * 6.28318; return m.kreis ? [p.x + Math.cos(w) * m.kreis, p.y + Math.sin(w) * m.kreis] : [p.x + Math.sin(w) * (m.dx || 0), p.y + Math.sin(w) * (m.dy || 0)]; }
  /* Taktplatten: Gruppe 0 und 1 wechseln sich ab, etwa 0,35 s überlappend */
  function an(p, t) { if (p.takt === undefined) return true; var f = (t % (2 * TAKT)) / TAKT; f = p.takt ? (f + 1) % 2 : f; return f < 1.16; }
  function laserAn(l, t) { var f = ((t / l.per + (l.off || 0)) % 1 + 1) % 1; return f < l.teil; }
  /* Gegner: krabbler und igel laufen hin und her, flatter schweben. Ergebnis [x, y der Mitte, Richtung] */
  function gegner(o, t) { if (o.mv) { var q = lage(o, t); return [q[0], q[1], -1]; } if (!o.w) return [o.x, o.y + 0.5, -1]; var f = ((t * o.v / (2 * o.w) + (o.off || 0)) % 1 + 1) % 1; return [o.x + o.w * (f < 0.5 ? f * 2 : 2 - f * 2), o.y + 0.5 + (o.art === "springer" ? Math.abs(Math.sin(f * 12.566)) * 1.05 : 0), f < 0.5 ? 1 : -1]; }

  /* ---------- Lichtschienen: gleichmässig abgetastete Kurven ---------- */
  function punkt(r, k) { var s = r.s, n = s.length / 2 - 1, u = Math.max(0, Math.min(1, k)) * n, i = Math.min(n - 1, Math.floor(u)), f = u - i; return [s[i * 2] + (s[i * 2 + 2] - s[i * 2]) * f, s[i * 2 + 1] + (s[i * 2 + 3] - s[i * 2 + 1]) * f]; }
  function richtung(r, k) { var a = punkt(r, k - 0.6 / r.l), b = punkt(r, k + 0.6 / r.l), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; }
  function taste(r) { if (r.s) return; /* aus a, b, arch oder einer Punktliste eine Kurve mit gleichen Abständen */
    var p = r.pkt, i, l = [0]; if (!p) { p = []; for (i = 0; i <= 80; i++) { var k = i / 80; p.push([r.a[0] + (r.b[0] - r.a[0]) * k, r.a[1] + (r.b[1] - r.a[1]) * k + Math.sin(k * Math.PI) * r.arch]); } }
    for (i = 1; i < p.length; i++) l.push(l[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); r.l = l[l.length - 1]; var n = Math.ceil(r.l / 0.5), s = [], j = 1; for (i = 0; i <= n; i++) { var z = r.l * i / n; while (j < p.length - 1 && l[j] < z) j++; var f = (z - l[j - 1]) / (l[j] - l[j - 1] || 1); s.push(p[j - 1][0] + (p[j][0] - p[j - 1][0]) * f, p[j - 1][1] + (p[j][1] - p[j - 1][1]) * f); }
    r.s = s; r.a = [s[0], s[1]]; r.b = [s[s.length - 2], s[s.length - 1]];
  }

  /* ---------- Zustand ---------- */
  function held(L, i, n) { return { x: L.start[0] + (L.auto ? 0 : i * (n > 2 ? 1.15 : 1.4)), y: L.start[1] + HH, vx: 0, vy: 0, gr: 0, coy: 0, buf: 0, jumps: 0, dash: 0, dashOk: 1, dashD: 1, cd: 0, r: -1, rt: 0, rl: 0, wand: 0, wl: 0, dir: 1, tot: 0, blase: 0, ziel: 0, frei: 0, auf: -1, halt: 0, tode: 0, gl: 0, sp: [], sk: 0, tz: 0, vor: 0, hl: 0, dop: 0, note: 0, hk: -1, ha: 0, hw: 0, hs: 0, hc: 0, stp: 0, fort: 0 }; }
  /* zahl: ein bis vier Helden (true zählt als zwei) */
  function neu(L, zahl) { var hs = [], n = zahl === true ? 2 : Math.max(1, Math.min(4, zahl || 1)); for (var i = 0; i < n; i++) hs.push(held(L, i, n)); return { t: 0, h: hs, kern: [], muenz: {}, n: 0, weg: {}, br: {}, orb: {}, tor: {}, met: {}, geg: {}, ck: [L.start[0], L.start[1]], ckn: -1, impuls: {}, koen: {}, kg: 0, p: 0, zu: 0, boss: L.boss ? { x: L.boss.x, hp: L.boss.hp, max: L.boss.hp, st: 0, an: 0, tot: 0, wut: 0 } : null, ev: [], tode: 0, aus: 0, won: false, geh: 0, runde: 0, wt: null }; }
  function lebt(h) { return !(h.tot > 0) && !h.blase && !h.ziel && !h.fort; }
  /* der nächste Mitspieler, der noch läuft */
  function naechst(st, i) { var h = st.h[i], b = null, bd = 1e9; for (var j = 0; j < st.h.length; j++) { var o = st.h[j]; if (j === i || !lebt(o)) continue; var d = Math.abs(o.x - h.x) + Math.abs(o.y - h.y); if (d < bd) { bd = d; b = o; } } return b; }
  /* läuft niemand mehr, ist aber schon jemand im Ziel, trägt die Lichtblase dorthin: keiner bleibt zurück */
  function amZiel(L, st, i) { return st.h.some(function (o, j) { return j !== i && o.ziel && !o.fort; }) ? { x: L.ziel[0], y: L.ziel[1] + HH, gr: 1, ziel: 1 } : null; }
  function fest(L, st, k) { var p = L.p[k]; if (p.br && st.br[k] < 0) return false; if ((p.glas || p.luke) && st.weg[k]) return false; if (p.tor !== undefined && st.tor[p.tor]) return false; return an(p, st.t); }
  function trifft(x, y, p, q) { return x + HW > q[0] && x - HW < q[0] + p.w && y + HH > q[1] - p.h && y - HH < q[1]; }
  function nahe(L, x) { return L.eimer[Math.max(0, Math.min(L.eimer.length - 1, Math.floor((x + 20) / 10)))] || []; }
  function tod(L, st, i, w) { var h = st.h[i]; if (h.frei > 0 || h.tot > 0 || h.blase || h.ziel || h.fort || st.won) return; st.ev.push({ k: "tod", i: i, x: h.x, y: h.y, w: w }); st.tode++; h.tode++; h.r = -1; h.hk = -1; h.stp = 0; h.vx = h.vy = 0; h.dash = 0; h.gl = 0; h.tot = 0.55; }
  function zurueck(L, st, i) {
    var h = st.h[i], n = st.h.length; if (L.auto) { h.tz = naechster(L, st.t); h.vor = h.hl = h.dop = 0; }
    h.x = st.ck[0] + (n > 1 && !L.auto ? (i - (n - 1) / 2) * (n > 2 ? 0.95 : 1.2) : 0); h.y = st.ck[1] + HH + 0.02; h.vx = h.vy = 0; h.tot = 0; h.blase = 0; h.frei = 1; h.dashOk = 1; h.jumps = 0; h.r = -1; h.dash = 0; h.hk = -1; h.stp = 0; h.auf = -1; h.sp = []; h.sk = 0; st.ev.push({ k: "zurueck", i: i, x: h.x, y: h.y });
  }
  /* niemand läuft mehr: Welt zurückstellen, alle beginnen bei der letzten Laterne. nur: im Netz stellt jedes Gerät bloss seinen Helden zurück */
  function alleZurueck(L, st, nur) {
    allesZurueck(L, st); st.runde++; if (L.auto) { st.t = Math.max(0, (st.ck[0] - L.start[0]) / LAUF); st.ev.push({ k: "zeit", t: st.t }); }
    for (var i = 0; i < st.h.length; i++) if (!st.h[i].ziel && !st.h[i].fort && (nur === undefined || nur === i)) zurueck(L, st, i);
  }
  function naechster(L, t) { var n = 0, T = L.tanz || []; while (n < T.length && T[n][2] < t + 0.05) n++; return n; }
  /* Musiklevel: jeder Tipp gehört zum nächsten Schritt. Zu früh wartet auf den Schlag, zu spät geht sofort los, bis 0,13 s danach. */
  function takt(L, st, i, e) {
    var h = st.h[i], T = L.tanz, aus = { x: 1, s: false, sn: false, d: false }, n = T[h.tz]; if (h.hl > 0 && h.hl < 9) h.hl--;
    if (n && st.t > n[2] + 0.13 && !h.vor) { h.note = 0; st.ev.push({ k: "daneben", i: i, x: h.x, y: h.y }); h.tz++; n = T[h.tz]; }
    if ((e.sn || e.d) && !h.vor) { if (n && n[2] - st.t < 0.21) { h.vor = 1; var f = Math.abs(st.t - n[2]); h.note = f < 0.05 ? 2 : f < 0.1 ? 1 : 0; st.ev.push({ k: "takt", i: i, g: h.note, x: h.x, y: h.y, f: st.t - n[2] }); } else st.ev.push({ k: "leer", i: i, x: h.x, y: h.y }); }
    if (h.vor && n && st.t >= n[2] - DT / 2) { h.vor = 0; h.tz++; if (n[1] === "d") aus.d = true; else { aus.sn = true; h.hl = n[1] === "s" ? 4 : 9; h.dop = n[1] === "D" ? 1 : 0; } }
    aus.s = h.hl > 0; return aus;
  }
  function allesZurueck(L, st) { st.br = {}; st.orb = {}; st.met = {}; st.geg = {}; if (st.boss && !st.boss.tot) { st.boss.x = Math.min(st.boss.x, st.ck[0] - 17); st.boss.st = 1.2; } }

  /* ein Schritt. e[i] = {x: -1..1, s: Sprung gehalten, sn: Sprung neu, d: Dash neu, r: nach unten neu}; nur = i rechnet bloss diesen Helden (Netzspiel) */
  function schritt(L, st, e, nur) {
    var i, k, t0 = st.t, n = st.h.length; st.t += DT; if (!st.won) st.geh += DT;
    for (k in st.br) if (st.br[k] > 0) { st.br[k] -= DT; if (st.br[k] <= 0) { st.br[k] = -2.6; st.ev.push({ k: "bricht", o: +k }); } } else if (st.br[k] < 0) { st.br[k] += DT; if (st.br[k] >= 0) delete st.br[k]; }
    for (k in st.orb) { st.orb[k] -= DT; if (st.orb[k] <= 0) delete st.orb[k]; }
    for (k in st.geg) if (st.geg[k] < 90) { st.geg[k] -= DT; if (st.geg[k] <= 0) { delete st.geg[k]; st.ev.push({ k: "gegnerda", o: +k }); } }
    for (i = 0; i < n; i++) if (nur === undefined || nur === i) lauf(L, st, i, e[i] || { x: 0 }, t0, nur);
    welt(L, st, nur !== undefined && nur !== 0);
  }

  function lauf(L, st, i, e, t0, nur) {
    var h = st.h[i], k, p, q, j, l = nahe(L, h.x), t = st.t, vor = [h.x, h.y - HH], mehr = st.h.length > 1; if (h.fort) return; h.frei = Math.max(0, h.frei - DT); h.wl = Math.max(0, h.wl - DT); h.rl = Math.max(0, h.rl - DT); h.cd = Math.max(0, h.cd - DT); h.hc = Math.max(0, h.hc - DT);
    if (h.tot > 0) { h.tot -= DT; if (h.tot <= 0) { h.tot = 0; var o = mehr ? naechst(st, i) || amZiel(L, st, i) : null; if (o) { h.blase = 1; h.y = Math.max(h.y, o.y + 3); st.ev.push({ k: "blase", i: i, x: h.x, y: h.y }); } else alleZurueck(L, st, nur); } return; }
    if (h.blase) { /* Lichtblase treibt zum nächsten Mitspieler, Berührung befreit */
      var a = naechst(st, i) || amZiel(L, st, i); if (!a) { if (!st.h.some(function (o, n) { return n !== i && o.tot > 0; })) zurueck(L, st, i); return; }
      var dx = a.x - h.x + (a.ziel ? 0 : (e.x || 0) * 3), dy = a.y + (a.ziel ? 0.6 : 1.6) - h.y; h.x += dx * DT * (L.auto ? 7 : 1.5); h.y += dy * DT * (L.auto ? 7 : 1.5);
      if ((!L.auto || a.gr) && Math.hypot(a.x - h.x, a.y - h.y) < 1.75) { h.blase = 0; if (a.ziel) { h.ziel = 1; h.vx = h.vy = 0; h.y = a.y; h.gr = 1; h.sp = []; st.ev.push({ k: "ziel", i: i, x: h.x, y: h.y }); return; } h.vy = 12; h.vx = 0; h.frei = 1.2; h.jumps = 1; h.dashOk = 1; h.sp = []; if (L.auto) { h.y = a.y; h.vy = 0; h.gr = 1; h.tz = naechster(L, st.t); h.vor = h.hl = 0; } st.ev.push({ k: "befreit", i: i, x: h.x, y: h.y }); } return;
    }
    if (st.won || h.ziel) { h.vx = 0; return; }
    if (L.tanz) e = takt(L, st, i, e); if (e.sn) h.buf = L.tanz ? 0.2 : 0.14; else h.buf = Math.max(0, h.buf - DT);

    /* Lichtschiene: gleitet von selbst, Sprung löst */
    if (h.r >= 0) {
      var r = L.r[h.r], tg = richtung(r, h.rt), nx = -tg[1], ny = tg[0]; if (r.b[0] < r.a[0]) { nx = -nx; ny = -ny; }
      if (h.buf > 0) { var ri0 = r.b[0] > r.a[0] ? 1 : -1; h.r = -1; h.rl = 0.35; h.jumps = 1; h.buf = 0; h.halt = 1; if (ny > 0.55) { h.vx = 13 * ri0; h.vy = SPRUNG; } else { h.vx = nx * 13 + tg[0] * 7; h.vy = ny * 13 + tg[1] * 7; } st.ev.push({ k: "ab", i: i, x: h.x, y: h.y }); }
      else {
        var zw = mehr && st.h.some(function (o, n) { return n !== i && o.r === h.r && lebt(o); }) ? 1.22 : 1; h.rt = Math.min(1, h.rt + (L.auto ? Math.max(6, LAUF + (L.start[0] + LAUF * st.t - h.x) * 4) / Math.max(0.35, tg[0]) : SCHIENE * (1 - 0.2 * tg[1]) * zw) * DT / r.l); q = punkt(r, h.rt); tg = richtung(r, h.rt); nx = -tg[1]; ny = tg[0]; if (r.b[0] < r.a[0]) { nx = -nx; ny = -ny; }
        var X = q[0] + nx * HH, Y = q[1] + ny * HH; h.vx = (X - h.x) / DT; h.vy = (Y - h.y) / DT; h.x = X; h.y = Y; h.gr = 0;
        if (h.rt >= 1) { var ri = h.r; h.r = -1; h.rl = 0.35; h.vx = 12 * (r.b[0] > r.a[0] ? 1 : -1); h.vy = 4; h.jumps = 0; h.dashOk = 1; if (r.imp && !st.impuls[ri]) impuls(L, st, i, ri); else st.ev.push({ k: "ende", i: i, x: h.x, y: h.y }); }
      }
      sammeln(L, st, i, l); feinde(L, st, i, l, e); gefahr(L, st, i, l); folge(L, st, i); return;
    }

    /* Schal-Schwung: der Schal hält sich am Lichtring fest, der Held pendelt, ein Sprung löst */
    if (h.hk >= 0) {
      var hr = L.h[h.hk], ez = Math.abs(e.x || 0) < 0.2 ? 0 : e.x, si = Math.sin(h.ha), co = Math.cos(h.ha);
      if (h.buf > 0 || e.d) { h.hk = -1; h.hc = 0.3; h.vx = co * h.hw * h.hs * 1.15; h.vy = Math.max(0, si * h.hw * h.hs) * 0.75 + 14.5; if (Math.abs(h.vx) < 6 && ez) h.vx = 6 * ez; h.buf = 0; h.jumps = 1; h.halt = 0; h.dashOk = 1; h.dir = h.vx < 0 ? -1 : 1; st.ev.push({ k: "los", i: i, x: h.x, y: h.y }); }
      else {
        h.hw += (-GRAV / h.hs * si + ez * 7 * co - h.hw * 0.25) * DT; h.hw = Math.max(-5.4, Math.min(5.4, h.hw)); h.ha += h.hw * DT; if (Math.abs(h.ha) > 1.5) { h.ha = 1.5 * (h.ha > 0 ? 1 : -1); h.hw *= -0.3; } if (h.hs > SEIL) h.hs = Math.max(SEIL, h.hs - 6 * DT);
        var nx2 = hr[0] + Math.sin(h.ha) * h.hs, ny2 = hr[1] - Math.cos(h.ha) * h.hs; h.vx = (nx2 - h.x) / DT; h.vy = (ny2 - h.y) / DT; h.x = nx2; h.y = ny2; h.gr = 0; if (Math.abs(h.hw) > 0.6) h.dir = h.hw > 0 ? 1 : -1;
        sammeln(L, st, i, l); feinde(L, st, i, l, e); gefahr(L, st, i, l); folge(L, st, i); return;
      }
    }

    /* auf bewegten Platten mitfahren */
    if (h.auf >= 0 && h.gr) { p = L.p[h.auf]; if (p.mv) { var a0 = lage(p, t0), a1 = lage(p, t); h.x += a1[0] - a0[0]; h.y += a1[1] - a0[1]; } }
    var ex = Math.max(-1, Math.min(1, e.x || 0)); if (Math.abs(ex) < 0.2) ex = 0; if (L.auto) { /* Musiklevel: läuft von selbst im Takt */ ex = 1; h.wand = 0; } if (ex && h.wl <= 0) h.dir = ex > 0 ? 1 : -1;
    if (e.d && h.dashOk && h.cd <= 0) { if (h.wand) { h.dir = -h.wand; h.wand = 0; } h.dash = DASHT; h.dashD = h.dir; h.dashOk = 0; h.cd = 0.3; h.vy = 0; h.gl = 0; st.ev.push({ k: "dash", i: i, x: h.x, y: h.y, d: h.dir }); }
    if (e.r && !h.gr && !h.stp && !L.auto) { h.stp = 1; h.dash = 0; h.gl = 0; h.wand = 0; st.ev.push({ k: "runter", i: i, x: h.x, y: h.y }); }
    if (h.stp) { h.vx *= 0.86; h.vy = STAMPF; h.buf = 0; }
    else if (h.dash > 0) { h.dash -= DT; h.vx = DASH * h.dashD; h.vy = 0; if (h.dash <= 0) h.vx = LAUF * 1.1 * h.dashD; }
    else {
      var z = ex * LAUF + (L.auto ? Math.max(-5, Math.min(7, (L.start[0] + LAUF * st.t - h.x) * 4)) : 0), a2 = h.gr ? (ex ? ACC : REIB) : ex ? LUFT : 26; if (h.wl > 0) a2 *= 0.25; if (Math.abs(h.vx) > LAUF && ex * h.vx > 0 && !L.auto) a2 = 12; if (h.vx < z) h.vx = Math.min(z, h.vx + a2 * DT); else h.vx = Math.max(z, h.vx - a2 * DT);
      var g = GRAV * (h.vy > 0 && !e.s && h.halt ? 2.1 : Math.abs(h.vy) < 3 && e.s ? 0.6 : h.vy < -3 && !h.wand ? 1.18 : 1); h.vy = Math.max(h.wand && h.vy < 0 && ex === h.wand ? WAND : FALL, h.vy - g * DT);
      /* Gleiten: Sprung im Fallen halten, der Schal wird zum Segel */
      var gl = L.gleiten && !h.gr && e.s && h.vy < GLEIT && !h.wand ? 1 : 0; if (gl) h.vy = Math.min(GLEIT, h.vy + 150 * DT); if (gl && !h.gl) st.ev.push({ k: "segel", i: i, x: h.x, y: h.y }); h.gl = gl || (h.gl && L.gleiten && e.s && !h.gr && h.vy < 6 ? 1 : 0);
    }
    for (k = 0; k < l.length; k++) if (l[k].k === "w") { p = L.w[l[k].i]; if (h.x > p.x && h.x < p.x + p.w && h.y > p.y && h.y < p.y + p.h) { h.vx += p.ax * DT; if (p.ay && h.dash <= 0) { h.vy = Math.min((p.max || 13) + (h.gl ? 4 : 0), h.vy + p.ay * (h.gl ? 1.25 : 1) * DT); h.jumps = Math.min(h.jumps, 1); h.dashOk = 1; } } }

    h.coy = h.gr ? 0.12 : Math.max(0, h.coy - DT);
    if (h.buf > 0) {
      if (h.coy > 0) { h.vy = SPRUNG; h.jumps = 1; h.buf = h.coy = 0; h.halt = 1; h.dash = 0; st.ev.push({ k: "sprung", i: i, x: h.x, y: h.y }); }
      else if (h.wand) { h.vy = SPRUNG * 0.95; h.vx = -h.wand * 12.5; h.wl = 0.16; h.jumps = 1; h.buf = 0; h.halt = 1; h.dir = -h.wand; st.ev.push({ k: "wand", i: i, x: h.x, y: h.y, d: h.wand }); h.wand = 0; }
      else if (h.jumps < 2 && (L.tanz ? h.dop : !gleichDa(L, st, h, l))) { h.dop = 0; h.vy = SPRUNG2; h.jumps = 2; h.buf = 0; h.halt = 1; h.dash = 0; if (ex && ex * h.vx < 0) h.vx = ex * 6; st.ev.push({ k: "doppel", i: i, x: h.x, y: h.y }); }
    }

    /* waagrecht */
    h.x += h.vx * DT; h.wand = 0;
    for (k = 0; k < l.length; k++) if (l[k].k === "p") {
      j = l[k].i; p = L.p[j]; if (p.durch || !fest(L, st, j)) continue; q = lage(p, t); if (!trifft(h.x, h.y - 0.06, p, q) || h.y - HH > q[1] - 0.16) continue;
      if (p.glas && h.dash > 0) { st.weg[j] = 1; st.ev.push({ k: "glas", i: i, o: j, x: q[0] + p.w / 2, y: q[1] - p.h / 2 }); continue; }
      var s = h.x < q[0] + p.w / 2 ? 1 : -1; if (h.y - HH > q[1] - 0.45 && h.vy <= 2 && p.tor === undefined) { h.y = q[1] + HH; continue; }
      h.x = s > 0 ? q[0] - HW : q[0] + p.w + HW; if (h.vx * s > 0) { h.vx = 0; h.dash = 0; } if (!h.gr && ex * s > 0 && p.h > 1.5 && p.tor === undefined && !L.auto) h.wand = s;
    }
    /* senkrecht */
    var war = h.gr, vv = h.vy; h.y += h.vy * DT; h.gr = 0; h.auf = -1;
    for (k = 0; k < l.length; k++) if (l[k].k === "p") {
      j = l[k].i; p = L.p[j]; if (!fest(L, st, j)) continue; q = lage(p, t); if (h.x + HW - 0.05 <= q[0] || h.x - HW + 0.05 >= q[0] + p.w) continue; var fuss = h.y - HH;
      if (vv <= 0.01 && fuss <= q[1] + (war ? 0.06 : 0.001) && fuss >= q[1] - 0.62 && (!p.durch || vor[1] >= q[1] - 0.12)) {
        h.y = q[1] + HH; h.vy = 0;
        if (p.feder) { h.vy = p.feder; h.jumps = 1; h.halt = 0; h.dashOk = 1; st.ev.push({ k: "feder", i: i, o: j, x: h.x, y: q[1] }); }
        else if (h.stp && p.luke) { st.weg[j] = 1; st.ev.push({ k: "luke", i: i, o: j, x: q[0] + p.w / 2, y: q[1] }); h.vy = -14; h.stp = 0; }
        else { if (h.stp) { h.stp = 0; h.stf = 0.12; st.ev.push({ k: "stampf", i: i, x: h.x, y: q[1] }); wucht(L, st, i, l, 3); gemeinsam(L, st, i, h.x, q[1]); } else if (!war && vv < -8) st.ev.push({ k: "land", i: i, x: h.x, y: q[1], v: vv }); h.gr = 1; h.gl = 0; h.jumps = 0; h.dashOk = 1; h.auf = j; if (p.br && !st.br[j]) { st.br[j] = 0.55; st.ev.push({ k: "wackelt", o: j, x: h.x, y: q[1] }); } }
      } else if (!p.durch && vv > 0 && h.y + HH > q[1] - p.h && h.y + HH < q[1] - p.h + 0.7) { h.y = q[1] - p.h - HH; h.vy = 0; }
    }
    /* Mitspieler als Trampolin */
    if (mehr && vv < -2 && !L.auto) for (k = 0; k < st.h.length; k++) { var b = st.h[k]; if (k !== i && lebt(b) && b.r < 0 && Math.abs(b.x - h.x) < 0.8 && h.y - HH < b.y + HH && h.y - HH > b.y + 0.1) { h.vy = 25; h.jumps = 1; h.halt = 0; h.stp = 0; h.dashOk = 1; st.ev.push({ k: "hopp", i: i, o: k, x: h.x, y: h.y - HH }); break; } }
    /* Lichtring in Reichweite: der Schal greift von selbst zu */
    if (!h.gr && h.hc <= 0 && !h.stp && h.r < 0 && h.vy < 9) for (k = 0; k < l.length; k++) if (l[k].k === "h") { var rg = L.h[l[k].i], rx = h.x - rg[0], ry = rg[1] - h.y, rl = Math.hypot(rx, ry); if (ry > 0.9 && rl < SEIL + 0.5) { h.hk = l[k].i; h.hs = Math.max(2.3, rl); h.ha = Math.atan2(rx, ry); h.hw = (h.vx * Math.cos(h.ha) + h.vy * Math.sin(h.ha)) / h.hs; if (Math.abs(h.hw) < 1.6 && ex) h.hw = 1.6 * ex; h.dash = 0; h.gl = 0; h.jumps = 0; h.dashOk = 1; h.wand = 0; st.ev.push({ k: "seil", i: i, o: h.hk, x: rg[0], y: rg[1] }); break; } }
    /* Schiene fangen: Weg dieses Schritts gegen die Kurve */
    if (h.rl <= 0 && !h.gr && h.vy < 9 && h.hk < 0 && !h.stp) {
      var best = null, bd = FANG, ax = vor[0], ay = vor[1], bx = h.x - ax, by = h.y - HH - ay, l2 = bx * bx + by * by;
      for (k = 0; k < l.length; k++) if (l[k].k === "r") { r = L.r[l[k].i]; var ns = r.s.length / 2 - 1, je = Math.floor(ns * 0.84); for (j = 0; j <= je; j++) { var cx = r.s[j * 2], cy = r.s[j * 2 + 1]; if (Math.abs(cx - h.x) > 2.2 || Math.abs(cy - h.y) > 3) continue; var u = l2 ? Math.max(0, Math.min(1, ((cx - ax) * bx + (cy - ay) * by) / l2)) : 0, d = Math.hypot(cx - ax - u * bx, cy - ay - u * by); if (d < bd) { bd = d; best = [l[k].i, j / ns]; } } }
      if (best) { h.r = best[0]; h.rt = best[1]; h.dash = 0; h.dashOk = 1; h.jumps = 0; h.gl = 0; r = L.r[h.r]; var c = punkt(r, h.rt), ct = richtung(r, h.rt), v = r.b[0] < r.a[0] ? -1 : 1; h.x = c[0] - ct[1] * v * HH; h.y = c[1] + ct[0] * v * HH; st.ev.push({ k: "schiene", i: i, x: h.x, y: h.y, o: h.r }); }
    }
    sammeln(L, st, i, l); feinde(L, st, i, l, e); gefahr(L, st, i, l); folge(L, st, i);
  }
  /* gleich am Boden? Dann wartet ein zu früher Tipp auf die Landung, statt den Doppelsprung zu verschwenden */
  function gleichDa(L, st, h, l) {
    if (h.vy > -2) return false; for (var k = 0, f = h.y - HH; k < l.length; k++) if (l[k].k === "p") { var p = L.p[l[k].i]; if (p.glas || !fest(L, st, l[k].i)) continue; var q = lage(p, st.t); if (h.x + HW > q[0] && h.x - HW < q[0] + p.w && q[1] <= f + 0.02 && q[1] > f + h.vy * 0.1) return true; }
    return false;
  }
  /* Stampfer: Wucht nach beiden Seiten, auch gegen Igel */
  function wucht(L, st, i, l, weit) { var h = st.h[i]; for (var k = 0; k < l.length; k++) if (l[k].k === "g") { var n = l[k].i, o = L.g[n]; if (st.geg[n]) continue; var q = gegner(o, st.t); if (Math.abs(q[0] - h.x) < weit && Math.abs(q[1] - h.y) < (weit > 4 ? 5 : 1.8)) { st.geg[n] = o.mv ? 2.5 : 99; st.ev.push({ k: "gegner", i: i, o: n, x: q[0], y: q[1], w: "wucht" }); } } }
  /* Doppelwucht: stampfen zwei fast gleichzeitig nah beieinander auf, fegt es alles im Umkreis weg */
  function gemeinsam(L, st, i, x, y, z) { var w = st.wt; if (z === undefined) z = st.geh; if (w && w.i !== i && Math.abs(z - w.t) < 0.4 && Math.abs(w.x - x) < 9 && Math.abs(w.y - y) < 4) { st.wt = null; st.ev.push({ k: "zusammen", i: i, x: (w.x + x) / 2, y: Math.max(w.y, y) }); wucht(L, st, i, nahe(L, x).concat(nahe(L, x + 10), nahe(L, x - 10)), 11); } else st.wt = { t: z, i: i, x: x, y: y }; }
  function impuls(L, st, i, ri) {
    var h = st.h[i], b = st.boss; st.impuls[ri] = 1; st.ev.push({ k: "impuls", i: i, o: ri, x: h.x, y: h.y });
    if (b && !b.tot) { b.hp--; b.st = 1.8; b.x -= 13; if (b.hp <= 0) { b.tot = 1; st.ev.push({ k: "bosstot", x: b.x, y: h.y }); } else st.ev.push({ k: "bosstreffer", x: b.x, y: h.y }); }
  }
  /* Gegner: draufspringen, durchdashen oder auf der Schiene umfahren. Igel sind oben stachlig. */
  function feinde(L, st, i, l, e) {
    var h = st.h[i]; if (h.frei > 0 || h.tot > 0) return;
    for (var k = 0; k < l.length; k++) if (l[k].k === "g") {
      var n = l[k].i, o = L.g[n]; if (o.zeit !== undefined) { /* Musiklevel: der Flatterer ist genau im Takt unter den Füssen */ if (st.t >= o.zeit && st.t - DT < o.zeit && Math.hypot(o.x - h.x, o.y + 1.1 - h.y) < 3.4) { st.geg[n] = 2.5; h.vy = 21; h.halt = 0; h.jumps = 1; h.hl = 9; h.r = -1; st.ev.push({ k: "gegner", i: i, o: n, x: h.x, y: h.y - 1.1, w: "hopp" }); } continue; }
      if (st.geg[n]) continue;
      var q = gegner(o, st.t), dx = Math.abs(q[0] - h.x), dy = h.y - q[1]; if (dx > 0.86 || Math.abs(dy) > 1.12) continue;
      if (h.dash > 0 || h.r >= 0 || h.stp) { st.geg[n] = o.mv ? 2.5 : 99; h.dashOk = 1; st.ev.push({ k: "gegner", i: i, o: n, x: q[0], y: q[1], w: "dash" }); }
      else if (o.art !== "igel" && h.vy < 1 && dy > 0.42) { st.geg[n] = o.mv ? 2.5 : 99; h.y = Math.max(h.y, q[1] + 1.1); h.vy = e.s ? 21 : 16.5; h.halt = 0; h.jumps = 1; h.dashOk = 1; h.gl = 0; st.ev.push({ k: "gegner", i: i, o: n, x: q[0], y: q[1], w: "hopp" }); }
      else if (dx < 0.72 && Math.abs(dy) < 1) { tod(L, st, i, "gegner"); return; }
    }
  }
  /* Schatten: läuft genau den eigenen Weg nach, L.schatten Zwanzigstelsekunden später */
  function folge(L, st, i) {
    if (!L.schatten) return; var h = st.h[i]; if (h.tot > 0 || h.ziel) return; if (!h.sp.length && Math.abs(h.x - st.ck[0]) < 1.5) return; if (h.sk++ % 3) return; h.sp.push([h.x, h.y, h.dir]); if (h.sp.length > L.schatten + 1) h.sp.shift();
    if (h.sp.length > L.schatten && Math.hypot(h.sp[0][0] - h.x, h.sp[0][1] - h.y) < 0.85) tod(L, st, i, "schatten");
  }
  function sammeln(L, st, i, l) {
    var h = st.h[i], k, o, n;
    for (k = 0; k < l.length; k++) { n = l[k].i; switch (l[k].k) {
      case "m": o = L.m[n]; if (!st.muenz[n] && Math.abs(o[0] - h.x) < 0.95 && Math.abs(o[1] - h.y) < 1.15) { st.muenz[n] = 1; st.n++; st.p += st.kg > 0 ? 2 : 1; st.ev.push({ k: "muenze", i: i, o: n, x: o[0], y: o[1], w: st.kg > 0 ? 2 : 1 }); } break;
      case "q": o = L.q[n]; if (!st.koen[n] && Math.abs(o[0] - h.x) < 1.1 && Math.abs(o[1] - h.y) < 1.3) { st.koen[n] = 1; st.kg = 5; st.p += 5; st.ev.push({ k: "koenig", i: i, o: n, x: o[0], y: o[1] }); } break;
      case "k": o = L.k[n]; if (st.kern.indexOf(n) < 0 && (!L.tanz || h.note) && Math.abs(o[0] - h.x) < 1.15 && Math.abs(o[1] - h.y) < 1.3) { st.kern.push(n); st.ev.push({ k: "kern", i: i, o: n, x: o[0], y: o[1], n: st.kern.length }); } break;
      case "o": o = L.o[n]; if (!st.orb[n] && Math.hypot(o[0] - h.x, o[1] - h.y) < 1.25) { st.orb[n] = 2.5; h.dashOk = 1; h.jumps = Math.min(h.jumps, 1); h.cd = 0; st.ev.push({ k: "orb", i: i, o: n, x: o[0], y: o[1] }); } break;
      case "s": o = L.s[n]; if (!st.tor[o.id] && Math.abs(o.x - h.x) < 1 && Math.abs(o.y + HH - h.y) < 0.5) { st.tor[o.id] = 1; st.ev.push({ k: "schalter", i: i, o: n, x: o.x, y: o.y }); } break;
      case "c": o = L.c[n]; if (n > st.ckn && Math.abs(o[0] - h.x) < 1.3 && h.y > o[1] && h.y < o[1] + 6) { st.ckn = n; st.ck = [o[0], o[1]]; st.ev.push({ k: "check", i: i, o: n, x: o[0], y: o[1] }); } break;
      case "z": if (Math.abs(L.ziel[0] - h.x) < 1.6 && h.y > L.ziel[1] && h.y < L.ziel[1] + 5 && !h.ziel && (!st.boss || st.boss.tot)) { h.ziel = 1; h.vx = 0; st.ev.push({ k: "ziel", i: i, x: h.x, y: h.y }); } break; } }
  }
  /* Absturzgrenze: elf unter dem tiefsten Boden der Umgebung */
  function tiefe(L, x) { var t = L.tief[Math.max(0, Math.min(L.tief.length - 1, Math.floor((x + 20) / 10)))]; return t === undefined ? L.unten : t; }
  function gefahr(L, st, i, l) {
    var h = st.h[i], k, o, q, n; if (h.y < tiefe(L, h.x)) { tod(L, st, i, "tief"); return; }
    for (k = 0; k < l.length; k++) { n = l[k].i; switch (l[k].k) {
      case "x": o = L.x[n]; if (h.x + HW * 0.6 > o.x && h.x - HW * 0.6 < o.x + o.w && h.y - HH < o.y + 0.62 && h.y + HH > o.y) return tod(L, st, i, "stachel"); break;
      case "n": o = L.n[n]; q = lage(o, st.t); if (Math.hypot(Math.max(0, Math.abs(q[0] - h.x) - HW * 0.6), Math.max(0, Math.abs(q[1] - h.y) - HH * 0.75)) < o.r * 0.86) return tod(L, st, i, "mine"); break;
      case "l": o = L.l[n]; if (laserAn(o, st.t) && Math.abs(o.x - h.x) < HW * 0.6 + 0.16 && h.y + HH * 0.8 > o.y && h.y - HH * 0.8 < o.y + o.h) return tod(L, st, i, "laser"); break;
      case "f": o = L.f[n]; if (st.met[n] === undefined) { if (h.x > o.x - 9 && h.x < o.x + 4) { st.met[n] = 0; st.ev.push({ k: "warnung", o: n, x: o.x, y: o.y }); } } else if (st.met[n] > 0.85 && st.met[n] < 1.25 && Math.abs(o.x - h.x) < 1.35 && Math.abs(o.y + 1 - h.y) < 1.8) return tod(L, st, i, "meteor"); break; } }
    if (st.boss && !st.boss.tot && h.x - HW < st.boss.x) tod(L, st, i, "boss");
  }
  /* gast: rechnet nur vor, entscheiden darf der Gastgeber */
  function welt(L, st, gast) {
    if (st.kg > 0) st.kg -= DT; if (L.frist && !gast && !st.won && !st.zu && st.geh > L.frist) { st.zu = 1; st.ev.push({ k: "entwischt" }); }
    for (var k in st.met) { var v = st.met[k]; if (v < 3) { st.met[k] = v + DT; if (v < 0.85 && v + DT >= 0.85) st.ev.push({ k: "einschlag", o: +k, x: L.f[k].x, y: L.f[k].y }); } }
    var b = st.boss, vorn = -99; st.h.forEach(function (h) { if (!(h.tot > 0 || h.blase || h.fort)) vorn = Math.max(vorn, h.x); });
    if (b && !b.tot) {
      if (!b.an) { if (!gast && vorn > L.start[0] + 5) { b.an = 1; st.ev.push({ k: "boss", x: b.x, y: 0 }); } }
      if (L.wild && b.an && !b.wut && b.hp <= Math.ceil(b.max / 2)) { b.wut = 1; st.ev.push({ k: "wut", x: b.x, y: 0 }); }
      else if (b.st > 0) b.st -= DT;
      else if (vorn > -99) b.x += (L.boss.v + (L.boss.plus || 0) * Math.max(0, vorn) + Math.max(0, vorn - b.x - 17) * 1.2) * (b.wut ? 1.3 : 1) * DT;
    }
    if (!st.won && !gast) { var a = st.h.every(function (h) { return h.ziel || h.fort; }) && st.h.some(function (h) { return h.ziel; }); st.aus = a ? st.aus + DT : 0; if (a && st.aus > 0.05) { st.won = true; st.ev.push({ k: "sieg", x: L.ziel[0], y: L.ziel[1] }); } }
  }

  /* Suchraster in x, damit jeder Schritt nur Nahes prüft */
  var ARTEN = "prwxnlmkoscfghq".split("");
  function fertig(L, von, bis) { /* von, bis: nur dieser Ausschnitt (beim Bauen der Musiklevel) */
    var weit = 0; L.eimer = []; L.h = L.h || []; L.q = L.q || []; L.v = L.v || []; L.r.forEach(taste);
    function rein(k, i, a, b) { weit = Math.max(weit, b); if (von !== undefined) { a = Math.max(a, von); b = Math.min(b, bis); } for (var n = Math.floor((a + 17) / 10); n <= Math.floor((b + 23) / 10); n++) if (n >= 0) (L.eimer[n] = L.eimer[n] || []).push({ k: k, i: i }); }
    ARTEN.forEach(function (k) { L[k].forEach(function (o, i) {
      var x, w, d = 0; if (k === "r") { x = 1e9; w = -1e9; for (var j = 0; j < o.s.length; j += 2) { x = Math.min(x, o.s[j]); w = Math.max(w, o.s[j]); } w -= x; } else { x = o.x !== undefined ? o.x : o[0]; w = k === "s" || k === "f" ? 0 : o.w || 0; d = k === "h" ? 4 : o.mv ? Math.max(Math.abs(o.mv.dx || 0), o.mv.kreis || 0) + (o.r || 0) : o.r || 0; if (k === "f") d = 9; } rein(k, i, x - d, x + w + d); }); });
    L.tief = L.eimer.map(function (_, n) { var m = 1e9; for (var j = Math.max(0, n - 2); j < Math.min(L.eimer.length, n + 3); j++) (L.eimer[j] || []).forEach(function (q) { var p = L.p[q.i]; if (q.k === "p" && !p.mauer && p.tor === undefined && !p.glas) m = Math.min(m, p.y - (p.mv ? p.mv.dy || 0 : 0)); }); return m > 1e8 ? undefined : m - 11; });
    rein("z", 0, L.ziel[0], L.ziel[0]); L.weit = weit; return L;
  }
  /* Wege (Tipp, Rekordlauf) als Text: je Punkt zwei Zeichen, Verschiebung in Zehnteln von -45 bis 45, ohne Anführungszeichen und Rückstrich */
  function zeichen(v) { v = Math.max(-45, Math.min(45, v)) + 80; return String.fromCharCode(v >= 92 ? v + 1 : v); }
  function packe(p) { var s = "", x = 0, y = 0; p.forEach(function (q) { var a = Math.max(-45, Math.min(45, Math.round(q[0] * 10) - x)), b = Math.max(-45, Math.min(45, Math.round(q[1] * 10) - y)); x += a; y += b; s += zeichen(a) + zeichen(b); }); return s; }
  function entpacke(s) { var p = [], x = 0, y = 0, i, c; for (i = 0; i + 1 < s.length; i += 2) { c = s.charCodeAt(i); x += (c > 92 ? c - 1 : c) - 80; c = s.charCodeAt(i + 1); y += (c > 92 ? c - 1 : c) - 80; p.push([x / 10, y / 10]); } return p; }
  return { DT: DT, HW: HW, HH: HH, LAUF: LAUF, TAKT: TAKT, BPM: BPM, lage: lage, an: an, laserAn: laserAn, gegner: gegner, punkt: punkt, richtung: richtung, neu: neu, schritt: schritt, tiefe: tiefe, fertig: fertig, fest: fest, zurueck: zurueck, allesZurueck: allesZurueck, alleZurueck: alleZurueck, gemeinsam: gemeinsam, lebt: lebt, naechst: naechst, impuls: impuls, nahe: nahe, taste: taste, packe: packe, entpacke: entpacke };
});
