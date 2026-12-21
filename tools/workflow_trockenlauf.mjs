#!/usr/bin/env node
/* workflow_trockenlauf.mjs — Trockenlauf für Workflow-Skripte ohne echte Agenten (21.12.2026).

WARUM: Ein Workflow-Skript (.claude/workflows/*.js) läuft sonst nur mit echten Agenten — die Index-Runde kostet ~8 Agenten und ~1 Stunde. Ob das
Skript bei jedem Datum die richtigen Aufträge baut (Fenster «seit», Saison, Probelauf, Dateinamen, kein fest verdrahtetes Datum vom Handlauf),
zeigt dieser Lauf in Millisekunden: Er lädt das Skript, macht aus «export const meta» ein «const meta», packt den Rumpf in eine async-Funktion mit
den Parametern (args, agent, parallel, pipeline, phase, log, budget, workflow) und führt ihn mit Attrappen aus.

  agent(prompt, opts)   zeichnet Prompt, Label, Phase auf und antwortet je nach Label mit einem schema-konformen Minimalobjekt:
                          finder-*  2–3 Adressen unter https://luxestyle.ch/collections|products/… (eine davon liefern alle Finder: Zusammenführen)
                          google-*  je Adresse des Auftrags coverageState «URL is unknown to Google» + Direktlink
                          auswahl   pfad (aus dem Auftrag) + top10 (die ersten N geprüften Adressen)
                          pruefer   ok true + pfad + top10
                          sonst     das einfachste Objekt, das zum Schema passt (ohne Schema: ein Text)
                        Wie in der echten Laufzeit wirft ein unerfüllbares Schema (Wurzel nicht {type:"object", properties}, required ⊄ properties).
  parallel(thunks)      führt alle aus; wirft einer, steht an seiner Stelle null (der Grund wird unter «verschluckt» gezeigt)
  pipeline(items, …)    jede Stufe bekommt (vorheriges Ergebnis, Element, Index); wirft eine Stufe, wird das Element null
  phase/log             werden aufgezeichnet;  budget = {total: null, spent() 0, remaining() Infinity};  workflow({scriptPath}, args) läuft eine Ebene tief mit
  Date.now(), Math.random() und new Date() ohne Argument werfen — wie in der echten Laufzeit (sie brächen Resume). Ebenso process, require, Buffer,
  performance, crypto, setTimeout & Co. (auch über globalThis) und import() — die Laufzeit hat keine Node.js-API.

  /opt/node22/bin/node tools/workflow_trockenlauf.mjs [skript] --args '<json>' [--zeige-prompts] [--json] [--kandidaten N]
  /opt/node22/bin/node tools/workflow_trockenlauf.mjs --selbsttest     feste Erwartungen an .claude/workflows/index-runde.js + Gegenprobe (verschlechterte Skripte müssen auffallen)
  /opt/node22/bin/node tools/workflow_trockenlauf.mjs --mutation       jede Schutzbedingung DIESES Werkzeugs einzeln ausgebaut: der Selbsttest muss fallen

Ohne [skript]: <Repo>/.claude/workflows/index-runde.js; <Repo> = Ordner über tools/ oder INDEX_RUNDE_REPO (wie tools/index_runde.py).
Exit 0 = das Skript lief durch (auch wenn es selbst {fehler: …} zurückgibt), 1 = das Skript oder sein meta ist kaputt, 2 = Aufruf falsch.
Der Trockenlauf prüft das SKRIPT, nicht die Agenten: was ein echter Finder findet, zeigt nur ein echter Lauf (Probelauf: args.probe true). */
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, realpathSync, rmSync, writeFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const HIER = dirname(fileURLToPath(import.meta.url))
const REPO = process.env.INDEX_RUNDE_REPO || resolve(HIER, '..')
const STANDARD = join(REPO, '.claude', 'workflows', 'index-runde.js')
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor
const HOECHSTENS = 1000   // Agenten je Lauf, wie die echte Laufzeit (Endlosschleifen-Bremse)
const text = e => String((e && e.message) || e)

