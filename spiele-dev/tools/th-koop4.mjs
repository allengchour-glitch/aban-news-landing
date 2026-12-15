/* th-koop4.mjs — Koop mit VIER Spielern pruefen (ein Host, drei Gaeste, echte DataChannels).
 *
 *   node spiele-dev/tools/th-koop4.mjs [datei.html]
 *
 * Laeuft wie th-duell ueber `?mp=local` (rohes WebRTC, Signalisierung ueber
 * BroadcastChannel): vier Seiten in einem Browser. Geprueft wird die Kette
 * Verbindungsschicht (MP.mehrHost / MP.joinMehr) -> Plaetze -> Figuren -> Weiterreichen.
 *
 *   1  drei Gaeste treten bei und bekommen die Plaetze 1, 2, 3
 *   2  ein fuenfter Spieler wird mit "voll" abgewiesen
 *   3  nach dem Start laufen alle vier, jede Seite kennt vier Figuren
 *   4  Gast auf Platz 3 steuert: der Host bewegt Figur 3, Gast 1 sieht es
 *   5  Chat von Gast 2 kommt bei allen anderen genau einmal an
 *   6  Geld von Gast 1 stimmt danach auf allen vier Seiten
 *   7  Gast 2 geht: Platz wird geparkt und wieder frei, ein Neuer bekommt Platz 2
 *
 * ⚠️ Vier 3D-Szenen im Software-Renderer sind langsam (deutlich unter einem Bild je
 * Sekunde und Seite). Gewartet wird darum immer auf einen ZUSTAND, nie auf eine Uhr.
 * Antwortzeiten misst dieses Werkzeug nicht.
 */
import { chromium } from 'playwright'
import { spawn, execSync } from 'node:child_process'
import { mitSonden, aufraeumen, REPO, CHROMIUM } from './th-lib.mjs'

const datei = process.argv[2] || 'traumhaus.html'
const tmp = '_koop4_tmp.html'
const KPORT = 8914

function server() {
  try {
    const c = execSync(`curl -s -o /dev/null -m 2 -w '%{http_code}' http://127.0.0.1:${KPORT}/${datei}`, { encoding: 'utf8' }).trim()
    if (c === '200') return
  } catch (e) {}
  spawn('python3', ['-c',
    `from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler;` +
    `ThreadingHTTPServer(('127.0.0.1',${KPORT}),SimpleHTTPRequestHandler).serve_forever()`],
    { cwd: REPO, detached: true, stdio: 'ignore' }).unref()
  execSync('sleep 1.5')
}

const K4 = `function(was,arg){
  if(was==="steer"){steer.x=arg[0];steer.z=arg[1];return 1;}
  if(was==="chat"){chatAdd(myName,arg);netSend({t:"chat",n:myName,x:arg});return 1;}
  if(was==="geld"){geld+=arg;geldSend();return geld;}
  if(was==="start"){lobbyStarten();return 1;}
  if(was==="km"){return kmStart(arg);}
  if(was==="kmStopp"){kmAbbruch();return 1;}
  if(was==="tp"){var q=sims[arg[0]];q.x=arg[1];q.z=arg[2];q.state="idle";q.path=[];q.target=null;q.mesh.position.set(q.x,0,q.z);return 1;}
  if(was==="kmSetz"){for(var k9 in arg)KM[k9]=arg[k9];return 1;}
  var cm=document.getElementById("chatMsgs");
  return {si:meinSi(),platz:MPs?(MPs.platz||0):-1,host:!!mpHost,st:MPs?MPs.status:"-",run:!!window._running,
          n:sims.length,weg:sims.map(function(s){return s.weg?1:0;}),
          pos:sims.map(function(s){return [+s.x.toFixed(2),+s.z.toFixed(2)];}),
          lobby:LOBBY.spieler.slice(),zahl:spielerZahl(),geld:geld,
          chat:cm?cm.textContent:"",status:(document.getElementById("mpStatus")||{}).textContent||"",
          km:{lohn:KM.lohn||0,an:KM.an,id:KM.id,ph:KM.ph,t:KM.t,hold:KM.hold,runde:KM.runde,beute:KM.beute,serie:KM.serie,
              z:KM.z.map(function(q){return [q.x,q.z,q.ok?1:0,q.art||""];}),
              hud:(document.getElementById("kmHud")||{}).textContent||"",sicht:KM.mesh.filter(function(m){return m.visible;}).length},
          wanted:wanted,hint:(document.getElementById("hint")||{}).textContent||"",
          gaeste:(MPs&&MPs.gaeste)?MPs.gaeste():null};}`
