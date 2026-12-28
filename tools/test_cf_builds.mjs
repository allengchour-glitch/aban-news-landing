/* test_cf_builds.mjs — prueft automation/lib/cf_builds.mjs gegen eine nachgebaute Cloudflare-API.
 * Die Gegenproben sind hier wichtiger als der Normalfall: der Code loescht im Konto des Users.
 *   node tools/test_cf_builds.mjs
 */
import { ausloeser, bauAusloeserAbschalten, berichtText } from '../automation/lib/cf_builds.mjs'

let ok = 0, fehl = 0
const pruef = (name, bedingung, detail) => {
  console.log((bedingung ? '  ✅ ' : '  ❌ ') + name + (detail ? ' — ' + detail : ''))
  bedingung ? ok++ : fehl++
}

/** Nachgebaute API: haelt Ausloeser je Skript und merkt sich jedes DELETE. */
function fakeCf (tabelle, { fehlerBei = {}, loeschFehler = [] } = {}) {
  const liste = Object.keys(tabelle).map((id, i) => ({ id, tag: (i + 1).toString(16).padStart(32, '0') }))
  const geloescht = []
  const rufe = []
  const impl = async (url, init) => {
    rufe.push((init.method || 'GET') + ' ' + url)
    if (url.endsWith('/workers/scripts')) return { ok: true, json: async () => ({ success: true, result: liste }) }
    const m = url.match(/\/builds\/workers\/([^/]+)\/triggers$/)
    if (m) {
      const skript = liste.find(x => x.tag === m[1])?.id
      if (!skript) throw new Error('Worker-Tag erwartet')
      if (fehlerBei[skript]) return { ok: false, status: fehlerBei[skript], json: async () => ({ success: false, errors: [{ message: 'kaputt' }] }) }
      return { ok: true, status: 200, json: async () => ({ success: true, result: tabelle[skript].map(t => ({ external_script_id: m[1], ...t })) }) }
    }
    const d = url.match(/\/builds\/triggers\/([^/]+)$/)
    if (d && init.method === 'DELETE') {
      if (loeschFehler.includes(d[1])) return { ok: false, status: 403, json: async () => ({ success: false, errors: [{ message: 'kein Recht' }] }) }
      geloescht.push(d[1])
      return { ok: true, status: 200, json: async () => ({ success: true, result: null }) }
    }
    return { ok: false, status: 404, json: async () => ({ success: false, errors: [{ message: 'unbekannter Pfad' }] }) }
  }
  return { impl, geloescht, rufe }
}

const REPO = 'allengchour-glitch/aban-news-landing'
const TABELLE = {
  'aban-news-landing': [{ trigger_uuid: '00000000-0000-4000-8000-000000000001', branch_includes: ['main'], repo_connection: { provider_type: 'github', provider_account_name: 'allengchour-glitch', repo_name: 'aban-news-landing' } }],
  'aban-a': [{ trigger_uuid: '00000000-0000-4000-8000-000000000002', branch_includes: ['main'], repo_connection: { provider_type: 'github', provider_account_name: 'allengchour-glitch', repo_name: 'aban-news-landing' } }],
  'ki-verzeichnis': [{ trigger_uuid: '00000000-0000-4000-8000-000000000003', branch_includes: ['main'], repo_connection: { provider_type: 'github', provider_account_name: 'allengchour-glitch', repo_name: 'aban-news-landing' } }],
  'fremder-worker': [{ trigger_uuid: '00000000-0000-4000-8000-000000000009', branch_includes: ['main'], repo_connection: { provider_type: 'github', provider_account_name: 'jemand', repo_name: 'anderes-repo' } }],
  'ohne-ausloeser': []
}
const DREI = ['aban-news-landing', 'aban-a', 'ki-verzeichnis']

