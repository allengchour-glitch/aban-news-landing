// Selbsttest und Mutationsprobe zur Groq-Stufe in lib/bild_frage.mjs (27.12.2026). Kein Netz: fetch ist eine Attrappe; echt ist nur das Raster (Python/PIL).
//   /opt/node22/bin/node automation/lib/bild_frage_groq_test.mjs [--mutation]
// Anlass: Google meldete seit 23.12. auf beiden Schlüsseln HTTP 402 → der Import stand bei 20 Produkten je Tag. Groq prüft jetzt ersatzweise, mit eigenem Takt, Deckel und Raster.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn, execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const ICH = fileURLToPath(import.meta.url), LIB = path.dirname(ICH), REPO = path.join(LIB, '..', '..'), MODUL = path.join(LIB, 'bild_frage.mjs');

/** Breite und Höhe aus dem JPEG-Kopf. */
function masse(b) {
  for (let i = 2; i < b.length - 9;) { if (b[i] !== 0xff) { i++; continue; } const m = b[i + 1]; if (m >= 0xc0 && m <= 0xc3) return `${b.readUInt16BE(i + 7)}x${b.readUInt16BE(i + 5)}`; i += 2 + b.readUInt16BE(i + 2); }
  return '';
}

async function kern(modul) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'bildgroq-')), P = (n) => path.join(dir, n);
  const bild = execFileSync('python3', ['-c', 'import io,base64,random\nfrom PIL import Image\nrandom.seed(1)\nb=io.BytesIO()\nImage.frombytes("RGB",(600,600),bytes(random.randrange(256) for _ in range(600*600*3))).save(b,"JPEG",quality=60)\nprint(base64.b64encode(b.getvalue()).decode())'], { maxBuffer: 2e7 });
  const FOTO = Buffer.from(String(bild), 'base64');
  Object.assign(process.env, { BILD_FRAGE: '', BILD_FRAGE_ZUSTAND: P('z.json'), BILD_FRAGE_LEDGER: P('m.tsv'), BILD_FRAGE_AUS_DATEI: P('aus.txt'), TEXT_KI_GEMINI_SPERRE: P('lite.json'), BILD_FRAGE_MODELLE: 'goo-a:9,goo-b:9,groq/qwen/qwen3.8-27b:4',
    BILD_FRAGE_OHNE_MAX: '1', BILD_FRAGE_GROQ_TAKT_MS: '400', BILD_FRAGE_GROQ_WARTE_MS: '2500', GEMINI_API_KEY_TEXT: 'goo1', GROQ_API_KEY: 'attrappe1' });
  const log = console.log; console.log = () => {};
  const B = await import(modul), rot = []; let n = 0;
  const ok = (name, x) => { n++; if (!x) rot.push(name); };
  const frisch = () => { for (const f of ['z.json', 'm.tsv', 'aus.txt', 'lite.json']) fs.rmSync(P(f), { force: true }); };
  const zustand = () => JSON.parse(fs.readFileSync(P('z.json'), 'utf8'));
  const G = { ware: 'Kleid', auch: ['Minikleid'], gruppe: 'Kleid', laenge: 'mini', aermel: 'lang', muster: 'einfarbig', kapuze: 'nein', rueschen: 'nein', merkmale: ['Stehkragen'], titel: 'Kurzes Kleid mit Stehkragen für Damen', passt_name: 'ja', teile: 1, marke: '', marke_ort: '', tarnung: 'nein', foto1: 'ganz', bestes: 1, sicher: 'hoch' };
  let rufe = [], goo = 402, groq = [G], letzter = null, foto = FOTO;
  globalThis.fetch = async (u, o = {}) => {
    const url = String(u);
    if (url.includes('generativelanguage')) {
      rufe.push('google');
      if (goo !== 200) return new Response(JSON.stringify({ error: { code: goo, message: 'Your prepayment credits are depleted.' } }), { status: goo });
      return new Response(JSON.stringify({ candidates: [{ content: { parts: [{ text: JSON.stringify(G) }] } }] }), { status: 200 });
    }
    if (url.includes('api.groq.com')) {
      rufe.push('groq'); letzter = { t: Date.now(), kopf: o.headers, body: JSON.parse(o.body) };
      const a = groq.length > 1 ? groq.shift() : groq[0];
      if (a === 'minute') return new Response(JSON.stringify({ error: { message: 'Rate limit reached for model `qwen` on tokens per minute (TPM): Limit 8000. Please try again in 1s' } }), { status: 429, headers: { 'retry-after': '1' } });
      if (a === 'tagA') return new Response(JSON.stringify({ error: { message: 'Rate limit reached for model `qwen` on requests per day (RPD): Limit 100, Used 100.' } }), { status: 429, headers: { 'retry-after': '864' } });
      if (a === 'tagT') return new Response(JSON.stringify({ error: { message: 'Rate limit reached (TPD): Limit 200000, Used 199998.' } }), { status: 429 });
      if (a === 'bild400') return new Response(JSON.stringify({ error: { message: 'invalid image data' } }), { status: 400 });
      return new Response(JSON.stringify({ choices: [{ message: { content: typeof a === 'string' ? a : JSON.stringify(a) } }] }), { status: 200 });
    }
    return foto ? new Response(foto) : new Response('x', { status: 404 });
  };
  const los = (m = {}) => { rufe = []; return B.bildFrage({ imgs: ['https://x/1', 'https://x/2', 'https://x/3', 'https://x/4', 'https://x/5'], nameEn: 'Dress', d: { variants: [{ variantKey: 'Black-S' }] }, kat: 'Lady Dresses', importer: 'test', pid: 'P1', ...m }); };

  // ── Google leer → Groq prüft
  frisch(); let r = await los();
  ok('402: jedes Google-Modell genau einmal gefragt, dann Groq', r.status === 'ok' && r.f?.ware === 'Kleid' && r.modell === 'groq/qwen/qwen3.8-27b' && rufe.join() === 'google,google,groq' && r.tags.join() === 'bild-geprueft');
  ok('402 sperrt Google zwei Stunden mit Grund', ['goo-a', 'goo-b'].every(k => zustand().zu[k].bis > Date.now() + 7e6 && /402/.test(zustand().zu[k].grund)));
  const teile = letzter.body.messages[0].content, bilder = teile.filter(p => p.type === 'image_url'), daten = Buffer.from(String(bilder[0]?.image_url.url).replace('data:image/jpeg;base64,', ''), 'base64');
  ok('EIN Raster aus vier Fotos', bilder.length === 1 && masse(daten) === '896x976');
  ok('kurzer Auftrag, Name und Optionen dabei, keine Foto-Adresse', teile.filter(p => p.type === 'text').length === 2 && teile[0].text === B.FRAGE_KURZ && B.FRAGE_KURZ.length < B.FRAGE.length * 0.75 && /Dress/.test(teile[1].text) && /Black-S/.test(teile[1].text) && !JSON.stringify(letzter.body).includes('https://x/'));
  ok('Modellname ohne Vorsatz, Schlüssel und Absender im Kopf', letzter.body.model === 'qwen/qwen3.8-27b' && letzter.kopf.Authorization === 'Bearer attrappe1' && !!letzter.kopf['User-Agent'] && letzter.body.temperature === 0);
  ok('kurzer Auftrag nennt alle ausgewerteten Felder', ['ware', 'auch', 'gruppe', 'laenge', 'aermel', 'muster', 'kapuze', 'rueschen', 'merkmale', 'titel', 'passt_name', 'teile', 'marke', 'marke_ort', 'tarnung', 'klinge', 'foto1', 'bestes', 'sicher'].every(k => B.FRAGE_KURZ.includes(`"${k}"`)));
  // ── Takt: gemeinsamer Startplatz
  r = await los(); ok('zweite Frage: Google bleibt in Ruhe', r.status === 'ok' && rufe.join() === 'groq');
  { const ab = Date.now() + 2000; fs.writeFileSync(P('z.json'), JSON.stringify({ ...zustand(), groqAb: ab })); r = await los();   // fester Startplatz statt gemessener Abstände: unter Last braucht schon das Raster länger als der Takt
    ok('Groq wartet auf den gemeinsamen Startplatz und verschiebt ihn um den Takt', r.status === 'ok' && letzter.t >= ab - 40 && Math.abs(zustand().groqAb - ab - 400) < 40); }
  { frisch(); const im = ['https://x/1', 'https://x/2', 'https://x/3', 'https://x/4', 'https://x/5']; groq = [{ ...G, foto1: 'tabelle', bestes: 4 }]; r = await los({ imgs: im }); ok('Bild 4 aus dem Raster kann Hauptbild werden', r.status === 'ok' && im[0] === 'https://x/4'); groq = [G]; }
  frisch(); fs.writeFileSync(P('z.json'), JSON.stringify({ tage: {}, zu: {}, groqAb: Date.now() + 60000 })); goo = 402; r = await los(); ok('Schlange zu lang: keine Groq-Anfrage, ungeprüft', !rufe.includes('groq') && r.tags.join() === 'bild-ungeprueft' && /Schlange/.test(r.grund));
  // ── Grenzen
  frisch(); groq = ['minute', G]; r = await los(); ok('Minutengrenze: warten und dieselbe Frage noch einmal', r.status === 'ok' && !!r.f && rufe.filter(x => x === 'groq').length === 2 && !zustand().zu['groq/qwen/qwen3.8-27b']);
  for (const art of ['tagA', 'tagT']) { frisch(); groq = [art]; r = await los(); const z = zustand().zu['groq/qwen/qwen3.8-27b']; ok(`Tagesgrenze (${art}): eine Anfrage, 10 min bis 2 h zu`, rufe.filter(x => x === 'groq').length === 1 && z.bis > Date.now() + 5.9e5 && z.bis < Date.now() + 7.3e6 && r.tags.join() === 'bild-ungeprueft'); }
  r = await los(); ok('Groq zu und Platz weg: vertagt, keine Anfrage, Import hält an', r.status === 'vertagt' && !rufe.length && B.bildFrei() === false);
  process.env.GROQ_API_KEY = 'attrappe2'; ok('neuer Groq-Schlüssel hebt die Sperre sofort auf', B.bildFrei() === true); process.env.GROQ_API_KEY = 'attrappe1';
  process.env.GEMINI_API_KEY_TEXT = 'goo2'; goo = 200; r = await los(); ok('neuer Google-Schlüssel: sofort wieder Google', r.status === 'ok' && rufe.join() === 'google'); process.env.GEMINI_API_KEY_TEXT = 'goo1'; goo = 402;
  frisch(); groq = [G]; for (let i = 0; i < 4; i++) await los(); r = await los(); ok('eigener Deckel für Groq', !rufe.includes('groq') && zustand().tage[B.heute()].n['groq/qwen/qwen3.8-27b'] === 4);
  frisch(); groq = ['bild400']; r = await los(); ok('400 mit «image»: Groq zwei Stunden zu, kein Einzelbild-Versuch', rufe.filter(x => x === 'groq').length === 1 && zustand().zu['groq/qwen/qwen3.8-27b'].bis > Date.now() + 7e6);
  // ── ohne Google-Schlüssel, ohne Groq-Schlüssel, ohne lesbares Foto
  process.env.GEMINI_API_KEY_TEXT = ''; frisch(); groq = [G]; r = await los(); ok('ohne Google-Schlüssel: gleich Groq', r.status === 'ok' && !!r.f && rufe.join() === 'groq'); process.env.GEMINI_API_KEY_TEXT = 'goo1';
  process.env.GROQ_API_KEY = ''; frisch(); r = await los(); ok('ohne Groq-Schlüssel: keine Anfrage dorthin', !rufe.includes('groq') && r.tags.join() === 'bild-ungeprueft'); process.env.GROQ_API_KEY = 'attrappe1';
  { frisch(); const kaputt = Buffer.alloc(4000, 1); kaputt[0] = 0xff; kaputt[1] = 0xd8; foto = kaputt; r = await los(); foto = FOTO; ok('Raster nicht baubar: ungeprüft statt Absturz', !rufe.includes('groq') && r.tags.join() === 'bild-ungeprueft' && /Raster/.test(r.grund)); }
  // ── wem gehört das Groq-Bildmodell? (groq_text.mjs fragt das)
  frisch(); ok('Google offen: Groq-Modell frei für Texte', B.groqFuerBilder() === false);
  await los(); ok('Google zu: Groq-Modell gehört den Bildern', B.groqFuerBilder() === true);
  process.env.BILD_FRAGE = '0'; ok('Bildfrage aus: frei für Texte', B.groqFuerBilder() === false); process.env.BILD_FRAGE = '';
  process.env.GROQ_API_KEY = ''; ok('kein Groq-Schlüssel: nichts zu reservieren', B.groqFuerBilder() === false); process.env.GROQ_API_KEY = 'attrappe1';
  fs.rmSync(dir, { recursive: true, force: true }); console.log = log;
  return { rot, n };
}

