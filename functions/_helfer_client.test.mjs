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
let passed = 0, failed = 0, runtimeErrors = 0, cases = 0, skipped = 0;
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
  insertAdjacentElement(position, node) {
    if (position !== 'beforebegin' || !this.parent) throw Error('Unerwartete DOM-Einfügung');
    const i = this.parent.children.indexOf(this); if (i < 0) throw Error('DOM-Geschwister fehlen');
    node.parent = this.parent; this.parent.children.splice(i, 0, node); return node;
  }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  getAttribute(name) { return this.attributes[name] ?? null; }
  removeAttribute(name) { delete this.attributes[name]; }
  addEventListener(type, fn) { if (!this.listeners.has(type)) this.listeners.set(type, []); this.listeners.get(type).push(fn); }
  focus() {}
  select() {}
  remove() {}
}

function harness(initialProfile = profile, initialHistory = [], options = {}) {
  const nodes = new Map(), fields = names.map(name => Object.assign(new Node(), { name }));
  const get = id => {
    id = ({ '#werkzeug textarea': 'textarea', '#werkzeug .kh-ausgabe': '.kh-ausgabe', '#werkzeug .kh-kopieren': '.kh-kopieren' })[id] || id;
    if (!nodes.has(id)) nodes.set(id, new Node()); return nodes.get(id);
  };
  const sections = ['start', 'profil', 'werkzeug', 'verlauf', 'konto'].map(b => {
    const n = b === 'werkzeug' ? get('#werkzeug') : new Node(); n.dataset.bereich = b; n.hidden = true; return n;
  });
  const menus = ['start', 'profil', ...tasks, 'verlauf', 'konto'].map(b => Object.assign(new Node(), { dataset: { ziel: b } }));
  const tabs = tasks.map(a => Object.assign(new Node(), { dataset: { aufgabe: a } }));
  const local = new Map([['ki-helfer-schluessel', key], ['ki-helfer-verlauf', JSON.stringify(initialHistory)]]);
  const writes = [], requests = [], pending = [], clipboard = [], timers = [];
  for (const id of ['#anmelden', '#arbeitsplatz', '#anm-form', '#anm-key', '#anm-meld', '#paket', '#genutzt', '#balken',
    '#abo-status', '#profil-fehlt', '#profil-form', '#profil-meld', '#verlauf', '#portal', '#konto-meld', '#zeige-key',
    '#key-anzeige', '#key-kopieren', '#abmelden', '#verlauf-leeren', '#loeschen', '#app-meld', '#vorlage', '#vorlage-laden',
    '[data-schritt=profil]', '[data-schritt=entwurf]']) get(id);
  const input = get('textarea'), output = get('.kh-ausgabe'), run = get('.kh-los'), copy = get('.kh-kopieren');
  const save = get('#profil-form button[type="submit"]');
  save.textContent = 'Profil speichern'; save.parent = get('#profil-form');
  run.textContent = 'Entwurf schreiben'; copy.hidden = true; output.className = 'kh-ausgabe leer';
  get('#werkzeug').querySelector = selector => get(selector);
  get('#werkzeug').querySelectorAll = selector => selector === '.kh-tab' ? tabs : [];
  for (const field of fields) field.parent = get('#profil-form');
  get('#profil-form').parent = sections.find(n => n.dataset.bereich === 'profil');
  input.parent = run.parent = output.parent = copy.parent = get('#werkzeug');
  for (const node of [input, run, copy, output, ...tabs]) get('#werkzeug').appendChild(node);
  const document = { body: Object.assign(new Node(), { dataset: { seite: 'app' } }),
    querySelector: selector => get(selector),
    querySelectorAll: selector => selector === '[data-bereich]' ? sections
      : selector === '.kh-menue button[data-ziel]' ? menus
        : selector === '#profil-form [name]' ? fields : [],
    createElement: () => new Node() };
  const context = { document, window: { KH_VORLAGEN: options.templates || {} }, location: { hash: '', pathname: '/ki-helfer-app.html', search: '' },
    history: { replaceState() {} }, URLSearchParams, Promise, JSON, Date, Math, String, Object, Array,
    navigator: { clipboard: { writeText: async text => { clipboard.push(String(text)); } } },
    setTimeout: (fn, ms) => { if (ms !== 1500) throw Error('Unerwarteter Timer im geprüften Ablauf'); timers.push(fn); return timers.length; },
    localStorage: { getItem: k => local.get(k) ?? null,
      setItem: (k, v) => { writes.push([k, String(v)]); local.set(k, String(v)); }, removeItem: k => local.delete(k) },
    fetch: (url, options) => {
      if (!['/api/helfer-profil', '/api/helfer-run', '/api/helfer-verlauf'].includes(url)) throw Error('Nicht erlaubter lokaler Aufruf: ' + url);
      if (options.headers.Authorization !== 'Bearer ' + key) throw Error('Erfundener Schlüssel fehlt');
      // Verlauf auf allen Geräten: hier ausgeschaltet (Vorgabe); der Ablauf der Entwürfe bleibt unverändert.
      if (url === '/api/helfer-verlauf') return Promise.resolve({ status: 200, ok: true, json: async () => ({ ok: true, sync: false, eintraege: [] }) });
      const request = { url, method: options.method, body: options.body === undefined ? null : JSON.parse(options.body) };
      requests.push(request);
      return new Promise((resolve, reject) => pending.push({ request, resolve, reject }));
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
    if (typeof node['on' + type] === 'function') node['on' + type].call(node, { preventDefault() {} });
  }
  const nav = b => event(menus.find(n => n.dataset.ziel === b), 'click');
  const values = () => Object.fromEntries(fields.map(f => [f.name, f.value]));
  const edit = changes => { for (const [name, value] of Object.entries(changes)) fields.find(f => f.name === name).value = value; };
  const state = (p = initialProfile, used = 0) => ({ ok: true, profil: { ...p }, plan: options.plan || 'starter', planName: options.plan === 'pro' ? 'Pro' : 'Starter',
    genutzt: used, limit: options.plan === 'pro' ? 600 : 100, status: 'trialing', aufgaben: options.plan === 'pro' ? [...tasks] : ['offerte', 'mail', 'nachfassen'] });
  // Ein deaktivierter Standard-Submitknopf löst weder Klick noch implizites Enter-Submit aus.
  // submit() bleibt zusätzlich ein direktes Formereignis, um den Pendingguard selbst zu prüfen.
  const saveFromUI = () => { if (!save.disabled) { event(save, 'click'); event(get('#profil-form'), 'submit'); } };
  return { get, fields, sections, local, writes, requests, pending, clipboard, input, output, run, copy, save, reply, nav, values, edit, state,
    clickRun: () => event(run, 'click'), submit: () => event(get('#profil-form'), 'submit'),
    dispatchRun: () => { for (const fn of run.listeners.get('click') || []) fn.call(run, { preventDefault() {} }); },
    clickTab: task => event(tabs.find(t => t.dataset.aufgabe === task), 'click'),
    clickCopy: () => event(copy, 'click'), openHistory: index => event(get('#verlauf').children[index], 'click'),
    caption: () => get('#werkzeug').children.find(n => n.classList.contains('kh-ergebnis-quelle')) || null,
    replyAt: (index, data) => { const p = pending.splice(index, 1)[0]; if (!p) throw Error('Keine passende lokale Anfrage'); p.resolve({ status: 200, ok: true, json: async () => data }); return p.request; },
    clickSave: saveFromUI, enterSave: saveFromUI,
    loadTemplate: name => { get('#vorlage').value = name; event(get('#vorlage-laden'), 'click'); },
    networkError: () => { const p = pending.shift(); if (!p) throw Error('Keine wartende Anfrage'); p.reject(new Error('Erfundener Netzfehler')); },
    jsonError: () => { const p = pending.shift(); if (!p) throw Error('Keine wartende Anfrage'); p.resolve({ status: 200, ok: true, json: async () => { throw new SyntaxError('Erfundene JSON-Störung'); } }); } };
}

async function loaded(p = profile, history = [], options = {}) {
  const h = harness(p, history, options);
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

// Weitere Eingaben nach dem Absenden gehören noch nicht zur bestätigten Speicherung.
const newer = { ...edited, sprache: 'fr' };
const unsavedMessage = 'Gesendete Fassung gespeichert. Neuere Eingaben sind noch nicht gespeichert. Bitte erneut «Profil speichern» wählen.';
await testcase('Nach Save weitereditieren und bewusst erneut speichern', async () => {
  const h = await loaded(); h.nav('profil'); h.clickSave();
  const sent = { ...h.pending[0].request.body.profil };
  check('Speicherknopf während Antwort deaktiviert, Felder weiter bedienbar', h.save.disabled && h.fields.every(f => !f.disabled));
  h.edit(newer); // Absichtlich kein input/change-Event: auch programmatische Wertänderungen zählen.
  h.reply(h.state(sent)); await tick();
  fieldsEqual(h, newer, 'Späte Save-Antwort erhält vier Texte und neue Sprache');
  check('Neuere Angaben werden ausdrücklich als ungespeichert markiert', h.get('#profil-meld').textContent === unsavedMessage && h.get('#profil-meld').className.includes('fehler'));
  check('Speicherantwort ist beendet, ohne automatisch neu zu speichern', !h.save.disabled && h.requests.length === 2 && h.pending.length === 0);
  h.clickSave();
  const second = h.pending[0].request;
  check('Bewusster zweiter Klick sendet die neueren Angaben', Object.entries(newer).every(([k, v]) => second.body.profil[k] === v));
  const confirmed = { ...second.body.profil, firma: 'Bereinigte neuere Demo Schreinerei' };
  h.reply(h.state(confirmed)); await tick();
  fieldsEqual(h, confirmed, 'Zweiter bewusster Save übernimmt bestätigte neuere Fassung');
  check('Nach zweitem Save wieder normaler Erfolg statt falscher Ungespeichertwarnung', h.get('#profil-meld').textContent === 'Gespeichert ✓' && !h.save.disabled && h.requests.length === 3);
});

await testcase('Vorlage verändert wartendes Formular ohne Eingabeereignis', async () => {
  const empty = { ...profile, ton: '', leistungen: '', oeffnungszeiten: '', regeln: '', gruss: '' };
  const template = { label: 'Nur Demo', ton: 'locker und herzlich, per Du', leistungen: 'Neue freigegebene Demoleistung',
    oeffnungszeiten: 'Nur nach Rücksprache', regeln: 'Neue bestätigte Demoregel', gruss: 'Liebe Grüsse vom Demoteam' };
  const h = await loaded(empty, [], { templates: { demo: template } }); h.nav('profil'); h.clickSave();
  const sent = { ...h.pending[0].request.body.profil }; h.loadTemplate('demo');
  const expected = Object.fromEntries(Object.entries(template).filter(([k]) => k !== 'label'));
  fieldsEqual(h, expected, 'Echte Vorlagenbedienung füllt fünf leere Felder einschließlich Ton');
  h.reply(h.state(sent)); await tick();
  fieldsEqual(h, expected, 'Save-Antwort überschreibt die inzwischen geladene Vorlage nicht');
  check('Nach Vorlage verständlicher ungespeicherter Stand und wieder speicherbar', h.get('#profil-meld').textContent === unsavedMessage && !h.save.disabled && h.requests.length === 2);
});

await testcase('Während Save weder Klick noch Enter oder Formereignis doppelt senden', async () => {
  const h = await loaded(); h.nav('profil'); h.clickSave();
  check('Tatsächlicher Profil-Submitknopf gesperrt', h.save.disabled);
  h.clickSave(); h.enterSave(); h.submit();
  const single = h.requests.length === 2 && h.pending.length === 1;
  check('Zweiter Klick, Enter und direktes Formereignis erzeugen keinen weiteren POST', single);
  // Am Original entstehen mehrere Anfragen. Das ist der Assertionbefund, kein Harnessfehler.
  if (!single) {
    skipped += 3;
    console.log('ÜBERSPRUNGEN: 3 Folgeprüfungen zum erneuten Speichern nach genau einer Antwort; bereits mehrere parallele Save-Anfragen nachgewiesen.');
    return;
  }
  h.reply(h.state()); await tick();
  check('Nach Antwort ist bewusstes Speichern über Enter wieder möglich', !h.save.disabled);
  h.edit(newer); h.enterSave();
  check('Enter nach Ende sendet genau die neuere Fassung einmal', h.requests.length === 3 && h.pending.length === 1 && equal(h.pending[0].request.body.profil, { ...profile, ...newer }));
  if (h.pending.length !== 1) return;
  h.reply(h.state({ ...profile, ...newer })); await tick();
  check('Auch nach zweitem Abschluss entsperrt, keine automatische Wiederholung', !h.save.disabled && h.requests.length === 3 && h.pending.length === 0);
});

for (const normalize of [false, true]) await testcase('Unveränderte Save-Bestätigung ' + normalize, async () => {
  const h = await loaded(); h.nav('profil'); h.clickSave();
  check('Normaler Save wartet mit gesperrtem Knopf ' + normalize, h.save.disabled);
  const confirmed = normalize ? { ...profile, firma: 'Bereinigte bestätigte Firma', gruss: 'Bereinigte Grüsse' } : profile;
  h.reply(h.state(confirmed)); await tick();
  fieldsEqual(h, confirmed, 'Unveränderte Eingabe erlaubt bestätigte Serverfassung ' + normalize);
  check('Normaler Save meldet Erfolg und gibt Bedienung frei ' + normalize, h.get('#profil-meld').textContent === 'Gespeichert ✓' && !h.save.disabled);
});

await testcase('Unverändert gespeicherte Platzhalterwarnung erhalten', async () => {
  const withPlaceholder = { ...profile, regeln: 'Termin in [Anzahl] Tagen.', gruss: 'Grüsse von [Name]' };
  const h = await loaded(withPlaceholder); h.nav('profil'); h.clickSave(); h.reply(h.state(withPlaceholder)); await tick();
  check('Vorhandene Platzhalterwarnung zählt weiter die gesendeten Angaben', h.get('#profil-meld').textContent.includes('Noch 2 Platzhalter') && h.get('#profil-meld').className.includes('fehler'));
  check('Platzhalterwarnung lässt manuelles Korrigieren und Speichern zu', !h.save.disabled && h.values().regeln === withPlaceholder.regeln && h.values().gruss === withPlaceholder.gruss);
});

for (const failure of ['HTTP', 'Netz', 'JSON']) await testcase('Savefehler mit manuellem Wiederanlauf ' + failure, async () => {
  const old = [{ t: 1760000000000, a: 'mail', i: 'Erfundene frühere Anfrage', o: 'Erfundener früherer Entwurf' }];
  const h = await loaded(profile, old), historyBefore = h.local.get('ki-helfer-verlauf');
  h.nav('profil'); h.clickSave(); h.edit(newer);
  if (failure === 'HTTP') h.reply({ ok: false, fehler: 'Erfundene Speicherstörung' }, 503);
  else if (failure === 'Netz') h.networkError(); else h.jsonError();
  await tick(); fieldsEqual(h, newer, failure + ': alle seit Absenden bearbeiteten Felder erhalten');
  check(failure + ': Fehler beendet Speicherung und erhält Kontingent, Verlauf und Zugang', !h.save.disabled && h.get('#genutzt').textContent === '0 von 100' && h.local.get('ki-helfer-verlauf') === historyBefore && h.local.get('ki-helfer-schluessel') === key);
  check(failure + ': sichtbarer Fehler und kein automatischer neuer POST', h.get('#profil-meld').className.includes('fehler') && h.get('#profil-meld').textContent.length > 0 && h.requests.length === 2);
  h.enterSave();
  check(failure + ': manuelle Wiederholung sendet die erhaltenen Angaben', h.requests.length === 3 && h.pending.length === 1 && Object.entries(newer).every(([k, v]) => h.pending[0].request.body.profil[k] === v));
  if (h.pending.length !== 1) return;
  h.reply(h.state({ ...profile, ...newer })); await tick();
  check(failure + ': nach Erholung normal gespeichert und wieder bedienbar', h.get('#profil-meld').textContent === 'Gespeichert ✓' && !h.save.disabled && h.local.get('ki-helfer-verlauf') === historyBefore);
});

function captionIs(h, title) {
  const c = h.caption(); return !!c && !c.hidden && c.textContent === 'Entwurf für: ' + title;
}
function captionHidden(h) { const c = h.caption(); return !!c && c.hidden; }

await testcase('Menüwechsel erhält tatsächlich gesendete Aufgabe und Ergebnisquelle', async () => {
  const h = await loaded(), text = 'Erfundene Kundenmail mit einer normalen Anfrage', result = 'Nur der erfundene E-Mail-Entwurf';
  check('Neue Ergebnisquelle beginnt unsichtbar', captionHidden(h));
  h.nav('mail'); h.input.value = text; h.clickRun(); h.nav('offerte');
  check('Menüwechsel entsperrt den wartenden Auftrag nicht', h.run.disabled);
  const request = h.reply({ ok: true, text: result, genutzt: 1 }); await tick();
  const history = JSON.parse(h.local.get('ki-helfer-verlauf'));
  check('POST und Verlauf behalten mail trotz gewechseltem Menü', request.body.aufgabe === 'mail' && history.length === 1 && history[0].a === 'mail' && history[0].i === text && history[0].o === result);
  check('Sichtbare Quelle bezeichnet den zurückgegebenen E-Mail-Entwurf', captionIs(h, 'E-Mail-Antwort') && h.output.textContent === result);
  h.clickTab('nachfassen');
  check('Weiterer Tabwechsel etikettiert das vorhandene Ergebnis nicht um', captionIs(h, 'E-Mail-Antwort'));
  h.clickCopy(); await tick();
  check('Kopieren enthält ausschließlich den Entwurf ohne Quellenbeschriftung', equal(h.clipboard, [result]));
});

for (const route of ['Menü', 'Tab']) await testcase(route + ' und direkter Klick erzeugen keinen zweiten Werkzeuglauf', async () => {
  const h = await loaded(); h.nav('mail'); h.input.value = 'Nur eine erfundene Anfrage für genau einen Lauf'; h.clickRun();
  if (route === 'Menü') h.nav('offerte'); else h.clickTab('offerte');
  check(route + ': Knopf bleibt während des Aufgabenwechsels deaktiviert', h.run.disabled);
  h.dispatchRun(); // Direkte Ereigniszustellung prüft zusätzlich den Guard im echten Handler.
  const single = h.requests.length === 2 && h.pending.length === 1;
  check(route + ': genau ein lokaler Werkzeug-POST trotz erneutem Ereignis', single);
  if (!single) {
    skipped++;
    console.log('ÜBERSPRUNGEN: 1 Abschlussprüfung nach ' + route + '-Wechsel; Original hat bereits mehrere Werkzeuganfragen erzeugt.');
    return;
  }
  h.reply({ ok: true, text: 'Nur ein Demoergebnis', genutzt: 1 }); await tick();
  check(route + ': nach Ende bedienbar und Herkunft weiterhin mail', !h.run.disabled && captionIs(h, 'E-Mail-Antwort') && JSON.parse(h.local.get('ki-helfer-verlauf'))[0].a === 'mail');
});

await testcase('Vorhandenen Verlauf mit richtiger Quelle öffnen und kopieren', async () => {
  const old = [{ t: 1760000000000, a: 'mail', i: 'Frühere erfundene Kundenmail', o: 'Früherer reiner Demoentwurf' }];
  const h = await loaded(profile, old); h.nav('verlauf'); h.openHistory(0);
  check('Verlaufsklick lädt ursprüngliche Eingabe und Antwort', h.input.value === old[0].i && h.output.textContent === old[0].o);
  check('Verlaufsklick zeigt die Herkunft des alten Entwurfs', captionIs(h, 'E-Mail-Antwort'));
  h.clickTab('offerte'); check('Vorhandene Quelle bleibt auch nach anschließendem Werkzeugwechsel', captionIs(h, 'E-Mail-Antwort'));
  h.clickCopy(); await tick(); check('Kopie aus Verlauf enthält nur den alten Antworttext', equal(h.clipboard, [old[0].o]));
  check('Verlauf öffnen löst keinen Modell- oder zusätzlichen Profilaufruf aus', h.requests.length === 1);
});

await testcase('Starter-Sperre gilt nach wartender Antwort weiter', async () => {
  const h = await loaded(); h.nav('mail'); h.input.value = 'Erfundene Starteranfrage während Aufgabenwechsel'; h.clickRun(); h.clickTab('einwand');
  check('Pro-Aufgabe im Starter bleibt während des Laufs gesperrt', h.run.disabled);
  h.reply({ ok: true, text: 'Ein reiner Demoantworttext', genutzt: 1 }); await tick();
  check('Antwort entsperrt die aktuell ausgeschlossene Starteraufgabe nicht', h.run.disabled && h.get('.kh-meld').textContent.includes('Starter'));
  check('Ergebnisquelle bleibt der gesendeten Mail zugeordnet', captionIs(h, 'E-Mail-Antwort'));
  h.clickTab('offerte'); check('Wechsel zurück auf erlaubte Aufgabe wird wieder bedienbar', !h.run.disabled && h.requests.length === 2);
});

await testcase('Pro-Aufgabe bleibt nach Lauf manuell nutzbar', async () => {
  const h = await loaded(profile, [], { plan: 'pro' }); h.nav('mail'); h.input.value = 'Erfundene Pro-Mail während Wechsel zum Preiseinwand'; h.clickRun(); h.clickTab('einwand');
  check('Auch im Pro-Plan bleibt die andere Aufgabe während des Laufs blockiert', h.run.disabled);
  h.reply({ ok: true, text: 'Erfundene Antwort zur Mail', genutzt: 1 }); await tick();
  check('Nach Ende ist die erlaubte Pro-Aufgabe bedienbar', !h.run.disabled && h.get('#genutzt').textContent === '1 von 600');
  h.input.value = 'Ein weiterer rein erfundener Preiseinwand'; h.clickRun();
  check('Neuer Lauf verbirgt alte Kopie und Quellenbeschriftung', h.copy.hidden && captionHidden(h));
  const request = h.reply({ ok: true, text: 'Erfundene Antwort zum Preiseinwand', genutzt: 2 }); await tick();
  check('Neuer bewusster Pro-Lauf sendet und kennzeichnet die aktuelle Aufgabe', request.body.aufgabe === 'einwand' && captionIs(h, 'Antwort auf Preis-Einwand') && !h.run.disabled);
});

for (const failure of ['HTTP', 'Netz', 'JSON']) await testcase('Werkzeugfehler nach Aufgabenwechsel und manueller Neustart ' + failure, async () => {
  const old = [{ t: 1760000000000, a: 'mail', i: 'Erfundene alte Anfrage', o: 'Erfundener alter Entwurf' }];
  const h = await loaded(profile, old), historyBefore = h.local.get('ki-helfer-verlauf');
  h.nav('verlauf'); h.openHistory(0); h.nav('mail'); h.input.value = 'Erfundene weitere Anfrage mit späterer Prüfstörung'; h.clickRun();
  check(failure + ': laufende Prüfung lässt keinen alten Entwurf kopierbar', h.copy.hidden && captionHidden(h));
  h.nav('offerte');
  if (failure === 'HTTP') h.reply({ ok: false, fehler: 'Erfundene Werkzeugstörung' }, 503);
  else if (failure === 'Netz') h.networkError(); else h.jsonError();
  await tick();
  check(failure + ': Fehler lässt Ergebnis und Quelle verborgen und erklärt die Störung', h.output.textContent === '' && h.copy.hidden && captionHidden(h) && h.get('.kh-meld').className.includes('fehler') && h.get('.kh-meld').textContent.length > 0);
  check(failure + ': Fehler gibt erlaubte Aufgabe frei ohne Kontingent oder Verlauf zu ändern', !h.run.disabled && h.local.get('ki-helfer-verlauf') === historyBefore && h.get('#genutzt').textContent === '0 von 100' && h.requests.length === 2);
  h.input.value = 'Neue erfundene Offertenanfrage nach bewusster Wiederholung'; h.clickRun();
  const request = h.reply({ ok: true, text: 'Erfundener neuer Offertenentwurf', genutzt: 1 }); await tick();
  check(failure + ': manueller Neustart nutzt die jetzt gewählte Aufgabe', request.body.aufgabe === 'offerte' && captionIs(h, 'Anfrage → Offerte') && JSON.parse(h.local.get('ki-helfer-verlauf'))[0].a === 'offerte');
  check(failure + ': genau eine manuelle Wiederholung, kein automatischer Retry', h.requests.length === 3 && !h.run.disabled);
});

await testcase('Profilbestätigung entsperrt keinen wartenden Werkzeuglauf', async () => {
  const h = await loaded(); h.nav('mail'); h.input.value = 'Erfundene Mail während bewusster Profilpflege'; h.clickRun();
  h.nav('profil'); h.edit(edited); h.clickSave();
  h.replyAt(1, h.state({ ...profile, ...edited })); await tick();
  check('Profilbestätigung aktualisiert Firmenwissen ohne Werkzeug freizugeben', h.run.disabled && Object.entries(edited).every(([k, v]) => h.values()[k] === v));
  h.nav('offerte'); check('Auch Menüwechsel nach Profilbestätigung bleibt bis Laufende gesperrt', h.run.disabled);
  h.reply({ ok: true, text: 'Erfundener abgeschlossener Mailentwurf', genutzt: 1 }); await tick();
  check('Werkzeugantwort erhält gesendete Aufgabe und bestätigtes Firmenwissen', captionIs(h, 'E-Mail-Antwort') && JSON.parse(h.local.get('ki-helfer-verlauf'))[0].a === 'mail' && Object.entries(edited).every(([k, v]) => h.values()[k] === v));
  check('Nach beiden Antworten manuell bedienbar, kein dritter Schreibaufruf', !h.run.disabled && !h.save.disabled && h.requests.length === 3 && h.pending.length === 0);
});

// Eigene Seitenschale für das vorhandene Wiederherstellungsformular; gleicher kompletter Client.
function zugangHarness() {
  const form = new Node(), button = new Node(), email = new Node(), invoice = new Node(), message = new Node(), next = new Node();
  button.textContent = 'Neuen Schlüssel holen'; button.parent = email.parent = invoice.parent = message.parent = next.parent = form;
  email.value = 'demo@example.invalid'; invoice.value = 'DEMO-0001'; next.hidden = true;
  Object.defineProperty(next, 'href', { get: () => next.getAttribute('href') || '', set: value => next.setAttribute('href', value) });
  next.href = '/ki-helfer-app.html';
  const nodes = { '#zugang-form': form, '#z-email': email, '#z-rechnung': invoice, '#meld': message, '#z-weiter': next };
  function select(selector) {
    const normal = selector.replace(/["']/g, '').replace(/\s+/g, ' ').trim();
    if (normal === 'button[type=submit]' || normal === '#zugang-form button[type=submit]') return button;
    if (!(normal in nodes)) throw Error('Unerwartete Auswahl im Wiederherstellungsformular: ' + selector);
    return nodes[normal];
  }
  form.querySelector = select;
  const oldKey = 'kh_nur_erfundener_vorheriger_zugang', oldHistory = '[{"a":"mail","o":"Erfundener alter Entwurf"}]';
  const local = new Map([['ki-helfer-schluessel', oldKey], ['ki-helfer-verlauf', oldHistory]]), requests = [], pending = [], writes = [];
  const context = { document: { body: { dataset: { seite: 'zugang' } }, querySelector: select, querySelectorAll: () => [], createElement: () => new Node() },
    window: {}, location: { hash: '', search: '', pathname: '/ki-helfer-zugang.html' },
    history: { replaceState() { throw Error('Unerwartete Navigation im Wiederherstellungsformular'); } },
    URLSearchParams, Promise, JSON, Date, Math, String, Object, Array, navigator: {},
    setTimeout: () => { throw Error('Unerwarteter automatischer Wiederanlauf'); },
    localStorage: { getItem: k => local.get(k) ?? null,
      setItem: (k, v) => { writes.push([k, String(v)]); local.set(k, String(v)); }, removeItem: k => local.delete(k) },
    fetch: (url, options) => {
      if (url !== '/api/helfer-zugang' || options.method !== 'POST' || options.headers.Authorization) throw Error('Unerwarteter Wiederherstellungsaufruf');
      const request = { url, method: options.method, body: JSON.parse(options.body) }; requests.push(request);
      return new Promise((resolve, reject) => pending.push({ request, resolve, reject }));
    } };
  vm.createContext(context); vm.runInContext(source, context);
  function submit() { for (const fn of form.listeners.get('submit') || []) fn.call(form, { preventDefault() {} }); }
  // Native Klick-/Enter-Übermittlung findet beim deaktivierten Standardknopf nicht statt.
  const submitFromUI = () => { if (!button.disabled) submit(); };
  function replyAt(index, data, status = 200) {
    const p = pending.splice(index, 1)[0]; if (!p) throw Error('Keine lokale Wiederherstellungsanfrage');
    p.resolve({ status, ok: status >= 200 && status < 300, json: async () => JSON.parse(JSON.stringify(data)) }); return p.request;
  }
  return { form, button, email, invoice, message, next, local, requests, pending, writes, oldKey, oldHistory,
    click: submitFromUI, enter: submitFromUI, submit, replyAt, reply: (data, status) => replyAt(0, data, status),
    edit: (e, n) => { email.value = e; invoice.value = n; },
    fail: kind => {
      const p = pending.shift(); if (!p) throw Error('Keine lokale Wiederherstellungsanfrage für Störung');
      if (kind === 'Netz') p.reject(new Error('Erfundener Netzfehler'));
      else p.resolve({ status: 200, ok: true, json: async () => { throw new SyntaxError('Erfundene JSON-Störung'); } });
    } };
}
function weiterOhneSchluessel(h) { return h.next.hidden && !h.next.href.includes('#k='); }
const neuerDemoKey = n => 'kh_nur_erfundener_wiederhergestellter_zugang_' + n;

await testcase('Zugang: normale Wiederherstellung ohne Nebenaufrufe', async () => {
  const h = zugangHarness(), restored = neuerDemoKey(1);
  check('Zugang beginnt ohne Anfrage, mit verborgenem Weiterlink und bedienbarem Knopf', h.requests.length === 0 && h.next.hidden && !h.button.disabled);
  h.click();
  check('Wiederherstellung sperrt den Knopf bis zur Antwort', h.button.disabled && h.message.textContent === 'Wird geprüft …');
  check('E-Mail und Rechnung bleiben während der Prüfung bearbeitbar', !h.email.disabled && !h.invoice.disabled);
  const request = h.reply({ ok: true, schluessel: restored }); await tick();
  check('Wiederherstellung sendet die eingegebenen Rechnungsangaben genau einmal', equal(request.body, { email: 'demo@example.invalid', rechnung: 'DEMO-0001' }) && h.requests.length === 1);
  check('Bestätigter Schlüssel wird gespeichert und im Weiterlink verwendet', h.local.get('ki-helfer-schluessel') === restored && !h.next.hidden && h.next.href === '/ki-helfer-app.html#k=' + encodeURIComponent(restored));
  check('Erfolg meldet Wiederherstellung und gibt den ursprünglichen Knopf wieder frei', h.message.className.includes('gut') && h.message.textContent.includes('wiederhergestellt') && !h.button.disabled && h.button.textContent === 'Neuen Schlüssel holen');
  check('Wiederherstellung verändert keinen Verlauf und erzeugt keinen Folgeaufruf', h.local.get('ki-helfer-verlauf') === h.oldHistory && h.writes.length === 1 && h.requests.length === 1 && h.pending.length === 0);
});

for (const route of ['Klick', 'Enter', 'direkter Submit']) await testcase('Zugang: ' + route + ' rotiert keinen zweiten parallelen Schlüssel', async () => {
  const h = zugangHarness(); h.click();
  if (route === 'Klick') h.click(); else if (route === 'Enter') h.enter(); else h.submit();
  check(route + ': Wiederherstellungs-Knopf bleibt während der Prüfung gesperrt', h.button.disabled);
  check(route + ': genau ein POST und keine zweite Schlüsselrotation', h.requests.length === 1 && h.pending.length === 1);
  // Server rotiert Schlüssel in Anfragereihenfolge; Antworten werden bewusst umgekehrt zugestellt.
  const lastKey = neuerDemoKey(h.pending.length);
  while (h.pending.length) { const index = h.pending.length - 1; h.replyAt(index, { ok: true, schluessel: neuerDemoKey(index + 1) }); await tick(); }
  check(route + ': Weiterlink und Speicher behalten den zuletzt serverseitig ausgegebenen Schlüssel', h.local.get('ki-helfer-schluessel') === lastKey && h.next.href.endsWith('#k=' + encodeURIComponent(lastKey)));
  check(route + ': nach Abschluss wieder bedienbar, ohne zusätzliche automatische Anfrage', !h.button.disabled && h.requests.length === 1 && h.writes.length === 1);
});

await testcase('Zugang: neue Eingaben bleiben während genau eines Laufs erhalten', async () => {
  const h = zugangHarness(); h.click(); h.edit('andere-demo@example.invalid', 'ANDERS-0002'); h.submit();
  check('Geänderte Rechnungsangaben starten keinen zweiten laufenden Auftrag', h.requests.length === 1 && h.button.disabled);
  check('Die gesendete Anfrage behält ihre ursprünglichen Angaben', equal(h.requests[0].body, { email: 'demo@example.invalid', rechnung: 'DEMO-0001' }));
  // Erst den ursprünglichen Auftrag abschliessen, ohne aus geänderten Feldern eine Anfrage zu erfinden.
  while (h.pending.length) { h.reply({ ok: true, schluessel: neuerDemoKey(3) }); await tick(); }
  check('Antwort überschreibt keine inzwischen bearbeiteten Rechnungsfelder', h.email.value === 'andere-demo@example.invalid' && h.invoice.value === 'ANDERS-0002');
  h.enter(); const request = h.reply({ ok: true, schluessel: neuerDemoKey(4) }); await tick();
  check('Bewusstes erneutes Enter sendet die neuen Angaben und speichert deren bestätigten Schlüssel', equal(request.body, { email: 'andere-demo@example.invalid', rechnung: 'ANDERS-0002' }) && h.local.get('ki-helfer-schluessel') === neuerDemoKey(4) && !h.next.hidden && h.next.href.endsWith('#k=' + neuerDemoKey(4)));
  check('Nur zwei bewusste Wiederherstellungen, keine automatische dritte Anfrage', h.requests.length === 2 && h.pending.length === 0 && !h.button.disabled);
});

for (const outcome of ['Erfolg', 'HTTP404', 'HTTP503', 'Netz', 'JSON']) await testcase('Zugang: alten Weiterlink beim neuen Lauf entfernen, Abschluss ' + outcome, async () => {
  const h = zugangHarness(), first = neuerDemoKey(5), next = neuerDemoKey(6);
  h.click(); h.reply({ ok: true, schluessel: first }); await tick();
  check(outcome + ': erste normale Wiederherstellung liefert bedienbaren Weiterlink', !h.next.hidden && h.next.href.endsWith('#k=' + first));
  h.edit('erneut-demo@example.invalid', 'ERNEUT-0003'); h.click();
  check(outcome + ': neuer Lauf verbirgt alten Weiterlink und entfernt dessen Schlüsselhash', weiterOhneSchluessel(h));
  check(outcome + ': vorhandener gespeicherter Schlüssel wird ohne neue Bestätigung nicht überschrieben', h.local.get('ki-helfer-schluessel') === first && h.writes.length === 1);
  if (outcome === 'Erfolg') h.reply({ ok: true, schluessel: next });
  else if (outcome.startsWith('HTTP')) h.reply({ ok: false, fehler: 'Erfundene Wiederherstellungsstörung' }, Number(outcome.slice(4)));
  else h.fail(outcome);
  await tick();
  if (outcome === 'Erfolg') {
    check('Erneuter Erfolg zeigt ausschliesslich den neuen bestätigten Schlüssel', !h.next.hidden && h.next.href.endsWith('#k=' + next) && h.local.get('ki-helfer-schluessel') === next && h.writes.length === 2 && !h.button.disabled);
  } else {
    check(outcome + ': Fehler gibt den Knopf frei und lässt den ungültig möglichen alten Weiterlink verborgen', !h.button.disabled && h.button.textContent === 'Neuen Schlüssel holen' && weiterOhneSchluessel(h) && h.message.className.includes('fehler') && h.message.textContent.length > 0);
    check(outcome + ': Fehler verändert weder gespeicherten Schlüssel noch Verlauf', h.local.get('ki-helfer-schluessel') === first && h.writes.length === 1 && h.local.get('ki-helfer-verlauf') === h.oldHistory);
    check(outcome + ': Fehler erzeugt keine automatische Wiederholung', h.requests.length === 2 && h.pending.length === 0);
    h.enter(); const request = h.reply({ ok: true, schluessel: next }); await tick();
    check(outcome + ': manuelle Wiederaufnahme nutzt die aktuelle Eingabe und bestätigt den neuen Schlüssel', equal(request.body, { email: 'erneut-demo@example.invalid', rechnung: 'ERNEUT-0003' }) && !h.button.disabled && !h.next.hidden && h.next.href.endsWith('#k=' + next) && h.local.get('ki-helfer-schluessel') === next && h.requests.length === 3 && h.writes.length === 2);
  }
});

console.log(`${passed} ok, ${failed} Fehler, ${runtimeErrors} Laufzeitfehler, ${cases} Fälle, ${skipped} Folgeprüfungen übersprungen`);
process.exitCode = failed || runtimeErrors ? 1 : 0;
