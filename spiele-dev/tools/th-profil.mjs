/* th-profil.mjs — Profile am echten Spiel (Startbildschirm), im Browser.
 *   node spiele-dev/tools/th-profil.mjs [bildordner]
 * Prueft: Knopf und Dialog, Profil anlegen (Seite laedt neu, kein Spielstand), Wechsel zurueck (Stand wieder da),
 * Spielstart im neuen Profil schreibt NUR dessen Stand, Loeschen, Tastatur (Escape), Handy im Querformat (im Hochformat zeigt das Spiel seinen Dreh-Hinweis) ohne seitliches Scrollen.
 * Die Logik selbst prueft th-profil.test.mjs ohne Browser.
 */
import { spielOeffnen } from './th-lib.mjs'
const bild = process.argv[2] || null
let ok = 0, rot = 0
const t = (name, bed, info) => { if (bed) { ok++; console.log('  OK   ' + name) } else { rot++; console.log('  ROT  ' + name + (info !== undefined ? '  -> ' + JSON.stringify(info) : '')) } }
const ALT = JSON.stringify({ gw: 20, gh: 14, walls: {}, furn: [], geld: 7777, tag: 4, zt: 1790000000000 })
const { browser, page, jsFehler } = await spielOeffnen('traumhaus.html', { warten: 500, starten: false, viewport: { width: 780, height: 390 } })
const lade = async () => { await page.waitForLoadState('domcontentloaded'); await page.waitForTimeout(2500) }
const ls = (k) => page.evaluate((k) => localStorage.getItem(k), k)
page.on('dialog', (d) => d.accept(d.type() === 'prompt' ? 'Leo' : undefined))

/* Ausgangslage: ein vorhandener Stand, wie ihn ein bisheriger Spieler hat */
await page.evaluate((s) => { localStorage.clear(); localStorage.setItem('th_save1', s); localStorage.setItem('th_streak', '5'); localStorage.setItem('th_grafik', 'mittel') }, ALT)
await page.reload(); await lade()
t('Knopf zeigt Spieler 1', (await page.textContent('#profilName')) === 'Spieler 1')
t('bisheriger Spieler: Weiterspielen', (await page.textContent('#soloLabel')) === 'Weiterspielen')
t('Dialog ist zu', await page.evaluate(() => document.getElementById('profilDlg').hidden))
await page.click('#profilBtn')
t('Dialog offen, Fokus im Namensfeld', await page.evaluate(() => !document.getElementById('profilDlg').hidden && document.activeElement.id === 'profilNeuName'))
t('Liste zeigt den Stand von Spieler 1', (await page.textContent('#profilListe')).includes('Tag 4') && (await page.textContent('#profilListe')).includes('7777 $'))
t('Handy: kein seitliches Scrollen', await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1))
if (bild) await page.screenshot({ path: bild + '/profil_handy.png' })
await page.keyboard.press('Escape')
t('Escape schliesst, Fokus zurueck am Knopf', await page.evaluate(() => document.getElementById('profilDlg').hidden && document.activeElement.id === 'profilBtn'))

/* Neues Profil */
await page.click('#profilBtn'); await page.fill('#profilNeuName', 'Mia'); await page.keyboard.press('Enter'); await lade()
t('nach dem Anlegen: Knopf zeigt Mia', (await page.textContent('#profilName')) === 'Mia')
t('neues Profil: kein Spielstand, Knopf «Mein Spiel starten»', (await ls('th_save1')) === null && (await page.textContent('#soloLabel')) === 'Mein Spiel starten')
t('Stand von Spieler 1 liegt im Lager', (await ls('th_p:p1:th_save1')) === ALT && (await ls('th_p:p1:th_streak')) === '5')
t('Geraete-Einstellung bleibt', (await ls('th_grafik')) === 'mittel')
t('Koop-Name mit dem Profilnamen vorbelegt', (await page.inputValue('#mpName')) === 'Mia')
await page.click('#profilBtn'); await page.fill('#profilNeuName', 'mia'); await page.click('#profilNeuBtn'); await page.waitForTimeout(300)
t('doppelter Name: Meldung, kein Neuladen', (await page.textContent('#profilMeldung')).includes('gibt es schon') && (await page.textContent('#profilName')) === 'Mia')
await page.keyboard.press('Escape')

/* Mia spielt: es entsteht NUR ihr Stand */
await page.evaluate(() => document.getElementById('soloBtn').click()); await page.waitForTimeout(700)
await page.evaluate(() => { const b = document.querySelector('button[data-m="klassisch"]'); if (b) b.click() }); await page.waitForTimeout(2000)
await page.evaluate(() => { const b = document.getElementById('introOk'); if (b) b.click() })
let geschrieben = false
for (let i = 0; i < 60 && !geschrieben; i++) { await page.waitForTimeout(3000); geschrieben = (await ls('th_save1')) !== null }
t('Spiel im neuen Profil schreibt einen Stand', geschrieben)
t('der Stand von Spieler 1 ist dabei unberuehrt', (await ls('th_p:p1:th_save1')) === ALT)
const mia = await ls('th_save1')

/* zurueck zu Spieler 1 */
await page.reload(); await lade()
await page.click('#profilBtn')
await page.click('.profil-zeile:not(.aktiv) .profil-knoepfe .btn'); await lade()
t('Wechsel zurueck: Spieler 1 aktiv, Stand wieder da', (await page.textContent('#profilName')) === 'Spieler 1' && (await ls('th_save1')) === ALT && (await page.textContent('#soloLabel')) === 'Weiterspielen')
t('Mias Stand liegt im Lager', mia !== null && (await ls('th_p:p2:th_save1')) === mia)

/* umbenennen und loeschen */
await page.click('#profilBtn')
await page.click('.profil-zeile:not(.aktiv) button[aria-label*="umbenennen"]'); await page.waitForTimeout(300)
t('Umbenennen wirkt', (await page.textContent('#profilListe')).includes('Leo'))
await page.setViewportSize({ width: 1280, height: 760 }); await page.waitForTimeout(300)
if (bild) await page.screenshot({ path: bild + '/profil_desktop.png' })
await page.click('.profil-zeile:not(.aktiv) .profil-weg'); await page.waitForTimeout(400)
t('Loeschen entfernt Profil und Stand', !(await page.textContent('#profilListe')).includes('Leo') && (await ls('th_p:p2:th_save1')) === null && (await ls('th_save1')) === ALT)
t('letztes Profil hat keinen Loeschen-Knopf', (await page.locator('.profil-weg').count()) === 0)
t('keine JavaScript-Fehler', jsFehler.length === 0, jsFehler)
await browser.close()
console.log(`\n${ok} gruen, ${rot} rot`); process.exit(rot ? 1 : 0)
