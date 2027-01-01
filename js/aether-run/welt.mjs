// Aether Run 3D – Welt: die Three.js-Sicht (v1.1, Premium-Look).
// Schlanke Fast-View-Philosophie bleibt: wenige geteilte Geometrien und
// Materialien, Segment-Recycling, keine Post-Processing-Kette. Der Look
// kommt aus Licht (Hemisphäre + Sonne), einem Farbverlauf-Himmel mit
// Sternen, Nebel-Schleiern und Planeten, Canvas-Texturen (Bahn mit
// Leucht-Linien, Warnstreifen), emissiven Äther-Kristallen und weichen
// Glow-Sprites statt aus teuren Effekten. Die Spiellogik lebt im Kern
// (kern.mjs) – hier wird nur dargestellt, was der Kern entscheidet.
// THREE kommt als globales Skript (js/vendor/three.min.js, r128).

import { SPUR_BREITE, REIHEN_ABSTAND, SEGMENT_LAENGE, mulberry32, hashSeed } from './kern.mjs?v=1';

// Drei Welten, farblich klar getrennt: Basalt = Glut-Sonnenuntergang,
// Orbit = kalter Weltraum, Perihelion = Sonnen-Nähe in Magenta/Gold.
// himmel/nebel/boden/akzent/akzent2/nebelDichte sind die Alt-Felder,
// der Rest steuert Himmel-Verlauf, Licht und Planeten der v1.1.
export const WELTEN = [
  { name: 'Basalt',     himmel: 0x11142e, himmelOben: 0x11142e, himmelHorizont: 0xc65a24, himmelUnten: 0x0a0610, nebel: 0x2a1620, boden: 0xcbb59f, fels: 0x5a4a52, akzent: 0xff9036, akzent2: 0x16faff, nebelDichte: 0.016, sonne: 0xffb37a, sonneStaerke: 1.15, hemiHimmel: 0x7a6fd0, hemiBoden: 0x2a1a12, planet: 0xc96f3f, planet2: 0x9fb6c9, planetRing: 0xffb37a },
  { name: 'Orbit',      himmel: 0x020610, himmelOben: 0x020610, himmelHorizont: 0x0e4a63, himmelUnten: 0x010204, nebel: 0x081826, boden: 0xa9c4d4, fels: 0x46586a, akzent: 0x16faff, akzent2: 0xff9036, nebelDichte: 0.014, sonne: 0xdff6ff, sonneStaerke: 1.0, hemiHimmel: 0x3d6a8a, hemiBoden: 0x0a121e, planet: 0xbfd9e8, planet2: 0x7fd0c9, planetRing: 0xbffcff },
  { name: 'Perihelion', himmel: 0x1c0526, himmelOben: 0x1c0526, himmelHorizont: 0xd94f30, himmelUnten: 0x0d0210, nebel: 0x26082a, boden: 0xd8b0cc, fels: 0x5c4660, akzent: 0xb98cff, akzent2: 0xffc44d, nebelDichte: 0.017, sonne: 0xffd9a0, sonneStaerke: 1.3, hemiHimmel: 0x8a4a9a, hemiBoden: 0x1e0a18, planet: 0x4a2c40, planet2: 0xff9a5c, planetRing: 0xffc44d },
];

const SEG_VORNE = 8;   // sichtbare Segmente nach vorn
const SEG_HINTEN = 1;
const WEISS = new THREE.Color(0xffffff);
const FARB_KEYS = ['oben', 'horizont', 'unten', 'nebel', 'boden', 'fels', 'akzent', 'akzent2', 'sonne', 'hemiHimmel', 'hemiBoden', 'planet', 'planet2', 'planetRing'];

function paletteVon(w) {
  return {
    oben: new THREE.Color(w.himmelOben), horizont: new THREE.Color(w.himmelHorizont),
    unten: new THREE.Color(w.himmelUnten), nebel: new THREE.Color(w.nebel),
    boden: new THREE.Color(w.boden), fels: new THREE.Color(w.fels),
    akzent: new THREE.Color(w.akzent), akzent2: new THREE.Color(w.akzent2),
    sonne: new THREE.Color(w.sonne), hemiHimmel: new THREE.Color(w.hemiHimmel),
    hemiBoden: new THREE.Color(w.hemiBoden), planet: new THREE.Color(w.planet),
    planet2: new THREE.Color(w.planet2), planetRing: new THREE.Color(w.planetRing),
    dichte: w.nebelDichte, sonneStaerke: w.sonneStaerke,
  };
}

function paletteKlon(p) {
  const k = { dichte: p.dichte, sonneStaerke: p.sonneStaerke };
  for (const key of FARB_KEYS) k[key] = p[key].clone();
  return k;
}

// --- Canvas-Texturen (prozedural, keine Dateien) -----------------------------

// Bahn: dunkler Belag mit Mitten-Glanz, gesprenkelter Struktur, leuchtenden
// Spur-Trennlinien (Cyan), glühenden Randlinien (Orange, mit Halo im
// Texture-Glow) und weissen Mittel-Strichen pro Spur. u = Breite (8,8 m),
// v = Reihen-Länge (10 m) – die Textur liegt 1:1 auf jeder Reihe.
function bahnTextur() {
  const cv = document.createElement('canvas');
  cv.width = 512; cv.height = 512;
  const ctx = cv.getContext('2d');
  const quer = ctx.createLinearGradient(0, 0, 512, 0);
  quer.addColorStop(0, '#333644');
  quer.addColorStop(0.5, '#4d5268');
  quer.addColorStop(1, '#333644');
  ctx.fillStyle = quer;
  ctx.fillRect(0, 0, 512, 512);
  // Längs-Schattierung, damit Reihen nicht wie Bretter wirken.
  const laengs = ctx.createLinearGradient(0, 0, 0, 512);
  laengs.addColorStop(0, 'rgba(255,255,255,0.05)');
  laengs.addColorStop(0.5, 'rgba(0,0,0,0)');
  laengs.addColorStop(1, 'rgba(0,0,0,0.10)');
  ctx.fillStyle = laengs;
  ctx.fillRect(0, 0, 512, 512);
  // Sprenkel.
  for (let i = 0; i < 2400; i++) {
    ctx.fillStyle = Math.random() < 0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.09)';
    ctx.fillRect(Math.random() * 512, Math.random() * 512, 1.6, 1.6);
  }
  // Mitten-Glanz (feuchter Schimmer in der Fahrspur-Mitte).
  const glanz = ctx.createRadialGradient(256, 256, 30, 256, 256, 300);
  glanz.addColorStop(0, 'rgba(210,230,255,0.10)');
  glanz.addColorStop(1, 'rgba(210,230,255,0)');
  ctx.fillStyle = glanz;
  ctx.fillRect(0, 0, 512, 512);
  const linie = (u, farbe, breite, blur) => {
    ctx.save();
    ctx.strokeStyle = farbe;
    ctx.lineWidth = breite;
    ctx.shadowColor = farbe;
    ctx.shadowBlur = blur;
    ctx.beginPath();
    ctx.moveTo(u * 512, 0);
    ctx.lineTo(u * 512, 512);
    ctx.stroke();
    ctx.restore();
  };
  // Spur-Trennlinien bei x = ±1,1 m (u = 0,375 / 0,625).
  linie(0.375, 'rgba(110,240,255,0.85)', 3, 16);
  linie(0.625, 'rgba(110,240,255,0.85)', 3, 16);
  // Randlinien bei x = ±4,4 m.
  linie(0.014, 'rgba(255,166,66,0.95)', 5, 22);
  linie(0.986, 'rgba(255,166,66,0.95)', 5, 22);
  // Mittel-Striche pro Spur (u = 0,25 / 0,5 / 0,75), je Reihe ein Strich.
  ctx.fillStyle = 'rgba(235,245,255,0.34)';
  for (const u of [0.25, 0.5, 0.75]) ctx.fillRect(u * 512 - 2, 512 * 0.36, 4, 512 * 0.28);
  const tex = new THREE.CanvasTexture(cv);
  tex.anisotropy = 4;
  return tex;
}

