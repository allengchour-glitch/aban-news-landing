// Selbsttest und Mutationsprobe zu lib/bild_frage.mjs (22.12.2026). Kein Netz: fetch ist eine Attrappe, Zustand und Meldungen liegen in einem Wegwerf-Ordner.
//   /opt/node22/bin/node automation/lib/bild_frage_test.mjs              Selbsttest (echte Fälle: dropship/import-bildfrage-2212/faelle.json)
//   /opt/node22/bin/node automation/lib/bild_frage_test.mjs --mutation   jede Mutation des Moduls muss den Selbsttest rot machen
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const ICH = fileURLToPath(import.meta.url), LIB = path.dirname(ICH), REPO = path.join(LIB, '..', '..'), MODUL = path.join(LIB, 'bild_frage.mjs');

async function kern(modul) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'bildfrage-')), P = (n) => path.join(dir, n);
  Object.assign(process.env, { BILD_FRAGE_ZUSTAND: P('z.json'), BILD_FRAGE_LEDGER: P('m.tsv'), BILD_FRAGE_AUS_DATEI: P('aus.txt'), TEXT_KI_GEMINI_SPERRE: P('lite.json'), BILD_FRAGE_MODELLE: 'mod-a:3,mod-b:2,gemini-flash-lite-latest:2', BILD_FRAGE_OHNE_MAX: '2', GEMINI_API_KEY_TEXT: 'attrappe', BILD_FRAGE: '' });
  const log = console.log; console.log = () => {};
  const B = await import(modul), rot = []; let n = 0;
  const ok = (name, x) => { n++; if (!x) rot.push(name); };
  const frisch = () => { for (const f of ['z.json', 'm.tsv', 'aus.txt', 'lite.json']) fs.rmSync(P(f), { force: true }); };
  const tag = () => JSON.parse(fs.readFileSync(P('z.json'), 'utf8')).tage[B.heute()], tsv = () => (fs.existsSync(P('m.tsv')) ? fs.readFileSync(P('m.tsv'), 'utf8') : '');
  const G = { ware: 'Kleid', auch: ['Minikleid'], gruppe: 'Kleid', laenge: 'mini', aermel: 'lang', muster: 'einfarbig', kapuze: 'nein', rueschen: 'nein', merkmale: ['Stehkragen'], titel: 'Kurzes Kleid mit Stehkragen für Damen', passt_name: 'ja', teile: 1, marke: '', marke_ort: '', tarnung: 'nein', personen: 'ja', sicher: 'hoch' };
  const f = (m = {}) => B.normalisieren({ ...G, ...m });
  // ── echte Fälle
  const F = JSON.parse(fs.readFileSync(path.join(REPO, 'dropship', 'import-bildfrage-2212', 'faelle.json'), 'utf8'));
  for (const x of F) { ok('alt ' + x.alt, B.widersprueche(x.alt, x.f, x.farben).map(y => y.art).join() === x.alt_soll.join()); ok('neu ' + x.neu, B.widersprueche(x.neu, x.f, x.farben).map(y => y.art).join() === x.neu_soll.join()); ok('sperre ' + x.alt, B.sperrgrund(x.f) === x.sperre); }
  ok('Fälle: genug und wenige Fehlalarme', F.length >= 60 && F.filter(x => x.alt_soll.length).length >= 38 && F.filter(x => x.neu_soll.length).length <= 2 && F.filter(x => x.sperre).length === 3);
  // ── Titelvergleich
  for (const [t, m, farben, soll] of [['Sommerrock mit Taschen', {}, 0, 'ware'], ['Strandkleid mit Taschen', {}, 0, ''], ['Langes Kleid', {}, 0, 'merkmal'], ['Langes Kleid', { laenge: 'midi' }, 0, ''], ['Midikleid', {}, 0, 'merkmal'], ['Kurzes Kleid', { laenge: 'maxi' }, 0, 'merkmal'],
    ['Kleid mit langen Ärmeln', {}, 0, ''], ['Kurzärmliges Kleid', {}, 0, 'merkmal'], ['Ärmelloses Kleid', {}, 0, 'merkmal'], ['Kleid mit Rüschen', {}, 0, 'merkmal'], ['Kleid mit Rüschen', { rueschen: '' }, 0, ''], ['Kleid mit Kapuze', {}, 0, 'merkmal'], ['Gestreiftes Kleid', {}, 0, 'merkmal'], ['Gestreiftes Kleid', { muster: '' }, 0, ''],
    ['Schwarzes Kleid', {}, 3, 'merkmal'], ['Schwarzes Kleid', {}, 1, ''], ['Kleid in Schwarz oder Rot', {}, 2, ''], ['Rotweinfleck-Kleid', {}, 3, ''], ['Set mit Kleid und Hose', {}, 0, ''], ['Set mit Rock', {}, 0, 'ware'], ['Wimpernlifting-Set mit Silikonpads', { ware: 'Wimpernlifting-Set', auch: [], gruppe: 'keine' }, 0, ''], ['Ferngesteuertes Auto mit Allrad', { ware: 'ferngesteuertes Auto', auch: [], gruppe: 'keine' }, 0, ''], ['Rock-Set mit Taschen', {}, 0, ''], ['Baby-Zweiteiler mit Hose', { ware: 'Set', auch: [], gruppe: 'Set' }, 0, ''], ['Baby-Strampler in Ripp', { ware: 'Set', auch: [], gruppe: 'Set' }, 0, 'ware'], ['Rock-Kleid für Damen', {}, 0, 'ware'], ['Kleid oder Rock für Damen', {}, 0, ''],
    ['Kissenbezug 60 cm', { ware: 'Sitzauflage', auch: ['Fellauflage'], gruppe: 'keine' }, 0, 'ware'], ['Dekofell Kissenbezug', { ware: 'Sitzauflage', auch: ['Dekofell'], gruppe: 'keine' }, 0, 'ware'], ['Dekofell oder Kissen für Stühle', { ware: 'Dekofell', auch: [], gruppe: 'keine' }, 0, ''],
    ['Strickdecke mit Fransen', { ware: 'Wohndecke', auch: [], gruppe: 'keine' }, 0, ''], ['Halsband mit Strass', { ware: 'Armband', auch: [], gruppe: 'keine' }, 0, 'ware'], ['Trinkflasche aus Stahl', { ware: 'Tasche', auch: [], gruppe: 'keine' }, 0, 'ware'], ['Klemmbaustein-Set Auto', { ware: 'Klemmbausteinmodell', auch: [], gruppe: 'keine' }, 0, ''],
    ['Ständer für Laptops', { ware: 'Laptopständer', auch: [], gruppe: 'keine' }, 0, ''], ['Creolen aus Messing', { ware: 'Creole', auch: [], gruppe: 'keine' }, 0, ''], ['Anhänger für Kleid', { ware: 'Kleid', auch: [], gruppe: 'keine' }, 0, 'ware']]) {
    const ist = B.widersprueche(t, f(m), farben).map(x => x.art).join(); ok(`«${t}» ${JSON.stringify(m)}: ${ist || '-'} statt ${soll || '-'}`, ist === soll); }
  // ── Antwort lesen
  ok('JSON aus Zaun und Liste', B.jsonLesen('```json\n[{"ware":"Kle}id","a":{"b":1}}]\n```')?.a.b === 1 && B.jsonLesen('nichts') === null && B.jsonLesen('{"a":') === null);
  ok('unbrauchbar: Ware, Sicherheit oder Tarnung fehlt', !B.normalisieren({ ...G, ware: '' }) && !B.normalisieren({ ...G, ware: 'unklar' }) && !B.normalisieren({ ...G, ware: 'Unklar' }) && !B.normalisieren({ ...G, sicher: '' }) && !B.normalisieren({ ...G, tarnung: undefined }) && !B.normalisieren([G]));
  ok('fremde Werte fallen weg, Zeichen entschärft', f({ laenge: 'riesig' }).laenge === '' && f({ merkmale: ['a<b>', 3, 'c', 'd', 'e', 'f'] }).merkmale.join() === 'a b,c,d,e' && f({ ware: 'Fussmatte' }).ware === 'Fussmatte' && f({ ware: 'Fußmatte' }).ware === 'Fussmatte' && f({ ware: 'ferngesteuertes Auto' })?.ware === 'Ferngesteuertes Auto' && !!f({ ware: '3D-Druckfilament' }) && !f({ ware: '12 <x>' }));
  ok('Kamerabrille ist immer getarnte Kamera', B.sperrgrund(f({ ware: 'Kamerabrille' })) === 'getarnte Kamera' && B.sperrgrund(f({ ware: 'Sonnenbrille', titel: 'Sportbrille mit integrierter Kamera' })) === 'getarnte Kamera' && B.sperrgrund(f({ ware: 'Kopfband', titel: 'Kopfband für VR-Brille mit Akku' })) === '');
  ok('keine Therapie im Vorschlag', f({ titel: 'Gesichtsmassagegerät mit Lichttherapie' }).titel === 'Gesichtsmassagegerät mit LED-Licht');
  ok('Fotonummer nur 1 bis 4', f({ bestes: 4 }).bestes === 4 && f({ bestes: 7 }).bestes === 0 && f({ bestes: 0 }).bestes === 0);
  ok('Titelvorschlag nur in brauchbarer Länge', f().titel && f({ titel: 'Kleid' }).titel === '' && f({ titel: 'K'.repeat(20) }).titel === '' && f({ titel: 'Sehr langer Titel '.repeat(5) }).titel === '');
  const V = (...k) => ({ variants: k.map(x => ({ variantKey: x })) });
  ok('Farben zählen', B.farbenZahl(V('Black-S', 'Black-M', 'Red-S')) === 2 && B.farbenZahl(V('S', 'M')) === 0 && B.farbenZahl({}) === 0 && B.farbenZahl(null) === 0);
  // ── Sperre
  ok('Sperre nur bei hoher Sicherheit', B.sperrgrund(f({ marke: 'Too Faced', marke_ort: 'ware' })).includes('Too Faced') && B.sperrgrund(f({ marke: 'Too Faced', marke_ort: 'ware', sicher: 'mittel' })) === '' && B.sperrgrund(f({ tarnung: 'kamera', sicher: 'mittel' })) === '');
  // Klinge im Lieferumfang (28.12.: Messerset als «Küchenhelfer-Set», Hackmesser als «Geflügelschere», Messerblock als «Besteckset für Kinder»)
  ok('Klinge im Lieferumfang sperrt, auch bei mittlerer oder tiefer Sicherheit', ['hoch', 'mittel', 'tief'].every(x => B.sperrgrund(f({ klinge: 'ja', sicher: x })) === 'Klinge im Lieferumfang') && ['nein', '', 'unklar', undefined].every(x => B.sperrgrund(f({ klinge: x })) === ''));
  ok('beide Aufträge fragen nach der mitgelieferten Klinge und nehmen Tafelmesser aus', [B.FRAGE, B.FRAGE_KURZ].every(x => ['"klinge": "ja"', 'MITGELIEFERT', 'Käse', 'Multitool', 'Tafelmesser im Besteck', 'Deko'].every(w => x.includes(w))));
  // Luxusmuster und Marke neben der Ware (28.12.: Seidentuch mit Hermès-Kutsche und Burberry-Karo neben CHANEL-, LOEWE- und GUCCI-Taschen kam als bild-geprueft durch)
  ok('Luxusmarke neben der Ware sperrt, andere Marke daneben nicht', B.sperrgrund(f({ marke: 'CHANEL', marke_ort: 'hintergrund' })) === 'Luxusmarke «CHANEL» neben der Ware' && B.sperrgrund(f({ marke: 'Nike', marke_ort: 'hintergrund' })) === '' && B.sperrgrund(f({ marke: 'Gucci', marke_ort: 'hintergrund', sicher: 'mittel' })) === '');
  ok('neue Häuser sperren auf der Ware, Maulbeerseide nicht', ['Goyard', 'MCM', 'Miu Miu', 'Van Cleef & Arpels', 'Chloé', 'Dolce & Gabbana', 'Hermès', 'Louis Vuitton'].every(m => B.luxusMarke(m) && B.sperrgrund(f({ marke: m, marke_ort: 'ware' })).includes(m)) && !B.markeGesperrt('Mulberry Silk') && !B.luxusMarke('Nike') && !B.luxusMarke('Klv 5') && !B.luxusMarke(''));
  ok('beide Aufträge nennen die Muster und den Ort «hintergrund»', [B.FRAGE, B.FRAGE_KURZ].every(x => ['Burberry', 'Louis Vuitton', 'grün-rot-grün', 'Hermès', 'Medusa', 'daneben zu lesen', '"hintergrund"'].every(w => x.includes(w))));
  ok('Marke am passenden Gerät sperrt nicht', B.sperrgrund(f({ marke: 'BMW', marke_ort: 'zubehoer' })) === '');
  ok('falsche Schweizer Herkunft sperrt (29.12.: Bohrmaschine «SWISS TECHNOLOGY»)', ['Swiss', 'Swiss Technology', 'SWISS MADE', 'SwissGear', 'Schweizer Kreuz', 'Switzerland'].every(m => B.markeGesperrt(m) && B.sperrgrund(f({ marke: m, marke_ort: 'ware' })) !== '') && !B.markeGesperrt('Swissotel'));
  ok('Herstellername sperrt nicht, Wortgrenze gilt', B.sperrgrund(f({ marke: 'Deli', marke_ort: 'ware' })) === '' && !B.markeGesperrt('Carsten') && !B.markeGesperrt('Oscars') && B.markeGesperrt('Labubu') && B.markeGesperrt('BT21 (Line Friends)') && B.markeGesperrt('Hello Kitty'));
  ok('Tarnung: Stift ja, Diktiergerät nein', B.sperrgrund(f({ ware: 'Kugelschreiber', tarnung: 'kamera' })) === 'getarnte Kamera' && B.sperrgrund(f({ ware: 'Wecker', tarnung: 'mikrofon' })) === 'getarntes Mikrofon' && B.sperrgrund(f({ ware: 'Diktiergerät', tarnung: 'mikrofon' })) === '' && B.sperrgrund(f({ ware: 'Überwachungskamera', tarnung: 'kamera' })) !== '');
  const ft = B.faktenText(f({ aermel: 'lang' }), 3);
  ok('Faktentext', ['AM FOTO GEPRÜFT', 'Kleid', 'Minikleid', 'kurz (über dem Knie)', 'lange Ärmel', 'Stehkragen', '3 Farben', 'Kurzes Kleid mit Stehkragen'].every(x => ft.includes(x)) && !B.faktenText(f(), 1).includes('Farben sind'));
  // ── Hauptbild (23.12.)
  const hb = (m, urls = ['a', 'b', 'c'], imgs = ['a', 'b', 'c', 'd']) => { const z = B.hauptbildVor(imgs, f(m), urls); return z + ':' + imgs.join(''); };
  ok('Hauptbild: Tabelle/Detail/Packung/fehlt → bestes nach vorn', ['tabelle', 'detail', 'packung', 'fehlt'].every(x => hb({ foto1: x, bestes: 3 }) === 'true:cabd'));
  ok('Hauptbild bleibt: ganz, ohne Angabe, bestes 1/0/ausserhalb, unsicher', [{ foto1: 'ganz', bestes: 3 }, { bestes: 3 }, { foto1: 'detail', bestes: 1 }, { foto1: 'detail' }, { foto1: 'detail', bestes: 7 }, { foto1: 'detail', bestes: 4 }, { foto1: 'detail', bestes: 3, sicher: 'tief' }].every(x => hb(x) === 'false:abcd'));
  ok('Hauptbild: Zahl als Text gilt, erstes Foto nicht geladen → bleibt, fehlendes zweites verschiebt nicht falsch', hb({ foto1: 'detail', bestes: '2' }) === 'true:bacd' && hb({ foto1: 'detail', bestes: 2 }, ['b', 'c']) === 'false:abcd' && hb({ foto1: 'detail', bestes: 2 }, ['a', 'c']) === 'true:cabd');
  // ── Ablauf mit Attrappe
  let rufe = [], antw = {}, bild = 200, letzter = null, gross = 0;
  globalThis.fetch = async (u, o = {}) => {
    if (!String(u).includes('generativelanguage')) { if (bild !== 200) return new Response('x', { status: bild }); const b = new Uint8Array(gross || 3000).fill(1); b[0] = 0xff; b[1] = 0xd8; b[2] = Number(String(u).slice(-1)); return new Response(b); }
    const m = /models\/([^:]+):/.exec(u)[1]; rufe.push(m); letzter = JSON.parse(o.body); let a = antw[m] ?? antw.alle; const fotos = letzter.contents[0].parts.filter(p => p.inline_data);
    if (typeof a === 'function') a = a(fotos.length, 'https://x/' + Buffer.from(fotos[0].inline_data.data.slice(0, 8), 'base64')[2]);
    if (a === 'bild400') return new Response(JSON.stringify({ error: { message: 'Unable to process input image.', status: 'INVALID_ARGUMENT' } }), { status: 400 });
    if (a === 'netz') throw new TypeError('fetch failed');
    if (typeof a === 'number') return new Response(JSON.stringify({ error: { message: a === 429 ? 'limit: requests per day' : 'x' } }), { status: a });
    if (a === 'minute') return new Response(JSON.stringify({ error: { message: 'requests per minute' } }), { status: 429 });
    return new Response(JSON.stringify({ candidates: [{ content: { parts: [{ thought: true, text: '{"ware":"Falsch"}' }, { text: typeof a === 'string' ? a : JSON.stringify(a) }] } }] }), { status: 200 });
  };
  const los = (m = {}) => { rufe = []; return B.bildFrage({ imgs: ['https://x/1', 'https://x/2', 'https://x/3', 'https://x/4', 'https://x/5'], nameEn: 'Dress', d: V('Black-S', 'Red-S'), kat: 'Lady Dresses', importer: 'test', pid: 'P1', ...m }); };
  frisch(); antw = { alle: G }; let r = await los();
  ok('Urteil: Fakten, Farben, Tag', r.status === 'ok' && r.f.ware === 'Kleid' && r.farben === 2 && r.tags.join() === 'bild-geprueft' && r.fakten.includes('AM FOTO') && rufe.join() === 'mod-a' && tag().ereignis.urteil === 1);
  ok('vier Bilder, Name und Optionen in der Anfrage', letzter.contents[0].parts.filter(p => p.inline_data).length === 4 && /Dress/.test(letzter.contents[0].parts[1].text) && /Black-S \| Red-S/.test(letzter.contents[0].parts[1].text));
  { const im = ['https://x/1', 'https://x/2', 'https://x/3', 'https://x/4', 'https://x/5'];
    antw = { alle: { ...G, foto1: 'tabelle', bestes: 3 } }; r = await los({ imgs: im });
    ok('Ablauf: Hauptbild getauscht, erstes Bild gemerkt, gemeldet; Foto-Adresse geht nicht an Google', r.status === 'ok' && im.map(x => x.slice(-1)).join('') === '31245' && r.bildErst === 'https://x/1' && tag().ereignis.hauptbild === 1 && /hauptbild\ttabelle → Foto 3/.test(tsv()) && !JSON.stringify(letzter).includes('https://x/')); }
  antw = { alle: { ...G, sicher: 'mittel' } }; r = await los(); ok('unsicher → bild-pruefen', r.status === 'ok' && r.tags.join() === 'bild-pruefen' && !!r.f);
  frisch(); antw = { alle: { ...G, passt_name: 'nein' } }; ok('Name nennt andere Ware → bild-pruefen', (await los()).tags.join() === 'bild-pruefen');
  r = await los({ nameEn: 'Round Fabric Card Storage Bag', feats: 'Material: Fabric Packing list: Storage bag x 1' }); ok('Name und Packliste gegen das Foto: nicht anlegen', r.status === 'sperre' && /«bag»/.test(r.grund) && /Packliste: Storage bag/.test(letzter.contents[0].parts[1].text));
  ok('Packliste: Füllwörter und Mehrzahl', B.nameUndPackliste('Patent Leather Sandals', 'Packing list: Slippers X1Pair') === '' && B.nameUndPackliste('Two Bags Set', 'Packing list: 1 Set Bag') === 'bag' && B.nameUndPackliste('Dress', '') === '' && B.nameUndPackliste('Mens Cardigan Knit Top', 'Packing list: Top*1') === '');
  antw = { alle: G }; ok('Name passt: Packliste egal', (await los({ nameEn: 'Storage Bag', feats: 'Packing list: Storage bag x 1' })).status === 'ok');
  frisch(); antw = { alle: { ...G, marke: 'Deli', marke_ort: 'ware' } }; ok('unbekannte Marke → bild-pruefen', (await los()).tags.join() === 'bild-pruefen');
  frisch(); antw = { alle: { ...G, marke: 'BMW', marke_ort: 'zubehoer' } }; ok('Marke am Gerät → geprüft', (await los()).tags.join() === 'bild-geprueft');
  frisch(); antw = { alle: { ...G, tarnung: 'kamera', ware: 'Kugelschreiber' } }; r = await los(); ok('Sperre gemeldet', r.status === 'sperre' && /\ttest\tP1\tsperre\tgetarnte Kamera\tDress/.test(tsv()) && tag().ereignis.sperre === 1);
  frisch(); r = await los({ dry: true }); ok('Trockenlauf meldet nichts', r.status === 'sperre' && tsv() === '' && !tag().ereignis.sperre);
  frisch(); antw = { 'mod-a': 429, alle: G }; r = await los(); await los(); ok('Tageslimit: nächstes Modell, dann nie wieder gefragt', r.status === 'ok' && rufe.join() === 'mod-b' && JSON.parse(fs.readFileSync(P('z.json'))).zu['mod-a'].bis > Date.now() + 60000);
  frisch(); antw = { 'mod-a': 'minute', alle: G }; await los(); ok('Minutenlimit sperrt nur kurz', rufe.join() === 'mod-a,mod-b' && JSON.parse(fs.readFileSync(P('z.json'))).zu['mod-a'].bis < Date.now() + 60000);
  frisch(); antw = { 'mod-a': 404, alle: G }; await los(); ok('falsches Modell: weiter', rufe.join() === 'mod-a,mod-b');
  frisch(); antw = { 'mod-a': 'kein json', alle: G }; r = await los(); ok('unbrauchbare Antwort: gleich nächstes Modell', rufe.join() === 'mod-a,mod-b' && r.f?.ware === 'Kleid');
  frisch(); antw = { alle: 'kein json' }; r = await los(); ok('zweimal unbrauchbar: aufhören, kein Modell gesperrt', rufe.join() === 'mod-a,mod-b' && r.tags.join() === 'bild-ungeprueft' && !Object.keys(JSON.parse(fs.readFileSync(P('z.json'))).zu).length);
  // Gegenprüfung 22.12.: EIN kaputtes Bild (HTTP 400 «Unable to process input image») sperrte alle Modelle zwei Stunden
  frisch(); antw = { alle: (n) => (n > 1 ? 'bild400' : G) }; r = await los(); ok('kaputtes Bild unter mehreren: Urteil mit dem ersten allein', !!r.f && rufe.join() === 'mod-a,mod-a');
  frisch(); antw = { alle: (n, x) => (n > 1 || x === 'https://x/1' ? 'bild400' : G) }; r = await los(); ok('erstes Bild kaputt: Urteil mit dem zweiten', !!r.f && rufe.length === 3);
  frisch(); antw = { alle: 'bild400' }; r = await los(); ok('alle Bilder unlesbar: ungeprüft, Modell bleibt frei', !r.f && rufe.length === 3 && !Object.keys(JSON.parse(fs.readFileSync(P('z.json'))).zu).length && /unlesbar/.test(r.grund));
  frisch(); antw = { 'mod-a': 400, alle: G }; await los(); ok('400 ohne Bildbezug sperrt das Modell', rufe.join() === 'mod-a,mod-b' && JSON.parse(fs.readFileSync(P('z.json'))).zu['mod-a'].bis > Date.now() + 3600000);
  frisch(); gross = 5e6; antw = { alle: G }; r = await los(); ok('Anfrage bleibt unter 20 MB', !!r.f && letzter.contents[0].parts.filter(p => p.inline_data).length === 2); gross = 0;
  frisch(); antw = { 'mod-a': 'netz', alle: G }; r = await los(); ok('Netzfehler: weiter', r.status === 'ok' && !!r.f && rufe.at(-1) === 'mod-b');
  frisch(); antw = { alle: G }; for (let i = 0; i < 3; i++) await los(); await los(); ok('eigener Deckel je Modell', rufe.join() === 'mod-b' && tag().n['mod-a'] === 3); for (let i = 0; i < 6; i++) await los(); ok('alle Deckel und Plätze verbraucht: anhalten, keine weitere Anfrage', !rufe.length && B.bildFrei() === false && tag().ohne === 2);
  frisch(); fs.writeFileSync(P('lite.json'), JSON.stringify({ bis: Date.now() / 1000 + 99 })); antw = { 'mod-a': 429, 'mod-b': 429, alle: G }; await los(); ok('geteilte Sperre der Textwächter gilt', !rufe.includes('gemini-flash-lite-latest'));
  frisch(); antw = { alle: 429 }; const e = []; for (let i = 0; i < 4; i++) e.push(await los());
  ok('leeres Kontingent: zwei mit bild-ungeprueft, dann vertagt', e.map(x => x.status).join() === 'ok,ok,vertagt,vertagt' && e[0].tags.join() === 'bild-ungeprueft' && !e[0].f && tag().ohne === 2 && tag().ereignis.vertagt === 2 && (tsv().match(/ungeprueft/g) || []).length === 2);
  ok('bildFrei sagt nein, wenn nichts mehr geht', B.bildFrei() === false && fs.existsSync(P('lite.json')) && JSON.parse(fs.readFileSync(P('lite.json'))).art === 'tageslimit');
  ok('Stand warnt', B.stand().rc === 1 || B.stand().zeile.includes('2 vertagt'));
  fs.writeFileSync(P('aus.txt'), ''); r = await los(); ok('Aus-Datei: keine Anfrage, keine Tags, Import frei', r.status === 'aus' && !rufe.length && !r.tags.length && B.bildFrei() === true && B.stand().rc === 1);
  frisch(); process.env.BILD_FRAGE = '0'; ok('BILD_FRAGE=0', (await los()).status === 'aus'); process.env.BILD_FRAGE = '';
  frisch(); ok('frischer Tag: bildFrei ja', B.bildFrei() === true && B.stand().rc === 0);
  bild = 404; antw = { alle: G }; r = await los(); ok('Bilder nicht ladbar: ungeprüft, keine Anfrage', r.tags.join() === 'bild-ungeprueft' && !rufe.length); bild = 200;
  process.env.GEMINI_API_KEY_TEXT = ''; frisch(); ok('ohne Schlüssel, Plätze frei: weiter', B.bildFrei() === true); r = await los(); ok('ohne Schlüssel: keine Anfrage, Plätze zählen', r.tags.join() === 'bild-ungeprueft' && !rufe.length); await los(); ok('ohne Schlüssel und ohne Platz: anhalten', B.bildFrei() === false); process.env.GEMINI_API_KEY_TEXT = 'attrappe';
  frisch(); fs.writeFileSync(P('z.json'), 'kaputt{'); r = await los(); ok('kaputter Zustand stört nicht', r.status === 'ok' && !!r.f);
  fs.rmSync(P('z.json')); fs.mkdirSync(P('z.json')); r = await los(); ok('Zustand nicht schreibbar: vertagt statt Absturz', r.status === 'vertagt' && typeof B.bildFrei() === 'boolean'); fs.rmSync(P('z.json'), { recursive: true });
  for (const x of fs.readdirSync(dir)) if (x.endsWith('.lock')) ok('Sperre bleibt liegen', false);
  const s = B.bisReset(Date.UTC(2026, 11, 22, 7, 0, 0)); ok('Zurücksetzen um Mitternacht Pazifik (08:00 UTC)', s === 3660 && B.heute(Date.UTC(2026, 11, 22, 7)) === '2026-12-21' && B.heute(Date.UTC(2026, 11, 22, 9)) === '2026-12-22');
  // ── Titel-Tor
  frisch(); const bf = (m = {}) => ({ f: f(m), farben: 0, tags: ['bild-geprueft'], importer: 'test', pid: 'P2', nameEn: 'Dress', dry: false }), g = (title) => ({ title, html: '<p>x</p>' });
  let kat = '', zahl = 0; const erz = (t) => async (a, b, k) => { zahl++; kat = k; return t && g(t); };
  let b = bf(); r = await B.bildTitelTor({ bf: b, g: g('Minikleid mit Stehkragen'), erzeugen: erz('x') }); ok('passt: kein neuer Text', r.ok && zahl === 0 && b.tags.join() === 'bild-geprueft');
  r = await B.bildTitelTor({ bf: b, g: g('Rock mit Stehkragen'), kat: 'K', erzeugen: erz('Minikleid mit Stehkragen') }); ok('ein neuer Text mit Hinweis', r.ok && r.g.title === 'Minikleid mit Stehkragen' && zahl === 1 && /^K .*Rock mit Stehkragen.*widerspricht dem Foto.*Kleid/.test(kat) && b.tags.join() === 'bild-geprueft');
  r = await B.bildTitelTor({ bf: bf(), g: g('Rock'), erzeugen: erz('Bluse') }); ok('bleibt falsch: nicht anlegen, gemeldet', !r.ok && r.quittieren && /\tP2\ttitel\t«Rock»/.test(tsv()));
  r = await B.bildTitelTor({ bf: bf(), g: g('Rock'), erzeugen: async () => { throw new Error('x'); } }); ok('Text-KI weg: nicht anlegen, kein Absturz', !r.ok);
  r = await B.bildTitelTor({ bf: bf(), g: g('Rock'), erzeugen: erz('Minikleid'), saeubern: () => null }); ok('Wachen des Importers gelten auch für den neuen Text', !r.ok);
  b = bf({ sicher: 'mittel' }); r = await B.bildTitelTor({ bf: b, g: g('Rock'), erzeugen: erz('Bluse') }); ok('unsicher: anlegen mit bild-pruefen', r.ok && b.tags.join() === 'bild-pruefen');
  b = bf(); r = await B.bildTitelTor({ bf: b, g: g('Langes Kleid'), erzeugen: erz('Langes Kleid in Grau') }); ok('nur ein Merkmal falsch: anlegen mit bild-pruefen', r.ok && r.g.title === 'Langes Kleid' && b.tags.join() === 'bild-pruefen');
  zahl = 0; r = await B.bildTitelTor({ bf: { f: null, tags: ['bild-ungeprueft'] }, g: g('Rock'), erzeugen: erz('x') }); ok('ohne Bildurteil: Titel bleibt', r.ok && zahl === 0);
  // Name selbst (27.12.): englische Wörter und Wirkversprechen → EIN neuer Text, sonst Marke name-pruefen; gilt auch ohne Bildurteil
  zahl = 0; b = bf(); r = await B.bildTitelTor({ bf: b, g: g('Minikleid aus Silk'), erzeugen: erz('Minikleid mit Stehkragen') }); ok('englisches Wort: neuer Text mit Hinweis', r.ok && r.g.title === 'Minikleid mit Stehkragen' && zahl === 1 && /Fehler im Namen \(englische Wörter: Silk\)/.test(kat) && !/widerspricht dem Foto/.test(kat) && b.tags.join() === 'bild-geprueft');
  b = bf(); r = await B.bildTitelTor({ bf: b, g: g('Minikleid aus Silk'), erzeugen: erz('Velvet Minikleid') }); ok('Name bleibt englisch: anlegen, beide Marken', r.ok && b.tags.join() === 'bild-geprueft,name-pruefen');
  b = { f: null, farben: 0, tags: ['bild-ungeprueft'], importer: 'test', pid: 'P3', nameEn: 'x', dry: true }; r = await B.bildTitelTor({ bf: b, g: g('Silk-Schal 53 cm'), erzeugen: erz('Schal, 53 cm') }); ok('auch ohne Bildurteil', r.ok && r.g.title === 'Schal, 53 cm' && b.tags.join() === 'bild-ungeprueft');
  b = bf(); r = await B.bildTitelTor({ bf: b, g: g('Langes Kleid aus Silk'), erzeugen: erz(null) }); ok('Merkmal und Name falsch: beide Marken', r.ok && b.tags.join() === 'bild-pruefen,name-pruefen');
  b = bf(); b.f = { gruppe: 'Kleid' }; r = await B.bildTitelTor({ bf: b, g: g('Haus'), erzeugen: erz('x') }); ok('Fehler im Vergleich: anlegen mit bild-pruefen', r.ok && b.tags.join() === 'bild-pruefen');
  fs.rmSync(dir, { recursive: true, force: true }); console.log = log;
  return { rot, n };
}

