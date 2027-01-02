// Ego-Ansicht: Waffe und Hände vor der Kamera. Haltung, Atmen, Schritte, Rückstoss, Zielen, Nachladen, Werfen sind gerechnet.
// Waffenraum: Ursprung in der Gabel der Griffhand, -z nach vorn, +y nach oben, Meter.
import * as T from './drei.js';
import * as G from './glsl.js';
import {DAZU} from './bild.js';
import {packung} from './laden.js';
const V3 = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), GR = Math.PI / 180, klemm = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, weich = t => (t = klemm(t), t * t * (3 - 2 * t)), mix = (a, b, t) => a + (b - a) * t, V = value => ({value});
// Verlauf über Stützstellen [t, Werte...], dazwischen weich
export function verlauf(K, t) { if (t <= K[0][0]) return K[0].slice(1); for (let i = 1; i < K.length; i++) if (t < K[i][0]) { const a = K[i - 1], b = K[i], s = weich((t - a[0]) / (b[0] - a[0])); return a.slice(1).map((x, j) => x + (b[j + 1] - x) * s); } return K[K.length - 1].slice(1); }
class Feder { constructor(hart = 170, daempf = 20) { this.h = hart; this.d = daempf; this.x = 0; this.v = 0; } schritt(dt, ziel = 0) { const n = Math.max(1, Math.ceil(dt / .008)), q = dt / n; for (let i = 0; i < n; i++) { this.v += ((ziel - this.x) * this.h - this.v * this.d) * q; this.x += this.v * q; } return this.x; } }

export function netzAus(k, e) { const g = new T.BufferGeometry, A = (n, f, s, norm) => g.setAttribute(n, new T.BufferAttribute(k.feld(f), s, norm)); A('position', e.p, 3, false); A('normal', e.no, 4, true); A('tangent', e.ta, 4, true); A('uv', e.uv, 2, true); if (e.hi) { A('skinIndex', e.hi, 4, false); A('skinWeight', e.hw, 4, true); } g.setIndex(new T.BufferAttribute(k.feld(e.i), 1)); g.boundingSphere = new T.Sphere(V3(), 1e6); return g; }
export const bildsatz = (b, name, stufe) => Promise.all([b.eins(name + '_d', false, true, stufe), b.eins(name + '_n', true, false, stufe), b.eins(name + '_m', false, false, stufe)]).then(([d, n, m]) => ({d, n, m}));

// Hand mit Fingern: rechnet aus Winkeln die Matrizen der Knochen (rechte Hand, links gespiegelt)
class Hand {
  constructor(k, stoffart, links) {
    this.k = k; this.links = links; const n = k.knochen.length; this.n = n; this.M = Array.from({length: n}, () => new T.Matrix4); this.kopf = k.knochen.map(b => V3(...k.kopf[b])); this.ende = k.knochen.map(b => V3(...k.ende[b])); this.achse = k.finger.map(f => V3(...k.achse[f])); this.spreiz = V3(...k.spreiz);
    this.daten = new Float32Array(n * 16); this.bild = new T.DataTexture(this.daten, n * 4, 1, T.RGBAFormat, T.FloatType); this.bild.minFilter = this.bild.magFilter = T.NearestFilter; this.bild.needsUpdate = true; this.stoff = stoffart; this.netz = new T.Mesh(netzAus(k, k.teile[links ? 'links' : 'rechts']), stoffart); this.netz.frustumCulled = false; this.netz.matrixAutoUpdate = false; this.netz.onBeforeRender = () => { stoffart.uniforms.boneTexture.value = this.bild; stoffart.uniformsNeedUpdate = true; };
    this.w = new Float32Array((n - 2) * 2); this.q = new T.Quaternion; this.p = V3(); this.unter = this.kopf[0].clone().sub(this.kopf[1]).normalize(); this.a = new T.Matrix4; this.b = new T.Matrix4; this.r = new T.Matrix4; this.v = V3(); this.u = V3(); this.qq = new T.Quaternion;
  }
  // lage: Ruhehaltung (rechte Hand) -> Blickraum; ell: Ort des Ellbogens im Blickraum
  stellen(lage, w, ell) {
    const {M, kopf, a, b, r, v} = this, S = this.links ? SPIEGEL : null; if (S) { a.multiplyMatrices(S, lage); } else a.copy(lage); // a: Ruhe der rechten Hand -> Blickraum (bei links gespiegelt)
    M[1].identity(); for (let f = 0; f < 5; f++) { b.identity(); for (let i = 0; i < 3; i++) { const j = f * 3 + i, h = kopf[j + 2]; r.makeTranslation(h.x, h.y, h.z); b.multiply(r); r.makeRotationAxis(this.achse[f], w[j * 2] * GR); b.multiply(r); if (w[j * 2 + 1]) { r.makeRotationAxis(this.spreiz, w[j * 2 + 1] * GR); b.multiply(r); } r.makeTranslation(-h.x, -h.y, -h.z); b.multiply(r); M[j + 2].copy(b); } }
    // Unterarm zeigt zum Ellbogen; der Knick am Handgelenk hat eine Grenze
    r.copy(a).invert(); v.copy(ell).applyMatrix4(r).sub(kopf[1]).normalize(); const c = klemm(v.dot(this.unter), -1, 1), w_ = Math.acos(c), m = (S ? 72 : 128) * GR; this.qq.setFromUnitVectors(this.unter, v); if (w_ > m) this.qq.slerpQuaternions(EINS, this.qq, m / w_); r.makeRotationFromQuaternion(this.qq); const h = kopf[1]; this.u.copy(h).applyMatrix4(r); r.setPosition(h.x - this.u.x, h.y - this.u.y, h.z - this.u.z); M[0].copy(r);
    // Netz der linken Hand ist schon gespiegelt: B = A * M * S
    for (let i = 0; i < this.n; i++) { b.multiplyMatrices(a, M[i]); if (S) b.multiply(S); b.toArray(this.daten, i * 16); } this.bild.needsUpdate = true;
  }
}
const SPIEGEL = new T.Matrix4().makeScale(-1, 1, 1), EINS = new T.Quaternion;

