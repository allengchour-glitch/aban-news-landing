/* th-kurse.mjs — liegen die Rennstrecken und ihre Startplätze wirklich auf Strassen? (ohne Browser)
 *   node spiele-dev/tools/th-kurse.mjs
 * Die Stadtstrecken stehen als Eckpunkte in traumhaus.html (KURSE). Hier werden sie dort gelesen und
 * gegen das Strassenraster aus js/traumhaus-stadt.js gemessen: jeder Punkt der Strecke (alle 2 m),
 * jeder Ring (8 je Runde) und beide Startplätze müssen höchstens 5 m von einer Strassenachse liegen
 * (Strassen sind 12 m breit; die Wertung straft ab 9 m Abstand zur Strecke). */
import { readFileSync } from 'node:fs'
import { createRequire } from 'node:module'
const T = createRequire(import.meta.url)('../../js/traumhaus-stadt.js')
const html = readFileSync(new URL('../../traumhaus.html', import.meta.url), 'utf8')
const kb = html.slice(html.indexOf('var KURSE=['), html.indexOf('var KLASSEN=['))
const KURSE = new Function(kb + '; return KURSE;')()
const plan = T.plan()
let schlecht = 0
const ok = (n, b, i = '') => { if (!b) schlecht++; console.log(`  ${b ? '✅' : '❌'} ${n}${i ? ' — ' + i : ''}`) }
const strasse = (x, z) => Math.min(...plan.roads.map((r) => T.projekt([x, z], r.a, r.b).d))
for (const k of KURSE) {
  const pts = k.pts || (k.id === 'rueck' ? plan.track.slice().reverse() : plan.track)
  const pfad = T.path(pts, true)
  let max = 0
  if (k.pts) {
    for (let s = 0; s < pfad.length; s += 2) { const q = T.sample(pfad, s); max = Math.max(max, strasse(q.x, q.z)) }
    ok(`${k.name}: Strecke liegt auf Strassen`, max <= 5, `größter Abstand ${max.toFixed(1)} m, Länge ${pfad.length.toFixed(0)} m`)
    for (let i = 0; i < 8; i++) { const q = T.sample(pfad, ((i + 1) % 8) / 8 * pfad.length); if (strasse(q.x, q.z) > 5) ok(`${k.name}: Ring ${i} auf Strasse`, false) }
    const q = T.sample(pfad, Math.max(0, pfad.length - 14)), y = q.yaw
    for (const off of [3.2, -3.2]) { const x = q.x + Math.cos(y) * off, z = q.z - Math.sin(y) * off; ok(`${k.name}: Startplatz ${off > 0 ? 1 : 2} auf Strasse`, strasse(x, z) <= 5, `${strasse(x, z).toFixed(1)} m`) }
  } else {
    ok(`${k.name}: nutzt die gebaute Rundstrecke`, pfad.length > 300, `Länge ${pfad.length.toFixed(0)} m`)
  }
  ok(`${k.name}: Rundenlänge für ${k.runden} Runde(n) zwischen 250 und 1100 m`, pfad.length >= 250 && pfad.length <= 1100)
}
console.log(schlecht ? `\n${schlecht} Fehler` : '\nalles in Ordnung')
process.exit(schlecht ? 1 : 0)
