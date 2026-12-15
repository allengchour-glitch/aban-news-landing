/* th-fps.mjs — liest die ?fps-Anzeige des Spiels selbst aus (User 15.12.2026: «mach fps messung selber, nutze ?fps»).
 * Profile spar2 / spar / voll, je Tag (12:00) und Nacht (22:00), Handy-Querformat 844x390.
 * ⚠️ Software-Renderer: die ABSOLUTE Bildrate sagt nichts ueber ein Telefon; verglichen werden nur die Profile und
 * Tag gegen Nacht auf derselben Maschine im selben Lauf. */
import { mitSonden, spielOeffnen, aufraeumen } from './th-lib.mjs'
import { writeFileSync } from 'node:fs'
const PROFILE = (process.argv[2] || 'spar2,spar,voll').split(',')
const ORT = (process.argv[3] || '').split(',').map(Number)   /* optional x,z: feste Position fuer Vorher/Nachher */
const TMP = 'spiele-dev/tools/_fps_probe.html'
mitSonden('traumhaus.html', { zeit: `function(min){uhrzeit=min;return uhrzeit;}`, ort: `function(x,z){var s=sims[meinSi()];s.x=x;s.z=z;return [s.x,s.z];}` }, TMP)
const aus = []
for (const profil of PROFILE) {
  const { browser, page, jsFehler } = await spielOeffnen(`${TMP}?fps&${profil}`, { warten: 65000, viewport: { width: 844, height: 390 }, screen: { width: 844, height: 390 } })
  if (ORT.length === 2 && !ORT.some(Number.isNaN)) { await page.evaluate(([x, z]) => window.__th.ort(x, z), ORT); await page.waitForTimeout(8000) }
  for (const [name, min] of (process.env.NUR_TAG ? [['Tag 12:00', 720]] : [['Tag 12:00', 720], ['Nacht 22:00', 1320]])) {
    await page.evaluate((m) => window.__th.zeit(m), min)
    await page.waitForTimeout(9000)
    const proben = []
    for (let i = 0; i < 5; i++) {
      await page.waitForTimeout(2500)
      proben.push(await page.evaluate(() => { const e = [...document.querySelectorAll('div')].find(x => x.style && /ui-monospace/.test(x.style.cssText)); return e ? e.textContent.replace(/\s+/g, ' ').trim() : 'kein Feld' }))
    }
    aus.push({ profil, name, proben })
    console.log(profil.padEnd(6), name.padEnd(12), proben[proben.length - 1])
  }
  console.log('  JS-Fehler:', jsFehler.length, jsFehler.slice(0, 3))
  await browser.close()
}
writeFileSync('/tmp/claude-0/fps_ergebnis.json', JSON.stringify(aus, null, 1))
aufraeumen(TMP)