const GLAS_E = `${G.KOPF} uniform mat4 projectionMatrix, viewMatrix, modelMatrix; in vec3 position; out vec3 v; void main() { v = position; gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.); }`;
const GLAS_F = `${G.KOPF} layout(location = 0) out vec4 aus; in vec3 v; uniform vec3 uAuge, uFarbe; uniform float uArt, uHell; void main() { vec3 d = v - uAuge; vec2 q = d.xy / max(-d.z, 1e-4); float r = length(q), px = max(fwidth(q.y), 1e-5); float R = max(.0017, px * 1.25), a = 1. - smoothstep(R, R + px * 1.6, r); a += .34 * exp(-r * r / .000022);
  if (uArt > .5) { float k = 1. - smoothstep(.0005, .0005 + px * 1.5, abs(r - .0135)); k *= step(.0022, min(abs(q.x), abs(q.y))); a += k * .9; } float rand = .018; aus = vec4(stauchen(uFarbe * a * uHell + vec3(.6, .75, 1.) * rand * .12 * uHell), 0.); }`;

// Grundstellungen [Ort x, y, z, Drehung x, y, z in Grad] je Art; dazu Abstand des Auges vom Visier und Öffnung beim Zielen
const HALT = {
  sturm: {huefte: [.116, -.168, -.285, .4, 3.0, -2.5], renn: [.050, -.168, -.190, -7, 44, 12], auge: .205, oeffnung: 41, ell: [[.30, -.44, .12], [-.34, -.46, -.10]]},
  mp: {huefte: [.112, -.160, -.290, .4, 3.2, -2.5], renn: [.060, -.160, -.215, 16, 30, 16], auge: .20, oeffnung: 42, ell: [[.30, -.44, .10], [-.34, -.44, -.04]]},
  schrot: {huefte: [.116, -.166, -.270, .3, 2.8, -2.5], renn: [.055, -.172, -.180, -8, 46, 12], auge: .24, oeffnung: 44, ell: [[.30, -.44, .12], [-.34, -.46, -.12]]},
  praez: {huefte: [.118, -.176, -.250, .3, 2.6, -2.5], renn: [.055, -.178, -.170, -9, 48, 12], auge: .12, oeffnung: 36, ell: [[.30, -.44, .12], [-.34, -.48, -.10]]},
  lmg: {huefte: [.124, -.190, -.265, .5, 2.9, -2.5], renn: [.060, -.190, -.180, -8, 42, 10], auge: .22, oeffnung: 41, ell: [[.30, -.44, .12], [-.34, -.48, -.10]]},
  pistole: {huefte: [.088, -.136, -.330, .4, 2.2, -2], renn: [.080, -.190, -.255, 34, 10, 8], auge: .43, oeffnung: 42, ell: [[.27, -.42, .06], [-.28, -.42, .06]], ellz: [[.21, -.60, -.10], [-.24, -.60, -.12]]},
};

