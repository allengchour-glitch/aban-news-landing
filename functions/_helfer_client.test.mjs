// Vollständiger Originalclient, erfundene Profile/Entwürfe, ausschließlich lokale Antworten.
// Optional: node functions/_helfer_client.test.mjs /pfad/zur/vorherigen/ki-helfer.js
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const source = readFileSync(process.argv[2] || new URL('../js/ki-helfer.js', import.meta.url), 'utf8');
const names = ['firma', 'branche', 'ort', 'ton', 'leistungen', 'oeffnungszeiten', 'sprache', 'regeln', 'gruss'];
const tasks = ['offerte', 'mail', 'nachfassen', 'einwand', 'bewertung', 'social'];
const profile = { firma: 'Demo Schreinerei', branche: 'Schreinerei', ort: 'Demostadt',
  ton: 'freundlich und professionell, per Sie', leistungen: 'Montage nur nach bestätigter Offerte.',
  oeffnungszeiten: 'Mo bis Fr 8 bis 17 Uhr', sprache: 'de', regeln: 'Termine erst nach Bestätigung.',
  gruss: 'Freundliche Grüsse, das Demoteam' };
const edited = { firma: 'Neue Demo Schreinerei', leistungen: 'Nur neue freigegebene Leistungen.',
  regeln: 'Neue Termine nur nach Rücksprache.', gruss: 'Beste Grüsse vom neuen Demoteam' };
const key = 'kh_nur_erfundener_demo_schluessel';
const tick = () => new Promise(resolve => setImmediate(resolve));
let passed = 0, failed = 0, runtimeErrors = 0, cases = 0;
function check(name, condition) {
  if (condition) passed++;
  else { failed++; console.error('ASSERTION: ' + name); }
}
function equal(a, b) { return JSON.stringify(a) === JSON.stringify(b); }

class Node {
  constructor() {
    this.value = ''; this.hidden = false; this.disabled = false; this.style = {};
    this.dataset = {}; this.attributes = {}; this.listeners = new Map(); this.children = [];
    this._text = ''; this._html = ''; this.parent = null; this.className = '';
    this.classList = { add: name => { const c = new Set(this.className.split(/\s+/).filter(Boolean)); c.add(name); this.className = [...c].join(' '); },
      remove: name => { this.className = this.className.split(/\s+/).filter(c => c && c !== name).join(' '); },
      contains: name => this.className.split(/\s+/).includes(name) };
  }
  get textContent() { return this._text + this.children.map(c => c.textContent).join(''); }
  set textContent(value) { this._text = String(value); this._html = ''; this.children = []; }
  get innerHTML() { return this._html; }
  set innerHTML(value) { this._html = String(value); this._text = ''; this.children = []; }
  appendChild(node) { node.parent = this; this.children.push(node); return node; }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  getAttribute(name) { return this.attributes[name] ?? null; }
  removeAttribute(name) { delete this.attributes[name]; }
  addEventListener(type, fn) { if (!this.listeners.has(type)) this.listeners.set(type, []); this.listeners.get(type).push(fn); }
  focus() {}
  select() {}
  remove() {}
}

