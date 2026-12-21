// cj_punkte_reserve.mjs — Node-Hälfte der CJ-Punkte-Reserve (21.12.2026, Betreiber «cj produkten lager sync?»).
// Dieselbe Regel (data/cj_punkte_regel.json) und dieselben Entscheidungen wie automation/cj_punkte_reserve.py — dort steht das WARUM,
// die Zahlen und der Rückbau. Gerufen von cj_takt.mjs takt() (nach der Vorrang-Wartezeit, in try/catch: ein Fehler hier verhindert nie
// einen CJ-Aufruf). Die Gratis-Sonde (productComments, 0 Punkte) macht IMMER die Python-Hälfte (`python3 cj_punkte_reserve.py --sonde`):
// EINE Umsetzung von Takt-Platz, Token-Kette und Auswertung, höchstens eine Sonde je 60 s für alle Prozesse.
//   node automation/cj_punkte_reserve.mjs --selbsttest        warten()-Fälle mit Attrappen-Uhr und Attrappen-Sonde (Wegwerf-Ordner)
//   node automation/cj_punkte_reserve.mjs --faelle <datei>     Gleichlauf: Klassen + Entscheidungen für den Python-Selbsttest
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFile } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const PY = path.join(HIER, 'cj_punkte_reserve.py');
const KLASSEN = ['bestellung', 'pflicht', 'import'];
const ZAHLEN = ['reserve_import', 'boden_pflicht', 'import_rampe_ab_uhr_utc', 'stand_frisch_s', 'stand_gueltig_s', 'warte_takt_s', 'warte_meldung_s'];
const STAND = 'cj_punkte_stand.json', VERSUCH = 'cj_punkte_sonde_versuch.json';

const basis = () => process.env.CJ_RESERVE_TMP || '/tmp';
const pfad = n => path.join(basis(), n);
const tag = ep => new Date(ep * 1000).toISOString().slice(0, 10);
const hm = ep => new Date(ep * 1000).toISOString().slice(11, 16);
const z = n => (n === null || n === undefined) ? '?' : String(Math.trunc(n)).replace(/\B(?=(\d{3})+(?!\d))/g, "'");

function repo() {
  for (const k of [process.env.REPO, path.dirname(HIER), process.cwd(), '/home/user/aban-news-landing']) {
    if (k && fs.existsSync(path.join(k, 'dropship')) && fs.existsSync(path.join(k, 'automation'))) return k;
  }
  return path.dirname(HIER);
}
export const regelPfad = () => process.env.CJ_RESERVE_REGEL || path.join(repo(), 'data', 'cj_punkte_regel.json');

export function regelPruefen(r) {
  if (!r || typeof r !== 'object' || Array.isArray(r)) throw new Error('Regel ist kein Objekt');
  for (const k of ZAHLEN) {
    const v = r[k];
    if (typeof v !== 'number' || !Number.isFinite(v) || v < 0) throw new Error(`Regel: ${k} fehlt oder ist ungültig`);
  }
  if (r.import_rampe_ab_uhr_utc > 24) throw new Error('Regel: import_rampe_ab_uhr_utc ausserhalb 0–24');
  if (r.boden_pflicht > r.reserve_import) throw new Error('Regel: boden_pflicht über reserve_import');
  if (typeof r.aktiv !== 'boolean') throw new Error('Regel: aktiv muss true oder false sein');
  const kl = r.klassen;
  if (!kl || typeof kl !== 'object' || KLASSEN.some(k => !Array.isArray(kl[k]))) throw new Error('Regel: klassen bestellung/pflicht/import fehlen');
  if (KLASSEN.some(k => kl[k].some(p => typeof p !== 'string' || !p))) throw new Error('Regel: leerer Klassen-Eintrag (träfe jeden Namen)');
  return r;
}

let cache = { schluessel: null, regel: null };
export function regelLesen(p = regelPfad()) {
  const st = fs.statSync(p);
  const schluessel = `${p}|${st.mtimeMs}|${st.size}`;
  if (cache.schluessel === schluessel) return cache.regel;
  const r = regelPruefen(JSON.parse(fs.readFileSync(p, 'utf8')));
  cache = { schluessel, regel: r };
  return r;
}