export class EgoSicht {
  constructor(bild, {ordner = '/assets/kaltfront/waffen/'} = {}) { this.b = bild; this.ordner = ordner; this.lager = new Map; this.gr = new T.Group; this.gr.matrixAutoUpdate = false; this.gr.matrixWorldAutoUpdate = false; bild.vorn.add(this.gr); this.w = null; this.zeit = 0; this.ton = () => {};
    this.F = {z: new Feder(210, 21), x: new Feder(240, 19), y: new Feder(200, 18), r: new Feder(160, 15), hoch: new Feder(190, 20), blx: new Feder(120, 17), bly: new Feder(120, 17), nei: new Feder(70, 13), lan: new Feder(140, 15), gx: new Feder(90, 15), gz: new Feder(90, 15)}; this.M = new T.Matrix4; this.P = new T.Matrix4; this.H = new T.Matrix4; this.hk = V3(); this.muend = V3(); this.welt = V3(); this.kn = 0; this.sprint = 0; this.zielen = 0; this.verschl = 0; this.leer = false; this.an = true; this.ladeT = -1; this.alt = {dreh: 0, neig: 0}; this.nachT = 9; this.pump = 9; this.wurf = null; this.licht = V3(); }
  async arme() { const [k, t] = await Promise.all([packung(this.ordner + 'arm.bin'), bildsatz(this.b.bilder, 'w_arm', this.b.stufe < 1 ? 2 : this.b.stufe < 2 ? 1 : 0)]), st = () => this.b.dingstoff({...t, knochen: true, fest: .65}); this.hr = new Hand(k, st(), false); this.hl = new Hand(k, st(), true); { const o = n => V3(...k.kopf[n]), fd = o('middle_01').sub(o('hand')).normalize(), q = o('index_01').sub(o('pinky_01')), s = q.addScaledVector(fd, -q.dot(fd)).normalize(), n = s.clone().cross(fd), R = new T.Matrix4().makeBasis(fd, s, n), Z = new T.Matrix4().makeBasis(V3(0, 0, -1), V3(0, 1, 0), V3(-1, 0, 0)); WURFQ.setFromRotationMatrix(Z.multiply(R.transpose())); } this.hr.netz.renderOrder = this.hl.netz.renderOrder = 1; this.b.vorn.add(this.hr.netz, this.hl.netz); for (const h of [this.hr, this.hl]) { h.netz.matrixWorldAutoUpdate = false; } return k; }
  async laden(name) { // Modell und Bilder einer Waffe
    if (this.lager.has(name)) return this.lager.get(name); const p = (async () => { const [k, t] = await Promise.all([packung(`${this.ordner}${name}.bin`), bildsatz(this.b.bilder, 'w_' + name, this.b.stufe < 1 ? 2 : this.b.stufe < 2 ? 1 : 0)]), st = this.b.dingstoff({...t, fest: .65}), o = new T.Group, teil = {}; for (const g in k.teile) { const m = new T.Mesh(netzAus(k, k.teile[g]), st); m.frustumCulled = false; m.name = g; m.matrixAutoUpdate = false; teil[g] = m; o.add(m); } o.matrixAutoUpdate = false; o.visible = false; o.matrixWorldAutoUpdate = true; this.gr.add(o);
      const gl = k.punkte.glas; if (gl) { const [x, y, z, w, h] = gl, g = new T.PlaneGeometry(w, h); g.translate(x, y, z); const m = new T.Mesh(g, new T.RawShaderMaterial({glslVersion: T.GLSL3, vertexShader: GLAS_E, fragmentShader: GLAS_F, uniforms: {uAuge: V(V3()), uFarbe: V(V3(1, .16, .035)), uArt: V(k.punkte.kreis ? 1 : 0), uHell: V(1)}, side: T.DoubleSide, ...DAZU})); m.frustumCulled = false; m.matrixAutoUpdate = false; m.renderOrder = 3; teil.glas = m; o.add(m); }
      const gr = {}; for (const n in k.griffe) { const q = k.griffe[n], m = new T.Matrix4().fromArray(q.lage), p = V3(), r = new T.Quaternion, s = V3(); m.decompose(p, r, s); gr[n] = {p, q: r, w: new Float32Array(q.w.flat())}; } return {k, name, o, teil, st, griff: gr, punkte: k.punkte}; })(); this.lager.set(name, p); return p; }
  async nehmen(name, art) { const m = await this.laden(name); if (this.w && this.w !== m) this.w.o.visible = false; this.w = m; this.art = art; this.hal = HALT[art]; m.o.visible = true; this.verschl = 0; this.leer = false; return m; }
  setze(m, art) { if (this.w === m) return; if (this.w) this.w.o.visible = false; this.w = m; this.art = art; this.hal = HALT[art]; m.o.visible = true; this.verschl = 0; this.ladeT = -1; this.nachT = 9; }