function harness(initialProfile = profile, initialHistory = []) {
  const nodes = new Map(), fields = names.map(name => Object.assign(new Node(), { name }));
  const get = id => { if (!nodes.has(id)) nodes.set(id, new Node()); return nodes.get(id); };
  const sections = ['start', 'profil', 'werkzeug', 'verlauf', 'konto'].map(b => {
    const n = b === 'werkzeug' ? get('#werkzeug') : new Node(); n.dataset.bereich = b; n.hidden = true; return n;
  });
  const menus = ['start', 'profil', ...tasks, 'verlauf', 'konto'].map(b => Object.assign(new Node(), { dataset: { ziel: b } }));
  const tabs = tasks.map(a => Object.assign(new Node(), { dataset: { aufgabe: a } }));
  const local = new Map([['ki-helfer-schluessel', key], ['ki-helfer-verlauf', JSON.stringify(initialHistory)]]);
  const writes = [], requests = [], pending = [];
  for (const id of ['#anmelden', '#arbeitsplatz', '#anm-form', '#anm-key', '#anm-meld', '#paket', '#genutzt', '#balken',
    '#abo-status', '#profil-fehlt', '#profil-form', '#profil-meld', '#verlauf', '#portal', '#konto-meld', '#zeige-key',
    '#key-anzeige', '#key-kopieren', '#abmelden', '#verlauf-leeren', '#loeschen', '#app-meld', '#vorlage', '#vorlage-laden',
    '[data-schritt=profil]', '[data-schritt=entwurf]']) get(id);
  const input = get('textarea'), output = get('.kh-ausgabe'), run = get('.kh-los'), copy = get('.kh-kopieren');
  run.textContent = 'Entwurf schreiben'; copy.hidden = true; output.className = 'kh-ausgabe leer';
  get('#werkzeug').querySelector = selector => get(selector);
  get('#werkzeug').querySelectorAll = selector => selector === '.kh-tab' ? tabs : [];
  for (const field of fields) field.parent = get('#profil-form');
  get('#profil-form').parent = sections.find(n => n.dataset.bereich === 'profil');
  input.parent = run.parent = output.parent = copy.parent = get('#werkzeug');
  const document = { body: Object.assign(new Node(), { dataset: { seite: 'app' } }),
    querySelector: selector => get(selector),
    querySelectorAll: selector => selector === '[data-bereich]' ? sections
      : selector === '.kh-menue button[data-ziel]' ? menus
        : selector === '#profil-form [name]' ? fields : [],
    createElement: () => new Node() };
  const context = { document, window: { KH_VORLAGEN: {} }, location: { hash: '', pathname: '/ki-helfer-app.html', search: '' },
    history: { replaceState() {} }, URLSearchParams, Promise, JSON, Date, Math, String, Object, Array,
    navigator: {}, setTimeout: () => { throw Error('Unerwarteter Timer im geprüften Ablauf'); },
    localStorage: { getItem: k => local.get(k) ?? null,
      setItem: (k, v) => { writes.push([k, String(v)]); local.set(k, String(v)); }, removeItem: k => local.delete(k) },
    fetch: (url, options) => {
      if (!['/api/helfer-profil', '/api/helfer-run'].includes(url)) throw Error('Nicht erlaubter lokaler Aufruf: ' + url);
      if (options.headers.Authorization !== 'Bearer ' + key) throw Error('Erfundener Schlüssel fehlt');
      const request = { url, method: options.method, body: options.body === undefined ? null : JSON.parse(options.body) };
      requests.push(request);
      return new Promise(resolve => pending.push({ request, resolve }));
    } };
  vm.createContext(context); vm.runInContext(source, context);
  function reply(data, status = 200) {
    const p = pending.shift(); if (!p) throw Error('Keine lokale Anfrage für Antwort vorhanden');
    p.resolve({ status, ok: status >= 200 && status < 300, json: async () => JSON.parse(JSON.stringify(data)) });
    return p.request;
  }
  function event(node, type) {
    if (type === 'click' && (node.hidden || node.disabled)) throw Error('Unbedienbarer Knopf im Harness');
    for (let ancestor = node.parent; ancestor; ancestor = ancestor.parent) if (ancestor.hidden) throw Error('Verborgenes DOM-Element im Harness');
    for (const fn of node.listeners.get(type) || []) fn.call(node, { preventDefault() {} });
  }
  const nav = b => event(menus.find(n => n.dataset.ziel === b), 'click');
  const values = () => Object.fromEntries(fields.map(f => [f.name, f.value]));
  const edit = changes => { for (const [name, value] of Object.entries(changes)) fields.find(f => f.name === name).value = value; };
  const state = (p = initialProfile, used = 0) => ({ ok: true, profil: { ...p }, plan: 'starter', planName: 'Starter',
    genutzt: used, limit: 100, status: 'trialing', aufgaben: ['offerte', 'mail', 'nachfassen'] });
  return { get, fields, sections, local, writes, requests, pending, input, output, run, copy, reply, nav, values, edit, state,
    clickRun: () => event(run, 'click'), submit: () => event(get('#profil-form'), 'submit') };
}

