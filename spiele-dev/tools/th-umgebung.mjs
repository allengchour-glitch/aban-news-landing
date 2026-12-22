/* th-umgebung.mjs — Vorher/Nachher-Bilder der UMGEBUNG auf dem Startgrundstueck.
 *
 * Wetter und Uhrzeit werden festgesetzt (Sonne, 10:30), der Zufall ist geseedet,
 * damit zwei Laeufe vergleichbar sind. Kamera des Spiels, Handy-Querformat.
 * Dazu die Zeichenaufrufe und Dreiecke je Bild (uebertragbar aufs Handy, fps nicht).
 *
 * Aufruf:  node spiele-dev/tools/th-umgebung.mjs [zielordner]
 */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
import fs from 'fs'
const ZIEL = process.argv[2] || 'spiele-dev/screenshots/umgebung'
fs.mkdirSync(ZIEL, { recursive: true })
const TMP = 'spiele-dev/tools/_umgebung_probe.html'
mitSonden('traumhaus.html', {
  um: `function(was,a){
    if(was==="fest"){setWetter("sonne");uhrzeit=630;return wetter;}
    if(was==="ort"){sims[0].x=a[0];sims[0].z=a[1];sims[0].state="idle";camTx=a[0];camTz=a[1];updCam();return true;}
    if(was==="blick"){camRT=a[0];camR=a[0];camB=a[1];if(a[2]!==undefined)camA=a[2];updCam();return true;}
    if(was==="last"){var r=renderer.info;return {aufrufe:r.render.calls,dreiecke:r.render.triangles};}
    return null;}`
}, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 40000, screen:{width:412,height:915}, viewport:{width:844,height:390} })
const P=(...a)=>page.evaluate((x)=>window.__th.um(...x),a)
const foto=async(n)=>{await page.waitForTimeout(3500);await page.screenshot({path:`${ZIEL}/${n}.png`});console.log('  📷 '+n, JSON.stringify(await P('last')))}
console.log('  Wetter: '+await P('fest'))
await P('ort',[0,0]);   await P('blick',[30,0.78]); await foto('1-mitte')
await P('ort',[-40,20]);await P('blick',[14,0.5]);  await foto('2-wiese-flach')
await P('ort',[50,-30]);await P('blick',[9,0.36]);  await foto('3-rand-augenhoehe')
await P('ort',[0,0]);   await P('blick',[120,0.78]);await foto('4-uebersicht')
console.log('  JS-Fehler: '+jsFehler.length+(jsFehler.length?' — '+jsFehler.join(' | '):''))
await browser.close(); aufraeumen(TMP)