console.log('\n— Lesen —')
{
  const f = fakeCf(TABELLE)
  const t = await ausloeser('aban-a', { konto: 'k', token: 'x', fetchImpl: f.impl })
  pruef('ein Ausloeser gefunden', t.length === 1 && t[0].uuid === '00000000-0000-4000-8000-000000000002')
  pruef('Repository wird benannt', t[0].repo === REPO, t[0].repo)
  pruef('nur gelesen, nichts geloescht', f.geloescht.length === 0 && f.rufe.every((r) => r.startsWith('GET')))
}

console.log('\n— Trockenlauf ist die Vorgabe (wichtigste Sicherung) —')
{
  const f = fakeCf(TABELLE)
  const b = await bauAusloeserAbschalten({ konto: 'k', token: 'x', skripte: DREI, repo: REPO, fetchImpl: f.impl })
  pruef('ohne trocken:false wird NICHTS geloescht', f.geloescht.length === 0)
  pruef('alle drei als "Trockenlauf" gemeldet', b.every((r) => r.uebersprungen.length === 1 && r.uebersprungen[0].grund === 'Trockenlauf'))
  pruef('der Bericht sagt es auch', /Trockenlauf — es wurde nichts geaendert/.test(berichtText(b, true)))
}

console.log('\n— Scharfer Lauf —')
{
  const f = fakeCf(TABELLE)
  const b = await bauAusloeserAbschalten({ konto: 'k', token: 'x', skripte: DREI, repo: REPO, trocken: false, fetchImpl: f.impl })
  pruef('genau die drei Ausloeser geloescht', f.geloescht.join(',') === '00000000-0000-4000-8000-000000000001,00000000-0000-4000-8000-000000000002,00000000-0000-4000-8000-000000000003', f.geloescht.join(','))
  pruef('Bericht nennt jedes Loeschen', (berichtText(b, false).match(/GELOESCHT/g) || []).length === 3)
}

console.log('\n— Gegenproben: was NICHT passieren darf —')
{
  const f = fakeCf(TABELLE)
  const b = await bauAusloeserAbschalten({ konto: 'k', token: 'x', skripte: ['fremder-worker'], repo: REPO, trocken: false, fetchImpl: f.impl })
  pruef('ein Ausloeser auf fremdem Repo bleibt stehen', f.geloescht.length === 0)
  pruef('und der Grund steht im Bericht', /fremdes Repository/.test(b[0].uebersprungen[0].grund))
}
{
  const f = fakeCf(TABELLE)
  await bauAusloeserAbschalten({ konto: 'k', token: 'x', skripte: ['aban-a'], repo: REPO, trocken: false, fetchImpl: f.impl })
  pruef('nur das genannte Skript wird angefasst', f.geloescht.join(',') === '00000000-0000-4000-8000-000000000002')
}
{
  let warf = null
  try { await bauAusloeserAbschalten({ konto: 'k', token: 'x', skripte: DREI, trocken: false, fetchImpl: fakeCf(TABELLE).impl }) } catch (e) { warf = String(e.message) }
  pruef('ohne Repository-Angabe laeuft gar nichts', /kein Repository/.test(warf || ''), warf)
}
{
  let warf = null
  try { await bauAusloeserAbschalten({ konto: '', token: '', skripte: DREI, repo: REPO, fetchImpl: fakeCf(TABELLE).impl }) } catch (e) { warf = String(e.message) }
  pruef('ohne Zugangsdaten laeuft gar nichts', /Konto-ID und Token fehlen/.test(warf || ''))
}
{
  const f = fakeCf(TABELLE)
  const b = await bauAusloeserAbschalten({ konto: 'k', token: 'x', skripte: ['ohne-ausloeser'], repo: REPO, trocken: false, fetchImpl: f.impl })
  pruef('ein Worker ohne Ausloeser ist kein Fehler', !b[0].fehler && b[0].gefunden.length === 0 && f.geloescht.length === 0)
  pruef('Bericht sagt "nichts zu tun"', /kein Bau-Ausloeser/.test(berichtText(b, false)))
}