// ---------------------------------------------------------------------------------------------------------------------
// meta: reines Literal am Anfang des Skripts
// ---------------------------------------------------------------------------------------------------------------------
function metaLesen(quelle) {
  const kopf = /^\s*export\s+const\s+meta\s*=\s*\{/.exec(quelle)
  if (!kopf) throw new Error('meta: das Skript beginnt nicht mit «export const meta = {…}»')
  const anzahl = (quelle.match(/\bexport\s+const\s+meta\b/g) || []).length
  if (anzahl !== 1) throw new Error(`meta: «export const meta» steht ${anzahl}× im Skript (erwartet genau 1×)`)
  let tiefe = 0, i = kopf[0].length - 1
  const anfang = i
  for (; i < quelle.length; i++) {
    const c = quelle[i]
    if (c === "'" || c === '"' || c === '`') {
      for (i++; i < quelle.length && quelle[i] !== c; i++) if (quelle[i] === '\\') i++
    } else if (c === '/' && quelle[i + 1] === '/') {
      while (i < quelle.length && quelle[i] !== '\n') i++
    } else if (c === '/' && quelle[i + 1] === '*') {
      i = quelle.indexOf('*/', i + 2) + 1
      if (i < 1) break
    } else if (c === '{') tiefe++
    else if (c === '}' && --tiefe === 0) break
  }
  if (tiefe !== 0 || i >= quelle.length) throw new Error('meta: die schliessende Klammer fehlt')
  const literal = quelle.slice(anfang, i + 1)
  const rest = literal
    .replace(/'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*"/g, '""')
    .replace(/\/\/[^\n]*|\/\*[\s\S]*?\*\//g, '')
    .replace(/[A-Za-z_$][\w$]*\s*:/g, ':')
    .replace(/""|\btrue\b|\bfalse\b|\bnull\b|-?\d+(?:\.\d+)?|[\s{}[\],:]/g, '')
  if (rest) throw new Error(`meta: kein reines Literal (Variable, Aufruf, Spread oder Template: «${rest.slice(0, 40)}»)`)
  let meta
  try { meta = new Function('"use strict"; return (' + literal + ')')() } catch (e) { throw new Error('meta: nicht auswertbar (' + text(e) + ')') }
  for (const feld of ['name', 'description']) if (typeof meta[feld] !== 'string' || !meta[feld]) throw new Error(`meta: Pflichtfeld ${feld} fehlt`)
  if (meta.phases !== undefined && !(Array.isArray(meta.phases) && meta.phases.every(p => p && typeof p.title === 'string' && p.title))) throw new Error('meta: phases muss eine Liste von {title, detail} sein')
  return meta
}

// ---------------------------------------------------------------------------------------------------------------------
// Schema: Minimalobjekt, Prüfung der Attrappen-Antwort, Prüfung des Schemas selbst
// ---------------------------------------------------------------------------------------------------------------------
function ausSchema(schema) {
  if (!schema || typeof schema !== 'object') return null
  if (schema.type === 'object') return Object.fromEntries((schema.required || []).map(k => [k, ausSchema((schema.properties || {})[k])]))
  return { array: [], string: '', boolean: true, number: 0, integer: 0 }[schema.type] ?? null
}

function schemaMaengel(wert, schema, wo = 'antwort') {
  if (!schema || typeof schema !== 'object' || !schema.type) return []
  const ist = Array.isArray(wert) ? 'array' : wert === null ? 'null' : typeof wert
  if (schema.type === 'integer' ? !Number.isInteger(wert) : schema.type !== ist) return [`${wo}: ${ist} statt ${schema.type}`]
  const m = []
  if (schema.type === 'object') {
    for (const k of schema.required || []) if (!(k in wert)) m.push(`${wo}.${k} fehlt`)
    for (const [k, s] of Object.entries(schema.properties || {})) if (k in wert) m.push(...schemaMaengel(wert[k], s, `${wo}.${k}`))
  }
  if (schema.type === 'array' && schema.items) wert.forEach((x, i) => m.push(...schemaMaengel(x, schema.items, `${wo}[${i}]`)))
  return m
}

function schemaFehler(schema) {
  if (!schema || schema.type !== 'object' || !schema.properties || typeof schema.properties !== 'object') return 'das Schema braucht an der Wurzel {type: "object", properties: {…}}'
  const fremd = (schema.required || []).filter(k => !(k in schema.properties))
  return fremd.length ? `das Schema verlangt ${fremd.join(', ')}, das in properties fehlt` : ''
}

// ---------------------------------------------------------------------------------------------------------------------
// Attrappen je Label (die ersten vier gehören zur Index-Runde; alles andere bekommt das Minimalobjekt aus dem Schema)
// ---------------------------------------------------------------------------------------------------------------------
const ATTRAPPEN = [
  [/^finder-/, (prompt, opts, e) => {
    const key = opts.label.slice('finder-'.length)
    const kandidaten = []
    for (let i = 1; i < Math.max(2, e.kandidaten || 3); i++) {
      kandidaten.push(i % 2
        ? { url: `https://luxestyle.ch/collections/trockenlauf-${key}-${i}`, art: 'kollektion', titel: `Trockenlauf ${key} ${i}`, grund: 'Attrappe' }
        : { url: `https://www.luxestyle.ch/products/trockenlauf-${key}-${i}/?utm_source=attrappe`, art: 'produkt', titel: `Trockenlauf ${key} ${i}`, grund: 'Attrappe' })
    }
    kandidaten.push({ url: 'https://luxestyle.ch/collections/trockenlauf-gemeinsam', art: 'kollektion', titel: 'Trockenlauf gemeinsam', grund: 'Attrappe (liefern alle Finder)' })
    return { kandidaten, notiz: 'Attrappe' }
  }],
  [/^google-/, prompt => {
    const adressen = prompt.slice(prompt.lastIndexOf('Adressen:') + 'Adressen:'.length).split('\n').map(s => s.trim()).filter(s => /^https?:\/\//.test(s))
    return { ergebnisse: adressen.map(url => ({ url, coverageState: 'URL is unknown to Google', link: 'https://search.google.com/search-console/inspect?resource_id=x&id=y' })) }
  }],
  [/^auswahl$/, prompt => {
    const zahl = Number((/GENAU (\d+) Adressen/.exec(prompt) || [])[1] || 10)
    const urls = [...new Set([...prompt.matchAll(/"url":"(https:\/\/luxestyle\.ch\/[^"]+)"/g)].map(m => m[1]))]
    return { pfad: (/Schreibe die Datei (\S+)/.exec(prompt) || [])[1] || '',
      top10: urls.slice(0, zahl).map((url, i) => ({ url, label: `Attrappe ${i + 1}`, google_status: 'URL is unknown to Google', grund: 'Attrappe' })),
      reserve: urls.slice(zahl, zahl + 2), hinweise: 'Attrappe' }
  }],
  [/^pruefer$/, prompt => {
    let meldung = {}
    try { meldung = JSON.parse((/Ihre Meldung: (\{.*\})\n/.exec(prompt) || [])[1]) } catch { /* ohne lesbare Meldung bleibt top10 leer */ }
    return { ok: true, pfad: (/geschrieben: (\S+?)\. Ihre Meldung/.exec(prompt) || [])[1] || meldung.pfad || '', top10: (meldung.top10 || []).map(x => x.url), aenderungen: '', befunde: '', nebenbefunde: '' }
  }],
]

function gesperrteZeit() {
  return new Proxy(Date, {
    construct(ziel, a) {
      if (a.length === 0) throw new Error('new Date() ohne Argument ist in Workflow-Skripten gesperrt (bräche Resume) — den Zeitpunkt über args hereingeben')
      return new ziel(...a)
    },
    apply() { throw new Error('Date() als Funktion liefert die aktuelle Zeit und ist in Workflow-Skripten gesperrt') },
    get(ziel, name) {
      if (name === 'now') return () => { throw new Error('Date.now() ist in Workflow-Skripten gesperrt (bräche Resume) — den Zeitpunkt über args hereingeben') }
      return Reflect.get(ziel, name)
    },
  })
}

// Was die echte Laufzeit nicht bietet: keine Node.js-API, nichts Nicht-Deterministisches (bräche Resume). Diese Namen werfen im Trockenlauf bei jedem
// Zugriff — auch über globalThis. Strenger als die Laufzeit ist erlaubt (ein Fehlalarm), milder nicht (Befund 21.12.: process.env, import('node:fs'),
// setTimeout, performance.now(), crypto.randomUUID() und globalThis.Date.now() liefen hier grün).
const GESPERRT = ['process', 'require', 'module', 'Buffer', 'global', 'performance', 'crypto', 'setTimeout', 'setInterval', 'setImmediate', 'queueMicrotask', 'fetch']

function gesperrterName(name) {
  const wirf = () => { throw new Error(`${name} ist in Workflow-Skripten gesperrt (keine Node.js-API, nichts Nicht-Deterministisches — bräche Resume)`) }
  return new Proxy(function () {}, { get: wirf, apply: wirf, construct: wirf, has: wirf, set: wirf })
}

function gesperrteGlobale(zeit, zufall) {
  return new Proxy(globalThis, {
    get(ziel, name) {
      if (name === 'Date') return zeit
      if (name === 'Math') return zufall
      if (GESPERRT.includes(name)) return gesperrterName('globalThis.' + String(name))
      return Reflect.get(ziel, name)
    },
  })
}

/** Quelltext ohne Kommentare und Texte — für die Suche nach import(), damit ein «import(» in einem Auftragstext kein Fehlalarm ist. */
const ohneTexte = quelle => quelle.replace(/\/\/[^\n]*|\/\*[\s\S]*?\*\/|'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*"|`(?:[^`\\]|\\.)*`/g, ' ')

function gesperrterZufall() {
  return new Proxy(Math, {
    get(ziel, name) {
      if (name === 'random') return () => { throw new Error('Math.random() ist in Workflow-Skripten gesperrt (bräche Resume) — Vielfalt über den Index im Prompt/Label') }
      return Reflect.get(ziel, name)
    },
  })
}

// ---------------------------------------------------------------------------------------------------------------------
// Der Lauf
// ---------------------------------------------------------------------------------------------------------------------
/** quelle = Text des Skripts; args = wie im Workflow-Aufruf; e = {kandidaten?: Zahl je Finder, ersatz?: (label, prompt, opts) => Antwort | null | undefined, tiefe?} */
async function trockenlauf(quelle, args, e = {}) {
  const lauf = { ok: false, fehler: '', rueckgabe: undefined, meta: null, agenten: [], phasen: [], phasenOhneMeta: [], logs: [], verschluckt: [], workflows: [] }
  let rumpf
  try {
    lauf.meta = metaLesen(quelle)
    if (/\bimport\s*\(/.test(ohneTexte(quelle))) throw new Error('import() ist in Workflow-Skripten gesperrt (kein Dateisystem, keine Node.js-API)')
    rumpf = new AsyncFunction('args', 'agent', 'parallel', 'pipeline', 'phase', 'log', 'budget', 'workflow', 'Date', 'Math', 'globalThis', ...GESPERRT, quelle.replace(/\bexport\s+const\s+meta\b/, 'const meta'))
  } catch (err) {
    lauf.fehler = err instanceof SyntaxError ? 'Syntaxfehler im Skript: ' + text(err) : text(err)
    return lauf
  }
  const titel = new Set((lauf.meta.phases || []).map(p => p.title))
  const merkePhase = name => { if (name && !titel.has(name) && !lauf.phasenOhneMeta.includes(name)) lauf.phasenOhneMeta.push(name) }
  let aktuell = ''

  const agent = async (prompt, opts = {}) => {
    if (typeof prompt !== 'string' || !prompt.trim()) throw new Error('agent(): der Prompt fehlt oder ist kein Text')
    if (lauf.agenten.length >= HOECHSTENS) throw new Error(`mehr als ${HOECHSTENS} Agenten in einem Lauf — Endlosschleife?`)
    const label = opts.label || `agent-${lauf.agenten.length + 1}`
    const eintrag = { nr: lauf.agenten.length + 1, label, phase: opts.phase || aktuell, prompt, schema: opts.schema || null, antwort: undefined }
    lauf.agenten.push(eintrag)
    merkePhase(eintrag.phase)
    if (opts.schema && schemaFehler(opts.schema)) throw new Error(`agent(${label}): ${schemaFehler(opts.schema)}`)
    let antwort = e.ersatz ? e.ersatz(label, prompt, opts) : undefined
    if (antwort === undefined) {
      const attrappe = ATTRAPPEN.find(([muster]) => muster.test(label))
      antwort = attrappe ? attrappe[1](prompt, { ...opts, label }, e) : (opts.schema ? ausSchema(opts.schema) : `(Attrappe ohne Schema: ${label})`)
    }
    if (antwort !== null && opts.schema) {
      const maengel = schemaMaengel(antwort, opts.schema)
      if (maengel.length) throw new Error(`Attrappe ${label} ist nicht schema-konform: ${maengel.join('; ')}`)
    }
    eintrag.antwort = antwort
    return antwort
  }
  const parallel = async thunks => {
    if (!Array.isArray(thunks)) throw new Error('parallel(): erwartet eine Liste von Funktionen')
    return Promise.all(thunks.map(async thunk => {
      try { return await thunk() } catch (err) { lauf.verschluckt.push('parallel: ' + text(err)); return null }
    }))
  }
  const pipeline = async (items, ...stufen) => {
    if (!Array.isArray(items)) throw new Error('pipeline(): erwartet eine Liste')
    return Promise.all(items.map(async (item, index) => {
      let wert = item
      try { for (const stufe of stufen) wert = await stufe(wert, item, index) } catch (err) { lauf.verschluckt.push('pipeline: ' + text(err)); return null }
      return wert
    }))
  }
  const phase = name => { aktuell = String(name); lauf.phasen.push(aktuell); merkePhase(aktuell) }
  const log = meldung => { lauf.logs.push(String(meldung)) }
  const budget = { total: null, spent: () => 0, remaining: () => Infinity }
  const workflow = async (ref, kindArgs) => {
    lauf.workflows.push(typeof ref === 'string' ? ref : (ref && ref.scriptPath) || '?')
    if (e.tiefe) throw new Error('workflow() in einem Kind-Workflow ist nicht erlaubt (nur eine Ebene)')
    if (!ref || typeof ref === 'string' || !ref.scriptPath) throw new Error('workflow(): der Trockenlauf kennt keine gespeicherten Workflows, nur {scriptPath}')
    const kind = await trockenlauf(readFileSync(ref.scriptPath, 'utf8'), kindArgs, { ...e, tiefe: 1 })
    lauf.agenten.push(...kind.agenten.map(a => ({ ...a, nr: lauf.agenten.length + a.nr, label: '▸ ' + a.label })))
    if (!kind.ok) throw new Error(`Kind-Workflow ${ref.scriptPath}: ${kind.fehler}`)
    return kind.rueckgabe
  }

  try {
    const zeit = gesperrteZeit(), zufall = gesperrterZufall()
    lauf.rueckgabe = await rumpf(args, agent, parallel, pipeline, phase, log, budget, workflow, zeit, zufall, gesperrteGlobale(zeit, zufall), ...GESPERRT.map(gesperrterName))
    lauf.ok = true
  } catch (err) {
    lauf.fehler = text(err)
  }
  return lauf
}

// ---------------------------------------------------------------------------------------------------------------------
// Aufruf
// ---------------------------------------------------------------------------------------------------------------------
function bericht(lauf, pfad, args, zeigePrompts) {
  const z = []
  z.push(`TROCKENLAUF ${pfad}` + (lauf.meta ? ` — meta.name «${lauf.meta.name}», ${(lauf.meta.phases || []).length} Phasen in meta` : ''))
  z.push(`args: ${JSON.stringify(args)}`)
  z.push(`Phasen: ${lauf.phasen.join(' → ') || '(keine)'}` + (lauf.phasenOhneMeta.length ? `   ⚠️ ohne Eintrag in meta.phases: ${lauf.phasenOhneMeta.join(', ')}` : ''))
  z.push(`Agenten: ${lauf.agenten.length}`)
  for (const a of lauf.agenten) z.push(`  ${String(a.nr).padStart(3)}  ${a.label.padEnd(18)} [${a.phase || '—'}]  ${a.prompt.length} Zeichen${a.schema ? '' : '  (ohne Schema)'}  → ${JSON.stringify(a.antwort ?? null).slice(0, 110)}`)
  if (lauf.logs.length) z.push('Log:', ...lauf.logs.map(l => '  ' + l))
  if (lauf.verschluckt.length) z.push('⚠️ verschluckt (parallel/pipeline setzten null):', ...lauf.verschluckt.map(l => '  ' + l))
  if (lauf.workflows.length) z.push(`Kind-Workflows: ${lauf.workflows.join(', ')}`)
  z.push(lauf.ok ? 'Rückgabe:' : `⚠️ ABBRUCH: ${lauf.fehler}`)
  if (lauf.ok) z.push(JSON.stringify(lauf.rueckgabe, null, 1))
  if (zeigePrompts) for (const a of lauf.agenten) z.push('', `──────── Prompt ${a.nr} · ${a.label} [${a.phase || '—'}] ────────`, a.prompt)
  return z.join('\n')
}

async function main(argv) {
  if (argv.length === 1 && argv[0] === '--selbsttest') return selbsttest()
  if (argv.length === 1 && argv[0] === '--mutation') return mutation()
  const o = { pfad: null, args: undefined, prompts: false, json: false, kandidaten: 3 }
  try {
    for (let i = 0; i < argv.length; i++) {
      const [name, ...wert] = argv[i].split('=')
      const naechster = () => (wert.length ? wert.join('=') : argv[++i])
      if (name === '--args') { const roh = naechster(); if (roh === undefined) throw new Error('--args braucht ein JSON'); o.args = JSON.parse(roh) }
      else if (name === '--kandidaten') { o.kandidaten = Number(naechster()); if (!Number.isInteger(o.kandidaten) || o.kandidaten < 2) throw new Error('--kandidaten braucht eine ganze Zahl ab 2') }
      else if (argv[i] === '--zeige-prompts') o.prompts = true
      else if (argv[i] === '--json') o.json = true
      else if (argv[i].startsWith('--')) throw new Error(`unbekanntes Argument «${argv[i]}»`)
      else if (o.pfad === null) o.pfad = argv[i]
      else throw new Error(`zweites Skript «${argv[i]}» — nur eines je Lauf`)
    }
  } catch (err) {
    console.error(`TROCKENLAUF: Aufruf falsch (${text(err)}) — node tools/workflow_trockenlauf.mjs [skript] --args '<json>' [--zeige-prompts] [--json] [--kandidaten N] | --selbsttest | --mutation`)
    return 2
  }
  const pfad = o.pfad || STANDARD
  let quelle
  try { quelle = readFileSync(pfad, 'utf8') } catch (err) {
    console.error(`TROCKENLAUF: Skript nicht lesbar: ${pfad} (${err.code || text(err)})`)
    return 2
  }
  const lauf = await trockenlauf(quelle, o.args, { kandidaten: o.kandidaten })
  if (o.json) {
    console.log(JSON.stringify({ skript: pfad, ok: lauf.ok, fehler: lauf.fehler, meta: lauf.meta, phasen: lauf.phasen, phasenOhneMeta: lauf.phasenOhneMeta, logs: lauf.logs, verschluckt: lauf.verschluckt,
      agenten: lauf.agenten.map(a => ({ nr: a.nr, label: a.label, phase: a.phase, zeichen: a.prompt.length, schema: !!a.schema, ...(o.prompts ? { prompt: a.prompt } : {}) })), rueckgabe: lauf.rueckgabe ?? null }, null, 1))
  } else console.log(bericht(lauf, pfad, o.args, o.prompts))
  return lauf.ok ? 0 : 1
}

// ==== AB HIER NUR SELBSTTEST UND MUTATIONSPROBE (die Mutationsprobe verändert ausschliesslich den Programmcode ÜBER dieser Zeile) ====

/** Die festen Erwartungen an .claude/workflows/index-runde.js. Gibt {fehler: [Text…], faelle} zurück — reine Auswertung, startet nichts ausser Trockenläufen. */
async function erwartungen(quelle) {
  const fehler = []
  let faelle = 0
  const pruefe = (name, ist, soll) => { faelle++; if (JSON.stringify(ist) !== JSON.stringify(soll)) fehler.push(`${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`) }
  const lauf = (args, e) => trockenlauf(quelle, args, e)
  const labels = l => l.agenten.map(a => a.label)
  const finder = l => l.agenten.filter(a => a.label.startsWith('finder-'))
  const mit = (l, label) => l.agenten.filter(a => a.label === label)
  const saison = l => (/Saison JETZT: ([^\n]*)\.\n/.exec((finder(l)[0] || {}).prompt || '') || [])[1] || ''
  const alleTexte = l => l.agenten.map(a => a.prompt)
  const treffer = (l, muster) => [...new Set(alleTexte(l).flatMap(p => p.match(muster) || []))].sort()
  const meta = (await lauf({})).meta || {}

  // a) fehlende oder kaputte args → Rückgabe mit Feld fehler, kein Agent, kein Absturz
  for (const [name, args] of [['ganz ohne args', undefined], ['leeres Objekt', {}], ['ohne datum', { scratch: '/tmp/x' }], ['datum in falscher Form', { datum: '21.12.2026', scratch: '/tmp/x' }],
    ['ohne scratch', { datum: '2026-12-21' }], ['scratch nicht absolut', { datum: '2026-12-21', scratch: 'tmp/x' }],
    ['datum ohne führende Nullen (2026-1-5; nur die Formprüfung entscheidet)', { datum: '2026-1-5', scratch: '/tmp/x' }], ['30.02. (kein Kalendertag)', { datum: '2026-02-30', scratch: '/tmp/x' }], ['Monat 13', { datum: '2026-13-01', scratch: '/tmp/x' }], ['29.02. im Gemeinjahr 2027', { datum: '2027-02-29', scratch: '/tmp/x' }],
    ['probe als Text «true» (startete sonst eine volle Runde)', { datum: '2026-12-21', scratch: '/tmp/x', probe: 'true' }], ['probe als Zahl 1', { datum: '2026-12-21', scratch: '/tmp/x', probe: 1 }]]) {
    const l = await lauf(args)
    pruefe(`a) ${name} → läuft durch, Rückgabe mit Text im Feld fehler, 0 Agenten`, [l.ok, typeof (l.rueckgabe || {}).fehler, l.agenten.length], [true, 'string', 0])
  }
  const schalt = await lauf({ datum: '2028-02-29', scratch: '/tmp/x' })
  pruefe('a) 29.02.2028 (Schaltjahr) ist ein Kalendertag: läuft, «seit 2028-02-15», Runde «Index-Runde 29.02.»',
    [schalt.ok, typeof (schalt.rueckgabe || {}).fehler, finder(schalt).length > 0 && finder(schalt).every(a => a.prompt.includes('seit 2028-02-15')), (schalt.rueckgabe || {}).runde], [true, 'undefined', true, 'Index-Runde 29.02.'])
  for (const [name, wert] of [['false', false], ['null', null]]) {
    const l = await lauf({ datum: '2026-12-21', scratch: '/tmp/x', probe: wert })
    pruefe(`a) probe ${name} = Normallauf (3 Finder, auswahl.json)`, [finder(l).length, (l.rueckgabe || {}).datei], [3, '/tmp/x/auswahl.json'])
  }

  // b) Normallauf
  const b = await lauf({ datum: '2026-12-21', scratch: '/tmp/x' })
  const r = b.rueckgabe || {}
  pruefe('b) Normallauf läuft durch, nichts verschluckt', [b.ok, b.fehler, b.verschluckt], [true, '', []])
  pruefe('b) 3 Finder', labels(b).filter(x => x.startsWith('finder-')).sort(), ['finder-bestand', 'finder-neu', 'finder-saison'])
  pruefe('b) mindestens 1 Google-Paket, genau 1 Auswahl, genau 1 Prüfer', [labels(b).filter(x => /^google-\d+$/.test(x)).length >= 1, mit(b, 'auswahl').length, mit(b, 'pruefer').length], [true, 1, 1])
  const stelle = muster => labels(b).map((x, i) => (muster.test(x) ? i : -1)).filter(i => i >= 0)
  pruefe('b) Reihenfolge Finder → Google → Auswahl → Prüfer', Math.max(...stelle(/^finder-/)) < Math.min(...stelle(/^google-/)) && Math.max(...stelle(/^google-/)) < stelle(/^auswahl$/)[0] && stelle(/^auswahl$/)[0] < stelle(/^pruefer$/)[0], true)
  pruefe('b) Rückgabe: datum, runde, datei, pruef.ok, probe', [r.datum, r.runde, r.datei, (r.pruef || {}).ok, r.probe], ['2026-12-21', 'Index-Runde 21.12.', '/tmp/x/auswahl.json', true, false])
  pruefe('b) jeder Finder-Prompt nennt «seit 2026-12-07» und /tmp/x/ausschluss.tsv', finder(b).map(a => [a.prompt.includes('seit 2026-12-07'), a.prompt.includes('/tmp/x/ausschluss.tsv')]), [[true, true], [true, true], [true, true]])
  pruefe('b) Phasen des Laufs = meta.phases, in dieser Reihenfolge; keine Phase ohne Eintrag in meta', [b.phasen, b.phasenOhneMeta], [(meta.phases || []).map(p => p.title), []])
  pruefe('b) jeder Agent hat ein Label, eine Phase aus meta und ein Schema', b.agenten.filter(a => !a.label || !(meta.phases || []).some(p => p.title === a.phase) || !a.schema).map(a => a.label), [])
  pruefe('b) Auswahl-Prompt verlangt «GENAU 10 Adressen», nennt die Zieldatei und beide Prüfbefehle', ['GENAU 10 Adressen', 'Schreibe die Datei /tmp/x/auswahl.json', 'tools/index_ausschluss.py --pruefen /tmp/x/auswahl.json --liste /tmp/x/ausschluss.tsv',
    'tools/index_runde.py /tmp/x/auswahl.json 2026-12-21 "Index-Runde 21.12."'].map(t => (mit(b, 'auswahl')[0] || { prompt: '' }).prompt.includes(t)), [true, true, true, true])
  pruefe('b) Prüfer bekommt die Datei der Auswahl und darf nicht schreiben', ['geschrieben: /tmp/x/auswahl.json.', 'NICHT --schreiben aufrufen'].map(t => (mit(b, 'pruefer')[0] || { prompt: '' }).prompt.includes(t)), [true, true])
  pruefe('b) kein Auftrag ruft «--schreiben» als Befehl auf (nur das Verbot nennt es)', alleTexte(b).filter(p => /index_runde\.py [^\n]*--schreiben/.test(p.replace(/OHNE --schreiben|NICHT --schreiben|ohne --schreiben/g, ''))).length, 0)
  pruefe('b) alle 7 gelten als nicht indexiert mit Direktlink (so antwortet die Google-Attrappe)', r.nichtIndexiert, 7)
  pruefe('b) 7 Kandidaten nach dem Zusammenführen (3 × 2 eigene + 1 gemeinsame), Adressen bereinigt (kein www, keine Query)', [r.kandidatenZahl, alleTexte(b).filter((p, i) => /^google-/.test(labels(b)[i])).some(p => /www\.luxestyle|utm_source/.test(p.slice(p.lastIndexOf('Adressen:'))))], [7, false])
  pruefe('b) Normallauf nennt sich nicht Probelauf', alleTexte(b).some(p => p.includes('PROBELAUF')), false)
  const ausw = (mit(b, 'auswahl')[0] || { prompt: '' }).prompt, pruefP = (mit(b, 'pruefer')[0] || { prompt: '' }).prompt
  pruefe('b) Auswahl: bis zu 5 Reserve, höchstens drei je Thema, nur nicht indexierte mit Direktlink, nichts aus der Liste',
    ['plus bis zu 5 Reserve', 'höchstens DREI Adressen desselben Themas', 'nur nicht indexierte mit Direktlink', 'nichts aus /tmp/x/ausschluss.tsv'].map(t => ausw.includes(t)), [true, true, true, true])
  pruefe('b) jeder Finder liefert «bis zu 10 Kandidaten»', finder(b).map(a => a.prompt.includes('Liefere bis zu 10 Kandidaten')), [true, true, true])
  pruefe('b) jeder Auftrag nennt die Sperrklassen und den CH-Lager-Ausschluss (Kopf K)', b.agenten.filter(a => !a.prompt.includes('Sperrklassen (Klingen/Messer, Erotik, Kostüme und Lizenzware, Tabak/Rauchzubehör, Waffenzubehör, Silber-Feingehalt-Schmuck auf Entwurf)')
    || !a.prompt.includes('Tags profil-ch-lager/ch-lager/fortura, Kollektionen *-ch-lager')).map(a => a.label), [])
  pruefe('b) jeder Auftrag gleicht exakt ab (Spalte 1, grep -Fx), nicht per Teilstring', b.agenten.every(a => a.prompt.includes('cut -f1 /tmp/x/ausschluss.tsv | grep -Fx')), true)
  pruefe('b) Prüfer: fragt jede Adresse NEU bei Google ab, prüft Veröffentlichung, Sperrklassen, CH-Lager, Thema-Deckel',
    ['b) Jede gewählte Adresse NEU bei Google abfragen', 'd) Per Admin-API: jede Adresse ist veröffentlicht/aktiv', 'keine Sperrklasse (Klingen, Erotik, Kostüme/Lizenz, Tabak, Waffenzubehör, Silber-Feingehalt)', 'keine CH-Lager-Werbung', 'höchstens drei je Thema'].map(t => pruefP.includes(t)),
    [true, true, true, true, true])
  pruefe('b) Google-Pakete: höchstens 4 Adressen je Aufruf', b.agenten.filter(a => /^google-/.test(a.label)).map(a => a.prompt.includes('HÖCHSTENS 4 Adressen je Aufruf (also mehrere Aufrufe nacheinander)')), [true])
  pruefe('b) Finder NEU: Berichte seit dem Fensterbeginn laut git, nicht laut Dateidatum', (mit(b, 'finder-neu')[0] || { prompt: '' }).prompt.includes("git log --since=2026-12-07 --name-only --format= -- 'dropship/*.md'"), true)
  const s = await lauf({ datum: '2026-12-21', scratch: '/tmp/x/' })
  pruefe('b) Schrägstrich am Ende von scratch stört nicht', [(s.rueckgabe || {}).datei, finder(s).every(a => a.prompt.includes('/tmp/x/ausschluss.tsv') && !a.prompt.includes('/tmp/x//'))], ['/tmp/x/auswahl.json', true])

  // c) Probelauf
  const c = await lauf({ datum: '2026-12-21', scratch: '/tmp/x', probe: true })
  pruefe('c) Probelauf: genau 1 Finder, 1 Auswahl, 1 Prüfer', [finder(c).length, mit(c, 'auswahl').length, mit(c, 'pruefer').length], [1, 1, 1])
  pruefe('c) Probelauf: datei /tmp/x/auswahl_probe.json, probe true', [(c.rueckgabe || {}).datei, (c.rueckgabe || {}).probe], ['/tmp/x/auswahl_probe.json', true])
  pruefe('c) Probelauf: Auswahl-Prompt verlangt «GENAU 2 Adressen» und schreibt auswahl_probe.json', ['GENAU 2 Adressen', 'Schreibe die Datei /tmp/x/auswahl_probe.json'].map(t => (mit(c, 'auswahl')[0] || { prompt: '' }).prompt.includes(t)), [true, true])
  pruefe('c) Probelauf: jeder Auftrag sagt, dass es ein Probelauf ist', alleTexte(c).every(p => p.includes('PROBELAUF')), true)
  pruefe('c) Probelauf: bis zu 1 Reserve, der Finder liefert bis zu 3 Kandidaten', [(mit(c, 'auswahl')[0] || { prompt: '' }).prompt.includes('plus bis zu 1 Reserve'), finder(c).map(a => a.prompt.includes('Liefere bis zu 3 Kandidaten'))], [true, [true]])

  // d) Jahreswechsel und Saison je Stichtag
  const j = await lauf({ datum: '2027-01-05', scratch: '/tmp/x' })
  pruefe('d) 05.01.2027 → «seit 2026-12-22», Runde «Index-Runde 05.01.»', [finder(j).every(a => a.prompt.includes('seit 2026-12-22')), (j.rueckgabe || {}).runde], [true, 'Index-Runde 05.01.'])
  const sai = {}
  for (const d of ['2026-12-20', '2026-12-21', '2027-01-09', '2027-01-10']) sai[d] = saison(await lauf({ datum: d, scratch: '/tmp/x' }))
  pruefe('d) 20.12. nennt «Advent» (und beginnt nicht mit Silvester)', [sai['2026-12-20'].includes('Advent'), sai['2026-12-20'].startsWith('Silvester')], [true, false])
  pruefe('d) 21.12. beginnt mit «Silvester» (ohne Advent)', [sai['2026-12-21'].startsWith('Silvester'), sai['2026-12-21'].includes('Advent')], [true, false])
  pruefe('d) 09.01. nennt «Neujahrsvorsätze» ohne «Bestellfrist» und ohne «Lieferzeit CN→CH»', [sai['2027-01-09'].includes('Neujahrsvorsätze'), sai['2027-01-09'].includes('Bestellfrist'), sai['2027-01-09'].includes('Lieferzeit CN→CH'), sai['2027-01-09'].startsWith('Valentinstag')],
    [true, false, false, false])
  pruefe('d) 10.01. beginnt mit «Valentinstag»', sai['2027-01-10'].startsWith('Valentinstag'), true)
  pruefe('d) 20.12. nennt «Black Friday» nicht mehr (vorbei; Befund 21.12.)', sai['2026-12-20'].includes('Black Friday'), false)
  // Jede Schwelle der Saison-Tabelle: der Tag selbst beginnt mit dem Merkmal seines Zweigs, der Vortag mit dem des nächstälteren (feste Merkmale, nicht aus
  // dem Skript gelesen). So fällt ein vertauschter Text, ein toter Zweig (Reihenfolge) und eine verschobene Schwelle auf — vorher war nur 21.12./10.01. geprüft.
  const SAISON_SOLL = [['12-21', 'Silvester/Neujahr'], ['12-01', 'Advent, Weihnachtsgeschenke'], ['11-01', 'Black Friday/Cyber Monday'], ['09-16', 'Herbst, Halloween-Deko'],
    ['08-02', 'Schulanfang'], ['06-21', 'Sommerferien'], ['05-11', 'Sommer, Bademode'], ['03-21', 'Frühling, Garten/Balkon, Ostern'], ['02-11', 'Frühling, Ostern-Vorlauf'], ['01-10', 'Valentinstag']]
  const SAISON_REST = 'Neujahrsvorsätze'
  pruefe('d) jedes Saison-Merkmal ist eindeutig (keines ist der Anfang eines anderen)', SAISON_SOLL.map(x => x[1]).concat(SAISON_REST).filter((x, i, l) => l.some((y, k) => k !== i && y.startsWith(x))), [])
  for (let i = 0; i < SAISON_SOLL.length; i++) {
    const [md, merkmal] = SAISON_SOLL[i]
    const davor = i + 1 < SAISON_SOLL.length ? SAISON_SOLL[i + 1][1] : SAISON_REST
    const [mm, tt] = md.split('-').map(Number)
    const vortag = new Date(Date.UTC(2027, mm - 1, tt) - 86400000).toISOString().slice(0, 10)
    const am = saison(await lauf({ datum: '2027-' + md, scratch: '/tmp/x' })), vor = saison(await lauf({ datum: vortag, scratch: '/tmp/x' }))
    pruefe(`d) Saison ${md.slice(3)}.${md.slice(0, 2)}.: beginnt mit «${merkmal}», der Vortag mit «${davor}»`, [am.startsWith(merkmal), vor.startsWith(davor)], [true, true])
  }
  for (const [d, seit] of [['2028-03-01', '2028-02-16'], ['2027-03-01', '2027-02-15'], ['2028-01-10', '2027-12-27']]) {
    const l = await lauf({ datum: d, scratch: '/tmp/x' })
    pruefe(`d) ${d} → «seit ${seit}» (Monats-, Jahres-, Schaltjahrgrenze)`, finder(l).length > 0 && finder(l).every(a => a.prompt.includes('seit ' + seit)), true)
  }

  // e) saison, hinweise, runde aus args stehen wörtlich im Auftrag
  const e = await lauf({ datum: '2026-12-21', scratch: '/tmp/x', saison: 'SAISON-PROBE äöü «Fasnacht»', hinweise: 'HINWEIS-PROBE: Kollektion «x» gestern neu betextet', runde: 'Sonderrunde 7' })
  pruefe('e) args.saison steht wörtlich in jedem Auftrag und ersetzt die Automatik', [alleTexte(e).every(p => p.includes('Saison JETZT: SAISON-PROBE äöü «Fasnacht».')), alleTexte(e).some(p => p.includes('Silvester/Neujahr'))], [true, false])
  pruefe('e) args.hinweise steht wörtlich in jedem Auftrag', alleTexte(e).every(p => p.includes('HINWEIS-PROBE: Kollektion «x» gestern neu betextet')), true)
  pruefe('e) args.runde ersetzt den Rundennamen (Rückgabe und Aufträge)', [(e.rueckgabe || {}).runde, alleTexte(e).every(p => p.includes('«Sonderrunde 7»')), alleTexte(e).some(p => p.includes('Index-Runde 21.12.'))], ['Sonderrunde 7', true, false])
  pruefe('e) ohne args.hinweise steht keine Hinweis-Zeile im Auftrag', alleTexte(b).some(p => p.includes('Hinweise der Sitzung')), false)

  // f) kein fest verdrahtetes Datum, kein Pfad vom Handlauf
  pruefe('f) Lauf 21.12.: ISO-Daten in allen Aufträgen nur Stichtag und Stichtag − 14', treffer(b, /20\d\d-\d\d-\d\d/g), ['2026-12-07', '2026-12-21'])
  pruefe('f) Lauf 21.12.: «TT.12.» nur im Rundennamen', treffer(b, /\d\d\.12\./g), ['21.12.'])
  const m = await lauf({ datum: '2027-03-15', scratch: '/tmp/y' })
  pruefe('f) Lauf 15.03.2027: ISO-Daten nur Stichtag und Stichtag − 14, kein «TT.12.», kein «2026»', [treffer(m, /20\d\d-\d\d-\d\d/g), treffer(m, /\d\d\.12\./g), alleTexte(m).some(p => p.includes('2026'))], [['2027-03-01', '2027-03-15'], [], false])
  // Advent-Zweig (01.11.–20.12.): sein Saisontext nennt mit Absicht die Schwelle «ab ~10.12.» (ab dann zählen Geschenkkarte, Winter, Silvester). Das ist das EINZIGE
  // feste Datum im Auftrag; jedes weitere «TT.12.» wäre ein fest verdrahtetes Rundendatum (die erste Fassung dieses Tests sah den Zweig gar nicht an).
  const adv = await lauf({ datum: '2026-12-20', scratch: '/tmp/x' })
  pruefe('f) Lauf 20.12. (Advent-Zweig): ISO-Daten nur Stichtag und Stichtag − 14; «TT.12.» nur Rundenname 20.12. und die Saisonschwelle 10.12.',
    [treffer(adv, /20\d\d-\d\d-\d\d/g), treffer(adv, /\d\d\.12\./g)], [['2026-12-06', '2026-12-20'], ['10.12.', '20.12.']])
  pruefe('f) kein Auftrag nennt einen Pfad unter scratchpad/index2', [...alleTexte(b), ...alleTexte(c), ...alleTexte(m), ...alleTexte(adv)].some(p => p.includes('scratchpad/index2')), false)

  // g) Deckel: viele Kandidaten → gekappt, kein Finder verdrängt, im Log gesagt
  const g = await lauf({ datum: '2026-12-21', scratch: '/tmp/x' }, { kandidaten: 10 })
  const geprueft = alleTexte(g).filter((p, i) => /^google-/.test(labels(g)[i])).flatMap(p => p.slice(p.lastIndexOf('Adressen:')).match(/https:\/\/luxestyle\.ch\/\S+/g) || [])
  pruefe('g) 28 Kandidaten → 24 bei Google geprüft in 3 Paketen, je Finder 8, Log nennt die 4 gekappten',
    [geprueft.length, labels(g).filter(x => /^google-/.test(x)).length, ['bestand', 'neu', 'saison'].map(k => geprueft.filter(u => u.includes(`-${k}-`)).length), g.logs.some(x => /Deckel 24: 4 Kandidaten nicht bei Google geprüft/.test(x))], [24, 3, [8, 8, 8], true])
  const gp = await lauf({ datum: '2026-12-21', scratch: '/tmp/x', probe: true }, { kandidaten: 6 })
  pruefe('g) Probelauf: 6 Kandidaten → 4 geprüft, Log nennt die 2 gekappten', [(gp.rueckgabe || {}).kandidatenZahl, gp.logs.some(x => /Deckel 4: 2 Kandidaten/.test(x))], [4, true])

  // h) ausgefallene Agenten und fremde Adressen
  const h1 = await lauf({ datum: '2026-12-21', scratch: '/tmp/x' }, { ersatz: label => (label.startsWith('finder-') ? null : undefined) })
  pruefe('h) alle Finder ohne Ergebnis → Rückgabe «keine Kandidaten gefunden», kein Google-Auftrag, keine Auswahl', [h1.ok, (h1.rueckgabe || {}).fehler, labels(h1).filter(x => !x.startsWith('finder-'))], [true, 'keine Kandidaten gefunden', []])
  const h2 = await lauf({ datum: '2026-12-21', scratch: '/tmp/x' }, { ersatz: label => (label === 'finder-neu' ? null : undefined) })
  pruefe('h) ein Finder ohne Ergebnis → der Lauf geht weiter und sagt es im Log', [h2.ok, (h2.rueckgabe || {}).kandidatenZahl, h2.logs.some(x => /Finder neu: kein Ergebnis/.test(x)), mit(h2, 'pruefer').length], [true, 5, true, 1])
  const h3 = await lauf({ datum: '2026-12-21', scratch: '/tmp/x' }, { ersatz: label => (label === 'auswahl' ? null : undefined) })
  pruefe('h) Auswahl ohne Ergebnis → Rückgabe mit fehler, kein Prüfer', [h3.ok, typeof (h3.rueckgabe || {}).fehler, mit(h3, 'pruefer').length], [true, 'string', 0])
  const fremd = { kandidaten: [{ url: 'https://example.com/collections/fremd', art: 'kollektion', grund: 'x' }, { url: 'https://luxestyle.ch/cart', art: 'seite', grund: 'x' }, { url: 'collections/ohne-host', art: 'kollektion', grund: 'x' }] }
  const h4 = await lauf({ datum: '2026-12-21', scratch: '/tmp/x' }, { ersatz: label => (label === 'finder-bestand' ? fremd : undefined) })
  const h4google = alleTexte(h4).filter((p, i) => /^google-/.test(labels(h4)[i])).map(p => p.slice(p.lastIndexOf('Adressen:'))).join('\n')
  pruefe('h) fremder Host und Nicht-Inhaltsseite fallen heraus, ein blosser Pfad bekommt den Host', [h4google.includes('example.com'), h4google.includes('luxestyle.ch/cart'), h4google.includes('https://luxestyle.ch/collections/ohne-host')], [false, false, true])
  const h5 = await lauf({ datum: '2026-12-21', scratch: '/tmp/x' }, { ersatz: label => (label.startsWith('google-') ? null : undefined) })
  pruefe('h) alle Google-Pakete ohne Ergebnis (OpenSEO fehlt) → Rückgabe mit fehler, keine Auswahl, kein Prüfer', [h5.ok, typeof (h5.rueckgabe || {}).fehler, mit(h5, 'auswahl').length, mit(h5, 'pruefer').length], [true, 'string', 0, 0])
  const h6 = await lauf({ datum: '2026-12-21', scratch: '/tmp/x' }, { ersatz: label => (label === 'pruefer' ? null : undefined) })
  pruefe('h) Prüfer ohne Ergebnis → Rückgabe mit fehler (nie «pruef: null» ohne fehler)', [h6.ok, typeof (h6.rueckgabe || {}).fehler, mit(h6, 'pruefer').length], [true, 'string', 1])
  const h7 = await lauf({ datum: '2026-12-21', scratch: '/tmp/x' }, { ersatz: label => (label === 'auswahl' ? { pfad: '/tmp/x/anders.json', top10: [{ url: 'https://luxestyle.ch/collections/a', label: 'A' }] } : undefined) })
  pruefe('h) Auswahl schrieb eine andere Datei als «datei» → Rückgabe mit fehler, kein Prüfer', [h7.ok, typeof (h7.rueckgabe || {}).fehler, mit(h7, 'pruefer').length], [true, 'string', 0])
  const h8 = await lauf({ datum: '2026-12-21', scratch: '/tmp/x' }, { ersatz: label => (label === 'pruefer' ? { ok: true, pfad: '/tmp/x/anders.json', top10: [] } : undefined) })
  pruefe('h) Prüfer prüfte eine andere Datei als «datei» → Rückgabe mit fehler', [h8.ok, typeof (h8.rueckgabe || {}).fehler], [true, 'string'])
  pruefe('h) der Prüfer bekommt «datei» (nicht einen Pfad aus der Meldung der Auswahl)', (mit(b, 'pruefer')[0] || { prompt: '' }).prompt.includes('geschrieben: /tmp/x/auswahl.json. Ihre Meldung'), true)
  const formen = { kandidaten: ['luxestyle.ch/collections/ohne-schema', 'www.luxestyle.ch/collections/www-ohne-schema', 'HTTPS://LUXESTYLE.CH/Collections/gross', 'http://luxestyle.ch/products/http-alt',
    '/de/collections/sprache', 'https://luxestyle.ch.example.com/collections/fremd-host'].map(url => ({ url, art: 'kollektion', grund: 'x' })) }
  const h9 = await lauf({ datum: '2026-12-21', scratch: '/tmp/x' }, { ersatz: label => (label === 'finder-bestand' ? formen : undefined) })
  const h9google = alleTexte(h9).filter((p, i) => /^google-/.test(labels(h9)[i])).map(p => p.slice(p.lastIndexOf('Adressen:'))).join('\n').split('\n')
  pruefe('h) Adressformen ohne Schema, mit www, in Grossbuchstaben, mit http → bereinigt bei Google',
    ['https://luxestyle.ch/collections/ohne-schema', 'https://luxestyle.ch/collections/www-ohne-schema', 'https://luxestyle.ch/collections/gross', 'https://luxestyle.ch/products/http-alt'].map(u => h9google.includes(u)), [true, true, true, true])
  pruefe('h) Sprachpfad und fremder Host fallen heraus — das Log nennt jede verworfene Adresse',
    [h9google.some(u => u.includes('sprache') || u.includes('example.com')), ['/de/collections/sprache', 'luxestyle.ch.example.com/collections/fremd-host'].map(u => h9.logs.some(x => x.includes('verworfen') && x.includes(u)))], [false, [true, true]])
  return { fehler, faelle }
}

/** Gegenprobe: jedes dieser verschlechterten Skripte MUSS bei den Erwartungen auffallen. [Name, Muster (genau 1× im Skript), Ersatz] */
const VERSCHLECHTERT = [
  ['Datumsprüfung ausgebaut', String.raw`if (!/^\d{4}-\d{2}-\d{2}$/.test(DATUM)) return { fehler: 'args.datum fehlt oder ist nicht JJJJ-MM-TT' }`, ''],
  ['Scratch-Prüfung ausgebaut', "if (!SCRATCH.startsWith('/')) return { fehler: 'args.scratch fehlt (absoluter Pfad eines Arbeitsordners)' }", ''],
  ['Fenster 13 statt 14 Tage', '- 14 * 86400000', '- 13 * 86400000'],
  ['Silvester-Zweig erst ab 22.12.', 'md >= 1221 ?', 'md >= 1222 ?'],
  ['Valentinstag-Zweig erst ab 11.01.', 'md >= 110 ?', 'md >= 111 ?'],
  ['Valentinstag-Zweig schon ab 09.01.', 'md >= 110 ?', 'md >= 109 ?'],
  ['Probelauf mit allen drei Findern', 'PROBE ? ALLE_FINDER.slice(0, 1) : ALLE_FINDER', 'ALLE_FINDER'],
  ['Probelauf wählt 3 statt 2 Adressen', 'const ZAHL = PROBE ? 2 : 10', 'const ZAHL = PROBE ? 3 : 10'],
  ['Probelauf schreibt in die echte auswahl.json', "(PROBE ? '/auswahl_probe.json' : '/auswahl.json')", "'/auswahl.json'"],
  ['fest verdrahtetes Datum im Auftrag', 'Datum der Runde: ${DATUM}', 'Datum der Runde: 2026-12-21'],
  ['fest verdrahteter Rundenname «21.12.»', "String(A.runde || ('Index-Runde ' + String(TT).padStart(2, '0') + '.' + String(MM).padStart(2, '0') + '.'))", "String(A.runde || 'Index-Runde 21.12.')"],
  ['fest verdrahtetes Rundendatum im Advent-Text', 'ab ~10.12. zählen vor allem', 'ab ~10.12. (Runde 18.12.) zählen vor allem'],
  ['Ausschlussliste vom Handlauf (scratchpad/index2)', "const LISTE = SCRATCH + '/ausschluss.tsv'", "const LISTE = '/tmp/claude-0/sitzung/scratchpad/index2/ausschluss.tsv'"],
  ['args.saison wird übergangen', 'const SAISON = String(A.saison || SAISON_AUTO)', 'const SAISON = String(SAISON_AUTO)'],
  ['args.hinweise wird übergangen', 'const HINWEISE = A.hinweise ?', 'const HINWEISE = false ?'],
  ['args.runde wird übergangen', "String(A.runde || ('Index-Runde '", "String(('Index-Runde '"],
  ['Skript benutzt die aktuelle Zeit (Date.now)', 'Date.UTC(JJ, MM - 1, TT)', 'Date.now()'],
  ['Auswahl ohne Schema', "{ label: 'auswahl', phase: 'Auswahl', schema: AUSW }", "{ label: 'auswahl', phase: 'Auswahl' }"],
  ['Phase heisst anders als in meta', "phase('Prüfen')", "phase('Pruefung')"],
  ['Deckel ausser Kraft', 'const DECKEL = PROBE ? 4 : 24', 'const DECKEL = PROBE ? 400 : 2400'],
  ['fremde Adressen gehen durch', String.raw`if (!u || !/^https:\/\/luxestyle\.ch\/(collections|products|blogs|pages)\//.test(u)) {`, 'if (!u) {'],
  ['verworfene Adressen ohne Log-Zeile', "log(`Finder ${FINDER[i].key}: Adresse verworfen", "(() => {})(`Finder ${FINDER[i].key}: Adresse verworfen"],
  ['Host ohne Schema wird nicht erkannt', String.raw`.replace(/^(?:www\.)?luxestyle\.ch(?=\/|$)/i, '')`, ''],
  ['Schema/Host in Grossbuchstaben werden nicht erkannt', String.raw`luxestyle\.ch(?=\/|$)/i, '').replace(`, String.raw`luxestyle\.ch(?=\/|$)/, '').replace(`],
  ['Typ-Segment in Grossbuchstaben bleibt (/Collections/…)', ".replace(/^(collections|products|blogs|pages)\\//i, m => m.toLowerCase())", ''],
  ['Kalenderprüfung ausgebaut (30.02. läuft durch)', "if (KALENDER.getUTCFullYear() !== JJ || KALENDER.getUTCMonth() !== MM - 1 || KALENDER.getUTCDate() !== TT) return { fehler: `args.datum ${DATUM} ist kein Kalendertag` }", ''],
  ['probe als Text startet eine volle Runde', "if (A.probe !== undefined && A.probe !== null && typeof A.probe !== 'boolean') return { fehler: 'args.probe muss true oder false sein (JSON-Wahrheitswert, kein Text)' }", ''],
  ['Auswahl-Pfad wird nicht mit «datei» verglichen', "if (auswahl.pfad !== DATEI) return { fehler: `Auswahl schrieb ${auswahl.pfad} statt ${DATEI}`, auswahl, datum: DATUM, runde: RUNDE, probe: PROBE }", ''],
  ['Prüfer ohne Ergebnis läuft durch', "if (!pruef || pruef.pfad !== DATEI) return { fehler: pruef ? `Prüfer prüfte ${pruef.pfad} statt ${DATEI}` : 'Prüfer ohne Ergebnis', datei: DATEI, auswahl, pruef, datum: DATUM, runde: RUNDE, probe: PROBE }", ''],
  ['ohne Google-Status läuft die Auswahl weiter', "if (!status.size) return { fehler: 'Google-Status: kein Paket lieferte ein Ergebnis (OpenSEO inspect_urls?) — ohne Google-Status keine Auswahl', kandidatenZahl: kandidaten.length, datum: DATUM, runde: RUNDE, probe: PROBE }", ''],
  ['Reserve 50 statt 5', 'const RESERVE = PROBE ? 1 : 5', 'const RESERVE = PROBE ? 1 : 50'],
  ['Probelauf-Reserve 3 statt 1', 'const RESERVE = PROBE ? 1 : 5', 'const RESERVE = PROBE ? 3 : 5'],
  ['je Finder 100 statt 10', 'const JE_FINDER = PROBE ? 3 : 10', 'const JE_FINDER = PROBE ? 3 : 100'],
  ['Probelauf: Finder liefert 10 statt 3', 'const JE_FINDER = PROBE ? 3 : 10', 'const JE_FINDER = PROBE ? 10 : 10'],
  ['Sperrklassen-Satz aus dem Kopf K gestrichen', 'Sperrklassen (Klingen/Messer, Erotik, Kostüme und Lizenzware, Tabak/Rauchzubehör, Waffenzubehör, Silber-Feingehalt-Schmuck auf Entwurf); ', ''],
  ['CH-Lager-Ausschluss aus dem Kopf K gestrichen', 'Ware ab Schweizer Lager (Plüsch, Bruder-Spielzeug, Kostüme; Tags profil-ch-lager/ch-lager/fortura, Kollektionen *-ch-lager — der Betreiber will sie nicht bewerben). ', ''],
  ['Ausschluss-Abgleich wieder per Teilstring (grep -F)', 'cut -f1 ${LISTE} | grep -Fx', 'grep -F'],
  ['Prüfer fragt Google nicht neu ab', 'b) Jede gewählte Adresse NEU bei Google abfragen', 'b) Die Google-Angaben der Auswahl übernehmen'],
  ['Prüfer prüft Sperrklassen und CH-Lager nicht', 'und keine Sperrklasse (Klingen, Erotik, Kostüme/Lizenz, Tabak, Waffenzubehör, Silber-Feingehalt) und keine CH-Lager-Werbung', 'und lesbar'],
  ['Thema-Deckel aus der Auswahl gestrichen', 'höchstens DREI Adressen desselben Themas; ', ''],
  ['Google-Paket ohne 4er-Grenze', 'HÖCHSTENS 4 Adressen je Aufruf (also mehrere Aufrufe nacheinander)', 'alle Adressen in einem Aufruf'],
  ['Berichte wieder nach Dateidatum (ls -t)', "git log --since=${SEIT} --name-only --format= -- 'dropship/*.md' | sort -u", 'ls -t dropship/*.md | head -40'],
  ['ohne Kandidaten läuft es weiter', "if (!kandidaten.length) return { fehler: 'keine Kandidaten gefunden', datum: DATUM, runde: RUNDE, probe: PROBE }", ''],
  ['ohne Auswahl läuft es weiter', "if (!auswahl || !auswahl.pfad) return { fehler: 'Auswahl ohne Ergebnis', geprueft, datum: DATUM, runde: RUNDE, probe: PROBE }", ''],
  ['Prüfer darf schreiben', 'NICHT --schreiben aufrufen. ', ''],
]

const MINI = "export const meta = { name: 'mini', description: 'Probe', phases: [{ title: 'A', detail: 'a' }, { title: 'B', detail: 'b' }] }\n"

async function selbsttest() {
  const fehler = []
  let faelle = 0
  const pruefe = (name, ist, soll) => { faelle++; if (JSON.stringify(ist) !== JSON.stringify(soll)) fehler.push(`${name}: ${JSON.stringify(ist)} ≠ ${JSON.stringify(soll)}`) }
  const mini = (rumpf, args, e) => trockenlauf(MINI + rumpf, args, e)
  const kurz = l => [l.ok, l.ok ? l.rueckgabe : l.fehler.slice(0, 200)]

  // 1) Das Werkzeug selbst an kleinen Skripten — je Schutzbedingung ein Fall, in dem nur sie entscheidet
  pruefe('args kommen unverändert an, die Rückgabe unverändert zurück', kurz(await mini('return { bekommen: args }', { a: [1, 2], b: 'x' })), [true, { bekommen: { a: [1, 2], b: 'x' } }])
  pruefe('Date.now() wirft', [(await mini('return Date.now()')).ok, /Date\.now\(\)/.test((await mini('return Date.now()')).fehler)], [false, true])
  pruefe('new Date() ohne Argument wirft', [(await mini('return new Date().getTime()')).ok, /new Date\(\) ohne Argument/.test((await mini('return new Date().getTime()')).fehler)], [false, true])
  pruefe('new Date(zahl) und Date.UTC bleiben erlaubt', kurz(await mini('return new Date(Date.UTC(2026, 11, 21) - 14 * 86400000).toISOString().slice(0, 10)')), [true, '2026-12-07'])
  pruefe('Math.random() wirft', [(await mini('return Math.random()')).ok, /Math\.random\(\)/.test((await mini('return Math.random()')).fehler)], [false, true])
  pruefe('der Rest von Math bleibt', kurz(await mini('return Math.max(1, 2) + Math.floor(2.5)')), [true, 4])
  for (const [name, rumpf] of [['process.env', 'return process.env.HOME'], ['await import(\'node:fs\')', "const fs = await import('node:fs'); return typeof fs"],
    ['setTimeout', 'await new Promise(r => setTimeout(r, 1)); return 1'], ['performance.now()', 'return performance.now()'], ['crypto.randomUUID()', 'return crypto.randomUUID()'],
    ['globalThis.Date.now()', 'return globalThis.Date.now()'], ['globalThis.Math.random()', 'return globalThis.Math.random()'], ['globalThis.process', 'return globalThis.process.env.HOME'],
    ['require', "return require('node:fs')"], ['Buffer', "return Buffer.from('x')"]]) {
    const l = await mini(rumpf)
    pruefe(`${name} wirft «gesperrt» (keine Node.js-API, nichts Nicht-Deterministisches)`, [l.ok, /gesperrt/.test(l.fehler)], [false, true])
  }
  pruefe('globalThis.JSON und die übrigen Bausteine bleiben', kurz(await mini('return globalThis.JSON.stringify({ a: [1, 2] }) + String(globalThis.Array.isArray([]))')), [true, '{"a":[1,2]}true'])
  pruefe('ein «import(» in einem Text oder Kommentar ist kein import()', kurz(await mini("// import('node:fs')\nreturn 'kein import(x) hier'")), [true, 'kein import(x) hier'])
  const p = await mini("return await parallel([() => agent('eins', { label: 'x' }), async () => { throw new Error('kaputt') }, () => agent('drei', { label: 'z' })])")
  pruefe('parallel: ein werfender Thunk wird null, die anderen liefern, der Grund steht unter «verschluckt»', [p.ok, p.rueckgabe, p.verschluckt], [true, ['(Attrappe ohne Schema: x)', null, '(Attrappe ohne Schema: z)'], ['parallel: kaputt']])
  const pl = await mini("return await pipeline(['a', 'b'], (v, item, i) => v + i, (v, item, i) => { if (item === 'b') throw new Error('b fällt'); return v + '|' + item + '|' + i })")
  pruefe('pipeline: Stufen bekommen (vorher, Element, Index); eine werfende Stufe macht das Element null', [pl.ok, pl.rueckgabe, pl.verschluckt], [true, ['a0|a|0', null], ['pipeline: b fällt']])
  const schema = "{ type: 'object', properties: { liste: { type: 'array' }, n: { type: 'number' }, t: { type: 'string' }, ok: { type: 'boolean' }, o: { type: 'object', properties: { x: { type: 'string' } }, required: ['x'] }, frei: { type: 'string' } }, required: ['liste', 'n', 't', 'ok', 'o'] }"
  pruefe('unbekanntes Label mit Schema: das einfachste Objekt, das passt (nur Pflichtfelder)', kurz(await mini(`return await agent('x', { label: 'irgendwer', schema: ${schema} })`)), [true, { liste: [], n: 0, t: '', ok: true, o: { x: '' } }])
  pruefe('Schema ohne Objekt an der Wurzel wirft (wie die echte Laufzeit)', [(await mini("return await agent('x', { schema: { type: 'array' } })")).ok, /Wurzel/.test((await mini("return await agent('x', { schema: { type: 'array' } })")).fehler)], [false, true])
  const fremdPflicht = await mini("return await agent('x', { schema: { type: 'object', properties: { a: { type: 'string' } }, required: ['a', 'b'] } })")
  pruefe('Schema, das ein Feld verlangt, das es nicht beschreibt, wirft', [fremdPflicht.ok, /verlangt b/.test(fremdPflicht.fehler)], [false, true])
  const schief = await mini("return await agent('x', { label: 'finder-a', schema: { type: 'object', properties: { kandidaten: { type: 'array' } }, required: ['kandidaten'] } })", undefined, { ersatz: () => ({ kandidaten: 'falsch' }) })
  pruefe('eine Attrappen-Antwort, die nicht zum Schema passt, fällt auf', [schief.ok, /nicht schema-konform: antwort\.kandidaten: string statt array/.test(schief.fehler)], [false, true])
  pruefe('Ersatz-Antwort null = ausgefallener Agent (kein Schema-Fehler)', kurz(await mini("return await agent('x', { label: 'finder-a', schema: { type: 'object', properties: { kandidaten: { type: 'array' } }, required: ['kandidaten'] } })", undefined, { ersatz: () => null })), [true, null])
  const ph = await mini("phase('A'); await agent('p1', { label: 'eins' }); await agent('p2', { label: 'zwei', phase: 'B' }); phase('C'); await agent('p3'); log('fertig'); return 1")
  pruefe('Phase: opts.phase gewinnt gegen phase(); Label ohne Angabe wird nummeriert; Phase ohne meta-Eintrag fällt auf; log wird aufgezeichnet',
    [ph.agenten.map(a => [a.label, a.phase]), ph.phasen, ph.phasenOhneMeta, ph.logs], [[['eins', 'A'], ['zwei', 'B'], ['agent-3', 'C']], ['A', 'C'], ['C'], ['fertig']])
  pruefe('budget wie ohne Token-Ziel', kurz(await mini('return [budget.total, budget.spent(), budget.remaining() === Infinity]')), [true, [null, 0, true]])
  pruefe('agent ohne Prompt wirft', [(await mini("return await agent('', { label: 'leer' })")).ok, (await mini('return await agent(undefined)')).ok], [false, false])
  const viele = await mini("while (true) await agent('x')")
  pruefe('mehr als 1000 Agenten: Abbruch statt Endlosschleife', [viele.ok, viele.agenten.length, /mehr als 1000 Agenten/.test(viele.fehler)], [false, 1000, true])
  pruefe('ein werfendes Skript: ok false mit der Meldung', kurz(await mini("throw new Error('Skript kaputt')")), [false, 'Skript kaputt'])
  pruefe('Syntaxfehler (TypeScript-Annotation): ok false «Syntaxfehler»', [(await mini('const x: string = 1; return x')).ok, (await mini('const x: string = 1; return x')).fehler.startsWith('Syntaxfehler im Skript')], [false, true])
  for (const [name, quelle, muster] of [
    ['ohne meta', "return 1", /beginnt nicht mit/],
    ['meta nicht am Anfang', "const x = 1\nexport const meta = { name: 'a', description: 'b' }\nreturn x", /beginnt nicht mit/],
    ['meta zweimal', "export const meta = { name: 'a', description: 'b' }\nexport const meta = { name: 'c', description: 'd' }\nreturn 1", /steht 2×/],
    ['meta mit Variable', "export const meta = { name: NAME, description: 'b' }\nreturn 1", /kein reines Literal/],
    ['meta mit Aufruf', "export const meta = { name: 'a'.trim(), description: 'b' }\nreturn 1", /kein reines Literal/],
    ['meta mit Template', "export const meta = { name: `a${1}`, description: 'b' }\nreturn 1", /kein reines Literal/],
    ['meta ohne description', "export const meta = { name: 'a' }\nreturn 1", /Pflichtfeld description/],
    ['meta.phases ohne title', "export const meta = { name: 'a', description: 'b', phases: [{ detail: 'x' }] }\nreturn 1", /phases muss/],
    ['meta ohne schliessende Klammer', "export const meta = { name: 'a', description: 'b'\nreturn 1", /schliessende Klammer/]]) {
    const l = await trockenlauf(quelle)
    pruefe(`meta: ${name} → ok false mit Grund, nichts ausgeführt`, [l.ok, muster.test(l.fehler), l.agenten.length], [false, true, 0])
  }
  const mitKommentar = await trockenlauf("export const meta = {\n  name: 'k', // Name {mit Klammer}\n  description: 'Text mit } und { und \\' darin', /* noch { eine */\n  phases: [{ title: 'A', detail: 'args: {datum: \"JJJJ\"}' }],\n}\nphase('A'); return meta.name")
  pruefe('meta mit Kommentaren und Klammern in Texten wird richtig gelesen; das Skript sieht sein meta', kurz(mitKommentar), [true, 'k'])

  const tmp = realpathSync(mkdtempSync(join(tmpdir(), 'workflow_trockenlauf_test_')))
  try {
    // workflow(): eine Ebene tief
    const kindPfad = join(tmp, 'kind.js'), enkelPfad = join(tmp, 'enkel.js')
    writeFileSync(kindPfad, "export const meta = { name: 'kind', description: 'Kind' }\nreturn { vomKind: args.zahl * 2, antwort: await agent('k', { label: 'kindagent' }) }")
    writeFileSync(enkelPfad, `export const meta = { name: 'enkel', description: 'ruft selbst workflow()' }\nreturn await workflow({ scriptPath: ${JSON.stringify(kindPfad)} }, { zahl: 1 })`)
    const w = await mini(`return await workflow({ scriptPath: ${JSON.stringify(kindPfad)} }, { zahl: 21 })`)
    pruefe('workflow({scriptPath}): das Kind läuft mit seinen args, seine Agenten erscheinen mit «▸»', [w.ok, (w.rueckgabe || {}).vomKind, w.agenten.map(a => a.label)], [true, 42, ['▸ kindagent']])
    const w2 = await mini(`return await workflow({ scriptPath: ${JSON.stringify(enkelPfad)} }, {})`)
    pruefe('workflow() im Kind wirft (nur eine Ebene)', [w2.ok, /nur eine Ebene/.test(w2.fehler)], [false, true])
    pruefe('workflow(name) wirft: gespeicherte Workflows kennt der Trockenlauf nicht', [(await mini("return await workflow('index-runde', {})")).ok], [false])

    // 2) Die festen Erwartungen an das echte Skript
    pruefe(`das Workflow-Skript liegt da (${STANDARD})`, existsSync(STANDARD), true)
    const quelle = existsSync(STANDARD) ? readFileSync(STANDARD, 'utf8') : MINI + 'return 1'
    const echt = await erwartungen(quelle)
    faelle += echt.faelle
    fehler.push(...echt.fehler.map(f => 'index-runde.js · ' + f))

    // 3) Gegenprobe: jedes verschlechterte Skript muss auffallen (sonst wäre «alles grün» oben kein Befund)
    for (const [name, alt, neu] of VERSCHLECHTERT) {
      const n = quelle.split(alt).length - 1
      if (n !== 1) { pruefe(`Gegenprobe «${name}»: das Muster steht genau 1× im Skript (Skript umgebaut? dann VERSCHLECHTERT in tools/workflow_trockenlauf.mjs nachziehen)`, n, 1); continue }
      const erg = await erwartungen(quelle.replace(alt, () => neu))
      pruefe(`Gegenprobe «${name}»: die Erwartungen schlagen an`, erg.fehler.length > 0, true)
    }

    // 3b) Saison-Gegenproben, aus der Tabelle des Skripts erzeugt (die Erwartungen selbst stehen fest in erwartungen(), Liste SAISON_SOLL):
    //     Texte benachbarter Zweige getauscht, Reihenfolge benachbarter Zweige getauscht (toter Zweig), jede Schwelle einen Tag später
    const zweige = [...quelle.matchAll(/^  md >= (\d+) \? ('(?:[^'\\\n]|\\.)*') :$/gm)]
    pruefe('Saison-Tabelle des Skripts gelesen: 10 Zeilen «  md >= N ? \'…\' :»', zweige.length, 10)
    const rest = zweige.length ? (new RegExp('^' + zweige[zweige.length - 1][0].replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\n(  (\'(?:[^\'\\\\\\n]|\\\\.)*\'))$', 'm').exec(quelle)) : null
    pruefe('Saison-Tabelle des Skripts: der Rest-Zweig steht direkt darunter', !!rest, true)
    const varianten = []
    for (let i = 0; i + 1 < zweige.length; i++) {
      const [a, z] = [zweige[i], zweige[i + 1]]
      varianten.push([`Saison: Texte ${a[1]} ↔ ${z[1]} getauscht`, a[0] + '\n' + z[0], `  md >= ${a[1]} ? ${z[2]} :\n  md >= ${z[1]} ? ${a[2]} :`])
      varianten.push([`Saison: Reihenfolge ${a[1]}/${z[1]} getauscht (toter Zweig)`, a[0] + '\n' + z[0], z[0] + '\n' + a[0]])
    }
    if (zweige.length && rest) {
      const l = zweige[zweige.length - 1]
      varianten.push([`Saison: Texte ${l[1]} ↔ Rest getauscht`, l[0] + '\n' + rest[1], `  md >= ${l[1]} ? ${rest[2]} :\n  ${l[2]}`])
    }
    for (const z of zweige) varianten.push([`Saison: Schwelle ${z[1]} einen Tag später`, z[0], z[0].replace(`md >= ${z[1]} ?`, `md >= ${Number(z[1]) + 1} ?`)])
    for (const [name, alt, neu] of varianten) {
      const n = quelle.split(alt).length - 1
      if (n !== 1) { pruefe(`Gegenprobe «${name}»: das Muster steht genau 1× im Skript`, n, 1); continue }
      const erg = await erwartungen(quelle.replace(alt, () => neu))
      pruefe(`Gegenprobe «${name}»: die Erwartungen schlagen an`, erg.fehler.length > 0, true)
    }

    // 4) Kopie an einem anderen Pfad: sie nimmt das Skript neben SICH bzw. das umgelenkte, nicht das echte Repo
    const baum = join(tmp, 'anderer_pfad'), kopie = join(baum, 'tools', 'workflow_trockenlauf.mjs')
    mkdirSync(join(baum, 'tools'), { recursive: true })
    mkdirSync(join(baum, '.claude', 'workflows'), { recursive: true })
    copyFileSync(fileURLToPath(import.meta.url), kopie)
    writeFileSync(join(baum, '.claude', 'workflows', 'index-runde.js'), quelle.replace("('Index-Runde ' + ", () => "('KOPIE-Runde ' + "))
    const umgelenkt = join(tmp, 'umgelenkt')
    mkdirSync(join(umgelenkt, '.claude', 'workflows'), { recursive: true })
    writeFileSync(join(umgelenkt, '.claude', 'workflows', 'index-runde.js'), quelle.replace("('Index-Runde ' + ", () => "('UMGELENKT-Runde ' + "))
    const starte = (argv, repo) => {
      const env = { ...process.env }
      delete env.INDEX_RUNDE_REPO
      if (repo !== undefined) env.INDEX_RUNDE_REPO = repo
      const k = spawnSync(process.execPath, [kopie, ...argv], { encoding: 'utf8', env, cwd: tmp, timeout: 120000 })
      let json = null
      try { json = JSON.parse(k.stdout) } catch { /* Textausgabe */ }
      return { rc: k.status, out: k.stdout, err: k.stderr, json }
    }
    const args = JSON.stringify({ datum: '2026-12-21', scratch: '/tmp/x' })
    const k1 = starte(['--args', args, '--json'])
    pruefe('Kopie ohne Umlenkung: nimmt das Skript neben sich (anderer Pfad)', [k1.rc, ((k1.json || {}).rueckgabe || {}).runde, (k1.json || {}).skript], [0, 'KOPIE-Runde 21.12.', join(baum, '.claude', 'workflows', 'index-runde.js')])
    const k2 = starte(['--args=' + args, '--json'], umgelenkt)
    pruefe('Kopie mit INDEX_RUNDE_REPO: nimmt das umgelenkte Skript', [k2.rc, ((k2.json || {}).rueckgabe || {}).runde], [0, 'UMGELENKT-Runde 21.12.'])
    const k2b = starte(['--args', args, '--json'], '')
    pruefe('leeres INDEX_RUNDE_REPO zählt wie nicht gesetzt', [k2b.rc, ((k2b.json || {}).rueckgabe || {}).runde], [0, 'KOPIE-Runde 21.12.'])
    const k3 = starte([kindPfad, '--args', '{"zahl": 4}', '--json'], umgelenkt)
    pruefe('ein genanntes Skript gewinnt gegen den Standard', [k3.rc, ((k3.json || {}).rueckgabe || {}).vomKind, ((k3.json || {}).meta || {}).name], [0, 8, 'kind'])
    const k4 = starte(['--args', args, '--zeige-prompts'])
    pruefe('Textausgabe: Kopfzeile, Agentenzahl, Rückgabe und mit --zeige-prompts die Aufträge im Wortlaut',
      [k4.rc, k4.out.startsWith('TROCKENLAUF '), /\nAgenten: 6\n/.test(k4.out), k4.out.includes('"runde": "KOPIE-Runde 21.12."'), k4.out.includes('AUFTRAG Finder BESTAND'), k4.out.includes('──────── Prompt 6 · pruefer [Prüfen] ────────')], [0, true, true, true, true, true])
    const k5 = starte(['--args', args])
    pruefe('ohne --zeige-prompts stehen die Aufträge nicht in der Ausgabe', [k5.rc, k5.out.includes('AUFTRAG Finder BESTAND')], [0, false])
    const k6 = starte(['--args', '{"datum": "2026-12-21"}', '--json'])
    pruefe('ein Skript, das selbst {fehler} zurückgibt, ist ein gelungener Lauf (Exit 0)', [k6.rc, typeof ((k6.json || {}).rueckgabe || {}).fehler, (k6.json || {}).agenten], [0, 'string', []])
    const kaputt = join(tmp, 'kaputt.js')
    writeFileSync(kaputt, MINI + "throw new Error('Absicht')")
    pruefe('ein werfendes Skript endet mit Exit 1 und sagt warum', [starte([kaputt]).rc, starte([kaputt]).out.includes('⚠️ ABBRUCH: Absicht')], [1, true])
    for (const [name, argv] of [['Skript fehlt', [join(tmp, 'gibt_es_nicht.js')]], ['--args ist kein JSON', ['--args', '{datum: ']], ['--args ohne Wert', ['--args']], ['unbekanntes Argument', ['--schreiben']],
      ['zwei Skripte', [kindPfad, kaputt]], ['--kandidaten zu klein', ['--kandidaten', '1']]]) {
      const k = starte(argv)
      pruefe(`Aufruf falsch (${name}) → Exit 2, nichts auf stdout, Grund auf stderr`, [k.rc, k.out, k.err.startsWith('TROCKENLAUF: ')], [2, '', true])
    }
    pruefe('--kandidaten 10 erreicht die Finder-Attrappen (28 → Deckel 24)', [((starte(['--args', args, '--json', '--kandidaten', '10']).json || {}).rueckgabe || {}).kandidatenZahl], [24])
  } finally {
    rmSync(tmp, { recursive: true, force: true })
  }

  if (fehler.length) {
    console.log(`FEHLER (${fehler.length} von ${faelle} Fällen):\n  ` + fehler.join('\n  '))
    return 1
  }
  console.log(`ALLES OK (${faelle} Fälle)`)
  return 0
}

const MARKE = '\n// ==== AB HIER NUR SELBSTTEST UND MUTATIONSPROBE'
const MUTATIONEN = [   // [Name, Muster (genau 1× im Programmcode über der Marke), Ersatz]
  ['Date.now() wird nicht gesperrt', "if (name === 'now') return", "if (name === 'jetzt') return"],
  ['process wird nicht gesperrt', "const GESPERRT = ['process', ", 'const GESPERRT = [ '],
  ['globalThis.Date wird nicht umgeleitet (globalThis.Date.now() geht durch)', "      if (name === 'Date') return zeit\n", ''],
  ['gesperrte Namen werfen erst beim Aufruf (process.env geht durch)', '{ get: wirf, apply: wirf,', '{ apply: wirf,'],
  ['import() wird nicht erkannt', "if (/\\bimport\\s*\\(/.test(ohneTexte(quelle))) throw", 'if (false) throw'],
  ['Texte und Kommentare zählen beim import()-Check mit (Fehlalarm)', 'if (/\\bimport\\s*\\(/.test(ohneTexte(quelle)))', 'if (/\\bimport\\s*\\(/.test(quelle))'],
  ['new Date() ohne Argument wird nicht gesperrt', 'if (a.length === 0) throw new Error', 'if (a.length === 99) throw new Error'],
  ['Math.random() wird nicht gesperrt', "if (name === 'random') return", "if (name === 'zufall') return"],
  ['parallel: ein Fehler reisst alles ab', "lauf.verschluckt.push('parallel: ' + text(err)); return null }", "lauf.verschluckt.push('parallel: ' + text(err)); throw err }"],
  ['parallel: der Grund wird nicht gezeigt', "lauf.verschluckt.push('parallel: ' + text(err)); return null }", 'return null }'],
  ['pipeline: ein Fehler reisst alles ab', "lauf.verschluckt.push('pipeline: ' + text(err)); return null }", "lauf.verschluckt.push('pipeline: ' + text(err)); throw err }"],
  ['pipeline: Stufen bekommen nur das vorherige Ergebnis', 'wert = await stufe(wert, item, index)', 'wert = await stufe(wert)'],
  ['Schema an der Wurzel wird nicht geprüft', "if (!schema || schema.type !== 'object' || !schema.properties || typeof schema.properties !== 'object') return", 'if (!schema) return'],
  ['required ⊄ properties wird nicht geprüft', 'return fremd.length ?', 'return false ?'],
  ['Attrappen-Antwort wird nicht gegen das Schema geprüft', 'if (maengel.length) throw new Error', 'if (false) throw new Error'],
  ['Schema-Prüfung der Antwort schaut nicht in Felder', "for (const [k, s] of Object.entries(schema.properties || {})) if (k in wert) m.push(...schemaMaengel(wert[k], s, `${wo}.${k}`))", ''],
  ['Minimalobjekt nimmt auch freiwillige Felder', '(schema.required || []).map(k => [k, ausSchema((schema.properties || {})[k])])', 'Object.keys(schema.properties || {}).map(k => [k, ausSchema((schema.properties || {})[k])])'],
  ['Ersatz-Antwort null gilt als Schema-Verstoss', 'if (antwort !== null && opts.schema) {', 'if (opts.schema) {'],
  ['opts.phase wird übergangen', 'phase: opts.phase || aktuell,', 'phase: aktuell,'],
  ['Phase ohne meta-Eintrag fällt nicht auf', 'if (name && !titel.has(name) && !lauf.phasenOhneMeta.includes(name)) lauf.phasenOhneMeta.push(name)', ''],
  ['Obergrenze für Agenten verschoben', 'if (lauf.agenten.length >= HOECHSTENS) throw new Error', 'if (lauf.agenten.length >= HOECHSTENS + 5) throw new Error'],
  ['leerer Prompt geht durch', "if (typeof prompt !== 'string' || !prompt.trim()) throw new Error", 'if (false) throw new Error'],
  ['meta darf irgendwo stehen', 'const kopf = /^\\s*export\\s+const\\s+meta\\s*=\\s*\\{/.exec(quelle)', 'const kopf = /export\\s+const\\s+meta\\s*=\\s*\\{/.exec(quelle)'],
  ['meta darf mehrfach stehen', 'if (anzahl !== 1) throw new Error', 'if (anzahl < 1) throw new Error'],
  ['meta muss kein reines Literal sein', 'if (rest) throw new Error', 'if (false) throw new Error'],
  ['meta: Pflichtfelder werden nicht geprüft', "for (const feld of ['name', 'description'])", 'for (const feld of [])'],
  ['meta.phases wird nicht geprüft', 'if (meta.phases !== undefined && !(Array.isArray(meta.phases)', 'if (false && !(Array.isArray(meta.phases)'],
  ['Klammern in Texten und Kommentaren zählen mit', "if (c === \"'\" || c === '\"' || c === '`') {", 'if (false) {'],
  ['workflow(): beliebig tief', "if (e.tiefe) throw new Error('workflow() in einem Kind-Workflow", "if (false) throw new Error('workflow() in einem Kind-Workflow"],
  ['workflow(): das Kind bekommt die args der Eltern', "readFileSync(ref.scriptPath, 'utf8'), kindArgs,", "readFileSync(ref.scriptPath, 'utf8'), args,"],
  ['Repo fest verdrahtet (Umlenkung wird ignoriert)', "const REPO = process.env.INDEX_RUNDE_REPO || resolve(HIER, '..')", "const REPO = '/home/user/aban-news-landing'"],
  ['Umlenkung INDEX_RUNDE_REPO wird nicht gelesen', "const REPO = process.env.INDEX_RUNDE_REPO || resolve(HIER, '..')", "const REPO = resolve(HIER, '..')"],
  ['leeres INDEX_RUNDE_REPO wird wörtlich genommen', "const REPO = process.env.INDEX_RUNDE_REPO || resolve(HIER, '..')", "const REPO = process.env.INDEX_RUNDE_REPO ?? resolve(HIER, '..')"],
  ['ein genanntes Skript wird übergangen', 'const pfad = o.pfad || STANDARD', 'const pfad = STANDARD'],
  ['ein werfendes Skript endet mit Exit 0', 'return lauf.ok ? 0 : 1', 'return 0'],
  ['Aufruf-Fehler endet mit Exit 1', "| --selbsttest | --mutation`)\n    return 2", "| --selbsttest | --mutation`)\n    return 1"],
  ['fehlendes Skript endet mit Exit 1', "(${err.code || text(err)})`)\n    return 2", "(${err.code || text(err)})`)\n    return 1"],
  ['--kandidaten erreicht die Attrappen nicht', 'await trockenlauf(quelle, o.args, { kandidaten: o.kandidaten })', 'await trockenlauf(quelle, o.args, {})'],
  ['--zeige-prompts zeigt nichts', "if (zeigePrompts) for (const a of lauf.agenten)", 'if (false) for (const a of lauf.agenten)'],
  ['Google-Attrappe meldet alles als indexiert', "coverageState: 'URL is unknown to Google', link:", "coverageState: 'Submitted and indexed', link:"],
  ['Finder-Attrappe liefert keine gemeinsame Adresse', "kandidaten.push({ url: 'https://luxestyle.ch/collections/trockenlauf-gemeinsam'", "if (false) kandidaten.push({ url: 'https://luxestyle.ch/collections/trockenlauf-gemeinsam'"],
]

async function mutation() {
  if (process.env.WORKFLOW_TROCKENLAUF_MUTATION) {
    console.log('MUTATIONSPROBE ABGELEHNT: verschachtelter Aufruf — nichts gestartet')
    return 2
  }
  const quelle = readFileSync(fileURLToPath(import.meta.url), 'utf8')
  if (quelle.split(MARKE).length !== 2) {
    console.log('MUTATIONSPROBE ROT: die Marke zwischen Programm und Selbsttest steht nicht genau 1× in der Datei')
    return 1
  }
  const [programm, rest] = quelle.split(MARKE)
  const tmp = mkdtempSync(join(tmpdir(), 'workflow_trockenlauf_mut_'))
  const env = { ...process.env, WORKFLOW_TROCKENLAUF_MUTATION: '1' }
  delete env.INDEX_RUNDE_REPO
  const selbsttestVon = (name, inhalt) => {
    const baum = join(tmp, name)
    mkdirSync(join(baum, 'tools'), { recursive: true })
    mkdirSync(join(baum, '.claude', 'workflows'), { recursive: true })
    copyFileSync(STANDARD, join(baum, '.claude', 'workflows', 'index-runde.js'))
    writeFileSync(join(baum, 'tools', 'workflow_trockenlauf.mjs'), inhalt)
    return spawnSync(process.execPath, [join(baum, 'tools', 'workflow_trockenlauf.mjs'), '--selbsttest'], { encoding: 'utf8', env, timeout: 300000 }).status
  }
  let erkannt = 0
  const ueber = []
  try {
    if (selbsttestVon('kontrolle', quelle) !== 0) {
      console.log('KONTROLLE ROT: die unveränderte Kopie an einem anderen Pfad besteht den Selbsttest nicht — Probe wertlos')
      return 1
    }
    MUTATIONEN.forEach(([name, alt, neu], i) => {
      const n = programm.split(alt).length - 1
      if (n !== 1) { ueber.push(`${name}: Muster steht ${n}× im Programmcode (muss genau 1× stehen)`); return }
      if (selbsttestVon('mutant_' + String(i + 1).padStart(2, '0'), programm.replace(alt, () => neu) + MARKE + rest) !== 0) { erkannt++; console.log(`  ✓ erkannt: ${name}`) }
      else { ueber.push(`${name} (Selbsttest blieb grün)`); console.log(`  ✗ ÜBERLEBT: ${name}`) }
    })
  } finally {
    rmSync(tmp, { recursive: true, force: true })
  }
  console.log(`MUTATIONSPROBE: ${erkannt} von ${MUTATIONEN.length} erkannt · unveränderte Kopie an anderem Pfad grün`)
  if (ueber.length) console.log('ÜBERLEBT:\n  ' + ueber.join('\n  '))
  return ueber.length ? 1 : 0
}

main(process.argv.slice(2)).then(code => { process.exitCode = code }, err => { console.error('TROCKENLAUF: unerwarteter Fehler: ' + ((err && err.stack) || err)); process.exitCode = 1 })
