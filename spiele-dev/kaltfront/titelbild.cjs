// node titelbild.cjs <Ausgabe.webp> [Adresse]: Titelbild 1200 × 630 aus dem laufenden Spiel, mit Schriftzug (braucht playwright und sharp oder python3 mit Pillow)
const {chromium} = require('playwright'), {execFileSync} = require('child_process'), fs = require('fs'), path = require('path');
const AUS = path.resolve(process.argv[2] || 'titel.webp'), URL_ = process.argv[3] || 'http://localhost:8191/kaltfront.html?stufe=2&probe=1', BREIT = 1200, HOCH = 630, S = 2;
const LEUTE = [{x: -1.1, z: 22.6, r: 3.05, w: 'grat'}, {x: 1.0, z: 21.6, r: 3.3, w: 'firn'}, {x: -3.2, z: 20.6, r: 2.8, w: 'marder'}, {x: 3.1, z: 20.2, r: 3.45, w: 'foehn'}], ORT = [-.6, 1.05, 26.2], ZIEL = [.1, 2.3, 16], SICHT = 52;
(async () => {
  const b = await chromium.launch({args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--ignore-gpu-blocklist']}), p = await (await b.newContext({viewport: {width: BREIT, height: HOCH}, deviceScaleFactor: S})).newPage(); p.on('pageerror', e => console.log('Seite', e.message));
  await p.goto(URL_); await p.waitForFunction(() => window.KF, null, {timeout: 180000}); await p.waitForTimeout(1500);
  await p.evaluate(([L, ort, ziel, fov]) => {
    const K = window.KF; K.menue.zu(); K.runde({art: 'gefecht', saat: 3, ich: 0, figuren: [{name: 'Ich', team: 0, haupt: 'grat', mensch: true}, ...L.map((q, i) => ({name: 'F' + i, team: 0, haupt: q.w, mensch: true}))]}); K.gl.pause = 1e9;
    const R = K.sp.R, stell = () => L.forEach((q, i) => { const f = R.figuren[i + 1]; Object.assign(f.g, {x: q.x, y: 0, z: q.z, vx: 0, vy: 0, vz: 0}); f.dreh = q.r; f.neig = 0; f.schutz = 0; }); Object.assign(R.figuren[0].g, {x: 26, y: 3.6, z: 0}); for (let i = 0; i < 40; i++) { stell(); K.sp.takt(1 / 60); }
    K.A.zeige(false); K.sp.ego.sichtbar(false); const k = K.b.kam; k.clearViewOffset(); k.fov = fov; k.position.set(...ort); k.up.set(0, 1, 0); k.lookAt(...ziel); k.updateProjectionMatrix(); k.updateMatrixWorld(); K.b.belichten(6); K.b.zeichnen(.016);
    const d = document.createElement('div'); d.style.cssText = 'position:fixed;inset:0;z-index:99;background:linear-gradient(90deg,rgba(7,12,16,.72),rgba(7,12,16,0) 52%)'; d.innerHTML = '<div style="position:absolute;left:52px;top:44px;color:#eef4f7"><div style="font:400 128px/.84 KfTitel;letter-spacing:.005em">Kaltfront</div><div style="font:600 27px/1.25 Kf;color:#f7c62f;margin-top:18px">Ego-Shooter im Browser</div></div>'; document.body.append(d);
  }, [LEUTE, ORT, ZIEL, SICHT]);
  await p.waitForTimeout(600); const roh = AUS + '.png'; await p.screenshot({path: roh, timeout: 120000}); await b.close();
  execFileSync('python3', ['-c', `from PIL import Image; i = Image.open(${JSON.stringify(roh)}).convert("RGB").resize((${BREIT}, ${HOCH}), Image.LANCZOS); i.save(${JSON.stringify(AUS)}, quality=86, method=6)`]); fs.unlinkSync(roh); console.log(AUS, fs.statSync(AUS).size);
})();