console.log('\n— Fehler bleiben Fehler (keine stillen No-ops) —')
{
  const f = fakeCf(TABELLE, { fehlerBei: { 'aban-a': 500 } })
  const b = await bauAusloeserAbschalten({ konto: 'k', token: 'x', skripte: DREI, repo: REPO, trocken: false, fetchImpl: f.impl })
  pruef('unlesbarer Worker wird gemeldet, nicht verschwiegen', b[1].fehler && /CF_API/.test(b[1].fehler))
  pruef('die anderen zwei laufen trotzdem durch', f.geloescht.join(',') === '00000000-0000-4000-8000-000000000001,00000000-0000-4000-8000-000000000003')
  pruef('Bericht nennt den Fehler', /nicht lesbar/.test(berichtText(b, false)))
}
{
  const f = fakeCf(TABELLE, { loeschFehler: ['00000000-0000-4000-8000-000000000002'] })
  const b = await bauAusloeserAbschalten({ konto: 'k', token: 'x', skripte: DREI, repo: REPO, trocken: false, fetchImpl: f.impl })
  pruef('ein abgelehntes Loeschen wird nicht als Erfolg gezaehlt', b[1].geloescht.length === 0 && /Loeschen fehlgeschlagen/.test(b[1].uebersprungen[0].grund))
  pruef('die anderen sind trotzdem weg', f.geloescht.join(',') === '00000000-0000-4000-8000-000000000001,00000000-0000-4000-8000-000000000003')
}

{
  const t = TABELLE['aban-a'][0]
  for (const unbrauchbar of [
    { ...t, external_script_id: 'falsch' }, { ...t, trigger_uuid: '../falsch' },
    { ...t, repo_connection: { ...t.repo_connection, provider_type: 'gitlab' } },
    { ...t, deleted_on: '2026-01-01' }
  ]) {
    const f = fakeCf({ 'aban-a': [unbrauchbar] })
    await bauAusloeserAbschalten({ konto: 'k', token: 'x', skripte: ['aban-a'], repo: REPO, trocken: false, fetchImpl: f.impl })
    pruef('Falsche Kennung, Anbieter oder gelöschter Trigger bleibt unberührt', f.geloescht.length === 0)
  }
  const f = fakeCf(TABELLE)
  const b = await bauAusloeserAbschalten({ konto: 'k', token: 'x', skripte: DREI, repo: REPO, fetchImpl: f.impl })
  pruef('Metadaten nur einmal lesen', f.rufe.filter(r => r.endsWith('/workers/scripts')).length === 1)
  pruef('Cloudflare-Zweigliste im Bericht', b.every(r => r.gefunden[0].zweig === 'main'))
}
{
  const id = '11111111-2222-4333-8444-555555555555'
  const tag = 'a'.repeat(32)
  const link = 'https://dash.cloudflare.com/k/workers/services/view/aban-a/production/builds/' + id
  const auswahl = TABELLE['aban-a'][0]
  const impl = async url => {
    const result = url.endsWith('/workers/scripts') ? [] :
      url.endsWith('/builds/builds/' + id) ? { build_uuid: id, trigger: { external_script_id: tag, trigger_uuid: auswahl.trigger_uuid } } :
        url.endsWith('/' + tag + '/triggers') ? [auswahl, ...TABELLE['aban-news-landing']].map(t => ({ ...t, external_script_id: tag })) : null
    if (!result) throw new Error('Nicht erwarteter Pfad')
    return { ok: true, json: async () => ({ success: true, result }) }
  }
  const pruefen = (konto) => bauAusloeserAbschalten({ konto, token: 'x', skripte: ['aban-a'], repo: REPO, checks: [link], fetchImpl: impl })
  const zeile = (await pruefen('k'))[0]
  pruef('Nur den Auslöser des gemeldeten Builds prüfen', zeile.gefunden.length === 1 && zeile.gefunden[0].uuid === auswahl.trigger_uuid)
  pruef('Falsches Konto im Build-Link ablehnen', !!(await pruefen('anders'))[0].fehler)
}
console.log('\n' + (fehl ? '❌ ' : '✅ ') + ok + ' ok, ' + fehl + ' fehlgeschlagen\n')
process.exit(fehl ? 1 : 0)
