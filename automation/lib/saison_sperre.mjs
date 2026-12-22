// saison_sperre.mjs — Saison-Fenster fuer Anlass-Ware in Social-Postern (T1, 18.12.2026).
//
// Belegt (dropship/TIKTOK-A-Z-1812.md): Im Dezember liefen «Osterkranz» (TikTok) und «Nachtlicht Rosenbouquet fuer Muttertag» (IG/FB).
// Die Fenster stehen als DATEN in automation/data/saison_fenster.json (Valentin ab ca. 10.01., Muttertag und Ostern je 4 Wochen vorher).
// Eingehaengt wird NUR ueber lib/social_pause.mjs (socialPause = das eine Zeilen-Gate aller Poster) und im Pinterest-Poster.
// Ausserhalb des Fensters gilt die Zeile als «nicht jetzt»: sie bleibt ready, wird nie geloescht, nie umgestellt (Doppelpost-Verbot bleibt).
// Fail-open: fehlt/kaputt die Datei, wird NICHT gesperrt (Zustand wie vor T1) — die Selbsttest-Wache faengt das.
//
//   node automation/lib/saison_sperre.mjs --selbsttest      Fallkorpus + Mutationsprobe je Schutzbedingung
//   node automation/lib/saison_sperre.mjs --dry [JJJJ-MM-TT]  betroffene ready-Zeilen/Slots, nichts wird geschrieben
import fs from 'fs';

const HIER = new URL('.', import.meta.url).pathname;
const DATEI = HIER + '../data/saison_fenster.json';
const REPO = HIER + '../../';
const TAG = 86400000;

export function ostersonntag(jahr) {   // Anonymer gregorianischer Algorithmus (Meeus/Jones/Butcher)
  const a = jahr % 19, b = Math.floor(jahr / 100), c = jahr % 100, d = Math.floor(b / 4), e = b % 4, f = Math.floor((b + 8) / 25);
  const g = Math.floor((b - f + 1) / 3), h = (19 * a + b - d - g + 15) % 30, i = Math.floor(c / 4), k = c % 4;
  const l = (32 + 2 * e + 2 * i - h - k) % 7, m = Math.floor((a + 11 * h + 22 * l) / 451);
  const monat = Math.floor((h + l - 7 * m + 114) / 31), tag = ((h + l - 7 * m + 114) % 31) + 1;
  return Date.UTC(jahr, monat - 1, tag);
}

export function anlassTag(datum, jahr) {   // UTC-Mitternacht des Anlasses in diesem Jahr
  if (datum.art === 'fest') return Date.UTC(jahr, datum.monat - 1, datum.tag);
  if (datum.art === 'ostern') return ostersonntag(jahr);
  if (datum.art === 'nter_wochentag') {
    const erster = new Date(Date.UTC(jahr, datum.monat - 1, 1)).getUTCDay();
    return Date.UTC(jahr, datum.monat - 1, 1 + ((datum.wochentag - erster + 7) % 7) + 7 * (datum.n - 1));
  }
  throw new Error('Datumsart unbekannt: ' + datum.art);
}

export function fensterListe(a, jahr) {   // Fenster rund um das Jahr (Vorjahr/Folgejahr wegen Jahreswechsel)
  return [jahr - 1, jahr, jahr + 1].map(j => { const t = anlassTag(a.datum, j); return [t - a.vorlauf_tage * TAG, t + a.nach_tage * TAG]; });
}

let _cache;
export function konfig(datei = DATEI) {
  if (datei === DATEI && _cache) return _cache;
  let k = null;
  try {
    const roh = JSON.parse(fs.readFileSync(datei, 'utf8'));
    k = (roh.anlaesse || []).map(a => ({ ...a, re: new RegExp(a.muster, 'iu'), ausRe: a.ausschluss ? new RegExp(a.ausschluss, 'iu') : null }));
  } catch { k = []; }
  if (datei === DATEI) _cache = k;
  return k;
}

// Bezugsdatum: Veroeffentlichungstermin des Slots (PUBLISH_AT), sonst jetzt.
export function bezugsDatum(env = process.env) {
  const t = Date.parse((env.PUBLISH_AT || '').trim());
  return new Date(isFinite(t) ? t : Date.now());
}

export function zeilenText(row = {}) {
  return [row.id, row.slug, row.titel, row.title, row.caption, row.text, row.produkte, row.handle, row.tags, row.video_url, row.media_url, row.image_url]
    .filter(Boolean).map(String).join(' \n ').replace(/%[0-9a-f]{2}/gi, ' ');
}

