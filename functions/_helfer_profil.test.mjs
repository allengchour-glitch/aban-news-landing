// Firmenwissen während eines Entwurfs: Originalhandler, nur synthetische KV-/Modellattrappen.
// Gegenprobe: HELFER_RUN_QUELLE=/pfad/helfer-run-vorher.js node functions/_helfer_profil.test.mjs
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';

const hier = path.dirname(fileURLToPath(import.meta.url));
const temp = mkdtempSync(path.join(tmpdir(), 'helfer-profil-'));
const H = await import(pathToFileURL(path.join(hier, '_helfer.mjs')).href);
async function laden(name) {
  const quelle = name === 'helfer-run' && process.env.HELFER_RUN_QUELLE
    ? process.env.HELFER_RUN_QUELLE : path.join(hier, 'api', name + '.js');
  const code = readFileSync(quelle, 'utf8').replace('"../_helfer.mjs"', JSON.stringify(pathToFileURL(path.join(hier, '_helfer.mjs')).href));
  const ziel = path.join(temp, name + '.mjs');
  writeFileSync(ziel, code);
  return import(pathToFileURL(ziel).href);
}
const [entwurf, profil, loeschen] = await Promise.all(['helfer-run', 'helfer-profil', 'helfer-loeschen'].map(laden));
let gut = 0, fehler = 0, laufzeitfehler = 0, modellaufrufe = 0;
function gleich(ist, soll, text) {
  try { assert.deepEqual(ist, soll, text); gut++; }
  catch { fehler++; console.error('FEHLER: ' + text); }
}
const schluessel = 'kh_' + 'synthetisch'.repeat(4);
const vorher = { firma: 'Testbetrieb Alt', branche: 'Handwerk', ort: 'Testort', ton: 'freundlich', leistungen: 'Alte Leistung', oeffnungszeiten: 'Samstag geschlossen', regeln: 'Alte Firmenregel', gruss: 'Freundliche Grüsse', sprache: 'de' };
const nachher = { firma: 'Testbetrieb Neu', branche: 'Reparatur', ort: 'Neuer Testort', ton: 'sachlich', leistungen: 'Neue Leistung', oeffnungszeiten: 'Samstag nach Vereinbarung', regeln: 'Neue Firmenregel', gruss: 'Beste Grüsse', sprache: 'fr' };
const eingabe = { aufgabe: 'mail', text: 'Kann ich einen Termin am Samstag vereinbaren?' };
const antwort = () => new Response(JSON.stringify({ content: [{ type: 'text', text: 'Synthetischer Entwurf zur manuellen Prüfung.' }], stop_reason: 'end_turn' }));
const vertagt = () => { let resolve; const promise = new Promise(r => { resolve = r; }); return { promise, resolve }; };
let modell;
const fetchVorher = globalThis.fetch;
// Jeder Netzweg wird abgefangen. Kein Stripe-, Telegram- oder echter Modellaufruf erlaubt.
globalThis.fetch = async (url, optionen) => {
  assert.equal(String(url), 'https://api.anthropic.com/v1/messages', 'unerwarteter Netzweg');
  modellaufrufe++;
  return modell(JSON.parse(optionen.body));
};
async function fall() {
  const daten = new Map(), prompts = [];
  const konto = { kunde: 'cus_synthetisch', abo: 'sub_synthetisch', plan: 'starter', status: 'active', aboStand: Date.now(), profil: vorher, nutzung: { monat: H.monat(), n: 0 }, tokHash: await H.sha(schluessel), zusatz: 'Erhalten' };
  daten.set('acc:' + konto.kunde, JSON.stringify(konto));
  daten.set('tok:' + konto.tokHash, konto.kunde);
  const kv = { get: async k => daten.get(k) ?? null, put: async (k, v) => { daten.set(k, String(v)); }, delete: async k => { daten.delete(k); } };
  const env = { HELFER_KV: kv, STRIPE_API_KEY: 'sk_synthetisch_ungueltig', ANTHROPIC_API_KEY: 'synthetisch_ungueltig' };
  const lesen = () => { const roh = daten.get('acc:' + konto.kunde); return roh ? JSON.parse(roh) : null; };
  async function aufruf(handler, body, key = schluessel, methode = 'POST') {
    const request = new Request('https://test.invalid/api/helfer', { method: methode, headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }, ...(methode === 'POST' ? { body: JSON.stringify(body) } : {}) });
    const r = await handler({ request, env });
    return { status: r.status, body: await r.json() };
  }
  async function warten() {
    const gestartet = vertagt(), fertig = vertagt();
    modell = async p => { prompts.push(p); gestartet.resolve(); return fertig.promise; };
    const lauf = aufruf(entwurf.onRequestPost, eingabe);
    let timer;
    try { await Promise.race([gestartet.promise, lauf.then(() => { throw new Error('Kein Modell erreicht'); }), new Promise((_, reject) => { timer = setTimeout(() => reject(new Error('Modellattrappe nicht erreicht')), 1000); })]); }
    finally { clearTimeout(timer); }
    return { lauf, freigeben: (r = antwort()) => fertig.resolve(r) };
  }
  return { env, daten, konto, lesen, aufruf, warten, prompts };
}
async function pruefung(name, fn) {
  try { await fn(); }
  catch (e) { laufzeitfehler++; console.error('LAUFZEITFEHLER ' + name + ': ' + e.message); }
}