// Warnstreifen: dunkles Metall mit glühendem Orange-Schwarz-Band in der
// Mitte. Dieselbe Textur als emissiveMap → nur die hellen Streifen leuchten.
function warnTextur() {
  const cv = document.createElement('canvas');
  cv.width = 256; cv.height = 128;
  const ctx = cv.getContext('2d');
  ctx.fillStyle = '#101116';
  ctx.fillRect(0, 0, 256, 128);
  ctx.fillStyle = 'rgba(255,255,255,0.05)';
  ctx.fillRect(0, 0, 256, 5);
  ctx.fillRect(0, 123, 256, 5);
  ctx.save();
  ctx.beginPath();
  ctx.rect(0, 42, 256, 44);
  ctx.clip();
  for (let x = -64; x < 300; x += 44) {
    ctx.fillStyle = '#ff7a26';
    ctx.beginPath();
    ctx.moveTo(x, 86);
    ctx.lineTo(x + 22, 42);
    ctx.lineTo(x + 44, 42);
    ctx.lineTo(x + 22, 86);
    ctx.closePath();
    ctx.fill();
  }
  ctx.restore();
  ctx.fillStyle = 'rgba(255,190,110,0.85)';
  ctx.fillRect(0, 40, 256, 2);
  ctx.fillRect(0, 86, 256, 2);
  return new THREE.CanvasTexture(cv);
}

// Weiches Radial-Glühen (Glow-Sprites, Partikel, Sonne).
function glowTextur() {
  const cv = document.createElement('canvas');
  cv.width = cv.height = 128;
  const ctx = cv.getContext('2d');
  const g = ctx.createRadialGradient(64, 64, 2, 64, 64, 62);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.25, 'rgba(255,255,255,0.55)');
  g.addColorStop(0.6, 'rgba(255,255,255,0.16)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 128, 128);
  return new THREE.CanvasTexture(cv);
}