mitSonden(datei, { k4: K4 }, tmp)
server()

const browser = await chromium.launch({ executablePath: CHROMIUM,
  args: ['--disable-features=WebRtcHideLocalIpsWithMdns', '--disable-background-timer-throttling',
         '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding'] })
const ctx = await browser.newContext({ viewport: { width: 320, height: 200 }, screen: { width: 1280, height: 900 } })
ctx.setDefaultTimeout(240000)
process.on('exit', () => aufraeumen(tmp))
await ctx.route('**/*.glb', (r) => r.abort())
const url = `http://127.0.0.1:${KPORT}/${tmp}?mp=local`
const fehler = []
const seiten = []
const seite = async (tag) => {
  const p = await ctx.newPage()
  p._tag = tag
  p.on('pageerror', (e) => fehler.push(tag + ': ' + String(e).slice(0, 160)))
  await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 180000 })
  await p.waitForTimeout(2000)
  await p.evaluate(() => { const d = document.getElementById('koopAuswahl'); if (d) d.open = true })
  await p.waitForSelector('#mpName', { state: 'visible' })
  seiten.push(p)
  return p
}
const lies = (p) => p.evaluate(() => { try { return window.__th.k4() } catch (e) { return { fehler: String(e) } } })
const tu = (p, was, arg) => p.evaluate(([w, a]) => window.__th.k4(w, a), [was, arg])
const wach = () => Promise.all(seiten.filter((p) => !p.isClosed()).map((p) => p.evaluate(() => 1).catch(() => 0)))
/* Auf einen Zustand warten; alle Seiten bleiben dabei wach. */
async function bis(p, test, runden = 150, label = '') {
  let z = null
  for (let i = 0; i < runden; i++) {
    z = await lies(p)
    try { if (test(z)) return z } catch (e) {}
    await p.waitForTimeout(700); await wach()
  }
  return null
}

let ok = 0, rot = 0
const pruef = (name, gut, info = '') => { if (gut) { ok++; console.log('  OK   ' + name) } else { rot++; console.log('  ROT  ' + name + (info ? '  -> ' + info : '')) } }

const host = await seite('Host')
await host.fill('#mpName', 'Hanna')
await host.click('#hostBtn')
await host.waitForFunction(() => (document.getElementById('mpCodeShow') || {}).textContent, null, { timeout: 60000 })
const code = (await host.textContent('#mpCodeShow')).trim()
console.log('Raum ' + code)

async function rein(name) {
  const p = await seite(name)
  await p.fill('#mpName', name)
  await p.fill('#mpCode', code)
  await p.click('#joinBtn')
  return p
}

console.log('\n1  Beitritt und Plaetze')
const gaeste = []
for (const [i, name] of ['Gabi', 'Goran', 'Greta'].entries()) {
  const p = await rein(name)
  const z = await bis(p, (s) => s.st === 'connected' && s.platz > 0 && s.lobby.filter(Boolean).length === i + 2)
  pruef(`${name} ist verbunden und sitzt auf Platz ${i + 1}`, !!z && z.platz === i + 1 && z.si === i + 1, JSON.stringify(z || await lies(p)))
  gaeste.push(p)
}
const [g1, g2, g3] = gaeste
let h = await bis(host, (s) => s.zahl === 4)
pruef('Host zaehlt vier Spieler in der Lobby', !!h && h.lobby.join(',') === 'Hanna,Gabi,Goran,Greta', JSON.stringify(h || await lies(host)))
const l1 = await bis(g1, (s) => s.lobby.filter(Boolean).length === 4)
pruef('Gast 1 sieht alle vier Namen', !!l1, JSON.stringify(await lies(g1)))

console.log('\n2  Fuenfter Spieler')
const zuviel = await rein('Fuenf')
const v = await bis(zuviel, (s) => s.st === 'closed' || /voll/i.test(s.status), 80)
pruef('wird abgewiesen, Meldung nennt "voll"', !!v && /voll/i.test(v.status), JSON.stringify(v || await lies(zuviel)))
await zuviel.close()
h = await lies(host)
pruef('Lobby bleibt bei vier', h.zahl === 4 && h.gaeste && h.gaeste.join(',') === '1,2,3', JSON.stringify(h))