// → null (frei) oder { anlass, ab } (gesperrt; ab = naechster Fensterbeginn JJJJ-MM-TT)
export function saisonSperre(row, datum = bezugsDatum(), k = konfig()) {
  const text = typeof row === 'string' ? row : zeilenText(row);
  const heute = Date.UTC(datum.getUTCFullYear(), datum.getUTCMonth(), datum.getUTCDate());
  for (const a of k) {
    let treffer = false;
    try { treffer = a.re.test(a.ausRe ? text.replace(new RegExp(a.ausRe.source, 'giu'), ' ') : text); } catch { treffer = false; }   // Ausschlusswoerter vorher entfernen
    if (!treffer) continue;
    const f = fensterListe(a, datum.getUTCFullYear());
    if (f.some(([von, bis]) => heute >= von && heute <= bis)) continue;
    const naechst = f.map(([von]) => von).filter(v => v > heute).sort((x, y) => x - y)[0] ?? fensterListe(a, datum.getUTCFullYear() + 1)[1][0];
    return { anlass: a.anlass, ab: new Date(naechst).toISOString().slice(0, 10) };
  }
  return null;
}

export const saisonGrund = (row, datum) => { const s = saisonSperre(row, datum); return s ? `saison:${s.anlass} (Fenster ab ${s.ab})` : ''; };

// ───────────── Selbsttest + Mutationsprobe ─────────────
const D = s => new Date(s + 'T09:00:00Z');
const FAELLE = [   // [Text, Datum, gesperrt?]
  ['Nachtlicht Rosenbouquet für Muttertag', '2026-12-18', true],
  ['nachtlicht-rosenbouquet-fur-muttertag-129600', '2026-12-18', true],
  ['Muttertagsgeschenk Box', '2026-12-18', true],
  ['Mother’s Day Gift Set', '2026-12-18', true],
  ['Osterhase Deko', '2026-12-18', true],
  ['Osterkranz 👀', '2026-12-18', true],
  ['osterkranz-mit-eiern-36-36-cm-429376', '2026-12-18', true],
  ['Ostergirlande bunt', '2026-12-18', true],
  ['Happy Easter Dekoration', '2026-12-18', true],
  ['Joyeuses Pâques Set', '2026-12-18', true],
  ['Valentinstag Geschenk', '2026-12-18', true],
  ['Hundemütze für Valentinstag', '2026-12-18', true],
  ['Valentinsgeschenk für Sie', '2026-12-18', true],
  ['Muttertasche Wickeltasche Leder', '2026-12-18', false],   // «Muttertasche» ist keine Muttertags-Ware
  ['Mutter-Tochter Armband', '2026-12-18', false],
  ['Spicy Lip Plumping Booster', '2026-12-18', false],       // Wortgrenze: «Booster» enthaelt «oster»
  ['Wandposter Set A3 Poster', '2026-12-18', false],
  ['Kloster Kerze Roster', '2026-12-18', false],
  ['Österreich Flagge', '2026-12-18', false],
  ['Osterreich Landkarte', '2026-12-18', false],
  ['Perücke Valentina Neon Orange', '2026-12-18', false],    // Name, kein Valentinstag
  ['Weihnachtsgeschenk Set', '2026-12-18', false],
  ['Silvester Pailletten Outfit', '2026-12-18', false],
  ['Neujahr Lichtwecker', '2026-12-31', false],
  ['Schneemann Glühlicht', '2026-12-18', false],
  // Fenster (Ostern 2027 = 28.03., Muttertag 2027 = 09.05., Valentin 14.02.)
  ['Osterkranz', '2027-02-27', true], ['Osterkranz', '2027-02-28', false], ['Osterkranz', '2027-03-29', false], ['Osterkranz', '2027-03-30', true],
  ['Muttertagsgeschenk', '2027-04-10', true], ['Muttertagsgeschenk', '2027-04-11', false], ['Muttertagsgeschenk', '2027-05-10', false], ['Muttertagsgeschenk', '2027-05-11', true],
  ['Valentinstag Geschenk', '2027-01-09', true], ['Valentinstag Geschenk', '2027-01-10', false], ['Valentinstag Geschenk', '2027-02-14', false], ['Valentinstag Geschenk', '2027-02-15', true],
  ['Osterkranz', '2026-03-10', false],   // Ostern 2026 = 05.04. → Fenster 08.03.–06.04.
  ['Valentinstag Geschenk', '2026-12-31', true],   // Dezember: auch Jahreswechsel-Naehe bleibt gesperrt, naechster Start 10.01.
  // 22.12.2026: Weihnachtsware nur bis 26.12.
  ['Weihnachtsdeko Heissluftballon', '2026-12-26', false], ['Weihnachtsdeko Heissluftballon', '2026-12-27', true], ['Christbaumdecke Pailletten', '2027-01-02', true],
  ['Wichtel Plüschfiguren', '2026-12-29', true], ['Adventskalender', '2026-12-30', true], ['Weihnachtsdeko Set', '2026-11-20', false],
  ['Lichtwecker #weihnachtsgeschenk', '2026-12-29', false], ['Santana Sonnenbrille', '2026-12-29', false], ['Schneemann Glühlicht', '2026-12-29', false],
];