// ── Entscheidung (Gleichlauf mit cj_punkte_reserve.py prüft dessen Selbsttest) ──────────────────────────────────────────────
export function klasse(name, regel, umgebung = process.env) {
  const k = String(umgebung.CJ_KLASSE || '').trim();
  if (KLASSEN.includes(k)) return k;
  const n = path.basename(name || '');
  for (const kl of KLASSEN) if (regel.klassen[kl].some(p => n.startsWith(p))) return kl;
  return 'pflicht';  // MUT unbekannt_pflicht
}

function ganz(v) {
  if (typeof v === 'number' && Number.isFinite(v)) return Math.trunc(v);
  if (typeof v === 'string' && /^\s*[+-]?\d+\s*$/.test(v)) return parseInt(v, 10);
  return null;
}

export function restAusStand(stand, jetzt, regel) {
  if (!stand || typeof stand !== 'object' || Array.isArray(stand)) return null;
  const zeit = typeof stand.zeit === 'number' ? stand.zeit : (typeof stand.zeit === 'string' && stand.zeit.trim() !== '' ? Number(stand.zeit) : NaN);
  const rest = ganz(stand.rest);
  if (!Number.isFinite(zeit) || rest === null) return null;
  if (tag(zeit) !== tag(jetzt)) return null;  // MUT tageswechsel
  const alter = jetzt - zeit;
  if (alter < -60 || alter > regel.stand_gueltig_s) return null;  // MUT stand_alter
  return rest;
}

export function schwelle(kl, jetzt, regel) {
  if (kl === 'pflicht') return regel.boden_pflicht;  // MUT boden_pflicht
  if (new Date(jetzt * 1000).getUTCHours() >= regel.import_rampe_ab_uhr_utc) return regel.boden_pflicht;  // MUT rampe
  return regel.reserve_import;
}

export function entscheid(kl, stand, jetzt, regel) {
  if (kl === 'bestellung') return [true, 'bestellung', null, null];  // MUT bestellung_frei
  const s = schwelle(kl, jetzt, regel);
  const rest = restAusStand(stand, jetzt, regel);
  if (rest === null) {
    if (kl === 'pflicht') return [true, 'unbekannt-pflicht', null, s];  // MUT pflicht_unbekannt
    return [false, 'unbekannt', null, s];  // MUT unbekannt_import
  }
  if (rest > s) return [true, 'ueber', rest, s];  // MUT reserve
  return [false, 'reserve', rest, s];
}

// ── Stand, Sonde (über die Python-Hälfte), Ereignisse ───────────────────────────────────────────────────────────────────────
function jsonLesen(p) { try { return JSON.parse(fs.readFileSync(p, 'utf8')); } catch { return null; } }
export const standLesen = () => jsonLesen(pfad(STAND));
export function standFrisch(stand, jetzt, regel) {
  return restAusStand(stand, jetzt, regel) !== null && jetzt - Number(stand.zeit) <= regel.stand_frisch_s;
}
export function sondeFaellig(jetzt, regel) {
  try { return jetzt - fs.statSync(pfad(VERSUCH)).mtimeMs / 1000 >= regel.stand_frisch_s; } catch { return true; }
}
function sondeAnstossen(name) {
  return new Promise(res => {
    execFile('python3', [PY, '--sonde', '--skript', name], { timeout: 90000, env: process.env }, () => res());
  });
}

function ereignis(t, name, kl, was, rest, s, extra = '') {
  try {
    fs.appendFileSync(pfad(`cj_reserve_${tag(t)}.log`),
      `${Math.floor(t)}\t${name}\t${process.pid}\t${kl}\t${was}\t${rest ?? ''}\t${s ?? ''}\t${extra}\n`);
  } catch {}
}
const schattenZ = new Map();   // Schattenlauf: «hätte gewartet» je Minute zusammengefasst (eine Zeile mit Anzahl)
function schatten(t, name, kl, grund, rest, s) {
  const k = `${name}\u0000${kl}\u0000${grund}`, minute = Math.floor(t / 60);
  const e = schattenZ.get(k);
  if (e && e.minute === minute) { e.n += 1; e.rest = rest; return; }
  if (e) ereignis(e.minute * 60, name, kl, `haette-${grund}`, e.rest, e.s, String(e.n));
  schattenZ.set(k, { minute, n: 1, rest, s });
}
export function schattenAbschliessen() {
  for (const [k, e] of schattenZ) {
    const [name, kl, grund] = k.split('\u0000');
    ereignis(e.minute * 60, name, kl, `haette-${grund}`, e.rest, e.s, String(e.n));
  }
  schattenZ.clear();
}
process.on('exit', schattenAbschliessen);

