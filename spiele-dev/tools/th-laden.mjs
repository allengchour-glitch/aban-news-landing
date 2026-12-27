/* th-laden.mjs — der Laden: begehbar durch die Tuer, dicht an den Waenden, Sortiment kaufbar.
 *
 *   node spiele-dev/tools/th-laden.mjs [datei.html]
 *
 * Auslöser: Einkaufsknopf, Kartenmarke und Tagesauftrag zeigten auf (-24|74). Dort steht seit
 * Runde 102 das Wirtshaus; der Laden steht auf (-18,65|78,95). Geprueft wird mit der echten
 * Laufphysik (`steerMove`), nicht am Quelltext:
 *   1  von der Tuer (Ostseite) erreicht man die Kasse
 *   2  von Norden, Sueden und Westen kommt man NICHT hinein (Wand haelt)
 *   3  der Knopf erscheint im Laden und nicht mehr am alten Ort
 *   4  das Menue hat vier Waren; Kaufen bucht Geld, Vorrat und Wirkung
 *   5  ohne Geld wird nichts gebucht
 *   6  der Koop-Einsatz «Ladenüberfall» erkennt den Laden als Innenraum
 */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
const datei = process.argv[2] || 'traumhaus.html', TMP = '_laden_tmp.html'
const SONDE = `function(was,arg){
  var s=sims[0];
  if(was==="geh"){camA=0;s.x=arg[0];s.z=arg[1];s.state="steer";var n=0;
    for(;n<500;n++){var dx=arg[2]-s.x,dz=arg[3]-s.z,d=Math.hypot(dx,dz);if(d<0.35)break;steerMove(s,{x:dx/d,z:dz/d},0.05,false);}
    return {x:+s.x.toFixed(2),z:+s.z.toFixed(2),rest:+Math.hypot(arg[2]-s.x,arg[3]-s.z).toFixed(2),schritte:n};}
  if(was==="tp"){s.x=arg[0];s.z=arg[1];s.state="idle";s.path=[];s.mesh.position.set(s.x,0,s.z);followSim=s;return 1;}
  if(was==="geld"){geld=arg;geldLast=arg;return geld;}
  if(was==="kauf"){var gv=geld,lv=liebe,r=kaufen(arg,0);return {ok:r,kostet:gv-geld,liebe:liebe-lv,liebeVor:lv};}
  if(was==="gesperrt"){geld=arg;geldLast=arg;var m9=document.getElementById("ladenMenue");if(m9)m9.remove();ladenMenue();
    var o={};document.querySelectorAll("#ladenMenue button[data-ware]").forEach(function(b){o[b.dataset.ware]=b.disabled;});return o;}
  if(was==="laden"){var L=kmLaden({x:arg[0],z:arg[1]});return {name:L.name,innen:!!L.innen};}
  return {L:LADEN,geld:geld,inv:stats.inv||{},liebe:liebe,eink:stats.einkaeufe|0,
          knopf:getComputedStyle(document.getElementById("shopBtn")).display,
          menue:document.querySelectorAll("#ladenMenue button[data-ware]").length,
          kasseWand:inSolid(LADEN.kasseX,LADEN.kasseZ),kasseBau:imBau(LADEN.kasseX,LADEN.kasseZ),
          poi:WORLD_POIS.filter(function(P){return P[3]==="Laden";}).map(function(P){return [P[0],P[1]];}),
          hint:(document.getElementById("hint")||{}).textContent||""};}`
