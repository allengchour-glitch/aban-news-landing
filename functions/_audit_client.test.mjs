// Echte DE-/EN-Audit-Inlineclients mit synthetischen Lizenzantworten ausführen.
// Optional: node functions/_audit_client.test.mjs /privater/original-snapshot
// Keine echten Lizenz-, Modell-, Kauf- oder Netzaufrufe.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const root = process.argv[2] ? path.resolve(process.argv[2]) : fileURLToPath(new URL('../', import.meta.url));
let ok = 0, fehler = 0, laufzeitfehler = 0, faelle = 0;
const pruefe = (wert, name) => { if (wert) ok++; else { fehler++; console.error('FEHLER: ' + name); } };
const flush = async () => { for (let i = 0; i < 6; i++) await new Promise(resolve => setImmediate(resolve)); };
function warten() { let resolve, reject; const promise = new Promise((a, b) => { resolve = a; reject = b; }); return { promise, resolve, reject }; }
const antwort = (valid, status = 200) => ({ ok: status >= 200 && status < 300, status, json: async () => ({ valid }) });

function harness(lang, responder, gespeichert = 'demo-alter-schluessel') {
  const html = fs.readFileSync(path.join(root, lang === 'de' ? 'ki-audit.html' : 'en/ki-audit.html'), 'utf8');
  const source = [...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)]
    .find(m => m[1].includes("var KEY='aban_pro_key'") && m[1].includes('auditForm'))?.[1];
  if (!source) throw new Error('Audit-Inlineclient fehlt: ' + lang);
  const nodes = new Map(), storage = new Map(gespeichert ? [['aban_pro_key', gespeichert]] : []), writes = [], calls = [];
  function element(id = '') {
    const el = { id, value: 'Demo-Eingabe ' + id, hidden: false, disabled: false, className: '', style: {}, children: [], events: {},
      addEventListener(name, fn) { this.events[name] = fn; },
      appendChild(child) { this.children.push(child); }, scrollIntoView() {}, _text: '' };
    Object.defineProperty(el, 'textContent', { get() { return this._text; }, set(v) { this._text = String(v); this.children = []; } });
    return el;
  }
  function get(id) { if (!nodes.has(id)) nodes.set(id, element(id)); return nodes.get(id); }
  get('proUnlock').textContent = lang === 'de' ? 'Freischalten' : 'Unlock';
  get('auditRun').textContent = lang === 'de' ? 'Report erstellen' : 'Create report';
  get('auditRun').disabled = true;
  get('proStatus').hidden = true;
  get('unlockSub').textContent = 'Bestehender Hinweis';
  get('reportCard').hidden = true;
  get('proKey').value = '';
  vm.runInNewContext(source, {
    document: { getElementById: get, createElement: () => element() },
    localStorage: { getItem: key => storage.get(key) ?? null, setItem: (key, value) => { storage.set(key, value); writes.push([key, value]); } },
    fetch: (url, options) => {
      const call = { url, options }; calls.push(call);
      if (url === '/api/pro-validate') return Promise.resolve(responder(calls.filter(c => c.url === url).length, call));
      if (url === '/api/audit-report') return Promise.resolve({ status: 200, json: async () => ({ report: '# Synthetischer Testbericht\nNur lokale Testdaten.', grounded: false }) });
      throw new Error('Unerwarteter API-Aufruf: ' + url);
    },
  });
  function unlock(value, enter = false) {
    get('proKey').value = value;
    if (enter) get('proKey').events.keydown({ key: 'Enter', preventDefault() {} });
    else if (!get('proUnlock').disabled) get('proUnlock').events.click();
  }
  const snapshot = () => JSON.stringify({ status: get('proStatus').textContent, hidden: get('proStatus').hidden,
    locked: get('auditRun').disabled, note: get('lockedNote').style.display, hint: get('unlockSub').textContent,
    button: get('proUnlock').textContent, disabled: get('proUnlock').disabled, writes, stored: storage.get('aban_pro_key') });
  return { get, storage, writes, calls, unlock, snapshot,
    licenseCalls: () => calls.filter(c => c.url === '/api/pro-validate'),
    reports: () => calls.filter(c => c.url === '/api/audit-report'),
    submit: () => get('auditForm').events.submit({ preventDefault() {} }) };
}

