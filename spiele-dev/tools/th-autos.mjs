/* Auto-Bilder: Verkehr (Modelle), Rundfahrt-Autos und Einsatzwagen aus der Naehe, zum Vergleich vorher/nachher.
   Aufruf: node th-autos.mjs [ordner] [vorsilbe] */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const TMP = '_autos_tmp.html', OUT = process.argv[2] || '/mnt/project-files/autos/', VOR = process.argv[3] || 'neu'
const SONDE = `function(was,arg){
  if(was==="halt"){verkehr.forEach(function(r){r.speed=1e-9;});stadtAutos.forEach(function(a){if(a._npc)a.parked=true;});return verkehr.length;}
  if(was==="liste"){var aus=[],gesehen={};verkehr.forEach(function(r){if(gesehen[r.datei])return;gesehen[r.datei]=1;
      aus.push({d:r.datei,x:+r.mesh.position.x.toFixed(1),z:+r.mesh.position.z.toFixed(1)});});
    var npc=stadtAutos.filter(function(a){return a._npc;}).map(function(a){var n=0,k=0;a.mesh.traverse(function(o){if(o.isMesh){n++;if(o.geometry&&o.geometry.type==="BoxGeometry"&&o.visible&&o.parent.visible)k++;}});
      return {x:+a.mesh.position.x.toFixed(1),z:+a.mesh.position.z.toFixed(1),modell:!!a._modell,meshes:n,sicht:a.mesh.visible};});
    return {verkehr:aus,npc:npc,n:verkehr.length};}
  if(was==="zeig"){stadtAutos.forEach(function(a){if(a._npc)a.mesh.visible=true;});return 1;}
  return 0;}`
mitSonden('traumhaus.html', { au: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 70000, viewport: { width: 900, height: 560 }, screen: { width: 1280, height: 900 } })
const tu = (w, a) => page.evaluate(([w, a]) => window.__th.au(w, a), [w, a])
const bild = async (name, x, z, r, n) => { await page.evaluate((v) => window.__CAM(v[0], v[1], v[2], v[3]), [x, z, r, n]); await page.waitForTimeout(5000); await page.screenshot({ path: OUT + VOR + '_' + name + '.png', timeout: 90000 }) }
await page.waitForTimeout(8000)
console.log('angehalten', await tu('halt'))
await page.waitForTimeout(3000)
const L = await tu('liste'); await tu('zeig')
console.log(JSON.stringify(L))
for (const w of ['th37_limousine.glb', 'th50_suv.glb', 'th50_taxi.glb', 'th40_postauto.glb']) {
  const v = L.verkehr.find(e => e.d === w); if (v) await bild(w.replace('.glb', ''), v.x, v.z, 7, 0.32)
}
if (L.npc[0]) await bild('rundfahrt', L.npc[0].x, L.npc[0].z, 7, 0.32)
console.log('JS-Fehler', jsFehler.length, jsFehler.slice(0, 3))
await browser.close(); aufraeumen(TMP)
