/* Budget je Viertel: wie viel zeichnet das Spiel an festen Orten in vier Blickrichtungen?
   Je Blick: Zeichenaufrufe und Dreiecke des letzten Bildes (renderer.info, samt Schattenlauf) und
   Dreiecke/Netze nur im Sichtfeld der Kamera. Zwei Proben je Blick, damit die Streuung sichtbar ist.
   Software-WebGL: die Zahlen gelten, die Bildrate nicht. Aufruf: node th-budget.mjs ["name,x,z" ...]  (R=Zoom, Vorgabe 30) */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const TMP = '_budget_tmp.html', R = +(process.env.R || 30)
const SONDE = `function(was){
  if(was==="start"){setWetter("sonne");for(var i=0;i<verkehr.length;i++)verkehr[i].speed=1e-9;return 1;}
  if(was&&was.cam){followSim=null;camTx=was.cam[0];camTz=was.cam[1];camR=camRT=was.cam[2];camA=was.cam[3];camAT=null;camB=0.78;updCam();return 1;}
  var fr=new THREE.Frustum(),m=new THREE.Matrix4(),ges=0,netze=0;
  camera.updateMatrixWorld();m.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);fr.setFromProjectionMatrix(m);
  function sichtbar(o){var p=o;while(p){if(!p.visible)return false;p=p.parent;}return true;}
  scene.traverse(function(o){if(!o.isMesh||!o.geometry||!sichtbar(o))return;
    if(o.geometry.boundingSphere===null)o.geometry.computeBoundingSphere();
    var s=o.geometry.boundingSphere.clone().applyMatrix4(o.matrixWorld);
    if(o.frustumCulled!==false&&!fr.intersectsSphere(s))return;
    var g=o.geometry,t=(g.index?g.index.count:(g.attributes.position?g.attributes.position.count:0))/3;
    if(o.isInstancedMesh)t*=o.count;ges+=t;netze++;});
  return {aufrufe:renderer.info.render.calls,dreiecke:renderer.info.render.triangles,sicht:Math.round(ges),netze:netze};}`
mitSonden('traumhaus.html', { bg: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 70000, viewport: { width: 900, height: 560 }, screen: { width: 1280, height: 900 } })
const tu = (w) => page.evaluate((w) => window.__th.bg(w), w)
await tu('start'); await page.evaluate(() => window.__ZEIT(13 * 60))
const eig = process.argv.slice(2).map((s) => { const p = s.split(','); return [p[0], +p[1], +p[2]] })
const ORTE = eig.length ? eig : [['zentrum', 0, 0], ['altstadt', -33, 86], ['bahnhof', 0, 102], ['markt', 26, 67], ['west', -67, 39], ['kirche', 64, -70],
  ['ost', 640, 120], ['kurs', 758, 322], ['gelaende', 420, -272], ['dorf', -330, -390]]
const k = (n) => (n / 1000).toFixed(0).padStart(5) + 'k'
console.log('Ort         Blick  Aufrufe(1/2)    Dreiecke Bild(1/2)   im Sichtfeld  Netze')
let maxA = 0, maxS = 0
for (const [n, x, z] of ORTE) for (let i = 0; i < 4; i++) {
  await tu({ cam: [x, z, R, 0.8 + i * Math.PI / 2] }); await page.waitForTimeout(2500); const a = await tu(0)
  await page.waitForTimeout(1500); const b = await tu(0)
  maxA = Math.max(maxA, a.aufrufe, b.aufrufe); maxS = Math.max(maxS, b.sicht)
  console.log(n.padEnd(11), String(i * 90).padStart(4) + '°', String(a.aufrufe).padStart(6) + '/' + String(b.aufrufe).padEnd(6), k(a.dreiecke) + '/' + k(b.dreiecke), k(b.sicht).padStart(12), String(b.netze).padStart(8))
}
console.log('Hoechstwert Aufrufe', maxA, '· Hoechstwert Dreiecke im Sichtfeld', maxS)
console.log('JS-Fehler', jsFehler.length, jsFehler.slice(0, 3))
await browser.close(); aufraeumen(TMP)