function melden(ausgabe, text) {
  if (ausgabe) { ausgabe.push(text); return; }
  try { console.error(text); } catch {}
}

// Haupteingang aus cj_takt.mjs. Rückgabe = Grund (für Tests). Blockiert nur bei aktiv=true unter der Schwelle (Import auch bei unbekanntem Stand).
export async function warten(name, { jetzt = () => Date.now() / 1000, schlafen = s => new Promise(r => setTimeout(r, s * 1000)), ausgabe = null } = {}) {
  if (process.env.GITHUB_ACTIONS === 'true') return 'actions';
  name = path.basename(name || '?') || '?';
  let regel = regelLesen();
  if (regel.aus) return 'aus';
  let kl = klasse(name, regel);
  if (kl === 'bestellung') return 'bestellung';  // MUT bestellung_warten
  let seit = null, gemeldet = 0;
  for (;;) {
    let t = jetzt();
    let stand = standLesen();
    if (!standFrisch(stand, t, regel) && sondeFaellig(t, regel)) {
      await sondeAnstossen(name);
      stand = standLesen();
      t = jetzt();
    }
    const [frei, grund, rest, s] = entscheid(kl, stand, t, regel);
    if (frei) {
      if (seit !== null) {
        ereignis(t, name, kl, 'weiter', rest, s, String(Math.floor(t - seit)));
        melden(ausgabe, `CJ-RESERVE: ${name} weiter nach ${Math.round((t - seit) / 60)} min (Rest ${z(rest)})`);
      }
      return grund;
    }
    if (!regel.aktiv) {  // MUT schatten
      if (seit !== null) {
        ereignis(t, name, kl, 'weiter', rest, s, String(Math.floor(t - seit)));
        melden(ausgabe, `CJ-RESERVE: ${name} freigegeben (Regel auf Schatten) nach ${Math.round((t - seit) / 60)} min`);
        return 'freigegeben';
      }
      schatten(t, name, kl, grund, rest, s);
      return `schatten-${grund}`;
    }
    if (seit === null || t - gemeldet >= regel.warte_meldung_s) {
      if (seit === null) seit = t;
      gemeldet = t;
      ereignis(t, name, kl, `wartet-${grund}`, rest, s, String(Math.floor(seit)));
      const lage = rest !== null ? `Rest ${z(rest)} ≤ ${z(s)}` : 'Punktestand unbekannt (Sonde blind)';
      melden(ausgabe, `CJ-RESERVE: ${name} (${kl}) wartet seit ${hm(seit)} UTC — ${lage}; Bestellungen und Pflichtprüfungen zuerst`);
    }
    await schlafen(regel.warte_takt_s);
    regel = regelLesen();
    if (regel.aus) { ereignis(jetzt(), name, kl, 'weiter', null, null, String(Math.floor(jetzt() - seit))); return 'aus'; }
    kl = klasse(name, regel);
    if (kl === 'bestellung') return 'bestellung';
  }
}

// ── Gleichlauf (für den Python-Selbsttest) ──────────────────────────────────────────────────────────────────────────────────
function faelle(datei) {
  const d = JSON.parse(fs.readFileSync(datei, 'utf8'));
  const regel = regelPruefen(d.regel);
  return {
    klassen: d.namen.map(([n, k]) => klasse(n, regel, k ? { CJ_KLASSE: k } : {})),
    entscheide: d.entscheide.map(([kl, st, j]) => entscheid(kl, st, j, regel)),
  };
}