console.log('\n3  Start')
await tu(host, 'start')
for (const p of [host, g1, g2, g3]) {
  const z = await bis(p, (s) => s.run && s.n === 4 && s.weg.join('') === '0000', 220)
  pruef(`${p._tag}: Spiel laeuft, vier Figuren, keine geparkt`, !!z, JSON.stringify(await lies(p)))
}

console.log('\n4  Gast auf Platz 3 steuert')
const vorAlle = (await lies(host)).pos, vor = vorAlle[3]
await tu(g3, 'steer', [0.9, 0])
const hb = await bis(host, (s) => Math.hypot(s.pos[3][0] - vor[0], s.pos[3][1] - vor[1]) > 0.5, 200)
pruef('Host bewegt Figur 3', !!hb, 'vorher ' + JSON.stringify(vor) + ' jetzt ' + JSON.stringify((await lies(host)).pos[3]))
const g1b = await bis(g1, (s) => Math.hypot(s.pos[3][0] - vor[0], s.pos[3][1] - vor[1]) > 0.5, 200)
pruef('Gast 1 sieht Figur 3 am neuen Ort', !!g1b, JSON.stringify((await lies(g1)).pos[3]))
await tu(g3, 'steer', [0, 0])
const fremd = (await lies(host)).pos
pruef('Figur 2 ist dabei stehen geblieben (die Steuerung trifft nur die eigene Figur)',
  Math.hypot(fremd[2][0] - vorAlle[2][0], fremd[2][1] - vorAlle[2][1]) < 0.05, JSON.stringify([vorAlle[2], fremd[2]]))

console.log('\n5  Chat wird weitergereicht')
const wort = 'Kuckuck' + Date.now() % 1000
await tu(g2, 'chat', wort)
for (const p of [host, g1, g3]) {
  const z = await bis(p, (s) => s.chat.includes(wort), 120)
  const n = z ? z.chat.split(wort).length - 1 : 0
  pruef(`${p._tag} liest die Nachricht genau einmal`, n === 1, 'gezaehlt ' + n)
}
await g2.waitForTimeout(1500); await wach()
pruef('beim Absender steht sie nicht doppelt', (await lies(g2)).chat.split(wort).length - 1 === 1)

console.log('\n6  Geld')
await tu(g1, 'geld', 77)
await g1.waitForTimeout(2500); await wach()
for (const p of [g1, g2, g3]) pruef(`${p._tag}: Kontostand wie beim Host`, await gleichGeld(p), JSON.stringify([(await lies(p)).geld, (await lies(host)).geld]))

console.log('\n8  Koop-Einsaetze zu viert')
const alle4 = [host, g1, g2, g3]
const okZahl = (z) => z.km.z.filter((q) => q[2]).length
/* ⚠️ Geld nie als absolute Zahl pruefen: nebenbei sammeln die Figuren Muenzen ein (gemessen: +34, +100 mitten
   im Lauf). Geprueft wird der vom Einsatz GEBUCHTE Lohn (KM.lohn) und dass Gast und Host denselben Kontostand zeigen. */
async function gleichGeld(p) { for (let i = 0; i < 60; i++) { const [a, b] = await Promise.all([lies(host), lies(p)]); if (a.geld === b.geld) return true; await p.waitForTimeout(700); await wach() } return false }
/* a) Sammelrausch: ein GAST stoesst an, der Host rechnet */
await tu(g1, 'km', 'sammeln')
let k = await bis(host, (z) => z.km.an && z.km.id === 'sammeln', 100)
pruef('Anfrage eines Gasts startet den Einsatz beim Host, 13 Kisten fuer vier Spieler', !!k && k.km.z.length === 13, JSON.stringify(k ? k.km : (await lies(host)).km))
for (const p of [g1, g3]) { const z = await bis(p, (y) => y.km.an && y.km.z.length === 13 && y.km.sicht === 13, 100); pruef(`${p._tag} sieht 13 Ziele in der Welt`, !!z, JSON.stringify((await lies(p)).km).slice(0, 200)) }
const geldVor = (await lies(host)).geld
await tu(host, 'tp', [3, k.km.z[0][0], k.km.z[0][1]])
let z1 = await bis(host, (z) => okZahl(z) === 1, 100)
pruef('Figur 3 auf Kiste 1: genau eine Kiste zaehlt', !!z1, JSON.stringify((await lies(host)).km.z.map((q) => q[2])))
pruef('Gast 2 sieht 1 von 13', !!(await bis(g2, (z) => okZahl(z) === 1 && /1 \/ 13/.test(z.km.hud), 100)), (await lies(g2)).km.hud)
for (let i = 1; i < 13; i++) { await tu(host, 'tp', [2, k.km.z[i][0], k.km.z[i][1]]); await bis(host, (z) => !z.km.an || okZahl(z) >= i + 1, 60) }
const fertig = await bis(host, (z) => !z.km.an, 100)
pruef('alle Kisten: Einsatz endet, Lohn 13 x 110 $', !!fertig && fertig.km.lohn === 1430 && fertig.geld >= geldVor + 1430, 'Lohn ' + (await lies(host)).km.lohn)
for (const p of [g1, g2, g3]) pruef(`${p._tag}: Einsatz aus, Ziele weg, Geld wie beim Host`, !!(await bis(p, (z) => !z.km.an && z.km.sicht === 0, 100)) && await gleichGeld(p), JSON.stringify([(await lies(p)).geld, (await lies(host)).geld]))

