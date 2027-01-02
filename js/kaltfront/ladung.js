// Die Ladung: Koffer, zwei Stangen, Kabel, Zeitzünder mit Anzeige und Lampe. Aus einfachen Körpern, ohne eigene Dateien.
import * as T from './drei.js';

const punkt = (...c) => { const t = new T.DataTexture(new Uint8Array(c), 1, 1); t.needsUpdate = true; return t; };
const koerper = (g, s, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => { const n = g.attributes.position.count, t = new Float32Array(n * 4); for (let i = 0; i < n; i++) t.set([1, 0, 0, 1], i * 4); g.setAttribute('tangent', new T.BufferAttribute(t, 4)); const o = new T.Mesh(g, s); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); return o; };
const stange = (r, l, fase = .004) => { const g = new T.LatheGeometry([[0, -l / 2], [r - fase, -l / 2], [r, -l / 2 + fase], [r, l / 2 - fase], [r - fase, l / 2], [0, l / 2]].map(p => new T.Vector2(...p)), 20); g.computeVertexNormals(); return g; };
function kabel(P, r = .0036, n = 6) { // Schlauch durch die Punkte (weiche Kurve)
  const Q = []; for (let i = 0; i < P.length - 1; i++) for (let k = 0; k < 5; k++) { const t = k / 5, a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)]; Q.push([0, 1, 2].map(j => .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3))); } Q.push(P[P.length - 1]);
  const O = [], N = [], U = [], I = []; Q.forEach((p, i) => { const a = Q[Math.max(0, i - 1)], b = Q[Math.min(Q.length - 1, i + 1)], d = new T.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(), u = new T.Vector3(.31, .2, .93).cross(d).normalize(), v = d.clone().cross(u); for (let k = 0; k <= n; k++) { const w = k / n * 6.28318, x = u.clone().multiplyScalar(Math.cos(w)).addScaledVector(v, Math.sin(w)); O.push(p[0] + x.x * r, p[1] + x.y * r, p[2] + x.z * r); N.push(x.x, x.y, x.z); U.push(k / n, i / Q.length); if (i < Q.length - 1 && k < n) { const o = i * (n + 1) + k; I.push(o, o + 1, o + n + 1, o + 1, o + n + 2, o + n + 1); } } });
  const g = new T.BufferGeometry; g.setAttribute('position', new T.BufferAttribute(new Float32Array(O), 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(N), 3)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(U), 2)); g.setIndex(I); return g;
}
const leinwand = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const bild = c => { const t = new T.Texture(c); t.colorSpace = T.SRGBColorSpace; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.needsUpdate = true; return t; };
function kofferbild() { // lackiertes Blech: Kratzer, Staub, Warnstreifen am Rand
  const c = leinwand(256, 256), x = c.getContext('2d'); let q = 9; const z = () => (q = (Math.imul(q, 1664525) + 1013904223) >>> 0) / 4294967296; x.fillStyle = '#4c5340'; x.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 2600; i++) { x.fillStyle = `rgba(${z() < .5 ? '20,22,16' : '150,150,130'},${.03 + z() * .07})`; x.fillRect(z() * 256, z() * 256, 1 + z() * 5, 1 + z() * 3); }
  x.save(); x.beginPath(); x.rect(0, 0, 256, 26); x.clip(); x.fillStyle = '#d9a515'; x.fillRect(0, 0, 256, 26); x.fillStyle = '#16171a'; for (let i = -1; i < 12; i++) { x.beginPath(); x.moveTo(i * 26, 26); x.lineTo(i * 26 + 13, 26); x.lineTo(i * 26 + 33, 0); x.lineTo(i * 26 + 20, 0); x.fill(); } x.restore();
  for (let i = 0; i < 60; i++) { x.strokeStyle = `rgba(190,190,175,${.10 + z() * .25})`; x.lineWidth = .6 + z(); const a = z() * 256, b = z() * 256, w = z() * 6.28, l = 4 + z() * 26; x.beginPath(); x.moveTo(a, b); x.lineTo(a + Math.cos(w) * l, b + Math.sin(w) * l); x.stroke(); } return bild(c);
}
const SEG = [0b1110111, 0b0100100, 0b1011101, 0b1101101, 0b0101110, 0b1101011, 0b1111011, 0b0100101, 0b1111111, 0b1101111]; // oben, links oben, rechts oben, Mitte, links unten, rechts unten, unten