  // ein Schuss der eigenen Figur
  schuss(w) { const s = {sturm: 1, mp: .72, schrot: 2.5, praez: 2.9, lmg: 1.05, pistole: 1.25}[this.art], z = 1 - .45 * this.zielen, R = Math.random; this.F.z.v += .62 * s * z; this.F.x.v += (26 + R() * 8) * s * z; this.F.y.v += (R() - .5) * 30 * s * z; this.F.r.v += (R() - .5) * 90 * s * z; this.F.hoch.v += .10 * s * z; this.verschl = 1; this.nachT = 0; }
  // f: eigene Figur, d: Drehung seit dem letzten Bild {dx, dy}
  bild(dt, f, {dx = 0, dy = 0} = {}) {
    if (!this.w || !this.hr) return; this.zeit += dt; const t = this.zeit, F = this.F, g = f.g, w = f.waffen[f.nr], W = w.w, h = this.hal, z = this.zielen = f.zielen, zw = weich(z), fern = 1 - zw * .88, tempo = Math.hypot(g.vx, g.vz), geht = g.boden && !g.rutsch ? klemm(tempo / 4.5, 0, 1.45) : 0; this.nachT += dt;
    this.sprint = mix(this.sprint, g.renn && g.boden && !f.laden && f.wurfT <= 0 && f.messerT <= 0 && f.zieh <= 0 ? 1 : 0, 1 - Math.exp(-dt * 11)); const sp = weich(this.sprint), du = g.duck * (1 - zw);
    const O = h.huefte.map((x, i) => mix(x, h.renn[i], sp)), vis = this.w.punkte.visier, Z = [-vis[0], -vis[1], -h.auge - vis[2], 0, 0, 0]; let [px, py, pz, rx, ry, rz] = O.map((x, i) => mix(x, Z[i], zw)); const eng = this.eng = klemm((1 - this.b.w / this.b.h) / .5), ew = eng * (1 - zw); px -= ew * .042; pz -= ew * .075; py += ew * .012; ry += ew * 2;
    const bogen = Math.sin(zw * Math.PI); rz += bogen * 5; py -= bogen * .006;
    // Schritte: zwei Schritte je Welle
    const lang = g.renn ? 2.15 : g.duck > .5 ? 1.35 : 1.62, ph = g.schritt / lang * Math.PI, a = geht * fern; this.kn = ph; const ss = Math.sin(ph), cc = Math.cos(ph), s2 = Math.abs(ss); px += ss * .0085 * a * (1 + sp * 1.5); py += (-s2 * .0095 + .004) * a * (1 + sp * 1.1); pz += cc * .004 * a; rz += ss * 1.5 * a * (1 + sp * 2.2); rx += -s2 * .8 * a * (1 + sp); ry += ss * .9 * a * (1 + sp * 2);
    // Atem
    px += Math.sin(t * .85) * .0013 * fern; py += Math.sin(t * 1.7) * .0015 * fern; rx += Math.sin(t * 1.7 + 1) * .22 * fern; ry += Math.sin(t * .6) * .2 * fern;
    // Nachlaufen beim Umsehen, Neigen beim Seitwärtsgehen
    const gq = dt > 0 ? 1 / dt : 0; F.blx.schritt(dt, klemm(dx * gq * .35, -3.2, 3.2)); F.bly.schritt(dt, klemm(dy * gq * .35, -2.6, 2.6)); const lb = 1 - zw * .74; ry += F.blx.x * lb * 1.1; px += F.blx.x * .0042 * lb; rx -= F.bly.x * lb; py -= F.bly.x * .0036 * lb; rz += F.blx.x * lb * .9;
    const sd = Math.sin(f.dreh), cd = Math.cos(f.dreh), quer = g.vx * cd - g.vz * sd, vorw = -g.vx * sd - g.vz * cd; F.nei.schritt(dt, klemm(quer / 4.5, -1, 1)); F.gz.schritt(dt, klemm(vorw / 4.5, -1, 1.2)); rz -= F.nei.x * 2.6 * fern; px -= F.nei.x * .004 * fern; pz += F.gz.x * .008 * fern;
    // Springen, landen, rutschen, ducken
    F.lan.schritt(dt, g.boden ? 0 : klemm(-g.vy * .010, -.045, .05)); if (g.landung > 2) F.lan.v -= Math.min(1.1, g.landung * .085); py += F.lan.x * fern; rx += F.lan.x * 95 * fern; rz += (g.rutsch > 0 ? 9 : 0) * fern; py += du * .012; px -= du * .006; rz -= du * 3.5;
    // Rückstoss
    pz += klemm(F.z.schritt(dt), -.02, .09) * (1 - zw * .35); rx += F.x.schritt(dt) * (1 - zw * .62); ry += F.y.schritt(dt) * (1 - zw * .6); rz += F.r.schritt(dt) * (1 - zw * .55); py += F.hoch.schritt(dt) * (1 - zw * .4);
    // Ziehen und Wegstecken
    if (f.zieh > 0) { const q = weich(f.zieh / W.ziehen); py -= q * .23; rx -= q * 46; rz += q * 18; } if (g.kletter > 0) { const q = Math.sin(klemm(g.kletter) * Math.PI); py -= q * .2; rx -= q * 40; }
    // Nachladen
    const L = this.hand = {p: null, g: null}, lad = this.ablauf(f, w, W); px += lad.o[0]; py += lad.o[1]; pz += lad.o[2]; rx += lad.r[0]; ry += lad.r[1]; rz += lad.r[2];
    if (f.wurfT > 0) { const q = Math.sin(klemm(1 - f.wurfT / .72) * Math.PI); px += q * .05; py -= q * .11; rz -= q * 24; ry -= q * 8; } if (f.messerT > 0) { const q = Math.sin(klemm(1 - f.messerT / .68) * Math.PI); px += q * .05; py -= q * .07; rz -= q * 20; rx -= q * 10; }
    const kopplung = this.stoss || 0; rx += kopplung;
    // Matrix Waffe -> Blick
    EU.set(rx * GR, ry * GR, rz * GR, 'YXZ'); QU.setFromEuler(EU); this.M.compose(VP.set(px, py, pz), QU, VS.set(1, 1, 1)); const cam = this.b.kam.matrixWorld; this.gr.matrix.multiplyMatrices(cam, this.M); this.gr.matrixWorld.copy(this.gr.matrix);
    // bewegte Teile
    const t_ = this.w.teil, v = this.verschl; const vs = this.w.punkte.hub || .05; if (this.art === 'praez' || this.art === 'schrot') this.verschl = 0; else this.verschl = this.leer ? 1 : Math.max(0, v - dt / .055); const off = this.leer || lad.offen ? 1 : Math.sin(klemm(this.verschl) * Math.PI * .5); if (t_.verschluss && this.art !== 'praez') t_.verschluss.matrix.makeTranslation(0, 0, (this.art === 'schrot' ? lad.pump : off) * vs); if (t_.hebel) t_.hebel.matrix.makeTranslation(0, 0, lad.hebel * vs); if (t_.vorderschaft) t_.vorderschaft.matrix.makeTranslation(0, 0, lad.pump * (this.w.punkte.pump || .075)); if (t_.kammer) { const [kz, kr] = lad.kammer, c = this.w.punkte.kammer; t_.kammer.matrix.makeTranslation(0, c[1], kz * vs).multiply(R1.makeRotationZ(kr * GR)).multiply(R2.makeTranslation(0, -c[1], 0)); }
    if (t_.abzug) { const c = this.w.punkte.abzug || [0, .006, -.034]; t_.abzug.matrix.makeTranslation(c[0], c[1], c[2]).multiply(R1.makeRotationX((this.nachT < .09 ? 1 : 0) * .28)).multiply(R2.makeTranslation(-c[0], -c[1], -c[2])); } if (t_.magazin) { t_.magazin.matrix.makeTranslation(...lad.mag).multiply(R1.makeRotationX(lad.magr * GR)); t_.magazin.visible = lad.magda; } if (t_.patrone) { t_.patrone.visible = !!lad.patrone; if (lad.patrone) t_.patrone.matrix.makeTranslation(...lad.patrone); }
    if (t_.glas) { const u = t_.glas.material.uniforms; u.uAuge.value.set(0, 0, 0).applyMatrix4(R1.copy(this.M).invert()); u.uHell.value = 1.25 / Math.max(.2, this.b.bel); }
    for (const c of this.w.o.children) c.matrixWorldNeedsUpdate = true; this.w.o.matrixWorld.copy(this.gr.matrixWorld); for (const c of this.w.o.children) c.matrixWorld.multiplyMatrices(this.gr.matrixWorld, c.matrix);
    // Hände
    this.haende(f, lad, dt, cam); const p = this.w.punkte.muendung; this.muend.set(...p).applyMatrix4(this.M); this.b.vkam.fov = mix(52 + this.eng * 9, h.oeffnung + this.eng * 9, zw); const pw = this.b.vkam.fov; if (pw !== this.altFov) { this.altFov = pw; this.b.vkam.updateProjectionMatrix(); }
    const s = Math.tan(this.b.kam.fov * GR / 2) / Math.tan(pw * GR / 2); this.welt.set(this.muend.x * s, this.muend.y * s, this.muend.z).applyMatrix4(cam);
    this.licht.set(.05, -.1, -.25).applyMatrix4(cam); for (const st of [this.w.st, this.hr.stoff, this.hl.stoff]) { this.b.umgebung(st, this.b.zone, this.licht); st.uniforms.uLichtOrt.value.copy(this.licht); }
  }
  // Nachladen, Durchladen: Verschiebung der Waffe, Ort von Magazin und linker Hand
  ablauf(f, w, W) {
    const A = {o: [0, 0, 0], r: [0, 0, 0], mag: [0, 0, 0], magr: 0, magda: true, hebel: 0, offen: false, pump: 0, kammer: [0, 0], links: [['links', 1]], lo: [0, 0, 0], rechts: null, patrone: null}, art = this.art, gr = this.w.griff; if (f.laden <= 0) { if (this.ladeT >= 0) { this.ladeT = -1; } this.marke = 0; }
    if (f.laden > 0 && !W.einzeln) {
      const ganz = f.ladenGanz || W.laden, t = klemm(1 - f.laden / ganz), leer = this.ladeleer ?? false; if (this.ladeT < 0) { this.ladeleer = w.mag === 0; this.marke = 0; } this.ladeT = t; const L = this.ladeleer, e = L ? .80 : 1, u = klemm(t / e), pi = art === 'pistole'; A.offen = L && t < .86 && art !== 'lmg';
      const H = verlauf([[0, 0, 0, 0, 0, 0, 0], [.13, -.030, .072, -.030, 11, 7, -25], [.34, -.042, .088, -.040, 15, 10, -32], [.55, -.036, .076, -.034, 13, 8, -28], [.60, -.034, .094, -.036, 16, 8, -27], [.68, -.030, .070, -.030, 11, 7, -25], [.86, -.010, .020, -.006, 3, 2, -6], [1, 0, 0, 0, 0, 0, 0]], u); if (pi) { H[0] *= 1.1; H[1] *= 1.45; H[2] *= 1.6; H[3] *= 1.5; H[5] *= .8; } A.o = H.slice(0, 3); A.r = H.slice(3);
      const m = verlauf([[0, 0, 0, 0, 0], [.15, 0, 0, 0, 0], [.19, 0, -.018, 0, 0], [.33, -.06, -.34, .07, 18], [.40, -.05, -.34, .06, 14], [.54, -.006, -.075, .004, 4], [.575, 0, -.030, 0, 0], [.60, 0, 0, 0, 0]], u); A.mag = m.slice(0, 3); A.magr = m[3]; if (pi) { A.mag[1] *= .8; A.mag[2] += -A.mag[1] * .28; }
      const hin = weich((u - .02) / .11), her = weich((u - (L ? .74 : .66)) / .24); A.links = [['links', 1 - hin + hin * her], ['magazin', hin * (1 - her)]]; A.lo = her > 0 ? [0, 0, 0] : A.mag.map(x => x * hin); if (!gr.magazin) A.links = [['links', 1]];
      if (L) { const s = weich((t - .60) / .10), b = weich((t - .82) / .14), q = s * (1 - b); if (pi) { A.hebel = 0; } A.links = [['links', (1 - q) * (1 - hin + hin * her) + 0], ['magazin', (1 - q) * hin * (1 - her)], ['links', 0]]; A.schlag = q; A.r[0] += Math.sin(klemm((t - .72) / .08) * Math.PI) * 3; }
      for (const [m, n] of [[.15, 'magRaus'], [.585, 'magRein'], ...(L ? [[.93, 'verschluss']] : [])]) if (u >= m && !(this.marke & (1 << Math.round(m * 20)))) { this.marke |= 1 << Math.round(m * 20); this.ton(n); if (n === 'magRein') { this.F.hoch.v += .16; this.F.x.v += 9; } }
      if (this.leer && t > .86) { this.leer = false; } }
    else if (f.laden > 0) { // Patrone für Patrone
      const t = klemm(1 - f.laden / W.laden), ein = this.einz = Math.min(1, (this.einz || 0) + .09); A.o = [-.035 * ein, .080 * ein, -.030 * ein]; A.r = [17 * ein, 10 * ein, -34 * ein]; const q = verlauf([[0, 0, -.16, .05], [.30, 0, -.05, .012], [.55, 0, 0, 0], [.72, 0, -.01, -.02], [1, 0, -.16, .05]], t); if (gr.magazin) { A.links = [['links', 1 - ein], ['magazin', ein]]; A.lo = q.map(x => x * ein); } A.patrone = t < .62 ? q.slice() : null; if (t > .5 && !this.klick) { this.klick = true; this.F.x.v += 6; this.ton('patrone'); } if (t < .3) this.klick = false; }
    else if (this.einz > 0) { this.einz = Math.max(0, this.einz - .06); const e = weich(this.einz); A.o = [-.035 * e, .080 * e, -.030 * e]; A.r = [17 * e, 10 * e, -34 * e]; if (gr.magazin) A.links = [['links', 1 - e], ['magazin', e]]; A.lo = [0, -.1 * e, .03 * e]; }
    if (art === 'schrot' && this.nachT < .8 && f.laden <= 0) { const t = this.nachT, p = verlauf([[.16, 0], [.30, 1], [.36, 1], [.52, 0]], t)[0]; A.pump = p; A.r[0] += p * 4; A.r[2] += p * 3; A.o[1] += p * .008; A.lo = [0, 0, p * (this.w.punkte.pump || .075)]; if (t > .18 && !this.pk) { this.pk = true; this.ton('pump'); } } else this.pk = false;
    if (art === 'praez' && this.nachT < 1.2 && f.laden <= 0 || art === 'praez' && f.laden > 0 && this.ladeleer && this.ladeT > .78) { const t = f.laden > 0 ? (this.ladeT - .78) / .22 * .9 + .16 : this.nachT, r = verlauf([[.20, 0], [.34, 62], [.86, 62], [.98, 0]], t)[0], z = verlauf([[.34, 0], [.50, 1], [.62, 1], [.84, 0]], t)[0]; A.kammer = [z, r]; const q = weich((t - .08) / .17) * (1 - weich((t - .93) / .22)); A.rechts = {q, z, r}; const k = q * (1 - this.zielen * .7); A.o[1] -= k * .03; A.o[2] -= k * .12; A.r[0] += k * 9; A.r[1] += k * 4; A.r[2] += k * 22; if (t > .3 && !this.kk) { this.kk = true; this.ton('kammer'); } } else this.kk = false;
    return A;
  }
  // Haltung mischen: Liste [Name, Anteil]; Ergebnis in HQ (Ort, Drehung, Winkel)
  // Gemischt wird die Handmitte, nicht der weit entfernte Nullpunkt des Netzes: so geht die Hand gerade von Griff zu Griff
  mischen(L, aus) { const m = this.hr.kopf[5]; let s = 0; aus.p.set(0, 0, 0); aus.w.fill(0); let erst = true; for (const [n, a] of L) { const g = this.w.griff[n]; if (!g || a <= 1e-4) continue; s += a; aus.p.addScaledVector(VT.copy(m).applyQuaternion(g.q).add(g.p), a); for (let i = 0; i < aus.w.length; i++) aus.w[i] += g.w[i] * a; if (erst) { aus.q.copy(g.q); erst = false; } else aus.q.slerp(g.q, a / s); } if (s > 0) { aus.p.divideScalar(s).sub(VT.copy(m).applyQuaternion(aus.q)); for (let i = 0; i < aus.w.length; i++) aus.w[i] /= s; } return aus; }
  haende(f, lad, dt, cam) {
    const E = this.hal.ell, H = HQ, zi = this.zielen; // rechts
    this.mischen([['rechts', 1]], H); if (this.nachT < .09) { H.w[2] += 7; H.w[4] += 6; } this.H.compose(H.p, H.q, VS.set(1, 1, 1)); if (lad.rechts && lad.rechts.q > 0 && this.w.griff.kammer) { const {q, z, r} = lad.rechts, k = this.w.griff.kammer, c = this.w.punkte.kammer[1], K = this.w.punkte.knauf, a = r * GR, y = K[1] - c, m = this.hr.kopf[5]; // der Knauf läuft im Kreis um den Verschluss, die Hand geht mit und dreht sich halb mit
      QU.setFromAxisAngle(ZA, a * .45); VP.copy(m).applyQuaternion(k.q).add(k.p).sub(VT.set(K[0], K[1], K[2])).applyQuaternion(QU).add(VT.set(K[0] * Math.cos(a) - y * Math.sin(a), K[0] * Math.sin(a) + y * Math.cos(a) + c, K[2] + z * this.w.punkte.hub)); QU.multiply(k.q); H.p.add(VT.copy(m).applyQuaternion(H.q)).lerp(VP, q); H.q.slerp(QU, q); H.p.sub(VT.copy(m).applyQuaternion(H.q)); for (let i = 0; i < H.w.length; i++) H.w[i] = mix(H.w[i], k.w[i], q); this.H.compose(H.p, H.q, VS.set(1, 1, 1)); }
    this.P.multiplyMatrices(this.M, this.H); VE.set(E[0][0], E[0][1], E[0][2]); if (this.hal.ellz) VE.lerp(VT.fromArray(this.hal.ellz[0]), zi); else { VE.x -= zi * .05; VE.y += zi * .05; } this.hr.stellen(this.P, H.w, VE); this.hr.netz.matrixWorld.copy(cam);
    // links
    this.mischen(lad.links, H); H.p.x -= lad.lo[0]; H.p.y += lad.lo[1]; H.p.z += lad.lo[2]; if (lad.schlag > 0) { const q = lad.schlag, s = this.w.punkte.riegel || [-.03, .022, -.080]; VP.set(-s[0] + .015, s[1] - .03, s[2] + .075); H.p.lerp(VP, q * .9); }
    this.H.compose(H.p, H.q, VS.set(1, 1, 1)); R1.copy(this.M); R2.multiplyMatrices(SPIEGEL, R1).multiply(SPIEGEL); this.P.multiplyMatrices(R2, this.H); VE.set(E[1][0], E[1][1], E[1][2]); if (this.hal.ellz) VE.lerp(VT.fromArray(this.hal.ellz[1]), zi);
    if (f.wurfT > 0 || f.messerT > 0) { // eigener Weg der linken Hand: Ausholen und Werfen, Stich
      const wurf = f.wurfT > 0, t = klemm(1 - (wurf ? f.wurfT / .72 : f.messerT / .68)), K = wurf ? [[0, .16, -.42, -.10, 0, 0, 0], [.22, .17, -.16, -.16, 46, 12, -18], [.44, .13, -.09, -.20, 62, 6, -10], [.58, .04, -.10, -.46, -18, -8, 8], [.80, .10, -.34, -.34, -50, 0, 0], [1, .16, -.46, -.12, -40, 0, 0]] : [[0, .22, -.36, -.12, 0, 20, 40], [.20, .25, -.13, -.18, 8, 36, 62], [.36, .02, -.085, -.42, 0, -12, 78], [.52, -.10, -.11, -.38, -6, -42, 84], [.78, .04, -.34, -.24, -20, -10, 50], [1, .2, -.46, -.1, -20, 0, 40]], q = verlauf(K, t); EU.set(q[3] * GR, q[4] * GR, q[5] * GR, 'YXZ'); const fa = this.w.griff.magazin || this.w.griff.links; H.w.fill(0); for (let i = 0; i < 15; i++) H.w[i * 2] = [[30, 62, 40], [34, 66, 42], [36, 66, 42], [38, 64, 42], [12, 20, 22]][i / 3 | 0][i % 3] * (wurf && t > .52 ? .25 : 1); QU.setFromEuler(EU).multiply(WURFQ); this.P.compose(VP.set(q[0], q[1], q[2]), QU, VS.set(1, 1, 1)); R1.makeTranslation(-this.hl.kopf[1].x, -this.hl.kopf[1].y, -this.hl.kopf[1].z); this.P.multiply(R1); VE.set(-.30, -.50, .02); }
    // Ell im Spiegelraum: stellen() spiegelt die Lage selbst
    this.hl.stellen(this.P, H.w, VE); this.hl.netz.matrixWorld.copy(cam); this.hl.netz.visible = this.hr.netz.visible = this.an;
  }
  sichtbar(j) { this.an = j; if (this.w) this.w.o.visible = j; if (this.hr) this.hr.netz.visible = this.hl.netz.visible = j; }
}
const HQ = {p: V3(), q: new T.Quaternion, w: new Float32Array(30)}, EU = new T.Euler, QU = new T.Quaternion, VP = V3(), VS = V3(1, 1, 1), VE = V3(), VT = V3(), ZA = V3(0, 0, 1), R1 = new T.Matrix4, R2 = new T.Matrix4, WURFQ = new T.Quaternion;
