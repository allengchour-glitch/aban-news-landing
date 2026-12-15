/* th-dreiecke.mjs — welche Modelle verbrauchen im Bild die meisten Dreiecke? (15.12.2026, «flüssig»)
 * Liest nach dem Laden alle gezeichneten Netze (sichtbar, im Sichtfeld), summiert Dreiecke je Modell-Datei. */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const TMP = 'spiele-dev/tools/_dreiecke_probe.html'
mitSonden('traumhaus.html', { dreiecke: `function(){
  var out={},ges=0,frustum=new THREE.Frustum(),m=new THREE.Matrix4();
  camera.updateMatrixWorld();m.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);frustum.setFromProjectionMatrix(m);
  function wurzel(o){var p=o;while(p){if(p.userData&&p.userData.datei)return p.userData.datei;p=p.parent;}return "?";}
  function sichtbar(o){var p=o;while(p){if(!p.visible)return false;p=p.parent;}return true;}
  scene.traverse(function(o){
    if(!(o.isMesh)||!o.geometry||!sichtbar(o))return;
    if(o.geometry.boundingSphere===null)o.geometry.computeBoundingSphere();
    var s=o.geometry.boundingSphere.clone().applyMatrix4(o.matrixWorld);
    if(o.frustumCulled!==false&&!frustum.intersectsSphere(s))return;
    var g=o.geometry,t=(g.index?g.index.count:(g.attributes.position?g.attributes.position.count:0))/3;
    if(o.isInstancedMesh)t*=o.count;
    var k=wurzel(o);out[k]=out[k]||{dreiecke:0,netze:0};out[k].dreiecke+=Math.round(t);out[k].netze++;ges+=t;});
  var liste=Object.entries(out).sort(function(a,b){return b[1].dreiecke-a[1].dreiecke;}).slice(0,18);
  return {gesamtImSichtfeld:Math.round(ges),spieler:[+spielerPos().x.toFixed(0),+spielerPos().z.toFixed(0)],top:liste};}` }, TMP)
const { browser, page } = await spielOeffnen(`${TMP}?spar2`, { warten: 70000, viewport: { width: 844, height: 390 }, screen: { width: 844, height: 390 } })
const r = await page.evaluate(() => window.__th.dreiecke())
console.log('Im Sichtfeld:', r.gesamtImSichtfeld, 'Dreiecke · Spieler', r.spieler)
for (const [k, v] of r.top) console.log(String(v.dreiecke).padStart(8), String(v.netze).padStart(5), k)
await browser.close(); aufraeumen(TMP)