// ── Selbsttest: warten() mit Attrappen-Uhr, Attrappen-Schlaf und Attrappen-Sonde ───────────────────────────────────────────
async function selbsttest() {
  const fehler = [];
  const ok = (bed, text) => { if (!bed) fehler.push(text); console.log(`${bed ? '  OK  ' : '  FEHL'} ${text}`); };
  const T = fs.mkdtempSync(path.join(os.tmpdir(), 'cj_reserve_js_'));
  const alt = { ...process.env };
  class Stopp extends Error {}
  const verboten = async () => { throw new Stopp(); };
  try {
    for (const k of ['CJ_RESERVE_SONDE_ATTRAPPE', 'CJ_KLASSE', 'GITHUB_ACTIONS']) delete process.env[k];
    Object.assign(process.env, { CJ_RESERVE_TMP: T, CJ_RESERVE_REGEL: path.join(T, 'regel.json'), CJ_TAKT_S: '0.01' });
    const echt = regelLesen(path.join(repo(), 'data', 'cj_punkte_regel.json'));
    const testregel = { ...JSON.parse(JSON.stringify(echt)), aktiv: false, aus: false, aktiv_seit: null, reserve_import: 12000, boden_pflicht: 500,
      import_rampe_ab_uhr_utc: 23, stand_frisch_s: 60, stand_gueltig_s: 300, warte_takt_s: 30, warte_meldung_s: 600 };
    const regelSchreiben = (aend = {}) => { fs.writeFileSync(path.join(T, 'regel.json'), JSON.stringify({ ...testregel, ...aend })); cache = { schluessel: null, regel: null }; };
    const standSetzen = (zeit, rest) => {
      fs.writeFileSync(pfad(STAND), JSON.stringify({ zeit, rest, tag: tag(zeit) }));
      fs.writeFileSync(pfad(VERSUCH), JSON.stringify({ zeit, ergebnis: 'ok' }));
      fs.utimesSync(pfad(VERSUCH), zeit, zeit);
    };
    const weg = (...n) => n.forEach(x => { try { fs.unlinkSync(pfad(x)); } catch {} });
    const wartet = async (name, jetzt) => { try { return await warten(name, { jetzt, schlafen: verboten, ausgabe: [] }); } catch (e) { if (e instanceof Stopp) return 'WARTET'; throw e; } };
    const ereignisse = t => { try { return fs.readFileSync(pfad(`cj_reserve_${tag(t)}.log`), 'utf8').trim().split('\n').map(l => l.split('\t')); } catch { return []; } };

    regelSchreiben();
    const now = Date.now() / 1000, j = () => now;
    standSetzen(now - 5, 300);
    const g1 = await wartet('cj_category_fill.mjs', j), g2 = await wartet('cj_category_fill.mjs', j);
    schattenAbschliessen();
    ok(g1 === 'schatten-reserve' && g2 === 'schatten-reserve', 'aktiv=false: Import unter der Reserve wird NICHT gebremst (Schatten)');
    ok(ereignisse(now).some(e => e[4] === 'haette-reserve' && e[7] === '2' && e[3] === 'import'), 'aktiv=false: «hätte gewartet» gezählt (2 Aufrufe, eine Zeile)');
    regelSchreiben({ aktiv: true });
    ok(await wartet('cj_order_engine.py', j) === 'bestellung', 'aktiv=true: Bestellung zieht bei Rest 300 sofort');
    weg(STAND, VERSUCH);
    process.env.CJ_RESERVE_SONDE_ATTRAPPE = JSON.stringify({ code: 200, pointsInfo: { remaining: 1 } });
    await wartet('cj_order_engine.py', j);
    ok(standLesen() === null, 'Bestellung löst keine Sonde aus');
    delete process.env.CJ_RESERVE_SONDE_ATTRAPPE;
    standSetzen(now - 5, 300);
    {
      const uhr = [now], schlaf = [], ausg = [];
      const g = await warten('cj_category_fill.mjs', { jetzt: () => uhr[0], ausgabe: ausg, schlafen: async s => {
        schlaf.push(s); if (schlaf.length > 5) throw new Stopp(); uhr[0] += s; if (schlaf.length === 2) standSetzen(uhr[0], 13000);
      } }).catch(e => (e instanceof Stopp ? 'WARTET' : Promise.reject(e)));
      ok(g === 'ueber' && schlaf.length === 2 && ausg.some(a => a.includes('wartet seit')) && ausg.some(a => a.includes('weiter nach')),
        'aktiv=true: Import wartet unter der Reserve (Meldung) und läuft weiter, sobald Rest > 12\'000');
      ok(ereignisse(now).some(e => e[4] === 'wartet-reserve') && ereignisse(now).some(e => e[4] === 'weiter'), 'aktiv=true: Ereignisse «wartet-reserve» und «weiter»');
    }
    standSetzen(now - 5, 300);
    ok(await wartet('cj_ausgelistet_sichtbar.py', j) === 'WARTET', 'aktiv=true: Pflicht wartet am Boden (Rest 300 ≤ 500)');
    standSetzen(now - 5, 600);
    ok(await wartet('cj_ausgelistet_sichtbar.py', j) === 'ueber', 'aktiv=true: Pflicht zieht mit Rest 600');
    ok(await wartet('cj_category_fill.mjs', j) === 'WARTET', 'aktiv=true: Import wartet mit Rest 600');
    weg(STAND, VERSUCH);
    process.env.CJ_RESERVE_SONDE_ATTRAPPE = 'FEHLER';
    ok(await wartet('unbekannt_xyz.py', () => Date.now() / 1000) === 'unbekannt-pflicht', 'aktiv=true, Sonde blind: unbekanntes Skript (= pflicht) läuft');
    weg(VERSUCH);
    ok(await wartet('cj_category_fill.mjs', () => Date.now() / 1000) === 'WARTET', 'aktiv=true, Sonde blind: Import wartet (fail-safe)');
    weg(STAND, VERSUCH);
    process.env.CJ_RESERVE_SONDE_ATTRAPPE = JSON.stringify({ code: 200, pointsInfo: { remaining: 40000, total: 83589 } });
    ok(await wartet('cj_category_fill.mjs', () => Date.now() / 1000) === 'ueber' && (standLesen() || {}).rest === 40000,
      'Stand fehlt: Node stösst die Python-Sonde an (Attrappe Rest 40\'000) → Import frei');
    const vl = (() => { try { return fs.readFileSync(pfad(`cj_punkte_verlauf_${tag(Date.now() / 1000)}.tsv`), 'utf8').trim().split('\n').length; } catch { return 0; } })();
    await wartet('cj_category_fill.mjs', () => Date.now() / 1000);
    const vl2 = (() => { try { return fs.readFileSync(pfad(`cj_punkte_verlauf_${tag(Date.now() / 1000)}.tsv`), 'utf8').trim().split('\n').length; } catch { return 0; } })();
    ok(vl === 1 && vl2 === 1, 'frischer Stand: kein zweiter Sonden-Anstoss');
    delete process.env.CJ_RESERVE_SONDE_ATTRAPPE;
    standSetzen(now - 5, 300);
    {
      const schlaf = [];
      regelSchreiben({ aktiv: true });
      const g = await warten('cj_category_fill.mjs', { jetzt: j, ausgabe: [], schlafen: async s => {
        schlaf.push(s); if (schlaf.length > 3) throw new Stopp(); if (schlaf.length === 1) regelSchreiben({ aktiv: false });
      } }).catch(e => (e instanceof Stopp ? 'WARTET' : Promise.reject(e)));
      ok(g === 'freigegeben' && schlaf.length === 1, 'Zurückschalten auf aktiv=false gibt einen wartenden Import im nächsten Takt frei');
    }
    regelSchreiben({ aktiv: true, aus: true });
    ok(await wartet('cj_category_fill.mjs', j) === 'aus', '«aus»: true = Reserve ganz aus');
    regelSchreiben({ aktiv: true });
    process.env.GITHUB_ACTIONS = 'true';
    ok(await wartet('cj_category_fill.mjs', j) === 'actions', 'GitHub Actions: ausgenommen');
    delete process.env.GITHUB_ACTIONS;
    fs.writeFileSync(path.join(T, 'regel.json'), '{kaputt');
    cache = { schluessel: null, regel: null };
    let geworfen = false;
    try { await warten('cj_category_fill.mjs', { jetzt: j, schlafen: verboten, ausgabe: [] }); } catch (e) { geworfen = !(e instanceof Stopp); }
    ok(geworfen, 'unlesbare Regeldatei: warten() wirft (cj_takt.mjs fängt das und läuft wie bisher)');
  } catch (e) {
    ok(false, `Absturz im Selbsttest: ${e && e.stack ? e.stack.split('\n')[0] : e}`);
  } finally {
    for (const k of Object.keys(process.env)) if (!(k in alt)) delete process.env[k];
    Object.assign(process.env, alt);
    schattenZ.clear();
    fs.rmSync(T, { recursive: true, force: true });
  }
  console.log(`SELBSTTEST cj_punkte_reserve.mjs: ${fehler.length ? 'ROT' : 'GRÜN'} (${fehler.length} Fehler)`);
  return fehler.length ? 1 : 0;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2);
  if (a.includes('--faelle')) {
    console.log(JSON.stringify(faelle(a[a.indexOf('--faelle') + 1])));
  } else if (a.includes('--selbsttest')) {
    process.exitCode = await selbsttest();
  } else {
    console.log('node automation/cj_punkte_reserve.mjs --selbsttest | --faelle <datei>   (siehe cj_punkte_reserve.py)');
    process.exitCode = 2;
  }
}