async function loaded(p = profile, history = []) {
  const h = harness(p, history);
  if (h.requests.length !== 1 || h.requests[0].method !== 'GET') throw Error('Normale Profil-Erstladung fehlt');
  h.reply(h.state()); await tick(); return h;
}
function fieldsEqual(h, want, prefix) {
  for (const [name, value] of Object.entries(want)) check(prefix + ': ' + name, h.values()[name] === value);
}
async function testcase(name, fn) {
  cases++;
  try { await fn(); } catch (error) { runtimeErrors++; console.error('HARNESS/LAUFZEIT ' + name + ': ' + error.stack); }
}

await testcase('Erstbefüllung', async () => {
  const h = await loaded(); fieldsEqual(h, profile, 'Gespeichertes Firmenwissen wird beim Öffnen befüllt');
  check('Erstladung zeigt Arbeitsplatz und Starterkontingent', !h.get('#arbeitsplatz').hidden && h.get('#genutzt').textContent === '0 von 100');
  check('Erstladung erzeugt keinen Entwurf oder Schreibaufruf', h.requests.length === 1 && h.writes.length === 0);
});

await testcase('Zwei Entwürfe nach Änderungen', async () => {
  const h = await loaded();
  for (const [index, task] of ['offerte', 'mail'].entries()) {
    const text = 'Nur erfundene Anfrage Nummer ' + (index + 1), result = 'Nur geprüfter Demoentwurf ' + (index + 1);
    h.nav(task); h.input.value = text; h.clickRun();
    check('Lauf ' + index + ': Knopf während Antwort gesperrt', h.run.disabled);
    h.nav('profil');
    const edits = Object.fromEntries(Object.entries(edited).map(([k, v]) => [k, v + ' ' + (index + 1)])); h.edit(edits);
    const request = h.reply({ ok: true, text: result, genutzt: index + 1 }); await tick();
    fieldsEqual(h, edits, 'Lauf ' + index + ': vier seit Start bearbeitete Firmenfelder erhalten');
    check('Lauf ' + index + ': richtige Aufgabe und Eingabe gesendet', request.method === 'POST' && equal(request.body, { aufgabe: task, text }));
    check('Lauf ' + index + ': Kontingent und Ergebnis trotzdem aktualisiert', h.get('#genutzt').textContent === (index + 1) + ' von 100' && h.output.textContent === result && !h.copy.hidden);
    const history = JSON.parse(h.local.get('ki-helfer-verlauf'));
    check('Lauf ' + index + ': Verlauf mit richtiger Zuordnung ergänzt', history.length === index + 1 && history[0].a === task && history[0].i === text && history[0].o === result);
    check('Lauf ' + index + ': Bedienung und Zugang erhalten', !h.run.disabled && h.run.textContent === 'Entwurf schreiben' && h.local.get('ki-helfer-schluessel') === key);
  }
  check('Beide Antworten ohne zusätzliche Profilabfrage verarbeitet', h.requests.length === 3 && h.pending.length === 0);
});

await testcase('Entwurf ohne Profiländerung', async () => {
  const h = await loaded(); h.nav('offerte'); h.input.value = 'Eine vollständig erfundene Offertenanfrage'; h.clickRun();
  h.reply({ ok: true, text: 'Ein erfundener vollständiger Entwurf', genutzt: 1 }); await tick();
  fieldsEqual(h, profile, 'Ohne Änderung bleibt gespeichertes Profil erhalten');
  check('Ohne Änderung aktualisiert sich das Kontingent', h.get('#genutzt').textContent === '1 von 100');
  check('Ohne Änderung genau ein Verlaufseintrag', JSON.parse(h.local.get('ki-helfer-verlauf')).length === 1);
});

