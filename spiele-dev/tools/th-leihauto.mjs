/* Leihauto mit GT-Modell: prueft Laden, Ausrichtung, Farbe, Raeder und macht Bilder. */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const TMP = '_leihauto_tmp.html', OUT = process.argv[2] || '/mnt/project-files/auto/'
const SONDE = `function(was,arg){
  var a=RENNEN.auto;
  if(was==="stand"){var m=a._modell;if(!m)return {modell:false,geb:(window._gebaeude||[]).length,lade:window._ladeOffen|0};
    a.mesh.updateMatrixWorld(true);var b=new THREE.Box3().setFromObject(m),k=new THREE.Box3(),lackHex=null,sichtKasten=0;
    m.traverse(function(n){if(n.isMesh&&n.material){if(/LichtVorn/.test(n.material.name||""))k.expandByObject(n);if(n.material.name==="LeihLack")lackHex=n.material.color.clone().convertLinearToSRGB().getHex();}});
    a.mesh.children.forEach(function(c){if(c!==m&&c.visible)sichtKasten++;});
    var kc=new THREE.Vector3();k.getCenter(kc);var vorn=new THREE.Vector3(Math.sin(a.mesh.rotation.y),0,Math.cos(a.mesh.rotation.y));
    var rel=kc.clone().sub(a.mesh.position);
    return {modell:true,lang:+Math.max(b.max.x-b.min.x,b.max.z-b.min.z).toFixed(2),breit:+Math.min(b.max.x-b.min.x,b.max.z-b.min.z).toFixed(2),hoch:+(b.max.y-b.min.y).toFixed(2),boden:+(b.min.y-a.mesh.position.y).toFixed(3),
      lichtVorn:+rel.dot(vorn).toFixed(2),lack:lackHex,fHex:a._fHex,kasten:sichtKasten,raeder:(a.raeder||[]).length,x:+a.mesh.position.x.toFixed(1),z:+a.mesh.position.z.toFixed(1)};}
  if(was==="farbe"){autoFarbe(a,arg);return 1;}
  if(was==="stell"){if(fahren)aussteigen();a.mesh.position.set(arg[0],.05,arg[1]);a.mesh.rotation.y=arg[2];sims[0].x=arg[0]+6;sims[0].z=arg[1]+6;return 1;}
  if(was==="fahr"){einsteigen(a,false);if(!fahren)return {fehler:1};carRot=a.mesh.rotation.y;carSpeed=0;RENNEN.an=false;var r0=a.raeder&&a.raeder[0]?a.raeder[0].rotation.x+a.raeder[0].rotation.z:null,x0=a.mesh.position.x,z0=a.mesh.position.z;
    for(var i=0;i<arg;i++){steer.x=0;steer.z=-1;autoFahr(0.05);}steer.z=0;
    var r={weg:+Math.hypot(a.mesh.position.x-x0,a.mesh.position.z-z0).toFixed(2),v:+carSpeed.toFixed(2),radDreh:r0===null?null:+(a.raeder[0].rotation.x+a.raeder[0].rotation.z-r0).toFixed(2)};carSpeed=0;aussteigen();return r;}
  if(was==="uhr"){if(typeof arg==="number"&&typeof window.__ZEIT==="function")window.__ZEIT(arg);return typeof tageszeit!=="undefined"?tageszeit:null;}
  return 0;}`
mitSonden('traumhaus.html', { la: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 60000, viewport: { width: 900, height: 560 }, screen: { width: 1280, height: 900 } })
const tu = (w, a) => page.evaluate(([w, a]) => window.__th.la(w, a), [w, a])
const bild = async (name, x, z, r = 7, n = 0.35) => { await page.evaluate((v) => window.__CAM(v[0], v[1], v[2], v[3]), [x, z, r, n]); await page.waitForTimeout(4500); await page.screenshot({ path: OUT + name + '.png', timeout: 90000 }) }
const J = (o) => JSON.stringify(o)
let s
for (let i = 0; i < 80; i++) { s = await tu('stand'); if (s.modell) break; await page.waitForTimeout(3000) }
await page.waitForTimeout(12000)
console.log('Stand', J(s))
const X = +(process.argv[3] || s.x || 758), Z = +(process.argv[4] || s.z || 322)
if (process.argv[3]) await tu('stell', [X, Z, 0.6])
await bild('gt_gelb', X, Z)
await bild('gt_gelb_nah', X, Z, 5, 0.25)
await tu('farbe', 0xd8342c); console.log('rot', J(await tu('stand'))); await bild('gt_rot', X, Z)
await tu('farbe', 0x3a7bd5); await bild('gt_blau', X, Z, 6, 0.5)
await tu('farbe', 0xe5ac39)
console.log('Fahrt', J(await tu('fahr', 40)), J(await tu('stand')))
console.log('JS-Fehler', jsFehler.length, jsFehler.slice(0, 3))
await browser.close(); aufraeumen(TMP)
