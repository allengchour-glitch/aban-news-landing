#!/usr/bin/env node
/* th-karte.mjs — Lageplan: die Welt senkrecht von oben, ohne Perspektive.
 *
 *   node spiele-dev/tools/th-karte.mjs <x> <z> <halbe Breite in m> [ziel.png] [datei.html]
 *
 * WOZU. th-blick zeigt einen Ort schraeg und um 45 Grad gedreht; fuer "steht die Haeuserreihe an der Strasse,
 * wo ist Leere, wie liegen die Viertel zueinander" braucht es einen Plan: Norden (−z) oben, Osten (+x) rechts,
 * 1 Bildpunkt = feste Strecke. Nebel aus, die Figur steht in der Bildmitte (die Sichtbarkeitsstufe haengt an ihr).
 * Bei grosser Breite blendet die Stufe ferne Kleinteile aus: der Plan zeigt dann Gebaeude und Strassen, nicht Baenke.
 */
import { spielOeffnen, aufraeumen, mitSonden } from './th-lib.mjs'
import { writeFileSync } from 'node:fs'
const [x, z, h, out, datei] = process.argv.slice(2)
if (x === undefined) { console.log('Aufruf: th-karte.mjs <x> <z> <halbe Breite> [ziel.png] [datei.html]'); process.exit(1) }
const ziel = out || '/tmp/th-karte.png', TMP = '_karte_tmp.html'
mitSonden(datei || 'traumhaus.html', {
  setz: 'function(x,z){var s=sims[meinSi()]||sims[0];s.x=x;s.z=z;return 1;}',
  karte: `function(x,z,h){var W=renderer.domElement.width,H=renderer.domElement.height,a=H/W;
    var c=new THREE.OrthographicCamera(-h,h,h*a,-h*a,1,900);c.position.set(x,400,z);c.up.set(0,0,-1);c.lookAt(x,0,z);c.updateMatrixWorld(true);
    var f=scene.fog;scene.fog=null;renderer.render(scene,c);var u=renderer.domElement.toDataURL("image/png");scene.fog=f;return u;}`,
}, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 34000, viewport: { width: 1000, height: 1000 } })
for (let i = 0; i < 60; i++) { const o = await page.evaluate(() => window._ladeOffen | 0); if (o === 0) break; await page.waitForTimeout(2000) }
await page.evaluate((v) => window.__th.setz(v[0], v[1]), [+x, +z])
await page.waitForTimeout(6000)
const url = await page.evaluate((v) => window.__th.karte(v[0], v[1], v[2]), [+x, +z, +(h || 100)])
writeFileSync(ziel, Buffer.from(url.split(',')[1], 'base64'))
await browser.close(); aufraeumen(TMP)
console.log(`${ziel}  (Mitte ${x}|${z}, ${2 * (h || 100)} m breit, Norden oben) · JS-Fehler: ${jsFehler.length}`)
