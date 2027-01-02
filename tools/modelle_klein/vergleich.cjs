// Zeichnet jedes Modell aus beiden Dateien (Original und kleine Fassung) und vergleicht Aufbau und Bild.
// Aufruf: NODE_PATH=$(npm root -g) node tools/modelle_klein/vergleich.cjs <fertige Seite> [Teil] [von] [Ordner für Bilder]
// Vier Teile gleichzeitig brauchen für alle Modelle rund eine Minute.
const {chromium} = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const site = path.resolve(process.argv[2] || '_site'), teil = +process.argv[3] || 0, von = +process.argv[4] || 1, bilder = process.argv[5];
const TYP = {'.js': 'text/javascript', '.glb': 'model/gltf-binary', '.html': 'text/html'};
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  if (u === '/') { r.setHeader('content-type', 'text/html'); return r.end('<!doctype html><script src="/js/vendor/three.min.js"></script><script src="/js/vendor/GLTFLoader.js"></script>'); }
  const f = path.join(site, u);
  if (!f.startsWith(site)) { r.statusCode = 403; return r.end(); }
  fs.readFile(f, (e, d) => { if (e) { r.statusCode = 404; return r.end(); } r.setHeader('content-type', TYP[path.extname(f)] || 'application/octet-stream'); r.end(d); });
});
(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const b = await chromium.launch({args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader']});
  const p = await b.newPage({viewport: {width: 300, height: 300}});
  p.on('pageerror', e => console.log('SEITENFEHLER', e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/`);
  const erg = await p.evaluate(async ([teil, von]) => {
    const R = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); R.setSize(224, 224); R.outputEncoding = THREE.sRGBEncoding;
    const kalt = new THREE.GLTFLoader(), grosse = Object.getPrototypeOf(kalt);
    const lade = u => new Promise((ok, no) => new THREE.GLTFLoader().load(u, ok, null, no));
    const bau = g => {
      g.scene.updateMatrixWorld(true);
      const z = [], box = new THREE.Box3().setFromObject(g.scene); let d = 0, byte = 0; const da = new Set();
      g.scene.traverse(o => {
        let pfad = o.name; for (let q = o.parent; q; q = q.parent) pfad = q.name + '/' + pfad;
        const i = {n: pfad, t: o.type, k: o.children.length, u: JSON.stringify(o.userData), m: '', a: '', w: []};
        if (o.isMesh) {
          const q = o.geometry, m = o.material;
          d += (q.index ? q.index.count : q.attributes.position.count) / 3;
          for (const a of [...Object.values(q.attributes), q.index].filter(Boolean)) { const f = a.array || a.data.array; if (!da.has(f)) { da.add(f); byte += f.byteLength; } }
          i.a = Object.keys(q.attributes).sort().map(k => k + q.attributes[k].itemSize).join();
          const h = new THREE.Box3().copy(q.boundingBox).applyMatrix4(o.matrixWorld), farbe = k => m[k] ? m[k].toArray().map(v => v * 100) : [];
          i.w = [...h.min.toArray(), ...h.max.toArray(), ...farbe('color'), ...farbe('emissive')]; // Farben in Hundertsteln
          i.m = JSON.stringify(['type', 'name', 'side', 'transparent', 'alphaTest', 'vertexColors', 'depthWrite'].map(k => m[k]).concat(['opacity', 'metalness', 'roughness', 'emissiveIntensity'].map(k => typeof m[k] === 'number' ? +m[k].toFixed(4) : null),
            ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap', 'aoMap'].map(k => { const t = m[k]; return t ? [t.image.width, t.image.height, t.repeat.x, t.repeat.y, t.offset.x, t.offset.y, t.encoding, t.wrapS, t.wrapT, t.flipY].join() : null; })));
        }
        i.s = [i.n, i.t, i.k, i.u, i.a, i.m].join('|'); z.push(i);
      });
      // Geschwister kommen je nach Ladezeitpunkt in anderer Reihenfolge: nach Pfad und Angaben ordnen.
      z.sort((x, y) => x.s < y.s ? -1 : x.s > y.s ? 1 : x.w.join() < y.w.join() ? -1 : 1);
      return {z, box, d, byte};
    };
    const male = (g, box) => {
      const s = new THREE.Scene(); s.background = new THREE.Color(0x8fa3b5);
      s.add(new THREE.HemisphereLight(0xffffff, 0x556655, .9)); const l = new THREE.DirectionalLight(0xffffff, 1.1); l.position.set(3, 5, 4); s.add(l); s.add(g.scene);
      const m = box.getCenter(new THREE.Vector3()), r = box.getSize(new THREE.Vector3()).length() / 2 || 1, raus = [];
      for (const [x, y, zz] of [[1, .7, 1.2], [-1.3, .35, -.8]]) {
        const c = new THREE.PerspectiveCamera(35, 1, r / 50, r * 20); c.position.copy(m).add(new THREE.Vector3(x, y, zz).normalize().multiplyScalar(r * 3.3)); c.lookAt(m);
        R.render(s, c); const k = document.createElement('canvas'); k.width = k.height = 224; const q = k.getContext('2d'); q.drawImage(R.domElement, 0, 0); raus.push({d: q.getImageData(0, 0, 224, 224).data, u: k});
      }
      return raus;
    };
    const frei = g => g.scene.traverse(o => { if (o.isMesh) { o.geometry.dispose(); const m = o.material; for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap', 'aoMap']) if (m[k]) m[k].dispose(); m.dispose(); } });
    const liste = Object.keys(THREE.GLTFLoader.kleineModelle).filter((n, i) => i % von === teil), raus = [], su = {n: 0, d1: 0, d2: 0, b1: 0, b2: 0};
    for (const n of liste) try {
      // «./models» läuft am Umweg vorbei und holt das Original.
      const [x, y] = await Promise.all([lade('./models/' + n + '.glb'), lade('/models/' + n + '.glb')]);
      const a = bau(x), c = bau(y), u = [];
      su.n++; su.d1 += a.d; su.d2 += c.d; su.b1 += a.byte; su.b2 += c.byte;
      const g = a.box.getSize(new THREE.Vector3()).length();
      if (a.box.min.distanceTo(c.box.min) > g * 2e-4 || a.box.max.distanceTo(c.box.max) > g * 2e-4) u.push('Hülle');
      if (a.z.length !== c.z.length) u.push(`Objekte ${a.z.length} ≠ ${c.z.length}`);
      else a.z.forEach((i, k) => {
        const j = c.z[k];
        if (i.s !== j.s) u.push(`${i.s.slice(0, 160)} ≠ ${j.s.slice(0, 160)}`);
        else { // gleich benannte Teile dürfen untereinander getauscht sein
          const genau = j => i.w.every((v, q) => Math.abs(v - j.w[q]) <= (q < 6 ? g * 2e-4 : .5));
          if (!genau(j) && !c.z.some(j => j.s === i.s && genau(j))) u.push('Hülle oder Farbe bei ' + i.n);
        }
      });
      const p1 = male(x, a.box), p2 = male(y, a.box); let schlimm = 0, anteil = 0;
      p1.forEach((q, k) => { let s = 0; for (let i = 0; i < q.d.length; i += 4) { const e = Math.max(Math.abs(q.d[i] - p2[k].d[i]), Math.abs(q.d[i + 1] - p2[k].d[i + 1]), Math.abs(q.d[i + 2] - p2[k].d[i + 2])); schlimm = Math.max(schlimm, e); if (e > 24) s++; } anteil = Math.max(anteil, s / 50176); });
      raus.push({n, u, schlimm, anteil, bild: anteil > .002 ? [...p1, ...p2].map(q => q.u.toDataURL('image/png')) : null}); frei(x); frei(y);
    } catch (e) { raus.push({n, u: ['FEHLER ' + (e && e.message || e)], schlimm: 255, anteil: 1}); }
    return {su, raus};
  }, [teil, von]);
  const ab = erg.raus.filter(r => r.u.length), sicht = erg.raus.filter(r => r.anteil > .002).sort((a, c) => c.anteil - a.anteil);
  console.log(`Teil ${teil}: ${erg.su.n} Modelle, Dreiecke ${Math.round(erg.su.d1)} -> ${Math.round(erg.su.d2)}, Speicher ${(erg.su.b1 / 1e6).toFixed(1)} -> ${(erg.su.b2 / 1e6).toFixed(1)} MB, Aufbau weicht ab: ${ab.length}, Bild weicht ab: ${sicht.length}`);
  for (const r of ab.slice(0, 8)) console.log('  Aufbau', r.n, r.u.slice(0, 3).join(' | '));
  for (const r of sicht.slice(0, 8)) console.log('  Bild', r.n, (100 * r.anteil).toFixed(2) + ' % der Punkte, höchstens', r.schlimm);
  if (bilder) { fs.mkdirSync(bilder, {recursive: true}); for (const r of sicht.slice(0, 12)) r.bild?.forEach((d, i) => fs.writeFileSync(path.join(bilder, `${r.n}_${i < 2 ? 'gross' : 'klein'}${i % 2}.png`), Buffer.from(d.split(',')[1], 'base64'))); }
  await b.close(); srv.close(); process.exitCode = ab.length || sicht.length ? 1 : 0;
})();
