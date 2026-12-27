/* Schaerfe-Probe: mit welcher Pixelratio zeichnet das Spiel, und wie sieht dasselbe Bild
   bei geregelter und bei voller Aufloesung aus? Aufruf: node th-schaerfe.mjs [ordner] */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const TMP = '_schaerfe_tmp.html', OUT = process.argv[2] || '/mnt/project-files/schaerfe/'
const SONDE = `function(was,arg){
  if(was==="stand"){var s=new THREE.Vector2();renderer.getDrawingBufferSize(s);
    return {dpr:devicePixelRatio,pixel:+renderer.getPixelRatio().toFixed(3),stufen:_rrStufen.map(function(v){return +v.toFixed(3);}),idx:_rrIdx,boden:_rrBoden,max:_rrMax,
      puffer:[s.x,s.y],fenster:[innerWidth,innerHeight],mobil:_mobil,mitMs:Math.round(_rrMit*1000)};}
  if(was==="fest"){_rrStufen=[arg];_rrIdx=0;renderer.setPixelRatio(arg);renderer.setSize(W,H);return 1;}
  return 0;}`
mitSonden('traumhaus.html', { sch: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 70000, viewport: { width: 900, height: 560 }, screen: { width: 1280, height: 900 } })
const tu = (w, a) => page.evaluate(([w, a]) => window.__th.sch(w, a), [w, a])
const bild = async (name, x, z, r, n) => { await page.evaluate((v) => window.__CAM(v[0], v[1], v[2], v[3]), [x, z, r, n]); await page.waitForTimeout(5000); await page.screenshot({ path: OUT + name + '.png', timeout: 90000 }) }
console.log('geregelt', JSON.stringify(await tu('stand')))
await bild('a_geregelt_auto', 758, 322, 6, 0.3)
await bild('a_geregelt_stadt', -20, 80, 30, 0.6)
if (process.argv[3] === 'fest') await tu('fest', 2)
await page.waitForTimeout(3000)
console.log('fest 2', JSON.stringify(await tu('stand')))
await bild('b_voll_auto', 758, 322, 6, 0.3)
await bild('b_voll_stadt', -20, 80, 30, 0.6)
console.log('JS-Fehler', jsFehler.length, jsFehler.slice(0, 3))
await browser.close(); aufraeumen(TMP)
