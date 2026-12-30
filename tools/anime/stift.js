// Zeichenbrett fuer Anime: Flaeche mit harter Schattenform, Linie mit Druck (duenn-dick-duenn), Straehnen mit Spitze.
let C;
function kurve(p, zu) { // weiche Kurve durch Punkte; dritter Wert 1 = Ecke
  const n = p.length, P = i => zu ? p[(i + n) % n] : p[Math.max(0, Math.min(n - 1, i))], s = [];
  for (let i = 0; i < (zu ? n : n - 1); i++) {
    const a = P(i - 1), b = P(i), c = P(i + 1), d = P(i + 2), k = .5 / 3 * 1.0, q = 1;
    const l = Math.hypot(c[0] - b[0], c[1] - b[1]), la = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, ld = Math.hypot(d[0] - c[0], d[1] - c[1]) || 1;
    const t = (u, v, w) => { const L = Math.hypot(w[0] - u[0], w[1] - u[1]) || 1; return [(w[0] - u[0]) / L, (w[1] - u[1]) / L]; };
    const tb = b[2] ? [(c[0] - b[0]) / l, (c[1] - b[1]) / l] : t(a, b, c), tc = c[2] ? [(c[0] - b[0]) / l, (c[1] - b[1]) / l] : t(b, c, d);
    s.push([b, [b[0] + tb[0] * l / 3, b[1] + tb[1] * l / 3], [c[0] - tc[0] * l / 3, c[1] - tc[1] * l / 3], c]);
  }
  return s;
}
function pfad(p, zu = true) { const g = new Path2D(), k = kurve(p, zu); g.moveTo(k[0][0][0], k[0][0][1]); for (const [, a, b, c] of k) g.bezierCurveTo(a[0], a[1], b[0], b[1], c[0], c[1]); if (zu) g.closePath(); return g; }
function abtasten(p, zu, schritt = 4) {
  const o = []; for (const [a, b, c, d] of kurve(p, zu)) { const n = Math.max(2, Math.ceil(Math.hypot(d[0] - a[0], d[1] - a[1]) / schritt)); for (let i = 0; i < n; i++) { const t = i / n, u = 1 - t; o.push([u*u*u*a[0]+3*u*u*t*b[0]+3*u*t*t*c[0]+t*t*t*d[0], u*u*u*a[1]+3*u*u*t*b[1]+3*u*t*t*c[1]+t*t*t*d[1]]); } }
  const e = p[zu ? 0 : p.length - 1]; o.push([e[0], e[1]]); return o;
}
function linie(p, w = 5, o = {}) { // Druck: an = Anlauf, ab = Auslauf (Anteil der Laenge)
  const { an = .25, ab = .35, farbe = '#24142c', zu = false, min = .12 } = o, q = abtasten(p, zu, 3), n = q.length; if (n < 2) return;
  const L = [], R = [];
  for (let i = 0; i < n; i++) {
    const a = q[Math.max(0, i - 1)], b = q[Math.min(n - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, t = i / (n - 1);
    let d = zu ? 1 : Math.min(1, an ? t / an : 1, ab ? (1 - t) / ab : 1); d = min + (1 - min) * Math.sin(d * Math.PI / 2); const h = w / 2 * d * (o.druck ? o.druck(t) : 1);
    L.push([q[i][0] - (b[1] - a[1]) / l * h, q[i][1] + (b[0] - a[0]) / l * h]); R.push([q[i][0] + (b[1] - a[1]) / l * h, q[i][1] - (b[0] - a[0]) / l * h]);
  }
  C.fillStyle = farbe; C.beginPath(); L.forEach((v, i) => i ? C.lineTo(v[0], v[1]) : C.moveTo(v[0], v[1])); R.reverse().forEach(v => C.lineTo(v[0], v[1])); C.closePath(); C.fill();
}
function form(p, farbe, o = {}) { // Flaeche; innen: Zeichnung, die am Rand abgeschnitten wird (Schatten, Licht); rand: Linienbreite
  const g = pfad(p, true); C.fillStyle = farbe; C.fill(g);
  if (o.innen) { C.save(); C.clip(g); o.innen(); C.restore(); }
  if (o.rand) linie(p, o.rand, { zu: true, farbe: o.linie, druck: o.druck });
  return g;
}
const fl = (p, f) => { C.fillStyle = f; C.fill(pfad(p, true)); };
function verlauf(x0, y0, x1, y1, s) { const g = C.createLinearGradient(x0, y0, x1, y1); s.forEach(([t, f]) => g.addColorStop(t, f)); return g; }
function kreisverlauf(x, y, r, s) { const g = C.createRadialGradient(x, y, 0, x, y, r); s.forEach(([t, f]) => g.addColorStop(t, f)); return g; }
function straehne(m, w, farbe, o = {}) { // Haarstraehne: Mittellinie m, Breite an der Wurzel w, laeuft spitz aus
  const q = abtasten(m, false, 6), n = q.length, L = [], R = [], form_ = o.form || (t => Math.pow(1 - t, .75) * (1 + .35 * Math.sin(Math.PI * Math.min(1, t * 1.6))));
  for (let i = 0; i < n; i++) { const a = q[Math.max(0, i - 1)], b = q[Math.min(n - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, h = w / 2 * form_(i / (n - 1)); L.push([q[i][0] - (b[1] - a[1]) / l * h, q[i][1] + (b[0] - a[0]) / l * h]); R.push([q[i][0] + (b[1] - a[1]) / l * h, q[i][1] - (b[0] - a[0]) / l * h]); }
  const poly = (A, B, f) => { C.fillStyle = f; C.beginPath(); A.forEach((v, i) => i ? C.lineTo(v[0], v[1]) : C.moveTo(v[0], v[1])); [...B].reverse().forEach(v => C.lineTo(v[0], v[1])); C.closePath(); C.fill(); };
  poly(L, R, farbe);
  if (o.schatten) { const [A, Z] = o.sseite === 'r' ? [R, L] : [L, R]; poly(A, q.map((v, i) => { const k = (o.sb || .42) * Math.min(1, i / (n - 1) * 4.5); return [A[i][0] * (1 - k) + Z[i][0] * k, A[i][1] * (1 - k) + Z[i][1] * k]; }), o.schatten); }
  if (o.glanz) { // Haarglanz als Band mit Zacken quer ueber die Straehne
    const [a, b, f, z = 3] = o.glanz, P = (t, k) => { const i = Math.max(0, Math.min(n - 1, Math.round(t * (n - 1)))); return [L[i][0] * (1 - k) + R[i][0] * k, L[i][1] * (1 - k) + R[i][1] * k]; }, pts = [], m = z * 2;
    for (let i = 0; i <= m; i++) { const k = .10 + .80 * i / m; pts.push(P(a + (i % 2 ? .0 : .025), k)); } for (let i = m; i >= 0; i--) { const k = .10 + .80 * i / m; pts.push(P(i % 2 ? b : a + (b - a) * .52, k)); }
    C.fillStyle = f; C.beginPath(); pts.forEach((v, i) => i ? C.lineTo(v[0], v[1]) : C.moveTo(v[0], v[1])); C.closePath(); C.fill(); }
  if (o.rand) { const z = (A, br) => { const D = []; A.forEach((v, i) => { if (i % 3 === 0 || i === n - 1) D.push(v); }); linie(D, br, { farbe: o.linie || '#0d0a18', an: .34, ab: .3, min: .04 }); }; z(L, o.rand); z(R, o.rand * (o.randr || 1)); }
}