export class Ladung {
  constructor(b) {
    this.b = b; const g = this.g = new T.Group; this.S = []; const W = punkt(255, 255, 255, 255), F = punkt(128, 128, 128, 128);
    const st = (farbe, rau, met = 0, d = W, x = {}) => { const s = b.dingstoff({d, n: F, m: W, farbe, rmn: [0, rau, met, 0], ...x}); this.S.push(s); return s; }, box = (w, h, t) => new T.BoxGeometry(w, h, t);
    const blech = st([1, 1, 1], .46, .15, kofferbild()), dunkel = st([.035, .037, .040], .42), metall = st([.42, .43, .45], .32, .9), masse = st([.44, .30, .13], .72), band = st([.016, .016, .018], .30);
    g.add(koerper(box(.38, .080, .25), blech, 0, .042), koerper(box(.394, .013, .264), metall, 0, .078), koerper(box(.394, .010, .264), metall, 0, .006), koerper(box(.11, .012, .02), dunkel, 0, .052, .142), koerper(box(.012, .012, .026), dunkel, -.05, .052, .131), koerper(box(.012, .012, .026), dunkel, .05, .052, .131));
    for (const z of [-.040, .040]) { g.add(koerper(stange(.0345, .30), masse, 0, .120, z, 0, 0, Math.PI / 2)); for (const x of [-.150, .150]) g.add(koerper(stange(.0362, .016, .002), dunkel, x, .120, z, 0, 0, Math.PI / 2)); }
    for (const x of [-.100, .100]) g.add(koerper(box(.024, .076, .158), band, x, .121));
    g.add(koerper(box(.124, .040, .080), dunkel, 0, .172), koerper(box(.016, .012, .016), metall, -.048, .196, .026), koerper(box(.016, .012, .016), metall, -.024, .196, .026));
    for (const [P, f] of [[[[-.06, .175, -.02], [-.10, .205, -.03], [-.165, .17, -.035], [-.158, .125, -.04]], [.55, .03, .02]], [[[-.06, .170, .012], [-.11, .195, .03], [-.172, .165, .045], [-.158, .125, .042]], [.02, .09, .42]], [[[.06, .172, .0], [.10, .215, .005], [.168, .17, -.02], [.158, .124, -.038]], [.62, .40, .03]], [[[.06, .168, .018], [.105, .19, .05], [.174, .15, .055], [.158, .118, .042]], [.05, .05, .055]]]) g.add(koerper(kabel(P), st(f, .38)));
    this.c = leinwand(128, 48); this.t = bild(this.c); this.anzeige = st([1, 1, 1], .2, 0, this.t, {glutbild: 2.6}); const pl = koerper(new T.PlaneGeometry(.084, .032), this.anzeige, .006, .1927, -.012, -Math.PI / 2); g.add(pl); this.lampe = st([.3, .02, .01], .25); const k = new T.LatheGeometry([[.007, 0], [.007, .004], [.005, .008], [0, .0095]].map(p => new T.Vector2(...p)), 14); k.computeVertexNormals(); g.add(koerper(k, this.lampe, .040, .192, .026)); this.text('--');
  }
  text(s) { // Siebensegment: "0:37" oder "--"
    if (s === this.steht) return; this.steht = s; const x = this.c.getContext('2d'); x.fillStyle = '#050505'; x.fillRect(0, 0, 128, 48); const breit = s === '--' ? 64 : 92; let o = (128 - breit) / 2; const ziffer = (n, p) => { const B = [[4, 2, 16, 4], [1, 5, 4, 15], [19, 5, 4, 15], [4, 20, 16, 4], [1, 24, 4, 15], [19, 24, 4, 15], [4, 38, 16, 4]]; B.forEach(([a, b, c, d], i) => { x.fillStyle = n >> i & 1 ? '#ff2a12' : '#1d0603'; x.fillRect(p + a, b + 2, c, d); }); };
    for (const z of s) { if (z === ':') { x.fillStyle = '#ff2a12'; x.fillRect(o + 2, 15, 4, 5); x.fillRect(o + 2, 29, 4, 5); o += 10; } else { ziffer(z === '-' ? 8 : SEG[+z], o); o += 30; } } this.t.needsUpdate = true;
  }
  legen(o, scharf) { this.scharf = scharf; this.g.position.set(o.x, o.y + .002, o.z); this.g.rotation.y = (o.x * 7.1 + o.z * 3.7) % 6.28; this.g.updateMatrixWorld(true); const z = this.b.zoneAn(this.g.position); for (const s of this.S) this.b.umgebung(s, z); this.b.szene.add(this.g); if (!scharf) { this.text('--'); this.lampe.uniforms.uGlut.value.set(.05, 0, 0); } }
  weg() { this.b.szene.remove(this.g); this.scharf = false; }
  // zeit: Sekunden bis zur Explosion; gibt true zurück, wenn es gerade piepst
  bild(zeit, uhr) { const z = Math.max(0, Math.ceil(zeit)), takt = zeit < 10 ? 4 : zeit < 20 ? 2 : 1, p = uhr * takt % 1, an = p < .22; this.text(`${z / 60 | 0}:${String(z % 60).padStart(2, '0')}`); this.lampe.uniforms.uGlut.value.set(an ? 16 : .15, an ? 1.2 : 0, an ? .5 : 0); const neu = p < (this.p || 0); this.p = p; return neu; }
}