/* b) Auf Position: erst wenn ALLE stehen */
await tu(host, 'km', 'platten')
k = await bis(host, (z) => z.km.an && z.km.id === 'platten', 60)
pruef('vier Platten fuer vier Spieler', !!k && k.km.z.length === 4, JSON.stringify(k && k.km.z))
for (let i = 0; i < 3; i++) await tu(host, 'tp', [i, k.km.z[i][0], k.km.z[i][1]])
await tu(host, 'tp', [3, k.km.z[0][0] + 0.4, k.km.z[0][1]])   /* zwei Spieler auf DERSELBEN Platte */
let teil = await bis(host, (z) => okZahl(z) === 3, 60)
pruef('drei besetzt, der vierte auf einer fremden Platte zaehlt nicht doppelt', !!teil && teil.km.hold === 0 && teil.km.runde === 1, JSON.stringify(teil ? [teil.km.hold, teil.km.z.map((q) => q[2])] : (await lies(host)).km))
await tu(host, 'tp', [3, k.km.z[3][0], k.km.z[3][1]])
pruef('alle vier: die Haltezeit laeuft', !!(await bis(host, (z) => okZahl(z) === 4 && z.km.hold > 0, 80)), JSON.stringify((await lies(host)).km))
await tu(host, 'kmSetz', { hold: 2.49 })
const r2 = await bis(host, (z) => z.km.runde === 2, 80)
pruef('Runde 2 mit neuen Platten', !!r2 && r2.km.z.length === 4 && Math.hypot(r2.km.z[0][0] - k.km.z[0][0], r2.km.z[0][1] - k.km.z[0][1]) > 0.5, JSON.stringify(r2 && r2.km.z))
const gp = (await lies(host)).geld
await tu(host, 'kmSetz', { t: 0.01 })
const aus = await bis(host, (z) => !z.km.an, 80)
pruef('Zeit um in Runde 2: Teil-Lohn 120 $, Serie zurueck auf 0', !!aus && aus.km.lohn === 120 && aus.geld >= gp + 120 && aus.km.serie === 0, JSON.stringify(aus && [aus.km.lohn, aus.geld - gp, aus.km.serie]))

