/* Boden-Probe: welches Material liegt an einem Punkt zuoberst, und ist der Schatten an?
   Aufruf: node th-bodenmaterial.mjs "x,z" ["x,z" ...] */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const TMP = '_bodenmat_tmp.html'
const PKT = process.argv.slice(2).map((s) => s.split(',').map(Number))
const SONDE = `function(x,z){
  if(x==="schatten"){var n=0,r=0;scene.traverse(function(o){if(o.isMesh){if(o.castShadow)n++;if(o.receiveShadow)r++;}});
    return {an:renderer.shadowMap.enabled,sonne:sun.castShadow,mobil:(typeof _mobil!=="undefined"&&_mobil),wirft:n,empfaengt:r,karte:sun.shadow.mapSize.x,
      glows:(window._lampGlows||[]).length,glowOp:(window._lampGlows||[]).slice(0,3).map(function(m){return +m.opacity.toFixed(2);})};}
  var rc=new THREE.Raycaster(new THREE.Vector3(x,60,z),new THREE.Vector3(0,-1,0));rc.camera=camera;var h=rc.intersectObjects(scene.children,true);
  var aus=[];for(var i=0;i<h.length&&aus.length<3;i++){var o=h[i].object;if(!o.visible)continue;var m=Array.isArray(o.material)?o.material[(h[i].face&&h[i].face.materialIndex)||0]:o.material;if(!m)continue;
    aus.push({y:+h[i].point.y.toFixed(2),farbe:m.color?m.color.getHexString():"-",karte:!!m.map,rau:m.roughness,name:o.name||o.type,empf:o.receiveShadow,durchs:m.transparent});}
  return aus;}`
mitSonden('traumhaus.html', { bo: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 70000, viewport: { width: 900, height: 560 }, screen: { width: 1280, height: 900 } })
console.log('schatten', JSON.stringify(await page.evaluate(() => window.__th.bo('schatten'))))
for (const [x, z] of PKT) console.log(x, z, JSON.stringify(await page.evaluate((v) => window.__th.bo(v[0], v[1]), [x, z])))
await page.evaluate(() => window.__ZEIT(23 * 60)); await page.waitForTimeout(5000)
console.log('nacht', JSON.stringify(await page.evaluate(() => window.__th.bo('schatten'))))
console.log('JS-Fehler', jsFehler.length, jsFehler.slice(0, 3))
await browser.close(); aufraeumen(TMP)