mitSonden(datei, { laden: SONDE }, TMP)
const { browser, page, jsFehler } = await spielOeffnen(TMP, { warten: 45000, viewport: { width: 480, height: 300 }, screen: { width: 1280, height: 900 } })
const tu = (w, a) => page.evaluate(([w, a]) => window.__th.laden(w, a), [w, a])
let ok = 0, rot = 0
const pruef = (n, g, i = '') => { if (g) { ok++; console.log('  OK   ' + n) } else { rot++; console.log('  ROT  ' + n + (i ? '  -> ' + i : '')) } }
for (let i = 0; i < 40; i++) { const da = await page.evaluate(() => !!(window.__th && window.__th.laden)); if (da) break; await page.waitForTimeout(3000) }
const z0 = await tu()
const L = z0.L
pruef('Kartenmarke «Laden» liegt auf dem Laden', z0.poi.length === 1 && Math.abs(z0.poi[0][0] - L.x) < 0.1 && Math.abs(z0.poi[0][1] - L.z) < 0.1, JSON.stringify(z0.poi))
pruef('die Kasse steht im Haus und nicht in einer Wand', z0.kasseBau === true && z0.kasseWand === false, JSON.stringify([z0.kasseBau, z0.kasseWand]))
const tuer = await tu('geh', [L.tuerX + 0.4, L.tuerZ, L.kasseX, L.kasseZ])   /* Gasse vor der Tuer: 3,2 m bis zum Nachbarhaus */
pruef('1  durch die Tuer bis zur Kasse', tuer.rest < 0.4, JSON.stringify(tuer))
for (const [name, von] of [['Norden', [L.x, L.z + L.hd + 5]], ['Sueden', [L.x, L.z - L.hd - 5]], ['Westen', [L.x - L.hw - 6, L.z]]]) {
  const w = await tu('geh', [von[0], von[1], L.kasseX, L.kasseZ])
  pruef(`2  von ${name} haelt die Wand`, w.rest > 1.5, JSON.stringify(w))
}
await tu('tp', [L.kasseX, L.kasseZ]); await page.waitForTimeout(3500)
pruef('3  Knopf sichtbar im Laden', (await tu()).knopf === 'block', (await tu()).knopf)
await tu('tp', [-24, 74]); await page.waitForTimeout(3500)
pruef('3  am alten Ort (Wirtshaus) kein Knopf mehr', (await tu()).knopf === 'none', (await tu()).knopf)
await tu('tp', [L.kasseX, L.kasseZ]); await page.waitForTimeout(3500)
await page.evaluate(() => document.getElementById('shopBtn').click())
pruef('4  Menue zeigt fuenf Waren', (await tu()).menue === 5, String((await tu()).menue))
await tu('geld', 1000)
const v = await tu()
await page.evaluate(() => document.querySelector('#ladenMenue button[data-ware="dietrich"]').click())
let n = await tu()
pruef('4  Dietrich: 250 $ weg, Vorrat 1, Einkauf gezaehlt', n.geld === 750 && n.inv.dietrich === 1 && n.eink === v.eink + 1, JSON.stringify([n.geld, n.inv, n.eink]))
pruef('4  das Menue zeigt den neuen Vorrat', await page.evaluate(() => /Vorrat 1/.test(document.querySelector('#ladenMenue button[data-ware="dietrich"]').textContent)))
const bl = await tu('kauf', 'blumen')
pruef('4  Blumen: 120 $ weg, Liebe steigt (oder steht schon auf 100)', bl.ok === true && bl.kostet === 120 && (bl.liebe > 0 || bl.liebeVor >= 100), JSON.stringify(bl))
await tu('geld', 100)
const arm = await tu('kauf', 'maske'); n = await tu()
pruef('5  ohne Geld: kein Kauf, kein Vorrat, nichts abgebucht', arm.ok === false && arm.kostet === 0 && !n.inv.maske, JSON.stringify([arm, n.inv]))
const sp = await tu('gesperrt', 100)   /* Geld setzen und Menue neu zeichnen in EINEM Schritt: dazwischen darf kein Lohn eingehen */
pruef('5  mit 100 $: Snacks und Kanister frei, Blumen, Dietrich und Maske gesperrt', sp.snack === false && sp.kanister === false && sp.blumen === true && sp.dietrich === true && sp.maske === true, JSON.stringify(sp))
const nah = await tu('laden', [L.x + 10, L.z]), fern = await tu('laden', [600, 100])
pruef('6  Ueberfall nahe am Laden: Kasse im Innenraum', nah.innen === true, JSON.stringify(nah))
pruef('6  weit weg: kein Innenraum, Ersatzort', fern.innen === false, JSON.stringify(fern))
pruef('keine JavaScript-Fehler', jsFehler.length === 0, jsFehler.slice(0, 3).join(' | '))
console.log(`\n${ok} gruen, ${rot} rot`)
await browser.close(); aufraeumen(TMP); process.exit(rot ? 1 : 0)