/* c) Ladenueberfall */
await tu(host, 'km', 'ueberfall')
k = await bis(host, (z) => z.km.an && z.km.id === 'ueberfall', 60)
pruef('Kasse und drei Wachposten', !!k && k.km.z.length === 4 && k.km.z[0][3] === 'k' && k.km.z.slice(1).every((q) => q[3] === 'w'), JSON.stringify(k && k.km.z))
if (k) {
  for (let i = 0; i < 4; i++) await tu(host, 'tp', [i, k.km.z[i][0], k.km.z[i][1]])
  await bis(host, (z) => z.km.hold > 0, 80)
  await tu(host, 'kmSetz', { hold: 7.99 })
  const ph2 = await bis(host, (z) => z.km.ph === 2, 80)
  pruef('nach 8 s: Flucht, Beute steht fest, Fahndung beim Host', !!ph2 && ph2.km.beute > 0 && ph2.wanted >= 2 && ph2.km.z.length === 1 && ph2.km.z[0][3] === 'f', JSON.stringify(ph2 && [ph2.km.beute, ph2.wanted, ph2.km.z]))
  const gph = await bis(g3, (z) => z.km.ph === 2 && z.wanted >= 2 && /Flucht/.test(z.km.hud), 80)
  pruef('Gast 3 sieht Fluchtpunkt und Fahndung', !!gph, JSON.stringify((await lies(g3)).km.hud))
  const gu = (await lies(host)).geld, fz = ph2.km.z[0]
  for (let i = 0; i < 3; i++) await tu(host, 'tp', [i, fz[0] + i, fz[1]])
  await host.waitForTimeout(2500); await wach()
  pruef('drei am Fluchtpunkt reichen nicht', (await lies(host)).km.an === true)
  await tu(host, 'tp', [3, fz[0], fz[1] + 1])
  const ende = await bis(host, (z) => !z.km.an, 80)
  pruef('alle vier da: Beute ausgezahlt, Fahndung aufgehoben', !!ende && ende.km.lohn === ph2.km.beute && ende.geld >= gu + ph2.km.beute && ende.wanted === 0, JSON.stringify(ende && [ende.km.lohn, ph2.km.beute, ende.wanted]))
  pruef('Gast 1: gleiches Geld, Fahndung 0', !!(await bis(g1, (z) => z.wanted === 0 && !z.km.an, 80)) && await gleichGeld(g1), JSON.stringify([(await lies(g1)).geld, (await lies(g1)).wanted]))
}

/* d) Staffellauf: niemand zweimal hintereinander */
await tu(host, 'km', 'staffel')
k = await bis(host, (z) => z.km.an && z.km.id === 'staffel', 60)
pruef('Staffel hat mindestens drei Punkte', !!k && k.km.z.length >= 3, JSON.stringify(k && k.km.z.length))
if (k) {
  await tu(host, 'tp', [1, k.km.z[0][0], k.km.z[0][1]])
  pruef('Figur 1 nimmt Punkt 1', !!(await bis(host, (z) => okZahl(z) === 1, 60)))
  await tu(host, 'tp', [1, k.km.z[1][0], k.km.z[1][1]])
  await host.waitForTimeout(3000); await wach()
  pruef('dieselbe Figur bekommt Punkt 2 NICHT', okZahl(await lies(host)) === 1, JSON.stringify((await lies(host)).km.z.map((q) => q[2])))
  await tu(host, 'tp', [2, k.km.z[1][0], k.km.z[1][1]])
  pruef('eine andere Figur schon', !!(await bis(host, (z) => okZahl(z) === 2, 60)))
  await tu(g2, 'kmStopp')
  pruef('Abbruch durch einen Gast beendet den Einsatz bei allen', !!(await bis(host, (z) => !z.km.an, 60)) && !!(await bis(g3, (z) => !z.km.an, 60)))
}

console.log('\n7  Gast 2 geht, ein Neuer rueckt nach')
await g2.close()
const hw = await bis(host, (s) => s.zahl === 3 && s.weg[2] === 1, 200)
pruef('Host parkt Figur 2, Lobby hat drei', !!hw, JSON.stringify(await lies(host)))
const gw = await bis(g1, (s) => s.weg[2] === 1 && s.lobby.filter(Boolean).length === 3, 150)
pruef('Gast 1 sieht Figur 2 geparkt', !!gw, JSON.stringify(await lies(g1)))
let neu = null, nz = null
for (let v2 = 0; v2 < 3 && !nz; v2++) {
  if (neu) await neu.close()
  await host.waitForTimeout(4000); await wach()
  neu = await rein('Nina')
  nz = await bis(neu, (s) => s.st === 'connected' && s.platz === 2 && s.run, 120)
}
pruef('Nina bekommt Platz 2 und ist gleich im laufenden Spiel', !!nz, JSON.stringify(neu ? await lies(neu) : null))
const hn = await bis(host, (s) => s.zahl === 4 && s.weg[2] === 0 && s.lobby[2] === 'Nina', 120)
pruef('Host fuehrt Nina auf Platz 2, Figur wieder da', !!hn, JSON.stringify(await lies(host)))

pruef('keine JavaScript-Fehler', fehler.length === 0, fehler.slice(0, 4).join(' | '))
console.log(`\n${ok} gruen, ${rot} rot`)
await browser.close()
aufraeumen(tmp)
process.exit(rot ? 1 : 0)
