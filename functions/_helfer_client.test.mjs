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
  const save = get('#profil-form button[type="submit"]');
  save.textContent = 'Profil speichern'; save.parent = get('#profil-form');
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
  const context = { document, window: { KH_VORLAGEN: options.templates || {} }, location: { hash: '', pathname: '/ki-helfer-app.html', search: '' },
    history: { replaceState() {} }, URLSearchParams, Promise, JSON, Date, Math, String, Object, Array,
    navigator: {}, setTimeout: () => { throw Error('Unerwarteter Timer im geprüften Ablauf'); },
    localStorage: { getItem: k => local.get(k) ?? null,
      setItem: (k, v) => { writes.push([k, String(v)]); local.set(k, String(v)); }, removeItem: k => local.delete(k) },
    fetch: (url, options) => {
      if (!['/api/helfer-profil', '/api/helfer-run'].includes(url)) throw Error('Nicht erlaubter lokaler Aufruf: ' + url);
      if (options.headers.Authorization !== 'Bearer ' + key) throw Error('Erfundener Schlüssel fehlt');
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
  }
  const nav = b => event(menus.find(n => n.dataset.ziel === b), 'click');
  const values = () => Object.fromEntries(fields.map(f => [f.name, f.value]));
  const edit = changes => { for (const [name, value] of Object.entries(changes)) fields.find(f => f.name === name).value = value; };
  const state = (p = initialProfile, used = 0) => ({ ok: true, profil: { ...p }, plan: 'starter', planName: 'Starter',
    genutzt: used, limit: 100, status: 'trialing', aufgaben: ['offerte', 'mail', 'nachfassen'] });
  // Ein deaktivierter Standard-Submitknopf löst weder Klick noch implizites Enter-Submit aus.
  // submit() bleibt zusätzlich ein direktes Formereignis, um den Pendingguard selbst zu prüfen.
  const saveFromUI = () => { if (!save.disabled) { event(save, 'click'); event(get('#profil-form'), 'submit'); } };
  return { get, fields, sections, local, writes, requests, pending, input, output, run, copy, save, reply, nav, values, edit, state,
    clickRun: () => event(run, 'click'), submit: () => event(get('#profil-form'), 'submit'),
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

console.log(`${passed} ok, ${failed} Fehler, ${runtimeErrors} Laufzeitfehler, ${cases} Fälle, ${skipped} Folgeprüfungen übersprungen`);
process.exitCode = failed || runtimeErrors ? 1 : 0;
