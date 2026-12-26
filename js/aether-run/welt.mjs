// Aether Run 3D – Welt: die Three.js-Sicht. Schlanke Fast-View-Philosophie:
// wenige geteilte Geometrien/Materialien, Segment-Recycling, keine
// Post-Processing-Kette. Die Spiellogik lebt im Kern (kern.mjs) – hier wird
// nur dargestellt, was der Kern entscheidet.
// THREE kommt als globales Skript (js/vendor/three.min.js, r128).

import { SPUR_BREITE, REIHEN_ABSTAND, SEGMENT_LAENGE, mulberry32, hashSeed } from './kern.mjs?v=1';

export const WELTEN = [
  { name: 'Basalt',     himmel: 0x0a0d14, nebel: 0x181019, boden: 0x1c1524, akzent: 0xff9036, akzent2: 0x16faff, nebelDichte: 0.026 },
  { name: 'Orbit',      himmel: 0x060b14, nebel: 0x0a1626, boden: 0x0e1826, akzent: 0x16faff, akzent2: 0xff9036, nebelDichte: 0.024 },
  { name: 'Perihelion', himmel: 0x0d0716, nebel: 0x180b28, boden: 0x190f2a, akzent: 0xb98cff, akzent2: 0x16faff, nebelDichte: 0.027 },
];

const SEG_VORNE = 8;   // sichtbare Segmente nach vorn
const SEG_HINTEN = 1;