try {
  await pruefung('ohne Profilspeicherung', async () => {
    const s = await fall(), w = await s.warten(); w.freigeben();
    const r = await w.lauf;
    gleich(r.status, 200, 'normaler Entwurf erfolgreich');
    gleich(r.body.genutzt, 1, 'normaler Entwurf einmal gezählt');
    gleich(s.lesen(), { ...s.konto, nutzung: { monat: H.monat(), n: 1 } }, 'normaler Kontostand vollständig erhalten');
  });

  await pruefung('gespeichertes Firmenwissen', async () => {
    const s = await fall(), w = await s.warten();
    const gespeichert = await s.aufruf(profil.onRequestPost, { profil: nachher });
    const nachSpeicherung = s.lesen();
    gleich(gespeichert.status, 200, 'Profilspeicherung während Entwurf erfolgreich');
    gleich(nachSpeicherung.profil, nachher, 'alle Firmenfelder vor Antwort tatsächlich gespeichert');
    gleich(s.prompts[0].system.includes(vorher.regeln), true, 'laufender Entwurf nutzt seinen ursprünglichen Profilstand');
    w.freigeben();
    const r = await w.lauf;
    gleich(r.status, 200, 'Entwurf nach Profilspeicherung erfolgreich');
    gleich(r.body.genutzt, 1, 'Entwurf nach Profilspeicherung einmal gezählt');
    gleich(s.lesen(), { ...nachSpeicherung, nutzung: { monat: H.monat(), n: 1 } }, 'Entwurf verändert nur aktuelle Nutzung');
    const geladen = await s.aufruf(profil.onRequestGet, undefined, schluessel, 'GET');
    gleich(geladen.status, 200, 'Profil erneut lesbar');
    for (const feld of Object.keys(nachher)) gleich(geladen.body.profil[feld], nachher[feld], 'gespeichertes Firmenfeld bleibt: ' + feld);
    const zweiter = await s.warten(); zweiter.freigeben();
    gleich((await zweiter.lauf).body.genutzt, 2, 'nächster manueller Entwurf zählt weiter');
    gleich(s.prompts[1].system.includes(nachher.regeln), true, 'nächster Entwurf verwendet neue Regel');
    gleich(s.prompts[1].system.includes(nachher.firma), true, 'nächster Entwurf verwendet neue Firma');
    gleich(s.prompts[1].system.includes(vorher.regeln), false, 'alte Regel bleibt nicht im Folgeprompt');
  });

  await pruefung('mehrfaches Speichern', async () => {
    const s = await fall(), w = await s.warten();
    gleich((await s.aufruf(profil.onRequestPost, { profil: nachher })).status, 200, 'erste neue Profilfassung gespeichert');
    const letzte = { ...nachher, regeln: 'Letzte manuell gespeicherte Regel' };
    gleich((await s.aufruf(profil.onRequestPost, { profil: letzte })).status, 200, 'zweite neue Profilfassung gespeichert');
    w.freigeben(); gleich((await w.lauf).status, 200, 'Entwurf nach zwei Speicherungen erfolgreich');
    gleich(s.lesen().profil, letzte, 'letzte abgeschlossene Speicherung bleibt erhalten');
    const nachAbschluss = { ...letzte, gruss: 'Gruss nach Entwurf' };
    gleich((await s.aufruf(profil.onRequestPost, { profil: nachAbschluss })).status, 200, 'Speichern nach Entwurf weiter möglich');
    gleich(s.lesen().profil, nachAbschluss, 'neue Speicherung nach Entwurf bleibt erhalten');
    gleich(s.lesen().nutzung.n, 1, 'Profilspeicherung zählt keinen Entwurf');
  });

  for (const [name, response, status] of [['Modellfehler', () => new Response('{}', { status: 500 }), 503], ['leere Antwort', () => new Response('{"content":[]}'), 503]]) {
    await pruefung(name, async () => {
      const s = await fall(), w = await s.warten();
      gleich((await s.aufruf(profil.onRequestPost, { profil: nachher })).status, 200, name + ': Profil gespeichert');
      const gespeichert = s.lesen(); w.freigeben(response());
      const r = await w.lauf;
      gleich(r.status, status, name + ': Fehler sichtbar');
      gleich(r.body.ok, false, name + ': kein Erfolgsversprechen');
      gleich(s.lesen(), gespeichert, name + ': Konto und Profil unverändert, kein Verbrauch');
    });
  }

  await pruefung('aktuelle Nutzung', async () => {
    const s = await fall(), w = await s.warten();
    const frisch = s.lesen(); frisch.nutzung.n = 7;
    await H.kontoSchreiben(s.env, frisch);
    w.freigeben(); gleich((await w.lauf).body.genutzt, 8, 'inzwischen gespeicherte Nutzung wird weitergezählt');
    gleich(s.lesen().nutzung.n, 8, 'kein Rücksetzen auf alten Verbrauch');
  });

  for (const nutzung of [undefined, { monat: '2000-01', n: 99 }]) {
    await pruefung('neuer Nutzungsmonat', async () => {
      const s = await fall(), k = s.lesen(); k.nutzung = nutzung; await H.kontoSchreiben(s.env, k);
      const w = await s.warten(); w.freigeben();
      gleich((await w.lauf).body.genutzt, 1, 'fehlende oder alte Monatsnutzung startet bei eins');
      gleich(s.lesen().nutzung, { monat: H.monat(), n: 1 }, 'aktueller Nutzungsmonat gespeichert');
    });
  }

  await pruefung('Zugang während Entwurf erneuert', async () => {
    const s = await fall(), w = await s.warten();
    const neuerKey = await H.schluesselSetzen(s.env, s.lesen());
    const gespeichert = s.lesen(); w.freigeben();
    const r = await w.lauf;
    gleich(r.status, 401, 'erneuerter Zugang verwirft alte Entwurfsanfrage');
    gleich(r.body.anmelden, true, 'erneute Anmeldung sichtbar erforderlich');
    gleich(s.lesen(), gespeichert, 'neuer Zugang und Konto bleiben unberührt');
    gleich(await s.env.HELFER_KV.get('tok:' + s.konto.tokHash), null, 'alter Zugang bleibt entfernt');
    gleich((await s.aufruf(profil.onRequestGet, undefined, neuerKey, 'GET')).status, 200, 'neuer Zugang funktioniert weiter');
  });

  for (const wechsel of ['Tokenhash', 'Kundenzuordnung']) {
    await pruefung(wechsel + ' während Entwurf geändert', async () => {
      const s = await fall(), w = await s.warten(), k = s.lesen();
      if (wechsel === 'Tokenhash') k.tokHash = 'neuer_synthetischer_hash';
      else {
        k.kunde = 'cus_anderer_synthetischer_betrieb';
        await s.env.HELFER_KV.put('tok:' + s.konto.tokHash, k.kunde);
      }
      await H.kontoSchreiben(s.env, k);
      const gespeichert = [...s.daten]; w.freigeben();
      const r = await w.lauf;
      gleich(r.status, 401, wechsel + ': alte Anfrage abgewiesen');
      gleich(r.body.anmelden, true, wechsel + ': erneute Anmeldung erforderlich');
      gleich([...s.daten], gespeichert, wechsel + ': kein Schreibzugriff auf geänderte Zuordnung');
    });
  }

  await pruefung('Konto während Entwurf gelöscht', async () => {
    const s = await fall(), w = await s.warten();
    gleich((await s.aufruf(loeschen.onRequestPost, {})).status, 200, 'Löschen während Entwurf erfolgreich');
    w.freigeben(); const r = await w.lauf;
    gleich(r.status, 401, 'gelöschtes Konto erhält keine alte Erfolgsantwort');
    gleich(s.lesen(), null, 'Entwurf legt gelöschtes Konto nicht wieder an');
    gleich(s.daten.size, 0, 'Konto und Token bleiben gelöscht');
  });
} finally {
  globalThis.fetch = fetchVorher;
  rmSync(temp, { recursive: true, force: true });
}
console.log(`${gut} ok, ${fehler} Fehler, ${laufzeitfehler} Laufzeitfehler; ${modellaufrufe} abgefangene Modellaufrufe`);
if (fehler || laufzeitfehler) process.exitCode = 1;
