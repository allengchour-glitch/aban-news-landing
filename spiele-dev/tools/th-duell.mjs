/* th-duell.mjs — Duell-Rennen WIRKLICH zu zweit pruefen (Host + Gast ueber echte DataChannels).
 *
 *   node spiele-dev/tools/th-duell.mjs [datei.html]
 *
 * WARUM: Koop-Aenderungen wurden bisher am Quelltext beurteilt. Das Spiel bringt
 * aber eine echte zweite Engine mit (`?mp=local`, rohes WebRTC ueber
 * BroadcastChannel) — damit laufen Host und Gast als ZWEI Seiten in EINEM
 * Browser ueber echte DataChannels. Geprueft wird die echte Kette
 * Eingabe -> Netz -> Simulation.
 *
 * ⚠️ WAS SICH HIER NICHT MESSEN LAESST: Antwortzeiten. Beide Seiten laufen im
 * Software-Renderer bei rund EINEM Bild pro Sekunde — jede Millisekundenzahl
 * waere die Bildrate, nicht das Netz. Ein `setInterval(50)` in der Seite lief
 * im Versuch genau ein einziges Mal.
 *
 * ⚠️ UND DIE SPIELUHR LAEUFT 20-MAL LANGSAMER ALS DIE WANDUHR. `loop()` rechnet mit
 * `dt = Math.min(0.05, (now-last)/1000)` — bei einem Bild pro Sekunde ruecken also
 * 0,05 Sekunden Spielzeit pro Sekunde Wartezeit vor. Alles, was im Spiel eine Dauer
 * hat, braucht hier das Zwanzigfache: die 12 Sekunden von Coup-Phase 1 sind 240
 * Bilder, gut vier Minuten. Und jede Nachzieh-Bewegung mit `min(1, dt*k)` kriecht:
 * die Sperrgut-Kiste holt mit k=3,5 nur 17,5 % des Abstands PRO SEKUNDE auf.
 * Genau daran sind die ersten Fassungen dieser beiden Pruefungen gescheitert — sie
 * meldeten „kommt nicht an", wo nur zu frueh gemessen wurde. Wer eine Dauer pruefen
 * will, kuerzt sie auf BEIDEN Seiten ab (siehe `coup('uhr')`) oder wartet auf einen
 * Zustand statt auf eine Uhr.
 * WAS SICH MESSEN LAESST: ob die vorhergesagte Figur des Gasts mit der Wahrheit
 * des Hosts zusammenbleibt. Genau das ist das Risiko der Vorhersage.
 *
 * Fallen, die hier schon Zeit gekostet haben (alle behoben, nicht wiederholen):
 *   * `python3 -m http.server` ist EINFAEDIG — die zweite Seite verhungert.
 *   * Zwei volle 3D-Szenen legen den Container lahm -> .glb-Anfragen abweisen.
 *   * Chromium versteckt lokale IPs hinter `.local`-mDNS-Namen -> ICE findet
 *     kein Paar -> `--disable-features=WebRtcHideLocalIpsWithMdns`.
 *   * Der Beitritt ueber Loopback klappt nicht jedes Mal -> bis zu 3 Versuche.
 */
