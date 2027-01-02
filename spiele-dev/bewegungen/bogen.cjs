/* Bilderbogen: eine Figur mit mehreren Bewegungen. So sieht man vor dem Einbau, ob die Arme frei sind.
   NODE_PATH=$(npm root -g) node spiele-dev/bewegungen/bogen.cjs <Figur> <Ordner mit den Clips> <Ausgabe.png> <clip,clip,…> [Bilder je Clip]
   Der Ordner braucht skeleton.glb und je Bewegung <clip>.glb, Bezugsquelle siehe README.md. */
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
const WURZEL = path.resolve(__dirname, '../..'), [,, figur, ordner, aus, liste, je = 1] = process.argv;
(async () => {
  const b = await chromium.launch({args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader']}), p = await b.newPage();
  p.on('pageerror', e => console.log('FEHLER', e.message));
  await p.route('http://bogen.test/**', r => {
    const u = new URL(r.request().url()).pathname; if (u === '/') return r.fulfill({contentType: 'text/html', body: '<!doctype html><title>Bogen</title>'});
    const d = u.startsWith('/clips/') ? path.join(ordner, path.basename(u)) : path.join(WURZEL, u);
    return fs.existsSync(d) ? r.fulfill({path: d}) : r.fulfill({status: 404, body: ''});
  });
  await p.goto('http://bogen.test/');
  for (const s of ['js/vendor/three.min.js', 'js/vendor/GLTFLoader.js', 'tools/modelle_klein/meshopt_decoder_reference.js', 'spiele-dev/bewegungen/umrechnen.js']) await p.addScriptTag({path: path.join(WURZEL, s)});
  const r = await p.evaluate(async ({figur, liste, je}) => {
    const L = new THREE.GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder);
    const hol = u => new Promise((ok, no) => L.load(u, ok, undefined, () => no(new Error('nicht ladbar: ' + u))));
    const B = 250, sp = 6, spender = (await hol('/clips/skeleton.glb')).scene, f = (await hol(`/models/${figur}.glb`)).scene;
    const sg = Bewegungen.grundstellung(spender), zg = Bewegungen.grundstellung(f), cv = document.createElement('canvas'), x = cv.getContext('2d');
    cv.width = B * Math.min(sp, liste.length * je); cv.height = B * Math.ceil(liste.length * je / sp);
    const R = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}), szene = new THREE.Scene(), halter = new THREE.Group();
    R.setSize(B, B); R.outputEncoding = THREE.sRGBEncoding; szene.background = new THREE.Color(0xdfe8ee);
    szene.add(new THREE.HemisphereLight(0xffffff, 0x8899aa, .8), new THREE.GridHelper(4, 8, 0x889988, 0xa0b098), halter);
    const sonne = new THREE.DirectionalLight(0xffffff, .8); sonne.position.set(2, 4, 3); szene.add(sonne);
    halter.add(f); f.traverse(o => { o.frustumCulled = false; });
    const mass = 1.5 / (zg.Head.p.y * 1.3), kamera = new THREE.PerspectiveCamera(32, 1, .1, 50); kamera.position.set(1.7, 1.45, 3.4); kamera.lookAt(0, .8, 0);
    let i = 0; const zeilen = [];
    for (const name of liste) {
      const g = await hol(`/clips/${name}.glb`); halter.scale.setScalar(1); halter.updateMatrixWorld(true);
      const clip = Bewegungen.umrechnen(g.animations[0], spender, sg, f, zg), m = new THREE.AnimationMixer(f); halter.scale.setScalar(mass);
      m.clipAction(clip).play(); zeilen.push(`${name}: ${clip.duration.toFixed(1)} s`);
      for (let k = 0; k < je; k++, i++) {
        m.setTime(clip.duration * (k + .25) / je); szene.updateMatrixWorld(true); R.render(szene, kamera);
        x.drawImage(R.domElement, i % sp * B, Math.floor(i / sp) * B); x.font = '14px sans-serif'; x.fillStyle = '#123'; x.fillText(name, i % sp * B + 8, Math.floor(i / sp) * B + 18);
      }
      m.stopAllAction(); m.uncacheRoot(f);
    }
    return {zeilen, bild: cv.toDataURL('image/png')};
  }, {figur, liste: liste.split(','), je: +je});
  fs.writeFileSync(aus, Buffer.from(r.bild.split(',')[1], 'base64')); console.log(r.zeilen.join('\n')); await b.close();
})().catch(e => { console.log('ABBRUCH', e.message); process.exit(1); });