await testcase('Fehlerantwort erhält Daten', async () => {
  const old = [{ t: 1760000000000, a: 'mail', i: 'Frühere rein erfundene Anfrage', o: 'Früherer Demoentwurf' }];
  const h = await loaded(profile, old), historyBefore = h.local.get('ki-helfer-verlauf');
  h.nav('mail'); h.input.value = 'Eine weitere erfundene Kundenanfrage'; h.clickRun(); h.nav('profil'); h.edit(edited);
  h.reply({ ok: false, fehler: 'Erfundene vorübergehende Prüfstörung' }, 503); await tick();
  fieldsEqual(h, edited, 'Fehler lässt aktuelle Firmenangaben bestehen');
  check('Fehler verändert Kontingent und Verlauf nicht', h.get('#genutzt').textContent === '0 von 100' && h.local.get('ki-helfer-verlauf') === historyBefore);
  check('Fehler erhält Eingabe, Schlüssel und manuelle Bedienung', h.input.value === 'Eine weitere erfundene Kundenanfrage' && h.local.get('ki-helfer-schluessel') === key && !h.run.disabled);
  check('Fehler zeigt keinen neuen kopierbaren Entwurf', h.output.textContent === '' && h.copy.hidden && h.get('.kh-meld').textContent.includes('Prüfstörung'));
});

await testcase('Bewusstes Speichern übernimmt bestätigte Fassung', async () => {
  const h = await loaded(); h.nav('profil'); h.edit(edited); h.submit();
  const submitted = h.pending[0].request;
  check('Profilsubmit sendet die bearbeiteten Felder', submitted.method === 'POST' && Object.entries(edited).every(([k, v]) => submitted.body.profil[k] === v));
  const confirmed = { ...profile, ...edited, firma: 'Serverseitig bestätigte Demo Schreinerei', regeln: 'Bestätigte bereinigte Demoregeln.' };
  h.reply(h.state(confirmed, 3)); await tick();
  fieldsEqual(h, confirmed, 'Nach bewusstem Speichern gilt bestätigte API-Fassung');
  check('Speichererfolg und Kontingent sichtbar', h.get('#profil-meld').textContent === 'Gespeichert ✓' && h.get('#genutzt').textContent === '3 von 100');
  check('Profilspeichern erzeugt keinen Entwurf', JSON.parse(h.local.get('ki-helfer-verlauf')).length === 0 && h.requests.length === 2);
});

await testcase('Abgewiesenes Speichern erhält Eingabe', async () => {
  const h = await loaded(); h.nav('profil'); h.edit(edited); h.submit();
  h.reply({ ok: false, fehler: 'Erfundener Speicherkonflikt' }, 409); await tick();
  fieldsEqual(h, edited, 'Speicherfehler erhält neue Firmenangaben');
  check('Speicherfehler sichtbar, bisheriges Kontingent bleibt', h.get('#profil-meld').textContent === 'Erfundener Speicherkonflikt' && h.get('#genutzt').textContent === '0 von 100');
  check('Speicherfehler erzeugt keinen Verlaufseintrag', JSON.parse(h.local.get('ki-helfer-verlauf')).length === 0);
});

await testcase('Neues noch leeres Firmenprofil', async () => {
  const h = await loaded({});
  check('Leeres Profil startet im Firmenprofil mit Hinweis', !h.sections.find(n => n.dataset.bereich === 'profil').hidden && !h.get('#profil-fehlt').hidden);
  check('Leeres Profil hat Sprachvorgabe und keine erfundenen Firmendaten', h.values().sprache === 'de' && names.filter(k => k !== 'sprache').every(k => h.values()[k] === ''));
});

console.log(`${passed} ok, ${failed} Fehler, ${runtimeErrors} Laufzeitfehler, ${cases} Fälle`);
process.exitCode = failed || runtimeErrors ? 1 : 0;