export function pruefe(k) {
  const f = [];
  for (const [t, d, soll] of FAELLE) { const ist = !!saisonSperre(t, D(d), k); if (ist !== soll) f.push(`${t} @${d}: ist ${ist ? 'gesperrt' : 'frei'}, soll ${soll ? 'gesperrt' : 'frei'}`); }
  const s = saisonSperre('Osterkranz', D('2026-12-18'), k);
  if (k.length && (!s || s.ab !== '2027-02-28')) f.push('naechster Fensterbeginn Ostern: ' + JSON.stringify(s));
  const zeile = saisonSperre({ id: 'cjreel-x', caption: 'Osterkranz 👀', video_url: 'https://x/y.mp4' }, D('2026-12-18'), k);
  if (k.length && !zeile) f.push('Zeilenform (id/caption/video_url) nicht erkannt');
  return f;
}

export function mutationen() {   // je Schutzbedingung eine Mutante; jede MUSS mindestens einen Fall kippen
  const basis = JSON.parse(fs.readFileSync(DATEI, 'utf8'));
  const bau = fn => { const c = JSON.parse(JSON.stringify(basis)); fn(c.anlaesse); return c.anlaesse.map(a => ({ ...a, re: new RegExp(a.muster, 'iu'), ausRe: a.ausschluss ? new RegExp(a.ausschluss, 'iu') : null })); };
  const ost = a => a.find(x => x.anlass === 'ostern'), mut = a => a.find(x => x.anlass === 'muttertag'), val = a => a.find(x => x.anlass === 'valentin');
  return {
    'Erkennung Weihnachten': bau(a => { a.find(x => x.anlass === 'weihnachten').muster = 'zzzz'; }),
    'Hashtag zaehlt nicht': bau(a => { a.find(x => x.anlass === 'weihnachten').ausschluss = ''; }),
    'Stichtag 26.12.': bau(a => { a.find(x => x.anlass === 'weihnachten').datum.tag = 31; }),
    'Santa nur als Wort': bau(a => { a.find(x => x.anlass === 'weihnachten').muster = 'weihnacht|advent|wichtel|christbaum|santa'; }),
    'Erkennung Muttertag': bau(a => { mut(a).muster = 'zzzz'; }),
    'Erkennung Ostern': bau(a => { ost(a).muster = 'zzzz'; }),
    'Erkennung Valentin': bau(a => { val(a).muster = 'zzzz'; }),
    'Wortgrenze Ostern (Booster/Poster)': bau(a => { ost(a).muster = 'oster'; }),
    'Namensausschluss Valentina': bau(a => { val(a).muster = 'valentin'; }),
    'Ausschluss Oesterreich': bau(a => { ost(a).ausschluss = ''; }),
    'Muttertasche nicht Muttertag': bau(a => { mut(a).muster = 'mutter'; }),
    'Vorlauf Ostern': bau(a => { ost(a).vorlauf_tage = 0; }),
    'Vorlauf Muttertag': bau(a => { mut(a).vorlauf_tage = 200; }),
    'Vorlauf Valentin (Dezember frei)': bau(a => { val(a).vorlauf_tage = 70; }),
    'Nachlauf Ostermontag': bau(a => { ost(a).nach_tage = 0; }),
    'Nachlauf Muttertag': bau(a => { mut(a).nach_tage = 5; }),
    'Datum Muttertag (2. Sonntag)': bau(a => { mut(a).datum.n = 1; }),
    'Datum Ostern (fest statt Gauss)': bau(a => { ost(a).datum = { art: 'fest', monat: 4, tag: 1 }; }),
    'Datum Valentin': bau(a => { val(a).datum.tag = 15; }),
    'Silvester ohne Fenster': bau(a => { a.push({ anlass: 'x', datum: { art: 'fest', monat: 12, tag: 25 }, vorlauf_tage: 0, nach_tage: 0, muster: 'weihnacht|silvester', ausschluss: '', re: null }); a[a.length - 1].muster = 'weihnacht|silvester'; }),
  };
}

