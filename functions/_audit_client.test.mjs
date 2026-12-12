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
const lizenzAntwort = (body, status = 200) => ({ ok: status >= 200 && status < 300, status, json: async () => body });
const antwort = (valid, status = 200) => lizenzAntwort({ valid }, status);

function testUhr() {
  let jetzt = 0, nr = 0;
  const timer = new Map();
  return {
    setTimeout(fn, ms) { const id = ++nr; timer.set(id, { fn, zeit: jetzt + ms }); return id; },
    clearTimeout(id) { timer.delete(id); },
    offen: () => timer.size,
    async weiter(ms) {
      const ziel = jetzt + ms;
      for (;;) {
        const next = [...timer].sort((a, b) => a[1].zeit - b[1].zeit).find(([, t]) => t.zeit <= ziel);
        if (!next) break;
        jetzt = next[1].zeit; timer.delete(next[0]); next[1].fn(); await flush();
      }
      jetzt = ziel; await flush();
    },
  };
}

function harness(lang, responder, gespeichert = 'demo-alter-schluessel', reportResponder = null) {
  const html = fs.readFileSync(path.join(root, lang === 'de' ? 'ki-audit.html' : 'en/ki-audit.html'), 'utf8');
  const source = [...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)]
    .find(m => m[1].includes("var KEY='aban_pro_key'") && m[1].includes('auditForm'))?.[1];
  if (!source) throw new Error('Audit-Inlineclient fehlt: ' + lang);
  const nodes = new Map(), storage = new Map(gespeichert ? [['aban_pro_key', gespeichert]] : []), writes = [], calls = [], uhr = testUhr();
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
  get('groundBadge').hidden = true;
  get('proKey').value = '';
  vm.runInNewContext(source, {
    AbortController, setTimeout: uhr.setTimeout, clearTimeout: uhr.clearTimeout,
    document: { getElementById: get, createElement: () => element() },
    localStorage: { getItem: key => storage.get(key) ?? null, setItem: (key, value) => { storage.set(key, value); writes.push([key, value]); } },
    fetch: (url, options) => {
      const call = { url, options }; calls.push(call);
      if (url === '/api/pro-validate') return Promise.resolve(responder(calls.filter(c => c.url === url).length, call));
      if (url === '/api/audit-report') return Promise.resolve(reportResponder ? reportResponder(calls.filter(c => c.url === url).length, call) : { status: 200, json: async () => ({ report: '# Synthetischer Testbericht\nNur lokale Testdaten.', grounded: false }) });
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
  return { get, storage, writes, calls, unlock, snapshot, uhr,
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
      const h = harness(lang, n => n === 1 ? art.startsWith('json-') ? { ok: true, status: 200, json: () => alt.promise } : alt.promise : antwort(true));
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
      const h = harness(lang, n => n === 1 ? art === 'jsonfehler' ? { ok: true, status: 200, json: () => alt.promise } : alt.promise : neu.promise);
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
      const h = harness(lang, n => n === 1 ? antwort(true) : n === 2 ? art === 'jsonfehler' ? { ok: true, status: 200, json: () => alt.promise } : alt.promise : antwort(true));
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

  const stoerung = h => /konnte nicht geprüft|could not be checked/i.test(h.get('unlockSub').textContent);
  const ablehnung = h => /ungültig|abgelaufen|invalid|expired/i.test(h.get('unlockSub').textContent);
  const unbestaetigt = [
    ['http500-trotz-valid', { valid: true }, 500],
    ['http429-trotz-valid', { valid: true }, 429],
    ['http503-trotz-false', { valid: false }, 503],
    ['http400-trotz-false', { valid: false }, 400],
    ['valid-text-false', { valid: 'false' }],
    ['valid-text-true', { valid: 'true' }],
    ['valid-zahl', { valid: 1 }],
    ['valid-liste', { valid: [] }],
    ['valid-objekt', { valid: {} }],
    ['valid-null', { valid: null }],
    ['valid-fehlt', {}],
    ['antwort-null', null],
    ['antwort-liste', []],
    // Tatsächlicher Vertrag bei Lemon-Fehlern: HTTP200, keine bestätigte Ablehnung.
    ['anbieterfehler', { valid: false, status: 'error', tier: null }],
    ['widerspruechlicher-anbieterfehler', { valid: true, status: 'error' }],
    ['expliziter-fehler', { valid: false, error: 'server' }],
    ['fehler-trotz-valid', { valid: true, error: 'server' }],
  ];
  for (const [name, body, status = 200] of unbestaetigt) {
    await fall(lang + '/unbestaetigt-' + name, async () => {
      const h = harness(lang, n => n === 1 ? lizenzAntwort(body, status) : antwort(true), '');
      h.unlock('demo-zu-pruefen'); await flush();
      pruefe(h.get('auditRun').disabled, lang + '/' + name + ': keine neue Freigabe aus unbestätigter Antwort');
      pruefe(h.writes.length === 0 && !h.storage.has('aban_pro_key'), lang + '/' + name + ': unbestätigter Schlüssel nicht gespeichert');
      pruefe(h.get('proKey').value === 'demo-zu-pruefen', lang + '/' + name + ': Eingabe bleibt erhalten');
      pruefe(stoerung(h) && !ablehnung(h), lang + '/' + name + ': Störung wird nicht als ungültiger Schlüssel ausgegeben');
      pruefe(!h.get('proUnlock').disabled && h.licenseCalls().length === 1, lang + '/' + name + ': Knopf wieder bedienbar, keine automatische Wiederholung');
      h.unlock('demo-zu-pruefen'); await flush();
      pruefe(!h.get('auditRun').disabled && h.storage.get('aban_pro_key') === 'demo-zu-pruefen', lang + '/' + name + ': manuelle Wiederprüfung kann normal freischalten');
      pruefe(!stoerung(h) && !ablehnung(h), lang + '/' + name + ': bestätigte Wiederprüfung entfernt alten Fehlerhinweis');
      pruefe(h.licenseCalls().length === 2 && h.writes.length === 1 && !h.get('proUnlock').disabled, lang + '/' + name + ': nur die bewusste zweite Prüfung speichert');
    });
  }

  for (const [name, body, gueltig] of [
    ['aktiv', { valid: true, status: 'active', tier: 'monthly' }, true],
    ['inaktiv', { valid: true, status: 'inactive', tier: 'yearly' }, true],
    ['abgelaufen', { valid: false, status: 'expired', tier: null }, false],
    ['ungueltig', { valid: false, status: 'invalid', tier: null }, false],
  ]) {
    await fall(lang + '/bestaetigte-antwort-' + name, async () => {
      const h = harness(lang, () => lizenzAntwort(body), '');
      h.unlock('  demo-bestaetigt  '); await flush();
      pruefe(h.get('auditRun').disabled === !gueltig, lang + '/' + name + ': echte boolesche Entscheidung erhalten');
      pruefe(h.writes.length === (gueltig ? 1 : 0), lang + '/' + name + ': nur gültiger Schlüssel gespeichert');
      pruefe(!stoerung(h) && (gueltig || ablehnung(h)), lang + '/' + name + ': bestätigte Ablehnung bleibt von Störung unterscheidbar');
      pruefe(h.licenseCalls().length === 1 && !h.get('proUnlock').disabled, lang + '/' + name + ': normale Einzelprüfung endet bedienbar');
      if (gueltig) {
        h.submit(); await flush();
        pruefe(h.reports()[0]?.options.headers['X-Pro-Key'] === 'demo-bestaetigt', lang + '/' + name + ': Report verwendet weiterhin bestätigten getrimmten Schlüssel');
      }
    });
  }

  await fall(lang + '/anbieterfehler-nach-bestaetigung', async () => {
    const h = harness(lang, n => n === 2 ? lizenzAntwort({ valid: false, status: 'error', tier: null }) : antwort(true));
    await flush(); h.unlock('demo-neuer-versuch'); await flush();
    pruefe(!h.get('auditRun').disabled && h.storage.get('aban_pro_key') === 'demo-alter-schluessel', lang + ': Anbieterfehler ist kein Widerruf der früheren Bestätigung');
    pruefe(h.writes.length === 1 && h.get('proKey').value === 'demo-neuer-versuch', lang + ': nur alter bestätigter Speicherstand, neue Eingabe erhalten');
    pruefe(stoerung(h) && !ablehnung(h) && !h.get('proUnlock').disabled, lang + ': unbestätigte neue Prüfung verständlich wiederaufnehmbar');
    h.submit(); await flush();
    pruefe(h.reports()[0]?.options.headers['X-Pro-Key'] === 'demo-alter-schluessel', lang + ': vorhandener Reportzugang behält früher bestätigten Schlüssel');
    h.unlock('demo-neuer-versuch'); await flush();
    pruefe(h.storage.get('aban_pro_key') === 'demo-neuer-versuch' && !stoerung(h), lang + ': neue Bestätigung ersetzt alten Schlüssel und Fehlerhinweis');
    h.submit(); await flush();
    pruefe(h.reports()[1]?.options.headers['X-Pro-Key'] === 'demo-neuer-versuch' && h.licenseCalls().length === 3, lang + ': Reportwechsel erst nach bewusster neuer Bestätigung');
  });

  for (const [name, body, status] of [
    ['anbieterfehler', { valid: false, status: 'error', tier: null }, 200],
    ['httpfehler', { valid: true }, 500],
  ]) {
    await fall(lang + '/stiller-' + name, async () => {
      const h = harness(lang, n => n === 1 ? lizenzAntwort(body, status) : antwort(true));
      await flush();
      pruefe(h.get('auditRun').disabled && h.writes.length === 0, lang + '/' + name + ': stille unbestätigte Antwort schaltet nicht frei');
      pruefe(h.storage.get('aban_pro_key') === 'demo-alter-schluessel' && h.get('proKey').value === '', lang + '/' + name + ': vorhandener Speicher und sichtbare Eingabe unverändert');
      pruefe(stoerung(h) && !ablehnung(h), lang + '/' + name + ': auch Startstörung bleibt erkennbar');
      pruefe(h.licenseCalls().length === 1 && !h.get('proUnlock').disabled, lang + '/' + name + ': keine stille Wiederholung');
      h.unlock('demo-manuell-nach-start'); await flush();
      pruefe(!h.get('auditRun').disabled && h.storage.get('aban_pro_key') === 'demo-manuell-nach-start' && !stoerung(h), lang + '/' + name + ': manuelle Wiederaufnahme nach Startstörung erfolgreich');
    });
  }

  for (const phase of ['transport', 'inhalt']) {
    for (const modus of ['manuell', 'still', 'bestaetigt']) {
      for (const spaetGueltig of [true, false]) {
        await fall(lang + '/frist-' + phase + '-' + modus + '-' + spaetGueltig, async () => {
          const alt = warten(), hangNr = modus === 'bestaetigt' ? 2 : 1;
          const h = harness(lang, n => n === hangNr
            ? phase === 'transport' ? alt.promise : { ok: true, status: 200, json: () => alt.promise }
            : antwort(true), modus === 'manuell' ? '' : 'demo-alter-schluessel');
          await flush();
          if (modus !== 'still') { h.unlock('demo-haengende-pruefung'); await flush(); }
          const speicherVorher = h.storage.get('aban_pro_key'), writesVorher = h.writes.length;
          await h.uhr.weiter(14999);
          pruefe(!stoerung(h) && h.get('proUnlock').disabled === (modus !== 'still'), lang + '/' + phase + '/' + modus + ': Prüfung bleibt vor Frist regulär offen');
          pruefe(h.uhr.offen() === 1, lang + '/' + phase + '/' + modus + ': genau eine Frist für den laufenden Versuch');
          const signal = h.licenseCalls()[hangNr - 1]?.options.signal;
          await h.uhr.weiter(1);
          pruefe(stoerung(h) && !ablehnung(h) && !h.get('proUnlock').disabled, lang + '/' + phase + '/' + modus + ': nach 15 Sekunden verständlich wieder bedienbar');
          pruefe(signal?.aborted === true && h.uhr.offen() === 0, lang + '/' + phase + '/' + modus + ': Anfrage abgebrochen und Frist entfernt');
          pruefe(h.storage.get('aban_pro_key') === speicherVorher && h.writes.length === writesVorher, lang + '/' + phase + '/' + modus + ': gespeicherter Schlüssel unverändert');
          pruefe(h.get('auditRun').disabled === (modus !== 'bestaetigt'), lang + '/' + phase + '/' + modus + ': bisherige Freigabe unverändert, keine neue aus Timeout');
          pruefe(h.get('proKey').value === (modus === 'still' ? '' : 'demo-haengende-pruefung') && h.get('aBrand').value === 'Demo-Eingabe aBrand', lang + '/' + phase + '/' + modus + ': Schlüssel- und Formulareingaben erhalten');
          const abgelaufen = h.snapshot();
          await h.uhr.weiter(105000);
          pruefe(h.snapshot() === abgelaufen && h.licenseCalls().length === hangNr && h.reports().length === 0, lang + '/' + phase + '/' + modus + ': auch nach 120 Sekunden keine automatische Wiederholung oder Reportanfrage');
          h.unlock('demo-bewusster-neustart'); await flush();
          pruefe(h.licenseCalls().length === hangNr + 1 && !h.get('auditRun').disabled && h.storage.get('aban_pro_key') === 'demo-bewusster-neustart', lang + '/' + phase + '/' + modus + ': bewusste Wiederprüfung bestätigt neuen Schlüssel');
          pruefe(!stoerung(h) && h.uhr.offen() === 0, lang + '/' + phase + '/' + modus + ': Erfolgshinweis und Timer nach Wiederaufnahme korrekt');
          const neu = h.snapshot();
          alt.resolve(phase === 'transport' ? antwort(spaetGueltig) : { valid: spaetGueltig }); await flush();
          pruefe(h.snapshot() === neu, lang + '/' + phase + '/' + modus + ': verspätete Antwort eines nicht reagierenden Adapters bleibt wirkungslos');
          h.submit(); await flush();
          pruefe(h.reports()[0]?.options.headers['X-Pro-Key'] === 'demo-bewusster-neustart' && h.licenseCalls().length === hangNr + 1, lang + '/' + phase + '/' + modus + ': Report nutzt nur bewusste neue Bestätigung');
        });
      }
    }

    for (const valid of [true, false]) {
      await fall(lang + '/langsame-kontrolle-' + phase + '-' + valid, async () => {
        const spaet = warten(), h = harness(lang, () => phase === 'transport' ? spaet.promise : { ok: true, status: 200, json: () => spaet.promise }, '');
        h.unlock('demo-langsam-bestaetigt'); await flush();
        await h.uhr.weiter(14999);
        spaet.resolve(phase === 'transport' ? antwort(valid) : { valid }); await flush();
        pruefe(h.get('auditRun').disabled === !valid && !stoerung(h), lang + '/' + phase + ': gültige oder ungültige Antwort kurz vor Frist normal verarbeitet');
        pruefe(h.uhr.offen() === 0 && h.licenseCalls()[0]?.options.signal?.aborted !== true, lang + '/' + phase + ': normale Antwort räumt Timer ohne Abbruch auf');
        const fertig = h.snapshot(); await h.uhr.weiter(120000);
        pruefe(h.snapshot() === fertig && h.licenseCalls().length === 1, lang + '/' + phase + ': nach Erfolg kein später Timeout und kein Retry');
        pruefe(h.licenseCalls()[0]?.options.signal?.aborted !== true, lang + '/' + phase + ': abgeschlossene Anfrage später nicht abgebrochen');
      });
    }

    await fall(lang + '/alter-timer-' + phase, async () => {
      const alt = warten(), neu = warten();
      const h = harness(lang, n => n === 1 ? phase === 'transport' ? alt.promise : { ok: true, status: 200, json: () => alt.promise } : neu.promise);
      await flush(); h.unlock('demo-neu-noch-offen'); await flush();
      alt.resolve(phase === 'transport' ? antwort(true) : { valid: true }); await flush();
      pruefe(h.uhr.offen() === 1 && h.get('proUnlock').disabled, lang + '/' + phase + ': alter Versuch räumt eigenen Timer auch nach Generationwechsel auf');
      await h.uhr.weiter(14999); neu.resolve(antwort(true)); await flush();
      pruefe(h.uhr.offen() === 0 && h.storage.get('aban_pro_key') === 'demo-neu-noch-offen', lang + '/' + phase + ': aktuelle Prüfung beendet nur ihren eigenen Timer');
      const fertig = h.snapshot(); await h.uhr.weiter(120000);
      pruefe(h.snapshot() === fertig && h.licenseCalls().every(c => c.options.signal?.aborted !== true), lang + '/' + phase + ': abgeschlossene alte und neue Versuche werden später nicht abgebrochen');
    });
  }

  await fall(lang + '/gemeinsame-transport-inhalt-frist', async () => {
    const transport = warten(), inhalt = warten(), h = harness(lang, () => transport.promise, '');
    h.unlock('demo-teilweise-langsam'); await flush();
    await h.uhr.weiter(10000);
    transport.resolve({ ok: true, status: 200, json: () => inhalt.promise }); await flush();
    await h.uhr.weiter(4999);
    pruefe(h.get('proUnlock').disabled && !stoerung(h), lang + ': zehn Sekunden Transport plus knapp fünf Sekunden Inhalt noch regulär');
    await h.uhr.weiter(1);
    pruefe(!h.get('proUnlock').disabled && stoerung(h) && h.get('auditRun').disabled, lang + ': Inhalt erhält keine zweite vollständige Frist');
    const fertig = h.snapshot(); inhalt.resolve({ valid: true }); await flush();
    pruefe(h.snapshot() === fertig && h.writes.length === 0 && h.licenseCalls().length === 1, lang + ': später Inhalt nach gemeinsamer Frist ohne Wirkung oder Retry');
  });

  const reportAntwort = (report = '# Neuer synthetischer Report\nNur Testdaten.', status = 200) => ({ status, json: async () => status === 200 ? { report, grounded: true } : { error: 'synthetisch' } });
  const reportTexte = h => h.get('reportOut').children.map(x => x.textContent);
  const reportZustand = h => JSON.stringify({ lizenz: h.snapshot(), knopf: h.get('auditRun').textContent,
    meldung: h.get('auditMsg').textContent, hidden: h.get('reportCard').hidden, grounded: h.get('groundBadge').hidden,
    texte: reportTexte(h), eingaben: ['aBrand', 'aWebsite', 'aBranche', 'aBeschreibung', 'aZiel'].map(id => h.get(id).value) });
  const reportTimeout = h => /dauert zu lange|taking too long/i.test(h.get('auditMsg').textContent);

  for (const phase of ['transport', 'inhalt']) {
    for (const vorhanden of [false, true]) {
      for (const spaet of ['erfolg', 'fehler']) {
        await fall(lang + '/reportfrist-' + phase + '-' + vorhanden + '-' + spaet, async () => {
          const alt = warten(), hangNr = vorhanden ? 2 : 1;
          const h = harness(lang, () => antwort(true), 'demo-report-lizenz', n => n === hangNr
            ? phase === 'transport' ? alt.promise : { status: 200, json: () => alt.promise }
            : reportAntwort());
          await flush();
          if (vorhanden) { h.submit(); await flush(); }
          const vorher = reportTexte(h), label = h.get('auditRun').textContent;
          h.get('aBrand').value = 'Synthetischer Betrieb vor Hänger'; h.submit(); await flush();
          await h.uhr.weiter(59999);
          pruefe(h.get('auditRun').disabled && !reportTimeout(h), lang + '/' + phase + ': Report vor Gesamtfrist regulär offen');
          pruefe(h.uhr.offen() === 1, lang + '/' + phase + ': genau ein Reporttimer');
          const signal = h.reports()[hangNr - 1]?.options.signal;
          await h.uhr.weiter(1);
          pruefe(!h.get('auditRun').disabled && h.get('auditRun').textContent === label && reportTimeout(h), lang + '/' + phase + ': nach 60 Sekunden wieder bewusst bedienbar');
          pruefe(signal?.aborted === true && h.uhr.offen() === 0, lang + '/' + phase + ': Signal abgebrochen und Timer entfernt');
          pruefe(h.storage.get('aban_pro_key') === 'demo-report-lizenz' && h.writes.length === 1, lang + '/' + phase + ': bestätigter Schlüssel unverändert');
          pruefe(h.get('aBrand').value === 'Synthetischer Betrieb vor Hänger' && JSON.stringify(reportTexte(h)) === JSON.stringify(vorher) && h.get('reportCard').hidden === !vorhanden, lang + '/' + phase + ': Eingaben und vorhandener Report bleiben erhalten');
          const abgelaufen = reportZustand(h); await h.uhr.weiter(60000);
          pruefe(reportZustand(h) === abgelaufen && h.reports().length === hangNr, lang + '/' + phase + ': nach 120 Sekunden keine automatische neue Modellanfrage');
          h.get('aBrand').value = 'Bewusster neuer Versuch'; h.submit(); await flush();
          pruefe(h.reports().length === hangNr + 1 && !h.get('auditRun').disabled && !h.get('reportCard').hidden && !reportTimeout(h), lang + '/' + phase + ': bewusster Wiederanlauf liefert neuen Report');
          pruefe(h.reports()[hangNr]?.options.headers['X-Pro-Key'] === 'demo-report-lizenz' && JSON.parse(h.reports()[hangNr].options.body).brand === 'Bewusster neuer Versuch', lang + '/' + phase + ': Wiederanlauf nutzt aktuellen Inhalt und bestätigten Schlüssel');
          const neu = reportZustand(h);
          alt.resolve(phase === 'transport' ? reportAntwort('# Verspäteter alter Report', spaet === 'erfolg' ? 200 : 500) : spaet === 'erfolg' ? { report: '# Verspäteter alter Report', grounded: false } : { error: 'alt' });
          await flush();
          pruefe(reportZustand(h) === neu, lang + '/' + phase + ': späte alte Antwort überschreibt weder neuen Report noch Meldung');
          pruefe(h.uhr.offen() === 0 && h.licenseCalls().length === 1, lang + '/' + phase + ': kein Resttimer und keine automatische Lizenzwiederholung');
        });
      }
    }

    for (const status of [200, 402, 429, 503, 500]) {
      await fall(lang + '/report-kontrolle-' + phase + '-' + status, async () => {
        const spaet = warten(), h = harness(lang, () => antwort(true), 'demo-report-lizenz', () => phase === 'transport' ? spaet.promise : { status, json: () => spaet.promise });
        await flush(); h.submit(); await flush(); await h.uhr.weiter(59999);
        spaet.resolve(phase === 'transport' ? reportAntwort(undefined, status) : status === 200 ? { report: '# Kontrollreport', grounded: true } : { error: 'synthetisch' }); await flush();
        pruefe(!h.get('auditRun').disabled && !reportTimeout(h) && h.uhr.offen() === 0, lang + '/' + status + ': langsame Antwort vor Frist normal beendet');
        const msg = h.get('auditMsg').textContent;
        pruefe(status === 200 ? !h.get('reportCard').hidden && !h.get('groundBadge').hidden : status === 402 ? /Pro|expired/.test(msg) : status === 429 ? /viele|many/i.test(msg) : status === 503 ? /aktiv|active/i.test(msg) : /geklappt|work/i.test(msg), lang + '/' + status + ': vorhandene Erfolg-/Fehlerbehandlung erhalten');
        const fertig = reportZustand(h); await h.uhr.weiter(120000);
        pruefe(reportZustand(h) === fertig && h.reports().length === 1 && h.reports()[0]?.options.signal?.aborted !== true, lang + '/' + status + ': später kein Timeout, Abbruch oder Retry');
      });
    }
  }

  await fall(lang + '/report-doppelte-formularabgabe', async () => {
    const offen = warten(), h = harness(lang, () => antwort(true), 'demo-report-lizenz', () => offen.promise);
    await flush(); const label = h.get('auditRun').textContent;
    h.submit(); h.submit(); h.submit(); await flush();
    pruefe(h.reports().length === 1 && h.uhr.offen() === 1 && h.get('auditRun').disabled, lang + ': wiederholte Formularabgabe startet nur einen Report');
    offen.resolve(reportAntwort()); await flush();
    pruefe(!h.get('auditRun').disabled && h.get('auditRun').textContent === label && h.uhr.offen() === 0, lang + ': Knopf nach Mehrfachabgabe korrekt zurückgesetzt');
  });

  await fall(lang + '/report-waehrend-neuer-lizenzbestaetigung', async () => {
    const offen = warten(), h = harness(lang, () => antwort(true), 'demo-report-lizenz', n => n === 1 ? offen.promise : reportAntwort());
    await flush(); h.submit(); await flush(); h.unlock('demo-andere-bestaetigte-lizenz'); await flush();
    pruefe(h.get('auditRun').disabled && h.storage.get('aban_pro_key') === 'demo-andere-bestaetigte-lizenz', lang + ': Lizenzbestätigung hebt laufende Reportsperre nicht auf');
    h.submit(); await flush(); pruefe(h.reports().length === 1, lang + ': erneute Freigabe erzeugt keinen parallelen Report');
    offen.resolve(reportAntwort()); await flush(); h.submit(); await flush();
    pruefe(h.reports().length === 2 && h.reports()[1]?.options.headers['X-Pro-Key'] === 'demo-andere-bestaetigte-lizenz', lang + ': nächster bewusster Report nutzt aktuellen Schlüssel');
  });

  await fall(lang + '/report-waehrend-lizenzablehnung', async () => {
    const offen = warten(), h = harness(lang, n => antwort(n !== 2), 'demo-report-lizenz', n => n === 1 ? offen.promise : reportAntwort());
    await flush(); h.submit(); await flush(); h.unlock('demo-abgelehnte-lizenz'); await flush();
    offen.resolve(reportAntwort()); await flush();
    pruefe(h.get('auditRun').disabled, lang + ': Reportabschluss hebt zwischenzeitliche Lizenzablehnung nicht auf');
    h.submit(); await flush(); pruefe(h.reports().length === 1, lang + ': ohne bestätigte Freigabe keine weitere Reportanfrage');
    h.unlock('demo-wieder-bestaetigt'); await flush(); h.submit(); await flush();
    pruefe(h.reports().length === 2 && !h.get('auditRun').disabled, lang + ': neue bestätigte Lizenz erlaubt bewusstes Fortsetzen');
  });

  await fall(lang + '/report-vor-erster-lizenzbestaetigung', async () => {
    const lizenz = warten(), h = harness(lang, () => lizenz.promise);
    h.submit(); await flush(); pruefe(h.reports().length === 0, lang + ': gespeicherter ungeprüfter Schlüssel startet noch keinen Report');
    lizenz.resolve(antwort(true)); await flush(); h.submit(); await flush();
    pruefe(h.reports().length === 1 && !h.get('reportCard').hidden, lang + ': nach ausdrücklicher Bestätigung normaler Report möglich');
  });

  await fall(lang + '/report-gemeinsame-transport-inhalt-frist', async () => {
    const transport = warten(), inhalt = warten(), h = harness(lang, () => antwort(true), 'demo-report-lizenz', () => transport.promise);
    await flush(); h.submit(); await flush(); await h.uhr.weiter(40000);
    transport.resolve({ status: 200, json: () => inhalt.promise }); await flush(); await h.uhr.weiter(19999);
    pruefe(h.get('auditRun').disabled && !reportTimeout(h), lang + ': Transport und Inhalt dürfen gemeinsam knapp 60 Sekunden brauchen');
    await h.uhr.weiter(1);
    pruefe(!h.get('auditRun').disabled && reportTimeout(h), lang + ': Inhalt erhält keine zweite volle Reportfrist');
    const fertig = reportZustand(h); inhalt.resolve({ report: '# Zu spät' }); await flush();
    pruefe(reportZustand(h) === fertig && h.get('reportCard').hidden && h.reports().length === 1, lang + ': zu später Reportinhalt wird nicht mehr angezeigt');
  });

  for (const phase of ['transport', 'inhalt']) {
    await fall(lang + '/report-abgelehnte-promise-' + phase, async () => {
      const h = harness(lang, () => antwort(true), 'demo-report-lizenz', () => phase === 'transport' ? Promise.reject(new Error('Demo-Netzfehler')) : { status: 200, json: async () => { throw new Error('Demo-JSONfehler'); } });
      await flush(); h.submit(); await flush();
      pruefe(!h.get('auditRun').disabled && h.uhr.offen() === 0 && /Netzwerk|Network/i.test(h.get('auditMsg').textContent), lang + '/' + phase + ': bestehender Netzwerk-/JSONfehler beendet Anfrage');
      const fertig = reportZustand(h); await h.uhr.weiter(120000);
      pruefe(reportZustand(h) === fertig && h.reports().length === 1 && h.reports()[0]?.options.signal?.aborted !== true, lang + '/' + phase + ': nach Fehler keine verspätete Timeoutmeldung oder Wiederholung');
    });
  }
}

console.log(`${ok} Audit-Clientbedingungen grün, ${fehler} Fehler, ${laufzeitfehler} Laufzeitfehler in ${faelle} Fällen.`);
process.exitCode = fehler || laufzeitfehler ? 1 : 0;