export class Welt {
  constructor(canvas, seed) {
    if (typeof THREE === 'undefined') throw new Error('Three.js fehlt');
    this.seed = seed >>> 0;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.setSize(window.innerWidth, window.innerHeight);
    this.scene = new THREE.Scene();
    this.szeneWelt = 0;
    this._zielWelt = 0;
    this._wechselT = 1;
    const w0 = WELTEN[0];
    this.scene.background = new THREE.Color(w0.himmel);
    this.scene.fog = new THREE.FogExp2(w0.nebel, w0.nebelDichte);
    this.camera = new THREE.PerspectiveCamera(70, window.innerWidth / window.innerHeight, 0.1, 260);
    this.scene.add(this.camera);
    this.scene.add(new THREE.AmbientLight(0x8899bb, 0.75));
    const sonne = new THREE.DirectionalLight(0xffffff, 0.85);
    sonne.position.set(6, 12, 4);
    this.scene.add(sonne);

    // Geteilte Materialien (Farben wechseln mit der Welt).
    this.matBoden = new THREE.MeshLambertMaterial({ color: w0.boden });
    this.matDunkel = new THREE.MeshLambertMaterial({ color: 0x11141c });
    this.matAkzent = new THREE.MeshLambertMaterial({ color: 0x2a2f3a, emissive: w0.akzent });
    this.matKante = new THREE.MeshBasicMaterial({ color: w0.akzent });
    this.matAkzent2 = new THREE.MeshBasicMaterial({ color: w0.akzent2 });
    this.matRing = new THREE.MeshBasicMaterial({ color: 0xffd76a });
    this.matHand = new THREE.MeshLambertMaterial({ color: 0x161a21 });
    this.matPortal = new THREE.MeshBasicMaterial({ color: w0.akzent2, transparent: true, opacity: 0.14, side: THREE.DoubleSide, depthWrite: false });

    // Geteilte Geometrien.
    this.geoBoden = new THREE.PlaneGeometry(8.8, REIHEN_ABSTAND);
    this.geoKante = new THREE.BoxGeometry(0.16, 0.07, REIHEN_ABSTAND);
    this.geoBarriere = new THREE.BoxGeometry(2.0, 1.0, 0.25);
    this.geoBalken = new THREE.BoxGeometry(2.0, 0.3, 0.3);
    this.geoPfosten = new THREE.BoxGeometry(0.12, 1.5, 0.12);
    this.geoWand = new THREE.BoxGeometry(2.05, 2.7, 0.35);
    this.geoWandKopf = new THREE.BoxGeometry(2.05, 0.14, 0.4);
    this.geoStein = new THREE.DodecahedronGeometry(0.85);
    this.geoRing = new THREE.TorusGeometry(0.55, 0.07, 8, 20);
    this.geoRampe = new THREE.BoxGeometry(6.8, 0.16, 4.4);
    this.geoPortal = new THREE.TorusGeometry(3.3, 0.14, 10, 36);
    this.geoPortalScheibe = new THREE.CircleGeometry(3.15, 28);
    this.geoFels = new THREE.DodecahedronGeometry(1);
    this.geoInselKegel = new THREE.ConeGeometry(4.6, 3.4, 6);

    this.segmente = new Map();   // index -> Group
    this.ringMeshes = new Map(); // reihe -> Mesh
    this.steine = [];            // { mesh, basisY, phase }
    this.rahmen = [{ x: 0, z: 0, winkel: 0 }];
    this.geist = null;
    this.geistProben = null;
    this._dipT = 0;
    this._sturzT = 0;
    this._vorigeSpur = 0;
    this._wechselVon = null;

    this._baueHaende();
    this._baueStaub();
    this._baueLinien();
    this._baueGeist();
    this._baueBursts();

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

  // --- Präsenz: eigene Hände -------------------------------------------------
  _baueHaende() {
    this.haende = {};
    for (const seite of [-1, 1]) {
      const g = new THREE.Group();
      const hand = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.045, 0.17), this.matHand);
      hand.position.set(0, 0, -0.02);
      const finger = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.035, 0.10), this.matHand);
      finger.position.set(0, 0.012, -0.15);
      finger.rotation.x = 0.5;
      const daumen = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.03, 0.09), this.matHand);
      daumen.position.set(-seite * 0.06, 0, -0.05);
      daumen.rotation.y = seite * 0.5;
      const streifen = new THREE.Mesh(new THREE.BoxGeometry(0.102, 0.014, 0.055), this.matKante);
      streifen.position.set(0, 0.028, 0.03);
      g.add(hand, finger, daumen, streifen);
      g.position.set(seite * 0.30, -0.30, -0.55);
      g.rotation.x = -0.45;
      this.camera.add(g);
      this.haende[seite] = g;
    }
    this._bobPhase = 0;
  }

  // --- Äther-Staub (Tempo sichtbar) ------------------------------------------
  _baueStaub() {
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
    this.staubMat = new THREE.PointsMaterial({ color: WELTEN[0].akzent2, size: 0.09, transparent: true, opacity: 0.75 });
    this.staub = new THREE.Points(geo, this.staubMat);
    this.staub.frustumCulled = false;
    this.scene.add(this.staub);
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
    this.burstMat = new THREE.PointsMaterial({ color: 0xffd76a, size: 0.13, transparent: true, opacity: 0.95 });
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

    // Insel-Unterbau (schwebender Kegel) – das Äther-Gefühl.
    const kegel = new THREE.Mesh(this.geoInselKegel, this.matDunkel);
    kegel.rotation.x = Math.PI;
    kegel.position.set(0, -1.9, -SEGMENT_LAENGE / 2);
    kegel.scale.set(1.15, 1, SEGMENT_LAENGE / 8);
    gruppe.add(kegel);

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
        // Lücken-Anfang leuchtet warnend (orangenes Band an der Abrisskante).
        const warn = new THREE.Mesh(this.geoKante, this.matAkzent2);
        warn.position.set(0, 0.04, zMitte + REIHEN_ABSTAND / 2 - 0.3);
        warn.scale.x = 24;
        gruppe.add(warn);
      }
      this._baueReihe(gruppe, reihe, -(k * REIHEN_ABSTAND), i);
    }

    // Seiten-Felsen (nur Deko, deterministisch pro Segment).
    const nFels = 3 + Math.floor(rng() * 2);
    for (let f = 0; f < nFels; f++) {
      const fels = new THREE.Mesh(this.geoFels, this.matDunkel);
      const seite = rng() < 0.5 ? -1 : 1;
      fels.position.set(seite * (7.5 + rng() * 7), -2.5 + rng() * 4.5, -rng() * SEGMENT_LAENGE);
      const s = 0.7 + rng() * 1.8;
      fels.scale.set(s, s * 0.8, s);
      fels.rotation.set(rng() * 3, rng() * 3, rng() * 3);
      gruppe.add(fels);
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
          const wand = new THREE.Mesh(this.geoWand, this.matDunkel);
          wand.position.set(x(s), 1.35, z);
          const kopf = new THREE.Mesh(this.geoWandKopf, this.matAkzent);
          kopf.position.set(x(s), 2.76, z);
          gruppe.add(wand, kopf);
        }
        break;
      case 'stein': {
        const s = reihe.spuren[0];
        const stein = new THREE.Mesh(this.geoStein, this.matAkzent);
        stein.position.set(x(s), 1.05, z);
        gruppe.add(stein);
        this.steine.push({ mesh: stein, basisY: 1.05, phase: reihe.r * 1.7, seg: segIdx });
        break;
      }
      case 'barriere':
        for (const s of reihe.spuren) {
          const b = new THREE.Mesh(this.geoBarriere, this.matAkzent);
          b.position.set(x(s), 0.5, z);
          gruppe.add(b);
        }
        break;
      case 'balken':
        for (const s of reihe.spuren) {
          const balken = new THREE.Mesh(this.geoBalken, this.matAkzent);
          balken.position.set(x(s), 1.52, z);
          for (const seite of [-1, 1]) {
            const pfosten = new THREE.Mesh(this.geoPfosten, this.matDunkel);
            pfosten.position.set(x(s) + seite * 1.06, 0.75, z);
            gruppe.add(pfosten);
          }
          gruppe.add(balken);
        }
        break;
      case 'rampe': {
        const rampe = new THREE.Mesh(this.geoRampe, this.matAkzent);
        rampe.position.set(0, 0.42, zStart - 2.2);
        rampe.rotation.x = -0.30;
        gruppe.add(rampe);
        break;
      }
      case 'portal': {
        const weltNeu = (Math.floor(reihe.z / 500) + 0) % 3;
        const portal = new THREE.Mesh(this.geoPortal, this.matKante);
        portal.position.set(0, 2.1, zStart - 0.5);
        const scheibe = new THREE.Mesh(this.geoPortalScheibe, this.matPortal);
        scheibe.position.copy(portal.position);
        gruppe.add(portal, scheibe);
        void weltNeu;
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
          const sm = new THREE.SpriteMaterial({ map: this._nebelTextur, transparent: true, opacity: 0.5, depthWrite: false });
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
        // Ring-/Stein-Verweise des Segments aufräumen.
        for (const [r] of this.ringMeshes) {
          if (Math.floor(r / (SEGMENT_LAENGE / REIHEN_ABSTAND)) === i) this.ringMeshes.delete(r);
        }
        this.steine = this.steine.filter(s => s.seg !== i);
      }
    }
  }

  // --- Farb-Wechsel an Portalen ---------------------------------------------------
  _paletteSetzen(idx, sofort = false) {
    const w = WELTEN[idx];
    const ziel = {
      himmel: new THREE.Color(w.himmel), nebel: new THREE.Color(w.nebel),
      boden: new THREE.Color(w.boden), akzent: new THREE.Color(w.akzent),
      akzent2: new THREE.Color(w.akzent2), dichte: w.nebelDichte,
    };
    if (sofort) { this._paletteAnwenden(ziel, 1); this._wechselT = 1; return; }
    this._wechselVon = {
      himmel: this.scene.background.clone(), nebel: this.scene.fog.color.clone(),
      boden: this.matBoden.color.clone(), akzent: this.matKante.color.clone(),
      akzent2: this.matAkzent2.color.clone(), dichte: this.scene.fog.density,
    };
    this._wechselZiel = ziel;
    this._wechselT = 0;
    this.szeneWelt = idx;
  }

  _paletteAnwenden(ziel, t) {
    const von = this._wechselVon;
    if (!von) return;
    this.scene.background.copy(von.himmel).lerp(ziel.himmel, t);
    this.scene.fog.color.copy(von.nebel).lerp(ziel.nebel, t);
    this.scene.fog.density = von.dichte + (ziel.dichte - von.dichte) * t;
    this.matBoden.color.copy(von.boden).lerp(ziel.boden, t);
    this.matKante.color.copy(von.akzent).lerp(ziel.akzent, t);
    this.matAkzent.emissive.copy(von.akzent).lerp(ziel.akzent, t);
    this.matAkzent2.color.copy(von.akzent2).lerp(ziel.akzent2, t);
    this.matPortal.color.copy(von.akzent2).lerp(ziel.akzent2, t);
    this.staubMat.color.copy(von.akzent2).lerp(ziel.akzent2, t);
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
    if (this._wechselT < 1) {
      this._wechselT = Math.min(1, this._wechselT + dt / 0.8);
      this._paletteAnwenden(this._wechselZiel, this._wechselT);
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
    for (const [, mesh] of this.ringMeshes) {
      if (mesh.visible) mesh.rotation.y += dt * 2.2;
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
    // Staub sitzt im Kamera-Raum: Gruppe folgt Kamera-Position/-Drehung,
    // Teilchen strömen mit Tempo auf die Kamera zu.
    this.staub.position.copy(this.camera.position);
    this.staub.quaternion.copy(this.camera.quaternion);
    const attr = this.staub.geometry.getAttribute('position');
    const arr = attr.array;
    const dz = lauf.tempoEff * dt;
    for (let i = 0; i < this._staubDaten.length; i++) {
      let z = arr[i * 3 + 2] + dz;
      if (z > 4) {
        z -= 46;
        arr[i * 3] = (Math.random() - 0.5) * 13;
        arr[i * 3 + 1] = Math.random() * 5.5 - 0.4;
      }
      arr[i * 3 + 2] = z;
    }
    attr.needsUpdate = true;
    this.staub.visible = this.grafikStufe < 3;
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
    this.rahmen = [{ x: 0, z: 0, winkel: 0 }];
    this._burstDaten = [];
    this._dipT = 0;
    this._sturzT = 0;
    this._vorigeSpur = 0;
    this.szeneWelt = 0;
    this._wechselT = 1;
    this._wechselVon = {
      himmel: this.scene.background.clone(), nebel: this.scene.fog.color.clone(),
      boden: this.matBoden.color.clone(), akzent: this.matKante.color.clone(),
      akzent2: this.matAkzent2.color.clone(), dichte: this.scene.fog.density,
    };
    this._wechselZiel = {
      himmel: new THREE.Color(WELTEN[0].himmel), nebel: new THREE.Color(WELTEN[0].nebel),
      boden: new THREE.Color(WELTEN[0].boden), akzent: new THREE.Color(WELTEN[0].akzent),
      akzent2: new THREE.Color(WELTEN[0].akzent2), dichte: WELTEN[0].nebelDichte,
    };
    this._paletteAnwenden(this._wechselZiel, 1);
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