import { chromium } from 'playwright'
import { spawn, execSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { mitSonden, aufraeumen, REPO, CHROMIUM } from './th-lib.mjs'

const datei = (process.argv[2] && process.argv[2] !== '--voll') ? process.argv[2] : 'traumhaus.html'
/* ⚠️ Die Pruefungen fuer die beiden Zwei-Spieler-Auftraege (Sperrgut, Bank-Coup) sind
   OPT-IN: `--voll` oder TH_KOOP_VOLL=1. Grund: sie wurden nach der Entdeckung der
   20-fach langsamen Spieluhr neu geschrieben und hatten in diesem Container noch keinen
   gruenen Lauf — der Beitritt scheitert dort bei Load 4 reihenweise. Ein Werkzeug, dessen
   Pruefungen noch nie durchgelaufen sind, produziert genau die Fehlalarme, die es
   verhindern soll. Wer sie einschaltet, liest bitte erst den Kopfkommentar zur Spieluhr. */
const VOLL = process.argv.includes('--voll') || process.env.TH_KOOP_VOLL === '1'
const tmp = '_duell_tmp.html'
const KPORT = 8901

function koopServer() {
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

const WATCH = `function(){var S=MPs; if(!S) return false;
  if(!S._beobachtet){S._beobachtet=1;S.onStatus(function(st){(window._koopSpur=window._koopSpur||[]).push(st+":"+(S._why||"-"));});}
  return true;}`
const SONDE = `function(){
  return {run:!!window._running, mp:!!MPs, host:!!mpHost, si:meinSi(),
          why:(MPs&&MPs._why)||"", st:MPs?MPs.status:"-"};}`
/* Duell-Sonde: laeuft INNERHALB der IIFE (siehe RUNBOOK-Regel 2). */
const DUELLP = `function(was){
  if(was==="einladen"){buildMode=false;duellEinladen();return 1;}
  if(was==="annehmen"){var b=document.querySelector("#duellKarte button");if(b){b.click();return 1;}return 0;}
  if(was==="ablehnen"){var bs=document.querySelectorAll("#duellKarte button"),n=bs[bs.length-1];if(n){n.click();return 1;}return 0;}
  if(was&&was.indexOf("klasse:")===0){var kb=document.querySelector('#duellKarte button[data-klasse="'+was.slice(7)+'"]');if(kb){kb.click();return 1;}return 0;}
  if(was&&was.indexOf("tempo:")===0){var kl9=klasseNach(was.slice(6));RENNEN.kl=kl9;RENNEN.an=true;RENNEN.start=0;
    var m9=driveCar.mesh;m9.position.set(560,.05,-300);m9.rotation.y=0;carRot=0;steer.x=0;steer.z=-1;carSpeed=0;
    for(var i9=0;i9<20;i9++)autoFahr(.05);var anf=carSpeed;
    for(var j9=0;j9<260;j9++){autoFahr(.05);if(m9.position.z>280){m9.position.z=-300;}}
    var top=carSpeed;steer.z=0;carSpeed=0;RENNEN.an=false;return {anf:+anf.toFixed(2),top:+top.toFixed(2)};}
  if(was&&was.indexOf("wahl:")===0){var w=was.slice(5).split(",");RWAHL.k=+w[0];RWAHL.c=+w[1];return 1;}
  if(was==="countdown0"){RENNEN.start=0;return 1;}
  if(was==="ring"){/* Auto auf den naechsten Ring stellen: zaehlt als Checkpoint */
    var q=RENNEN.ring.position;driveCar.mesh.position.x=q.x;driveCar.mesh.position.z=q.z;return RENNEN.schritte;}
  if(was==="abbruch"){document.getElementById("rennenAbbruch").click();return 1;}
  var g=DUELL.ghost;
  return {an:DUELL.an,rennen:RENNEN.an,fahren:fahren,start:+RENNEN.start.toFixed(2),sc:RENNEN.schritte,t:+RENNEN.t.toFixed(2),
          karte:!!document.getElementById("duellKarte"),
          ghost:!!(g&&g.mesh.visible),ghostX:g?+g.mesh.position.x.toFixed(1):null,gegSc:DUELL.geg?DUELL.geg.sc:null,
          x:+spielerPos().x.toFixed(1),z:+spielerPos().z.toFixed(1),
          titel:(document.getElementById("ergebnisTitel")||{}).textContent||"",
          wert:(document.getElementById("ergebnisWert")||{}).textContent||"",
          text:(document.getElementById("ergebnisText")||{}).textContent||"",
          erg:MINI_ERG.on,hud:(document.getElementById("rennenText")||{}).textContent||"",
          stadt:!!STADT,auto:!!RENNEN.auto,
          kurs:RENNEN.kurs?RENNEN.kurs.id:null,kl:RENNEN.kl?RENNEN.kl.id:null,ringe:RENNEN.kurs?RENNEN.kurs.ringe:0,
          ghostFarbe:g?g._fHex:null,
          autoFarbe:(function(){var h=RENNEN.auto._fHex,n=0;RENNEN.auto.mesh.traverse(function(o){if(o.material&&o.material.color&&o.material.color.getHex()===h)n++;});return {hex:h,echt:n};})(),
          ghostEcht:(function(){if(!g)return 0;var h=g._fHex,n=0;g.mesh.traverse(function(o){if(o.material&&o.material.color&&o.material.color.getHex()===h)n++;});return n;})()};}`
mitSonden(datei, { koop: SONDE, koopWatch: WATCH, duell: DUELLP }, tmp)
koopServer()

const browser = await chromium.launch({ executablePath: CHROMIUM,
  /* ⚠️ HINTERGRUND-DROSSELUNG AUS. Nur EINE Seite kann im Vordergrund sein;
     Chromium haelt in der anderen `requestAnimationFrame` an. Damit stand die
     Spielschleife des Hosts still — er hat die Steuerbefehle des Gasts nie
     ausgefuehrt (gemessen: Gast lief 0,20 m vor, Host bewegte sich gar nicht,
     und der Abstand blieb konstant). Ohne diese drei Schalter misst der Test
     die Drosselung statt das Spiel. */
  args: ['--disable-features=WebRtcHideLocalIpsWithMdns',
         '--disable-background-timer-throttling',
         '--disable-backgrounding-occluded-windows',
         '--disable-renderer-backgrounding'] })
/* ⚠️ KLEINES FENSTER, GROSSER BILDSCHIRM — und beides aus einem gemessenen Grund.
   Der Beitritt scheiterte in diesem Container reihenweise; im Kopfkommentar stand
   dazu "bei Load 4". Diese Last ist aber NICHT die Umgebung, sondern der Test selbst:
   der Container lag vor dem Start bei 0,14 und stieg erst mit den beiden Seiten auf
   ueber 4. Der Software-Renderer zahlt pro Pixel, und 900x560 sind 504 000 Pixel —
   zweimal. Der WebRTC-Handshake braucht auf JEDER Seite Bilder.
   ⚠️ Das allein reichte NICHT: mit 480x300 lagen die Seiten immer noch bei 1,5 bzw.
   2,5 Bildern/s. Die Pixel waren nicht der Engpass, sondern dass im Menue die ganze
   3D-Welt hinter der fast deckenden Overlay-Flaeche neu gezeichnet wurde (behoben in
   traumhaus.html, `_menuTakt`). Beides zusammen macht den Beitritt zuverlaessig.
   `screen` bleibt trotzdem gross: `_mobil` im Spiel prueft `screen`, nicht das
   Fenster. Ohne diesen zweiten Wert schaltete der Test heimlich auf die
   Handy-Bedienung um und haette etwas anderes gemessen als das Spiel am Rechner. */
const ctx = await browser.newContext({ viewport: { width: 480, height: 300 },
                                       screen: { width: 1280, height: 900 } })
ctx.setDefaultTimeout(150000)
await ctx.route('**/*.glb', (r) => r.abort())

const url = `http://127.0.0.1:${KPORT}/${tmp}?mp=local`
const fehler = []
const seite = async (tag) => {
  const p = await ctx.newPage()
  p.on('pageerror', (e) => fehler.push(tag + ': ' + String(e).slice(0, 160)))
  await p.goto(url, { waitUntil: 'domcontentloaded', timeout: 120000 })
  await p.waitForTimeout(2500)
  return p
}
const host = await seite('Host')
const gast = await seite('Gast')
/* Die Koop-Felder liegen im eingeklappten <details id=koopAuswahl> — ohne Aufklappen bleibt #mpName unsichtbar. */
for (const p of [host, gast]) { await p.evaluate(() => { const d = document.getElementById('koopAuswahl'); if (d) d.open = true }); await p.waitForSelector('#mpName', { state: 'visible' }) }

async function raumAuf() {
  await host.fill('#mpName', 'Host')
  await host.click('#hostBtn')
  await host.waitForFunction(() => (document.getElementById('mpCodeShow') || {}).textContent, null, { timeout: 30000 })
  return (await host.textContent('#mpCodeShow')).trim()
}
async function beitreten(code) {
  await gast.fill('#mpName', 'Gast')
  await gast.fill('#mpCode', code)
  await gast.click('#joinBtn')
  /* ⚠️ BEIDE Seiten wach halten, nicht nur den Host. `waitForTimeout` laesst die Seite
     schlafen; der Handshake braucht aber auf JEDER Seite Bilder, und im
     Software-Renderer kommt rund eins pro Sekunde. Mit nur 26 x 600 ms und einem
     einseitigen Ping scheiterte der Beitritt auf einem ausgelasteten Container
     reihenweise (dreimal hintereinander gemessen). 40 Runden mit beidseitigem Ping
     geben dem Aufbau rund die doppelte Zeit. */
  const verbdg = (p) => p.evaluate(() => { try { const k = window.__th.koop(); return !!(k.mp && k.st === 'connected') } catch (e) { return false } })
  for (let i = 0; i < 40; i++) {
    await gast.waitForTimeout(600)
    await Promise.all([host.evaluate(() => 1), gast.evaluate(() => 1)])
    if (await host.evaluate(() => { const b = document.getElementById('mpStartBtn'); return !!(b && b.offsetParent) })) return true
    /* ⚠️ ERSATZSIGNAL. Der Sicht-Test auf den Startknopf ist strenger als noetig: der
       Knopf erscheint erst im naechsten Bild, und bei einem Bild pro Sekunde kann das
       laenger dauern, als die Schleife Geduld hat. Melden beide Seiten `connected`,
       ist die Verbindung da — dann noch anderthalb Sekunden fuer den Knopf. */
    const beide = await Promise.all([verbdg(host), verbdg(gast)])
    if (beide[0] && beide[1]) { await gast.waitForTimeout(1500); return true }
  }
  return false
}

/* Die Bildrate ist in diesem Test keine Nebensache, sondern die Waehrung: alles,
   was ueber das Netz geht, braucht auf beiden Seiten Bilder. Wer sie nicht kennt,
   deutet jede Zeitueberschreitung als Netzfehler. */
const bildrate = async (p, ms = 1500) => p.evaluate((t) => new Promise((res) => {
  let n = 0; const t0 = performance.now()
  ;(function f() { n++
    if (performance.now() - t0 < t) requestAnimationFrame(f)
    else res(+(n / ((performance.now() - t0) / 1000)).toFixed(1)) })()
}), ms)

let code = await raumAuf()
console.log(`Raum-Code: ${code}`)
{
  const [bh, bg] = await Promise.all([bildrate(host), bildrate(gast)])
  const last = readFileSync('/proc/loadavg', 'utf8').split(' ')[0]
  console.log(`Bildrate vor dem Beitritt: Host ${bh}/s · Gast ${bg}/s   (Last ${last})`)
}
let verbunden = await beitreten(code)
/* ⚠️ BEIM WIEDERHOLEN MUSS DER HOST MIT. Ein leichter Neuversuch (nur der Gast
   geht ueber "Abbrechen" zurueck) klingt sparsamer, war aber schlechter:
   sobald ein Gast am Host angedockt und gestorben ist, geht dessen Sitzung in
   der lokalen Test-Engine auf `closed` und kommt NICHT nach `waiting` zurueck
   — anders als in Engine A, die den Platz wieder freigibt. Der Gast verbindet
   sich dann gegen einen toten Raum, und der Start stirbt sofort mit `stille`.
   Gemessen: `0.0s Host: laeuft/closed` bei scheinbar verbundenem Gast.
   Also beide Seiten neu und einen frischen Raum. */
for (let v = 2; v <= 5 && !verbunden; v++) {
  console.log(`  Beitritt-Versuch ${v - 1} fehlgeschlagen — beide Seiten neu`)
  for (const p of [gast, host]) { await p.reload({ waitUntil: 'domcontentloaded' }); await p.waitForTimeout(2500) }
  code = await raumAuf()
  verbunden = await beitreten(code)
}
if (!verbunden) {
  const st = async (p) => await p.evaluate(() => (document.getElementById('mpStatus') || {}).textContent || '')
  console.log(`\n⚠️ Gast hat sich in 6 Versuchen nicht verbunden.\n   Host: ${await st(host)}\n   Gast: ${await st(gast)}`)
  await browser.close(); aufraeumen(tmp); process.exit(1)
}

await host.click('#mpStartBtn')
/* ⚠️ DEN START MITSCHREIBEN. Genau hier stirbt die Sitzung, wenn sie stirbt:
   waehrend die Welt gebaut wird, steht der Hauptthread. `MPs` wird vom Spiel
   auf null gesetzt, sobald es solo weiterlaeuft — der Grund waere danach weg.
   Also engmaschig abfragen und den letzten belegten Grund merken. */
for (const p of [host, gast]) await p.evaluate(() => { try { return window.__th.koopWatch() } catch (e) { return false } })
const lauf = { Host: '', Gast: '' }, grund = { Host: '', Gast: '' }, spur = []
for (let i = 0; i < 120; i++) {
  await host.waitForTimeout(500)
  for (const [t, p] of [['Host', host], ['Gast', gast]]) {
    const k = await p.evaluate(() => { try { return window.__th.koop() } catch (e) { return null } })
    if (!k) continue
    if (k.why) grund[t] = k.why
    const z = `${k.run ? 'laeuft' : 'menue'}/${k.st}`
    if (z !== lauf[t]) { spur.push(`  ${(i * 0.5).toFixed(1)}s ${t}: ${z}`); lauf[t] = z }
  }
  if (lauf.Host.startsWith('laeuft') && lauf.Gast.startsWith('laeuft') && i > 16) break
}
console.log('Startverlauf:'); spur.forEach((x) => console.log(x))
for (const [t, p] of [['Host', host], ['Gast', gast]]) {
  const sp = await p.evaluate(() => window._koopSpur || [])
  if (sp.length) console.log(`  Statuswechsel ${t}: ${sp.join('  ')}`)
}
const vor = await gast.evaluate(() => window.__th.koop())
console.log(`Gast: verbunden=${vor.mp} host=${vor.host} eigene Figur=sims[${vor.si}]`)
if (!vor.mp) { console.log('  ⚠️ Sitzung beim Start abgerissen — Messung waere wertlos.'); await browser.close(); aufraeumen(tmp); process.exit(1) }


const D = async (p) => await p.evaluate(() => window.__th.duell())
const act = async (p, w) => await p.evaluate((x) => window.__th.duell(x), w)
const wach = async (n = 1, ms = 700) => { for (let i = 0; i < n; i++) { await host.waitForTimeout(ms); await Promise.all([host.evaluate(() => 1), gast.evaluate(() => 1)]) } }
const warte = async (f, n = 60, ms = 700) => { for (let i = 0; i < n; i++) { await wach(1, ms); if (await f()) return true } return false }
const erg = []
const ok = (name, bed, info = '') => { erg.push({ name, bed: !!bed }); console.log(`  ${bed ? '✅' : '❌'} ${name}${info ? '  — ' + info : ''}`) }

console.log('\n── Duell ──')
for (const [t, p] of [['Host', host], ['Gast', gast]]) { const d = await D(p); ok(`${t}: Stadt und Leihwagen vorhanden`, d.stadt && d.auto) }

/* 1. Absage */
await act(host, 'einladen')
ok('Gast bekommt die Einladung', await warte(async () => (await D(gast)).karte))
await act(gast, 'ablehnen')
await wach(3)
const nach1 = [await D(host), await D(gast)]
ok('Nach "Nein" läuft kein Rennen', !nach1[0].an && !nach1[1].an)

/* 2. Zusage und Start */
await act(host, 'einladen')
await warte(async () => (await D(gast)).karte)
await act(gast, 'annehmen')
ok('Beide fahren im Duell (eigenes Auto)', await warte(async () => { const a = await D(host), b = await D(gast); return a.an && a.fahren && b.an && b.fahren }))
const s0 = [await D(host), await D(gast)]
ok('Autos stehen nebeneinander am Start', Math.abs(s0[0].z - s0[1].z) > 4 && Math.abs(s0[0].x - s0[1].x) < 8, `Host (${s0[0].x}|${s0[0].z}) Gast (${s0[1].x}|${s0[1].z})`)
ok('Countdown läuft auf beiden Seiten', s0[0].start > 0 || s0[0].t >= 0)
await act(host, 'countdown0'); await act(gast, 'countdown0')
ok('Geisterauto des Gegners erscheint auf beiden Seiten', await warte(async () => (await D(host)).ghost && (await D(gast)).ghost))

/* 3. Checkpoints: Host fährt voraus, Gast bleibt zurück */
for (let i = 0; i < 6; i++) { await act(host, 'ring'); await wach(1, 500) }
const h1 = await D(host)
ok('Host zählt Checkpoints', h1.sc >= 3, `${h1.sc} von 16`)
await warte(async () => ((await D(gast)).gegSc || 0) >= 3, 30, 500)
const g1 = await D(gast)
ok('Gast sieht den Fortschritt des Hosts', (g1.gegSc || 0) >= 3, `Gegner bei ${g1.gegSc}`)
ok('Platzanzeige: Host vorn', /Platz 1 \/ 2/.test(h1.hud), h1.hud)
ok('Platzanzeige: Gast hinten', /Platz 2 \/ 2/.test(g1.hud), g1.hud)

/* 4. Ziel */
let guard = 0
while ((await D(host)).rennen && guard++ < 40) { await act(host, 'ring'); await wach(1, 400) }
ok('Host kommt ins Ziel', !(await D(host)).rennen)
ok('Host wartet auf den Gast (noch kein Ergebnis)', !(await D(host)).erg)
guard = 0
while ((await D(gast)).rennen && guard++ < 40) { await act(gast, 'ring'); await wach(1, 400) }
ok('Beide haben ein Ergebnis', await warte(async () => (await D(host)).erg && (await D(gast)).erg))
const rh = await D(host), rg = await D(gast)
console.log(`    Host: «${rh.titel}» ${rh.wert} · ${rh.text}\n    Gast: «${rg.titel}» ${rg.wert} · ${rg.text}`)
const hGew = /gewinnst/.test(rh.titel), gGew = /gewinnst/.test(rg.titel)
ok('Genau einer gewinnt, und zwar der schnellere (Host fuhr zuerst ins Ziel)', hGew && !gGew)
ok('Ergebnis verweist auf den Gegner', /Gast/.test(rh.text) && /Host/.test(rg.text))
ok('Geisterauto ist weg', !rh.ghost && !rg.ghost)

/* 5. Abbruch: Gegner gibt auf, der andere gewinnt */
for (const p of [host, gast]) await p.evaluate(() => document.getElementById('ergebnisZu').click())
ok('Ergebnisfenster zu', await warte(async () => !(await D(host)).erg && !(await D(gast)).erg, 20, 400))
await act(host, 'einladen')
ok('2. Einladung kommt an', await warte(async () => (await D(gast)).karte))
await act(gast, 'annehmen')
ok('2. Duell läuft auf beiden Seiten', await warte(async () => (await D(host)).an && (await D(gast)).an))
await act(host, 'countdown0'); await act(gast, 'countdown0')
await act(gast, 'abbruch')
ok('Gast beendet das Duell', await warte(async () => !(await D(gast)).an && !(await D(gast)).rennen, 20, 400))
let guard2 = 0
while ((await D(host)).rennen && guard2++ < 40) { await act(host, 'ring'); await wach(1, 400) }
/* Der Host muss das Ergebnis SOFORT haben: der Gegner hat sich abgemeldet, ein Warten auf ihn wäre falsch. */
ok('Ergebnis ohne Wartezeit', await warte(async () => (await D(host)).erg, 8, 500))
const rh2 = await D(host)
console.log(`    Host: «${rh2.titel}» · ${rh2.text}`)
ok('Gegner aufgegeben: Host gewinnt', rh2.erg && /gewinnst/.test(rh2.titel) && /nicht ins Ziel/.test(rh2.text))

/* 6. Andere Strecke, andere Autos: Host Mini-Ring + Flitzer, Gast wählt Kraftpaket */
for (const p of [host, gast]) await p.evaluate(() => { const b = document.getElementById('ergebnisZu'); if (b) b.click() })
await warte(async () => !(await D(host)).erg && !(await D(gast)).erg, 20, 400)
await act(host, 'wahl:3,1')
await act(host, 'einladen')
ok('3. Einladung kommt an', await warte(async () => (await D(gast)).karte))
const knoepfe = await gast.evaluate(() => [...document.querySelectorAll('#duellKarte button')].map((b) => b.textContent))
ok('Karte bietet drei Autos und eine Absage', knoepfe.length === 4, knoepfe.join(' | '))
const kartenText = await gast.evaluate(() => (document.querySelector('#duellKarte div') || {}).textContent || '')
ok('Karte nennt Strecke und Auto des Gegners', /Mini-Ring/.test(kartenText) && /Flitzer/.test(kartenText), kartenText.slice(0, 90))
await act(gast, 'klasse:kraft')
ok('3. Duell läuft auf beiden Seiten', await warte(async () => (await D(host)).an && (await D(gast)).an))
const m = [await D(host), await D(gast)]
ok('Beide fahren den Mini-Ring', m[0].kurs === 'mini' && m[1].kurs === 'mini', `${m[0].kurs}/${m[1].kurs}`)
ok('Host fährt Flitzer, Gast Kraftpaket', m[0].kl === 'flitzer' && m[1].kl === 'kraft', `${m[0].kl}/${m[1].kl}`)
ok('Drei Runden = 24 Ringe', m[0].ringe === 24 && m[1].ringe === 24)
ok('Autos wirklich umgefärbt', m[0].autoFarbe.hex === 0xd23c3c && m[0].autoFarbe.echt > 0 && m[1].autoFarbe.hex === 0x2f6fd0 && m[1].autoFarbe.echt > 0, JSON.stringify([m[0].autoFarbe, m[1].autoFarbe]))
await act(host, 'countdown0'); await act(gast, 'countdown0')
await warte(async () => (await D(host)).ghost && (await D(gast)).ghost)
const gf = [await D(host), await D(gast)]
ok('Geisterauto trägt die Farbe des Gegners', gf[0].ghostFarbe === 0x2f6fd0 && gf[0].ghostEcht > 0 && gf[1].ghostFarbe === 0xd23c3c && gf[1].ghostEcht > 0, `${gf[0].ghostFarbe}/${gf[1].ghostFarbe}`)
ok('Startplätze auf dem Mini-Ring, nebeneinander', Math.hypot(m[0].x - m[1].x, m[0].z - m[1].z) > 5 && Math.abs(m[0].x - 680) < 60 && Math.abs(m[0].z - 120) < 60, `Host (${m[0].x}|${m[0].z}) Gast (${m[1].x}|${m[1].z})`)
let g3 = 0
while ((await D(host)).rennen && g3++ < 60) { await act(host, 'ring'); await wach(1, 350) }
g3 = 0
while ((await D(gast)).rennen && g3++ < 60) { await act(gast, 'ring'); await wach(1, 350) }
ok('Beide kommen nach 24 Ringen ins Ziel', await warte(async () => (await D(host)).erg && (await D(gast)).erg))
const e3 = await D(host)
ok('Ergebnis nennt die Strecke', /Mini-Ring/.test(e3.text), e3.text)

/* 7. Die Klassen fahren wirklich verschieden (Beschleunigung nach 1 s, Höchsttempo) */
const tp = {}
await host.evaluate(() => { const b = document.getElementById('ergebnisZu'); if (b) b.click() })
ok('Host sitzt noch im Auto', await warte(async () => (await D(host)).fahren && !(await D(host)).erg, 20, 400))
for (const c of ['aus', 'flitzer', 'kraft']) tp[c] = await act(host, 'tempo:' + c)
console.log(`    Tempo: ${JSON.stringify(tp)}`)
ok('Höchsttempo: Flitzer > Ausgewogen > Kraftpaket', tp.flitzer.top > tp.aus.top + 0.8 && tp.aus.top > tp.kraft.top + 0.5)
ok('Beschleunigung nach 1 s: Kraftpaket > Ausgewogen > Flitzer', tp.kraft.anf > tp.aus.anf + 0.5 && tp.aus.anf > tp.flitzer.anf + 0.5)

console.log(`\n  JS-Fehler: ${fehler.length}${fehler.length ? '\n   ' + fehler.slice(0, 6).join('\n   ') : ''}`)
const schlecht = erg.filter((r) => !r.bed).length
console.log(`\n${erg.length - schlecht} von ${erg.length} Prüfungen bestanden`)
await browser.close(); aufraeumen(tmp)
process.exit(schlecht || fehler.length ? 1 : 0)