const MUTATIONEN = [
  ['Hauptbild immer tauschen', "!['detail', 'tabelle', 'packung', 'fehlt'].includes(f.foto1) || ", ''], ['Hauptbild nie tauschen', 'imgs.unshift(...imgs.splice(i, 1));', ''], ['Hauptbild trotz unsicher', " || f.sicher === 'tief' || f.bestes < 2", ' || f.bestes < 2'],
  ['erstes Foto nicht gezeigt, trotzdem tauschen', ' || urls[0] !== imgs[0]', ''], ['Hauptbild: Nummer statt Adresse', 'imgs.indexOf(urls[f.bestes - 1])', 'f.bestes - 1'], ['erstes Bild nicht gemerkt', 'farben, bildErst,', 'farben,'], ['Nummer 7 gilt', '&& Number(j.bestes) <= BILDER ', ''],
  ['Marke egal', "f.marke_ort === 'ware' && markeGesperrt(f.marke)", "false"], ['jede Marke sperrt', ' && markeGesperrt(f.marke)) return', ') return'], ['Marke am Gerät sperrt', "f.marke && f.marke_ort === 'ware' && markeGesperrt", 'f.marke && markeGesperrt'],
  ['Klinge egal', "if (f.klinge === 'ja') return 'Klinge im Lieferumfang';", ''], ['Klinge nur bei hoher Sicherheit', "if (f.klinge === 'ja')", "if (f.sicher === 'hoch' && f.klinge === 'ja')"], ['Feld «klinge» nicht gelesen', "klinge: eins(j.klinge, ['ja', 'nein'])", "klinge: ''"], ['alles gilt als Klinge', "if (f.klinge === 'ja')", "if (f.klinge !== 'nein')"],
  ['Luxusmarke daneben egal', "if (f.marke_ort === 'hintergrund' && luxusMarke(f.marke))", 'if (false)'], ['jede Marke daneben sperrt', "f.marke_ort === 'hintergrund' && luxusMarke(f.marke)", "f.marke_ort === 'hintergrund'"], ['Ort «hintergrund» nicht gelesen', "['ware', 'hintergrund', 'zubehoer']", "['ware', 'zubehoer']"],
  ['neue Häuser fehlen auf der Ware', " || luxusMarke(m);", ';'], ['Wortgrenze der Luxusliste weg', "`(?<![\\\\wäöüß])(?:${DATEN('bildmarken_regel.json', 'luxus')})(?![\\\\wäöüß])`", "DATEN('bildmarken_regel.json', 'luxus')"],
  ['Packliste egal', "!sperre && u.f.passt_name === 'nein' ? nameUndPackliste(nameEn, feats) : ''", "''"], ['Packliste immer', "!sperre && u.f.passt_name === 'nein' ? nameUndPackliste(nameEn, feats) : ''", 'nameUndPackliste(nameEn, feats)'], ['Füllwort zählt', '.filter(y => !PACK_FUELL.has(y))', ''],
  ['Sicherheit egal', "if (f.sicher !== 'hoch') return '';", ''], ['Tarnung egal', "if (f.tarnung !== 'nein' && !OFFENES_GERAET.test(f.ware))", 'if (false)'], ['Diktiergerät gesperrt', ' && !OFFENES_GERAET.test(f.ware)', ''],
  ['Wortgrenze der Marke weg', "`(?<![\\\\wäöüß])(?:${DATEN('bildmarken_regel.json')}|", "`(?:${DATEN('bildmarken_regel.json')}|"], ['zweite Markenliste weg', "|${DATEN('marke_als_ware_regel.json')}", ''],
  ['Ware ohne Prüfung', "else if (!(g === 'Set'", "else if (false && !(g === 'Set'"], ['Kleiderset egal', "!(g === 'Set' && MEHRTEILIG_WORT.test(t)) && ", ''], ['«Set mit» egal', "[t, t.replace(/^\\S*\\bset (?:mit|aus) /i, '')]", '[t]'], ['Set-Name egal', "[t, t.replace(/^\\S*\\bset (?:mit|aus) /i, '')]", "[t.replace(/^\\S*\\bset (?:mit|aus) /i, '')]"], ['kleines Warenwort unbrauchbar', '.replace(/^[a-zäöü]/, x => x.toUpperCase())', ''], ['Therapie im Titel', ".replace(/lichttherapie/gi, 'LED-Licht')", ''], ['Kamerabrille geht durch', 'KAMERABRILLE.test(`${ware} ${kurz(j.titel, 80)}`)', 'false'], ['Oberteil als Beleg', ' top tops clothes', ' clothes'],
  ['kaputtes Bild sperrt Modell', "if (a.code === 400 && /image/i.test(a.text) && !istGroq(m.id))", 'if (false)'], ['jedes 400 gilt als Bild', "a.code === 400 && /image/i.test(a.text)", 'a.code === 400'], ['unbrauchbar ohne Ende', 'if (unbrauchbar >= 2) break;', ''], ['Anfrage zu gross', '(mass += b.data.length) < 14e6', 'true'], ['letztes Nomen egal', "if (!/\\b(?:oder|und)\\b/.test(titel) && ANDERER_KOPF", 'if (false && ANDERER_KOPF'], ['oder egal', "!/\\b(?:oder|und)\\b/.test(titel) && ANDERER_KOPF", 'ANDERER_KOPF'],
  ['gleiches Grundwort egal', ' || roh(kopfteil(titel)).some(k => koepfe.has(k));', ';'], ['Grundwort zu kurz', 'ende(w, k) >= 5)', 'ende(w, k) >= 3)'], ['Anfangsteil egal', '(w.length >= 8 && k.startsWith(w)) || ', ''],
  ['Kleidungsware egal', "if (!erl.some(e => e.has(g)) &&", 'if (false &&'], ['Doppelware egal', 'else if (erl.length > 1 &&', 'else if (false &&'], ['Set meldet', " && !(MEHRTEILIG.test(t) && g !== 'Strampler')", ''],
  ['Länge egal', "['mini', 'knie'].includes(f.laenge)", 'false'], ['Midi egal', "&& f.laenge === 'mini') dazu", '&& false) dazu'], ['kurz egal', "['midi', 'maxi'].includes(f.laenge)", 'false'], ['Kapuze egal', "f.kapuze === 'nein'", 'false'], ['Rüschen immer', "f.rueschen === 'nein'", 'true'],
  ['ärmellos egal', "(/ärmellos/i.test(t) && ['kurz', 'dreiviertel', 'lang'].includes(f.aermel))", 'false'], ['kurzärmlig egal', "['lang', 'ohne'].includes(f.aermel)", 'false'], ['Muster egal', 'f.muster && n.split', 'false && n.split'], ['Farben egal', 'if (farben >= 2 && imTitel.size', 'if (false && imTitel.size'], ['Farbaufzählung meldet', ' && imTitel.size < farben)', ')'],
  ['Sicherheit im JSON egal', ' || !sicher || !tarnung) return null;', ') return null;'], ['Ware «unklar» gilt', '|| /^(unklar|unbekannt|produkt|artikel|ware|keine)$/i.test(ware) ', ''], ['Gedanken gelesen', '.filter(p => !p.thought)', ''],
  ['Vorschlag immer', "titel.length >= 15 && titel.length <= 65 && titel.includes(' ') ? titel : ''", 'titel'], ['Name egal', "u.f.passt_name === 'nein' ? 'Lieferantenname", "false ? 'Lieferantenname"], ['unsicher gilt als geprüft', "u.f.sicher !== 'hoch' ? `Sicherheit ${u.f.sicher}` :", ''],
  ['Marke unbekannt gilt als geprüft', "verdacht || (u.f.marke && u.f.marke_ort !== 'zubehoer')", 'verdacht'], ['nur ein Bild', 'const BILDER = 4;', 'const BILDER = 1;'],
  ['Deckel nicht geprüft', '(z.tage[heute()]?.n[m.id] || 0) < m.deckel', 'true'], ['Sperre egal', '!gesperrt(m.id, z) && ', ''], ['geteilte Sperre egal', ' && !(m.id === SHARED && liteGesperrt())', ''], ['geteilte Sperre nicht gesetzt', 'if (modell === SHARED && /tageslimit/.test(grund))', 'if (false)'],
  ['Tageslimit wie Minutenlimit', "sperren(m.id, bisReset(), 'tageslimit')", "sperren(m.id, 40, 'tageslimit')"], ['Minutenlimit sperrt den Tag', "sperren(m.id, 40, 'minutenlimit')", "sperren(m.id, 86400, 'minutenlimit')"],
  ['ungeprüfte Plätze ohne Ende', 'if (t.ohne >= OHNE_MAX) return false; ', ''], ['ungeprüft ohne Tag', "tags: ['bild-ungeprueft'], grund", 'tags: [], grund'], ['vertagt gilt als ok', "return { ...basis, status: 'vertagt', grund };", "return { ...basis, status: 'ok', grund };"],
  ['bildFrei immer ja', "→ Import wartet`); }\n    return false;", "→ Import wartet`); }\n    return true;"], ['bildFrei ohne Plätze', 'if ((z.tage[heute()]?.ohne || 0) < OHNE_MAX) return true;', ''], ['Schalter egal', "if (aus()) return { ...basis, status: 'aus' };", ''], ['Aus-Datei egal', ' || fs.existsSync(AUS_DATEI)', ''],
  ['Tag nach UTC', "{ timeZone: 'America/Los_Angeles', year", "{ timeZone: 'UTC', year"], ['Trockenlauf meldet', "if (!dry) { zaehlen('sperre'); melden(importer, pid, 'sperre', sperre, nameEn); }", "zaehlen('sperre'); melden(importer, pid, 'sperre', sperre, nameEn);"],
  ['Name nicht geprüft', "...namensMaengel(t).map(text => ({ art: 'name', text }))", ''], ['Name nur mit Bildurteil', 'if (!bf || !g?.title) return', 'if (!bf?.f || !g?.title) return'], ['Marke name-pruefen fehlt', "w.some(x => x.art === 'name') ? ['name-pruefen'] : []", '[]'], ['Hinweis zum Namen fehlt', "name.length ? `hat einen Fehler im Namen", "false ? `hat einen Fehler im Namen"], ['Bildmarke geht verloren', "['bild-pruefen'] : bf.tags || []", "['bild-pruefen'] : []"],
  ['kein zweiter Text', 'if (schwer(w2) < schwer(w))', 'if (false)'], ['schlechterer Text gewinnt', 'if (schwer(w2) < schwer(w))', 'if (true)'], ['Wachen umgangen', 'if (g2) g2 = saeubern(g2);', ''], ['falsche Ware angelegt', "if (w.some(x => x.art === 'ware') && bf.f.sicher === 'hoch') {", 'if (false) {'], ['unsicher verworfen', " && bf.f.sicher === 'hoch') {", ') {'], ['Merkmal ohne Tag', "    bf.tags = [...(w.some(x => x.art !== 'name') ? ['bild-pruefen'] : bf.tags || []), ...name];\n    if (!bf.dry)", '    if (!bf.dry)'],
  ['Sperre bleibt liegen', "finally { if (hab) try { fs.rmdirSync(lock); } catch { /* schon weg */ } }", 'finally { /* nichts */ }'], ['Farbhinweis fehlt', '${farben >= 2 ? ` ${farben} Farben', '${false ? ` ${farben} Farben'], ['Stand schweigt bei Aus', "return { rc: 1, zeile: '⚠️ BILD-FRAGE: ausgeschaltet", "return { rc: 0, zeile: '⚠️ BILD-FRAGE: ausgeschaltet"],
];
/** 27.12.2026: Die Kopie lag ohne lieferumfang_tor.mjs da → jede Mutante «starb» schon am Import, die Probe bewies nichts. Darum Hilfsdateien verlinken und zuerst die UNVERÄNDERTE Kopie prüfen (sie muss grün sein). */
function hilfen(w) { for (const f of ['lieferumfang_tor.mjs', 'neuware_tore.mjs', 'recht_sperre.mjs', 'text_sauber.mjs', 'text_vokabular.mjs']) fs.symlinkSync(path.join(LIB, f), path.join(w, 'automation', 'lib', f)); }
async function mutation() {
  const quelle = fs.readFileSync(MODUL, 'utf8'), wurzel = fs.mkdtempSync(path.join(os.tmpdir(), 'bildmut-')); let ueber = 0, i = 0;
  { const w = path.join(wurzel, 'gleich'); fs.mkdirSync(path.join(w, 'automation', 'lib'), { recursive: true }); fs.symlinkSync(path.join(REPO, 'automation', 'data'), path.join(w, 'automation', 'data')); fs.mkdirSync(path.join(w, 'dropship')); hilfen(w);
    const m = path.join(w, 'automation', 'lib', 'bild_frage.mjs'); fs.writeFileSync(m, quelle);
    const c = await new Promise(res => spawn(process.execPath, [ICH, '--kern', m], { stdio: 'ignore', env: { PATH: process.env.PATH } }).on('close', res));
    if (c !== 0) { console.log('⛔ die unveränderte Kopie ist rot — die Mutationsprobe beweist nichts'); fs.rmSync(wurzel, { recursive: true, force: true }); return 1; } }
  await Promise.all(Array.from({ length: 4 }, async () => {
    while (i < MUTATIONEN.length) {
      const nr = i++, [name, alt, neu] = MUTATIONEN[nr];
      if (quelle.split(alt).length !== 2) { ueber++; console.log('⛔ Mutation passt nicht zum Code:', name, quelle.split(alt).length - 1); continue; }
      const w = path.join(wurzel, String(nr)); fs.mkdirSync(path.join(w, 'automation', 'lib'), { recursive: true }); fs.symlinkSync(path.join(REPO, 'automation', 'data'), path.join(w, 'automation', 'data')); fs.mkdirSync(path.join(w, 'dropship')); hilfen(w);
      const m = path.join(w, 'automation', 'lib', 'bild_frage.mjs'); fs.writeFileSync(m, quelle.replace(alt, () => neu));
      const tot = await new Promise(res => { const k = spawn(process.execPath, [ICH, '--kern', m], { stdio: 'ignore', env: { PATH: process.env.PATH } }); const u = setTimeout(() => k.kill('SIGKILL'), 60000); k.on('close', c => { clearTimeout(u); res(c !== 0); }); });
      if (!tot) { ueber++; console.log('✗ überlebt:', name); }
    }
  }));
  fs.rmSync(wurzel, { recursive: true, force: true });
  console.log(`MUTATION ${MUTATIONEN.length - ueber}/${MUTATIONEN.length} getötet`); return ueber ? 1 : 0;
}
if (process.argv.includes('--mutation')) process.exit(await mutation());
const k = process.argv.indexOf('--kern'), { rot, n } = await kern(k > 0 ? process.argv[k + 1] : MODUL);
for (const x of rot) console.log('✗', x);
console.log(`BILDFRAGE-SELBSTTEST ${n - rot.length}/${n}`); process.exit(rot.length ? 1 : 0);
