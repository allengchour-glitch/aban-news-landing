/* Schreibt die Bewegungsdaten in js/lebenspfad/anime-gesten.js.
   NODE_PATH=$(npm root -g) node spiele-dev/bewegungen/gesten-bauen.cjs <Ordner mit skeleton.glb und den Clips>
   Gespeichert ist je Bild und Knochen die Drehung gegenüber der Grundstellung (drei Int16) und die Verschiebung der Hüfte in mm. */
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const WURZEL = path.resolve(__dirname, '../..'), ZIEL = path.join(WURZEL, 'js/lebenspfad/anime-gesten.js'), ordner = process.argv[2], FPS = 20;
// Name im Spiel: [Datei, von, bis] in Sekunden
const CLIPS = {
  ruhe: ['idle-a'], werfen: ['overhandthrow'], jubeln: ['cheer-two-arms'], klatschen: ['clapping'], winken: ['cheer-one-arms'], tanzen: ['dance-charleston'],
  ueberlegen: ['confused'], staunen: ['reject', .3, 2.1], stolz: ['victory-fist-pump', .9, 2.4], freudensprung: ['victory'], seufzen: ['idle-shakeoff', .2, 2.2]
};
// Der Ninja ist mitten im Sprung gespeichert: links steht er auf den Zehen, rechts hängt der Schuh steil in der Luft. Bei den anderen
// sieben Figuren liegt die Sohle in der Grundstellung waagrecht (gemessen, höchstens 6 Grad). Drehung links, rechts (x, y, z, w) und
// Knöchelhöhe danach; rechts aus dem Vergleich mit dem gespiegelten linken Schuh.
const SOHLE = {ninja: [[-.2252, .0177, .0817, .9707], [-.5268, -.0296, -.3407, .7782], .1306]};
(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  await p.route('http://bau.test/**', r => {
    const d = path.join(ordner, path.basename(new URL(r.request().url()).pathname));
    return r.request().url().endsWith('/') ? r.fulfill({contentType: 'text/html', body: '<!doctype html>'}) : r.fulfill({path: d});
  });
  await p.goto('http://bau.test/');
  for (const s of ['js/vendor/three.min.js', 'js/vendor/GLTFLoader.js', 'tools/modelle_klein/meshopt_decoder_reference.js', 'spiele-dev/bewegungen/umrechnen.js']) await p.addScriptTag({path: path.join(WURZEL, s)});
  const D = await p.evaluate(async ({CLIPS, FPS}) => {
    const L = new THREE.GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder);
    const hol = n => new Promise((ok, no) => L.load(`/${n}.glb`, ok, undefined, () => no(new Error('nicht ladbar: ' + n))));
    const sp = (await hol('skeleton')).scene, G = Bewegungen.grundstellung(sp), N = Bewegungen.NAME, alle = {};
    sp.traverse(o => { if (o.name) alle[o.name] = o; });
    const tiefe = k => { let d = 0, o = alle[k]; while (o) { d++; o = o.parent; } return d; };
    const K = Object.keys(N).filter(k => alle[k]).sort((a, c) => tiefe(a) - tiefe(c)), nr = k => K.indexOf(k), rund = v => +v.toFixed(4);
    const eltern = K.map(k => { let o = alle[k].parent; while (o && nr(o.name) < 0) o = o.parent; return o ? nr(o.name) : -1; });
    const richtung = K.map(k => {
      const m = /^(upperarm|lowerarm|thigh|calf|hand)_(.)$/.exec(k); if (!m) return null;
      if (m[1] === 'hand') return nr('lowerarm_' + m[2]);
      const z = {upperarm: 'lowerarm', lowerarm: 'hand', thigh: 'calf', calf: 'foot'}[m[1]] + '_' + m[2];
      return [nr(z), ...G[z].p.clone().sub(G[k].p).normalize().toArray().map(rund)];
    });
    const clips = {}, q = new THREE.Quaternion(), v = new THREE.Vector3();
    for (const [name, [datei, von = 0, bis]] of Object.entries(CLIPS)) {
      const c = (await hol(datei)).animations[0], mx = new THREE.AnimationMixer(sp), ende = Math.min(bis || c.duration, c.duration), n = Math.round((ende - von) * FPS) + 1, W = [];
      mx.clipAction(c).play();
      for (let i = 0; i < n; i++) {
        mx.setTime(Math.min(von + i / FPS, c.duration - 1e-4)); sp.updateMatrixWorld(true);
        for (const k of K) { alle[k].getWorldQuaternion(q).multiply(G[k].q.clone().invert()); const s = q.w < 0 ? -32767 : 32767; W.push(Math.round(q.x * s), Math.round(q.y * s), Math.round(q.z * s)); }
        alle.pelvis.getWorldPosition(v).sub(G.pelvis.p); W.push(...v.toArray().map(x => Math.round(x * 1000)));
      }
      mx.stopAllAction(); mx.uncacheRoot(sp);
      const u = new Uint8Array(new Int16Array(W).buffer); let t = ''; for (let i = 0; i < u.length; i += 8192) t += String.fromCharCode(...u.subarray(i, i + 8192));
      clips[name] = {n, d: btoa(t)};
    }
    return {fps: FPS, knochen: K.map(k => N[k]), eltern, richtung, huefte: rund(G.pelvis.p.y), clips};
  }, {CLIPS, FPS});
  D.sohle = SOHLE;
  const t = fs.readFileSync(ZIEL, 'utf8'), neu = t.replace(/\/\*DATEN\*\/[\s\S]*?\/\*ENDE\*\//, () => `/*DATEN*/${JSON.stringify(D)}/*ENDE*/`);
  if (neu === t) console.log('unverändert'); fs.writeFileSync(ZIEL, neu); await b.close();
  console.log(Object.entries(D.clips).map(([n, c]) => `${n} ${((c.n - 1) / FPS).toFixed(2)} s`).join(', ') + `; ${D.knochen.length} Knochen, Datei ${(neu.length / 1000).toFixed(0)} KB, Kennung ${require('crypto').createHash('sha256').update(neu).digest('hex').slice(0, 12)}`);
})().catch(e => { console.log('ABBRUCH', e.message); process.exit(1); });