async function fall(name, fn) {
  faelle++;
  try { await fn(); }
  catch (error) { laufzeitfehler++; console.error('LAUFZEITFEHLER: ' + name + ': ' + error.message); }
}

for (const lang of ['de', 'en']) {
  for (const art of ['ungueltig', 'gueltig', 'json-ungueltig', 'json-gueltig']) {
    await fall(lang + '/alter-' + art, async () => {
      const alt = warten();
      const h = harness(lang, n => n === 1 ? art.startsWith('json-') ? { status: 200, json: () => alt.promise } : alt.promise : antwort(true));
      await flush();
      h.unlock('demo-neuer-schluessel'); await flush();
      pruefe(!h.get('auditRun').disabled && h.get('lockedNote').style.display === 'none', lang + '/' + art + ': neuer Schlüssel bestätigt');
      pruefe(h.storage.get('aban_pro_key') === 'demo-neuer-schluessel' && h.writes.length === 1, lang + '/' + art + ': nur neuer Schlüssel gespeichert');
      const zustand = h.snapshot();
      const valid = art.endsWith('gueltig') && !art.endsWith('ungueltig');
      alt.resolve(art.startsWith('json-') ? { valid } : antwort(valid)); await flush();
      pruefe(h.snapshot() === zustand, lang + '/' + art + ': verspätete Antwort verändert Freigabe und Speicher nicht');
      h.submit(); await flush();
      pruefe(h.reports().length === 1 && h.reports()[0].options.headers['X-Pro-Key'] === 'demo-neuer-schluessel', lang + '/' + art + ': Report nutzt neu bestätigten Schlüssel');
      pruefe(!h.get('reportCard').hidden && h.get('reportOut').children.length === 2, lang + '/' + art + ': vorhandene Reportanzeige bleibt bedienbar');
      const body = JSON.parse(h.reports()[0].options.body);
      pruefe(body.brand === 'Demo-Eingabe aBrand' && (lang === 'de' ? !('lang' in body) : body.lang === 'en'), lang + '/' + art + ': Eingaben und Berichtssprache erhalten');
      pruefe(h.licenseCalls().length === 2, lang + '/' + art + ': keine automatische Lizenzwiederholung');
    });
  }

  for (const art of ['gueltig', 'ungueltig', 'netzfehler', 'jsonfehler']) {
    await fall(lang + '/altes-finally-' + art, async () => {
      const alt = warten(), neu = warten();
      const h = harness(lang, n => n === 1 ? art === 'jsonfehler' ? { status: 200, json: () => alt.promise } : alt.promise : neu.promise);
      h.unlock('demo-neuer-schluessel'); await flush();
      pruefe(h.get('proUnlock').disabled, lang + '/' + art + ': manuelle Prüfung läuft');
      if (art === 'netzfehler' || art === 'jsonfehler') alt.reject(new Error('Synthetischer Fehler'));
      else alt.resolve(antwort(art === 'gueltig'));
      await flush();
      pruefe(h.get('proUnlock').disabled && /Prüfe|Checking/.test(h.get('proUnlock').textContent), lang + '/' + art + ': altes Finally entsperrt neuere Prüfung nicht');
      pruefe(h.writes.length === 0 && h.get('unlockSub').textContent === 'Bestehender Hinweis', lang + '/' + art + ': alte Antwort schreibt oder meldet nichts');
      neu.resolve(antwort(true)); await flush();
      pruefe(!h.get('proUnlock').disabled && !h.get('auditRun').disabled && h.storage.get('aban_pro_key') === 'demo-neuer-schluessel', lang + '/' + art + ': jüngste Prüfung endet normal');
      pruefe(h.licenseCalls().length === 2, lang + '/' + art + ': genau zwei bewusste Versuche');
    });
  }

  for (const art of ['gueltig', 'ungueltig', 'netzfehler', 'jsonfehler']) {
    await fall(lang + '/zwei-enter-' + art, async () => {
      const alt = warten();
      const h = harness(lang, n => n === 1 ? antwort(true) : n === 2 ? art === 'jsonfehler' ? { status: 200, json: () => alt.promise } : alt.promise : antwort(true));
      await flush();
      h.unlock('demo-enter-eins', true); h.unlock('demo-enter-zwei', true); await flush();
      const zustand = h.snapshot();
      if (art === 'netzfehler' || art === 'jsonfehler') alt.reject(new Error('Synthetischer Fehler'));
      else alt.resolve(antwort(art === 'gueltig'));
      await flush();
      pruefe(h.snapshot() === zustand, lang + '/' + art + ': älterer manueller Versuch überschreibt jüngsten nicht');
      pruefe(h.storage.get('aban_pro_key') === 'demo-enter-zwei' && !h.get('auditRun').disabled, lang + '/' + art + ': jüngster Enter-Schlüssel bleibt freigeschaltet');
      h.submit(); await flush();
      pruefe(h.reports()[0]?.options.headers['X-Pro-Key'] === 'demo-enter-zwei', lang + '/' + art + ': Report nutzt jüngsten Enter-Schlüssel');
      pruefe(h.licenseCalls().length === 3, lang + '/' + art + ': keine zusätzliche automatische Anfrage');
    });
  }

  await fall(lang + '/jüngste-ablehnung', async () => {
    const alt = warten(), h = harness(lang, n => n === 1 ? alt.promise : antwort(false));
    h.unlock('demo-abgelehnt'); await flush();
    const zustand = h.snapshot(); alt.resolve(antwort(true)); await flush();
    pruefe(h.snapshot() === zustand && h.get('auditRun').disabled, lang + ': alte Gültigkeit hebt neuere Ablehnung nicht auf');
    pruefe(h.writes.length === 0, lang + ': abgelehnter neuer Schlüssel wird nicht gespeichert');
  });

  await fall(lang + '/harmlose-reihenfolge', async () => {
    const h = harness(lang, n => antwort(n !== 1)); await flush();
    pruefe(h.get('auditRun').disabled, lang + ': bestätigte erste Ablehnung sperrt');
    h.unlock('  demo-spaeter-gueltig  '); await flush();
    pruefe(!h.get('auditRun').disabled && h.storage.get('aban_pro_key') === 'demo-spaeter-gueltig', lang + ': spätere gültige Prüfung schaltet frei und trimmt wie bisher');
    pruefe(!h.get('proUnlock').disabled && h.writes.length === 1, lang + ': aktuelle Bedienung und Speicherung erhalten');
  });

  await fall(lang + '/ohne-gespeicherten-schluessel', async () => {
    const h = harness(lang, () => antwort(true), '');
    pruefe(h.licenseCalls().length === 0 && h.get('auditRun').disabled, lang + ': kein stiller Aufruf ohne gespeicherten Schlüssel');
    h.unlock('demo-erster-schluessel'); await flush();
    pruefe(h.licenseCalls().length === 1 && !h.get('auditRun').disabled, lang + ': erste manuelle Prüfung bleibt möglich');
  });

  await fall(lang + '/leere-eingabe', async () => {
    const alt = warten(), h = harness(lang, () => alt.promise);
    h.unlock('   ', true); alt.resolve(antwort(true)); await flush();
    pruefe(h.licenseCalls().length === 1 && !h.get('auditRun').disabled, lang + ': leere Eingabe verwirft laufende echte Prüfung nicht');
    pruefe(h.storage.get('aban_pro_key') === 'demo-alter-schluessel', lang + ': unveränderte Prüfung darf normal speichern');
  });
}

console.log(`${ok} Audit-Clientbedingungen grün, ${fehler} Fehler, ${laufzeitfehler} Laufzeitfehler in ${faelle} Fällen.`);
process.exitCode = fehler || laufzeitfehler ? 1 : 0;
