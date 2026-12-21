// Vollständiger Originalclient, erfundene Profile/Entwürfe, ausschließlich lokale Antworten.
// Optional: node functions/_helfer_client.test.mjs /pfad/zur/vorherigen/ki-helfer.js
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const source = readFileSync(process.argv[2] || new URL('../js/ki-helfer.js', import.meta.url), 'utf8');
const names = ['firma', 'branche', 'ort', 'ton', 'leistungen', 'oeffnungszeiten', 'sprache', 'regeln', 'gruss'];
const tasks = ['offerte', 'mail', 'nachfassen', 'zahlung', 'einwand', 'bewertung', 'social'];
{ // Die echte App-Seite führt für jede Aufgabe Menüknopf und Reiter (der Rest des Tests baut sein eigenes DOM)
  const seite = readFileSync(new URL('../ki-helfer-app.html', import.meta.url), 'utf8');
  if (seite.includes('id="wunsch-senden"') || !seite.includes('href="/kontakt.html"')) throw Error('Wunschformular muss auf die Kontaktseite verweisen.');
  for (const t of tasks) if (!seite.includes('data-ziel="' + t + '"') || !seite.includes('data-aufgabe="' + t + '"')) { console.error('App-Seite ohne Menüknopf oder Reiter für ' + t); process.exit(1); }
  // Einfachere Oberfläche: Startkarten führen zur Aufgabe, seltene Profilfelder und Sprach-Chips liegen in <details>
  { // TWINT nur als Zahlweg auf Anfrage (kein Stripe-Versprechen), in HTML und JSON-LD
    const h = readFileSync(new URL('../ki-helfer.html', import.meta.url), 'utf8');
    const n = (h.match(/Lieber mit TWINT\?/g) || []).length;
    if (n !== 2 || !/Lieber mit TWINT\? Schreib uns über die <a href="\/kontakt\.html">Kontaktseite<\/a>/.test(h)) { console.error('TWINT-Satz in FAQ und JSON-LD erwartet, gefunden: ' + n); process.exit(1); }
    if (/TWINT[^.]{0,60}Stripe|Stripe[^.]{0,60}TWINT/.test(h.replace(/Über Stripe mit Kreditkarte[^<"]*/g, ''))) { console.error('TWINT darf nicht als Stripe-Zahlart genannt werden'); process.exit(1); }
  }
  { // Klartext, Demo-Vorbefüllung, Leiste erst nach dem Hero
    const js = readFileSync(new URL('../js/ki-helfer.js', import.meta.url), 'utf8');
    const kt = js.match(/function klartext\(t\) \{[^\n]*\}/);
    if (!kt) { console.error('klartext fehlt'); process.exit(1); }
    const klartext = new Function(kt[0] + '; return klartext;')();
    const faelle = [['**Betreff:** Offerte', 'Betreff: Offerte'], ['__fett__ und **auch**', 'fett und auch'], ['# Titel\n## Unter\nText', 'Titel\nUnter\nText'], ['  ### Eingerückt', 'Eingerückt'], ['CHF 18 × 25 m² = CHF 450 - Anfahrt #12', 'CHF 18 × 25 m² = CHF 450 - Anfahrt #12'], ['Punkt 1: a*b und 2*3', 'Punkt 1: a*b und 2*3']];
    for (const [ein, aus] of faelle) if (klartext(ein) !== aus) { console.error('klartext(' + JSON.stringify(ein) + ') = ' + JSON.stringify(klartext(ein)) + ', erwartet ' + JSON.stringify(aus)); process.exit(1); }
    if (!/function zeigeErgebnis\(text, a\) \{ text = klartext\(text\);/.test(js)) { console.error('zeigeErgebnis wendet klartext nicht an'); process.exit(1); }
    if ((js.match(/vorbefuellen: true/g) || []).length !== 1 || !/werkzeug\(d, \{ pfad: "helfer-demo", vorbefuellen: true/.test(js)) { console.error('Vorbefüllung nur in der Demo erlaubt'); process.exit(1); }
    if (!/\["#start", "#preise", "#demo"\]/.test(js) || !readFileSync(new URL('../ki-helfer.html', import.meta.url), 'utf8').includes('<section class="kh-hero" id="start">')) { console.error('Knopfleiste beobachtet den Hero nicht'); process.exit(1); }
  }
  { // Angebotsseite: kurzer Weg zum Bezahlen (Preise vor den Werkzeugen, Preiszeile, Knopf nach der Demo)
    const land = readFileSync(new URL('../ki-helfer.html', import.meta.url), 'utf8');
    const pos = (id) => land.indexOf('id="' + id + '"');
    if (!(pos('demo') > 0 && pos('demo') < pos('preise') && pos('preise') < pos('werkzeuge') && pos('werkzeuge') < pos('faq'))) { console.error('Angebotsseite: Reihenfolge demo, preise, werkzeuge, faq verletzt'); process.exit(1); }
    for (const plan of ['starter', 'pro']) if (!land.includes('data-plan="' + plan + '"')) { console.error('Angebotsseite ohne Bezahl-Knopf ' + plan); process.exit(1); }
    if (!/class="kh-preiszeile">[^<]*CHF 29[^<]*14 Tage gratis[^<]*kündbar/.test(land)) { console.error('Angebotsseite ohne Preiszeile im Hero'); process.exit(1); }
    if (!/id="demo-cta" hidden><a [^>]*href="#preise"/.test(land)) { console.error('Angebotsseite ohne versteckten Knopf nach der Demo'); process.exit(1); }
    const ld = JSON.parse(land.match(/<script type="application\/ld\+json">(\{"@context": "https:\/\/schema.org", "@type": "FAQPage".*?)<\/script>/)[1]);
    const faqHtml = (land.match(/<details><summary>/g) || []).length;
    if (ld.mainEntity.length !== faqHtml) { console.error('FAQ: JSON-LD ' + ld.mainEntity.length + ' gegen HTML ' + faqHtml); process.exit(1); }
    const js = readFileSync(new URL('../js/ki-helfer.js', import.meta.url), 'utf8');
    if (!js.includes('$("#demo-cta")') || !js.includes('dc.hidden = false')) { console.error('Demo-Knopf wird im Skript nicht eingeblendet'); process.exit(1); }
  }
  for (const t of ['offerte', 'mail', 'nachfassen', 'einwand', 'bewertung', 'social']) if (!new RegExp('<a [^>]*class="kh-karte"[^>]*data-gehe="' + t + '"').test(seite)) { console.error('Startkarte ohne Link zu ' + t); process.exit(1); }
  const mehr = (seite.match(/<details class="voll kh-mehr-felder">[\s\S]*?<\/details>/) || [''])[0];
  for (const f of ['p-ort', 'p-zeiten', 'p-sprache', 'p-regeln', 'p-gruss']) if (!mehr.includes('id="' + f + '"')) { console.error('Profilfeld ' + f + ' nicht unter «Weitere Angaben»'); process.exit(1); }
  for (const f of ['p-firma', 'p-branche', 'p-ton', 'p-leist']) if (mehr.includes('id="' + f + '"') || !seite.includes('id="' + f + '"')) { console.error('Hauptfeld ' + f + ' falsch einsortiert'); process.exit(1); }
  const ueb = (seite.match(/<summary class="kh-chip"[^>]*>Übersetzen<\/summary>[\s\S]*?<\/details>/) || [''])[0];
  for (const a of ['fr', 'it', 'en']) if (!ueb.includes('data-art="' + a + '"')) { console.error('Sprach-Chip ' + a + ' nicht unter «Übersetzen»'); process.exit(1); }
  for (const a of ['kuerzer', 'foermlicher', 'herzlicher']) if (ueb.includes('data-art="' + a + '"') || !seite.includes('data-art="' + a + '"')) { console.error('Chip ' + a + ' falsch einsortiert'); process.exit(1); }
}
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
    id = ({ '#werkzeug textarea': 'textarea', '#werkzeug .kh-ausgabe': '.kh-ausgabe', '#werkzeug .kh-kopieren': '.kh-kopieren', '#werkzeug .kh-los': '.kh-los', '#werkzeug .kh-meld': '.kh-meld' })[id] || id;
    if (!nodes.has(id)) nodes.set(id, new Node()); return nodes.get(id);
  };
  const sections = ['start', 'profil', 'werkzeug', 'verlauf', 'konto'].map(b => {
    const n = b === 'werkzeug' ? get('#werkzeug') : new Node(); n.dataset.bereich = b; n.hidden = true; return n;
  });
  const menus = ['start', 'profil', ...tasks, 'verlauf', 'konto'].map(b => Object.assign(new Node(), { dataset: { ziel: b } }));
  const tabs = tasks.map(a => Object.assign(new Node(), { dataset: { aufgabe: a } }));
  const rewriteButtons = ['kuerzer', 'foermlicher', 'herzlicher', 'fr', 'it', 'en'].map(art => Object.assign(new Node(), { dataset: { art } }));
  const rewrite = get('#nachbearbeiten'); rewrite.hidden = true; rewrite.parent = get('#werkzeug');
  for (const button of rewriteButtons) rewrite.appendChild(button);
  const local = new Map([['ki-helfer-schluessel', key], ['ki-helfer-verlauf', JSON.stringify(initialHistory)]]);
  const writes = [], requests = [], pending = [], clipboard = [], timers = [];
  for (const id of ['#anmelden', '#arbeitsplatz', '#anm-form', '#anm-key', '#anm-meld', '#paket', '#genutzt', '#balken',
    '#abo-status', '#abo-hinweis', '#profil-fehlt', '#profil-form', '#profil-meld', '#verlauf', '#portal', '#konto-meld', '#zeige-key',
    '#key-anzeige', '#key-kopieren', '#abmelden', '#verlauf-leeren', '#loeschen', '#app-meld', '#vorlage', '#vorlage-laden',
    '[data-schritt=profil]', '[data-schritt=entwurf]']) get(id);
  const input = get('textarea'), output = get('.kh-ausgabe'), run = get('.kh-los'), copy = get('.kh-kopieren');
  const save = get('#profil-form button[type="submit"]');
  save.textContent = 'Profil speichern'; save.parent = get('#profil-form');
  run.textContent = 'Entwurf schreiben'; copy.hidden = true; output.className = 'kh-ausgabe leer';
  get('#werkzeug').querySelector = selector => get(selector);
  get('#werkzeug').querySelectorAll = selector => selector === '.kh-tab' ? tabs : selector === '#nachbearbeiten [data-art]' || selector === '#nachbearbeiten button' ? rewriteButtons : [];
  for (const field of fields) field.parent = get('#profil-form');
  get('#profil-form').parent = sections.find(n => n.dataset.bereich === 'profil');
  input.parent = run.parent = output.parent = copy.parent = get('#werkzeug');
  for (const node of [input, run, copy, output, ...tabs]) get('#werkzeug').appendChild(node);
  const document = { body: Object.assign(new Node(), { dataset: { seite: 'app' } }),
    querySelector: selector => get(selector),
    querySelectorAll: selector => selector === '[data-bereich]' ? sections
      : selector === '.kh-menue button[data-ziel]' ? menus
        : selector === '#profil-form [name]' ? fields
          : selector === '#nachbearbeiten [data-art]' || selector === '#nachbearbeiten button' ? rewriteButtons : [],
    createElement: () => new Node() };
  const context = { document, window: { KH_VORLAGEN: options.templates || {} }, location: { hash: '', pathname: '/ki-helfer-app.html', search: '' },
    history: { replaceState() {} }, URLSearchParams, Promise, JSON, Date, Math, String, Object, Array,
    navigator: { clipboard: { writeText: async text => { clipboard.push(String(text)); } } },
    setTimeout: (fn, ms) => { if (ms !== 1500) throw Error('Unerwarteter Timer im geprüften Ablauf'); timers.push(fn); return timers.length; },
    localStorage: { getItem: k => local.get(k) ?? null,
      setItem: (k, v) => { writes.push([k, String(v)]); local.set(k, String(v)); }, removeItem: k => local.delete(k) },
    fetch: (url, options) => {
      if (!['/api/helfer-profil', '/api/helfer-run', '/api/helfer-verlauf', '/api/helfer-wunsch'].includes(url)) throw Error('Nicht erlaubter lokaler Aufruf: ' + url);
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
    genutzt: options.used ?? used, limit: options.plan === 'pro' ? 600 : 100, status: options.status || 'trialing', aufgaben: options.plan === 'pro' ? [...tasks] : ['offerte', 'mail', 'nachfassen', 'zahlung'] });
  // Ein deaktivierter Standard-Submitknopf löst weder Klick noch implizites Enter-Submit aus.
  // submit() bleibt zusätzlich ein direktes Formereignis, um den Pendingguard selbst zu prüfen.
  const saveFromUI = () => { if (!save.disabled) { event(save, 'click'); event(get('#profil-form'), 'submit'); } };
  return { get, fields, sections, local, writes, requests, pending, clipboard, input, output, run, copy, save, reply, nav, values, edit, state, rewrite, rewriteButtons,
    clickWunsch: () => event(get('#wunsch-senden'), 'click'),
    clickRun: () => event(run, 'click'), submit: () => event(get('#profil-form'), 'submit'),
    clickRewrite: art => event(rewriteButtons.find(b => b.dataset.art === art), 'click'),
    dispatchRewrite: art => { const b = rewriteButtons.find(b => b.dataset.art === art); for (const fn of b.listeners.get('click') || []) fn.call(b, { preventDefault() {} }); },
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

await testcase('Wunsch-Kanal', async () => {
  const h = await loaded();
  h.get('#wunsch-text').value = 'kurz'; h.clickWunsch();
  check('Zu kurzer Wunsch: nichts gesendet', h.requests.length === 1 && h.get('#wunsch-meld').textContent.includes('mehr schreiben'));
  h.get('#wunsch-text').value = '  Bitte eine Vorlage für Treuhänder  '; h.clickWunsch();
  check('Wunsch wird gesendet, Knopf gesperrt', h.requests.length === 2 && h.requests[1].url === '/api/helfer-wunsch' && h.requests[1].body.text === 'Bitte eine Vorlage für Treuhänder' && h.get('#wunsch-senden').disabled === true);
  h.reply({ ok: true }); await tick();
  check('Nach Erfolg: Feld leer, Dank, Knopf frei', h.get('#wunsch-text').value === '' && h.get('#wunsch-meld').textContent.includes('Danke') && h.get('#wunsch-senden').disabled === false);
  h.get('#wunsch-text').value = 'Noch ein Wunsch an das Team'; h.clickWunsch(); h.reply({ ok: false, fehler: 'Für heute sind genug Wünsche eingegangen.' }, 429); await tick();
  check('Fehler: Text bleibt, Meldung sichtbar', h.get('#wunsch-text').value === 'Noch ein Wunsch an das Team' && h.get('#wunsch-meld').textContent.includes('genug'));
});

await testcase('Hinweise zu Zahlung und Kontingent', async () => {
  let h = await loaded(profile, [], {});
  check('Normal: kein Hinweis', h.get('#abo-hinweis').hidden === true && h.get('#abo-hinweis').textContent === '');
  h = await loaded(profile, [], { used: 80 });
  check('80 von 100: Hinweis mit Zahlen', h.get('#abo-hinweis').hidden === false && h.get('#abo-hinweis').textContent.includes('80 von 100'));
  h = await loaded(profile, [], { used: 79 });
  check('79 von 100: noch kein Hinweis', h.get('#abo-hinweis').hidden === true);
  h = await loaded(profile, [], { used: 100 });
  check('100 von 100: Kontingent erreicht', h.get('#abo-hinweis').textContent.includes('erreicht'));
  h = await loaded(profile, [], { status: 'past_due' });
  check('Zahlung offen: Hinweis auf Abo verwalten', h.get('#abo-hinweis').hidden === false && h.get('#abo-hinweis').textContent.includes('Abo verwalten'));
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

async function withDraft(options = {}) {
  const h = await loaded(profile, [], options);
  h.nav('mail'); h.input.value = 'Erfundene Kundenmail für einen gültigen ersten Entwurf'; h.clickRun();
  h.reply({ ok: true, text: 'Erfundener gültiger E-Mail-Entwurf zum manuellen Bearbeiten', genutzt: 1 }); await tick();
  return h;
}
async function finishModelRequests(h, text, used = 2) {
  while (h.pending.length) {
    const index = h.pending.length - 1;
    if (h.pending[index].request.url !== '/api/helfer-run') throw Error('Unerwartete wartende Nicht-Modellanfrage');
    h.replyAt(index, { ok: true, text, genutzt: used + index }); await tick();
  }
}
function rewriteReady(h) { return !h.rewrite.hidden && h.rewriteButtons.every(b => !b.disabled); }
function modelPosts(h) { return h.requests.filter(r => r.url === '/api/helfer-run'); }
function rewriteBodyIs(body, art, text) { return body.aufgabe === 'ueberarbeiten' && body.art === art && body.text === text && equal(Object.keys(body).sort(), ['art', 'aufgabe', 'text']); }

await testcase('Nachbearbeiten: Hauptlauf lässt keinen parallelen Wartetext-Aufruf zu', async () => {
  const h = await withDraft(), firstHistory = JSON.parse(h.local.get('ki-helfer-verlauf'));
  check('Gültiger Entwurf bietet alle sechs vorhandenen Bearbeitungsarten an', rewriteReady(h) && h.rewriteButtons.length === 6);
  h.input.value = 'Eine andere erfundene Kundenanfrage für den zweiten Entwurf'; h.clickRun();
  check('Neuer Hauptlauf sperrt alle Nachbearbeitungsaktionen und verbirgt die alte Leiste', h.run.disabled && h.rewrite.hidden && h.rewriteButtons.every(b => b.disabled));
  check('Neuer Hauptlauf verbirgt alte Kopie und Ergebnisquelle', h.copy.hidden && captionHidden(h));
  h.dispatchRewrite('kuerzer');
  check('Auch direktes Bearbeitungsereignis erzeugt keinen zweiten Pending-POST', modelPosts(h).length === 2 && h.pending.length === 1);
  check('Kein Modellaufruf erhält den Wartetext als Kundentext', !modelPosts(h).some(r => r.body.text === 'Einen Moment …'));
  await finishModelRequests(h, 'Erfundener gültiger zweiter E-Mail-Entwurf');
  const history = JSON.parse(h.local.get('ki-helfer-verlauf'));
  check('Nur der neue Hauptlauf aktualisiert Verlauf und Nutzung einmal', history.length === firstHistory.length + 1 && history[0].a === 'mail' && h.get('#genutzt').textContent === '2 von 100');
  check('Nach gültiger Hauptantwort sind Leiste und normale Bedienung wieder verfügbar', rewriteReady(h) && !h.run.disabled && captionIs(h, 'E-Mail-Antwort'));
});

for (const route of ['Menü', 'Tab']) await testcase('Nachbearbeiten: ' + route + ' und Zusatzereignisse entsperren keinen laufenden Auftrag', async () => {
  const h = await withDraft({ plan: 'pro' }), original = h.output.textContent;
  h.clickRewrite('kuerzer');
  check(route + ': Haupt- und Bearbeitungsknöpfe sind während Überarbeitung gemeinsam gesperrt', h.run.disabled && h.rewriteButtons.every(b => b.disabled));
  check(route + ': ursprünglicher gültiger Entwurf bleibt sichtbar, Kopieren wartet auf Abschluss', h.output.textContent === original && h.copy.hidden && captionIs(h, 'E-Mail-Antwort'));
  if (route === 'Menü') h.nav('offerte'); else h.clickTab('offerte');
  check(route + ': Auswahlwechsel gibt keine Modellknöpfe frei', h.run.disabled && h.rewriteButtons.every(b => b.disabled));
  h.dispatchRun(); h.dispatchRewrite('fr');
  check(route + ': direkt zugestellte Zusatzereignisse bleiben ohne weiteren Modell-POST', modelPosts(h).length === 2 && h.pending.length === 1);
  await finishModelRequests(h, 'Erfundener gekürzter Entwurf mit bestätigter Antwort');
  const history = JSON.parse(h.local.get('ki-helfer-verlauf'));
  check(route + ': Erfolg wird eindeutig Überarbeitet statt alter Aufgabe zugeordnet', captionIs(h, 'Überarbeitet') && history.length === 2 && history[0].a === 'ueberarbeiten' && history[0].i === original);
  check(route + ': Nutzung und Entwurf werden genau einmal übernommen', h.get('#genutzt').textContent === '2 von 600' && h.output.textContent === 'Erfundener gekürzter Entwurf mit bestätigter Antwort' && !h.copy.hidden);
  h.clickCopy(); await tick();
  check(route + ': Kopie enthält nur den bestätigten bearbeiteten Text', h.clipboard.at(-1) === h.output.textContent && !h.run.disabled && rewriteReady(h));
});

for (const art of ['kuerzer', 'foermlicher', 'herzlicher', 'fr', 'it', 'en']) await testcase('Nachbearbeiten: vorhandene Art ' + art + ' bleibt manuell verfügbar', async () => {
  const h = await withDraft(), original = h.output.textContent;
  h.clickRewrite(art);
  check(art + ': genau die gewählte Art und der gültige Entwurf werden gesendet', modelPosts(h).length === 2 && rewriteBodyIs(modelPosts(h)[1].body, art, original));
  const result = 'Erfundener bestätigter bearbeiteter Entwurf für ' + art;
  await finishModelRequests(h, result);
  check(art + ': Erfolg erhält passende Quelle, Text und genau einen Verlaufseintrag', captionIs(h, 'Überarbeitet') && h.output.textContent === result && JSON.parse(h.local.get('ki-helfer-verlauf')).length === 2);
  check(art + ': normale und erneute manuelle Bearbeitung werden wieder bedienbar', rewriteReady(h) && !h.run.disabled && h.get('#genutzt').textContent === '2 von 100');
});

for (const failure of ['HTTP', 'Netz', 'JSON']) await testcase('Nachbearbeiten: ' + failure + '-Fehler erhält gültigen Entwurf und erlaubt bewusste Wiederholung', async () => {
  const h = await withDraft(), original = h.output.textContent, historyBefore = h.local.get('ki-helfer-verlauf');
  h.clickRewrite('foermlicher');
  check(failure + ': während Anfrage sind alte Kopie und alle Modellknöpfe gesperrt', h.copy.hidden && h.run.disabled && h.rewriteButtons.every(b => b.disabled));
  if (failure === 'HTTP') h.reply({ ok: false, fehler: 'Erfundene Überarbeitungsstörung' }, 503);
  else if (failure === 'Netz') h.networkError(); else h.jsonError();
  await tick();
  check(failure + ': Fehler erhält ursprünglichen gültigen Entwurf mit Quelle und Kopie', h.output.textContent === original && captionIs(h, 'E-Mail-Antwort') && !h.copy.hidden);
  check(failure + ': Fehler ändert weder Verlauf noch Nutzung und erklärt die Störung', h.local.get('ki-helfer-verlauf') === historyBefore && h.get('#genutzt').textContent === '1 von 100' && h.get('.kh-meld').className.includes('fehler') && h.get('.kh-meld').textContent.length > 0);
  check(failure + ': erlaubte Haupt- und Bearbeitungsknöpfe werden ohne automatischen Retry wieder frei', !h.run.disabled && rewriteReady(h) && modelPosts(h).length === 2 && h.pending.length === 0);
  h.clickRewrite('foermlicher');
  check(failure + ': bewusste Wiederholung verwendet weiterhin den gültigen Entwurf', rewriteBodyIs(modelPosts(h)[2].body, 'foermlicher', original));
  await finishModelRequests(h, 'Erfundene erfolgreiche Wiederholung der Überarbeitung');
  check(failure + ': erst bestätigte Wiederholung aktualisiert Kontingent und Verlauf', modelPosts(h).length === 3 && JSON.parse(h.local.get('ki-helfer-verlauf')).length === 2 && h.get('#genutzt').textContent === '2 von 100' && captionIs(h, 'Überarbeitet'));
});

await testcase('Nachbearbeiten: Profilantwort entsperrt laufende Überarbeitung nicht', async () => {
  const h = await withDraft({ plan: 'pro' }); h.clickRewrite('herzlicher');
  h.nav('profil'); h.edit(edited); h.clickSave();
  h.replyAt(1, h.state({ ...profile, ...edited }, 1)); await tick();
  check('Profilbestätigung lässt alle Modellknöpfe während Überarbeitung gesperrt', h.run.disabled && h.rewriteButtons.every(b => b.disabled));
  h.nav('mail'); h.dispatchRun(); h.dispatchRewrite('en');
  check('Menü und Zusatzereignisse nach Profilbestätigung senden keine weitere Modellanfrage', modelPosts(h).length === 2 && h.pending.length === 1);
  await finishModelRequests(h, 'Erfundener bestätigter herzlicher Entwurf');
  check('Überarbeitungsantwort erhält neue Firmenangaben und richtige Ergebniszuordnung', Object.entries(edited).every(([k, v]) => h.values()[k] === v) && captionIs(h, 'Überarbeitet'));
  check('Nur bestätigte Überarbeitung ergänzt Verlauf und Nutzung', JSON.parse(h.local.get('ki-helfer-verlauf')).length === 2 && h.get('#genutzt').textContent === '2 von 600' && !h.run.disabled && rewriteReady(h));
});

await testcase('Nachbearbeiten: aktuelle Starter-Sperre bleibt nach Überarbeitung bestehen', async () => {
  const h = await withDraft(); h.clickRewrite('it'); h.clickTab('social');
  check('Starter-Sperre und Bearbeitungsbusyzustand gelten gleichzeitig', h.run.disabled && h.rewriteButtons.every(b => b.disabled));
  await finishModelRequests(h, 'Erfundene italienische Fassung eines gültigen E-Mail-Entwurfs');
  check('Antwort gibt die aktuell ausgeschlossene Social-Aufgabe nicht frei', h.run.disabled);
  check('Vorhandener Entwurf bleibt auch bei gesperrter Auswahl manuell bearbeitbar', rewriteReady(h) && captionIs(h, 'Überarbeitet'));
  h.clickTab('mail'); check('Zurück auf erlaubter Aufgabe ist normale Bedienung wieder frei', !h.run.disabled && modelPosts(h).length === 2);
});

await testcase('Nachbearbeiten: gültiger Verlaufsabruf statt Wartetext ist manuell bearbeitbar', async () => {
  const entry = { t: 1760000000000, a: 'mail', i: 'Erfundene historische Anfrage', o: 'Erfundener gültiger historischer E-Mail-Entwurf' };
  const h = await loaded(profile, [entry]); h.nav('verlauf'); h.openHistory(0);
  check('Gültiger Verlaufseintrag aktiviert vorhandene Bearbeitungsleiste', rewriteReady(h) && captionIs(h, 'E-Mail-Antwort'));
  if (rewriteReady(h)) h.clickRewrite('en'); else h.dispatchRewrite('en');
  check('Verlaufsbearbeitung sendet genau den abgerufenen Text', modelPosts(h).length === 1 && rewriteBodyIs(modelPosts(h)[0].body, 'en', entry.o));
  await finishModelRequests(h, 'Erfundene englische Fassung des historischen Entwurfs', 1);
  check('Bearbeiteter Verlauf erhält neue Quelle und bewahrt den alten Eintrag', captionIs(h, 'Überarbeitet') && JSON.parse(h.local.get('ki-helfer-verlauf')).length === 2);
});

for (const failure of ['HTTP', 'Netz', 'JSON']) await testcase('Nachbearbeiten: historischer Entwurf während fehlschlagendem Hauptlauf wird danach nicht unsichtbar verwendet ' + failure, async () => {
  const entry = { t: 1760000000010, a: 'mail', i: 'Erfundene ältere Kundenmail', o: 'Erfundener gültiger älterer E-Mail-Entwurf' };
  const h = await loaded(profile, [entry]), historyBefore = h.local.get('ki-helfer-verlauf');
  h.nav('mail'); h.input.value = 'Erfundene neue Kundenmail mit späterem Fehler'; h.clickRun();
  h.nav('verlauf'); h.openHistory(0);
  check(failure + ': während Hauptlauf geöffneter Verlauf ist sichtbar, bleibt aber zur Bearbeitung gesperrt', h.output.textContent === entry.o && h.run.disabled && h.rewriteButtons.every(b => b.disabled));
  if (failure === 'HTTP') h.reply({ ok: false, fehler: 'Erfundene Störung im neuen Hauptlauf' }, 503);
  else if (failure === 'Netz') h.networkError(); else h.jsonError();
  await tick();
  check(failure + ': Hauptfehler entfernt Ausgabe, Quelle und Kopiermöglichkeit', h.output.textContent === '' && captionHidden(h) && h.copy.hidden);
  check(failure + ': ohne sichtbaren gültigen Entwurf sind Bearbeitungsleiste und ihre Knöpfe verborgen oder gesperrt', h.rewrite.hidden && h.rewriteButtons.every(b => b.disabled));
  check(failure + ': Hauptfehler verändert weder alten Verlauf noch Nutzung', h.local.get('ki-helfer-verlauf') === historyBefore && h.get('#genutzt').textContent === '0 von 100');
  h.dispatchRewrite('kuerzer');
  check(failure + ': direkter Bearbeitungsklick nach Hauptfehler sendet keinen unsichtbaren alten Text', modelPosts(h).length === 1 && h.pending.length === 0);
  // Eine fehlerhafte Gegenprobe wird vollständig abgearbeitet, ohne sie als Erfolg zu werten.
  await finishModelRequests(h, 'Erfundene unerwünschte Überarbeitung aus der Gegenprobe', 1);
  const index = JSON.parse(h.local.get('ki-helfer-verlauf')).findIndex(e => e.o === entry.o);
  if (index < 0) throw Error('Alter Verlaufseintrag wurde unerwartet entfernt');
  h.nav('verlauf'); h.openHistory(index);
  check(failure + ': bewusst erneut geöffneter alter Entwurf ist wieder sichtbar und bearbeitbar', h.output.textContent === entry.o && captionIs(h, 'E-Mail-Antwort') && rewriteReady(h));
  if (rewriteReady(h)) h.clickRewrite('en'); else h.dispatchRewrite('en');
  check(failure + ': erst bewusste erneute Bearbeitung sendet wieder den ausgewählten gültigen Text', rewriteBodyIs(modelPosts(h).at(-1).body, 'en', entry.o));
  await finishModelRequests(h, 'Erfundene bestätigte englische Fassung des erneut geöffneten Entwurfs', 1);
  check(failure + ': nur die bewusste erfolgreiche Bearbeitung ergänzt einen Verlaufseintrag', modelPosts(h).length === 2 && JSON.parse(h.local.get('ki-helfer-verlauf')).length === 2 && h.get('#genutzt').textContent === '1 von 100' && captionIs(h, 'Überarbeitet'));
});

async function withReworkedDraft(options = {}) {
  const h = await withDraft(options), original = h.output.textContent;
  h.clickRewrite('kuerzer');
  h.reply({ ok: true, text: 'Erfundener bestätigter kurzer Entwurf aus einer Überarbeitung', genutzt: 2 }); await tick();
  return { h, original, entry: JSON.parse(h.local.get('ki-helfer-verlauf'))[0] };
}
function onlyToolVisible(h) { return h.sections.filter(s => !s.hidden).length === 1 && !h.get('#werkzeug').hidden; }
function selectedToolTabs(h) { return h.get('#werkzeug').querySelectorAll('.kh-tab').filter(t => t.getAttribute('aria-selected') === 'true').map(t => t.dataset.aufgabe); }

await testcase('Überarbeiteter Verlauf: tatsächlich erzeugten Eintrag öffnen, kopieren und bewusst erneut bearbeiten', async () => {
  const { h, original, entry } = await withReworkedDraft(), stored = h.local.get('ki-helfer-verlauf'), count = modelPosts(h).length;
  check('Erfolgreiche Überarbeitung speichert ihre tatsächliche Aufgabe und ursprüngliche Eingabe', entry.a === 'ueberarbeiten' && entry.i === original && entry.o === h.output.textContent);
  h.nav('verlauf'); h.openHistory(0);
  check('Überarbeiteter Verlauf öffnet genau den bestehenden Werkzeugbereich', onlyToolVisible(h));
  check('Überarbeiteter Verlauf lädt Eingabe, bestätigten Text und richtige Ergebnisquelle', h.input.value === entry.i && h.output.textContent === entry.o && captionIs(h, 'Überarbeitet'));
  check('Öffnen des überarbeiteten Eintrags verändert weder Verlauf noch Modellkontingent', h.local.get('ki-helfer-verlauf') === stored && modelPosts(h).length === count && h.get('#genutzt').textContent === '2 von 100');
  if (onlyToolVisible(h)) { h.clickCopy(); await tick(); }
  check('Kopie ist aus dem sichtbaren Werkzeug erreichbar und enthält nur den überarbeiteten Text', onlyToolVisible(h) && h.clipboard.at(-1) === entry.o);
  if (onlyToolVisible(h)) h.clickRewrite('fr'); else h.dispatchRewrite('fr');
  check('Erst bewusste neue Überarbeitung sendet den wieder geöffneten fertigen Text', modelPosts(h).length === count + 1 && rewriteBodyIs(modelPosts(h).at(-1).body, 'fr', entry.o));
  h.reply({ ok: true, text: 'Erfundene französische Fassung des erneut geöffneten Entwurfs', genutzt: 3 }); await tick();
  check('Bestätigte erneute Überarbeitung bleibt sichtbar und ergänzt genau einen Eintrag', onlyToolVisible(h) && captionIs(h, 'Überarbeitet') && JSON.parse(h.local.get('ki-helfer-verlauf')).length === 3 && h.get('#genutzt').textContent === '3 von 100');
});

for (const choice of [
  { plan: 'starter', task: 'mail', disabled: false },
  { plan: 'starter', task: 'social', disabled: true },
  { plan: 'pro', task: 'einwand', disabled: false },
  { plan: 'pro', task: 'social', disabled: false },
]) await testcase('Überarbeiteter Verlauf: Hauptauswahl und Rechte erhalten ' + choice.plan + '/' + choice.task, async () => {
  const { h, entry } = await withReworkedDraft({ plan: choice.plan });
  h.nav(choice.task); const tabs = selectedToolTabs(h), count = modelPosts(h).length;
  h.nav('verlauf'); h.openHistory(0);
  check(choice.plan + '/' + choice.task + ': bestehendes Werkzeug statt leerem Arbeitsplatz sichtbar', onlyToolVisible(h));
  check(choice.plan + '/' + choice.task + ': vorher gewählte Hauptaufgabe bleibt ausgewählt', equal(selectedToolTabs(h), tabs) && equal(tabs, [choice.task]));
  check(choice.plan + '/' + choice.task + ': Starter-/Pro-Berechtigung bleibt unverändert', h.run.disabled === choice.disabled);
  check(choice.plan + '/' + choice.task + ': Ergebnis ist richtig zugeordnet und vorhandene Nachbearbeitung bedienbar', captionIs(h, 'Überarbeitet') && h.output.textContent === entry.o && rewriteReady(h));
  check(choice.plan + '/' + choice.task + ': Verlaufsabruf startet keinen weiteren Modellauftrag', modelPosts(h).length === count && h.pending.length === 0);
});

await testcase('Normaler Verlauf: Mail öffnet weiterhin die passende Hauptaufgabe', async () => {
  const { h } = await withReworkedDraft({ plan: 'pro' }); h.nav('social'); const count = modelPosts(h).length;
  h.nav('verlauf'); h.openHistory(1);
  check('Normaler Mail-Eintrag öffnet weiterhin genau das Werkzeug', onlyToolVisible(h));
  check('Normaler Mail-Eintrag wählt weiterhin die tatsächliche Hauptaufgabe aus', equal(selectedToolTabs(h), ['mail']) && !h.run.disabled);
  check('Normaler Mail-Eintrag zeigt seine ursprüngliche Quelle und seinen fertigen Text', captionIs(h, 'E-Mail-Antwort') && h.output.textContent === 'Erfundener gültiger E-Mail-Entwurf zum manuellen Bearbeiten');
  check('Normaler Verlaufsabruf erzeugt keinen zusätzlichen Modellaufruf', modelPosts(h).length === count && h.pending.length === 0);
});

await testcase('Überarbeiteter Verlauf: Öffnen während Hauptlauf erhält den gemeinsamen Requestschutz', async () => {
  const { h, entry } = await withReworkedDraft(), stored = h.local.get('ki-helfer-verlauf');
  h.input.value = 'Erfundene neue Kundenanfrage während erneutem Verlaufsabruf'; h.clickRun();
  const count = modelPosts(h).length;
  h.nav('verlauf'); h.openHistory(0);
  check('Überarbeiteter Eintrag bleibt beim wartenden Hauptlauf sichtbar', onlyToolVisible(h) && h.output.textContent === entry.o && captionIs(h, 'Überarbeitet'));
  check('Verlaufsabruf entsperrt weder normalen Auftrag noch Überarbeitung', h.run.disabled && h.rewriteButtons.every(b => b.disabled));
  h.dispatchRun(); h.dispatchRewrite('kuerzer');
  check('Direkte Zusatzereignisse nach Verlaufsabruf bleiben ohne weiteren Modellauftrag', modelPosts(h).length === count && h.pending.length === 1);
  h.reply({ ok: false, fehler: 'Erfundene Störung während erneutem Verlaufsabruf' }, 503); await tick();
  check('Normaler Fehler bereinigt Ausgabe und Ergebniscache ohne alten Verlauf zu löschen', h.output.textContent === '' && captionHidden(h) && h.copy.hidden && h.rewrite.hidden && h.local.get('ki-helfer-verlauf') === stored);
  h.nav('verlauf'); h.openHistory(0);
  check('Bewusst erneut geöffneter überarbeiteter Eintrag wird wieder sichtbar und bearbeitbar', onlyToolVisible(h) && h.output.textContent === entry.o && captionIs(h, 'Überarbeitet') && rewriteReady(h));
  check('Auch die bewusste Wiederöffnung bleibt ohne automatischen Modellaufruf', modelPosts(h).length === count && h.pending.length === 0);
});

for (const plan of ['starter', 'pro']) {
  for (const task of tasks) await testcase('Vorhandenes Aufgabenmenü öffnet das Werkzeug ' + plan + '/' + task, async () => {
    const h = await loaded(profile, [], { plan }); h.nav('profil'); h.nav(task);
    check(plan + '/' + task + ': genau der Werkzeugbereich ist sichtbar', onlyToolVisible(h));
    check(plan + '/' + task + ': Menü wählt den vorhandenen Reiter', equal(selectedToolTabs(h), [task]));
    check(plan + '/' + task + ': bestehende Paketberechtigung bleibt erhalten', h.run.disabled === (plan === 'starter' && ['einwand', 'bewertung', 'social'].includes(task)));
    check(plan + '/' + task + ': Navigation erhält Firmenwissen und erzeugt keinen Entwurf', equal(h.values(), profile) && modelPosts(h).length === 0 && h.pending.length === 0);
  });

  await testcase('Zahlungserinnerung aus gespeichertem Verlauf öffnen ' + plan, async () => {
    const entry = { t: 1760000000020, a: 'zahlung', i: 'Erfundene offene Rechnung ohne neue Gebühren', o: 'Erfundene höfliche Zahlungserinnerung zur manuellen Prüfung' };
    const h = await loaded(profile, [entry], { plan }), stored = h.local.get('ki-helfer-verlauf');
    h.nav('verlauf'); h.openHistory(0);
    check(plan + ': gespeicherte Zahlungserinnerung öffnet den sichtbaren Werkzeugbereich', onlyToolVisible(h));
    check(plan + ': gespeicherte Aufgabe und Starter-/Pro-Bedienung sind korrekt', equal(selectedToolTabs(h), ['zahlung']) && !h.run.disabled);
    check(plan + ': Eingabe, Antwort und Quellenbezeichnung der Erinnerung bleiben erhalten', h.input.value === entry.i && h.output.textContent === entry.o && captionIs(h, 'Zahlungserinnerung'));
    check(plan + ': Abruf verändert weder gespeicherten Verlauf noch Kontingent', h.local.get('ki-helfer-verlauf') === stored && h.get('#genutzt').textContent === '0 von ' + (plan === 'pro' ? '600' : '100') && modelPosts(h).length === 0);
    if (onlyToolVisible(h)) { h.clickCopy(); await tick(); }
    check(plan + ': fertige Erinnerung ist im sichtbaren Werkzeug kopierbar', onlyToolVisible(h) && h.clipboard.at(-1) === entry.o);
  });

  await testcase('Tatsächlich erzeugte Zahlungserinnerung wieder öffnen ' + plan, async () => {
    const h = await loaded(profile, [], { plan }); h.nav('mail'); h.clickTab('zahlung');
    const input = 'Erfundene Rechnung 42 ist seit zehn Tagen offen, Betrag CHF 50', output = 'Erfundene Zahlungserinnerung für die bewusst gewählte Rechnung';
    h.input.value = input; h.clickRun();
    check(plan + ': vorhandener Reiter sendet genau eine Zahlungserinnerung', modelPosts(h).length === 1 && equal(modelPosts(h)[0].body, { aufgabe: 'zahlung', text: input }));
    h.reply({ ok: true, text: output, genutzt: 1 }); await tick();
    const stored = h.local.get('ki-helfer-verlauf'); h.nav('verlauf'); h.openHistory(0);
    check(plan + ': erzeugte Erinnerung bleibt nach Verlaufsabruf sichtbar', onlyToolVisible(h));
    check(plan + ': tatsächliche Aufgabe, Eingabe und Ausgabe bleiben richtig zugeordnet', equal(selectedToolTabs(h), ['zahlung']) && h.input.value === input && h.output.textContent === output && captionIs(h, 'Zahlungserinnerung'));
    check(plan + ': Wiederöffnen löst weder neue Generierung noch weitere Nutzung aus', modelPosts(h).length === 1 && h.pending.length === 0 && h.local.get('ki-helfer-verlauf') === stored && h.get('#genutzt').textContent === '1 von ' + (plan === 'pro' ? '600' : '100'));
  });
}

// Kaufoptionen auf der Angebotsseite: echte Preisanker, kontrollierter Transport und Testuhr.
function kaufHarness(options = {}) {
  const html = readFileSync(new URL('../ki-helfer.html', import.meta.url), 'utf8');
  const anchors = [...html.matchAll(/<a\b([^>]*data-plan="[^"]+"[^>]*)>([^<]*)<\/a>/g)];
  const created = [], requests = [], timers = new Map(), focus = [];
  let now = 0, nextTimer = 0;
  const wrap = new Node(), grid = new Node(); wrap.appendChild(grid);
  let document;
  const decorate = node => {
    let disabled = node.disabled;
    Object.defineProperty(node, 'disabled', { get: () => disabled, set: value => {
      disabled = value; if (value && document.activeElement === node) document.activeElement = document.body;
    } });
    node.focus = opts => { document.activeElement = node; focus.push({ node, opts }); };
    Object.defineProperty(node, 'href', { get: () => node.getAttribute('href') || '', set: v => node.setAttribute('href', v) });
    return node;
  };
  const plans = anchors.map(([, attrs, text]) => {
    const n = decorate(new Node());
    n.dataset.plan = attrs.match(/data-plan="([^"]+)"/)[1];
    n.dataset.text = attrs.match(/data-text="([^"]+)"/)[1];
    n.textContent = text; n.setAttribute('aria-disabled', 'true'); n.className = 'kh-btn sek';
    return n;
  });
  if (plans.length !== 2) throw Error('Die zwei echten Preisanker fehlen im Kauf-Harness');
  document = { body: Object.assign(new Node(), { dataset: { seite: 'angebot' } }), activeElement: null,
    querySelector: s => s === '#preise .kh-preise' ? grid : null,
    querySelectorAll: s => s === '[data-plan]' ? plans : [],
    createElement: tag => { const n = decorate(new Node()); n.tagName = tag.toUpperCase(); created.push(n); return n; } };
  const context = { document, window: { matchMedia: () => ({ matches: true }) }, matchMedia: () => ({ matches: true }), location: { search: '' },
    URLSearchParams, Promise, JSON, String, Object, Array, Date, Math,
    setTimeout: (fn, ms) => { const id = ++nextTimer; timers.set(id, { fn, at: now + ms }); return id; },
    clearTimeout: id => timers.delete(id),
    fetch: (url, opts) => {
      if (url !== '/data/ki-helfer-stripe.json') throw Error('Unerlaubter Kauf-Harness-Aufruf: ' + url);
      const r = { url, opts, jsonCalls: 0 }; requests.push(r);
      return new Promise((resolve, reject) => { r.resolve = resolve; r.reject = reject; });
    } };
  if (!options.withoutAbort) context.AbortController = AbortController;
  vm.createContext(context); vm.runInContext(source, context);
  const retry = () => created.find(n => n.id === 'kauf-retry');
  function clickRetry(direct = false) {
    const button = retry(); if (!button || (!direct && (button.disabled || button.parent?.hidden))) return false;
    document.activeElement = button;
    for (const fn of button.listeners.get('click') || []) fn.call(button, { preventDefault() {} });
    return true;
  }
  function reply(index, data, status = 200) {
    const r = requests[index]; if (!r) return false;
    r.resolve({ status, ok: status >= 200 && status < 300, json: () => { r.jsonCalls++; return Promise.resolve(data); } }); return true;
  }
  return { plans, requests, timers, focus, retry, clickRetry,
    active: () => document.activeElement,
    body: document.body,
    focusOther: () => { const field = new Node(); document.activeElement = field; return field; },
    notice: () => created.find(n => n.id === 'kauf-meld'),
    message: () => created.find(n => n.id === 'kauf-status')?.textContent || '',
    advance: ms => { now += ms; for (const [id, t] of [...timers]) if (t.at <= now) { timers.delete(id); t.fn(); } },
    reply, fail: index => requests[index]?.reject(new Error('Erfundene Netzstörung')),
    headers: (index, json) => { const r = requests[index]; if (!r) return false; r.resolve({ status: 200, ok: true, json: () => { r.jsonCalls++; return json(); } }); return true; },
  };
}
const kaufLinks = { starter: { link: 'https://buy.stripe.com/nur_erfundener_starter' }, pro: { link: 'https://buy.stripe.com/nur_erfundener_pro' } };
const kaufGesperrt = h => h.plans.every(a => !a.href && a.getAttribute('aria-disabled') === 'true');
const kaufFertig = h => h.plans.every(a => a.href === kaufLinks[a.dataset.plan].link && a.getAttribute('aria-disabled') === null);
const kaufFehler = h => !!h.notice() && !h.notice().hidden && /nicht geladen/i.test(h.message()) && !!h.retry() && !h.retry().disabled;

await testcase('Kaufoptionen: unveränderte Links bei Erfolg', async () => {
  const h = kaufHarness(); h.reply(0, kaufLinks); await tick();
  check('Kaufanker übernehmen beide konfigurierten Links exakt', kaufFertig(h));
  check('Normaler Erfolg bereinigt Frist und zeigt keine Fehlermeldung', h.timers.size === 0 && (!h.notice() || h.notice().hidden));
  h.advance(60000); await tick();
  check('Alte Frist verändert erfolgreiche Kaufziele nicht', kaufFertig(h) && h.requests.length === 1);
  check('Kaufprüfung bleibt ohne Anmeldung, Modell oder Checkoutabruf', h.requests.every(r => r.url === '/data/ki-helfer-stripe.json' && r.opts.cache === 'no-store') && h.focus.length === 0);
});

for (const phase of ['fetch', 'json']) await testcase('Kaufoptionen: Frist einschließlich ' + phase, async () => {
  const h = kaufHarness(); let body;
  if (phase === 'json') { h.headers(0, () => new Promise(resolve => { body = resolve; })); await tick(); }
  h.advance(14999); await tick();
  check(phase + ': vor Frist weiterhin genau ein wartender Kaufabruf', kaufGesperrt(h) && h.requests.length === 1 && h.plans.every(a => a.textContent === 'Lädt …'));
  h.advance(1); await tick();
  check(phase + ': Frist endet mit bedienbarer Wiederaufnahme', kaufFehler(h) && kaufGesperrt(h) && h.plans.every(a => a.textContent === 'Nicht geladen'));
  check(phase + ': Frist bereinigt und nur der bestehende Transport abgebrochen', h.timers.size === 0 && h.requests[0].opts.signal?.aborted === true && h.requests.length === 1);
  const before = h.message();
  if (phase === 'json') body(kaufLinks); else h.reply(0, kaufLinks);
  await tick();
  check(phase + ': verspäteter Erfolg bleibt ohne Kaufziel und Statusänderung', kaufGesperrt(h) && h.message() === before && h.requests.length === 1);
});

for (const failure of ['http500', 'http429', 'netz', 'json', 'null', 'liste']) await testcase('Kaufoptionen: ' + failure + ' mit manueller Erholung', async () => {
  const h = kaufHarness();
  if (failure === 'netz') h.fail(0);
  else if (failure === 'json') h.headers(0, () => Promise.reject(new SyntaxError('Erfundene JSON-Störung')));
  else h.reply(0, failure === 'null' ? null : failure === 'liste' ? [] : kaufLinks, failure === 'http500' ? 500 : failure === 'http429' ? 429 : 200);
  await tick();
  check(failure + ': Abruffehler bleibt getrennt von Produktverfügbarkeit', kaufFehler(h) && kaufGesperrt(h) && h.plans.every(a => a.textContent === 'Nicht geladen'));
  check(failure + ': kein automatischer Retry oder Resttimer', h.requests.length === 1 && h.timers.size === 0);
  h.clickRetry(); h.clickRetry(true); await tick();
  check(failure + ': bewusste Wiederaufnahme lädt genau einmal und sperrt Parallelklick', h.requests.length === 2 && h.retry()?.disabled === true && kaufGesperrt(h));
  h.reply(1, kaufLinks); await tick();
  check(failure + ': erneuter Erfolg aktiviert die richtigen Kaufanker', kaufFertig(h) && h.notice()?.hidden === true && h.timers.size === 0);
  check(failure + ': Retryfokus bleibt nach Erfolg auf einem sichtbaren Kaufziel', h.focus.length === 1 && h.focus[0].node === h.plans[0] && h.focus[0].opts.preventScroll === true);
});

for (const oldPhase of ['fetch', 'json-erfolg', 'json-fehler']) await testcase('Kaufoptionen: alte Antwort nach manuellem Neustart ' + oldPhase, async () => {
  const h = kaufHarness(); let resolveOld, rejectOld;
  if (oldPhase !== 'fetch') { h.headers(0, () => new Promise((resolve, reject) => { resolveOld = resolve; rejectOld = reject; })); await tick(); }
  h.advance(15000); await tick(); h.clickRetry(); await tick();
  const current = h.message();
  if (oldPhase === 'fetch') h.reply(0, kaufLinks); else if (oldPhase === 'json-erfolg') resolveOld(kaufLinks); else rejectOld(new Error('Alte JSON-Störung'));
  await tick();
  check(oldPhase + ': alte Antwort entsperrt den neuen Lauf nicht', h.requests.length === 2 && kaufGesperrt(h) && h.retry()?.disabled === true && h.message() === current && h.timers.size === 1);
  h.reply(1, kaufLinks); await tick(); h.advance(60000); await tick();
  check(oldPhase + ': nur neue Antwort bestimmt Kaufziele und bereinigt Timer', kaufFertig(h) && h.timers.size === 0 && h.requests.length === 2);
});

await testcase('Kaufoptionen: leere und teilweise Zuordnung bleibt gesperrt', async () => {
  const h = kaufHarness(); h.reply(0, {}); await tick();
  check('Bestätigte leere Zuordnung bleibt Bald verfügbar statt Abruffehler', kaufGesperrt(h) && h.plans.every(a => a.textContent === 'Bald verfügbar') && !/nicht geladen/i.test(h.message()));
  const p = kaufHarness(); p.reply(0, { starter: kaufLinks.starter, pro: { link: 'https://example.invalid/kein_eigener_checkout' } }); await tick();
  check('Gültiger Plan behält eigenen Link, fremder Plan bleibt gesperrt', p.plans[0].href === kaufLinks.starter.link && !p.plans[1].href && p.plans[1].getAttribute('aria-disabled') === 'true');
  check('Fehlende Zuordnung führt weder zu Ersatzcheckout noch weiteren Aufrufen', h.requests.length === 1 && p.requests.length === 1 && h.timers.size === 0 && p.timers.size === 0);
});

await testcase('Kaufoptionen: Frist und Wiederaufnahme ohne AbortController', async () => {
  const h = kaufHarness({ withoutAbort: true }); h.advance(15000); await tick();
  check('Fehlender AbortController verhindert sichtbares Fristende nicht', kaufFehler(h) && kaufGesperrt(h) && h.requests.length === 1);
  h.clickRetry(); h.reply(1, kaufLinks); await tick();
  const done = h.message(); h.fail(0); await tick();
  check('Später alter Fehler verändert manuell wiederhergestellte Links nicht', kaufFertig(h) && h.notice()?.hidden === true && h.message() === done && h.requests.length === 2 && h.timers.size === 0);
});

for (const outcome of ['erfolg', 'fehler', 'leer']) await testcase('Kaufoptionen: nativer Retryfokus bei ' + outcome, async () => {
  const complete = h => { if (outcome === 'fehler') h.fail(1); else h.reply(1, outcome === 'leer' ? {} : kaufLinks); };
  const h = kaufHarness(); h.fail(0); await tick(); h.clickRetry(); await tick();
  check(outcome + ': Deaktivierung verliert wie im Browser den Retryfokus', h.active() === h.body && h.retry()?.disabled === true && h.requests.length === 2);
  complete(h); await tick();
  const target = outcome === 'erfolg' ? h.plans[0] : h.retry();
  check(outcome + ': Abschluss erhält Tastaturweg ohne Scrollsprung', h.active() === target && h.focus.length === 1 && h.focus[0].opts.preventScroll === true && h.timers.size === 0);
  const other = kaufHarness(); other.fail(0); await tick(); other.clickRetry(); await tick(); const field = other.focusOther();
  complete(other); await tick();
  check(outcome + ': bewusst anderes Feld behält Fokus ohne weiteren Abruf', other.active() === field && other.focus.length === 0 && other.requests.length === 2 && other.timers.size === 0);
});

console.log(`${passed} ok, ${failed} Fehler, ${runtimeErrors} Laufzeitfehler, ${cases} Fälle, ${skipped} Folgeprüfungen übersprungen`);
process.exitCode = failed || runtimeErrors ? 1 : 0;