const MUTATIONEN = [
  ['OHNE ÄNDERUNG (muss überleben)', 'export const FRAGE_KURZ', 'export const FRAGE_KURZ'],
  ['402 wie Störung', "if (a.code === 402) { sperren(m.id, 7200, 'guthaben leer (HTTP 402)'); break; }", ''], ['Sperre gilt für jeden Schlüssel', ' && (!z.zu[id].k || z.zu[id].k === kennung(id))', ''],
  ['zwei Fotos statt Raster', 'teile = [{ text: FRAGE_KURZ }, kopf[1], { inline_data: raster }];', 'teile = [{ text: FRAGE_KURZ }, kopf[1], ...auswahl.slice(0, 2).flatMap(foto)];'], ['langer Auftrag', 'teile = [{ text: FRAGE_KURZ }', 'teile = [{ text: FRAGE }'],
  ['Name fehlt in der Anfrage', '[{ text: FRAGE_KURZ }, kopf[1],', '[{ text: FRAGE_KURZ },'], ['Raster eine Spalte', 'raster(b,1,448,min(2,len(b)))', 'raster(b,1,448,1)'], ['Raster klein', 'raster(b,1,448,', 'raster(b,1,200,'],
  ['kein Takt', 'if (warten) await schlaf(warten);', ''], ['Takt nicht geteilt', 'z.groqAb = ab + GROQ_TAKT; return ab - j;', 'return ab - j;'], ['Schlange endlos', 'if (ab - j > GROQ_WARTE_MAX) return -1;', ''],
  ['Minutengrenze gibt auf', "Math.max(GROQ_TAKT / 2, (a.warten || 0) * 1000)); }); continue;", "Math.max(GROQ_TAKT / 2, (a.warten || 0) * 1000)); }); break;"], ['Tagesgrenze wie Minutengrenze', "if (/per ?day|daily|\\b[RT]PD\\b/i.test(a.text)) { sperren(m.id, Math.min", "if (false) { sperren(m.id, Math.min"],
  ['Tagesgrenze nur bei Anfragen', '/per ?day|daily|\\b[RT]PD\\b/i.test(a.text)) { sperren(m.id, Math.min', '/per ?day|daily/i.test(a.text)) { sperren(m.id, Math.min'], ['Tagesgrenze sperrt nur kurz', 'Math.max(600, a.warten || 0)', 'Math.max(6, 0)'],
  ['400 löst Einzelbilder aus', ' && !istGroq(m.id)) {', ') {'], ['Schlüssel egal', 'return hatSchluessel(m) && !gesperrt', 'return !gesperrt'], ['kein Absender', "'User-Agent': 'curl/8.5', ", ''], ['Vorsatz bleibt am Modellnamen', 'model: id.slice(5)', 'model: id'],
  ['Hauptbild nur aus der Auswahl', '(istGroq(m.id) ? bilder : auswahl).map(b => b.url)', 'auswahl.slice(0, 2).map(b => b.url)'], ['Raster fehlt: trotzdem fragen', "if (!raster) { grund = 'Raster nicht baubar'; break; }", ''],
  ['Texte nehmen das Bildmodell', 'MODELLE.some(m => istGroq(m.id) && hatSchluessel(m)) && !MODELLE.some(m => !istGroq(m.id) && modellFrei(m, z))', 'false'], ['Bildmodell immer reserviert', ' && !MODELLE.some(m => !istGroq(m.id) && modellFrei(m, z))', ''],
  ['reserviert trotz Aus-Schalter', 'try { if (aus()) return false; const z = lesen(); return MODELLE', 'try { const z = lesen(); return MODELLE'], ['reserviert ohne Schlüssel', 'MODELLE.some(m => istGroq(m.id) && hatSchluessel(m)) &&', 'MODELLE.some(m => istGroq(m.id)) &&'],
  ['Feld «klinge» fehlt im kurzen Auftrag', '"klinge": "ja", wenn eine offene Klinge MITGELIEFERT wird, auch als Teil eines Sets', 'Klinge:'],
  ['Feld «marke_ort» fehlt im kurzen Auftrag', '"marke_ort": "ware" (Ware, Packung oder Motiv trägt sie), "hintergrund" (nur daneben zu lesen), "zubehoer" (nur das Gerät, zu dem die Ware passt) oder ""\n"tarnung": "kamera" oder', '"tarnung": "kamera" oder'],
];
async function mutation() {
  const quelle = fs.readFileSync(MODUL, 'utf8'), wurzel = fs.mkdtempSync(path.join(os.tmpdir(), 'bildgroqmut-')); let ueber = 0, i = 0;
  await Promise.all(Array.from({ length: 4 }, async () => {
    while (i < MUTATIONEN.length) {
      const nr = i++, [name, alt, neu] = MUTATIONEN[nr];
      if (quelle.split(alt).length !== 2) { ueber++; console.log('⛔ Mutation passt nicht zum Code:', name, quelle.split(alt).length - 1); continue; }
      const w = path.join(wurzel, String(nr)); fs.mkdirSync(path.join(w, 'automation', 'lib'), { recursive: true }); fs.mkdirSync(path.join(w, 'dropship'));
      fs.symlinkSync(path.join(REPO, 'automation', 'data'), path.join(w, 'automation', 'data')); for (const f of fs.readdirSync(LIB).filter(x => x.endsWith('.mjs') && x !== 'bild_frage.mjs' && !x.includes('_test'))) fs.symlinkSync(path.join(LIB, f), path.join(w, 'automation', 'lib', f)); fs.symlinkSync(path.join(REPO, 'automation', 'zweitmodell.py'), path.join(w, 'automation', 'zweitmodell.py'));
      const m = path.join(w, 'automation', 'lib', 'bild_frage.mjs'); fs.writeFileSync(m, quelle.replace(alt, () => neu));
      const tot = await new Promise(res => { const k = spawn(process.execPath, ['--preserve-symlinks', ICH, '--kern', m], { stdio: 'ignore', env: { PATH: process.env.PATH, HOME: process.env.HOME || '' } }); const u = setTimeout(() => k.kill('SIGKILL'), 90000); k.on('close', c => { clearTimeout(u); res(c !== 0); }); });
      if (/^OHNE ÄNDERUNG/.test(name)) { if (tot) { ueber++; console.log('⛔ die unveränderte Kopie ist rot — die Mutationsprobe beweist nichts'); } } else if (!tot) { ueber++; console.log('✗ überlebt:', name); }
    }
  }));
  fs.rmSync(wurzel, { recursive: true, force: true });
  console.log(`MUTATION ${MUTATIONEN.length - ueber}/${MUTATIONEN.length} wie erwartet`); return ueber ? 1 : 0;
}
if (process.argv.includes('--mutation')) process.exit(await mutation());
const k = process.argv.indexOf('--kern'), { rot, n } = await kern(k > 0 ? process.argv[k + 1] : MODUL);
for (const x of rot) console.log('✗', x);
console.log(`BILDFRAGE-GROQ-SELBSTTEST ${n - rot.length}/${n}`);
process.exit(rot.length ? 1 : 0);