// Portal-Wirbel: Spiral-Punkte + Ring, dreht sich als Scheibe im Torus.
function wirbelTextur() {
  const cv = document.createElement('canvas');
  cv.width = cv.height = 256;
  const ctx = cv.getContext('2d');
  const g = ctx.createRadialGradient(128, 128, 4, 128, 128, 124);
  g.addColorStop(0, 'rgba(255,255,255,0.50)');
  g.addColorStop(0.55, 'rgba(255,255,255,0.12)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 256, 256);
  for (let arm = 0; arm < 3; arm++) {
    for (let s = 0; s <= 26; s++) {
      const t = s / 26;
      const winkel = arm * (Math.PI * 2 / 3) + t * 4.4;
      const r = 10 + t * 104;
      ctx.fillStyle = 'rgba(255,255,255,' + (0.75 * (1 - t * 0.55)).toFixed(3) + ')';
      ctx.beginPath();
      ctx.arc(128 + Math.cos(winkel) * r, 128 + Math.sin(winkel) * r, 5.5 * (1 - t) + 1.4, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  ctx.strokeStyle = 'rgba(255,255,255,0.8)';
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.arc(128, 128, 118, 0, Math.PI * 2);
  ctx.stroke();
  return new THREE.CanvasTexture(cv);
}

// Rampen-Pfeile: zwei Chevrons, zeigen hangaufwärts (Richtung Fahrt).
function pfeilTextur() {
  const cv = document.createElement('canvas');
  cv.width = cv.height = 128;
  const ctx = cv.getContext('2d');
  ctx.strokeStyle = 'rgba(255,255,255,0.95)';
  ctx.lineWidth = 11;
  ctx.lineCap = 'round';
  ctx.shadowColor = 'rgba(255,255,255,0.9)';
  ctx.shadowBlur = 10;
  for (const y of [44, 86]) {
    ctx.beginPath();
    ctx.moveTo(28, y + 22);
    ctx.lineTo(64, y - 14);
    ctx.lineTo(100, y + 22);
    ctx.stroke();
  }
  return new THREE.CanvasTexture(cv);
}

// Fels-Geometrie: Vertices positions-hashiert verzittern (Duplikate mit
// gleicher Position wandern gleich → keine Risse), danach flache
// Normalen → facettierter Fels statt glatter Klumpen.
function felsig(geo, staerke, seed) {
  const p = geo.getAttribute('position');
  const v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    const s1 = Math.sin(v.x * 12.9898 + v.y * 78.233 + v.z * 37.719 + seed) * 43758.5453;
    const r1 = s1 - Math.floor(s1);
    const s2 = Math.sin(v.x * 26.651 + v.y * 11.135 + v.z * 53.913 + seed * 1.7) * 28001.8384;
    const r2 = s2 - Math.floor(s2);
    const f = 1 + (r1 - 0.5) * staerke;
    p.setXYZ(i, v.x * f, v.y * (1 + (r2 - 0.5) * staerke * 0.7), v.z * f);
  }
  let g = geo;
  if (g.index) g = g.toNonIndexed();
  g.computeVertexNormals();
  return g;
}

export class Welt {
  constructor(canvas, seed) {
    if (typeof THREE === 'undefined') throw new Error('Three.js fehlt');
    this.seed = seed >>> 0;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.setSize(window.innerWidth, window.innerHeight);
    this.scene = new THREE.Scene();
    this.szeneWelt = 0;
    this._wechselT = 1;
    this._wechselVon = null;
    this._wechselZiel = null;
    this._pal = paletteVon(WELTEN[0]);
    this.scene.background = new THREE.Color(WELTEN[0].himmel);
    this.scene.fog = new THREE.FogExp2(WELTEN[0].nebel, WELTEN[0].nebelDichte);
    this.camera = new THREE.PerspectiveCamera(70, window.innerWidth / window.innerHeight, 0.1, 260);
    this.scene.add(this.camera);

    // Licht: Hemisphäre (Himmel/Boden) + warme Sonne + Rest-Umgebung.
    this.hemi = new THREE.HemisphereLight(0x7a6fd0, 0x2a1a12, 0.6);
    this.scene.add(this.hemi);
    this.sonne = new THREE.DirectionalLight(0xffb37a, 1.15);
    this.sonne.position.set(18, 30, 10);
    this.scene.add(this.sonne);
    this.scene.add(new THREE.AmbientLight(0x404860, 0.35));

    // Texturen.
    this.texGlow = glowTextur();

    // Geteilte Materialien (Farben wechseln mit der Welt über die Palette).
    this.matBoden = new THREE.MeshLambertMaterial({ map: bahnTextur() });
    this.matFels = new THREE.MeshLambertMaterial({ color: 0x5a4a52 });
    this.matDunkel = new THREE.MeshLambertMaterial({ color: 0x14161f });
    this.matWand = new THREE.MeshLambertMaterial({ color: 0x272d3d });
    const warnTex = warnTextur();
    this.matWarn = new THREE.MeshLambertMaterial({ map: warnTex, emissiveMap: warnTex, emissive: 0xff7a26, color: 0xbbbbbb });
    this.matAkzent = new THREE.MeshLambertMaterial({ color: 0x23262e, emissive: WELTEN[0].akzent });
    this.matKante = new THREE.MeshBasicMaterial({ color: WELTEN[0].akzent });
    this.matAkzent2 = new THREE.MeshBasicMaterial({ color: WELTEN[0].akzent2 });
    this.matKristallA = new THREE.MeshLambertMaterial({ color: 0x0a0c10, emissive: WELTEN[0].akzent, emissiveIntensity: 1.15 });
    this.matKristallB = new THREE.MeshLambertMaterial({ color: 0x0a0c10, emissive: WELTEN[0].akzent2, emissiveIntensity: 1.15 });
    this.matRing = new THREE.MeshBasicMaterial({ color: 0xffd76a });
    this.matRingGlow = new THREE.SpriteMaterial({ map: this.texGlow, color: 0xffd76a, transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
    this.matGlowA = new THREE.SpriteMaterial({ map: this.texGlow, color: WELTEN[0].akzent, transparent: true, opacity: 0.38, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
    this.matGlowB = new THREE.SpriteMaterial({ map: this.texGlow, color: WELTEN[0].akzent2, transparent: true, opacity: 0.38, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
    this.matHand = new THREE.MeshLambertMaterial({ color: 0x2c3648 });
    this.matHandHell = new THREE.MeshLambertMaterial({ color: 0x44536e });
    this.matHandDunkel = new THREE.MeshLambertMaterial({ color: 0x171e2b });
    this.matPortalWirbel = new THREE.MeshBasicMaterial({ map: wirbelTextur(), color: WELTEN[0].akzent2, transparent: true, opacity: 0.6, side: THREE.DoubleSide, depthWrite: false, fog: false });
    this.matPortalPunkte = new THREE.PointsMaterial({ color: WELTEN[0].akzent2, size: 0.22, map: this.texGlow, transparent: true, opacity: 0.95, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
    this.matPfeil = new THREE.MeshBasicMaterial({ map: pfeilTextur(), color: WELTEN[0].akzent2, transparent: true, opacity: 0.9, depthWrite: false });

    // Geteilte Geometrien.
    this.geoBoden = new THREE.PlaneGeometry(8.8, REIHEN_ABSTAND);
    this.geoKante = new THREE.BoxGeometry(0.16, 0.07, REIHEN_ABSTAND);
    this.geoBarriere = new THREE.BoxGeometry(2.0, 1.0, 0.25);
    this.geoBarriereStreifen = new THREE.BoxGeometry(2.02, 0.07, 0.27);
    this.geoBalken = new THREE.BoxGeometry(2.0, 0.3, 0.3);
    this.geoBalkenLicht = new THREE.BoxGeometry(2.0, 0.06, 0.32);
    this.geoPfosten = new THREE.BoxGeometry(0.12, 1.5, 0.12);
    this.geoWand = new THREE.BoxGeometry(2.05, 2.7, 0.35);
    this.geoWandKopf = new THREE.BoxGeometry(2.05, 0.14, 0.4);
    this.geoWandSeite = new THREE.BoxGeometry(0.09, 2.7, 0.37);
    this.geoStein = felsig(new THREE.DodecahedronGeometry(0.85), 0.35, 3.1);
    this.geoRing = new THREE.TorusGeometry(0.55, 0.07, 8, 20);
    this.geoRampe = new THREE.BoxGeometry(6.8, 0.16, 4.4);
    this.geoPfeil = new THREE.PlaneGeometry(5.6, 3.6);
    this.geoPortal = new THREE.TorusGeometry(3.3, 0.14, 10, 36);
    this.geoPortalInnen = new THREE.TorusGeometry(2.65, 0.07, 8, 32);
    this.geoPortalScheibe = new THREE.CircleGeometry(3.0, 28);
    this.geoKristall = new THREE.OctahedronGeometry(0.3);
    this.geoInselUnten = felsig(new THREE.CylinderGeometry(5.4, 0.5, 5.2, 7, 2), 0.5, 7.7);
    this.geoInselFels = felsig(new THREE.IcosahedronGeometry(1, 0), 0.45, 5.3);

    this.segmente = new Map();   // index -> Group
    this.ringMeshes = new Map(); // reihe -> Mesh
    this.steine = [];            // { mesh, basisY, phase, seg }
    this.inseln = [];            // { g, basisY, phase, seg, dreh }
    this.portale = [];           // { g, ring2, scheibe, punkte, seg, phase }
    this.rahmen = [{ x: 0, z: 0, winkel: 0 }];
    this.geist = null;
    this.geistProben = null;
    this._dipT = 0;
    this._sturzT = 0;
    this._vorigeSpur = 0;
    this._tmpFarbe = new THREE.Color();

    this._baueHimmel();
    this._baueHaende();
    this._baueStaub();
    this._baueLinien();
    this._baueGeist();
    this._baueBursts();
    this._anwenden(this._pal);

    // Auto-Grafik: Stufen über PixelRatio + Partikel.
    this.grafikStufe = 0;
    this._emaFrame = 16;
    this._gutSeit = 0;
    this._grafikInfo = 'Auto · Stufe 1 (scharf)';

    this._onResize = () => {
      this.camera.aspect = window.innerWidth / window.innerHeight;
      this.camera.updateProjectionMatrix();
      this.renderer.setSize(window.innerWidth, window.innerHeight);
    };
    window.addEventListener('resize', this._onResize);
  }

  // --- Himmel: Verlauf-Kugel, Sterne, Nebel-Schleier, Planeten, Sonne --------
  _baueHimmel() {
    this.himmel = new THREE.Group();
    // Verlauf-Kugel: Vertex-Farben aus der Palette (unten → Horizont → oben).
    const geo = new THREE.SphereGeometry(232, 28, 20);
    const pos = geo.getAttribute('position');
    this._himmelT = new Float32Array(pos.count);
    for (let i = 0; i < pos.count; i++) this._himmelT[i] = pos.getY(i) / 232;
    geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(pos.count * 3), 3));
    this.himmelGeo = geo;
    const kugel = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide, fog: false, depthWrite: false }));
    kugel.renderOrder = -10;
    this.himmel.add(kugel);

    // Sterne.
    const nSterne = 700;
    const sPos = new Float32Array(nSterne * 3);
    for (let i = 0; i < nSterne; i++) {
      const w = Math.random() * Math.PI * 2;
      const y = Math.random() * 0.95 + 0.02;
      const r = Math.sqrt(Math.max(0, 1 - y * y)) * 224;
      sPos.set([Math.cos(w) * r, y * 224, Math.sin(w) * r], i * 3);
    }
    const sGeo = new THREE.BufferGeometry();
    sGeo.setAttribute('position', new THREE.BufferAttribute(sPos, 3));
    this.sterneMat = new THREE.PointsMaterial({ color: 0xcfe4ff, size: 1.5, sizeAttenuation: false, transparent: true, opacity: 0.8, fog: false, depthWrite: false });
    const sterne = new THREE.Points(sGeo, this.sterneMat);
    sterne.frustumCulled = false;
    this.himmel.add(sterne);

    // Nebel-Schleier: grosse weiche Sprites in den Akzent-Farben.
    this.nebelMatA = new THREE.SpriteMaterial({ map: this.texGlow, color: WELTEN[0].akzent, transparent: true, opacity: 0.13, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
    this.nebelMatB = new THREE.SpriteMaterial({ map: this.texGlow, color: WELTEN[0].akzent2, transparent: true, opacity: 0.10, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
    const schleier = [
      { m: this.nebelMatA, p: [-120, 42, -150], s: 190 },
      { m: this.nebelMatB, p: [130, 66, -140], s: 220 },
      { m: this.nebelMatB, p: [-40, 96, -190], s: 240 },
      { m: this.nebelMatA, p: [90, 18, -185], s: 150 },
      { m: this.nebelMatA, p: [-170, 80, -90], s: 170 },
      { m: this.nebelMatB, p: [175, 30, -95], s: 160 },
    ];
    for (const s of schleier) {
      const spr = new THREE.Sprite(s.m);
      spr.position.set(s.p[0], s.p[1], s.p[2]);
      spr.scale.set(s.s, s.s * 0.55, 1);
      this.himmel.add(spr);
    }

    // Sonne: ferner Glut-Kern mit Hof (Richtung des DirectionalLights).
    this.sonneMat = new THREE.SpriteMaterial({ map: this.texGlow, color: WELTEN[0].sonne, transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
    const sonneGlow = new THREE.Sprite(this.sonneMat);
    sonneGlow.position.set(58, 34, -195);
    sonneGlow.scale.set(150, 150, 1);
    this.himmel.add(sonneGlow);
    const kernMat = new THREE.SpriteMaterial({ map: this.texGlow, color: 0xfff3d0, transparent: true, opacity: 0.95, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
    const sonneKern = new THREE.Sprite(kernMat);
    sonneKern.position.copy(sonneGlow.position);
    sonneKern.scale.set(38, 38, 1);
    this.himmel.add(sonneKern);

    // Planeten: der grosse mit Ring links, ein kleiner mit Mond rechts.
    this.planetMat = new THREE.MeshLambertMaterial({ color: WELTEN[0].planet, fog: false });
    this.planet2Mat = new THREE.MeshLambertMaterial({ color: WELTEN[0].planet2, fog: false });
    this.planetRingMat = new THREE.MeshBasicMaterial({ color: WELTEN[0].planetRing, transparent: true, opacity: 0.38, side: THREE.DoubleSide, fog: false, depthWrite: false });
    const planet = new THREE.Mesh(new THREE.SphereGeometry(19, 24, 18), this.planetMat);
    planet.position.set(-88, 36, -178);
    const ring = new THREE.Mesh(new THREE.RingGeometry(25, 37, 48), this.planetRingMat);
    ring.rotation.x = -1.05;
    ring.rotation.y = 0.35;
    planet.add(ring);
    this.himmel.add(planet);
    this.planet1 = planet;
    const planet2 = new THREE.Mesh(new THREE.SphereGeometry(10.5, 20, 14), this.planet2Mat);
    planet2.position.set(102, 58, -168);
    const mond = new THREE.Mesh(new THREE.SphereGeometry(2.3, 10, 8), this.planet2Mat);
    mond.position.set(17, 7, 5);
    planet2.add(mond);
    this.himmel.add(planet2);
    this.planet2 = planet2;

    this.scene.add(this.himmel);
  }

  // Himmel-Verlauf aus der Palette in die Vertex-Farben schreiben.
  _himmelAktualisieren(pal) {
    const attr = this.himmelGeo.getAttribute('color');
    const arr = attr.array;
    const c = this._tmpFarbe;
    for (let i = 0; i < this._himmelT.length; i++) {
      const t = this._himmelT[i];
      if (t >= 0.10) c.copy(pal.horizont).lerp(pal.oben, Math.min(1, (t - 0.10) / 0.75));
      else if (t > -0.25) c.copy(pal.unten).lerp(pal.horizont, (t + 0.25) / 0.35);
      else c.copy(pal.unten);
      arr[i * 3] = c.r; arr[i * 3 + 1] = c.g; arr[i * 3 + 2] = c.b;
    }
    attr.needsUpdate = true;
  }

  // --- Bahn-Mathe -----------------------------------------------------------
  _rahmenBis(generator, i) {
    while (this.rahmen.length <= i) {
      const idx = this.rahmen.length;
      const vorher = this.rahmen[idx - 1];
      const px = vorher.x + Math.sin(vorher.winkel) * SEGMENT_LAENGE;
      const pz = vorher.z - Math.cos(vorher.winkel) * SEGMENT_LAENGE;
      const winkel = vorher.winkel + generator.segmentKurve(idx) * 0.05;
      this.rahmen.push({ x: px, z: pz, winkel });
    }
    return this.rahmen[i];
  }

  // Weltposition zu (Distanz, Spur-Meter, Höhe) – gleiche Rechnung wie die
  // Segment-Gruppen (Gruppe bei Rahmen-Position, Drehung -winkel).
  posBei(generator, distanz, spurMeter, y) {
    const seg = Math.max(0, Math.floor(distanz / SEGMENT_LAENGE));
    const rahmen = this._rahmenBis(generator, seg);
    const lokal = distanz - seg * SEGMENT_LAENGE;
    const s = Math.sin(rahmen.winkel), c = Math.cos(rahmen.winkel);
    return new THREE.Vector3(
      rahmen.x + s * lokal + c * spurMeter,
      y,
      rahmen.z - c * lokal + s * spurMeter,
    );
  }

  // --- Präsenz: eigene Hände (Handschuhe mit Volumen + Leucht-Nähten) --------
  _baueHaende() {
    this.haende = {};
    for (const seite of [-1, 1]) {
      const g = new THREE.Group();
      const add = (geo, mat, x, y, z, rx = 0, ry = 0) => {
        const m = new THREE.Mesh(geo, mat);
        m.position.set(x, y, z);
        m.rotation.x = rx;
        m.rotation.y = ry;
        g.add(m);
        return m;
      };
      // Unterarm-Manschette + Handschuh-Körper.
      add(new THREE.BoxGeometry(0.125, 0.085, 0.15), this.matHandDunkel, 0, -0.012, 0.16);
      add(new THREE.BoxGeometry(0.127, 0.022, 0.034), this.matKante, 0, 0.032, 0.13); // Leucht-Ring am Arm
      add(new THREE.BoxGeometry(0.105, 0.05, 0.155), this.matHand, 0, 0, -0.03);
      add(new THREE.BoxGeometry(0.09, 0.02, 0.105), this.matHandHell, 0, 0.033, -0.035); // Handrücken-Platte
      add(new THREE.BoxGeometry(0.10, 0.012, 0.02), this.matKante, 0, 0.044, -0.078); // Leucht-Naht quer
      add(new THREE.BoxGeometry(0.02, 0.012, 0.06), this.matAkzent2, 0, 0.044, -0.005); // Leucht-Naht längs
      // Vier Finger, zweigliedrig und eingerollt (greifen).
      for (let f = 0; f < 4; f++) {
        const fx = (f - 1.5) * 0.0245;
        add(new THREE.BoxGeometry(0.021, 0.032, 0.075), this.matHand, fx, -0.008, -0.128, -0.5);
        add(new THREE.BoxGeometry(0.019, 0.028, 0.055), this.matHandHell, fx, -0.042, -0.163, -1.05);
      }
      // Daumen.
      add(new THREE.BoxGeometry(0.03, 0.03, 0.085), this.matHand, -seite * 0.062, -0.012, -0.058, 0.3, seite * 0.55);
      g.position.set(seite * 0.30, -0.30, -0.55);
      g.rotation.x = -0.45;
      this.camera.add(g);
      this.haende[seite] = g;
    }
    this._bobPhase = 0;
  }

  // --- Äther-Staub + Funken (Tempo sichtbar) ----------------------------------
  _baueStaub() {
    // Feiner Staub, nah und schnell.
    const n = 240;
    const pos = new Float32Array(n * 3);
    this._staubDaten = [];
    for (let i = 0; i < n; i++) {
      const p = [(Math.random() - 0.5) * 13, Math.random() * 5.5 - 0.4, -Math.random() * 46 + 4];
      this._staubDaten.push(p);
      pos.set(p, i * 3);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    this.staubMat = new THREE.PointsMaterial({ color: WELTEN[0].akzent2, size: 0.09, map: this.texGlow, transparent: true, opacity: 0.75, depthWrite: false });
    this.staub = new THREE.Points(geo, this.staubMat);
    this.staub.frustumCulled = false;
    this.scene.add(this.staub);

    // Grobe Äther-Funken: weiche Glut-Punkte in Cyan/Orange/Gold, langsamer
    // (Parallax-Ebene) – die Welt lebt auch am Rand des Blickfelds.
    const nf = 90;
    const fPos = new Float32Array(nf * 3);
    const fCol = new Float32Array(nf * 3);
    this._funkenDaten = [];
    const farben = [new THREE.Color(0x16faff), new THREE.Color(0xff9036), new THREE.Color(0xffd76a)];
    for (let i = 0; i < nf; i++) {
      const p = [(Math.random() - 0.5) * 17, Math.random() * 7 - 1, -Math.random() * 46 + 4];
      this._funkenDaten.push(p);
      fPos.set(p, i * 3);
      const c = farben[i % 3];
      fCol.set([c.r, c.g, c.b], i * 3);
    }
    const fGeo = new THREE.BufferGeometry();
    fGeo.setAttribute('position', new THREE.BufferAttribute(fPos, 3));
    fGeo.setAttribute('color', new THREE.BufferAttribute(fCol, 3));
    this.funkenMat = new THREE.PointsMaterial({ size: 0.42, map: this.texGlow, vertexColors: true, transparent: true, opacity: 0.5, depthWrite: false, blending: THREE.AdditiveBlending });
    this.funken = new THREE.Points(fGeo, this.funkenMat);
    this.funken.frustumCulled = false;
    this.scene.add(this.funken);
  }

  // --- Speed-Lines an den Bildrändern -----------------------------------------
  _baueLinien() {
    const n = 36;
    const pos = new Float32Array(n * 6);
    this._linienDaten = [];
    for (let i = 0; i < n; i++) {
      const winkel = Math.random() * Math.PI * 2;
      const radius = 1.3 + Math.random() * 1.1;
      const x = Math.cos(winkel) * radius, y = Math.sin(winkel) * radius;
      const z = -1 - Math.random() * 2.5;
      this._linienDaten.push([x, y, z]);
      pos.set([x, y, z, x, y, z + 0.7], i * 6);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    this.linienMat = new THREE.LineBasicMaterial({ color: 0xbffcff, transparent: true, opacity: 0 });
    this.linien = new THREE.LineSegments(geo, this.linienMat);
    this.linien.frustumCulled = false;
    this.camera.add(this.linien);
  }

  // --- Geist (Bestleistungs-Gleiter) -------------------------------------------
  _baueGeist() {
    const g = new THREE.Group();
    const mat = new THREE.MeshBasicMaterial({ color: 0x16faff, transparent: true, opacity: 0.32, blending: THREE.AdditiveBlending, depthWrite: false });
    const rumpf = new THREE.Mesh(new THREE.ConeGeometry(0.32, 1.15, 6), mat);
    rumpf.rotation.x = -Math.PI / 2;
    const fluegel = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.05, 0.4), mat);
    fluegel.position.z = 0.25;
    g.add(rumpf, fluegel);
    g.visible = false;
    this.scene.add(g);
    this.geist = g;
  }

  setzeGeist(proben) {
    this.geistProben = proben && proben.length ? proben : null;
    this.geist.visible = !!this.geistProben;
  }

  // --- Ring-Bursts ---------------------------------------------------------------
  _baueBursts() {
    const n = 48;
    const pos = new Float32Array(n * 3);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    this.burstMat = new THREE.PointsMaterial({ color: 0xffd76a, size: 0.16, map: this.texGlow, transparent: true, opacity: 0.95, depthWrite: false });
    this.bursts = new THREE.Points(geo, this.burstMat);
    this.bursts.frustumCulled = false;
    this.bursts.visible = false;
    this.scene.add(this.bursts);
    this._burstDaten = []; // { pos:Vector3, vel:Vector3, t }
  }

  burst(position) {
    for (let i = 0; i < 10; i++) {
      if (this._burstDaten.length >= 48) this._burstDaten.shift();
      const vel = new THREE.Vector3((Math.random() - 0.5) * 3, Math.random() * 2.4, (Math.random() - 0.5) * 3);
      this._burstDaten.push({ pos: position.clone(), vel, t: 0 });
    }
    this.bursts.visible = true;
  }

  // --- Segment-Bau -------------------------------------------------------------
  _baueSegment(generator, i) {
    const gruppe = new THREE.Group();
    const rahmen = this._rahmenBis(generator, i);
    gruppe.position.set(rahmen.x, 0, rahmen.z);
    gruppe.rotation.y = -rahmen.winkel;
    const rng = mulberry32(hashSeed(this.seed, i * 31 + 7));

    // Insel-Unterbau: facettierter Fels-Keil statt glattem Kegel, darunter
    // zwei leuchtende Äther-Kristalle.
    const felsUnten = new THREE.Mesh(this.geoInselUnten, this.matFels);
    felsUnten.position.set(0, -2.75, -SEGMENT_LAENGE / 2);
    felsUnten.scale.set(1.08, 1, 3.9);
    gruppe.add(felsUnten);
    for (let c = 0; c < 2; c++) {
      const kr = new THREE.Mesh(this.geoKristall, c === 0 ? this.matKristallA : this.matKristallB);
      kr.position.set((rng() - 0.5) * 4.5, -3.2 - rng() * 0.9, -6 - rng() * 28);
      kr.scale.set(0.8 + rng() * 0.7, 1.7 + rng() * 1.3, 0.8 + rng() * 0.7);
      gruppe.add(kr);
    }

    for (let k = 0; k < SEGMENT_LAENGE / REIHEN_ABSTAND; k++) {
      const r = i * (SEGMENT_LAENGE / REIHEN_ABSTAND) + k;
      const reihe = generator.reihe(r);
      const zMitte = -(k * REIHEN_ABSTAND + REIHEN_ABSTAND / 2);
      if (reihe.typ !== 'luecke') {
        const boden = new THREE.Mesh(this.geoBoden, this.matBoden);
        boden.rotation.x = -Math.PI / 2;
        boden.position.set(0, 0, zMitte);
        gruppe.add(boden);
        for (const seite of [-1, 1]) {
          const kante = new THREE.Mesh(this.geoKante, this.matKante);
          kante.position.set(seite * 3.85, 0.03, zMitte);
          gruppe.add(kante);
        }
      } else {
        // Lücken-Anfang: Warnstreifen-Band an der Abrisskante.
        const warn = new THREE.Mesh(this.geoKante, this.matWarn);
        warn.position.set(0, 0.04, zMitte + REIHEN_ABSTAND / 2 - 0.3);
        warn.scale.x = 24;
        gruppe.add(warn);
      }
      this._baueReihe(gruppe, reihe, -(k * REIHEN_ABSTAND), i);
    }

    // Seiten-Inseln: Fels + Kristall + Glühen, je eine links und rechts.
    // Sie schweben langsam (Animation in zeichne über this.inseln).
    for (let f = 0; f < 2; f++) {
      const ig = new THREE.Group();
      const seite = f === 0 ? -1 : 1;
      ig.position.set(seite * (9.5 + rng() * 7), -3.5 + rng() * 6.5, -4 - rng() * 32);
      const fels = new THREE.Mesh(this.geoInselFels, this.matFels);
      const s = 1.1 + rng() * 2.3;
      fels.scale.set(s, s * (0.7 + rng() * 0.4), s);
      fels.rotation.set(rng() * 3, rng() * 3, rng() * 3);
      ig.add(fels);
      if (rng() < 0.8) {
        const istA = rng() < 0.5;
        const kr = new THREE.Mesh(this.geoKristall, istA ? this.matKristallA : this.matKristallB);
        kr.position.set((rng() - 0.5) * 0.8, s * 0.55, (rng() - 0.5) * 0.8);
        const ks = 0.7 + rng() * 0.9;
        kr.scale.set(ks, ks * 2.1, ks);
        ig.add(kr);
        const glow = new THREE.Sprite(istA ? this.matGlowA : this.matGlowB);
        glow.position.copy(kr.position);
        glow.scale.set(3.0, 3.0, 1);
        ig.add(glow);
      }
      gruppe.add(ig);
      this.inseln.push({ g: ig, basisY: ig.position.y, phase: rng() * 6.28, seg: i, dreh: (rng() - 0.5) * 0.15 });
    }
    this.scene.add(gruppe);
    return gruppe;
  }

  _baueReihe(gruppe, reihe, zStart, segIdx) {
    const z = zStart - 1.2; // Hindernisse stehen früh in ihrer Reihe
    const x = spur => spur * SPUR_BREITE;
    switch (reihe.typ) {
      case 'wand':
        for (const s of reihe.spuren) {
          const wand = new THREE.Mesh(this.geoWand, this.matWand);
          wand.position.set(x(s), 1.35, z);
          const kopf = new THREE.Mesh(this.geoWandKopf, this.matWarn);
          kopf.position.set(x(s), 2.76, z);
          gruppe.add(wand, kopf);
          for (const seite of [-1, 1]) {
            const leiste = new THREE.Mesh(this.geoWandSeite, this.matKante);
            leiste.position.set(x(s) + seite * 0.99, 1.35, z);
            gruppe.add(leiste);
          }
        }
        break;
      case 'stein': {
        const s = reihe.spuren[0];
        const g = new THREE.Group();
        const fels = new THREE.Mesh(this.geoStein, this.matFels);
        const kr = new THREE.Mesh(this.geoKristall, this.matKristallB);
        kr.position.set(0.3, 0.78, 0.1);
        kr.scale.set(1.1, 2.0, 1.1);
        kr.rotation.z = 0.4;
        const glow = new THREE.Sprite(this.matGlowB);
        glow.position.copy(kr.position);
        glow.scale.set(2.6, 2.6, 1);
        g.add(fels, kr, glow);
        g.position.set(x(s), 1.05, z);
        gruppe.add(g);
        this.steine.push({ mesh: g, basisY: 1.05, phase: reihe.r * 1.7, seg: segIdx });
        break;
      }
      case 'barriere':
        for (const s of reihe.spuren) {
          const b = new THREE.Mesh(this.geoBarriere, this.matWarn);
          b.position.set(x(s), 0.5, z);
          const streifen = new THREE.Mesh(this.geoBarriereStreifen, this.matAkzent2);
          streifen.position.set(x(s), 1.04, z);
          gruppe.add(b, streifen);
        }
        break;
      case 'balken':
        for (const s of reihe.spuren) {
          const balken = new THREE.Mesh(this.geoBalken, this.matWarn);
          balken.position.set(x(s), 1.52, z);
          const licht = new THREE.Mesh(this.geoBalkenLicht, this.matAkzent2);
          licht.position.set(x(s), 1.33, z);
          gruppe.add(balken, licht);
          for (const seite of [-1, 1]) {
            const pfosten = new THREE.Mesh(this.geoPfosten, this.matDunkel);
            pfosten.position.set(x(s) + seite * 1.06, 0.75, z);
            gruppe.add(pfosten);
          }
        }
        break;
      case 'rampe': {
        const rampe = new THREE.Mesh(this.geoRampe, this.matAkzent);
        rampe.position.set(0, 0.42, zStart - 2.2);
        rampe.rotation.x = -0.30;
        const pfeile = new THREE.Mesh(this.geoPfeil, this.matPfeil);
        pfeile.position.set(0, 0.58, zStart - 2.2);
        pfeile.rotation.x = -0.30;
        gruppe.add(rampe, pfeile);
        break;
      }
      case 'portal': {
        const g = new THREE.Group();
        g.position.set(0, 2.1, zStart - 0.5);
        const ring1 = new THREE.Mesh(this.geoPortal, this.matKante);
        const ring2 = new THREE.Mesh(this.geoPortalInnen, this.matAkzent2);
        const scheibe = new THREE.Mesh(this.geoPortalScheibe, this.matPortalWirbel);
        const nP = 26;
        const pPos = new Float32Array(nP * 3);
        for (let k = 0; k < nP; k++) {
          const w = (k / nP) * Math.PI * 2;
          pPos.set([Math.cos(w) * 3.35, Math.sin(w) * 3.35, 0], k * 3);
        }
        const pGeo = new THREE.BufferGeometry();
        pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
        const punkte = new THREE.Points(pGeo, this.matPortalPunkte);
        g.add(ring1, ring2, scheibe, punkte);
        gruppe.add(g);
        this.portale.push({ g, ring2, scheibe, punkte, seg: segIdx, phase: reihe.r * 1.3 });
        break;
      }
      case 'nebel': {
        if (!this._nebelTextur) {
          const cv = document.createElement('canvas');
          cv.width = cv.height = 128;
          const ctx = cv.getContext('2d');
          const grad = ctx.createRadialGradient(64, 64, 4, 64, 64, 62);
          grad.addColorStop(0, 'rgba(200,220,255,0.55)');
          grad.addColorStop(1, 'rgba(200,220,255,0)');
          ctx.fillStyle = grad;
          ctx.fillRect(0, 0, 128, 128);
          this._nebelTextur = new THREE.CanvasTexture(cv);
        }
        for (const dz of [0, -5]) {
          const sm = new THREE.SpriteMaterial({ map: this._nebelTextur, color: 0x9fb8d8, transparent: true, opacity: 0.5, depthWrite: false });
          const sprite = new THREE.Sprite(sm);
          sprite.position.set(0, 1.7, zStart + dz);
          sprite.scale.set(13, 6.5, 1);
          gruppe.add(sprite);
        }
        break;
      }
    }
    if (reihe.ring !== null && reihe.ring !== undefined) {
      const ring = new THREE.Mesh(this.geoRing, this.matRing);
      const glow = new THREE.Sprite(this.matRingGlow);
      glow.scale.set(2.3, 2.3, 1);
      ring.add(glow);
      const ueberBarriere = reihe.typ === 'barriere' && reihe.spuren.includes(reihe.ring);
      ring.position.set(x(reihe.ring), ueberBarriere ? 1.65 : 1.12, z);
      gruppe.add(ring);
      this.ringMeshes.set(reihe.r, ring);
    }
  }

  _sichereSegmente(generator, distanz) {
    const segJetzt = Math.floor(distanz / SEGMENT_LAENGE);
    const von = Math.max(0, segJetzt - SEG_HINTEN);
    const bis = segJetzt + SEG_VORNE;
    for (let i = von; i <= bis; i++) {
      if (!this.segmente.has(i)) this.segmente.set(i, this._baueSegment(generator, i));
    }
    for (const [i, g] of this.segmente) {
      if (i < von || i > bis + 2) {
        this.scene.remove(g);
        this.segmente.delete(i);
        // Ring-/Stein-/Insel-/Portal-Verweise des Segments aufräumen.
        for (const [r] of this.ringMeshes) {
          if (Math.floor(r / (SEGMENT_LAENGE / REIHEN_ABSTAND)) === i) this.ringMeshes.delete(r);
        }
        this.steine = this.steine.filter(s => s.seg !== i);
        this.inseln = this.inseln.filter(s => s.seg !== i);
        this.portale = this.portale.filter(s => s.seg !== i);
      }
    }
  }

  // --- Farb-Wechsel an Portalen ---------------------------------------------------
  _paletteSetzen(idx) {
    this._wechselVon = paletteKlon(this._pal);
    this._wechselZiel = paletteVon(WELTEN[idx]);
    this._wechselT = 0;
    this.szeneWelt = idx;
  }

  // Die lebende Palette auf alle Materialien, Lichter und den Himmel legen.
  _anwenden(pal) {
    this.scene.background.copy(pal.oben);
    this.scene.fog.color.copy(pal.nebel);
    this.scene.fog.density = pal.dichte;
    this.hemi.color.copy(pal.hemiHimmel);
    this.hemi.groundColor.copy(pal.hemiBoden);
    this.sonne.color.copy(pal.sonne);
    this.sonne.intensity = pal.sonneStaerke;
    this.matBoden.color.copy(pal.boden);
    this.matFels.color.copy(pal.fels);
    this.matKante.color.copy(pal.akzent);
    this.matAkzent.emissive.copy(pal.akzent);
    this.matAkzent2.color.copy(pal.akzent2);
    this.matKristallA.emissive.copy(pal.akzent);
    this.matKristallB.emissive.copy(pal.akzent2);
    this.matPortalWirbel.color.copy(pal.akzent2);
    this.matPortalPunkte.color.copy(pal.akzent2);
    this.matPfeil.color.copy(pal.akzent2);
    this.matGlowA.color.copy(pal.akzent);
    this.matGlowB.color.copy(pal.akzent2);
    this.staubMat.color.copy(pal.akzent2);
    this.funkenMat.color.copy(pal.akzent2).lerp(WEISS, 0.45);
    this.linienMat.color.copy(pal.akzent2);
    this.nebelMatA.color.copy(pal.akzent);
    this.nebelMatB.color.copy(pal.akzent2);
    this.sonneMat.color.copy(pal.sonne);
    this.planetMat.color.copy(pal.planet);
    this.planet2Mat.color.copy(pal.planet2);
    this.planetRingMat.color.copy(pal.planetRing);
    this._himmelAktualisieren(pal);
  }

  // --- Haupt-Zeichen-Schritt ---------------------------------------------------------
  zeichne(lauf, dt, ereignisse) {
    const gen = lauf.generator;
    this._sichereSegmente(gen, lauf.distanz);

    for (const e of ereignisse) {
      if (e.art === 'portal') this._paletteSetzen(e.welt);
      if (e.art === 'ring') {
        const r = Math.round(e.distanz / REIHEN_ABSTAND);
        const mesh = this.ringMeshes.get(r);
        if (mesh) {
          mesh.visible = false;
          this.burst(this.posBei(gen, e.distanz, lauf.spur * SPUR_BREITE, 1.2));
        }
      }
      if (e.art === 'landung') this._dipT = 0.09;
      if (e.art === 'sturz' || e.art === 'schild-verbraucht') this._sturzT = e.art === 'sturz' ? 0.6 : 0.25;
    }
    if (this._wechselT < 1 && this._wechselZiel) {
      this._wechselT = Math.min(1, this._wechselT + dt / 0.9);
      const t = this._wechselT;
      for (const key of FARB_KEYS) this._pal[key].copy(this._wechselVon[key]).lerp(this._wechselZiel[key], t);
      this._pal.dichte = this._wechselVon.dichte + (this._wechselZiel.dichte - this._wechselVon.dichte) * t;
      this._pal.sonneStaerke = this._wechselVon.sonneStaerke + (this._wechselZiel.sonneStaerke - this._wechselVon.sonneStaerke) * t;
      this._anwenden(this._pal);
    }

    // Kamera: auf der Bahn, Augenhöhe + Sprunghöhe des Kerns.
    const spurMeter = lauf.spurPos * SPUR_BREITE;
    const camPos = this.posBei(gen, lauf.distanz, spurMeter, 1.62 + lauf.y);
    if (this._dipT > 0) { this._dipT -= dt; camPos.y -= Math.sin(Math.max(0, this._dipT) / 0.09 * Math.PI) * 0.07; }
    if (this._sturzT > 0) {
      this._sturzT -= dt;
      camPos.y -= (0.6 - Math.max(0, this._sturzT)) * 0.9;
    }
    this.camera.position.copy(camPos);
    const zielPos = this.posBei(gen, lauf.distanz + 9, spurMeter * 0.72, 1.45 + lauf.y * 0.8);
    this.camera.lookAt(zielPos);
    // Roll: Kurven-Neigung + Spurwechsel + Sturz-Kippen.
    const winkelHier = this._rahmenBis(gen, Math.floor(lauf.distanz / SEGMENT_LAENGE)).winkel;
    const winkelVorne = this._rahmenBis(gen, Math.floor((lauf.distanz + 14) / SEGMENT_LAENGE)).winkel;
    const spurVel = dt > 0 ? (lauf.spurPos - this._vorigeSpur) / dt : 0;
    this._vorigeSpur = lauf.spurPos;
    let roll = -(winkelVorne - winkelHier) * 1.7 - spurVel * 0.028;
    if (this._sturzT > 0) roll += (0.6 - this._sturzT) * 0.8;
    this.camera.rotateZ(roll);

    // Himmel folgt der Kamera (unendlich fern), driftet ganz langsam.
    this.himmel.position.copy(this.camera.position);
    this.himmel.rotation.y += dt * 0.004;
    this.sterneMat.opacity = 0.72 + Math.sin(lauf.laufzeit * 0.7) * 0.14;

    // FOV wächst mit Tempo, kickt bei Dash/Overdrive.
    const tempoAnteil = Math.max(0, Math.min(1, (lauf.tempo - 14) / 24));
    const fovZiel = 70 + tempoAnteil * 8 + (lauf.dashT > 0 ? 4 : 0) + (lauf.overdrive ? 3 : 0);
    if (Math.abs(this.camera.fov - fovZiel) > 0.1) {
      this.camera.fov += (fovZiel - this.camera.fov) * Math.min(1, dt * 7);
      this.camera.updateProjectionMatrix();
    }

    this._haendeAnimieren(lauf, dt);
    this._staubAnimieren(lauf, dt);
    this._linienAnimieren(lauf);
    this._geistAnimieren(lauf, gen);
    this._burstsAnimieren(dt);
    for (const s of this.steine) {
      s.mesh.position.y = s.basisY + Math.sin(lauf.laufzeit * 1.4 + s.phase) * 0.16;
      s.mesh.rotation.y += dt * 0.7;
    }
    for (const ins of this.inseln) {
      ins.g.position.y = ins.basisY + Math.sin(lauf.laufzeit * 0.45 + ins.phase) * 0.35;
      ins.g.rotation.y += dt * ins.dreh;
    }
    for (const p of this.portale) {
      p.ring2.rotation.z -= dt * 1.3;
      p.scheibe.rotation.z += dt * 0.7;
      p.punkte.rotation.z += dt * 0.9;
      const puls = 1 + Math.sin(lauf.laufzeit * 2.2 + p.phase) * 0.02;
      p.g.scale.set(puls, puls, 1);
    }
    for (const [r, mesh] of this.ringMeshes) {
      if (mesh.visible) {
        mesh.rotation.y += dt * 2.2;
        const puls = 1 + Math.sin(lauf.laufzeit * 3.2 + r * 1.3) * 0.07;
        mesh.scale.set(puls, puls, 1);
      }
    }

    this.renderer.render(this.scene, this.camera);
    this._autoGrafik(dt);
  }

  _haendeAnimieren(lauf, dt) {
    if (lauf.y <= 0 && !lauf.gleitflug) this._bobPhase += dt * (4 + lauf.tempo * 0.55);
    const bob = Math.sin(this._bobPhase) * 0.016;
    for (const seite of [-1, 1]) {
      const g = this.haende[seite];
      let ziel = { x: seite * 0.30, y: -0.30 + (seite < 0 ? bob : -bob), z: -0.55, rz: 0, rx: -0.45 };
      if (lauf.gleitflug) ziel = { x: seite * 0.44, y: -0.20, z: -0.50, rz: seite * 0.5, rx: -0.15 };
      else if (lauf.y > 0) ziel = { x: seite * 0.27, y: -0.24, z: -0.63, rz: seite * 0.12, rx: -0.7 };
      else if (lauf.gleiten) ziel = { x: seite * 0.25, y: -0.37, z: -0.50, rz: seite * -0.2, rx: -0.25 };
      const k = Math.min(1, dt * 10);
      g.position.x += (ziel.x - g.position.x) * k;
      g.position.y += (ziel.y - g.position.y) * k;
      g.position.z += (ziel.z - g.position.z) * k;
      g.rotation.z += (ziel.rz - g.rotation.z) * k;
      g.rotation.x += (ziel.rx - g.rotation.x) * k;
    }
  }

  _staubAnimieren(lauf, dt) {
    // Staub/Funken sitzen im Kamera-Raum: Gruppen folgen Kamera-Position/
    // -Drehung, Teilchen strömen mit Tempo auf die Kamera zu.
    for (const [punkte, daten, faktor] of [[this.staub, this._staubDaten, 1], [this.funken, this._funkenDaten, 0.55]]) {
      punkte.position.copy(this.camera.position);
      punkte.quaternion.copy(this.camera.quaternion);
      const attr = punkte.geometry.getAttribute('position');
      const arr = attr.array;
      const dz = lauf.tempoEff * dt * faktor;
      for (let i = 0; i < daten.length; i++) {
        let z = arr[i * 3 + 2] + dz;
        if (z > 4) {
          z -= 46;
          arr[i * 3] = (Math.random() - 0.5) * (faktor === 1 ? 13 : 17);
          arr[i * 3 + 1] = Math.random() * (faktor === 1 ? 5.5 : 7) - (faktor === 1 ? 0.4 : 1);
        }
        arr[i * 3 + 2] = z;
      }
      attr.needsUpdate = true;
    }
    this.staub.visible = this.grafikStufe < 3;
    this.funken.visible = this.grafikStufe < 2;
    this.funkenMat.opacity = 0.35 + Math.min(0.3, Math.max(0, (lauf.tempo - 12) / 40));
  }

  _linienAnimieren(lauf) {
    const staerke = Math.max(0, Math.min(1, (lauf.tempo - 19) / 14)) * (lauf.dashT > 0 ? 1 : 0.75);
    this.linienMat.opacity = this.grafikStufe >= 2 ? 0 : staerke * 0.55;
    const attr = this.linien.geometry.getAttribute('position');
    const arr = attr.array;
    const laenge = 0.4 + staerke * 0.9;
    for (let i = 0; i < this._linienDaten.length; i++) {
      arr[i * 6 + 5] = this._linienDaten[i][2] + laenge;
    }
    attr.needsUpdate = true;
  }

  _geistAnimieren(lauf, gen) {
    if (!this.geistProben) { this.geist.visible = false; return; }
    const proben = this.geistProben;
    const t = lauf.laufzeit;
    if (t > proben[proben.length - 1][0] + 0.5) { this.geist.visible = false; return; }
    this.geist.visible = true;
    let i = 0;
    while (i < proben.length - 2 && proben[i + 1][0] < t) i++;
    const a = proben[i], b = proben[Math.min(i + 1, proben.length - 1)];
    const f = b[0] > a[0] ? Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0]))) : 0;
    const spur = a[1] + (b[1] - a[1]) * f;
    const y = a[2] + (b[2] - a[2]) * f;
    // Die Proben tragen die Geist-Distanz (5. Wert) – der Geist fährt an
    // SEINER Position: Wer schneller war, ist vorn. Alte Proben ohne
    // Distanz fallen auf die Spieler-Distanz zurück.
    const gDist = (a.length > 4 && b.length > 4) ? a[4] + (b[4] - a[4]) * f : lauf.distanz;
    if (Math.abs(gDist - lauf.distanz) > 140) { this.geist.visible = false; return; }
    const pos = this.posBei(gen, gDist, spur * SPUR_BREITE, 1.0 + y);
    this.geist.position.copy(pos);
    const vorne = this.posBei(gen, gDist + 6, spur * SPUR_BREITE, 1.0 + y);
    this.geist.lookAt(vorne);
  }

  // Neuer Lauf, gleicher Renderer: Segmente, Rahmen und Palette zurücksetzen.
  zuruecksetzen(seed) {
    this.seed = seed >>> 0;
    for (const [, g] of this.segmente) this.scene.remove(g);
    this.segmente.clear();
    this.ringMeshes.clear();
    this.steine = [];
    this.inseln = [];
    this.portale = [];
    this.rahmen = [{ x: 0, z: 0, winkel: 0 }];
    this._burstDaten = [];
    this._dipT = 0;
    this._sturzT = 0;
    this._vorigeSpur = 0;
    this.szeneWelt = 0;
    this._wechselT = 1;
    this._wechselVon = null;
    this._wechselZiel = null;
    this._pal = paletteVon(WELTEN[0]);
    this._anwenden(this._pal);
  }

  _burstsAnimieren(dt) {
    if (!this._burstDaten.length) { this.bursts.visible = false; return; }
    const attr = this.bursts.geometry.getAttribute('position');
    const arr = attr.array;
    this._burstDaten = this._burstDaten.filter(b => (b.t += dt) < 0.55);
    for (let i = 0; i < 48; i++) {
      const b = this._burstDaten[i];
      if (b) {
        b.pos.addScaledVector(b.vel, dt);
        b.vel.y -= 4.5 * dt;
        arr.set([b.pos.x, b.pos.y, b.pos.z], i * 3);
      } else {
        arr.set([0, -100, 0], i * 3);
      }
    }
    attr.needsUpdate = true;
    this.bursts.visible = this._burstDaten.length > 0;
  }

  _autoGrafik(dt) {
    if (dt <= 0) return;
    this._emaFrame = this._emaFrame * 0.95 + dt * 1000 * 0.05;
    const stufen = [
      { pr: Math.min(window.devicePixelRatio || 1, 2), name: 'Stufe 1 (scharf)' },
      { pr: 1.5, name: 'Stufe 2' },
      { pr: 1.2, name: 'Stufe 3 (sparsam)' },
      { pr: 1.0, name: 'Stufe 4 (minimal)' },
    ];
    if (this._emaFrame > 19.5 && this.grafikStufe < 3) {
      this.grafikStufe++;
      this._gutSeit = 0;
    } else if (this._emaFrame < 11.5 && this.grafikStufe > 0) {
      this._gutSeit += dt;
      if (this._gutSeit > 8) { this.grafikStufe--; this._gutSeit = 0; }
    } else {
      this._gutSeit = 0;
    }
    const ziel = stufen[this.grafikStufe];
    if (Math.abs((this.renderer.getPixelRatio()) - ziel.pr) > 0.01) {
      this.renderer.setPixelRatio(ziel.pr);
      this._grafikInfo = 'Auto · ' + ziel.name;
    }
  }

  grafikInfo() { return this._grafikInfo; }

  entsorgen() {
    window.removeEventListener('resize', this._onResize);
    this.renderer.dispose();
  }
}
