/* Licht-Probe: dieselben Blicke bei Tag, Daemmerung und Nacht.
   Aufruf: node th-lichtbild.mjs [ordner] [vorsilbe] */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const TMP = '_licht_tmp.html', OUT = process.argv[2] || '/mnt/project-files/licht/', VS = process.argv[3] || 'alt'
const SONDE = `function(was){
  if(typeof was==="number"){sun.shadow.normalBias=was;return sun.shadow.normalBias;}
  if(was==="sonne"){setWetter("sonne");return wetter;}
  if(was==="halt"){for(var i=0;i<verkehr.length;i++)verkehr[i].speed=1e-9;return verkehr.length;}
  if(was==="stand"){return {uhr:uhrzeit,exp:+renderer.toneMappingExposure.toFixed(3),sonne:+sun.intensity.toFixed(3),hemi:+hemi.intensity.toFixed(3),wetter:wetter,
    calls:renderer.info.render.calls,dreiecke:renderer.info.render.triangles};}
  return 0;}`
mitSonden('traumhaus.html', { li: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 70000, viewport: { width: 900, height: 560 }, screen: { width: 1280, height: 900 } })
const tu = (w) => page.evaluate((w) => window.__th.li(w), w)
await tu("halt")
/* Versuch: NB=0.05 setzt sun.shadow.normalBias, NUR=tag macht nur die Tagbilder */
if (process.env.NB) console.log('normalBias', await tu(Number(process.env.NB)))
const BLICKE = [['kreuzung', -20, 80, 30, 0.6], ['strasse', -67, 39, 14, 0.25], ['auto', 758, 322, 7, 0.3]]
for (const [zn, u] of [['tag', 13], ['abend', 19.3], ['nacht', 23]].filter((e) => !process.env.NUR || e[0] === process.env.NUR)) {
  await page.evaluate((u) => window.__ZEIT(u * 60), u); await page.waitForTimeout(4000)
  for (const [n, x, z, r, ng] of BLICKE) {
    await page.evaluate((v) => { window.__th.li("sonne"); window.__ZEIT(v[4] * 60); window.__CAM(v[0], v[1], v[2], v[3]) }, [x, z, r, ng, u]); await page.waitForTimeout(4500)
    await page.screenshot({ path: OUT + VS + '_' + zn + '_' + n + '.png', timeout: 90000 })
    console.log(zn, n, JSON.stringify(await tu('stand')))
  }
}
console.log('JS-Fehler', jsFehler.length, jsFehler.slice(0, 3))
await browser.close(); aufraeumen(TMP)