export function selbsttest() {
  const k = konfig(), fehler = pruefe(k).map(x => 'Korpus: ' + x);
  if (!k.length) fehler.push('Konfig leer/unlesbar (fail-open!)');
  let lebend = 0, tot = [];
  for (const [name, mk] of Object.entries(mutationen())) { if (pruefe(mk).length) lebend++; else tot.push(name); }
  for (const n of tot) fehler.push('Mutation ueberlebt (Test zu schwach): ' + n);
  // fail-open: kaputte Datei sperrt nichts, wirft nicht
  const kaputt = konfig('/nicht/da.json');
  if (saisonSperre('Osterkranz', D('2026-12-18'), kaputt)) fehler.push('kaputte Konfig sperrt (soll fail-open)');
  // PUBLISH_AT steuert das Bezugsdatum
  if (bezugsDatum({ PUBLISH_AT: '2027-03-01T10:00:00Z' }).toISOString().slice(0, 10) !== '2027-03-01') fehler.push('PUBLISH_AT nicht beachtet');
  if (ostersonntag(2026) !== Date.UTC(2026, 3, 5) || ostersonntag(2027) !== Date.UTC(2027, 2, 28)) fehler.push('Ostersonntag falsch');
  return { ok: !fehler.length, fehler, faelle: FAELLE.length, mutanten: Object.keys(mutationen()).length, getoetet: lebend };
}

// ───────────── Trockenlauf ─────────────
function csvZeilen(pfad) {
  let t; try { t = fs.readFileSync(pfad, 'utf8'); } catch { return []; }
  const z = []; let f = [], c = '', q = false;
  for (let i = 0; i < t.length; i++) {
    const ch = t[i];
    if (q) { if (ch === '"') { if (t[i + 1] === '"') { c += '"'; i++; } else q = false; } else c += ch; }
    else if (ch === '"') q = true; else if (ch === ',') { f.push(c); c = ''; } else if (ch === '\n') { f.push(c); z.push(f); f = []; c = ''; } else if (ch !== '\r') c += ch;
  }
  if (c || f.length) { f.push(c); z.push(f); }
  const kopf = (z.shift() || []).map(s => s.trim());
  return z.map(r => Object.fromEntries(kopf.map((h, i) => [h, r[i] ?? ''])));
}

export function trockenlauf(datumStr) {
  const d = D(datumStr), out = { datum: datumStr, queues: {}, slots: {} };
  const QUELLEN = ['automation/reels_seed.csv', 'social/video_queue.csv', 'social/tiktok_queue.csv', 'social/posts_image.csv', 'social/story_queue.csv', 'social/ig_karussell.csv', 'social/tiktok_karussell.csv', 'social/metricool_queue.csv'];
  for (const q of QUELLEN) {
    const ready = csvZeilen(REPO + q).filter(r => (r.status || '').trim() === 'ready');
    const hits = ready.map(r => [r, saisonSperre(r, d)]).filter(([, s]) => s);
    out.queues[q] = { ready: ready.length, gesperrt: hits.length, beispiele: hits.slice(0, 8).map(([r, s]) => `${s.anlass}: ${(r.id || r.slug || '').slice(0, 60)} | ${(r.caption || '').split('\n')[0].slice(0, 50)}`) };
  }
  try {
    const plan = JSON.parse(fs.readFileSync(REPO + 'dropship/_vorlauf_plan.json', 'utf8')).slots || {};
    const zeitraum = Object.entries(plan).filter(([, s]) => (s.termin_utc || '') >= datumStr && (s.termin_utc || '') < '2027-01-01' && ['geplant', 'offen'].includes(s.status));
    const treffer = zeitraum.filter(([, s]) => saisonSperre({ id: (s.handles || []).join(' '), handle: s.handle }, D(s.termin_utc.slice(0, 10))));
    out.slots = { geplant_bis_31_12: zeitraum.length, mit_saisonware: treffer.length, beispiele: treffer.slice(0, 8).map(([n, s]) => `${n}: ${(s.handles || []).join(',').slice(0, 70)}`) };
  } catch (e) { out.slots = { fehler: String(e.message).slice(0, 80) }; }
  return out;
}

if (process.argv[1] && new URL(import.meta.url).pathname === process.argv[1]) {
  if (process.argv.includes('--selbsttest')) {
    const r = selbsttest();
    for (const f of r.fehler.slice(0, 25)) console.log('✗ ' + f);
    console.log(`SAISON-SPERRE SELBSTTEST ${r.ok ? 'OK' : 'ROT'} · ${r.faelle} Faelle · Mutationen getoetet ${r.getoetet}/${r.mutanten}`);
    process.exit(r.ok ? 0 : 1);
  }
  if (process.argv.includes('--dry')) {
    const i = process.argv.indexOf('--dry'), a = process.argv[i + 1];
    console.log(JSON.stringify(trockenlauf(a && /^\d{4}-\d{2}-\d{2}$/.test(a) ? a : new Date().toISOString().slice(0, 10)), null, 1));
    process.exit(0);
  }
  console.log('Aufruf: --selbsttest | --dry [JJJJ-MM-TT]'); process.exit(2);
}
